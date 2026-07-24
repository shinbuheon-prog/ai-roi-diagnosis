# 교차검증 게이트 템플릿 (codex-crossverify-gate)

> 다른 저장소/팀이 5분 안에 도입하는 **AI 자기검증 방지 게이트** 템플릿.
> 출처: AI-Scan ROI진단 프로젝트의 정직성 3계층 2계층(Codex REFUTE)을 결정론 게이트로 구현한 것(2026-07-24).
> ⚠️ **정직**: 효과(오류 저감) 미측정. 「검증 강화」가 아니라 「규율 + 결정론 게이트」다. 아래 한계 절 필독.

## 무엇을 푸는가

LLM이 자기 변경을 자기가 검증하면 **같은 모델 편향(same-model)** 으로 과장·비약을 놓친다. 이 템플릿은:
1. **트리거를 코드로 분리** — 어떤 변경이 교차검증을 요하는지 LLM이 아니라 결정론 스크립트가 판정.
2. **상태를 외부화** — 검증 태스크의 pending→executed→closed를 ledger로 추적(사람이 유일한 기억장치가 되지 않게).
3. **미해결 고위험을 물리 차단** — 결과 없는 고위험 변경은 제출/릴리스 단계에서 exit 1.

## 구성 (원본 위치)

| 파일 | 역할 |
|------|------|
| `scripts/codex_trigger_scan.py` | git diff를 고정 규칙으로 스캔 → 교차검증 후보 탐지(advisory) |
| `codex_tasks/trigger_config.json` | **위험 경로·토큰을 팀이 정의**(하드코딩 회피·same-model 완화) |
| `codex_tasks/pending.json` | 검증 태스크 상태 ledger |
| `scripts/codex_ledger.py` | 상태머신·기한·`--gate`(차단)·`validate`(정합) |
| `.github/workflows/verify.yml` | PR마다 게이트 실행(CI) |
| `codex_tasks/ROUTINE.md` | 운영 규약(역할 경계·워크플로·한계) |

## 5분 도입

1. 위 6파일을 대상 저장소로 복사.
2. **`trigger_config.json`만 자기 도메인에 맞게 수정** — `risk_paths`(위험 폴더), `risk_tokens`(계약·성과·수치 등 오판 시 위험한 의미 토큰). 스크립트 로직은 안 건드림.
3. `pending.json`의 `tasks`를 빈 배열로 초기화(또는 과거 검증 이력 seed).
4. 제출/릴리스 스크립트 진입부에 게이트 삽입:
   ```python
   subprocess.run([sys.executable, "scripts/codex_ledger.py", "--gate"],
                  env={**os.environ, "CODEX_TODAY": date.today().isoformat()}).returncode  # !=0 이면 중단
   ```
5. (선택) pre-commit 훅·CI required check로 승격.

## 운영 루프

```
변경 → codex_trigger_scan(후보 탐지) → 고위험이면 REFUTE 태스크 생성 + ledger:pending
     → 다른 벤더 LLM(Codex 등)이 REFUTE 실행 → 결과 커밋 + ledger:executed
     → 사람이 정정 수용 → ledger:closed → 게이트 통과
```
핵심: **태스크 파일 존재 ≠ executed**. `result_path` 실재 + 고정 4종(주장·반증·판정·변경)이 있어야 실행 완료(`validate`가 검사). 이게 "생성만 된 검증 극장"의 차단점.

## 의존성
- Python 3.8+ · git. 외부 패키지 0. Windows/Unix 공용(stdout utf-8 재설정 내장).
- 교차검증 실행자(다른 벤더 LLM)는 **사람이 구동**(자동화하지 않음 — SPOF 분산·자기검증 회피).

## 한계 (반드시 고지하고 도입할 것)
- **same-model 잔존**: `trigger_config.json`을 결국 누군가 작성 → 편향 「제거」가 아니라 「적용의 결정론화」. 패턴은 주기 검토.
- **효과 미측정**: 오류 저감 데이터 0. 감사 추적성은 얻지만 "더 낫다"는 미실증.
- **게이트 우회 가능**: CI required check로 승격하지 않으면 로컬 자가 점검 수준. private+무료 플랜은 branch protection 자체가 잠길 수 있음(제출 스크립트 내장 게이트로 보완).
