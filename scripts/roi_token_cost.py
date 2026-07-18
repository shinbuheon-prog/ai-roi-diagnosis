"""ROI 진단 엔진 — 진단 1건당 토큰비 측정 하네스 (단위경제 분모).

목적: AI ROI 진단 엔진(prompts/ai_roi_diagnosis_prompt_v1.md)을 실제 Anthropic API로
1콜 호출해 **콜당 input/output 토큰 × 단가 = 진단 1건 비용**을 산출한다.
이것이 단독 P&L BEP의 분모(finance ① 수익 입력의 핵심 미실측값).

⚠️ K-Beauty의 scripts/w2_ai_test.py(미용 본음 일치율·CG-3·calibration 의존)와 다르다.
   토큰비는 정확도(일치율)가 아니라 콜당 토큰량의 함수 → 골든셋 ground_truth 불필요.
   가격·콜 로직만 w2_ai_test.py에서 차용.

정직성: 출력은 📐 — 비용은 샘플 입력 분포에 의존(roi_samples.json). 실 비용 분포는
   실 트래픽 후 확정. 본 하네스는 「분모 측정 도구」이지 「실측 완료」가 아니다.

실행:
    export ANTHROPIC_API_KEY=sk-ant-...
    python scripts/roi_token_cost.py                 # Sonnet(기본)으로 전 샘플 측정
    python scripts/roi_token_cost.py --model haiku    # 경량 모델 비용 비교
    python scripts/roi_token_cost.py --dry-run        # API키 없이 로드·구성 검증(토큰 추정만)

요구: pip install "anthropic>=0.40.0"  (실 API 실행 시에만)
출력: scripts/_results/roi_token_cost_<model>_<timestamp>.{json,md}
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import anthropic
except ImportError:
    anthropic = None

# Windows 콘솔(cp949) 등에서 한글·이모지 출력 깨짐 방지
try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

WORKSPACE = Path(__file__).resolve().parent.parent
PROMPT_PATH = WORKSPACE / "prompts" / "ai_roi_diagnosis_prompt_v1.md"
SAMPLES_PATH = Path(__file__).resolve().parent / "roi_samples.json"
# 결과 적재 경로 — 샌드박스/권한 제약 환경에서 ROI_RESULTS_DIR로 오버라이드 가능(2026-07-18).
RESULTS_DIR = Path(os.environ.get("ROI_RESULTS_DIR") or (Path(__file__).resolve().parent / "_results"))


def write_result(path: Path, payload: dict):
    """결과 JSON 저장(공통). 권한·경로 실패 시 **stdout 폴백**(수동 복구 가능·추론 재실행 불요).
    반환: 저장 경로 | None(폴백)."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path
    except OSError as e:
        print(f"\n⚠️ 결과 저장 실패({type(e).__name__}: {e})\n"
              f"   해결: ROI_RESULTS_DIR=<쓰기 가능 경로> 로 재실행 · 또는 아래 JSON을 수동 저장\n"
              f"   (추론은 이미 완료 — 재실행 불요)\n")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return None

MODEL_ALIASES = {
    "haiku": "claude-haiku-4-5-20251001",
    "sonnet": "claude-sonnet-4-6",
    "opus": "claude-opus-4-8",
}
# USD per 1M tokens (w2_ai_test.py와 동일 — 공식 가격 갱신 시 양쪽 동기화)
MODEL_PRICING_USD = {
    "claude-haiku-4-5-20251001": {"input": 1.0, "output": 5.0},
    "claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
    "claude-opus-4-8": {"input": 15.0, "output": 75.0},
}
# 비용 단위 = USD(API 실제 청구 단위). 원/엔 환산은 BEP 계산 시 별도(KR 통화 규칙).


def extract_system_prompt(md: str) -> str:
    """프롬프트 .md에서 실제 엔진이 보내는 지시부(## SYSTEM ~ ## 구현 메모 직전)를 추출."""
    start = md.find("## SYSTEM")
    end = md.find("## 구현 메모")
    if start == -1:
        raise ValueError("프롬프트에 '## SYSTEM' 섹션이 없음")
    body = md[start:end] if end != -1 else md[start:]
    return body.strip()


def build_user_message(sample: dict) -> str:
    """샘플 dict → USER 입력 형식 텍스트."""
    fields = [
        "주 용도", "월 AI 비용 파악", "가치 측정", "Top 비용 워크플로 인지",
        "모델 벤치", "루틴 디폴트 모델", "고위험 처리", "신모델 대응", "모델 호출 통제",
    ]
    lines = ["[기업 AI 활용 현황]"]
    for f in fields:
        lines.append(f"- {f}: {sample.get(f, '(미입력)')}")
    if sample.get("자유 서술"):
        lines.append(f"- 자유 서술: {sample['자유 서술']}")
    lines.append("\n위 현황을 8원칙으로 진단하고 OUTPUT JSON 스키마로만 답하라.")
    return "\n".join(lines)


