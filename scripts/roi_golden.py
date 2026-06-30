"""자격화/진단 룰 calibration — 골든셋 일치율 (0원·내부).

룰 엔진(rule_diagnose)의 grade·SDR verdict가 **도메인 판단 라벨**(roi_golden.json)과
얼마나 일치하나 측정. 불일치 = 룰이 직관과 어긋나는 엣지/텐션 = 룰 refine 후보.

⚠️ 정직성: 이건 **합성 골든셋 calibration**(내부 일관성)이지 **실고객 정확도 아님**.
   실 정확도 게이트(일치율 ≥70% 등)는 실고객 전문가 라벨 필요. 본 하네스는
   「룰이 도메인 직관과 어긋나는 곳」을 0원으로 잡는 내부 점검.

실행: python scripts/roi_golden.py
"""

from __future__ import annotations

import json
import sys

from roi_multiagent_diagnose import rule_diagnose, SAMPLES_PATH  # noqa
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

GOLDEN = Path(__file__).resolve().parent / "roi_golden.json"


def main() -> int:
    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"]
    g_hit = v_hit = 0
    rows, mism = [], []
    for c in cases:
        d = rule_diagnose(c)
        g_ok = d["grade"] == c["expected_grade"]
        v_ok = d["sdr"]["verdict"] == c["expected_verdict"]
        g_hit += g_ok; v_hit += v_ok
        mark = "✅" if (g_ok and v_ok) else "⚠️"
        rows.append(f"  {mark} {c['id']:14s} grade {d['grade']}({'=' if g_ok else '≠'}{c['expected_grade']}) "
                    f"· verdict {d['sdr']['verdict']}({'=' if v_ok else '≠'}{c['expected_verdict']}) "
                    f"· total={d['total_pct']}%")
        if not (g_ok and v_ok):
            mism.append(f"  - {c['id']}: {c['note']} → 룰 grade {d['grade']}/{d['total_pct']}% vs 기대 {c['expected_grade']}")

    n = len(cases)
    print("=== 룰 calibration 골든셋 일치율 (합성·내부·0원) ===")
    print("\n".join(rows))
    print(f"\ngrade 일치율 {g_hit}/{n} = {g_hit/n*100:.0f}% · SDR verdict 일치율 {v_hit}/{n} = {v_hit/n*100:.0f}%")
    if mism:
        print("\n[불일치 = 룰 refine 후보 — 단순 평균이 직관과 어긋나는 엣지]")
        print("\n".join(mism))
    print("\n⚠️ 합성 calibration(내부 일관성)이지 실고객 정확도 아님. 실 정확도=전문가 라벨 게이트.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
