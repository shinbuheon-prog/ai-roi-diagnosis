"""ROI — L2 교육 생성 에이전트 (컨셉 §3 「무build 커스터마이징」 2번째 기둥).

진단 약축 → 생성AI가 **약축별 현장 맞춤 워크숍 모듈** 자동 생성.
컨셉 §1 L2(교육·무build)을 코드로 구현. PDF 워크숍의 「사전MTG 데모 선정」을
프로파일 기반 자동 생성으로 대체(별도 구축 0).

비용 억제(컨셉 §3.5):
- **Tier-1 ollama(디폴트)**: 로컬 모델(localhost:11434) = 외부 미터링 0·마진 0.
- Tier-2 api: 미터링 API(고품질 필요 시).

체이닝: --from-diagnosis 로 진단 JSON(roi_rules_*.json)에서 약축 자동 추출
→ 진단(Tier-0 0토큰) → 교육(Tier-1 로컬 0마진) 풀 파이프가 외부비용 0.

⚠️ 정직성: 스캐폴드. 생성물=초안·교육 품질 미검증(전문가 리뷰=사람 게이트).
   증명 = 「약축→맞춤 모듈 자동 생성 구조가 돈다」이지 「좋은 교육」이 아니다.

실행:
    python scripts/roi_education_generator.py --sample low-maturity --from-diagnosis scripts/_results/roi_rules_*.json
    python scripts/roi_education_generator.py --sample mid --weak-axes E --dry-run
    (ollama 미구동 시 --provider api + ANTHROPIC_API_KEY, 또는 로컬 ollama 起動)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

from roi_token_cost import (
    cost_usd, MODEL_ALIASES, MODEL_PRICING_USD, SAMPLES_PATH, RESULTS_DIR,
)
from roi_multiagent_diagnose import AXES

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

AXIS_MAP = {code: (name, q) for code, name, q in AXES}
OLLAMA_HOST = "http://localhost:11434"


def profile_summary(s: dict) -> str:
    return (f"주 용도={s.get('주 용도','?')} · 비용파악={s.get('월 AI 비용 파악','?')} · "
            f"현황: {s.get('자유 서술','(없음)')}")


def edu_prompt(code: str, prof: str) -> str:
    name, q = AXIS_MAP.get(code, ("?", "?"))
    return (f"당신은 AI 활용 교육 설계 에이전트다. 8원칙 진단에서 **약축 {code} {name}**"
            f"({q})로 나온 기업에, 이 약축을 메우는 현장 맞춤 워크숍 모듈을 설계한다.\n"
            f"기업 현황: {prof}\n"
            f"제약: 비엔지니어 대상·1시간 내 핸즈온·해당 기업 업무 문맥. 생성물은 초안.\n"
            '출력은 JSON만: {"axis":"X","목표":"한 줄","핸즈온":["단계1","단계2","단계3"],'
            '"맞춤예시":"이 기업 업무 문맥의 구체 예"}')


def parse_json(txt: str, axis: str) -> dict:
    try:
        return json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
    except Exception:
        return {"axis": axis, "_raw": txt[:200], "_parse_error": True}


def ollama_generate(prompt: str, model: str) -> str:
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    req = urllib.request.Request(OLLAMA_HOST + "/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())["response"]


def main() -> int:
    ap = argparse.ArgumentParser(description="L2 교육 생성 에이전트(Tier-1 로컬 0마진 디폴트)")
    ap.add_argument("--sample", required=True, help="roi_samples.json의 org id(프로파일·체이닝 키)")
    ap.add_argument("--weak-axes", default="D,F", help="약축 콤마구분(--from-diagnosis 없을 때)")
    ap.add_argument("--from-diagnosis", help="진단 JSON 경로 → 약축 자동 추출(체이닝)")
    ap.add_argument("--provider", choices=["ollama", "api"], default="ollama",
                    help="ollama=로컬 0마진(디폴트·Tier-1) / api=미터링(Tier-2)")
    ap.add_argument("--ollama-model", default="llama3.1")
    ap.add_argument("--model", default="sonnet", help="(--provider api) Anthropic 모델")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-tokens", type=int, default=600)
    args = ap.parse_args()

    samples = {s["id"]: s for s in json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]}
    if args.sample not in samples:
        print(f"ERROR: 샘플 '{args.sample}' 없음. 가능: {list(samples)}"); return 2
    sample = samples[args.sample]

    # 약축 결정: 체이닝(진단 출력) 우선
    if args.from_diagnosis:
        dj = json.loads(Path(args.from_diagnosis).read_text(encoding="utf-8"))
        res = next((r for r in dj.get("results", []) if r["id"] == args.sample), None)
        if not res:
            print(f"ERROR: 진단 JSON에 '{args.sample}' 결과 없음"); return 2
        axes = [l["axis"] for l in res.get("leaks_top2", [])] or \
               sorted(res.get("axis_scores", {}), key=lambda k: res["axis_scores"][k])[:2]
        src = f"체이닝←{Path(args.from_diagnosis).name}"
    else:
        axes = [a.strip().upper() for a in args.weak_axes.split(",") if a.strip()]
        src = "수동 --weak-axes"
    bad = [a for a in axes if a not in AXIS_MAP]
    if bad:
        print(f"ERROR: 미정의 축 {bad}"); return 2

    prof = profile_summary(sample)
    print(f"✅ org={args.sample} · 약축={axes} ({src}) · provider={args.provider}")
    print(f"   프로파일: {prof}")
    print("⚠️ 스캐폴드: 생성물=초안·교육 품질 미검증(전문가 리뷰=사람 게이트).")
    for a in axes:
        print(f"   - {a} {AXIS_MAP[a][0]} → 맞춤 모듈 1건")

    if args.dry_run:
        cost = "0원(로컬)" if args.provider == "ollama" else "미터링(API)"
        print(f"\n[DRY-RUN] 콜={len(axes)}(약축당 1) · 비용={cost}")
        print("무build 시연: --sample/--from-diagnosis만 바꾸면 코드 변경 0.")
        return 0

    # ----- 실 실행 -----
    modules = []
    if args.provider == "ollama":
        try:
            for a in axes:
                txt = ollama_generate(edu_prompt(a, prof), args.ollama_model)
                modules.append(parse_json(txt, a))
                print(f"  - {a} 모듈 생성(ollama·로컬·0마진)")
            cost_usd_val = 0.0
        except urllib.error.URLError as e:
            print(f"ERROR: 로컬 ollama({OLLAMA_HOST}) 연결 실패 — {e}\n"
                  f"   → ollama 起動(ollama serve) 후 재실행, 또는 --provider api 사용.")
            return 1
    else:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key or anthropic is None:
            print("ERROR: --provider api 는 ANTHROPIC_API_KEY + anthropic 패키지 필요."); return 1
        client = anthropic.Anthropic(api_key=api_key)
        model_id = MODEL_ALIASES.get(args.model, args.model)
        ci, co = 0, 0
        for a in axes:
            resp = client.messages.create(model=model_id, max_tokens=args.max_tokens,
                                           messages=[{"role": "user", "content": edu_prompt(a, prof)}])
            txt = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
            modules.append(parse_json(txt, a)); ci += resp.usage.input_tokens; co += resp.usage.output_tokens
            print(f"  - {a} 모듈 생성(api·미터링)")
        cost_usd_val = round(cost_usd(model_id, ci, co), 6)

    out = {"org": args.sample, "weak_axes": axes, "axes_source": src, "provider": args.provider,
           "cost_usd": cost_usd_val, "modules": modules,
           "honesty": "스캐폴드 — 생성물 초안·교육 품질 미검증(전문가 리뷰 게이트=사람).",
           "generated_at": datetime.now(timezone.utc).isoformat()}
    RESULTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    p = RESULTS_DIR / f"roi_education_{args.sample}_{ts}.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n비용 ${cost_usd_val:.5f}({'로컬 0마진' if args.provider=='ollama' else 'API'}) · 모듈 {len(modules)}개 → {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
