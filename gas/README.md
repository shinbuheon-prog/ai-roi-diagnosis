# 진단 익명 적재 백엔드 (의존)

> 진단 결과 익명 적재는 **공유 GAS collector**에 의존한다. 본 폴더는 코드를 두지 않고 의존·스키마만 문서화한다(분리 운영 시 §3 참조).

## 1. 의존 대상
- 프로젝트: `~/Desktop/gas-projects/kbeauty-collector`(clasp·disk, K-Beauty와 공유 GAS).
- 엔드포인트: **type 10 `roi_diagnosis`** → 시트 `10_roi_diagnosis_log`.
- 집계: `buildRoiAggregates()`(타임 트리거 일 1회 권장) → 시트 `10agg_roi_industry`.

## 2. 스키마 (band only · PII 0)
`timestamp · id · industry(본사 15코드) · size_band(1-6) · aws_status(도입상황 8종) · axis_A~H(0|2|3.5|5) · total_pct · sql_flag(SQL|MQL|none) · lp_variant(A|B|C) · pilot_id(파일럿 attribution·**djb2 해시 불투명**·오너 동일알고 매핑)` ※2026-07-03 본사 기준 통일(구 auth_band/time_band → aws_status)
- ⚠️ **pilot_id 해시 한계**: djb2 = **비암호학적 결정 해시** → 짧은 코드·후보값 대조(사전공격)로 **재식별 가능**. casual readable leak은 차단하나 암호학적 익명성 아님 → **불투명 코드만 사용**·k-익명 집계서 pilot_id 제외·완전 익명성 필요 시 salted crypto hash(오너 salt).
- **비수집**: 연락처·기업명·이메일·자유서술.
- **k-익명성**: 집계 셀(industry × size_band) N<`K_ANON`(5) 마스킹.

## 3. 적재 동선
- 클라이언트: `demo/ai_roi_diagnosis_{kr,jp}.html`의 `recordDiagnosis()`.
  - `GAS_URL` **빈 기본값 = 네트워크 0**(localStorage `roi_diag_log`만, 데모 무비용).
  - 배포 시: 오너가 `GAS_URL`에 Web App URL 주입 → `fetch(no-cors)` 적재.
- 신규 진단만 기록(**직전 동일 입력 재제출 시 미적재·중복 0**. 결과 캐시/미재계산 아님).

## 4. 배포 게이트 (오너 수동) — 2026-07-02 실상태 갱신
1. ✅ 프로젝트 생성·`clasp push` 완료(scriptId `1uxP8K…Ux4M`) · `setupAll()` 부트스트랩 추가(시트·ID·트리거·스모크 원클릭·`SPREADSHEET_ID`는 ScriptProperties 자동 관리).
2. 🔴 Web App 익명 배포(접근=전원) = **도메인 정책 차단** → 대안 3안(관리자 신청/개인 계정 분리/서버리스 코드 회수) 중 오너 결정. 상세=[데이터엔진 부록 A](../product/2026-06-29_데이터엔진_누적DB_스케치.md).
3. (차단 해소 시) 에디터 `setupAll()` 1회 → 웹앱 URL 발급 → 데모 `GAS_URL` 주입 → 트리거는 자동 설치됨.

> **상세 절차 = [데이터엔진 스케치 부록 A](../product/2026-06-29_데이터엔진_누적DB_스케치.md)** (8단계 런북·인터페이스 계약·검증 체크리스트).
> ⚠️ **배포 전 필수**: `industry` 정준 enum 고정(부록 C). 자유표기 시 집계 셀 파편화 → k-익명성·벤치마크 붕괴.

## 4-2. 아웃리치 피드백 폼 생성 (KR/JP) — `create_feedback_forms.gs`
> 진단 적재(§1~4)와 **별개**. 아웃리치용 경량 피드백 폼(5문항)을 코드로 1회 생성.

