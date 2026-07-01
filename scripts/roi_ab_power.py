"""A/B 표본·검정력 계산기 — 「표본 충분(📐)」을 구체 숫자로.

LP 헤드라인 A/B(CTR)와 close-rate A/B가 δ를 유의하게 탐지하려면 arm당 몇 건이 필요한가.
두 비율 검정(two-proportion z-test) 정규근사. α=0.05(양측)·power=0.80 기본.
0원·stdlib(math). baseline·MDE는 실제 오너/영업 데이터 전엔 📐 가정.

공식: n/arm = (z_α/2 + z_β)² · [p1(1-p1)+p2(1-p2)] / (p2-p1)²

실행: python scripts/roi_ab_power.py [--alpha 0.05 --power 0.8]
"""

from __future__ import annotations

import argparse
import math
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

# 정규 분위수(상용값) — z_{1-α/2}, z_{power}
Z_ALPHA2 = {0.05: 1.959964, 0.10: 1.644854}
Z_POWER = {0.80: 0.841621, 0.90: 1.281552}


def n_per_arm(p1: float, p2: float, za: float, zb: float) -> int:
    if p2 == p1:
        return -1
    num = (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil(num / (p2 - p1) ** 2)


def main() -> int:
    ap = argparse.ArgumentParser(description="A/B 표본·검정력(0원·📐)")
    ap.add_argument("--alpha", type=float, default=0.05, choices=[0.05, 0.10])
    ap.add_argument("--power", type=float, default=0.80, choices=[0.80, 0.90])
    args = ap.parse_args()
    za, zb = Z_ALPHA2[args.alpha], Z_POWER[args.power]
    print(f"=== A/B 표본·검정력 (α={args.alpha} 양측·power={args.power}·📐) ===")
    print("공식: n/arm = (zα/2+zβ)²·[p1(1-p1)+p2(1-p2)]/(p2-p1)²\n")

    # ① LP 헤드라인 A/B — baseline CTR × 최소탐지효과(절대 %p)
    print("① LP 헤드라인 A/B (CTR·절대 MDE) — arm당 필요 노출 수")
    print(f"{'baseline CTR':>13} | {'+1%p':>8} | {'+2%p':>8} | {'+3%p':>8}")
    for p0 in (0.02, 0.05, 0.10):
        row = [n_per_arm(p0, p0 + d, za, zb) for d in (0.01, 0.02, 0.03)]
        print(f"{p0*100:>11.0f}% | {row[0]:>8,} | {row[1]:>8,} | {row[2]:>8,}")

    # ② close-rate A/B — baseline 클로즈율 × 상대 lift δ
    print("\n② close-rate A/B (상대 lift δ) — arm당 필요 리드 수")
    print(f"{'baseline close':>14} | {'+20%':>8} | {'+30%':>8} | {'+50%':>8}")
    for c0 in (0.10, 0.20, 0.30):
        row = [n_per_arm(c0, c0 * (1 + d), za, zb) for d in (0.20, 0.30, 0.50)]
        print(f"{c0*100:>12.0f}% | {row[0]:>8,} | {row[1]:>8,} | {row[2]:>8,}")

    print("\n해석: 왼쪽·작은 효과일수록 표본 급증(비율²에 반비례). CTR은 노출, close는 리드 단위.")
    print("⚠️ baseline·MDE=📐(실 오너/영업 데이터 전). close-rate는 리드 확보=LP 트래픽 게이트에 의존.")
    print("실행 게이트: ① LP 소액 집행으로 baseline CTR 확보 → ② close-rate 표본은 CRM 조인(오너).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
