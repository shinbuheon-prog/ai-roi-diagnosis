# 데모 산출물 관리 대장 (2026-07-05 작성·2026-07-11 2에디션 갱신·2026-08-12 버전 갱신)

> 목적: 데모 HTML 산출물의 **제목·링크·버전·상태**를 한 곳에서 기록 관리. 수정 시 이 표를 갱신.
> 규칙: 전 파일 noindex(검색 비노출)·데모 무비용(정적·외부 API 0)·통화(KR=원화+「N만엔」·JP=¥/円)·계약 C1~C5 준수.
> 공개 링크 베이스: `https://ai-scan-402.pages.dev/` (CF Pages·드래그&드롭 배포·URL 불변)
> **★ 2에디션 원칙(2026-07-11)**: 단순 번역 2언어판이 아니라 — **KR=한국법인 전용판**(Classmethod Korea·classmethod.kr·원화·info@classmethod.kr 접수) / **JP=일본 본사 활용 염두판**(Classmethod·classmethod.jp·엔화·classmethod.jp/inquiry 접수·⚠️본사 활용=합동 론칭 게이트). 언어 전환 라벨은 각 페이지의 언어로 표기(JP면 「韓国語版」·KR이면 「일본어판」). 부문 표기=**B부문(事業創出)**(구 C부문 표기 정정).

---

## 1. 산출물 대장

