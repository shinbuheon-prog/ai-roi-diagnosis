"""ROI — L2 교육 생성 에이전트 (컨셉 §3 「무build 커스터마이징」 2번째 기둥 스캐폴드).

목적: 진단 **약축** → 생성AI가 **약축별 현장 맞춤 워크숍 모듈**을 자동 생성.
컨셉 §1의 L2(교육·무build)을 코드로 1차 구현 — PDF 워크숍의 「사전MTG 데모 선정」을
프로파일 기반 자동 생성으로 대체(별도 구축 0).

무build 시연: org 프로파일(roi_samples.json)·약축만 바꾸면 코드 변경 0으로 커리큘럼이 바뀐다.

⚠️ 정직성: 스캐폴드. 생성물=초안이며 **교육 품질 미검증**(전문가 리뷰=L2 품질 게이트=사람).
   증명하는 것 = 「약축→맞춤 모듈 자동 생성 구조가 돈다」이지 「좋은 교육」이 아니다.

실행:
    export ANTHROPIC_API_KEY=sk-ant-...
    python scripts/roi_education_generator.py --sample low-maturity --weak-axes D,F
    python scripts/roi_education_generator.py --sample mid-maturity --weak-axes E --dry-run

요구: pip install "anthropic>=0.40.0" (실 실행 시). 로직은 roi_token_cost.py 재사용.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

from roi_token_cost import (
    cost_usd, rough_tokens, MODEL_ALIASES, MODEL_PRICING_USD, SAMPLES_PATH, RESULTS_DIR,
)
from roi_multiagent_diagnose import AXES  # 8원칙 축 정의 재사용

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

AXIS_MAP = {code: (name, q) for code, name, q in AXES}


def profile_summary(sample: dict) -> str:
    return (f"주 용도={sample.get('주 용도','?')} · 비용파악={sample.get('월 AI 비용 파악','?')} · "
            f"현황: {sample.get('자유 서술','(없음)')}")


def edu_agent_system(code: str, prof: str) -> str:
    name, q = AXIS_MAP.get(code, ("?", "?"))
    return (f"당신은 AI 활용 교육 설계 에이전트다. 8원칙 진단에서 **약축 {code} {name}**"
            f"({q})로 나온 기업에, 이 약축을 메우는 **현장 맞춤 워크숍 모듈**을 설계한다.\n"
            f"기업 현황: {prof}\n"
            f"제약: 비엔지니어 대상 · 1시간 내 핸즈온 가능 · 해당 기업 업무 문맥에 밀착. "
            f"생성물은 초안(품질 미검증).\n"
            '출력 JSON만: {"axis":"X","목표":"한 줄","핸즈온":["단계1","단계2","단계3"],'
            '"맞춤예시":"이 기업 업무 문맥의 구체 예"}')


def main() -> int:
    ap = argparse.ArgumentParser(description="L2 교육 생성 에이전트 스캐폴드")
    ap.add_argument("--sample", required=True, help="roi_samples.json의 org id")
    ap.add_argument("--weak-axes", default="D,F", help="약축 콤마구분(예: D,F). 진단 출력과 연계 가정")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-tokens", type=int, default=600)
    args = ap.parse_args()

    model_id = MODEL_ALIASES.get(args.model, args.model)
    if model_id not in MODEL_PRICING_USD:
        print(f"ERROR: 미등록 모델 '{model_id}'"); return 2

    samples = {s["id"]: s for s in json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]}
    if args.sample not in samples:
        print(f"ERROR: 샘플 '{args.sample}' 없음. 가능: {list(samples)}"); return 2
    sample = samples[args.sample]
    axes = [a.strip().upper() for a in args.weak_axes.split(",") if a.strip()]
    bad = [a for a in axes if a not in AXIS_MAP]
    if bad:
        print(f"ERROR: 미정의 축 {bad}. 가능: {list(AXIS_MAP)}"); return 2

    prof = profile_summary(sample)
    print(f"✅ org={args.sample} · 약축={axes} · 모델={model_id}")
    print(f"   프로파일: {prof}")
    print("⚠️ 스캐폴드: 생성물=초안·교육 품질 미검증(전문가 리뷰=사람 게이트).")
    print(f"\n[교육 생성 계획 — 약축 {len(axes)}개 → 모듈 {len(axes)}개 자동 생성]")
    for a in axes:
        print(f"  - {a} {AXIS_MAP[a][0]} → 맞춤 워크숍 모듈 1건")

    if args.dry_run:
        sys_est = sum(rough_tokens(edu_agent_system(a, prof)) for a in axes)
        print(f"\n[DRY-RUN] 입력≈{sys_est}tok · 콜={len(axes)} (약축당 1콜)")
        print("무build 시연: --sample/--weak-axes만 바꾸면 코드 변경 0으로 커리큘럼 변경.")
        print("실측: export ANTHROPIC_API_KEY=... 후 --dry-run 제거.")
        return 0

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY 미설정."); return 1
    if anthropic is None:
        print("ERROR: pip install \"anthropic>=0.40.0\""); return 1
    client = anthropic.Anthropic(api_key=api_key)

    modules, ci, co = [], 0, 0
    for a in axes:
        resp = client.messages.create(
            model=model_id, max_tokens=args.max_tokens, system=edu_agent_system(a, prof),
            messages=[{"role": "user", "content": "위 기업에 맞는 모듈을 설계하라."}],
        )
        txt = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        try:
            mod = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
        except Exception:
            mod = {"axis": a, "_raw": txt[:200], "_parse_error": True}
        modules.append(mod); ci += resp.usage.input_tokens; co += resp.usage.output_tokens
        print(f"  - {a} 모듈 생성 (in={resp.usage.input_tokens} out={resp.usage.output_tokens})")

    c = cost_usd(model_id, ci, co)
    out = {
        "org": args.sample, "weak_axes": axes, "model": model_id,
        "cost_usd": round(c, 6), "modules": modules,
        "honesty": "스캐폴드 — 생성 커리큘럼=초안·교육 품질 미검증(전문가 리뷰 게이트=사람).",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    RESULTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    p = RESULTS_DIR / f"roi_education_{args.sample}_{ts}.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n${c:.5f} USD · 모듈 {len(modules)}개 → {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