- **실행**: script.google.com 새 프로젝트에 [`create_feedback_forms.gs`](create_feedback_forms.gs) 붙여넣기 → `createAllForms` 실행 → 권한 승인 1회 → **로그(Ctrl+Enter)에 KR/JP 공개 URL + 응답 시트 URL** 출력.
- **산출**: 응답 수집 스프레드시트 1개(KR/JP 응답 탭 누적=개선 루프 Sheet) + 폼 2개. 공개 URL을 아웃리치 메시지·원페이저의 `[폼 링크]`에 삽입.
- **PII 0**: 이메일 미수집·익명·중복 허용(코드로 강제).
- ⚠️ **도메인 정책 게이트(§4-2 필수)**: classmethod.jp Workspace는 §4처럼 **외부 익명 접근을 차단**할 수 있음 → 생성 후 **시크릿 창(로그아웃)에서 공개 URL 열어 「로그인 요구 없이 응답 가능」 확인**. 로그인 요구 시 대안: ①폼 공유 설정에서 「조직 외 응답 허용」 ②개인 Google 계정으로 재생성 ③관리자 신청. **이 확인 전엔 외부 업체에 배포 금지**(응답 못 받음).
- **적재 백엔드(§1~4)와 무관**: 이 폼은 자체 Google Sheet에 수집(GAS collector 불요). 진단 적재와 혼동 금지.
- **폼 생성 완료(2026-07-12·개인 Gmail 우회)**: KR·JP 공개 URL + 응답 시트 발급됨(런북 프리플라이트 기재).

## 4-3. 1:1 인터뷰 기록 폼 — `create_interview_form.gs` (인터뷰어용·KR/JP·자동 반영)
- **실행**: [`create_interview_form.gs`](create_interview_form.gs) 붙여넣기 → `createAllInterviewForms` → 로그에 응답 시트 + KR/JP 편집·응답 URL.
- **산출**: **KR·JP 2개** 인터뷰어용 Form(객관식=라디오) + 공용 응답 시트. **선택 시 자동 반영**·필터/정렬.
- **질문 개선**: 제목=인터뷰어가 그대로 읽는 문장 / KR 상한=원화·JP=엔화 / B4 예산=「예산 출처(객관식)+결재선」으로 명확화 / 클로징=「다음 단계 결과」(관심없음·재접촉·유상PoC·LOI).
- **필터(분기)**: B1 「거의 없음(대상 아님)」 → 즉시 종료. 그 외 → B2~다음 단계.
- **운용**: 언어별 응답 URL로 선택→제출(1인 1응답). 「유효 창출 신호=예」로 시트 필터=게이트 카운트.
- **PII 0**: 기업명/개인명 미수집·직무/업종/규모밴드만.

## 5. 분리 운영 옵션 (향후)
- K-Beauty와 GAS를 분리하려면: 본 폴더에 독립 `Code.gs`(roi_diagnosis만) + 별도 Spreadsheet/clasp 프로젝트로 포크. 현재는 공유가 린(추가 인프라 0).

## 6. 네이밍 정리 (2026-07-02)
- 사용자 표면(doGet·summary) 표기 「K-Beauty PoC…」 → **「AI-ROI Data Collector」** 수정·push(구 type 01~09=공유 스키마로 유지·heritage 보존).
- GAS 클라우드 프로젝트명 `kbeauty-ai-roi-collector` → `ai-roi-collector` 변경은 오너 에디터 10초(링크 불변·URL에 이름 미포함). 로컬 폴더명(kbeauty-collector)은 K-Beauty 문서 참조가 많아 유지.
- 전 링크 재검증(비로그인 curl): 데모 KR/JP 200·Forms 200(외부 렌더·K뷰티 흔적 0)·exec=SSO 도메인 한정(정상).
- ※ 배포된 웹앱은 버전 고정이라 doGet 표시 반영엔 [배포 관리→새 버전] 필요(표시 문자열뿐·급하지 않음).
