#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""배포 지연 게이트 (0원·로컬) — 「라이브 미반영」 결함 클래스 차단.

근거: 2026-08-03~08-12 라이브 9일 정지. deploy_pages/ 를 건드린 커밋 8개가
로컬에만 있었고, 그동안 「반영했다」고 보고했다.

⚠️ v2 정정(2026-08-12·critic 적대검증 반영): v1 은 `origin/main..HEAD` 만 봐서
**커밋되지 않은 워킹트리 변경을 전혀 보지 않았다.** 만든 직후 실제로
미커밋 8건 상태에서 「✅ 동기」를 출력했다 — 게이트가 아니라 라벨이었다.
또 git 호출 실패를 빈 결과로 흘려 **fail-open**이었다.

이제 3단계를 본다:
  ① 워킹트리   — deploy_pages/ 에 커밋되지 않은 변경이 있는가
  ② 미푸시     — deploy_pages/ 를 건드린 커밋이 origin/main 에 없는가
  ③ 배포 성공  — **보지 않는다**(gh run list 필요·네트워크 의존). 한계로 명시.

동작:
  기본       — 보고 후 exit 0 (pre-commit 흐름을 막지 않는다)
  --strict   — ① 또는 ② 해당 시 exit 1. 「반영했다」고 말하기 전에 돌린다.
  --selftest — check() 를 실제로 호출하는 검사(자기 자신과만 합의하지 않도록).
"""
from __future__ import annotations
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
WATCH = "deploy_pages/"     # deploy.yml 의 트리거 경로와 일치해야 한다
REMOTE = "origin/main"


class GitError(RuntimeError):
    """git 호출 실패 — 빈 결과로 흘리지 않는다(fail-open 금지)."""


def sh(*args: str) -> str:
    p = subprocess.run(args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=str(ROOT))
    if p.returncode != 0:
        raise GitError(f"{' '.join(args)} → rc={p.returncode} {(p.stderr or '').strip()[:120]}")
    return (p.stdout or "").strip()


def remote_exists() -> bool:
    try:
        sh("git", "rev-parse", "--verify", "--quiet", REMOTE)
        return True
    except GitError:
        return False


def dirty_worktree() -> list[str]:
    """① deploy_pages/ 의 미커밋 변경(스테이지·언스테이지·untracked 포함)."""
    out = sh("git", "status", "--porcelain", "--", WATCH)
    return [l for l in out.splitlines() if l.strip()]


def unpushed_touching_watch() -> list[str]:
    """② deploy_pages/ 를 건드린 미푸시 커밋."""
    out = sh("git", "log", "--oneline", f"{REMOTE}..HEAD", "--", WATCH)
    return [l for l in out.splitlines() if l.strip()]


def check(strict: bool = False, quiet: bool = False) -> int:
    def say(*a):
        if not quiet:
            print(*a)

    say("=== 배포 지연 게이트 v2 (0원·로컬) ===")
    try:
        dirty = dirty_worktree()
    except GitError as e:
        say(f"🔴 판정 불가 — git 호출 실패: {e}")
        return 1 if strict else 0

    if not remote_exists():
        say(f"⚠️ {REMOTE} 참조 없음 — ②미푸시 판정 불가.")
        unpushed: list[str] = []
        remote_ok = False
    else:
        remote_ok = True
        try:
            unpushed = unpushed_touching_watch()
        except GitError as e:
            say(f"🔴 판정 불가 — git 호출 실패: {e}")
            return 1 if strict else 0

    bad = False
    if dirty:
        bad = True
        say(f"🔴 ① 워킹트리에 {WATCH} 미커밋 변경 {len(dirty)}건")
        for l in dirty[:8]:
            say("     " + l)
    else:
        say(f"✅ ① {WATCH} 워킹트리 깨끗")

    if remote_ok:
        if unpushed:
            bad = True
            say(f"🔴 ② {WATCH} 를 건드린 미푸시 커밋 {len(unpushed)}건")
            for l in unpushed[:8]:
                say("     " + l)
        else:
            say(f"✅ ② 미푸시 커밋 없음 ({REMOTE} 동기)")

    say("⚠️ ③ 배포 성공 여부는 보지 않는다 — `gh run list` 로 별도 확인.")

    if bad:
        say("")
        say("→ 이 상태에서 「라이브에 반영했다」고 보고하면 2026-08-03~12 사고의 재발이다.")
        say("   해소: git add/commit → git push origin main → gh run list 로 배포 성공 확인")
        return 1 if strict else 0
    return 0


def selftest() -> int:
    """check() 를 **실제로 호출**해 검사한다(판정식을 복제해 자기와 비교하지 않는다)."""
    ok = True

    wf = ROOT / ".github/workflows/deploy.yml"
    if not wf.exists():
        print("❌ deploy.yml 없음 — 감시 경로가 실제 배포와 일치하는지 확인 불가")
        ok = False
    else:
        txt = wf.read_text(encoding="utf-8")
        if WATCH.rstrip("/") not in txt:
            print(f"❌ deploy.yml 트리거 경로에 {WATCH} 없음 — 감시 대상 불일치")
            ok = False
        else:
            print(f"✅ deploy.yml 트리거 경로에 {WATCH} 존재")

    # check() 실제 호출 — 예외 없이 0/1 중 하나를 돌려주는가
    rc = check(strict=True, quiet=True)
    if rc not in (0, 1):
        print(f"❌ check() 반환값 이상: {rc}")
        ok = False
    else:
        state = "위반 있음(1)" if rc == 1 else "위반 없음(0)"
        print(f"✅ check(strict=True) 실행 → {state}")

    # fail-open 회귀 방지: GitError 가 0 으로 흡수되지 않는지
    try:
        sh("git", "rev-parse", "--verify", "--quiet", "refs/heads/__no_such_branch__")
        print("❌ 존재하지 않는 ref 조회가 성공으로 처리됨(fail-open 회귀)")
        ok = False
    except GitError:
        print("✅ git 실패가 예외로 전파됨(fail-open 아님)")

    print("--- 셀프테스트 " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        raise SystemExit(selftest())
    raise SystemExit(check(strict="--strict" in args))
