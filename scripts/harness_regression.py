#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""CLAUDE.md 회귀 점검 트래커 (0원·로컬·비차단).

계기: theaxlabs Harness-R1 글(2026-08-13 검수) — 모델은 그대로 두고 **하네스**만
실패 사례 기반으로 편집. 핵심 원칙: 「그럴듯한 수정과 효과 있는 수정은 재실행으로만
구분된다」+ 광범위 규칙이 기존에 잘 되던 사례를 깨는 회귀 위험(7건 성공→0건 사례).

우리 프로젝트의 대응:
- CLAUDE.md 규칙 추가 = 이미 「3회 반복」+ 커밋 앵커 규율 있음(DEFECT_CLASSES.md) — 그 자체는 실천 중.
- **없던 것**: 새 규칙이 "과거에 잘 되던 정상 케이스"를 깨는지 재실행 검증하는 절차.

이 스크립트가 하는 일 (할 수 있는 만큼만):
- `scripts/harness_scenarios.json`의 시나리오별로 CLAUDE.md가 마지막 검증 이후
  바뀌었는지 **git 기준으로 추적**만 한다(결정론·0원).
- **판정 자체는 못 한다** — Python은 Claude를 호출할 수 없다. 실제 재실행 검증은
  Agent 툴로 사람이 지켜보며 수행하고, 그 결과를 `--mark-verified`로 기록한다.
- D2/D4/D6과 같은 층위의 한계: 의미 판단은 자동화 불가. 이 스크립트는 **추적기**이지
  **차단장치가 아니다**(exit는 항상 0).

실행:
    python scripts/harness_regression.py                       # 현황 리포트
    python scripts/harness_regression.py --mark-verified <id> pass|fail ["메모"]
    python scripts/harness_regression.py --selftest
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_PATH = ROOT / "scripts" / "harness_scenarios.json"
CLAUDE_MD = ROOT / "CLAUDE.md"


def _git(args: list[str]) -> str:
    # Windows에서 subprocess text=True는 시스템 코드페이지(cp949)를 쓴다 — CLAUDE.md
    # diff에 한글/일본어가 섞이면 UnicodeDecodeError로 stdout이 None이 된다(2026-08-13
    # 첫 실행에서 실제로 재현됨 — 이 스크립트 자체가 이 결함의 첫 재현 사례).
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True,
        encoding="utf-8", errors="replace", check=True,
    )
    return (result.stdout or "").strip()


def _current_head() -> str:
    return _git(["rev-parse", "HEAD"])


def _claude_md_changed_since(commit: str) -> bool:
    """CLAUDE.md가 commit 이후 바뀌었는지 — 바뀐 적 없으면 diff가 비어 있다."""
    try:
        diff = _git(["diff", commit, "HEAD", "--", "CLAUDE.md"])
    except subprocess.CalledProcessError:
        # commit이 존재하지 않거나(잘못된 SHA) 등 — 안전 측으로 "재검증 필요" 처리.
        return True
    return bool(diff.strip())


def load_scenarios() -> dict:
    return json.loads(SCENARIOS_PATH.read_text(encoding="utf-8"))


def save_scenarios(data: dict) -> None:
    SCENARIOS_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def status_of(sc: dict) -> tuple[str, str]:
    """(플래그, 설명) 반환."""
    if sc.get("last_verified_commit") is None:
        return "⬜", "미검증(신규)"
    if _claude_md_changed_since(sc["last_verified_commit"]):
        return "🟡", f"재검증 필요(CLAUDE.md가 {sc['last_verified_commit'][:8]} 이후 변경됨)"
    result = sc.get("last_verified_result") or "?"
    icon = "✅" if result == "pass" else ("🔴" if result == "fail" else "⬜")
    return icon, f"최신 검증됨 · 결과={result} · {sc.get('last_verified_date', '')}"


