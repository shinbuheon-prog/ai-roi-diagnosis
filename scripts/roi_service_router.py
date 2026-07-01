"""지능형 수익 라우터 — 진단(약축·업종) → 사례 매칭 + 본사 전 서비스 연계.

키 메시지: 「AI 진단 → 자동 사례 전달 → 니즈별 본사 전 카탈로그(AWS·데이터·Claude·IS·
SaaS도입 등) 연계 = 지능형 수익 라우터」. 우리는 단일 서비스를 팔지 않고 **맞는 걸로 보낸다**.

rule_diagnose(0토큰) 재사용 → 약축·업종·성숙도로 (a)관련 본사 서비스 (b)사례 카테고리
(c)우리 독립 수익(②④)을 산출.

⚠️ 정직성: 휴리스틱·📐. **사례 전달=본사 cases 경로 딥링크 재사용**(우리 DB 재구축 불요·WebFetch 검증).
   크레딧 배분=0번 게이트×N 서비스. 우리 독립 수익=②상시구독·④데이터만(라우팅=본사 전환·크레딧).

실행(0원): python scripts/roi_service_router.py
"""

from __future__ import annotations

import json
import sys

from roi_multiagent_diagnose import rule_diagnose, AXIS_NAME, SAMPLES_PATH

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

# 본사 사례 taxonomy (classmethod.jp/cases — 業種 15·サービス 8+). 진단→事例 필터 딥링크.
INDUSTRY_TO_GYOSHU = {
    "IT_SW": "IT・インターネット", "FIN": "金融", "MFG": "機械・自動車",
    "RETAIL": "小売", "MED": "医療・ヘルスケア", "PUBLIC": "公共機関・公共サービス", "ETC": "全業種",
}
# 딥링크 경로(classmethod.jp/cases — 경로 기반 필터·WebFetch 확인). None=미확인→전체 폴백.
INDUSTRY_PATH = {  # ✅전 15 業種 확인(WebFetch)·우리 enum 6종 전부 검증
    "IT_SW": "industry/internet", "FIN": "industry/finance", "MFG": "industry/machinery",
    "RETAIL": "industry/retail", "MED": "industry/medicalcare", "PUBLIC": "industry/publicservice",
    "ETC": None,
}
SERVICE_PATH = {  # ✅검증 경로(category: aws/data-analytics/ai/organization · service: costcut/security/devops/insource)
    "データ分析": "category/data-analytics", "データ基盤構築": "category/data-analytics",
    "AI": "category/ai", "生成AI技術支援": "category/ai",
    "AI・ガバナンス": "service/security", "CCoE構築支援": "category/organization",
    "組織支援": "category/organization",
    "AWSコンサルティング": "category/aws", "AWS": "category/aws", "運用代行": "service/devops",
    "AWSコスト最適化": "service/costcut",
    # 2026-07 최신 상품(신규 수익 엔드포인트)
    "Members Cost Explorer": "service/costcut", "生成AI総合支援": "category/ai",
    "Claude導入・活用支援": "category/ai", "セキュアアカウント": "service/security",
    "CCoE総合支援": "category/organization",
    "AI-Starter": "category/ai",  # 본사 실 제품(멀티모델 챗·앱호스팅·MCP)·스크린샷 확인 2026-07-01
    "AI駆動開発支援": "category/ai",  # 본사 실 제품(생성AI 개발 가속·Claude Code/Kiro/Copilot)·라이트50万/스타터100万/엔터 要相談
}

# 검증된 서비스 페이지 딥링크(WebFetch 확인 2026-07-01) — 제품 사다리 안내용.
SERVICE_PAGE = {
    "AI-Starter": "https://classmethod.jp/services/generative-ai/ai-starter/",  # ✅확인
    "AI駆動開発支援": "https://classmethod.jp/services/aidd/",                     # ✅확인(가격 정합)
    "AI駆動インフラ開発": "https://classmethod.jp/aws/services/aidd-infra/",       # ✅확인(보너스)
    # 데이터/ML 트랙(병렬 진단·본사 실 제품·WebFetch 확인 2026-07-01) — AI-Scan과 다른 렌즈(데이터 적합성)
    "データ初期診断": "https://classmethod.jp/services/machine-learning/data-assessment/",  # ✅ML 전 데이터 진단→레포트→유상 서포트
    "機械学習モデル活用": "https://classmethod.jp/services/machine-learning/",              # ✅SageMaker·Personalize·Forecast 등
}

