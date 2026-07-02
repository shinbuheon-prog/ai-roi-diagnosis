"""프로젝트 P&L 모델 — 대표 23期 스탯 프레임(프로젝트·오너·목표·売上/原価/販管費→이익률·1인당 생산성).

배경: 대표 메시지 = 업무를 「프로젝트」(ID·오너·목표)로 등록하고 売上·原価·販管費를 연결해
   이익률·1인당 생산성을 데이터로 평가. 우리 응모서·스크립트엔 이 구조가 없었음(검증 REFUTE) → 여기서 채운다.

두 용도:
  (1) 우리 신규사업 프로젝트의 津熊 등록용 P&L — **정직**: 현재 売上=0(게이트 진입 전·투자단계).
  (2) 라우팅 매출 기여 투영 — 진단→AI-Starter(본사 실 제품·月20万円〜 정액) 전환 시 본사 매출.

정직성: 매출·전환율=📐(미실측). 우리 창출 수익=②구독·④데이터(라우팅 전환=본사 매출·크레딧=0번 게이트).
   가짜 매출 입력 금지(대표 「데이터로 명확히」 = 정직 전제). 통화 원화+「N만엔」. 0원·stdlib.
실행: python scripts/roi_project_pnl.py
"""

from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

JPY_KRW = 9.5           # ¥1 ≈ 9.5원
AISTARTER_JPY = 200000   # AI-Starter 月額 20万円〜(税別·공개가·월)
AIDRIVEN_LIGHT = 500000  # AI駆動開発支援 ライト 50万円〜(1회)
AIDRIVEN_START = 1000000 # AI駆動開発支援 スターター 100万円〜(1회)

# 크레딧/레퍼럴 3안(사각 B 해소) — 라우팅 전환에서 **우리가** 받는 몫. 전부 📐·0번 게이트(본사 협의).
CREDIT_SCENARIOS = {
    "A 고정 소개료": ("전환당 정액", 100000),        # 자격화 핸드오프당 10만원(고정·리스크 낮음)
    "B %전환(초년)": ("본사 매출 %", 0.15),           # 라우팅 딜 초년 매출의 15%
    "C %+크레딧": ("매출%+AWS 크레딧", 0.25),          # 25%(적극·AWS/Bedrock 크레딧 배분 포함)
}


def won(n: float) -> str:
    return f"{round(n):,}원"


def man_en(krw: float) -> str:
    return f"{krw/JPY_KRW/10000:.1f}만엔"


def pnl(rev: float, cogs: float, sga: float, headcount: int) -> dict:
    gross = rev - cogs
    op = gross - sga
    return {
        "매출": rev, "원가": cogs, "판관비": sga, "인원": headcount,
        "매출총이익": gross, "영업이익": op,
        "영업이익률": (op / rev * 100) if rev else None,
        "1인당_매출총이익": gross / headcount if headcount else None,
    }


# (1) 우리 프로젝트 — 全社横断·투자단계(정직: 매출 0)
SELF = {
    "id": "PJT-AI-ROI진단", "owner": "(오너 지정 게이트)", "type": "全社横断 프로젝트",
    "goal": "창출 검증(진단→AI-Starter/본업 수익 시너지)",
    "rev": 0, "cogs": 0, "sga": 1_000_000, "hc": 1,   # 원가 0(0원 운영)·판관비=오너 1인 시간가치(📐)
    "nonfin_stats": ["0원 재현 13/13", "Codex v3 전항 PASS", "토큰비 1/6 실측", "외부비용 0원"],
}


def routing_projection(diag_per_month: int, close_rate: float) -> dict:
    """진단 N건/월 → AI-Starter 전환 → 본사 매출 기여(📐)."""
    conv = diag_per_month * close_rate
    honsha_krw = conv * AISTARTER_JPY * JPY_KRW   # 전환×月20万엔 환산(정액·초년 월 기준)
    return {"진단월": diag_per_month, "close율": close_rate, "전환건": conv, "본사_월매출_기여": honsha_krw}


