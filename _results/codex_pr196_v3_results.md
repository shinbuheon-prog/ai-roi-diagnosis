검증 대상 커밋: 1a92fdb9c98c5cdb91b92c9a9f8aebf0b034dd6e

## 주장

PR #196의 직전 FAIL 4건은 해소됐다. 클라이언트 enum과 Lambda 화이트리스트가 정합하고, 진단·CTA payload의 모든 키가 저장되며, C6는 신규 payload 키가 수집기에서 누락되는 회귀를 차단한다.

## 반증

- `demo/ai_roi_diagnosis_kr.html`의 `icpFit()` 반환 분기를 전수 대조했다. 실제 반환값은 `out`, `starter`, `core`, `near`이고 JP의 명시값은 `n/a`다. Lambda `ICPV`는 이 5종과 결측 허용용 빈 문자열만 포함한다. 사용자 지시의 `n-a`가 아니라 실제 계약 표기는 `n/a`다.
- 내장 Lambda Python을 YAML에서 추출해 `compile()`한 뒤, 실제 Function URL 형식의 POST 이벤트를 격리 실행했다. `icp_fit:'core'`는 진단 행에 `core`로 저장됐고, `src:'result'`는 진단·CTA 양쪽에 저장됐다. CTA의 `type:'cta_click'`는 `event_type:'cta_click'`로 저장됐으며 ID는 `diag1#cta:deepBtn`으로 분리돼 진단 행을 덮어쓰지 않았다.
- 데모 SRC 허용값 10종(`slide/share/pdf/result/checklist/mail/webinar/community/signature/monitor`)과 기본값 `direct`를 집합 비교했다. Lambda `SRCV`는 이 값들과 결측 허용용 빈 문자열로 정확히 일치한다.
- KR 진단 payload와 CTA payload의 키를 Lambda 저장 행과 전수 비교했다. `type→event_type` 명시 매핑을 적용했을 때 미저장 키는 0건이다. 진단의 `id`, CTA의 `diag_id`, 8축, L0/L3 필드, `src`, `cta` 모두 저장된다.
- 부록 D의 동시 갱신 목록은 `demo` 3파일, `deploy_pages` 미러 3파일, `infra/roi_ingest_lambda.yaml`, 본 문서 §2-2의 4계층을 모두 명시한다. 세 demo/deploy 쌍의 blob hash도 각각 일치했다.
- 정상 작업트리에서 `python scripts/roi_contract_check.py`는 23건 통과·위반 0·exit 0이었다. 별도 임시 clone에서 Lambda의 `src` 저장 필드만 삭제한 뒤 같은 검사를 실행하자 `진단.src, CTA.src` 누락을 보고하며 exit 1로 차단했다. 임시 clone은 검증 후 삭제해 원본을 변조하지 않았다.
- C6는 정규식으로 payload 키와 저장 필드 이름의 포함 관계만 검사한다. 따라서 `ICPV`/`SRCV`의 enum 값이 잘못되어도 키가 존재하면 통과한다는 부록 D의 한계 서술은 정확하다. 또한 현재 C6는 KR demo를 대표로 읽으므로, demo/deploy 동기 및 현재 KR/JP 키 계약이 유지된다는 전제에 기대는 구조다.

## 판정

**PASS / accepted 권고.** 요청된 6개 검증 항목에서 반증 가능한 누락을 찾지 못했다. `ICPV`의 빈 문자열은 실제 `icpFit()` 반환값이 아니라 결측 입력을 안전하게 수용하는 sentinel이며, 반환 enum 정합을 훼손하지 않는다.

## 변경

- 검증 결과 파일 `_results/codex_pr196_v3_results.md`를 추가했다.
- PASS에 따라 `codex_tasks/pending.json`에 PR #196 항목을 `status: closed`, `owner_decision: accepted`로 기록한다.
- 제품 코드·문서·인프라 구현은 변경하지 않았다.

검증 명령:

- `python scripts/roi_contract_check.py` → exit 0
- 임시 clone에서 Lambda `src` 저장 필드 삭제 후 동일 명령 → exit 1
- 내장 Lambda Python `compile()` 및 진단/CTA handler 직접 실행 → HTTP 200, payload 누락 0
- `git hash-object` demo/deploy 3쌍 → 모두 동일
