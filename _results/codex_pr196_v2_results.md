검증 대상 커밋: 7824be856e4d12daac4efec2507c11f66b0561f9

## 주장

- Lambda가 `roi_diagnosis`와 `roi_cta`를 모두 수용하고 스키마 v2 신규 필드 6종을 손실 없이 저장한다.
- CTA는 별도 id로 저장되어 진단 행을 덮어쓰지 않는다.
- 문서 L0 표와 부록 D 체크리스트가 실제 코드·파일 구조와 일치한다.
- 클라이언트 payload와 Lambda 화이트리스트는 누락 없이 1:1 대응한다.

## 반증

1. **`roi_cta` 수용과 CTA id 분리는 재반증되지 않았다.**
   - 허용 타입은 `{roi_diagnosis, roi_cta}`로 확장됐고 그 외 타입은 400을 반환한다.
   - 내장 Python을 YAML에서 추출해 컴파일한 결과 문법 검사는 PASS였다.
   - 모의 DynamoDB로 진단과 CTA를 실제 호출한 결과 둘 다 HTTP 200을 반환했다.
   - 진단 id는 `diag-1`, CTA id는 `diag-1#cta:deepBtn`으로 저장됐고 두 키는 달랐다. 따라서 같은 진단의 CTA가 진단 행을 덮어쓰지 않는다.
   - 다만 동일 진단에서 동일 CTA를 여러 번 누르면 같은 CTA id를 재사용해 이전 CTA 이벤트를 덮어쓴다. 이번 요구인 “진단 행 비덮어쓰기”는 충족하지만 클릭 횟수 이벤트 로그가 목적이라면 별도 timestamp/sequence sort key가 필요하다.

2. **스키마 v2 필드 6종의 저장 코드 존재는 확인됐다.**
   - `schema_version`, `seg_key`, `spend_band`, `icp_fit`, `prev_total_pct`, `days_since_prev` 처리 코드가 모두 존재한다.
   - `prev_total_pct`와 `days_since_prev`는 진단 레코드에만 저장되며 경과일은 0~3650으로 제한된다.
   - `seg()` 직접 실행 결과 `TECH|S`, `PUBLIC_EDU|L`은 보존되고 `TECH|X`, `BAD|S`, 구분자 없음, 구분자 2개, 빈 값은 모두 `''`로 거부됐다.

3. **그러나 `icp_fit` enum 화이트리스트가 실제 KR 클라이언트와 불일치한다.**
   - Lambda `ICPV`는 `hot`, `warm`, `cold`, `n/a`, `''`를 허용한다.
   - 실제 KR/KR_sec `icpFit().fit`은 `out`, `starter`, `core`, `near` 중 하나를 반환한다.
   - 내장 Lambda를 `icp_fit:'core'`로 직접 호출한 결과 저장 item의 `icp_fit`은 빈 문자열이 됐다.
   - 즉 필드 자체는 존재하지만 모든 실제 KR enum이 화이트리스트에서 탈락한다. JP의 `n/a`만 보존되어 KR/JP 드리프트를 다른 형태로 재발시킨다.
   - 수정안: `ICPV={"out","starter","core","near","n/a",""}`로 실제 클라이언트 정준 enum과 맞춰야 한다.

4. **클라이언트 payload와 Lambda 저장 계약은 1:1이 아니다.**
   - 진단 payload의 `src`가 Lambda item에 저장되지 않는다. 직접 실행의 누락 키 결과도 `['src']`였다.
   - CTA payload에서는 `src`와 payload 내부 `type:'cta_click'`가 저장되지 않는다. 직접 실행의 누락 키 결과는 `['src','type']`였다.
   - `type:'cta_click'`은 Lambda의 `rec_type:'roi_cta'`로 대체 가능하므로 문서에서 명시적으로 변환 계약을 정의하면 되지만, 현재 요구한 키 1:1 대응은 아니다.
   - `src`는 Q4의 유입 경로별 해석에 쓰일 수 있는 기존 클라이언트 필드이므로 단순 유실로 판단한다.

5. **§2-2 L0 표 정정은 재반증되지 않았다.**
   - L0 표가 `spend_band·icp_fit(JP=n/a)` 및 `KR/JP 동일·드리프트 해소`로 수정됐다.
   - JP 클라이언트가 두 필드를 실제 생성한다는 코드와 일치한다.
   - 다만 Lambda의 KR enum 오류 때문에 시스템 전체 기준 “드리프트 해소”는 아직 성립하지 않는다.

6. **부록 D의 스키마 3곳 체크는 방향은 맞지만 실제 파일 경로 명시는 불완전하다.**
   - 수집기 경로 `infra/roi_ingest_lambda.yaml`과 본 문서 §2-2는 실제 경로와 맞는다.
   - “데모 클라이언트(3파일)”은 `demo/ai_roi_diagnosis_{jp,kr,kr_sec}.html`을 뜻해 소스 수는 맞지만 파일명이 명시되지 않았다.
   - 실제 공개 복사본인 `deploy_pages/ai_roi_diagnosis_{jp,kr,kr_sec}.html` 동기화도 계약의 일부인데 체크 항목에는 빠져 있다.
   - 체크리스트에는 여섯 실제 파일 또는 “demo 3파일 수정 후 deploy_pages 3쌍 blob 동기”를 명시하는 편이 정확하다.

7. **원장 선행 게이트는 통과했다.**
   - `python scripts/codex_ledger.py validate` 실행 결과 exit 0이었다.

## 판정

**FAIL — corrections_required.**

Lambda의 타입 수용, 내장 Python 문법, `seg()` 검증, CTA의 진단 행 비덮어쓰기, L0 표 정정은 통과했다. 그러나 실제 KR `icp_fit` enum 전부가 Lambda에서 빈 값으로 유실되고, 클라이언트의 `src` 및 CTA `type`도 저장 계약과 1:1 대응하지 않는다. 부록 D도 deploy mirror 경로를 포함하지 않아 회귀 방지 체크로 불완전하다. 따라서 `pending.json`을 accepted/closed로 갱신하지 않았다.

## 변경

- `_results/codex_pr196_v2_results.md`를 생성했다.
- FAIL 판정이므로 `codex_tasks/pending.json`은 변경하지 않았다.
- 인프라·클라이언트·문서는 검증만 했으며 수정하지 않았다.
