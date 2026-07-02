"""영업 창구 기대매출 모델 — AI-Scan을 「잠재수요 인입 창구」로 정량화 (실측 엣지·0원·📐).

오너 방향: AI-Scan = 본사 서비스와 **중복 아닌 영업 창구** — 잠재수요를 클래스메소드 카탈로그로
**인입**시키고 **기대 매출을 극대화**하며, **해외법인에서도 신규 매출**로 확장.

이 모델이 그 창구 가치를 정량화(실측 엣지):
  진단 트래픽 → 완료 → 자격화(SQL) → 인입(상담) → 계약  (퍼널)
  × 제품 믹스(AI-Starter/AI駆動개발/본업) × 딜사이즈 = **본사 기대매출(창구 기여)**
  우리 창출 = 크레딧(라우팅 %) + ②구독(인입 고객 일부 × ARPA)  ← 본사 매출과 **분리**(중복 방지)
  법인 합산(JP 검증 + KR 게이트) = 그룹 신규매출 기여

정직성: 퍼널율·전환·딜믹스·크레딧율·ARPA = 전부 📐(미실측·게이트). 딜사이즈=본사 공개가.
   본사 매출 ≠ 우리 창출(명확 분리). KR 재판매=미확인 게이트. 통화 원화+「N만엔」.
실행(0원): python scripts/roi_gateway_value.py
"""

from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

JPY_KRW = 9.5
# 딜사이즈(본사 공개가·원화 환산·📐 믹스 비중)
DEALS = {  # (월매출/1회, 비중, 반복?)
    "AI-Starter":     (200000 * JPY_KRW, 0.60, True),   # 月20万円·정액(반복)
    "AI駆動開発支援":  (1000000 * JPY_KRW, 0.30, False),  # スターター100万円·1회
    "본업(AWS/구축)":  (5000000, 0.10, False),            # 📐 가정 500만·1회
}
# 퍼널율(전부 📐·미실측)
COMPLETE = 0.40   # 진단 완료
SQL = 0.15        # 자격화(SQL후보)
INFLOW = 0.30     # 인입(자격화→본사 상담)
CLOSE = 0.30      # 계약(상담→성약)
CREDIT_RATE = 0.15  # 라우팅 크레딧(우리 몫·B안·📐·0번 게이트)
SUB_CONV = 0.20   # 인입 고객 중 ②구독 전환(📐)
SUB_ARPA = 50000  # ②구독 月 ARPA(원·WTP 게이트)
# 비의존 매출(CMKR 직판) — CMKR이 자기 서비스(AWS/AI 구축·거버넌스 컨설팅)로 직접 클로징=CMKR 것(HQ 크레딧 의존 아님).
CMKR_DIRECT_DEAL = 8000000  # CMKR 자기 서비스 평균 딜(원·1회·📐·재판매 라이선스 불요=자기 제품)
# ★ Members 리셀 recurring — AI 도입(Claude Enterprise via AWS Marketplace)=AWS spend=Members 경유=CMKR 마진(recurring·비의존).
MEMBERS_SPEND_MO = 2720000  # 계정당 월 spend·실 평균(89.9M÷33社·2026-07 스냅샷)·AI-Scan發 신규도 유사 가정(원·📐)
MEMBERS_MARGIN = 0.08       # 순 리셀 마진 8% = 본사 볼륨할인 13% − 고객 제공 5%(+청구대행)·담당자 확인(단가 구조)·단 recurring 물량은 N=0 게이트

ENTITIES = [("JP 本社", 1000, True), ("KR CMKR", 400, False)]  # (법인, 진단/월 📐, 검증여부)


def won(n: float) -> str:
    return f"{round(n):,}원"


