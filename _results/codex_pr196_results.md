검증 대상 커밋: cfa2b143b3fa75184687c5b194759db0b8d276d9

## 주장

- JP `spend_band`와 `icp_fit='n/a'` 보완으로 KR/JP payload 드리프트가 해소됐다.
- `recordCta`는 PII 없이 진단 후 CTA 클릭만 기록하며, `GAS_URL` 주입 후 서버 적재 가능한 상태다.
- 데이터엔진 문서와 Schift 전략은 실제 구현·협의 상태를 정확하고 정직하게 기술한다.
- 세 demo/deploy 쌍은 동일하며 콘솔 오류가 없다.

## 반증

1. **JP payload 보완 자체는 재반증되지 않았다.**
   - JP `ctx()`는 기존 `#b_spend` UI 값을 `spend`로 읽고 `recordDiagnosis()`가 이를 `spend_band`에 넣는다.
   - 실제 Chrome 실행에서 `#b_spend='s3'`로 진단을 기록한 결과 local payload의 `spend_band`가 `s3`였다.
   - JP `icp_fit`은 `n/a`로 기록됐다. KR의 실제 enum은 `out`, `starter`, `core`, `near`이므로 값 충돌이 없다.
   - `n/a`는 결측 `''`와도 구분되어 “KR 전용 기능의 JP 미해당”이라는 의미를 보존한다.

2. **CTA 클라이언트 로직의 PII·진단 전·네트워크 0 조건은 재반증되지 않았다.**
   - 네트워크 후보 객체 `e`의 필드는 schema/type/CTA id, 익명 진단 id, 세그먼트·밴드, 총점·8축, SQL·유입 source뿐이다.
   - 연락처·이메일·기업명·자유서술·클릭 좌표·IP 필드는 없다. `diag_id`는 진단 결과용 불투명 코드이며 직접 PII가 아니다.
   - `ts_local`은 `Object.assign({}, e, {ts_local:Date.now()})`로 localStorage 복사본에만 붙고, fetch body는 원본 `e`를 전송하므로 서버 payload에 포함되지 않는다.
   - 실제 Chrome 실행에서 진단 로그를 비운 뒤 `recordCta('deepBtn')`를 호출한 결과 CTA 로그는 `null`이었다.
   - 이어 JP 진단 1건과 CTA 1건을 기록한 결과 CTA 로컬 로그가 생성됐으며 PII 명칭 필드는 0건이었다.
   - `GAS_URL=""` 상태에서 `fetch`를 계수한 결과 진단+CTA 전체 호출 수는 0이었다.

3. **그러나 CTA의 서버 적재 경로는 구현되지 않아 문서의 “계측 가동/구현 완료” 주장이 성립하지 않는다.**
   - 클라이언트는 향후 `type:'roi_cta'`로 POST하도록 구현됐다.
   - 저장소의 실제 수집 구현 `infra/roi_ingest_lambda.yaml`은 `data.get("type") != "roi_diagnosis"`이면 400을 반환하며 valid type도 `roi_diagnosis` 하나뿐이다.
   - 따라서 `GAS_URL`을 이 공식 수집 엔드포인트에 주입하면 CTA 이벤트는 거부된다. 로컬 기록은 되지만 서버 Q4 데이터는 쌓이지 않는다.
   - 질문 대장은 “계측 가동·적재는 GAS_URL 주입 후”, “계측 구현 완료”, “CTA 클릭을 적재”라고 기술해 실제 통합 상태보다 앞서 있다.
   - 수정안: Lambda/GAS/시트 계약에 `roi_cta` allowlist·저장·테스트를 구현하거나, 구현 전까지 문서를 “클라이언트 로컬 계측만 구현·서버 수집 미구현”으로 강등해야 한다.

4. **문서 §2-2-3의 정정 본문은 코드와 맞지만 같은 절 상단 표에 잔재가 있다.**
   - §2-2-3은 JP에 `#b_spend` UI가 이미 있었고 `ctx()` 누락이 원인이었다고 기록한다. 실제 부모 코드와 수정 diff가 이를 입증한다.
   - `icpFit()`은 KR/KR_sec에만 존재하므로 JP를 `n/a`로 구분한다는 설명도 코드와 일치한다.
   - 그러나 §2-2의 L0 표는 아직 `spend_band(KR)`로 표기한다. 이는 같은 문서의 “KR/JP 드리프트 해소” 및 실제 JP payload와 충돌한다.
   - 수정안: L0 표를 `spend_band(KR·JP)` 또는 단순 `spend_band`로 정정해야 한다.

5. **Schift 전략 §8의 핵심 정직 라벨은 재반증되지 않았다.**
   - 제목과 본문에 `미제안`, `상대 미인지`, `상대에게 제안한 바 없다`가 반복된다.
   - k-익명성, 고객 동의 범위, 제3자 제공 여부, 계약·MOU 문서화, 법무 게이트를 선결 조건으로 둔다.
   - 법무 확인 전 “문제없음” 단정과 구두 합의까지 금지하며, 불성립 시 자체 PoC 실측만 사용한다고 명시한다.
   - “상대의 사전 점검 8문항이 정확히 L2”는 다소 강한 표현이나, 회신 정리의 실제 항목이 문의 건수·응대 시간·담당 인원·자료 형식·유입 지점 등 L2 물량 변수임이 확인된다. 제안 성립·효과를 확정하는 과장은 아니다.

6. **동기·콘솔 게이트는 재반증되지 않았다.**
   - JP demo/deploy blob은 모두 `90bcfa1d431e0e0358b47ab76f48085b3e853177`이다.
   - KR demo/deploy blob은 모두 `c3bb56797b49f9c42123518f5603676e091bd3eb`이다.
   - KR_sec demo/deploy blob은 모두 `5b096959d69cf0e27f93a26f9625aeb2608809c3`이다.
   - Chrome headless 직접 로드 결과 세 파일 모두 exit 0, DOM 생성 성공, 콘솔 오류 패턴 0건이었다.
   - JP 화면에 새로 노출되는 일본어 문안은 없다. 신규 개발 주석은 한국어이므로 일본어 직역투는 아니지만, JP 소스 유지보수 언어가 혼재한다는 비차단 품질 이슈는 남는다.

7. **원장 선행 게이트는 통과했다.**
   - `python scripts/codex_ledger.py validate` 실행 결과 exit 0이었다.

## 판정

**FAIL — corrections_required.**

JP payload와 클라이언트 CTA 로직, PII·네트워크 0, Schift 정직 라벨, 동기·콘솔은 통과했다. 그러나 공식 서버 수집기가 `roi_cta`를 거부해 Q4 서버 계측은 가동되지 않으며, 데이터엔진 L0 표도 여전히 `spend_band(KR)`로 남아 실제 코드 및 §2-2-3과 충돌한다. 따라서 `pending.json`을 accepted/closed로 갱신하지 않았다.

## 변경

- `_results/codex_pr196_results.md`를 생성했다.
- FAIL 판정이므로 `codex_tasks/pending.json`은 변경하지 않았다.
- 제품 코드·문서·전략 파일은 검증만 했으며 수정하지 않았다.
