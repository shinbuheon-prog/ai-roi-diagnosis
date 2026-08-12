#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""게이트 실적 집계 (0원·로컬) — 「우리 규율이 실제로 무엇을 막았는가」를 수치로.

근거: 성장 리포트 VERIFY 축 권고 — 「codex_ledger 가 차단/통과/재발 건수를 집계」.
지금까지 게이트는 **돌기만 하고 실적이 집계되지 않았다.** 그래서 「규율이 있다」는
말은 할 수 있어도 「무엇을 몇 번 막았다」는 말은 못 했다.

집계 대상(전부 저장소 안 실물):
  1. `.metrics/gate_blocks.log` — pre-commit 이 실제로 **차단한** 횟수(게이트별)
  2. `codex_tasks/pending.json` — 교차검증 태스크의 오너 판정 분포
  3. `_results/` — 결과 파일 수
  4. `DEFECT_CLASSES.md` — 결함 클래스별 자동 exit 1 보유 여부

⚠️ 한계(정직):
  - `gate_blocks.log` 는 **차단된 것만** 기록한다. 통과 횟수는 남지 않으므로
    「차단률」은 계산할 수 없다. 분모 없는 수치를 만들지 않는다.
  - 이 수치는 **오류 통제의 활동량**이지 **산출물 품질이나 사업 성과가 아니다.**
"""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent


# pre-commit 이 기록하는 게이트 이름(훅과 일치해야 한다). 그 외 줄은 잡음으로 버린다.
KNOWN_GATES = {"honesty_guard", "contract_check", "confidential_sweep",
               "ledger_validate", "para_parity"}


def gate_blocks() -> tuple[Counter, int]:
    """(게이트별 차단 수, 형식 불명 줄 수). 로그에 다른 형식이 섞여 있어 화이트리스트로 거른다."""
    p = ROOT / ".metrics/gate_blocks.log"
    if not p.exists():
        return Counter(), 0
    c: Counter = Counter()
    noise = 0
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] in KNOWN_GATES:
            c[parts[1]] += 1
        elif line.strip():
            noise += 1
    return c, noise


def norm_verdict(v: str | None) -> str:
    """오너 판정을 4종으로 정규화. 원문이 자유 텍스트라 40종으로 흩어져 있었다."""
    if not v:
        return "(미판정)"
    s = v.strip()
    if s.startswith("CONFLICT"):
        return "충돌(오너 결정 필요)"
    if s.startswith("corrections_required"):
        return "정정 필요"
    if s.startswith("accepted"):
        return "무수정 통과"
    return "기타"


def ledger() -> tuple[int, Counter, int]:
    p = ROOT / "codex_tasks/pending.json"
    if not p.exists():
        return 0, Counter(), 0
    d = json.loads(p.read_text(encoding="utf-8"))
    tasks = d["tasks"] if isinstance(d, dict) and "tasks" in d else d
    verdicts = Counter(norm_verdict(t.get("owner_decision")) for t in tasks)
    unresolved = sum(1 for t in tasks if t.get("status") != "closed")
    return len(tasks), verdicts, unresolved


def defect_classes() -> tuple[int, int]:
    p = ROOT / "DEFECT_CLASSES.md"
    if not p.exists():
        return 0, 0
    rows = [l for l in p.read_text(encoding="utf-8").splitlines()
            if re.match(r"^\|\s*\*\*D\d", l)]
    with_gate = sum(1 for r in rows if "✅" in r)
    return len(rows), with_gate


def main() -> int:
    print("=== 게이트 실적 집계 (0원·로컬) ===")

    blocks, noise = gate_blocks()
    total_blocks = sum(blocks.values())
    print(f"\n[1] pre-commit 실차단 — 총 {total_blocks}회")
    if blocks:
        for name, n in blocks.most_common():
            print(f"    {name:<20} {n:>4}회")
    else:
        print("    (기록 없음 — .metrics/gate_blocks.log 미생성 또는 차단 0회)")
    if noise:
        print(f"    ⚠️ 형식 불명 {noise}줄 제외(로그에 다른 형식이 섞여 있음)")
    print("    ⚠️ 통과 횟수는 기록되지 않으므로 차단률은 산출하지 않는다.")

    n, verdicts, unresolved = ledger()
    print(f"\n[2] 교차벤더 검증 원장 — 태스크 {n}건 · 미해결 {unresolved}건")
    for v, c in verdicts.most_common():
        print(f"    {v:<22} {c:>4}건")
    results = len(list((ROOT / "_results").glob("*.md"))) if (ROOT / "_results").exists() else 0
    print(f"    결과 파일 {results}개 (태스크 1건 = 검증 의뢰 1회 · 결과 파일과 단위 다름)")

    total_d, gated_d = defect_classes()
    print(f"\n[3] 결함 클래스 — {total_d}종 중 「✅ 표기」 {gated_d}종")
    print("    ⚠️ 순환 주의: 이 값은 DEFECT_CLASSES.md 의 **표기**를 센 것이지")
    print("       게이트를 실행한 결과가 아니다. 자동 호출 경로는 pre-commit 뿐이고")
    print("       deploy_lag 는 `|| true` 로 걸려 있어 실제로는 차단하지 않는다.")

    print("\n⚠️ 위 수치는 **오류 통제의 활동량**이며, 산출물 품질·사업 수요의 증거가 아니다.")
    print("   수요·지불의사는 여전히 N=0.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
