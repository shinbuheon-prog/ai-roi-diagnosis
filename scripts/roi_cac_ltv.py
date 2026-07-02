"""CAC/LTV·무료 진단 BEP — 획득 경제 모델 (사각 C/D 해소·0원·📐).

배경: 유닛 이코노믹스가 토큰비(원가)만 → **획득비(CAC)·수명가치(LTV)·무료 진단 지속가능성(BEP)** 공백.
이 모델이 무료→②구독 퍼널의 획득 경제를 정량화. 전부 가정(📐)·실측=LP/전환/churn 게이트.

정의:
  CAC = LP 획득비 / 구독 고객 = CPC / (진단 완료율 × 구독 전환율)
  LTV = ARPA × 순마진 × 수명(월=1/월churn)
  무료 BEP(organic) = 무료 진단 토큰원가 vs 전환 기대수익(전환율 임계)
  무료 BEP(paid)    = LTV/CAC ≥ 1 (LP 유료 획득이 흑자인 전환율)

실행(0원): python scripts/roi_cac_ltv.py
"""

from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

# ── 가정(전부 📐·미실측·게이트) ──
CPC = 1000            # LP 클릭당 비용(원·검색/링크드인 📐)
COMPLETE = 0.40       # 진단 완료율(클릭→8문항 완료·📐)
ARPA = 50000          # ②구독 月 ARPA(원·②구독 doc 가설·WTP 게이트)
NET_MARGIN = 0.90     # 순마진(토큰비 $0.02087 등 차감 후·📐)
MONTHLY_CHURN = 0.04  # 월 이탈률(📐) → 수명 = 1/churn 개월
DIAG_TOKEN_COST = 200 # 무료 진단 1건 토큰 원가(≈$0.02087·정적 인프라≈0)


def won(n: float) -> str:
    return f"{round(n):,}원"


def cac(conv_rate: float) -> float:
    denom = COMPLETE * conv_rate
    return CPC / denom if denom else float("inf")


def ltv() -> float:
    lifetime_m = 1 / MONTHLY_CHURN
    return ARPA * NET_MARGIN * lifetime_m


def main() -> int:
    L = ltv()
    lifetime_m = 1 / MONTHLY_CHURN
    print("=== CAC/LTV·무료 진단 BEP (획득 경제·0원·📐) ===")
    print(f"가정(📐): CPC {won(CPC)}·완료율 {COMPLETE*100:.0f}%·ARPA {won(ARPA)}/월·순마진 {NET_MARGIN*100:.0f}%·월churn {MONTHLY_CHURN*100:.0f}%(수명 {lifetime_m:.0f}개월)\n")
    print(f"LTV = ARPA×마진×수명 = {won(L)}")
    print(f"\n{'구독 전환율':>10} | {'CAC':>12} | {'LTV/CAC':>8} | 판정(≥3 건전)")
    for cr in (0.02, 0.05, 0.10, 0.20):
        c = cac(cr)
        ratio = L / c if c else 0
        verdict = "✅건전" if ratio >= 3 else ("🟡경계" if ratio >= 1 else "🔴적자")
        print(f"{cr*100:>9.0f}% | {won(c):>12} | {ratio:>7.1f}x | {verdict}")

    # 무료 지속가능성(organic·유료 트래픽 없이 진단만): 전환 기대수익 vs 진단 토큰원가
    be_organic = DIAG_TOKEN_COST / L  # 전환율이 이 값 이상이면 무료 진단(토큰) 원가 회수
    print(f"\n무료 BEP(organic·토큰원가만): 진단 토큰 {won(DIAG_TOKEN_COST)}/건 → 전환율 {be_organic*100:.3f}% 이상이면 흑자")
    print(f"  → organic(자연유입) 무료 진단은 **거의 항상 흑자**(토큰원가 극소·전환만 나면).")
    print(f"무료 BEP(paid·LP 유료획득): LTV/CAC≥1 → 전환율 {CPC/(COMPLETE*L)*100:.3f}% 이상이면 LP 유료획득 흑자.")
    print(f"\n해석: 병목은 **무료 진단 원가(토큰)가 아니라 획득비(CAC)·전환율**. 전환율↑·CPC↓·churn↓가 레버.")
    print(f"⚠️ CPC·완료율·전환율·ARPA·churn=전부 📐 미실측(LP 집행·ARPA 인터뷰·CRM 게이트). 방향이지 실측 아님.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
