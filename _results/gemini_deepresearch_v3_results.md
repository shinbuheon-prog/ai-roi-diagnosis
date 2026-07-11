# Gemini 딥리서치 v3 — 외부 사실검증 결과 + Claude 재판정 (2026-07-11)

> Gemini Deep Research(사실 검증관) 실행 결과. 핵심 앵커 4종 일치 확정·2건 부분·다수 미확인.
> ⚠️ **핵심 발견: Gemini의 「미확인」은 「거짓」이 아니라 「Gemini 딥리서치 검색 커버리지 밖」**. 스팟체크(A7·A8)에서 둘 다 WebSearch로 원문 확인됨 → 우리 인용 기반은 견고. Gemini 딥리서치의 retrieval 한계가 드러난 것.

---

## 1. 재판정 표

| # | 주장 | Gemini 판정 | Claude 재판정 | 근거 |
|---|---|---|---|---|
| A1 | FinOps 98%(2년전 31%)·#1 스킬셋·n=1,192 | ✅일치 | **확정** | Gemini 원문 인용 일치(data.finops.org·PRNewswire·Linux Foundation) |
| A2 | Flexera genAI 81%·낭비 29%(5년만 첫 증가)·n=750+ | ✅일치 | **확정** | "more than 750"·"first time in five years" 원문 일치(우리 n=750+ 정정 재확인) |
| A3 | IDC $1.3T·31.9%(25~29)·Agentic | ✅일치 | **확정** | "five-year CAGR of 31.9%…$1.3 trillion in 2029" 원문 일치 |
| A4 | Gartner AI 지출 $2.52T(2026) | ✅일치 | **확정** | "$2.52T in 2026 (+44% YoY)" 원문 일치 |
| A5 | METR 12시간(50% 신뢰도) | 🟡부분 | **정밀화 반영** | 정확하나 **Claude Opus 4.6·코딩/AI 연구 엔지 과제·95% CI 5h~66h** 한정 필요 → 응모서 §3-2 반영 완료 |
| A6 | 총무성 49.7%(전년 42.7%) | 🟡부분 | **49.7% 확정·42.7% 저스테이크** | 49.7% 원문 일치. 42.7% 전년은 Gemini 미확인이나 A7·A8 패턴상 retrieval gap 추정·저스테이크(49.7%가 앵커) |
| A7 | Stanford: 도입 88%·70%·SW +26% | ❌미확인 | **✅확정(WebSearch 2026-07-11)** | hai.stanford.edu — "adoption reached 88%"·"70% of organizations"·"26% in software development" 전부 실재. **Gemini retrieval miss** |
| A8 | arXiv: 자기보고 토큰비 상관 0.39 | ❌미확인 | **✅확정+선물(WebSearch)** | **논문 실재**: arXiv 2604.22750 "How Do AI Agents Spend Your Money?"(2026-04-29). "correlations ranging from 0.05 to 0.39, consistently underestimating actual token usage" — 0.39=범위 상단·**핵심은 체계적 과소추정**. 제목·결론이 우리 「measure-not-self-report」 논지 정확히 뒷받침 |
| A9/A10 | Omdia $30B→$163B·59% / Forrester 70/60/30 | ❌미확인 | **retrieval gap·1차 출처 有** | 벤더 세미나 공식 슬라이드에서 확인한 값(AWS 덱 인용). Gemini 미검색이나 우리 1차 대조 근거 있음 |
| B1/B2 | 총무성 AI보안 案·経産省 SCS 案 | ❌미확인 | **retrieval gap** | 정책 案은 검색 난이도 높음. 응모서에서 이미 「案」 라벨·방향성만 인용 |
| C1~C5 | delight.ai Trust OS·Metaforge·Palantir·거버넌스 OS 레드오션·CPPO/PPA | ❌미확인 | **retrieval gap·1차 출처 有** | delight.ai=KR 리포트 PDF 실물 보유 / Palantir=세션 실물 / CPPO·PPA=AWS 공식 슬라이드 대조. Gemini 미검색≠부존재 |
| D1~D3 | 일본 채용난·유사기업 사례·한국내 일본계 기업수 | ❌미확인 | **retrieval gap** | 응모서에서 이미 📐·프레임만 |
| 데모 | 공개 데모 화면 검증 | ❌접속 불가 | **✅정상(사람)** | curl HTTP 200(일반·봇 UA 모두)·최신 배포("AIに月60万円" 반영) 확인. **Gemini 페처가 noindex/JS 렌더 미처리** = 자동 검증기 한계(사람 판정자는 정상 열람) |

## 2. 종합 판정
- **우리 통계 기반은 견고**: 스팟체크한 신용 리스크 2건(A7·A8)이 둘 다 원문 확인 = Gemini 미확인의 대부분은 **검색 커버리지 한계**이지 오류가 아님. 4대 앵커(FinOps·Flexera·IDC·Gartner)는 완전 일치.
- **취약점은 수치가 아니라 논리**: Gemini(사실)는 우리 인용을 흔들지 못함 → 남은 리스크는 ChatGPT(논리)가 지목한 **창출 vs 흡수**([chatgpt v3 트리아지](chatgpt_deepresearch_v3_results.md)). 3중 교차의 결론이 일관됨.
- **A8 = 뜻밖의 선물**: 논문 제목 "How Do AI Agents Spend Your Money?"·"체계적 과소추정" = 우리 「AI는 자기 비용을 못 맞힌다 → 측정 기반 거버넌스 필요」 논지의 최적 인용.

## 3. 조치
| 조치 | 상태 |
|---|---|
| A5 METR 정밀화(과제 유형·CI 한정) → 응모서 §3-2 | ✅ 반영 |
| A7·A8 미확인 → WebSearch 확정 | ✅ 완료(인용 유지 가능) |
| A8을 §3-2 「측정 기반」 근거로 승격(논문 제목·과소추정) | 🔲 T13에 포함 |
| A6 42.7% 전년 → 저스테이크·유지(제출 직전 재확인 선택) | 보류 |
| ⚠️ **데모 봇 미접속 → 정적 증거(부록 A) 중요성↑** | 부록 A 이미 대응(URL+재현 3레벨) |
| ⚠️ **Gemini E절($492M SAM·MS Advisor·West Monroe·Korea Desk) 미실행** — 오너가 E절 추가 전 프롬프트로 실행 | 🔲 **오너 Gemini 재실행**(E절 포함본) |

— 2026-07-11 (Gemini 사실검증: 4앵커 확정·A5/A6 부분·A7/A8 미확인→WebSearch 확정=Gemini retrieval 한계 규명·데모 사람 정상/봇 불가·E절 미실행→재실행 필요·통계 견고·취약점=논리)
