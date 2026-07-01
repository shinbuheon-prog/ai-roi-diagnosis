"""수익모델 설계 에이전트 — 진단 결과 → org별 수익경로(진단/교육/컨설팅/SaaS) 추천.

기존 수익화 설계(L1 무료진단·L2 교육/②구독·L3 컨설팅·④데이터)를 **실행 로직**으로 응축.
rule_diagnose(0토큰) 재사용 → org 성숙도·약축·치명축으로 수익경로·tier·가격앵커 산출.

⚠️ 정직성: **휴리스틱·📐**. tier/가격은 본사 tier(스탠다드 無料/비즈니스 $2,000월/
   엔터프라이즈 커스텀) 앵커일 뿐 우리 확정 아님. 정확도·전환율 미검증(ARPA·close-rate 게이트).
   신규 수익=②상시구독·④데이터만(one-off 진단/컨설팅=본사 중복→핸드오프).

실행(0원): python scripts/roi_revenue_model.py
"""

from __future__ import annotations

import json
import sys

from roi_multiagent_diagnose import rule_diagnose, AXIS_NAME, SAMPLES_PATH

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass


def revenue_model(d: dict) -> dict:
    """진단 출력 → 수익경로 설계(휴리스틱·📐)."""
    score = d["total_pct"]
    ax = d["axis_scores"]
    weak = [l["axis"] for l in d["leaks_top2"]]
    critical = any(ax.get(a, 5) == 0 for a in ("H", "F"))  # 중앙게이트·예외라우팅 부재=고위험 거버넌스

    if score < 40:            # ROI 위험 — 기초 결여·다약축
        path = ["L1 진단(무료·본사 핸드오프)", "L2 교육(약축 기초 역량)", "②상시 거버넌스 구독"]
        if critical:
            path.append("L3 컨설팅/PoC(고위험 거버넌스=본사 전달)")
        primary, tier = "L2 교육 + ②구독", "비즈니스(→필요시 엔터프라이즈)"
    elif score < 60:          # 주의 — 부분 성숙
        path = ["L1 진단(무료)", "L2 교육(약축별 맞춤 워크숍)", "②상시 거버넌스 구독"]
        primary, tier = "L2 교육 + ②구독", "비즈니스"
    else:                     # 양호~우수 — 이미 성숙
        path = ["L1 진단(무료)", "④데이터 벤치마크(동향)", "②경량 모니터링 구독"]
        primary, tier = "④데이터 + 경량 ②구독", "스탠다드~비즈니스"

    return {
        "maturity": d["grade"], "score": score,
        "weak_axes": [f"{a}·{AXIS_NAME.get(a,'')}" for a in weak],
        "revenue_path": path, "primary_offering": primary,
        "tier_anchor": tier + " (📐·본사 tier 앵커)",
        "new_revenue": "②상시구독·④데이터 (one-off 진단/컨설팅=본사 핸드오프)",
        "note": "휴리스틱·가격/전환 미검증(ARPA·close-rate 게이트)",
    }


def main() -> int:
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]
    print("=== 수익모델 설계 에이전트 (0원·룰 재사용·📐) ===")
    out = []
    for s in samples:
        d = rule_diagnose(s)
        r = revenue_model(d)
        print(f"\n▶ {s['id']} — {r['maturity']}({r['score']}%) · 약축 {', '.join(r['weak_axes'])}")
        print("  경로: " + " → ".join(r["revenue_path"]))
        print(f"  주력: {r['primary_offering']} · tier {r['tier_anchor']}")
        print(f"  신규수익: {r['new_revenue']}")
        out.append({"id": s["id"], **r})
    print("\n⚠️ 휴리스틱·📐 — 수익경로/tier/가격은 설계 가설. 확정=ARPA·close-rate·실데이터(게이트).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
