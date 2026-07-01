"""단위경제 계산기 — Bedrock(API) 비용 vs 구독 매출 마진·BEP.

「본사 Bedrock 위에서 돌리면 비용 발생 → 비용을 넘어설 매출 구조」를 계산 가능하게.
Tier-0(0원 룰)이 대부분·Tier-2(메터링)는 라우팅으로 희소 → 구독료가 Bedrock 비용을
넘는지 산출. 시뮬 에스컬레이션율·토큰비 하네스 추정을 입력 가정으로 사용.

⚠️ 정직성: 전부 **가정(📐)**. 확정값 = 토큰비 실측(API키)·ARPA 청취(大森さん)·
   실 재진단 빈도. 본 계산기는 **구조가 비용을 넘는가**를 보는 도구이지 예측 아님.

실행(0원): python scripts/roi_unit_economics.py --arpa 50000 --orgs 100
"""

from __future__ import annotations

import argparse
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass


def main() -> int:
    ap = argparse.ArgumentParser(description="단위경제: Bedrock 비용 vs 구독 매출(📐)")
    ap.add_argument("--arpa", type=int, default=50000, help="월 구독료/org(원·📐·ARPA 청취 전 가정)")
    ap.add_argument("--escalation", type=float, default=0.155, help="Tier-2 에스컬레이션율(시뮬 0.155)")
    ap.add_argument("--tier2-usd", type=float, default=0.02087, help="Tier-2 진단 1회 비용($·실측 2026-07-01 single 1콜=$0.02087·multi 9콜≈$0.19)")
    ap.add_argument("--rediag", type=int, default=4, help="월 재진단 횟수/org(상시 구독·📐)")
    ap.add_argument("--orgs", type=int, default=100, help="구독 org 수")
    ap.add_argument("--usd-krw", type=int, default=1350, help="USD→원 환율(📐)")
    a = ap.parse_args()

    # per-org 월간
    tier2_calls = a.rediag * a.escalation                      # Tier-2로 가는 재진단 수
    cost_org = tier2_calls * a.tier2_usd * a.usd_krw           # Bedrock 비용(원)
    margin_org = a.arpa - cost_org
    margin_pct = margin_org / a.arpa * 100 if a.arpa else 0
    bep_calls = a.arpa / (a.tier2_usd * a.usd_krw)             # 구독료를 소진하는 Tier-2 콜 수

    # 전체
    rev = a.orgs * a.arpa
    cost = a.orgs * cost_org
    margin = rev - cost

    won = lambda x: f"{round(x):,}원"
    print("=== 단위경제: Bedrock 비용 vs 구독 매출 (📐 가정) ===")
    print(f"가정: ARPA {won(a.arpa)}/월 · 에스컬 {a.escalation*100:.1f}% · Tier-2 ${a.tier2_usd}/회 · "
          f"재진단 {a.rediag}회/월 · org {a.orgs} · ${1}={a.usd_krw}원")
    print(f"\n[org 1개/월]")
    print(f"  Tier-2 콜 = {tier2_calls:.2f}회 · Bedrock 비용 = {won(cost_org)} · 구독 {won(a.arpa)}")
    print(f"  마진 = {won(margin_org)} ({margin_pct:.1f}%)")
    print(f"  BEP: Tier-2 {bep_calls:.0f}회/월까지 흑자(현 {tier2_calls:.1f}회 → 여유 {bep_calls/max(tier2_calls,0.01):.0f}배)")
    print(f"\n[전체 {a.orgs} org/월]")
    print(f"  매출 {won(rev)} · Bedrock 비용 {won(cost)} · 마진 {won(margin)} ({margin/rev*100:.1f}%)")
    print(f"\n구조 판정: {'✅ 비용 초과 매출(구독>>Bedrock)' if margin_org>0 else '🔴 비용 초과(구독<Bedrock)'} "
          f"— Tier-0 0원 디폴트라 Tier-2 희소 시 마진 방어.")
    print("⚠️ 📐 — ARPA·Tier-2 실비용·재진단 빈도 실측 시 확정(토큰비·ARPA 게이트).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