# 정직 라우팅(검증 R1 반영): **측정 기반**(8원칙→AI-Starter/본업)과 **목표 기반**(명시 입력 시만) 분리.
# 8원칙은 AI 운영 비용 거버넌스만 측정 → 개발/데이터/ML 니즈는 성숙도로 추정 금지·목표 입력 있을 때만 안내.
GOAL_SERVICES = {
    "dev":  ("AI駆動開発支援(ライト50万/スターター100万円〜)", SERVICE_PAGE["AI駆動開発支援"]),
    "data": ("データ初期診断→機械学習モデル活用", SERVICE_PAGE["データ初期診断"]),
    "ml":   ("機械学習モデル活用(SageMaker等)", SERVICE_PAGE["機械学習モデル活用"]),
}


def route_recommend(score: float, goal: str | None = None) -> dict:
    if score < 40:  # 8원칙 H/A/G 결손=거버넌스 갭이 **진단에서 측정됨** → AI-Starter 근거 있음
        m = {"tier": "거버넌스 우선(측정)", "primary": "AI-Starter(月20万円〜)",
             "why": "8원칙 H/A/G 결손=통제·비용 갭이 진단에서 측정됨", "page": SERVICE_PAGE["AI-Starter"]}
    else:           # 비용 거버넌스 양호 → AI-Starter 급하지 않음(추가 투자는 목표에 따라)
        m = {"tier": "거버넌스 양호(측정)", "primary": "본업 심화·유지(AI-Starter 급하지 않음)",
             "why": "비용 거버넌스 결손 낮음 → 추가 투자는 목표(개발/데이터) 확인 후", "page": None}
    g = None
    if goal in GOAL_SERVICES:  # 8원칙이 못 재는 니즈 = 명시적 목표 입력 있을 때만(성숙도 추정 아님)
        name, page = GOAL_SERVICES[goal]
        g = {"primary": name, "page": page, "note": "목표 입력 기반(8원칙 미측정·성숙도 추정 아님)"}
    return {"measured": m, "goal": g}
# 약축(8원칙) → 본사 수익 엔드포인트(2026-07 최신 영업자료 반영). 첫 항목=최신 상품.
AXIS_TO_SERVICE = {
    "A": ["Members Cost Explorer", "データ分析"],        # 지출 분해 → AWS 비용 가시화(신규)
    "B": ["データ基盤構築", "AI"],                       # 작업 단위(성공당)
    "C": ["AWSコンサルティング", "運用代行"],            # 집중점(고비용 워크플로)
    "D": ["生成AI総合支援", "AI-Starter", "Claude導入・活用支援"],  # 벤치(모델) → 생성AI·AI-Starter(멀티모델)
    "E": ["AI-Starter", "生成AI総合支援"],               # 기본값(경량) → AI-Starter model router(경량 우선)
    "F": ["セキュアアカウント", "AI・ガバナンス"],       # 예외 라우팅 → 보안(신규·総務省 가이드 대응)
    "G": ["Members Cost Explorer", "AWSコスト最適化"],   # 재가격화 → 비용 가시화(신규)
    "H": ["CCoE総合支援", "組織支援"],                   # 중앙 게이트 → CCoE 총합(신규)
}


# ── 해외법인 확장(CMKR 등) — 진단 코어는 범용·법인별 카탈로그/통화/주력제품만 config ──
# 8원칙 진단·약축 매핑은 법인 무관(범용). 바뀌는 것 = cases base URL·주력 제품·통화·게이트.
ENTITIES = {
    "jp": {  # 本社 = 검증됨
        "label": "本社(Classmethod Japan)", "base": "https://classmethod.jp/cases",
        "verified": True, "primary": "AI-Starter(月20万円〜·정액)", "cur": "円",
        "note": "cases 딥링크 WebFetch 검증·주력=AI-Starter/本業",
    },
    "kr": {  # CMKR = 구조는 동일·실 URL/재판매 라이선스는 게이트
        "label": "CMKR(Classmethod Korea)", "base": None,
        "verified": False, "primary": "AI-Starter 재판매(라이선스 게이트) 또는 CMKR 현지 서비스", "cur": "원",
        "note": "⚠️ 카탈로그 URL·AI-Starter 재판매 라이선스·데이터 주권·현지어 진단=오너/조직 확인 게이트",
    },
}