def gateway(diag: int) -> dict:
    qualified = diag * COMPLETE * SQL          # 자격화 리드
    inflow = qualified * INFLOW                 # 본사 상담 인입
    closed = inflow * CLOSE                     # 계약
    honsha = sum(closed * w * d for d, w, _ in DEALS.values())  # 본사 기대매출(창구 기여)
    our_credit = honsha * CREDIT_RATE           # 우리 크레딧(라우팅)
    our_sub = inflow * SUB_CONV * SUB_ARPA      # 우리 ②구독(인입 고객 일부)
    return {"자격화": qualified, "인입": inflow, "계약": closed,
            "본사_기대매출": honsha, "우리_크레딧": our_credit, "우리_구독": our_sub,
            "우리_창출계": our_credit + our_sub}


def main() -> int:
    print("=== 영업 창구 기대매출 모델 (인입→클래스메소드→기대매출·0원·📐) ===")
    print(f"퍼널(📐): 완료 {COMPLETE*100:.0f}%·자격화 {SQL*100:.0f}%·인입 {INFLOW*100:.0f}%·계약 {CLOSE*100:.0f}% · 크레딧 {CREDIT_RATE*100:.0f}%·구독전환 {SUB_CONV*100:.0f}%\n")
    grp_honsha = grp_our = grp_direct = 0.0
    for name, diag, verified in ENTITIES:
        g = gateway(diag)
        tag = "✅검증 딜" if verified else "⚠️재판매 게이트(딜=JP 준거·미확정)"
        print(f"[{name}] 진단 {diag}/월 · {tag}")
        print(f"  자격화 {g['자격화']:.0f} → 인입 {g['인입']:.0f} → 계약 {g['계약']:.1f}")
        print(f"  ▸ 의존형(라우팅→HQ→크레딧): 본사 기대매출 {won(g['본사_기대매출'])}/월 · 우리 크레딧 {won(g['우리_크레딧'])}(HQ 합의 게이트)")
        print(f"  ▸ 우리 창출(구독): ②구독 {won(g['우리_구독'])}/월")
        grp_honsha += g['본사_기대매출']; grp_our += g['우리_창출계']
        if not verified:  # KR CMKR — 비의존(자기 서비스 직판) 옵션
            direct = g['계약'] * CMKR_DIRECT_DEAL
            print(f"  ★ 비의존형(CMKR 직판·자기 서비스): 계약 {g['계약']:.1f} × {won(CMKR_DIRECT_DEAL)} = {won(direct)}(1회·**CMKR 100% 매출**·재판매 게이트 불요)")
            grp_direct += direct
    # ★ Members 리셀 recurring(비의존 척추): 전 법인 인입 고객의 AWS+AI(Claude Enterprise) spend가 Members 경유
    total_close = sum(gateway(d)['계약'] for _, d, _ in ENTITIES)
    members_mo = total_close * MEMBERS_SPEND_MO * MEMBERS_MARGIN  # 이달 신규 전환분 recurring 마진(누적)
    print(f"\n== 그룹 합산(JP+KR·📐) ==")
    print(f"  [의존] 본사 기대매출(창구): {won(grp_honsha)}/월 · 우리 크레딧+구독: {won(grp_our)}/월(HQ 크레딧 합의 의존)")
    print(f"  [★비의존 1회] CMKR 직판(구축·컨설팅·SDR): {won(grp_direct)}(CMKR 100%·재판매 불요)")
    print(f"  [★비의존 recurring] Members 리셀(AI 도입=AWS/Claude spend×마진): 신규 {won(members_mo)}/월(누적·CMKR 100%·기존 엔진)")
    print(f"    └ 척추: AI-Scan이 AI 도입 유도→AWS spend↑→Members 리셀 마진↑(비의존·recurring). ⚠️ 8원칙 비용절감과 완만한 긴장(신뢰→도입폭↑로 상쇄).")
    print(f"\n엣지: AI-Scan=본사 서비스 **대체 아닌 창구**(진단→인입→기대매출 극대화)·법인 확장=신규매출 배가.")
    print(f"⚠️ 퍼널·전환·크레딧율·ARPA=전부 📐(close-rate A/B·ARPA·크레딧 합의 게이트)·KR 재판매=미확인·본사 매출≠우리 창출.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