| # | 산출물 | 파일 | 공개 링크 | 버전 | 상태 |
|---|--------|------|----------|:----:|------|
| 1 | **AI 운영 ROI 진단 (KR)** | `ai_roi_diagnosis_kr.html` | [/ai_roi_diagnosis_kr](https://ai-scan-402.pages.dev/ai_roi_diagnosis_kr) | v6 (2026-08-12) | ✅공개·가동 |
| 2 | **AI 운영 ROI 진단 (JP)** | `ai_roi_diagnosis_jp.html` | [/ai_roi_diagnosis_jp](https://ai-scan-402.pages.dev/ai_roi_diagnosis_jp) | v6 (2026-08-12) | ✅공개·가동 |
| 2-1 | **AI 운영 ROI 진단 (KR·보안 확장판)** | `ai_roi_diagnosis_kr_sec.html` | [/ai_roi_diagnosis_kr_sec](https://ai-scan-402.pages.dev/ai_roi_diagnosis_kr_sec) | v6 (2026-08-12) | ⚠️**공개 URL·콜라보 데모(샘플)** |
| 3 | **업종별 벤치 리포트 (JP)** | `bench_report_IT_jp.html` | [/bench_report_IT_jp](https://ai-scan-402.pages.dev/bench_report_IT_jp) | v0+Conf배지+시각정제 | ✅공개·발행물 |
| 4 | **비즈니스 퍼널 (KR)** | `business_funnel_kr.html` | 내부(미배포) | 5세그먼트+시각정제 | 🔒내부·noindex |
| 5 | **비즈니스 퍼널 (JP)** | `business_funnel_jp.html` | 내부(미배포) | 5세그먼트+시각정제 | 🔒내부·noindex |
| 6 | **수요 선검증 LP (KR)** | `business_lp_kr.html` | 내부(미배포) | Fake-door+시각정제 | 🔒내부·noindex |
| 7 | **수요 선검증 LP (JP)** | `business_lp_jp.html` | 내부(미배포) | Fake-door+시각정제 | 🔒내부·noindex |
| 8 | **데이터 엔진 대시보드 (KR)** | `data_engine_dashboard_kr.html` | 내부(미배포) | +시각정제 | 🔒내부·noindex |
| 9 | **데이터 엔진 대시보드 (JP)** | `data_engine_dashboard_jp.html` | 내부(미배포) | +시각정제 | 🔒내부·noindex |
| 10 | **영업지원 시트 (KR·사내)** | `sales_sheet_aiscan_kr.html` | 내부(미배포) | +시각정제 | 🔒내부·noindex |
| 11 | **영업지원 시트 (JP·사내)** | `sales_sheet_aiscan_jp.html` | 내부(미배포) | +시각정제 | 🔒내부·noindex |
| — | 비기능 리디자인 시안 3종 | `_archive_redesign/` | — | 시안 | ⛔제출 제외 |

> ※ **LP = Landing Page(랜딩 페이지)**. 여기서는 수요를 선검증하는 **Fake-door LP**(관심·클릭으로 수요 신호 측정).

### v6 변경 요약 (2026-08-03 → 2026-08-12 · 라이브 9일 정지 후 일괄 반영)

| 항목 | 내용 |
|---|---|
| **유료 제안 보류 판정** | `starter`(AWS 도입 예정 없음 + 지출 미기재/`s1`)면 **유료 여정·세 갈래를 함께 숨기고** 「지금은 유료 도입을 권하지 않습니다」를 결론으로 표시 + 재진단 조건 3개(⚠️미검증 초기 휴리스틱·분기 노출 0건) |
| **진단 일시** | 인쇄(PDF) 헤더에 `진단 일시 YYYY-MM-DD HH:MM` — 없으면 「재진단으로 변화 비교」가 성립하지 않음 |
| **동점 축 고지** | 「지금 할 일」이 Top 3에서 잘릴 때 **같은 점수의 나머지 축을 명시**하고 「중요도 순이 아님」을 표시(정렬 로직 불변) |
| 역할 분담 | 병목별 🤖 무료 확인 초안 / 👤 사람이 판단 / 🤝 실행 연계 |
| 한계 고지 | 「이 진단이 말할 수 없는 것 — 5가지」 접이식(인쇄 시 펼침) |
| 퍼널 계측 | 6단(`start`→`context_done`→`q8_done`→`result`→`deep_open`→`deep_done`)·`env` 플래그·PII 0 유지 |

> ⚠️ **2-1(보안 확장판)은 공개 URL로 배포돼 있으나 이 대장에 누락돼 있었다**(2026-08-12 추가).
> 파트너·협업처 실명은 화면·대장 모두 미기재(익명 게이트 유지).

## 1-1. 앙케이트 · 취합 흐름 (진단 → 설문 → 응답 취합)
> 진단 데모에서 이동하는 설문(Google Forms)과 응답이 모이는 시트. 결과 코드로 진단↔설문을 익명 연계(PII 0).

| 언어 | 진단 데모 | → 앙케이트 Form(공개·응답용) | → 응답 취합 시트(오너 소유) |
|------|----------|------------------------------|----------------------------|
| **KR** | [/ai_roi_diagnosis_kr](https://ai-scan-402.pages.dev/ai_roi_diagnosis_kr) | [Forms KR](https://docs.google.com/forms/d/e/1FAIpQLSfK1izkw72VBWQQHh8yclwlHDdZZ3YGUxsnc7NxOnPHFN78ig/viewform) | [응답·채널로그 시트 KR](https://docs.google.com/spreadsheets/d/1u030mddwK62o9uXvd6LSdD06ZjgzypUuuIsj3zsTQAM/edit) |
| **JP** | [/ai_roi_diagnosis_jp](https://ai-scan-402.pages.dev/ai_roi_diagnosis_jp) | [Forms JP](https://docs.google.com/forms/d/e/1FAIpQLSfvJBwJTNSOoh5Dxp_ieJWGd8MPUoohPSdhVtcMnUzCpF6DUA/viewform) | [응答·채널로그 시트 JP](https://docs.google.com/spreadsheets/d/1hwll1a04XsE2nfbkyJy-1GJiezWwWW9NgZ2QN8FS43M/edit) |

**연계 흐름(서버리스·백엔드 0)**:
```
진단(데모) → 결과 코드 AIS2 생성(복사) → 앙케이트 Q10에 붙여넣기 → 응답 시트에 적재
                                                    ↓
                          scripts/roi_result_code.py 로 복호(업종·규모·8축·pct·SQL)
                          scripts/roi_benchmark_summary.py 로 k-익명 집계(N≥5/N≥15)
```
- **결과 코드**: `AIS2|id|industry|size|aws|axes8|pct|sql|variant` (연락처 0·band/점수만·PII 0).
- **진단 결과 CTA**: 데모 report의 「설문 열기 →」 버튼이 위 Forms로 이동(진단→설문 왕복).
- ⚠️ **취합 시트는 오너 소유·편집 권한 필요**(응답은 익명·PII 0). 응답 도달 시 복호기·집계기로 벤치 생성.
- 참고: 심층진단 유료 CTA(`DEEP_URL`)는 별도 Form(오너 생성 후 주입·현재 빈값=숨김).

## 2. 이번 배치 변경 이력 (2026-07-05)
| 유형 | 대상 | 내용 |
|------|------|------|
| **시각 정제** | 전 11파일 | `</style>` 앞 정제 레이어(cascade·내용 불변): 카드 그림자·radius 통일·hover 부상·타이포 letter-spacing·배경 그라데이션(진단/벤치/퍼널/LP/대시보드/시트) |
| **내용 최신화** | 퍼널 KR/JP | ③전환 = 대상 세그먼트·파트너 실행·시너지 사슬(AI-Scan→파트너 실행→AWS→Claude)·제3자 직접 수주=비의존 반영 |
| 검증 | 전 파일 | 데스크톱+모바일 오버플로 0·콘솔 0·KR 통화 잔재 0·noindex 유지·계약 22건 통과 |

## 3. 배포·동기화 규칙
- **공개 3종**(진단 KR/JP·벤치 JP)은 `deploy_pages/`와 **동기화 필수**(계약 C1). 데모 수정 시 `cp demo/<f>.html deploy_pages/` 후 CF Pages 재드래그.
- **내부 8종**은 미배포(noindex·사내 검토용).
- 공개 데모 수정 후: `python scripts/roi_contract_check.py`(C1 동기화 검증) → CF Pages 드래그&드롭 → `curl` 캐시버스트 확인.

## 4. 버전 표기 규칙
- 형식: `<기능 버전>+<개선 태그>` (예: `v5+시각정제`). 큰 기능 추가 시 기능 버전 올림.
- 이 대장을 **단일 진실원(SoT)**으로: 데모 추가·수정·배포 상태 변경 시 여기 먼저 갱신.

## 5. URL 파라미터 운용 규율 (2026-07-08·멀티 출구 설계)
| 파라미터 | 용도 | 규율 |
|---|---|---|
| `?ind=<업종코드>` | **업종 벤치 딥링크**(공유 유입 시 해당 업종 자동 표시) | 「이 업종 벤치 공유」 버튼이 자동 생성·네트워킹에서 상대 업종 링크 전달용 |
| `?v=<채널태그>` | **채널 태깅**(진단 적재 시 함께 기록 → 채널별 전환 실측) | 채널마다 고정 태그: 웨비나=`web1`·오프라인 이벤트=`evt1`·커뮤니티=`com1`·개인 전달=`p-<이니셜>` — **새 채널에 링크를 낼 때 반드시 태그 부여**(태그 없는 배포 금지) |
| `?pilot=` | 파일럿 식별(기존) | 기존 운용 유지 |
- 조합 예: 웨비나에서 금융 업종 대상 안내 = `?ind=FIN&v=web1`. 측정 한계(정직): 열람수는 측정 불가·**실측되는 것은 진단 완료 건의 채널 구분뿐**.

— 2026-07-05 (데모 산출물 관리 대장·11 산출물+시안·공개 3/내부 8·시각정제 전 파일·퍼널 내용 최신화) · 2026-07-08 (멀티 출구: 딥링크·1문항 맛보기·체크리스트·채널 합류 링크 + 파라미터 규율)