def main() -> int:
    print("=== 프로젝트 P&L (대표 스탯 프레임·0원·📐) ===\n")

    print(f"[1] 우리 프로젝트 (津熊 등록용·정직)")
    print(f"    ID {SELF['id']} · 오너 {SELF['owner']} · 유형 {SELF['type']}")
    print(f"    목표: {SELF['goal']}")
    p = pnl(SELF["rev"], SELF["cogs"], SELF["sga"], SELF["hc"])
    margin = p["영업이익률"]
    margin_str = "N/A(매출0)" if margin is None else f"{margin:.1f}%"
    print(f"    매출 {won(p['매출'])} · 원가 {won(p['원가'])} · 판관비 {won(p['판관비'])}(오너 1인 시간·📐) · 인원 {p['인원']}")
    print(f"    → 영업이익 {won(p['영업이익'])} · 이익률 {margin_str}")
    print(f"    ⚠️ 현재 매출 0 = 투자단계(게이트 진입 전). **가짜 매출 입력 금지.**")
    print(f"    정직 평가 스탯(비재무): {' · '.join(SELF['nonfin_stats'])}")

    print(f"\n[2] 라우팅 매출 기여 투영 (진단→AI-Starter 전환·📐)")
    print(f"    AI-Starter 정액 {won(AISTARTER_JPY*JPY_KRW)}/월 ({man_en(AISTARTER_JPY*JPY_KRW)}·공개가·최소 6개월)")
    print(f"    {'진단/월':>7} | {'close율':>7} | {'전환건':>6} | {'본사 월매출 기여':>16}")
    for n, c in [(100, 0.03), (100, 0.05), (500, 0.05), (1000, 0.05)]:
        r = routing_projection(n, c)
        print(f"    {r['진단월']:>7} | {r['close율']*100:>6.0f}% | {r['전환건']:>6.0f} | {won(r['본사_월매출_기여']):>16}")
    print(f"    ⚠️ close율·진단량=📐(미실측). 본사 매출≠우리 창출(우리=②구독·④데이터). 크레딧 배분=0번 게이트.")

    print(f"\n[3] 제품 사다리별 딜 사이즈 (크로스셀/업셀·공개가·📐)")
    print(f"    저성숙 → AI-Starter {man_en(AISTARTER_JPY*JPY_KRW)}/월(정액·최소6개월)")
    print(f"    중성숙 → AI駆動개발 ライト {man_en(AIDRIVEN_LIGHT*JPY_KRW)} / スターター {man_en(AIDRIVEN_START*JPY_KRW)}(1회)")
    print(f"    고성숙 → AI駆動개발 + Claude Enterprise(업셀)")
    print(f"    예: 진단 1,000/월·전환 5% = 50건 → 사다리 배분(저60%·중30%·고10%)")
    aistarter = 50*0.6*AISTARTER_JPY*JPY_KRW
    aidriven = 50*0.3*AIDRIVEN_START*JPY_KRW
    print(f"      AI-Starter 30건×{man_en(AISTARTER_JPY*JPY_KRW)}/월 = {won(aistarter)}/월 + AI駆動개발 15건×{man_en(AIDRIVEN_START*JPY_KRW)} = {won(aidriven)}(1회·📐)")

    print(f"\n[4] 크레딧/레퍼럴 — 라우팅에서 **우리** 몫 (사각 B·📐·0번 게이트)")
    conv = 1000 * 0.05  # 예: 진단 1,000/월·close 5% = 50 전환
    honsha_month = conv * AISTARTER_JPY * JPY_KRW  # 본사 월매출 기여(AI-Starter 정액)
    print(f"    예: 진단 1,000/월·close 5% = {conv:.0f} 전환 → 본사 월매출 기여 {won(honsha_month)}")
    for name, (how, rate) in CREDIT_SCENARIOS.items():
        if rate < 1:  # % 시나리오(월 반복)
            take = honsha_month * rate
            print(f"    {name}({how} {rate*100:.0f}%): 우리 {won(take)}/월(반복)")
        else:         # 고정 소개료(전환당 1회)
            take = conv * rate
            print(f"    {name}({how} {won(rate)}): 우리 {won(take)}(1회 소개료)")
    print(f"    ⚠️ 본사 미합의 시 라우팅 우리 몫=0원. 크레딧 계약=창출 현금흐름의 전제(0번 게이트 협의 안건).")

    print(f"\n해석: 우리 프로젝트는 투자단계(매출0·정직 스탯으로 평가). 라우팅은 AI-Starter 실 정액가로")
    print(f"      매출 기여를 정량화(전환율은 close-rate A/B 게이트로 실측 필요·roi_ab_power.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