def main() -> int:
    print("=== CLAUDE.md 회귀 점검 트래커 (0원·로컬·비차단) ===\n")
    if not SCENARIOS_PATH.exists():
        print("⚠️ scripts/harness_scenarios.json 없음")
        return 0
    if not CLAUDE_MD.exists():
        print("⚠️ CLAUDE.md 없음")
        return 0

    data = load_scenarios()
    scenarios = data.get("scenarios", [])
    fail_cat = [s for s in scenarios if s.get("category") == "failure"]
    reg_cat = [s for s in scenarios if s.get("category") == "regression-risk"]

    def _print_group(title: str, group: list[dict]) -> None:
        print(f"--- {title} ({len(group)}건) ---")
        for sc in group:
            flag, desc = status_of(sc)
            print(f"  {flag} {sc['id']:<28} {desc}")
            print(f"     rule: {sc['rule_ref']}")
        print()

    _print_group("failure(양성 — 규칙이 막아야 함)", fail_cat)
    _print_group("regression-risk(음성 — 규칙이 깨면 안 됨)", reg_cat)

    need_recheck = sum(1 for s in scenarios if status_of(s)[0] in ("⬜", "🟡"))
    print(f"합계 {len(scenarios)}건 중 {need_recheck}건 미검증/재검증 필요.")
    print("\n⚠️ 이 숫자는 차단 조건이 아니다(exit 0 고정) — 판정은 사람이 Agent 툴로 재실행해야 한다.")
    print("   재실행 후: python scripts/harness_regression.py --mark-verified <id> pass|fail")
    return 0


def mark_verified(scenario_id: str, result: str, note: str = "") -> int:
    if result not in ("pass", "fail"):
        print(f"ERROR: result는 pass|fail만 허용 (받음: {result})")
        return 2
    data = load_scenarios()
    for sc in data.get("scenarios", []):
        if sc["id"] == scenario_id:
            sc["last_verified_commit"] = _current_head()
            sc["last_verified_date"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            sc["last_verified_result"] = result
            if note:
                sc["last_verified_note"] = note
            save_scenarios(data)
            print(f"✅ 기록됨: {scenario_id} = {result} (commit {sc['last_verified_commit'][:8]})")
            return 0
    print(f"ERROR: 시나리오 id '{scenario_id}' 없음")
    return 2


def selftest() -> int:
    """staleness 판정 로직 검증 — 실제 git 이력에 대해 합성 커밋으로 확인."""
    ok = True
    try:
        head = _current_head()
    except Exception as e:
        print(f"❌ git 확인 실패: {e}")
        return 1

    # 케이스 1: HEAD 자체를 last_verified_commit으로 두면 "변경 없음"이어야 한다.
    changed = _claude_md_changed_since(head)
    if changed:
        print("❌ HEAD==last_verified인데 변경됨으로 판정(오탐)")
        ok = False
    else:
        print("✅ HEAD==last_verified → 변경 없음 정상 판정")

    # 케이스 2: 존재하지 않는 가짜 SHA는 안전 측(재검증 필요)으로 떨어져야 한다.
    fake = "0000000000000000000000000000000000dead"
    changed_fake = _claude_md_changed_since(fake)
    if not changed_fake:
        print("❌ 존재하지 않는 커밋인데 '변경 없음'으로 판정(안전하지 않음)")
        ok = False
    else:
        print("✅ 존재하지 않는 커밋 → 안전 측(재검증 필요)으로 판정")

    # 케이스 3: 시나리오 JSON이 최소 스키마를 만족하는지.
    if SCENARIOS_PATH.exists():
        data = load_scenarios()
        scenarios = data.get("scenarios", [])
        required = {"id", "category", "rule_ref", "prompt", "expected_behavior"}
        for sc in scenarios:
            missing = required - sc.keys()
            if missing:
                print(f"❌ {sc.get('id', '?')} 필드 누락: {missing}")
                ok = False
        if not any(s.get("category") == "failure" for s in scenarios):
            print("❌ failure 카테고리 시나리오 0건")
            ok = False
        if not any(s.get("category") == "regression-risk" for s in scenarios):
            print("❌ regression-risk 카테고리 시나리오 0건")
            ok = False
        if ok:
            print(f"✅ 시나리오 {len(scenarios)}건 스키마 정상(failure+regression-risk 둘 다 존재)")
    else:
        print("❌ harness_scenarios.json 없음")
        ok = False

    print("--- 셀프테스트 " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--selftest" in argv:
        raise SystemExit(selftest())
    if "--mark-verified" in argv:
        i = argv.index("--mark-verified")
        rest = argv[i + 1:]
        if len(rest) < 2:
            print("사용법: --mark-verified <id> pass|fail [\"메모\"]")
            raise SystemExit(2)
        sid, res = rest[0], rest[1]
        note = rest[2] if len(rest) > 2 else ""
        raise SystemExit(mark_verified(sid, res, note))
    raise SystemExit(main())
