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

def main():
    if not os.path.exists(PATTERN_FILE):
        print("=== 기밀 스윕: 패턴 파일 없음(confidential_patterns.local.txt) — 스킵 ===")
        return 0
    patterns = []
    for line in io.open(PATTERN_FILE, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#"):
            patterns.append(re.compile(line))
    if not patterns:
        print("=== 기밀 스윕: 패턴 0건 — 스킵 ===")
        return 0
    staged = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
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
        for i, line in enumerate(data.split("\n"), 1):
            for p in patterns:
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