def cost_usd(model_id: str, in_tok: int, out_tok: int) -> float:
    p = MODEL_PRICING_USD[model_id]
    return in_tok / 1_000_000 * p["input"] + out_tok / 1_000_000 * p["output"]


def rough_tokens(text: str) -> int:
    """API키 없는 dry-run용 거친 추정(한국어 혼합 ≈ 2.5자/토큰). 실값 아님."""
    return int(len(text) / 2.5)


def main() -> int:
    parser = argparse.ArgumentParser(description="ROI 진단 엔진 토큰비 측정 하네스")
    parser.add_argument("--model", default="sonnet",
                        help="모델 별칭(haiku/sonnet/opus) 또는 전체 ID. 기본 sonnet(엔진 主)")
    parser.add_argument("--dry-run", action="store_true",
                        help="API 호출 없이 프롬프트·샘플 로드 + 토큰 추정만(키 불요)")
    parser.add_argument("--max-tokens", type=int, default=1024, help="출력 max_tokens")
    args = parser.parse_args()

    model_id = MODEL_ALIASES.get(args.model, args.model)
    if model_id not in MODEL_PRICING_USD:
        print(f"ERROR: 미등록 모델 '{model_id}'. 단가표(MODEL_PRICING_USD)에 추가 필요.")
        return 2

    if not PROMPT_PATH.exists():
        print(f"ERROR: 프롬프트 없음 {PROMPT_PATH}")
        return 2
    if not SAMPLES_PATH.exists():
        print(f"ERROR: 샘플셋 없음 {SAMPLES_PATH}")
        return 2

    system_prompt = extract_system_prompt(PROMPT_PATH.read_text(encoding="utf-8"))
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]
    print(f"✅ 로드: 프롬프트 {len(system_prompt)}자 · 샘플 {len(samples)}건 · 모델 {model_id}")

    # ----- dry-run: 구성 검증 + 거친 토큰 추정 -----
    if args.dry_run:
        sys_tok = rough_tokens(system_prompt)
        print("\n[DRY-RUN · 거친 추정 — 실값 아님, API키로 실측하세요]")
        for s in samples:
            um = build_user_message(s)
            in_est = sys_tok + rough_tokens(um)
            print(f"  - {s['id']:14s} 입력≈{in_est:5d}tok (출력은 호출해야 측정 가능)")
        print("\n구성 정상. 실측: export ANTHROPIC_API_KEY=... 후 --dry-run 제거.")
        return 0

    # ----- 실 측정 -----
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY 미설정. export ANTHROPIC_API_KEY=sk-ant-...")
        return 1
    if anthropic is None:
        print("ERROR: 'anthropic' 패키지 필요. pip install \"anthropic>=0.40.0\"")
        return 1

    client = anthropic.Anthropic(api_key=api_key)
    rows, tot_in, tot_out, tot_cost = [], 0, 0, 0.0
    for s in samples:
        um = build_user_message(s)
        resp = client.messages.create(
            model=model_id, max_tokens=args.max_tokens,
            system=system_prompt, messages=[{"role": "user", "content": um}],
        )
        it, ot = resp.usage.input_tokens, resp.usage.output_tokens
        c = cost_usd(model_id, it, ot)
        rows.append({"id": s["id"], "input_tokens": it, "output_tokens": ot, "cost_usd": round(c, 6)})
        tot_in += it; tot_out += ot; tot_cost += c
        print(f"  - {s['id']:14s} in={it:5d} out={ot:5d} ${c:.5f}")

    n = len(rows)
    avg_cost = tot_cost / n if n else 0
    summary = {
        "model": model_id, "n_samples": n,
        "avg_cost_usd_per_diagnosis": round(avg_cost, 6),
        "total": {"input_tokens": tot_in, "output_tokens": tot_out, "cost_usd": round(tot_cost, 6)},
        "rows": rows,
        "honesty": "📐 샘플 입력 분포 기반 — 실 트래픽 분포 아님. 단위경제 분모 1차 측정값.",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    RESULTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = RESULTS_DIR / f"roi_token_cost_{args.model}_{ts}"
    base.with_suffix(".json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    md = (f"# ROI 진단 토큰비 측정 — {model_id}\n\n"
          f"> 📐 샘플 {n}건 기반 단위경제 분모 1차 측정. 실 트래픽 분포 아님.\n\n"
          f"**진단 1건 평균 비용: ${avg_cost:.5f} USD** (원/엔 환산은 BEP 계산 시 별도)\n\n"
          f"| 샘플 | in_tok | out_tok | $/건 |\n|---|---|---|---|\n"
          + "".join(f"| {r['id']} | {r['input_tokens']} | {r['output_tokens']} | ${r['cost_usd']:.5f} |\n" for r in rows)
          + f"\n생성: {summary['generated_at']}\n")
    base.with_suffix(".md").write_text(md, encoding="utf-8")

    print(f"\n진단 1건 평균: ${avg_cost:.5f} USD · 결과 → {base}.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
