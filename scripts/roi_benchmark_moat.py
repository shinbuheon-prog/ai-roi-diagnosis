"""데이터 복리 해자 시뮬 — N이 쌓일수록 업종 ROI 벤치마크가 정밀해진다(모방난).

뾰족한 엣지(자루)=「익명 누적→업종 실시간 벤치마크」의 **형성 메커니즘을 0원으로 실증**.
N(누적 진단) 증가 → (a)k-익명 셀 unlock (b)벤치마크 표준오차↓(~1/√N) → 후발이 못 따라옴.

⚠️ 정직성: **합성 몬테카를로**(실 트래픽 아님·N=0 콜드스타트). 해자의 *메커니즘*을 보이는 것이지
   해자가 *형성됐다*가 아님. 실 형성=수요 게이트(트래픽·채택) 후.

실행(0원): python scripts/roi_benchmark_moat.py
"""

from __future__ import annotations

import argparse
import math
import random
import statistics
import sys

from roi_multiagent_diagnose import rule_diagnose, FIELD_AXIS

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

INDUSTRIES = ["IT_SW", "FIN", "MFG", "RETAIL", "MED", "PUBLIC", "ETC"]
K_ANON = 5


def synth(rng: random.Random) -> dict:
    s = {"industry": rng.choice(INDUSTRIES)}
    for f, (_a, opts) in FIELD_AXIS.items():
        s[f] = rng.choice(opts)
    return s


def snapshot(n: int, rng: random.Random) -> dict:
    cells = {}
    for _ in range(n):
        o = synth(rng)
        d = rule_diagnose(o)
        cells.setdefault(o["industry"], []).append(d["total_pct"])
    unlocked = {k: v for k, v in cells.items() if len(v) >= K_ANON}   # k-익명 통과
    # 벤치마크 표준오차(평균의 SE = std/√n) 평균 — 낮을수록 정밀
    ses = [statistics.pstdev(v) / math.sqrt(len(v)) for v in unlocked.values() if len(v) > 1]
    return {
        "n": n, "unlocked": len(unlocked), "total_ind": len(INDUSTRIES),
        "avg_se": round(statistics.mean(ses), 2) if ses else None,
        "min_cell": min((len(v) for v in cells.values()), default=0),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="데이터 복리 해자 시뮬(0원·📐)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--levels", default="10,50,200,1000,5000")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    levels = [int(x) for x in args.levels.split(",")]

    print("=== 데이터 복리 해자 형성 시뮬 (0원·합성·📐) ===")
    print(f"{'누적 N':>7} | {'업종 커버(k≥5)':>14} | {'벤치 표준오차':>12} | 해자")
    prev_se = None
    for n in levels:
        s = snapshot(n, random.Random(args.seed))   # 동일 seed=누적 성장 비교
        cover = f"{s['unlocked']}/{s['total_ind']}"
        se = f"±{s['avg_se']}%" if s['avg_se'] is not None else "—"
        bar = "▁▂▃▅▆▇█"[min(6, int(math.log10(max(n, 1))))]
        trend = ""
        if prev_se and s['avg_se']:
            trend = f" (정밀 {round((1 - s['avg_se']/prev_se)*100)}%↑)" if s['avg_se'] < prev_se else ""
        print(f"{n:>7} | {cover:>14} | {se:>12} | {bar}{trend}")
        prev_se = s['avg_se']

    print("\n해석: N↑ → 전 업종 unlock(k-익명 충족) + 벤치 표준오차↓(~1/√N). = 시간×데이터 해자.")
    print("⚠️ 합성·📐 — 실 형성=수요 게이트(트래픽·채택) 후. N=0 콜드스타트=현 상태.")
    print("모방난: 후발이 같은 정밀도 벤치마크를 가지려면 같은 누적 N이 필요(볼륨×시간).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
