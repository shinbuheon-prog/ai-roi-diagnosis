"""ROI — 검증 시뮬레이션 (하이브리드 알고리즘·최적화 프레임워크의 거동 검증).

목적: 실데이터 N=0(콜드스타트)에서, **합성 org 프로파일 몬테카를로**로 엔진 거동을
0토큰(Tier-0 룰)으로 대규모 검증·투영한다. 「검증 시뮬레이션 수행」 관점의 구현.

검증하는 것(O) / 안 하는 것(X):
- O 엔진 거동: 점수 분포·등급 분포·약축 빈도·**라우팅 에스컬레이션율**(최적화 지표).
- O 비용 투영: Tier-0=0원, 에스컬레이션분만 Tier-2(📐 토큰 추정)로 **규모별 비용 투영**.
- X 진단 **정확도**(일치율): 골든셋 vs 전문가 합의 필요(Phase2). 시뮬은 정확도를 못 잰다.
- X 실 **수요 분포**: 합성=균등 가정(📐). 실 트래픽 분포 아님.

실행(0토큰·API 불요):
    python scripts/roi_simulate.py --n 2000 --scale 10000
    python scripts/roi_simulate.py --n 5000 --seed 7

요구: 표준 라이브러리만. 엔진 로직은 roi_multiagent_diagnose / roi_token_cost 재사용.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from datetime import datetime, timezone

from roi_multiagent_diagnose import (
    rule_diagnose, route_mode, FIELD_AXIS, axis_agent_system,
)
from roi_token_cost import (
    build_user_message, cost_usd, rough_tokens, MODEL_ALIASES, MODEL_PRICING_USD,
)

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

USES = ["생성", "분류", "요약", "검색", "에이전트", "코드"]


def synth(rng: random.Random) -> dict:
    """합성 org 프로파일(균등 가정·📐). 각 enum 필드를 무작위 선택."""
    s = {"주 용도": rng.choice(USES), "자유 서술": ""}
    for field, (_axis, opts) in FIELD_AXIS.items():
        s[field] = rng.choice(opts)
    s["가치 측정"] = rng.choice(FIELD_AXIS["가치 측정"][1])  # 명시(FIELD_AXIS에 포함)
    return s


def multi_cost_est(sample: dict, model_id: str) -> float:
    """에스컬레이션(multi 9콜) 1건 비용 📐 추정 — dry-run 토큰 추정 × 단가.
    입력=8축+집계, 출력=축당 ~150 + 집계 ~300 가정(미실측·📐)."""
    sysA = rough_tokens(axis_agent_system("A", "지출 분해", "x"))
    um = rough_tokens(build_user_message(sample))
    in_tok = 8 * (sysA + um) + (200 + um)
    out_tok = 8 * 150 + 300  # 📐 가정
    return cost_usd(model_id, in_tok, out_tok)


def main() -> int:
    ap = argparse.ArgumentParser(description="ROI 검증 시뮬레이션(0토큰·몬테카를로)")
    ap.add_argument("--n", type=int, default=2000, help="합성 프로파일 수")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--scale", type=int, default=10000, help="비용 투영 대상 진단 건수")
    ap.add_argument("--model", default="sonnet", help="에스컬레이션 Tier-2 단가 기준")
    ap.add_argument("--sweep", action="store_true", help="라우팅 임계 정책별 비용 vs 고위험 커버리지 곡선")
    ap.add_argument("--sdr", action="store_true", help="AI-SDR 효율 시뮬(자동 자격화 vs 사람 SDR rep-hour)")
    ap.add_argument("--sdr-minutes", type=int, default=20, help="사람 SDR 1건 자격화 소요(분·📐 가정)")
    args = ap.parse_args()

    model_id = MODEL_ALIASES.get(args.model, args.model)
    if model_id not in MODEL_PRICING_USD:
        print(f"ERROR: 미등록 모델 '{model_id}'"); return 2
    rng = random.Random(args.seed)

    buckets = {"0-20": 0, "20-40": 0, "40-60": 0, "60-80": 0, "80-100": 0}
    grades, weak_freq, totals = {}, {}, []
    escalated, esc_cost = 0, 0.0
    pop = []                            # (sample, diagnosis, multi_cost_est) — sweep 재사용
    for _ in range(args.n):
        s = synth(rng)
        d = rule_diagnose(s)            # Tier-0 0토큰
        mc = multi_cost_est(s, model_id)
        pop.append((s, d, mc))
        t = d["total_pct"]; totals.append(t)
        b = ("0-20" if t < 20 else "20-40" if t < 40 else "40-60" if t < 60
             else "60-80" if t < 80 else "80-100")
        buckets[b] += 1
        grades[d["grade"]] = grades.get(d["grade"], 0) + 1
        for w in d["leaks_top2"]:
            weak_freq[w["axis"]] = weak_freq.get(w["axis"], 0) + 1
        if route_mode(s)[0] == "multi":
            escalated += 1
            esc_cost += mc

    n = args.n
    esc_rate = escalated / n
    avg_esc_cost = esc_cost / escalated if escalated else 0.0
    totals.sort()
    p = lambda q: totals[min(int(q * n), n - 1)]
    proj_cost = args.scale * esc_rate * avg_esc_cost  # Tier-0=$0, 에스컬레이션분만

    print(f"=== ROI 검증 시뮬레이션 (n={n}·seed={args.seed}·0토큰) ===")
    print(f"점수 분포  mean={sum(totals)/n:.1f}% · p25={p(.25)} p50={p(.5)} p75={p(.75)}")
    print("히스토그램 " + " ".join(f"{k}:{v}" for k, v in buckets.items()))
    print("등급      " + " ".join(f"{k}:{v}" for k, v in sorted(grades.items())))
    print("약축 빈도 " + " ".join(f"{k}:{v}" for k, v in sorted(weak_freq.items(), key=lambda kv: -kv[1])))
    print(f"\n[최적화 지표] 라우팅 에스컬레이션율 = {esc_rate*100:.1f}% (→Tier-2 multi)")
    print(f"[비용 투영 📐] 규모 {args.scale:,}건: Tier-0 $0 + 에스컬레이션 {int(args.scale*esc_rate):,}건 "
          f"× ~${avg_esc_cost:.5f} = **~${proj_cost:.2f}** ({model_id} 단가·토큰 가정 📐)")
    print("⚠️ 시뮬은 거동·비용 투영. 정확도(일치율)·실수요 분포는 미검증(골든셋·실트래픽 필요).")

    sweep_out = None
    if args.sweep:
        hi = [q for q in pop if q[1]["total_pct"] < 40]   # 고위험 프록시(룰점수<40·정확도 미검증)
        policies = {
            "OR(구정책)": lambda s, d: s.get("월 AI 비용 파악") == "측정 안 함" or s.get("모델 호출 통제") == "제각각",
            "AND(엄격)": lambda s, d: s.get("월 AI 비용 파악") == "측정 안 함" and s.get("모델 호출 통제") == "제각각",
            "가시성만": lambda s, d: s.get("월 AI 비용 파악") == "측정 안 함",
            "점수<30": lambda s, d: d["total_pct"] < 30,
            "점수<40(채택)": lambda s, d: d["total_pct"] < 40,
            "점수<50": lambda s, d: d["total_pct"] < 50,
        }
        print("\n[임계 최적화 — 정책별 비용 vs 고위험 커버리지 (0토큰 sweep)]")
        print(f"  {'정책':10s} {'에스컬%':>7s} {'1만건$📐':>9s} {'고위험recall':>11s}")
        sweep_out = {}
        for name, fn in policies.items():
            esc = [q for q in pop if fn(q[0], q[1])]
            rate = len(esc) / len(pop)
            cost = args.scale * rate * (sum(q[2] for q in esc) / len(esc) if esc else 0)
            recall = (sum(1 for q in esc if q[1]["total_pct"] < 40) / len(hi)) if hi else 0
            print(f"  {name:10s} {rate*100:6.1f}% {cost:8.0f} {recall*100:10.1f}%")
            sweep_out[name] = {"esc_rate": round(rate, 4), "proj_cost_usd": round(cost, 2),
                               "high_risk_recall": round(recall, 4)}
        print("  ※ 고위험=룰점수<40 프록시(정확도 미검증). 최적=고위험 recall↑ & 비용↓ 균형점.")

    out = {
        "n": n, "seed": args.seed, "scale": args.scale, "model": model_id,
        "score": {"mean": round(sum(totals)/n, 1), "p25": p(.25), "p50": p(.5), "p75": p(.75)},
        "histogram": buckets, "grades": grades, "weak_axis_freq": weak_freq,
        "routing_escalation_rate": round(esc_rate, 4),
        "cost_projection_usd": round(proj_cost, 2),
        "assumptions": "합성=균등 분포(📐)·Tier-2 토큰 가정(📐). 거동·비용 투영이지 정확도/실수요 검증 아님.",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    sdr_out = None
    if args.sdr:
        vc = {}
        for _s, d, _mc in pop:
            v = d["sdr"]["verdict"]; vc[v] = vc.get(v, 0) + 1
        hot = vc.get("SQL후보", 0) / n
        manual_hours = args.scale * args.sdr_minutes / 60  # 사람 SDR이 전수 자격화 시
        print("\n[AI-SDR 효율 시뮬 📐 — 자동 자격화 vs 사람 SDR]")
        print("자격화 분포 " + " ".join(f"{k}:{v}({v/n*100:.0f}%)" for k, v in vc.items()))
        print(f"규모 {args.scale:,}건: 사람 전수 자격화 ≈ {manual_hours:,.0f} rep-hour"
              f"(@{args.sdr_minutes}분/건 📐) → 자동=0h → **절감 {manual_hours:,.0f}h**")
        print(f"인간 즉시터치 = SQL후보 {hot*100:.0f}%만(나머지 자동 너처링/적재) → 인력 부하 약 {(1-hot)*100:.0f}%↓")
        print("⚠️ 자격화 정확도 미검증(휴리스틱)·수기 분/건=가정. 거동·효율 투영(📐).")
        sdr_out = {"verdict_dist": vc, "scale": args.scale,
                   "manual_qual_hours_saved": round(manual_hours, 0),
                   "human_touch_rate": round(hot, 4),
                   "assumption": f"수기 자격화 {args.sdr_minutes}분/건(📐)·자격화 정확도 미검증"}

    if sweep_out:
        out["threshold_sweep"] = sweep_out
    if sdr_out:
        out["sdr_efficiency"] = sdr_out
    from roi_token_cost import RESULTS_DIR
    RESULTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    pth = RESULTS_DIR / f"roi_simulate_{args.seed}_{ts}.json"
    pth.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n→ {pth}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
