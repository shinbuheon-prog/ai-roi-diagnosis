#!/usr/bin/env python3
"""roi_runtime_gate.py — 8팀 런타임 예산 하드게이트 (H축 갭 해소·0원 스캐폴드)

배경: H팀 지적(2026-07-05) — 중앙게이트(H)가 커밋 축만 실증·**런타임 AI 호출 축 공백**.
      8팀 실제 호출(고위험 multi=9콜)을 예산·호출수 하드리밋으로 강제(초과=거부, 소프트 아님).
      = 8원칙 H(중앙게이트)를 우리 진단 엔진의 런타임에 자기적용. Portkey Model Catalog
      사상(예산 한도·초과 시 자동 만료·거부)의 자체 구현.

고도화 설계 Gate 2 우선순위 1번(8팀 실호출 전 비용 폭주 차단이 선결).

⚠️ 정직: 모의 카운터(0원 재현). 실 API 연동·실 비용은 게이트(승인 후). 단가 앵커=토큰비
   $0.02087(2026-07-01 A축 실측·single 1콜 기준)·multi=9콜은 구조 가정(📐).

사용:
  python scripts/roi_runtime_gate.py            # 데모 시나리오
  python scripts/roi_runtime_gate.py --selftest # 게이트 로직 검증
"""
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

COST_PER_CALL = 0.02087   # USD·single 1콜 실측 앵커
MULTI_CALLS = 9           # 8팀 병렬 + 부대표 취합 = 9콜(구조 가정 📐)
SINGLE_CALLS = 1


class BudgetState:
    """세션/일 단위 예산 상태(모의)."""
    def __init__(self, daily_budget_usd: float, max_calls: int):
        self.daily_budget = daily_budget_usd
        self.max_calls = max_calls
        self.spent = 0.0
        self.calls = 0

    def commit(self, cost: float, calls: int):
        self.spent += cost
        self.calls += calls


def calls_for(mode: str) -> int:
    return MULTI_CALLS if mode == "multi" else SINGLE_CALLS


def check_gate(state: BudgetState, mode: str) -> dict:
    """요청 모드를 예산·호출수 하드리밋에 통과시킬지 판정.
    반환: {allow, reason, est_cost, downgrade_to}
    - 예산/호출 초과 시 multi 요청은 single로 강등 시도 → 그것도 불가면 거부.
    """
    n = calls_for(mode)
    est = n * COST_PER_CALL
    over_budget = state.spent + est > state.daily_budget
    over_calls = state.calls + n > state.max_calls
    if not over_budget and not over_calls:
        return {"allow": True, "reason": "예산·호출 한도 내", "est_cost": est, "downgrade_to": None}
    # multi가 막히면 single로 강등 시도(F 예외라우팅 연동 — 심층 대신 경량)
    if mode == "multi":
        s_est = SINGLE_CALLS * COST_PER_CALL
        if state.spent + s_est <= state.daily_budget and state.calls + SINGLE_CALLS <= state.max_calls:
            return {"allow": True, "reason": "예산 근접 → multi를 single로 강등(하드게이트)",
                    "est_cost": s_est, "downgrade_to": "single"}
    reason = "예산 초과" if over_budget else "일일 호출수 초과"
    return {"allow": False, "reason": f"{reason} → 거부(하드게이트)", "est_cost": est, "downgrade_to": None}


def route_with_gate(rule_score: int, state: BudgetState) -> dict:
    """route_mode 사상(룰점수<40=multi 승급) + 런타임 게이트.
    실제 호출 대신 게이트 판정만(모의). commit은 allow 시에만.
    """
    mode = "multi" if rule_score < 40 else "single"
    g = check_gate(state, mode)
    final = g["downgrade_to"] or (mode if g["allow"] else "denied")
    if g["allow"]:
        state.commit(g["est_cost"], calls_for(final))
    return {"requested": mode, "final": final, **g,
            "budget_left": round(state.daily_budget - state.spent, 4)}


def _selftest() -> int:
    # 넉넉한 예산: 고위험(multi) 통과
    s = BudgetState(daily_budget_usd=1.0, max_calls=100)
    r = route_with_gate(20, s)                      # 룰점수 20 < 40 → multi
    assert r["requested"] == "multi" and r["final"] == "multi", r
    assert s.calls == MULTI_CALLS, s.calls

    # 저위험: single
    r2 = route_with_gate(70, s)
    assert r2["final"] == "single", r2

    # 예산 소진 직전: multi 요청 → single 강등
    tight = BudgetState(daily_budget_usd=COST_PER_CALL * 5, max_calls=100)
    r3 = route_with_gate(10, tight)                 # multi(9콜)=예산 초과 → 강등
    assert r3["downgrade_to"] == "single" and r3["final"] == "single", r3

    # 완전 소진: 거부
    dead = BudgetState(daily_budget_usd=0.0, max_calls=0)
    r4 = route_with_gate(10, dead)
    assert r4["allow"] is False and r4["final"] == "denied", r4

    # 호출수 상한 hard cap
    capped = BudgetState(daily_budget_usd=100.0, max_calls=5)
    r5 = route_with_gate(10, capped)                # multi 9콜 > 5 → 강등 single(1<=5)
    assert r5["final"] == "single", r5
    print("✅ selftest PASS — multi 통과·single 라우팅·예산근접 강등·완전소진 거부·호출상한 강등")
    return 0


def render_demo() -> str:
    o = ["# 8팀 런타임 예산 하드게이트 데모 (H축·0원 모의)", ""]
    o.append(f"> 단가 앵커 ${COST_PER_CALL}/콜 · multi={MULTI_CALLS}콜 · single={SINGLE_CALLS}콜 (📐 구조 가정)")
    o.append("")
    # 일일 예산 $0.30·호출 50 시나리오: 고위험 요청 연속 유입
    state = BudgetState(daily_budget_usd=0.30, max_calls=50)
    scores = [15, 22, 8, 70, 12, 30, 5, 65, 18, 9, 11, 7, 25, 3, 88]
    o.append(f"일일 예산 ${state.daily_budget} · 호출 상한 {state.max_calls} · 유입 {len(scores)}건")
    o.append("")
    o.append("| # | 룰점수 | 요청 | 최종 | 사유 | 잔여예산$ |")
    o.append("|---|:-----:|------|------|------|:--------:|")
    for i, sc in enumerate(scores, 1):
        r = route_with_gate(sc, state)
        o.append(f"| {i} | {sc} | {r['requested']} | **{r['final']}** | {r['reason']} | {r['budget_left']} |")
    o.append("")
    o.append(f"→ 소진: ${round(state.spent,4)} / ${state.daily_budget} · 호출 {state.calls}/{state.max_calls}")
    o.append("핵심: 예산 근접 시 multi를 자동 강등(F 라우팅), 완전 소진 시 거부 — **런타임 폭주 차단**(H 자기적용).")
    return "\n".join(o)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        return _selftest()
    print(render_demo())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