def route(sample: dict, entity: str = "jp", goal: str | None = None) -> dict:
    ent = ENTITIES.get(entity, ENTITIES["jp"])
    d = rule_diagnose(sample)
    weak = [l["axis"] for l in d["leaks_top2"]]
    services = []
    for a in weak:
        for s in AXIS_TO_SERVICE.get(a, []):
            if s not in services:
                services.append(s)
    if d["total_pct"] < 40:
        services.append("組織支援(教育・研修)")
    ind = sample.get("industry", "ETC")
    gyoshu = INDUSTRY_TO_GYOSHU.get(ind, "全業種")
    top_svc = services[0] if services else "AWS"
    base = ent["base"]
    if base:  # 검증된 법인(本社) = 실 딥링크
        svc_url = f"{base}/{SERVICE_PATH.get(top_svc, 'category/ai')}/"
        ind_path = INDUSTRY_PATH.get(ind)
        ind_url = f"{base}/{ind_path}/" if ind_path else f"{base}/ (業種 path 미확인)"
    else:     # 미검증 법인(CMKR 등) = 카탈로그 URL 게이트(날조 금지)
        svc_url = f"[{entity} 카탈로그 URL 게이트] · 서비스={SERVICE_PATH.get(top_svc, 'category/ai')}"
        ind_url = f"[{entity} 카탈로그 URL 게이트] · 業種={INDUSTRY_TO_GYOSHU.get(ind, '全業種')}"
    rec = route_recommend(d["total_pct"], goal)
    return {
        "entity": ent["label"], "primary": ent["primary"], "entity_note": ent["note"],
        "m_tier": rec["measured"]["tier"], "m_primary": rec["measured"]["primary"],
        "m_why": rec["measured"]["why"], "m_page": rec["measured"]["page"], "goal_rec": rec["goal"],
        "maturity": d["grade"], "score": d["total_pct"],
        "weak_axes": [f"{a}·{AXIS_NAME.get(a,'')}" for a in weak],
        "gyoshu": gyoshu,
        "case_match": f"{gyoshu} × {top_svc}",
        "case_link_service": svc_url,
        "case_link_industry": ind_url,
        "routed_services": services[:4],
        "our_revenue": "②라우팅/모니터링 구독·④데이터 (라우팅 전환=법인 매출·크레딧=0번 게이트)",
    }


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="지능형 수익 라우터(0원·📐·다법인)")
    ap.add_argument("--entity", default="jp", choices=list(ENTITIES.keys()),
                    help="법인: jp(本社·검증) / kr(CMKR·카탈로그 게이트)")
    ap.add_argument("--goal", default=None, choices=list(GOAL_SERVICES.keys()),
                    help="명시적 목표(진단 미측정): dev(개발) / data(데이터) / ml(기계학습)")
    args = ap.parse_args()
    entity, goal = args.entity, args.goal
    ent = ENTITIES[entity]
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]
    print(f"=== 지능형 수익 라우터 · 법인={ent['label']} (0원·📐) ===")
    print(f"주력 제품: {ent['primary']} · 통화: {ent['cur']}")
    print(f"{'✅ 검증' if ent['verified'] else '⚠️ 게이트'}: {ent['note']}")
    for s in samples:
        r = route(s, entity, goal)
        print(f"\n▶ {s['id']} [{r['gyoshu']}] — {r['maturity']}({r['score']}%) · 약축 {', '.join(r['weak_axes'])}")
        print(f"  사례 매칭: {r['case_match']}")
        print(f"  → 사례 딥링크(サービス): {r['case_link_service']}")
        print(f"  → 사례 딥링크(業種):     {r['case_link_industry']}")
        print(f"  연계 서비스(본사 카탈로그): {' · '.join(r['routed_services'])}")
        print(f"  ★ 측정 기반[{r['m_tier']}]: {r['m_primary']} — {r['m_why']}")
        if r['m_page']:
            print(f"      → {r['m_page']}")
        if r['goal_rec']:
            print(f"  ★ 목표 기반: {r['goal_rec']['primary']} ({r['goal_rec']['note']})")
            print(f"      → {r['goal_rec']['page']}")
        print(f"  우리 수익: {r['our_revenue']}")
    print("\n⚠️ 휴리스틱·📐 — 사례 전달=본사 cases 필터 딥링크(DB 재구축 불요·URL syntax 확인)·크레딧=0번 게이트·우리 독립 수익=②④.")
    print("⚠️ 정합 caveat(검증 R1): 사다리=**성숙도 휴리스틱**. 8원칙은 AI 운영 비용만 측정 → 개발(AI駆動개발)·데이터(データ初期診断) 니즈는 진단이 감지 못 함. 그 라우팅은 **명시적 목표 입력** 있을 때만 유효(성숙도 추정≠니즈 특정).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
