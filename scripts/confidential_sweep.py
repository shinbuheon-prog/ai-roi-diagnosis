# -*- coding: utf-8 -*-
"""기밀 실명 스윕 — 커밋 전 3번째 게이트 (2026-07-10 신설)

배경: 2026-07-10 세션에서 기밀 실명 잔재가 3차례 수동 grep을 통과해
커밋된 사례 발생(범위 누락·확장자 누락). 수동 스윕을 기계화한다.

동작:
- 패턴 파일 `confidential_patterns.local.txt`(저장소 루트·**gitignored**)에서
  정규식을 1줄 1패턴으로 읽는다(#=주석). 파일이 없으면 스킵(exit 0).
  → 기밀 이름 목록 자체가 저장소에 남지 않는 구조.
- git 스테이징된 파일 전체(확장자 불문·바이너리 제외)를 스캔.
- 매치 시 파일:라인 출력 후 exit 1(커밋 차단).

패턴 추가: confidential_patterns.local.txt 에 한 줄 추가하면 즉시 적용.
"""
import io, re, subprocess, sys, os

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERN_FILE = os.path.join(ROOT, "confidential_patterns.local.txt")

# 공개 패턴(저장소 추적) — 제품명 등 기밀이 아닌 마스킹 대상. fresh checkout·CI에서도 작동해야 하므로 커밋한다.
# 로컬 패턴(gitignored) — 고객 실명 등 저장소에 남기면 안 되는 것. 없으면 그만큼만 스킵.
PUBLIC_PATTERN_FILE = os.path.join(ROOT, "masking_patterns.txt")


def _load(path, patterns):
    """패턴 파일 1개를 읽어 (정규식, 적용경로|None) 튜플로 누적."""
    scope = None
    for line in io.open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.upper().startswith("SCOPE:"):
            raw = line.split(":", 1)[1].strip()
            scope = None if raw in ("", "*") else re.compile(raw)
            continue
        patterns.append((re.compile(line), scope))


def main():
    if not os.path.exists(PUBLIC_PATTERN_FILE) and not os.path.exists(PATTERN_FILE):
        print("=== 기밀 스윕: 패턴 파일 없음 — 스킵 ===")
        return 0
    # 패턴은 (정규식, 적용경로정규식|None) 튜플.
    # `SCOPE:<경로정규식>` 헤더 이후의 패턴은 그 경로에만 적용된다(예: 제출물·공개물 전용).
    # `SCOPE:*` 또는 `SCOPE:` 로 해제(이후는 전 경로 적용).
    # 근거: 제품명 등은 내부 문서에서는 정상 표기이므로 전역 차단하면 커밋이 불가능해진다.
    patterns = []
    for pf in (PUBLIC_PATTERN_FILE, PATTERN_FILE):
        if os.path.exists(pf):
            _load(pf, patterns)
    if not patterns:
        print("=== 기밀 스윕: 패턴 0건 — 스킵 ===")
        return 0
    # core.quotepath=false 필수 — 기본값이면 한글·일본어 파일명이 "\354\235..." 로
    # 이스케이프돼 os.path.isfile()에서 전부 스킵된다(2026-07-28 발견: 응모서·제출본이
    # 기밀 스윕 대상에서 통째로 빠져 있었다).
    staged = subprocess.run(
        ["git", "-c", "core.quotepath=false", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True, cwd=ROOT).stdout.decode("utf-8", "replace").split("\n")
    staged = [f.strip().strip('"') for f in staged if f.strip()]
    hits = []
    for rel in staged:
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            continue
        try:
            data = io.open(path, encoding="utf-8", errors="strict").read()
        except (UnicodeDecodeError, OSError):
            continue  # 바이너리·비UTF8 스킵
        rel_posix = rel.replace("\\", "/")
        active = [p for p, sc in patterns if sc is None or sc.search(rel_posix)]
        if not active:
            continue
        for i, line in enumerate(data.split("\n"), 1):
            for p in active:
                if p.search(line):
                    hits.append(f"  {rel}:{i}  [{p.pattern}]")
    print(f"=== 기밀 스윕 (스테이징 {len(staged)}파일 × 패턴 {len(patterns)}건) ===")
    if hits:
        print("🔴 기밀 패턴 검출 — 커밋 차단:")
        for h in hits[:20]:
            print(h)
        return 1
    print("✅ 검출 0 — 통과.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
