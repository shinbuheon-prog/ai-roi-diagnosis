# 데모 산출물 관리 대장 (2026-07-05)

> 목적: 데모 HTML 산출물의 **제목·링크·버전·상태**를 한 곳에서 기록 관리. 수정 시 이 표를 갱신.
> 규칙: 전 파일 noindex(검색 비노출)·데모 무비용(정적·외부 API 0)·통화(KR=원화+「N만엔」·JP=¥/円)·계약 C1~C5 준수.
> 공개 링크 베이스: `https://ai-scan-402.pages.dev/` (CF Pages·드래그&드롭 배포·URL 불변)

---

## 1. 산출물 대장

| # | 산출물 | 파일 | 공개 링크 | 버전 | 상태 |
|---|--------|------|----------|:----:|------|
| 1 | **AI 운영 ROI 진단 (KR)** | `ai_roi_diagnosis_kr.html` | [/ai_roi_diagnosis_kr](https://ai-scan-402.pages.dev/ai_roi_diagnosis_kr) | v5+시각정제 | ✅공개·가동 |
| 2 | **AI 운영 ROI 진단 (JP)** | `ai_roi_diagnosis_jp.html` | [/ai_roi_diagnosis_jp](https://ai-scan-402.pages.dev/ai_roi_diagnosis_jp) | v5+시각정제 | ✅공개·가동 |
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

## 2. 이번 배치 변경 이력 (2026-07-05)
| 유형 | 대상 | 내용 |
|------|------|------|
| **시각 정제** | 전 11파일 | `</style>` 앞 정제 레이어(cascade·내용 불변): 카드 그림자·radius 통일·hover 부상·타이포 letter-spacing·배경 그라데이션(진단/벤치/퍼널/LP/대시보드/시트) |
| **내용 최신화** | 퍼널 KR/JP | ③전환 = 5세그먼트·IS대행·시너지 사슬(AI-Scan→IS대행→AWS→Claude)·오프쇼어 제3자 수주=비의존 반영 |
| 검증 | 전 파일 | 데스크톱+모바일 오버플로 0·콘솔 0·KR 통화 잔재 0·noindex 유지·계약 22건 통과 |

## 3. 배포·동기화 규칙
- **공개 3종**(진단 KR/JP·벤치 JP)은 `deploy_pages/`와 **동기화 필수**(계약 C1). 데모 수정 시 `cp demo/<f>.html deploy_pages/` 후 CF Pages 재드래그.
- **내부 8종**은 미배포(noindex·사내 검토용).
- 공개 데모 수정 후: `python scripts/roi_contract_check.py`(C1 동기화 검증) → CF Pages 드래그&드롭 → `curl` 캐시버스트 확인.

## 4. 버전 표기 규칙
- 형식: `<기능 버전>+<개선 태그>` (예: `v5+시각정제`). 큰 기능 추가 시 기능 버전 올림.
- 이 대장을 **단일 진실원(SoT)**으로: 데모 추가·수정·배포 상태 변경 시 여기 먼저 갱신.

— 2026-07-05 (데모 산출물 관리 대장·11 산출물+시안·공개 3/내부 8·시각정제 전 파일·퍼널 내용 최신화)
