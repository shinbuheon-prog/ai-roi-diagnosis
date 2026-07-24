# -*- coding: utf-8 -*-
"""제출본 변환기 — 응모서 마스터 MD → 폼 첨부용 제출본 MD.

처리 3종 (마스터는 불변·제출본만 생성):
  1. 내부 상대링크 제거: [라벨](비http 경로) → 라벨 (외부 http/https 링크는 유지)
  2. 「제출본 제외」 마킹 섹션 드롭: 헤딩에 '제출본 제외'가 포함된 섹션 전체
  3. 마스킹 게이트: 출력물에 개인명·비공용 이메일이 남으면 exit 1 (생성 실패)

사용: python scripts/build_submission.py <입력.md> [-o 출력.md]
      python scripts/build_submission.py --selftest
"""
import argparse
import io
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

# 개인 특정 패턴(출력물에 있으면 FAIL). 법인 공용 채널은 허용.
MASK_PATTERNS = [
    r"大森", r"富憲", r"신부헌", r"buheon", r"中澤", r"中沢",
    r"나츠미", r"나카자와", r"오모리",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMAIL_ALLOW = {"info@classmethod.kr"}

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s")


def strip_internal_links(text: str):
    """비 http(s) 링크를 라벨 텍스트로 치환. 제거 건수 반환."""
    removed = 0

    def repl(m):
        nonlocal removed
        label, target = m.group(1), m.group(2).strip()
        if target.startswith(("http://", "https://")):
            return m.group(0)
        removed += 1
        return label

    return LINK_RE.sub(repl, text), removed


def drop_excluded_sections(lines):
    """헤딩에 '제출본 제외'가 포함된 섹션(다음 동급 이상 헤딩 전까지)을 드롭."""
    out, dropped = [], []
    skip_level = None
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            if skip_level is not None and level <= skip_level:
                skip_level = None
            if skip_level is None and "제출본 제외" in line:
                skip_level = level
                dropped.append(line.strip())
                continue
        if skip_level is None:
            out.append(line)
    return out, dropped


def masking_gate(text: str):
    """개인 특정 잔재 검출. 위반 목록 반환(빈 리스트 = 통과)."""
    hits = []
    for pat in MASK_PATTERNS:
        for m in re.finditer(pat, text):
            line_no = text.count("\n", 0, m.start()) + 1
            hits.append(f"L{line_no}: 개인명 패턴 '{pat}'")
    for m in EMAIL_RE.finditer(text):
        if m.group(0).lower() not in EMAIL_ALLOW:
            line_no = text.count("\n", 0, m.start()) + 1
            hits.append(f"L{line_no}: 비공용 이메일 '{m.group(0)}'")
    return hits


def build(src: Path, dst: Path) -> int:
    text = src.read_text(encoding="utf-8")
    lines, dropped = drop_excluded_sections(text.splitlines(keepends=True))
    body, n_links = strip_internal_links("".join(lines))
    header = (
        f"> 📄 제출본 (원본: `{src.name}` · 자동 생성 `scripts/build_submission.py`)\n"
        f"> 내부 작업 링크 {n_links}건 제거 · 내부 섹션 {len(dropped)}건 제외 · 마스킹 게이트 통과\n\n"
    )
    out_text = header + body
    hits = masking_gate(out_text)
    if hits:
        print("❌ 마스킹 게이트 FAIL — 제출본 미생성:")
        for h in hits[:20]:
            print("  " + h)
        return 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"✅ 제출본 생성: {dst}")
    print(f"   내부 링크 제거 {n_links}건 · 섹션 드롭 {len(dropped)}건: {[d[:40] for d in dropped]}")
    print("   마스킹 게이트: 개인명 0 · 비공용 이메일 0")
    return 0


def selftest() -> int:
    fixture = (
        "# 제목\n"
        "본문 [내부](../strategy/x.md) 와 [외부](https://example.com) 링크.\n"
        "## 2-9. 체크 〔내부 체크리스트·제출본 제외〕\n"
        "- 비밀 항목\n"
        "## 다음 섹션\n"
        "공개 내용 info@classmethod.kr 연락.\n"
    )
    lines, dropped = drop_excluded_sections(fixture.splitlines(keepends=True))
    body, n = strip_internal_links("".join(lines))
    ok = True
    ok &= n == 1 and "[외부](https://example.com)" in body and "내부" in body and "../strategy" not in body
    ok &= len(dropped) == 1 and "비밀 항목" not in body and "공개 내용" in body
    ok &= masking_gate(body) == []
    ok &= masking_gate("大森さん메모 x@y.com") != []
    print("✅ selftest PASS" if ok else "❌ selftest FAIL")
    return 0 if ok else 1


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?", help="입력 마스터 MD")
    ap.add_argument("-o", "--out", help="출력 경로(기본: cac2/submission/<원본명>_제출본.md)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        sys.exit(selftest())
    if not args.src:
        ap.error("입력 파일 필요 (또는 --selftest)")
    # ── Codex 제출 게이트(루틴 v2 조건③): 미해결 고위험 교차검증이 있으면 제출본 생성 차단 ──
    _here = Path(__file__).resolve().parent
    _g = subprocess.run(
        [sys.executable, str(_here / "codex_ledger.py"), "--gate"],
        env={**os.environ, "CODEX_TODAY": date.today().isoformat()},
    )
    if _g.returncode != 0:
        print("🔴 제출본 생성 차단: Codex 교차검증 미해결(고위험). 해소 후 재실행 — codex_tasks/ROUTINE.md §4.")
        sys.exit(1)
    src = Path(args.src)
    dst = Path(args.out) if args.out else Path("cac2/submission") / (src.stem + "_제출본.md")
    sys.exit(build(src, dst))


if __name__ == "__main__":
    main()
