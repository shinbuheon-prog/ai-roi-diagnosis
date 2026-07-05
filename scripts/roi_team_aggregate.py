#!/usr/bin/env python3
"""roi_team_aggregate.py — 8팀 실진단 부대표 취합 자동화 (0원·스키마 기반)

배경: 8원칙 각 축(A~H) 전문 에이전트 8팀이 각자 진단·채점한 출력을 **구조화 스키마**로 받아
      부대표(오케스트레이터)가 종합 점수·수렴 패턴·교차 이슈를 자동 취합.
      = 수동 취합(2026-07-05 1회)을 재현 가능한 함수로 승격 → 8팀 재실행 시 즉시 집계.

의미(왜 8팀 멀티에이전트가 단일 LLM보다 나은가·이번 실행이 실증):
  1. 축별 전문성 — 각 팀이 자기 축만 깊게(A는 지출분해만).
  2. 독립 채점 수렴 — 8팀이 서로 모르고 채점했는데 「실행 인프라 高·실측 데이터 低」 동일 결론(SPOF 회피).
  3. 교차 이슈 자동 발견 — 단일 LLM은 자기 모순을 못 보나, 병렬 8팀은 축 경계 충돌을 드러냄.
  4. 경제성 — F(예외라우팅)로 저위험은 1콜, 고위험만 8팀 승급(roi_multiagent_diagnose.route_mode).

⚠️ 정직: 여기 점수는 8팀이 AI-Scan 「자신」을 진단한 도그푸딩(자기적용)·전부 📐 자기평가.
   실고객 진단 정확도(전문가 골든셋 대조)는 별개·0(게이트 진입 전).

사용:
  python scripts/roi_team_aggregate.py            # 취합 리포트(마크다운)
  python scripts/roi_team_aggregate.py --selftest # 스키마·집계 일관성 검증
"""
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

# 2026-07-05 8팀 실진단 결과 스키마 (각 팀 반환값을 구조화)
TEAMS = [
    {"axis": "A", "name": "지출분해",  "score": 1.0, "impl": "룰 스코어링 0원·파서 미구현", "note": "토큰비 1건만 실측·4차원 분해 미도달"},
    {"axis": "B", "name": "작업단위",  "score": 2.5, "impl": "4지선다 JS·토큰비 앵커",     "note": "호출당 비용은 앎·성공당 비용 미정의(N=0)"},
    {"axis": "C", "name": "집중점",    "score": 2.0, "impl": "파레토 계산 클라이언트 JS", "note": "상위 3개 나열 가능·점유율 수치화 미달"},
    {"axis": "D", "name": "벤치",      "score": 1.0, "impl": "roi_benchmark_summary·배지", "note": "파이프라인 有·N=3로 발행 임계 미달"},
    {"axis": "E", "name": "기본값",    "score": 4.0, "impl": "무료 입구 도그푸딩",         "note": "경량 디폴트·외부 API 0·캐시·한도 / 감사 루프만 미달"},
    {"axis": "F", "name": "예외라우팅", "score": 4.0, "impl": "route_mode 실구현·sweep",   "note": "저가 디폴트+예외 승급 룰化 / 임계 40=📐 미튜닝"},
    {"axis": "G", "name": "재가격화",  "score": 2.0, "impl": "셀렉트 JS·단가표 미구현",   "note": "재검토 루프 미가동·토큰비는 A축 실측이지 G 아님"},
    {"axis": "H", "name": "중앙게이트", "score": 4.0, "impl": "pre-commit 훅 물리 차단",   "note": "커밋 축 실증 / 런타임 호출 축 공백·194 차단실효 미검증"},
]

# 병렬 8팀이 자동 발견한 축 경계 교차 이슈
CROSS_ISSUES = [
    "C: 축 간 처방 중복(C·D·E·G·H) → C=진단/우선순위, 타 축=처방 실행으로 분리",
    "A: A축이 규모 vs 가시성 측정인지 미확정 → 「A=가시성 측정」 명문화",
    "B: B축 만점은 실고객 성공 건수 전엔 구조적 불가(self-consistency)",
    "H: 게이트가 커밋 축 편중·런타임 AI 호출 축 공백",
    "E: E축 5점은 H축 감사 로그 연동 필요(E↔H)",
    "G: 벤더 단가 테이블 stale화 리스크(갱신 주기·출처 필수)",
    "D: N=3 발행 임계 미달·「벤치 정확도」 외부 인용 시 과장 위험",
]

INFRA_AXES = {"E", "F", "H"}   # 실행 인프라(도그푸딩·코드 실재)
DATA_AXES = {"A", "B", "C", "D", "G"}  # 실측·실고객 필요(N=0 게이트)
MAX = 5.0
REQUIRED_KEYS = {"axis", "name", "score", "impl", "note"}  # 8팀 출력 스키마 계약


def validate_teams(teams: list[dict]) -> None:
    """8팀 출력 스키마 강제(Gate 2·중앙게이트 사상) — 위반 팀은 취합 거부.
    잘못된 형식의 에이전트 출력이 종합 점수를 오염시키지 못하게 게이트."""
    seen = set()
    for i, t in enumerate(teams):
        missing = REQUIRED_KEYS - t.keys()
        if missing:
            raise ValueError(f"팀[{i}] 필수 키 누락: {missing}")
        ax = t["axis"]
        if ax not in set("ABCDEFGH"):
            raise ValueError(f"팀[{i}] 미지의 축: {ax}")
        if ax in seen:
            raise ValueError(f"축 중복: {ax}")
        seen.add(ax)
        if not (0 <= t["score"] <= MAX):
            raise ValueError(f"{ax} 점수 범위 이탈: {t['score']}")
    if seen != set("ABCDEFGH"):
        raise ValueError(f"A~H 전부 필요: 누락 {set('ABCDEFGH') - seen}")


