#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""PoC(집중케어 스프린트) 가격 계산기 (2026-08-13 신설) — 원가 분해형.

근거: PoC 가격 P는 오래 미확정 상태였다(공수·인건비 단가·개발운용 총액 3값이
오너에게만 있음). 이 스크립트는 값을 **추정하지 않는다** — 입력이 없으면
플레이스홀더로 구조만 보여주고, 실제 값을 넣어야 실가격이 나온다.

산식(8원칙 A·B 자기적용 — 지출 분해·작업 단위):
    price = (일수 × 일당 인건비) + (개발운용 총액 ÷ 상각 고객 수)
    price_with_margin = price × (1 + 마진율)

이 산식은 strategy/2026-07-23_파트너2트랙…md 의 「공수×인건비+AI지출 연동」
로직을 그대로 따른다 — 새로 발명하지 않았다.

⚠️ 한계(정직):
  - WTP(지불 의사)는 미검증이다. 이 계산기는 **원가 기준선**만 준다 —
    시장이 이 가격을 받아들이는지는 실제 클로징으로만 안다.
  - 마진율 기본값은 임의(0%) — 오너가 판단해 넣는다.
"""
from __future__ import annotations
import argparse
import math
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass


def compute(days: float, day_rate: int, overhead_monthly: int, amort_clients: int, margin_pct: float):
    # 2026-08-13 정정(critic 적발): overhead_monthly·margin_pct가 무검증이라
    # final=0을 만들 수 있었고, 그러면 뒤에서 math.ceil(inf)가 OverflowError로 죽었다.
    if days <= 0 or day_rate <= 0 or amort_clients <= 0:
        raise ValueError("days, day_rate, amort_clients 는 0보다 커야 합니다.")
    if overhead_monthly < 0:
        raise ValueError("overhead_monthly 는 음수가 될 수 없습니다.")
    if margin_pct <= -100:
        raise ValueError("margin_pct 가 -100% 이하이면 가격이 0 이하가 됩니다.")
    labor = days * day_rate
    overhead_share = overhead_monthly / amort_clients
    base = labor + overhead_share
    final = base * (1 + margin_pct / 100)
    if final <= 0:
        raise ValueError(f"계산된 최종가가 {final:,.0f}원으로 0 이하입니다 — 입력값을 확인하세요.")
    return {
        "labor": labor, "overhead_share": overhead_share,
        "base": base, "final": final,
    }


def fmt(n: float) -> str:
    return f"{round(n):,}원"


def main() -> int:
    ap = argparse.ArgumentParser(description="PoC 가격 계산기 — 원가 분해형(8원칙 A·B 자기적용)")
    ap.add_argument("--days", type=float, help="투입 공수(일)")
    ap.add_argument("--day-rate", type=int, help="일당 인건비(원)")
    ap.add_argument("--overhead-monthly", type=int, default=0,
                     help="월 개발·운용 총액(원) — 도구·인프라·구독 등. 없으면 0")
    ap.add_argument("--amort-clients", type=int, default=1,
                     help="개발운용비를 나눌 고객 수(상각 분모). 기본 1(전액 1건에 부과)")
    ap.add_argument("--margin-pct", type=float, default=0.0, help="마진율(%%). 기본 0")
    ap.add_argument("--target-monthly-revenue", type=int, default=10_000_000,
                     help="목표 월 매출(원). 기본 1,000만원")
    args = ap.parse_args()

    print("=== PoC 가격 계산기 (원가 분해형) ===\n")

    if args.days is None or args.day_rate is None:
        print("⚠️ 실값 미입력 — 구조만 표시(플레이스홀더). 실가격은 아래 값을 채워야 나옵니다.")
        print()
        print("사용법 예:")
        print("  python scripts/roi_poc_pricing.py --days 5 --day-rate 500000 \\")
        print("      --overhead-monthly 300000 --amort-clients 3 --margin-pct 20")
        print()
        print("필요 입력 3+1:")
        print("  ① --days           투입 공수(일) — 스프린트 1건에 실제 며칠 쓰는가")
        print("  ② --day-rate       일당 인건비(원) — 본인 시급 환산의 근거")
        print("  ③ --overhead-monthly  월 개발·운용 총액(원) — 없으면 0으로 시작 가능")
        print("  ④ --amort-clients  ③을 나눌 고객 수(월 몇 건 예상하는지)")
        return 0

    # 2026-08-13 정정(critic 적발): compute()가 던지는 ValueError를 감싸지 않아
    # 비개발자 오너가 값을 잘못 넣으면 파이썬 트레이스백을 그대로 봤다.
    try:
        r = compute(args.days, args.day_rate, args.overhead_monthly, args.amort_clients, args.margin_pct)
    except ValueError as e:
        print(f"🔴 입력값 오류: {e}")
        return 1

    print(f"입력: 공수 {args.days}일 × 일당 {fmt(args.day_rate)} + "
          f"개발운용 {fmt(args.overhead_monthly)}÷{args.amort_clients}건 · 마진 {args.margin_pct}%\n")
    print(f"인건비 원가        {fmt(r['labor'])}")
    print(f"개발운용 배분 몫    {fmt(r['overhead_share'])}")
    print(f"원가 소계(마진 전)  {fmt(r['base'])}")
    print(f"★ 최종 제안가       {fmt(r['final'])}")
    print()

    # final > 0 은 compute() 에서 이미 보장(그렇지 않으면 ValueError로 위에서 빠져나감)
    clients_needed = args.target_monthly_revenue / r["final"]
    print(f"목표 월 매출 {fmt(args.target_monthly_revenue)} 달성에 필요한 건수: "
          f"약 {math.ceil(clients_needed)}건/월 (건당 {fmt(r['final'])} 기준)")
    print()
    print("⚠️ 이 가격은 원가 기준선이며 WTP 미검증(📐). 시장 수용 여부는 실제 클로징으로만 확인됩니다.")
    return 0


def selftest() -> int:
    """critic이 발견한 두 크래시 케이스가 실제로 예외 없이 처리되는지 확인."""
    ok = True

    # 케이스 1: overhead_monthly가 음수 → 정상값이면 크래시 대신 ValueError
    try:
        compute(days=5, day_rate=100, overhead_monthly=-1, amort_clients=1, margin_pct=0)
        print("❌ overhead_monthly<0 인데 예외가 안 났다")
        ok = False
    except ValueError:
        print("✅ overhead_monthly<0 → ValueError(정상)")

    # 케이스 2: margin_pct=-100 → final=0 이 될 수 있는 조건, OverflowError 없이 ValueError
    try:
        compute(days=5, day_rate=100, overhead_monthly=0, amort_clients=1, margin_pct=-100)
        print("❌ margin_pct=-100 인데 예외가 안 났다")
        ok = False
    except OverflowError:
        print("❌ OverflowError 재발(수정 안 됨)")
        ok = False
    except ValueError:
        print("✅ margin_pct=-100 → ValueError(정상, OverflowError 아님)")

    # 케이스 3: 정상 입력은 여전히 계산되는지(회귀 방지)
    r = compute(days=5, day_rate=500000, overhead_monthly=300000, amort_clients=3, margin_pct=20)
    if r["final"] > 0:
        print(f"✅ 정상 입력 계산 유지: 최종가 {r['final']:,.0f}원")
    else:
        print("❌ 정상 입력에서 final<=0")
        ok = False

    print("--- 셀프테스트 " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        raise SystemExit(selftest())
    raise SystemExit(main())
