"""지능형 수익 라우터 — 진단(약축·업종) → 사례 매칭 + 본사 전 서비스 연계.

키 메시지: 「AI 진단 → 자동 사례 전달 → 니즈별 본사 전 카탈로그(AWS·데이터·Claude·IS·
SaaS도입 등) 연계 = 지능형 수익 라우터」. 우리는 단일 서비스를 팔지 않고 **맞는 걸로 보낸다**.

rule_diagnose(0토큰) 재사용 → 약축·업종·성숙도로 (a)관련 본사 서비스 (b)사례 카테고리
(c)우리 독립 수익(②④)을 산출.

⚠️ 정직성: 휴리스틱·📐. **사례 자동 전달은 본사 사례 DB 태깅 선행**(미구현=placeholder).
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

# 약축(8원칙) → 본사 카탈로그 서비스 매핑 (이미지 기반)
AXIS_TO_SERVICE = {
    "A": ["데이터활용기반", "AWS 코스트 최적화"],        # 지출 분해
    "B": ["데이터 기반 구축", "AI適用診断"],             # 작업 단위(성공당)
    "C": ["운용대행·서버감시", "AWS 코스트 최적화"],     # 집중점(고비용 워크플로)
    "D": ["생성AI 총합지원", "Claude 연수"],             # 벤치(모델)
    "E": ["생성AI 환경구축", "Bedrock 프라이빗"],        # 기본값(경량)
    "F": ["AI 거버넌스·AI-Starter", "보안 설계"],        # 예외 라우팅
    "G": ["AWS 코스트 최적화"],                          # 재가격화
    "H": ["AI 거버넌스 체제 구축", "멀티계정 관리"],     # 중앙 게이트
}
# 업종 → 業界別支援 + 사례 카테고리(placeholder — 본사 사례 DB 태깅 선행)
INDUSTRY_TRACK = {
    "FIN": "금융 사례·컴플라이언스", "MFG": "製造業 지원·SmartFactory 사례",
    "RETAIL": "小売 지원·CS애널리틱스 사례", "MED": "의료·데이터 거버넌스 사례",
    "PUBLIC": "公共機関 지원 사례", "IT_SW": "ISV·개발 지원 사례", "ETC": "범용 사례",
}


def route(sample: dict) -> dict:
    d = rule_diagnose(sample)
    weak = [l["axis"] for l in d["leaks_top2"]]
    services = []
    for a in weak:
        for s in AXIS_TO_SERVICE.get(a, []):
            if s not in services:
                services.append(s)
    ind = sample.get("industry") or "ETC"
    # 성숙도별 추가 니즈 라우팅
    if d["total_pct"] < 40:
        services += ["교육·연수", "내製化 지원"]
    return {
        "maturity": d["grade"], "score": d["total_pct"],
        "weak_axes": [f"{a}·{AXIS_NAME.get(a,'')}" for a in weak],
        "case_track": INDUSTRY_TRACK.get(ind, "범용 사례") + " (⚠️자동 전달=본사 사례 DB 태깅 선행)",
        "routed_services": services[:4],
        "our_revenue": "②라우팅/모니터링 구독·④데이터 (라우팅 전환=본사 매출·크레딧=0번 게이트)",
    }


def main() -> int:
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]
    print("=== 지능형 수익 라우터 (진단→사례→본사 전 서비스 연계·0원·📐) ===")
    for s in samples:
        r = route(s)
        print(f"\n▶ {s['id']} — {r['maturity']}({r['score']}%) · 약축 {', '.join(r['weak_axes'])}")
        print(f"  사례 트랙: {r['case_track']}")
        print(f"  연계 서비스(본사 카탈로그): {' · '.join(r['routed_services'])}")
        print(f"  우리 수익: {r['our_revenue']}")
    print("\n⚠️ 휴리스틱·📐 — 사례 자동 전달=본사 DB 태깅 선행·크레딧=0번 게이트·우리 독립 수익=②④.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
