# 훅 정본 (2026-08-12 신설)

⚠️ **문제**: `.git/hooks/` 는 git 이 추적하지 않는다. 그래서 지금까지 pre-commit 게이트는
**한 대의 PC에만 존재**했고, 저장소·CI·다른 클론 어디에도 정본이 없었다.
그런데 응모서는 이를 「훅 강제·물리 차단·가동 중」으로 서술했다(critic 적대검증 지적 4).

**정본은 이 디렉터리다.** `.git/hooks/pre-commit` 은 여기서 복사된 사본이다.

## 설치

```bash
git config core.hooksPath hooks        # 권장 — 이 디렉터리를 직접 훅 경로로
# 또는
cp hooks/pre-commit .git/hooks/pre-commit
```

## 실행 게이트 (순서대로, 하나라도 실패하면 커밋 차단)

| # | 게이트 | 차단 |
|---|---|---|
| 1 | `roi_honesty_guard.py` | ✅ exit 1 |
| 2 | `roi_contract_check.py` | ✅ exit 1 |
| 3 | `confidential_sweep.py` | ✅ exit 1 |
| 4 | `roi_para_parity.py` (C7) | ✅ exit 1 |
| 5 | `roi_deploy_lag.py` | ⚠️ **경고만**(`\|\| true`) — 차단하지 않는다 |
| 6 | `codex_ledger.py validate` | ✅ exit 1 |

## 한계 (정직)

- `git commit --no-verify` **한 플래그로 우회된다.**
- branch protection 은 private+무료 플랜이라 **서버측 차단 불가**(CLAUDE.md §3).
- 따라서 「물리 차단」이 아니라 **「로컬 규율 + CI 시각 신호」**가 정확한 표현이다.
- CI(`verify.yml`)가 도는 게이트만 우회 불가에 가깝다.