def aggregate(teams: list[dict]) -> dict:
    validate_teams(teams)  # 취합 전 스키마 게이트(오염 차단)
    total = sum(t["score"] for t in teams)
    infra = [t for t in teams if t["axis"] in INFRA_AXES]
    data = [t for t in teams if t["axis"] in DATA_AXES]
    infra_avg = sum(t["score"] for t in infra) / len(infra)
    data_avg = sum(t["score"] for t in data) / len(data)
    return {
        "total": total,
        "max": MAX * len(teams),
        "pct": round(total / (MAX * len(teams)) * 100),
        "infra_avg": round(infra_avg, 2),
        "data_avg": round(data_avg, 2),
        # 수렴 판정: 인프라 축 평균이 데이터 축 평균보다 유의하게 높은가
        "converged": infra_avg - data_avg >= 1.0,
    }


def bar(score: float) -> str:
    filled = int(round(score))
    return "■" * filled + "□" * (int(MAX) - filled)


def render(teams: list[dict], issues: list[str]) -> str:
    a = aggregate(teams)
    o = ["# 8팀 실진단 부대표 취합 (자동·0원)", ""]
    o.append(f"> 종합 **{a['total']:.1f} / {a['max']:.0f} ({a['pct']}%)** · 자기적용 도그푸딩(📐)·실고객 정확도 0(게이트)")
    o.append("")
    o.append("## 축별 점수")
    o.append("| 축 | 이름 | 점수 | 레이더 | 구현 상태 |")
    o.append("|----|------|:----:|--------|----------|")
    for t in teams:
        grp = "🏗️인프라" if t["axis"] in INFRA_AXES else "📊실측대기"
        o.append(f"| {t['axis']} | {t['name']} | {t['score']}/5 | {bar(t['score'])} | {grp}·{t['impl']} |")
    o.append("")
    o.append(f"## 수렴 패턴 (8팀 독립 채점)")
    o.append(f"- 실행 인프라(E·F·H) 평균 = **{a['infra_avg']}/5** vs 실측 데이터(A·B·C·D·G) 평균 = **{a['data_avg']}/5**")
    if a["converged"]:
        o.append(f"- ✅ **수렴 확인**: 「실행 인프라 高·실측 데이터 低」(격차 {a['infra_avg']-a['data_avg']:.2f}) — 8팀이 서로 모르고 채점했는데 동일 결론 = 자기검증 SPOF 회피·정직성 실증.")
    else:
        o.append(f"- ⚠️ 수렴 약함(격차 {a['infra_avg']-a['data_avg']:.2f}) — 패턴 재검토 필요.")
    o.append("")
    o.append(f"## 교차 이슈 (병렬 8팀 자동 발견 · {len(issues)}건)")
    for i, s in enumerate(issues, 1):
        o.append(f"{i}. {s}")
    o.append("")
    o.append("→ 단일 LLM은 자기 모순을 못 보나, 병렬 8팀은 축 경계 충돌을 드러냄(멀티에이전트 우위).")
    return "\n".join(o)


def _selftest() -> int:
    assert len(TEAMS) == 8, f"8팀이어야 함: {len(TEAMS)}"
    axes = {t["axis"] for t in TEAMS}
    assert axes == set("ABCDEFGH"), f"A~H 전부여야 함: {axes}"
    for t in TEAMS:
        assert 0 <= t["score"] <= MAX, f"{t['axis']} 점수 범위 이탈: {t['score']}"
    assert INFRA_AXES | DATA_AXES == set("ABCDEFGH"), "축 그룹 분할 누락"
    assert not (INFRA_AXES & DATA_AXES), "축 그룹 중복"
    a = aggregate(TEAMS)
    assert a["total"] == 20.5, f"종합 20.5 기대: {a['total']}"
    assert a["pct"] == 51, f"51% 기대: {a['pct']}"
    assert a["converged"], "수렴 패턴(인프라>데이터) 성립해야 함"
    assert len(CROSS_ISSUES) == 7, f"교차 이슈 7건: {len(CROSS_ISSUES)}"
    txt = render(TEAMS, CROSS_ISSUES)
    assert "수렴 확인" in txt and "20.5" in txt
    # 스키마 게이트: 오염 입력 거부 확인
    for bad in ([{"axis": "A", "name": "x", "score": 1, "impl": "", "note": ""}],  # 7축 누락
                [dict(t, score=9) if t["axis"] == "A" else t for t in TEAMS],       # 범위 이탈
                [dict(t) for t in TEAMS if t["axis"] != "H"]):                       # H 누락
        try:
            aggregate(bad)
            assert False, "오염 입력이 게이트를 통과함"
        except ValueError:
            pass
    print("✅ selftest PASS — 8팀 스키마 게이트·종합 20.5/40(51%)·수렴 패턴·교차 이슈 7·오염 거부")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        return _selftest()
    print(render(TEAMS, CROSS_ISSUES))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
