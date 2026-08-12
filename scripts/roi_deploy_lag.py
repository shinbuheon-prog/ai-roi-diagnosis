#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""배포 지연 게이트 (0원·로컬) — 「라이브 미반영」 결함 클래스 차단.

근거: 2026-08-03~08-12 라이브 9일 정지. deploy_pages/ 를 건드린 커밋 8개가
로컬에만 있었고, 그동안 「반영했다」고 보고했다. 같은 지적이 기록상 5회째다.
검출은 되는데(사람이 나중에 발견) 예방이 없었다 = FAIL 축 최약의 실체.

이 스크립트가 답하는 질문: **재발하면 무엇이 exit 1을 내는가.**

동작:
  기본       — 미푸시 상태를 보고하고 **exit 0**(커밋 흐름을 막지 않는다).
               pre-commit에 걸어 두면 다음 커밋 때 눈에 띈다.
  --strict   — deploy_pages/ 변경이 미푸시면 **exit 1**.
               「완료 보고 전」·「반영했다고 말하기 전」에 돌린다.
  --selftest — 자체 검사.

⚠️ 한계(정직):
  - push 되었는지만 본다. **Cloudflare 배포 성공 여부는 확인하지 않는다**
    (그건 `gh run list`가 필요하고 네트워크·인증에 의존한다).
  - origin/main 참조가 없으면(fetch 이력 없음) 판정 불가 → 그 사실을 출력하고 exit 0.
"""
from __future__ import annotations
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

WATCH = "deploy_pages/"   # 라이브에 실제로 나가는 디렉터리 (deploy.yml paths 와 일치)
REMOTE = "origin/main"


def sh(*args: str) -> tuple[int, str]:
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip()


def remote_exists() -> bool:
    rc, _ = sh("git", "rev-parse", "--verify", "--quiet", REMOTE)
    return rc == 0


def unpushed_commits() -> list[str]:
    """origin/main 에 없는 로컬 커밋 (oneline)."""
    rc, out = sh("git", "log", "--oneline", f"{REMOTE}..HEAD")
    return [l for l in out.splitlines() if l.strip()] if rc == 0 else []


def unpushed_touching_watch() -> list[str]:
    """그중 WATCH 를 건드린 커밋."""
    rc, out = sh("git", "log", "--oneline", f"{REMOTE}..HEAD", "--", WATCH)
    return [l for l in out.splitlines() if l.strip()] if rc == 0 else []


def report(strict: bool) -> int:
    print("=== 배포 지연 게이트 (0원·로컬) ===")
    if not remote_exists():
        print(f"⚠️ {REMOTE} 참조 없음 — 판정 불가(fetch 이력 없음). 통과 처리.")
        return 0

    ahead = unpushed_commits()
    live = unpushed_touching_watch()

    if not ahead:
        print(f"✅ 미푸시 커밋 0 — 로컬과 {REMOTE} 동기.")
        return 0

    print(f"미푸시 커밋 {len(ahead)}건 · 그중 {WATCH} 변경 {len(live)}건")
    for l in live[:10]:
        print(f"   🔴 {l}")

    if not live:
        print(f"🟡 {WATCH} 변경은 없음 — 라이브 영향 없는 커밋만 미푸시(문서·스크립트 등).")
        return 0

    print()
    print(f"🔴 라이브({WATCH})에 나갈 변경이 push 되지 않았다.")
    print("   → 이 상태에서 「반영했다」고 보고하면 2026-08-03~12 사고의 재발이다.")
    print("   해소: git push origin main  (그 후 gh run list 로 배포 성공까지 확인)")
    return 1 if strict else 0


def selftest() -> int:
    """계약 검사 — 이 스크립트가 보는 경로가 실제 배포 트리거와 일치하는가."""
    ok = True
    try:
        wf = open(".github/workflows/deploy.yml", encoding="utf-8").read()
    except OSError:
        print("⚠️ deploy.yml 없음 — 경로 일치 검사 생략")
        wf = ""
    if wf and WATCH.rstrip("/") not in wf:
        print(f"❌ deploy.yml 의 트리거 경로에 {WATCH} 가 없다 — 감시 대상이 실제 배포와 어긋난다")
        ok = False
    elif wf:
        print(f"✅ deploy.yml 트리거 경로에 {WATCH} 존재 — 감시 대상 일치")

    if not remote_exists():
        print(f"⚠️ {REMOTE} 없음 — 원격 의존 검사 생략(정상 동작: 판정 불가 → exit 0)")
    else:
        print(f"✅ {REMOTE} 참조 존재")

    # 함수가 예외 없이 도는지
    unpushed_commits(); unpushed_touching_watch()
    print("✅ 조회 함수 정상")
    print("--- 셀프테스트 " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        raise SystemExit(selftest())
    raise SystemExit(report(strict="--strict" in args))
