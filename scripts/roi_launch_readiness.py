#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""launch/ 준비도 게이트 (0원·로컬) — 「8/28 전까지 문서만」 원칙의 실측 대조.

근거: launch/README.md는 「실행은 8/28 이후, 그전엔 문서만」이라 선언한다.
그런데 「준비됐다」는 말이 실제로 준비됐다는 증거가 되려면, **미해결 항목이
몇 개 남았는지 숫자로 세는 장치**가 있어야 한다 — 오늘 하루 배운 것 그대로
(D2: 라벨을 달았다고 과장이 사라지지 않는다).

무엇을 세는가: launch/*.md 안의 **미해결 마커**:
  - `[ ]`            — 체크리스트 미완료
  - `미확정` / `확인 필요` / `미정`  — 명시적 블로커
  - `[ ]원` / `[ ]영업일` 등 `[ ]` 안의 빈 값 — 계약서 빈칸

이 스크립트는 **차단하지 않는다**(exit는 항상 0) — launch/는 8/28 전까지
의도적으로 미완성 상태이기 때문이다. 대신 **무엇이 몇 개 남았는지 보고**해서
「일정 퀄리티 이상」을 사람이 판단할 근거를 준다.

⚠️ 한계: 텍스트 마커 카운트일 뿐이다. 「의미상 해결됐는데 마커만 안 지운 것」과
「진짜 미해결」을 구분하지 못한다 — 사람이 최종 판단한다.
"""
from __future__ import annotations
import re
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
LAUNCH = ROOT / "launch"

MARKERS = {
    "체크리스트 미완료 [ ]": re.compile(r"^\s*-\s*\[\s\]", re.MULTILINE),
    "빈칸 [ ]원/일 등": re.compile(r"\[\s\](?:원|영업일|일 내|지방법원)"),
    "「미확정」": re.compile(r"미확정"),
    "「확인 필요」": re.compile(r"확인\s*필요"),
    "「미정」": re.compile(r"미정(?!\S)"),
}

# 오너 액션이 필요한 것으로 이미 알려진 항목(정상 — 감산하지 않는다).
# 이 목록에 없는데 마커가 나오면 "새로 생긴 미해결"일 수 있다.
KNOWN_OWNER_BLOCKERS = [
    "가격 3값", "서명권한", "전결", "인보이스 재사용", "명단",
    "변호사", "재무 담당",
]


def scan_file(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8")
    return {name: len(pat.findall(text)) for name, pat in MARKERS.items()}


def main() -> int:
    print("=== launch/ 준비도 게이트 (0원·로컬·비차단) ===\n")
    if not LAUNCH.exists():
        print("⚠️ launch/ 없음 — 아직 신설 전")
        return 0

    files = sorted(LAUNCH.glob("*.md"))
    total: Counter = Counter()
    per_file: list[tuple[str, int]] = []

    for f in files:
        counts = scan_file(f)
        n = sum(counts.values())
        per_file.append((f.name, n))
        for k, v in counts.items():
            total[k] += v

    print(f"검사 파일 {len(files)}개\n")
    print("--- 파일별 미해결 마커 수 ---")
    for name, n in sorted(per_file, key=lambda x: -x[1]):
        flag = "🔴" if n > 5 else ("🟡" if n > 0 else "✅")
        print(f"  {flag} {name:<50} {n:>3}건")

    print("\n--- 마커 종류별 합계 ---")
    for k, v in total.most_common():
        print(f"  {k:<24} {v:>3}건")

    grand = sum(total.values())
    print(f"\n합계: {grand}건")
    print("\n⚠️ 이 숫자는 차단 조건이 아니다(exit 0 고정) — launch/는 8/28 전까지")
    print("   의도적 미완성이 정상이다. 이 스크립트는 '몇 개 남았는지'만 센다.")
    print(f"   알려진 오너 블로커 항목({len(KNOWN_OWNER_BLOCKERS)}개)은 정상 미해결로 간주:")
    print("   " + " · ".join(KNOWN_OWNER_BLOCKERS))
    return 0


def selftest() -> int:
    """마커 정규식이 실제로 매치하는지 — 합성 텍스트로 검증."""
    import tempfile
    ok = True
    sample = (
        "- [ ] 항목1\n"
        "금액: [ ]원\n"
        "이건 미확정입니다.\n"
        "변호사 확인 필요.\n"
    )
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "sample.md"
        p.write_text(sample, encoding="utf-8")
        counts = scan_file(p)
    expected_nonzero = ["체크리스트 미완료 [ ]", "빈칸 [ ]원/일 등", "「미확정」", "「확인 필요」"]
    for k in expected_nonzero:
        if counts.get(k, 0) < 1:
            print(f"❌ 마커 미검출: {k}")
            ok = False
        else:
            print(f"✅ 마커 검출: {k} = {counts[k]}")
    print("--- 셀프테스트 " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        raise SystemExit(selftest())
    raise SystemExit(main())
