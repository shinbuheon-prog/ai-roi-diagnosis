# infra — STEP2 AWS 프리티어 인제스트 (LP 자동 적재용)

> 배경: GAS 익명 웹앱=도메인 정책 차단·Forms 프로그램 POST=400(조용한 실패 위험) → **자체 Lambda 인제스트로 상향**(부록 A 결정 트리 STEP2).
> 설계: **GAS collector 100% 호환 인터페이스** — 데모 코드 무변경, `GAS_URL`에 Function URL 주입만.
> 검증: 핸들러 = YAML에서 추출해 **선적 코드 그대로 12케이스 로컬 테스트 PASS**(2026-07-02·스키마 화이트리스트·PII 드롭·4KB 캡·base64).

## 1. 구성 (전부 프리티어·실질 0원)

| 리소스 | 설정 | 비용 근거 |
|--------|------|----------|
| Lambda `roi-ingest` | python3.12·128MB·5s·**동시실행 2 상한**(비용가드) | 상시무료 월 100만 req + 40만 GB-초 |
| Function URL | AuthType NONE·CORS GET/POST | 무료(API Gateway 불사용) |
| DynamoDB `roi-diagnosis-log` | **PROVISIONED 5/5**(상시무료 25/25 이내)·PK=id | 상시무료 25GB·25RCU/25WCU |
| CloudWatch Logs | 보존 7일 | 무료 5GB 이내 |

- **PII 0 강제(서버측)**: 스키마 화이트리스트 — 정의된 18키만 저장·비정의 키(email·기업명 등) **서버에서 드롭**·enum 위반값 무해화("")·바디 4KB 캡. GAS보다 강함(GAS는 헤더 외 무시만).
- 미구현(정직): k-익명 집계(`buildRoiAggregates` 상당)는 v1 미포함 — summary=건수만. 집계·마스킹은 export 후 로컬 스크립트(추후).

## 2. 배포 (오너 — AWS 계정 게이트)

```bash
# 0) 계정 확인(사내 샌드박스 승인 후·자격증명 설정 상태)
aws sts get-caller-identity

# 1) 원커맨드 배포 (리전: 서울)
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스
aws cloudformation deploy --template-file infra/roi_ingest_lambda.yaml \
  --stack-name roi-ingest --capabilities CAPABILITY_IAM --region ap-northeast-2

# 2) Function URL 확인
aws cloudformation describe-stacks --stack-name roi-ingest --region ap-northeast-2 \
  --query "Stacks[0].Outputs" --output table
```

## 3. 스모크 테스트 (배포 직후)

```bash
URL="<Function URL>"
curl "$URL?action=summary"                       # rows:0
curl -X POST "$URL" -d '{"type":"roi_diagnosis","payload":{"id":"rd-smoke-001","industry":"IT_SW","size_band":3,"auth_band":3,"time_band":2,"axis_A":5,"axis_B":3.5,"axis_C":3.5,"axis_D":2,"axis_E":5,"axis_F":5,"axis_G":3.5,"axis_H":2,"total_pct":74,"sql_flag":"SQL","lp_variant":"A"}}'
curl "$URL?action=summary"                       # rows:1 → ✅
```

## 4. 데모 주입 (스모크 통과 후)

- `demo/ai_roi_diagnosis_kr.html` + `_jp.html`의 `const GAS_URL = ""` → Function URL 주입(인터페이스 동일·no-cors POST 그대로 작동).
- 검증: 데모 진단 1회 → `?action=summary` rows +1.

## 5. 철거 (실험 종료 시)

```bash
aws cloudformation delete-stack --stack-name roi-ingest --region ap-northeast-2
```

## 6. 게이트·주의 (정직)

| 항목 | 상태 |
|------|------|
| 사내 AWS 샌드박스 계정 승인 | ⛔ 오너(영업부장→사내) |
| 계정 SCP가 **public Function URL(AuthType NONE)** 허용하는지 | ⛔ 배포 시 판명(차단 시 사내 확인) |
| `ReservedConcurrentExecutions: 2` | 계정 동시실행 한도 작으면 배포 오류 → 해당 줄 삭제 후 재배포 |
| 프리티어=계정 단위 | 샌드박스에 기존 사용량 있으면 공유됨(그래도 이 워크로드 규모≈0원) |
| 공개 엔드포인트 스팸 | 화이트리스트+4KB 캡+동시실행 2로 완화·완전 차단 아님(GAS 설계와 동일 트레이드오프) |

— 2026-07-02 v1 (구현·로컬 12/12 PASS · 배포=오너 계정 게이트)
