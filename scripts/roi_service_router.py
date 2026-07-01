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
}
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


def route(sample: dict) -> dict:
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
    base = "https://classmethod.jp/cases"
    svc_url = f"{base}/{SERVICE_PATH.get(top_svc, 'category/ai')}/"     # ✅경로 기반 실 딥링크
    ind_path = INDUSTRY_PATH.get(ind)
    ind_url = f"{base}/{ind_path}/" if ind_path else f"{base}/ (業種 path 미확인)"
    return {
        "maturity": d["grade"], "score": d["total_pct"],
        "weak_axes": [f"{a}·{AXIS_NAME.get(a,'')}" for a in weak],
        "gyoshu": gyoshu,
        "case_match": f"{gyoshu} × {top_svc}",
        "case_link_service": svc_url,
        "case_link_industry": ind_url,
        "routed_services": services[:4],
        "our_revenue": "②라우팅/모니터링 구독·④데이터 (라우팅 전환=본사 매출·크레딧=0번 게이트)",
    }


def main() -> int:
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]
    print("=== 지능형 수익 라우터 (진단→사례→본사 전 서비스 연계·0원·📐) ===")
    for s in samples:
        r = route(s)
        print(f"\n▶ {s['id']} [{r['gyoshu']}] — {r['maturity']}({r['score']}%) · 약축 {', '.join(r['weak_axes'])}")
        print(f"  사례 매칭: {r['case_match']}")
        print(f"  → 사례 딥링크(サービス): {r['case_link_service']}")
        print(f"  → 사례 딥링크(業種):     {r['case_link_industry']}")
        print(f"  연계 서비스(본사 카탈로그): {' · '.join(r['routed_services'])}")
        print(f"  우리 수익: {r['our_revenue']}")
    print("\n⚠️ 휴리스틱·📐 — 사례 전달=본사 cases 필터 딥링크(DB 재구축 불요·URL syntax 확인)·크레딧=0번 게이트·우리 독립 수익=②④.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
