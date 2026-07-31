# Codex 교차검증 수동 파일럿 루틴 (v2·2026-07-24 재설계)

> **명칭·상태(정직)**: 효과·실행률 **미측정**. 태스크 생성·결과 회수는 결정론적 게이트로 **점검**하지만
> GitHub required check로 승격 전에는 **로컬 자가 점검**이다. 아래 게이트 구현 전 표현이던
> 「상시화·검증 강화·더 유용」은 **금지**(기한 내 실행률·오류 저감 데이터가 생기기 전까지).
>
> **🔴 사고 기록 (2026-07-30) — 조건 ①이 한글 경로에서 작동하지 않았다**: `codex_trigger_scan.py`의 `git()`이
> `core.quotepath=false` 없이 호출되어, **한글·일본어 파일명이 8진 이스케이프(`\354\235\221…`)로 나와
> 위험 경로 정규식에 매칭되지 않았다**. 결과: **영문 경로(demo/…)는 잡히고 한글 경로(cac2/응모서…·product/질문대장…)는
> 조용히 빠졌다.** 같은 커밋에서 수정했고, 수정 전 「후보 0」 → 수정 후 「고위험 3건」으로 재현 확인.
> **소급 영향**: PR #207의 응모서 논거 변경(과소투자·감축 단정·엣지 재정의)은 **Claude가 수동으로 태스크를 만들어**
> 검증됐다 — 즉 **결정론 게이트가 아니라 사람 판단으로 걸린 것**이다. §2의 「①Claude 분리 후보 탐지」는
> 그 구간에서 성립하지 않았다. **`confidential_sweep.py`에서 이미 고친 것과 동일 원인의 2회차**.
> 2026-07-24부터 수정 직전까지의 커밋을 같은 규칙으로 소급 재생한 결과, **위험 토큰이 있는 커밋 17개는
> 후보가 전부 누락됐고 9개는 한글·일본어 경로 후보가 일부 누락됐다**(PR #207 포함). 일부 변경은 커밋명에
> `Codex REFUTE 대기`가 있거나 수동 태스크로 별도 검증됐지만, 이는 스캐너가 작동했다는 증거가 아니다.
> 이 수치는 당시 diff에 대한 소급 탐지 범위이며 개별 변경의 미검증 건수와 동일하지 않다.
> → 앞으로 git 출력을 파싱하는 스크립트를 추가할 때는 `core.quotepath=false`를 기본으로 두고,
> **한글 파일명 fixture가 위험 경로·토큰으로 탐지되는 회귀 확인**을 수행한다.
>
> **v1→v2 계기**: v1(ROUTINE 신설)을 루틴의 첫 대상으로 도그푸딩 자기REFUTE → **REFUTE 판정**
> (`_results/codex_routine_v1_results.md`). 핵심 결함: ①Claude가 트리거를 자기 판정(same-model)
> ②자동화 0건(스크립트·훅·CI 없음)=「검증 극장」 가능 ③오너 단독=SPOF 집중 ④결과 없어도 머지 안 막음.
> → 결정론 스크립트 3종으로 재설계(아래 §2).

---

## 1. 역할 경계 (누가 무엇을)

| 주체 | 역할 | 못 하는 것 |
|---|---|---|
| **결정론 스크립트** | 후보 탐지·상태 검사·제출 차단 | 도메인 판정 |
| **Claude** | 태스크 초안·정정 구현 | 후보를 단독 `not_required`로 닫기(오너 승인 필수) · 자기 변경 위험도 최종 판정 |
| **Codex(오너 실행)** | 독립 REFUTE 원문 결과 | — |
| **오너** | 제외 승인·도메인 판정·최종 수용 | 유일한 기억장치/스케줄러 되기(ledger가 대체) |

⚠️ **same-model 잔존**: 후보 탐지 패턴 SET은 Claude가 저술 → 위험을 「제거」가 아니라 「적용을
결정론화」한 것(패턴 자체의 편향은 남음). 오너/Codex가 패턴 갱신을 주기 검토해 완화. 패턴은 `codex_tasks/trigger_config.json`에 외부화(팀이 도메인별로 정의·Claude 하드코딩 회피). 타 저장소 도입용 재사용 템플릿=`templates/codex-crossverify-gate/`.

## 2. 결정론 3종 (최소 생존 조건 구현)

| 조건(Codex) | 스크립트 | 동작 | 차단? |
|---|---|---|---|
| ① Claude 분리 후보 탐지 | `scripts/codex_trigger_scan.py` (규칙=`codex_tasks/trigger_config.json` 외부화·없으면 내장 기본값) | git diff를 고정 규칙(위험 경로×위험 토큰)으로 스캔→후보 출력/JSON | advisory(exit 0) |
| ② 상태·기한 관리 | `codex_tasks/pending.json` + `scripts/codex_ledger.py` | pending→executed→(corrections_required\|accepted)→closed 상태머신·기한 | — |
| ③ 미실행 고위험 제출 차단 | `scripts/codex_ledger.py --gate` · **`build_submission.py` 내장 게이트** · CI `verify.yml` | 고위험 미해결이면 **제출본 생성 exit 1**(음성 테스트 확인) · PR마다 CI 실행 | ✅ 제출 차단 실작동 |

**실행 예**:
```bash
python scripts/codex_trigger_scan.py --range origin/main...HEAD   # 후보 탐지(머지 전)
python scripts/codex_ledger.py open                              # 미종결 목록(세션/제출 전)
CODEX_TODAY=2026-07-24 python scripts/codex_ledger.py --gate     # 제출 차단 게이트
python scripts/codex_ledger.py validate                         # result_path 실재·고정4종 검증
```

**상태 규칙(게이밍 차단)**: 태스크 **파일 존재만으로 `executed` 아님** — `result_path`가 실재하고
고정 4종(주장·반증·판정·변경)이 있어야 실행 완료로 인정(`validate`가 검사). 이것이 v1 결함 ④
「생성만 된 검증 극장」의 차단점.

## 3. 트리거 (위험 기반 선택 — 우월성 미측정)

「매번」이 아니라 「위험 기반 선택」. ⚠️ **표시층도 예외 아님**: 폰트·여백 순수 변경이라도 **의미 토큰**
(계약·성과·수치·자격 격상)이 함께 바뀌면 트리거(v1은 카피 정제를 무조건 제외 → 카피가 자격을 격상하는
경우를 놓침). 판정은 `codex_trigger_scan.py`가 결정론적으로 — Claude가 「이건 표시층」이라 단독 제외 불가.

| 위험 클래스 | 예 | high? |
|---|---|---|
| demo_logic | icpFit·채점·라우팅·게이트 조건 | ✅ 차단대상 |
| submission_argument | 응모서 새 주장·엣지 재정의 | ✅ |
| bm_spec | 수익층·파트너 구조·여정 단계 | ✅ |
| canonical | CLAUDE.md 검증 수치·8원칙 | ✅ |
| numeric_or_copy | 수치 인접 카피·일반 문구 | 🟡 심사 |

## 4. 워크플로 (머지~제출)

1. **머지 전**: `codex_trigger_scan.py`로 후보 확인 → 고위험 후보에 `codex_tasks/<날짜>_<slug>_REFUTE.md`
   생성(템플릿 §6) + `pending.json`에 `status:pending` 등록. 커밋 로그에 `※ Codex 후보: <id>` 1줄 회수.
2. **오너 실행**: 태스크를 OpenAI CLI(Codex)에 붙여 실행 → 결과를 `_results/codex_<slug>_results.md`에
   커밋(고정 4종 포함) → `pending.json` `status:executed`.
3. **정정**: Claude 전건 정정·재검증(honesty guard·브라우저) → 오너 `accepted` → `status:closed`.
4. **제출 전**: `codex_ledger.py --gate` 통과 필수(고위험 미해결 0). 긴급 예외는 `waiver_reason`+오너 승인+만료일.

## 5. 과정 보존 (최소 6항 필수 — 길이 아닌 밀도)

결과 파일에 최소: ①주장 ②A 최강 근거 ③B 결정적 반례 ④코드·원문 증거 ⑤판정+남은 불확실성 ⑥최소 수정.

**⚠️ 헤딩 강제(기계 검사 대상·2026-07-28 추가)**: 결과 파일에는 **한국어 헤딩 `## 주장` `## 반증` `## 판정` `## 변경`** 을 반드시 포함(본문 언어는 자유·영문 헤딩 VERDICT/Scope 등만 쓰면 **마커 0으로 `closed`가 무효 처리**됨). `codex_ledger.py validate`가 4종 중 3+ 를 검사하고, **pre-commit 4번째 게이트**와 CI가 함께 차단한다.
근거: 2026-07-28 사고 — Codex가 `closed`로 갱신했으나 결과 파일이 영문 헤딩이라 CI가 **3커밋 연속 red**. 원인 발견이 늦은 이유는 `validate`가 **CI에만** 있고 로컬 훅에 없었기 때문 → 로컬 게이트로 승격(실질 강제는 로컬).
**Codex 지시문 말미에 항상 첨부할 문장**: 「결과 파일은 `## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함할 것. 상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.」
20라운드 자유 토론은 **고위험·논쟁적 주장에만** 선택(과정 길이가 아니라 새 반증·근거 밀도를 본다).

## 6. REFUTE 태스크 템플릿

```markdown
# Codex REFUTE — <대상> (YYYY-MM-DD)
## 역할 (2에이전트 대립)
- A(낙관): 이 변경이 왜 타당한지 최선 근거. B(비판·REFUTE-first): 과장·비약·미검증 단정·숨은 가정 적발. 기본값=의심.
## 검증 대상 주장 (전건)
1. <주장> — 근거: <>
## 지시
1. 웹서치·소스로 A/B 대립(과정 남길 것). 2. B 반증 생존분만 CONFIRM. 3. 최소스펙 재작성. 4. 변경점 표.
## 산출 (§5 최소 6항) → _results/codex_<slug>_results.md 커밋 + pending.json 상태 갱신
```

## 7. 효과 측정 (데이터 생기기 전 「강화」 금지)

월별 기록 대상(현재 **전부 0/미측정**): eligible 변경 수 · 태스크 생성률 · 기한 내 실행률 · REFUTE율 ·
수용 정정 수 · 검증 전후 재발 결함 수 · 중앙 검토시간. **기한 내 실행률·오류 저감이 나오기 전엔 이 루틴을
「검증 강화」로 부르지 않는다** — 현재는 **규율 + 결정론적 게이트**일 뿐(효과 미실증).

## 8. 남은 한계 (정직)

- **branch protection required check는 현 플랜에서 불가**(2026-07-24 확인: private+무료 → GitHub이
  "Upgrade to Pro or make public" 403). 따라서 GitHub 서버측 「머지 차단」은 미적용. 대신 **실질 강제는
  로컬**: ①`build_submission.py` 내장 게이트(제출본 생성 시 exit 1·조건③ 정위치) ②pre-commit 훅 3종
  (honesty·contract·confidential). CI `verify.yml`은 PR마다 **실행·표시**(시각 신호)하나 required 지정은
  플랜 잠금이라 물리 차단 아님 → 오너가 red PR 미머지(규율). 서버측 강제가 필요하면 public 전환 또는
  Pro 업그레이드(오너 판단·전략문서 노출 트레이드오프).
- 패턴 SET same-model 편향 잔존(§1).
- 효과 데이터 0(§7). 감사 추적성은 인정되나 「결론보다 유용」은 미측정.
- 근거: `_results/codex_routine_v1_results.md`(A/B 20라운드·NIST AI RMF·GitHub 문서 반영).
