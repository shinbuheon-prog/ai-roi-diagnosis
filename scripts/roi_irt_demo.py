"""IRT vs 단순평균 — 우리 진단·벤치 방법론의 결함 실증 + 해법(0원·합성).

차용 원천: "The Scaling Law of Evaluation Failure"(arXiv 2605.11205 · github testofschool/
   evaluation-failure-scaling-law) — **단순 평균화는 데이터 희소 + 항목 난이도 격차가 겹치면
   순위가 붕괴**하고, **IRT(2PL)가 ground-truth를 복원**(ρ≥0.996)한다.

우리 상황 = 정확히 그 실패 조건: 진단 total_pct=**8원칙 단순 합산**·벤치마크=**업종별 단순 평균**·
   데이터 **희소(N=0 콜드스타트)**·8원칙 **난이도 격차 有**. → 우리 벤치 순위가 저N에서 틀릴 수 있다.

실증: 합성 org(잠재 성숙도 θ)·8축(난이도 b 격차)·희소(응답 결측). 단순평균 순위 vs IRT-θ 순위를
   **참 θ**와 rank 상관(스피어만)으로 비교. 커버리지↓·난이도격차↑일수록 단순평균 붕괴·IRT 견고.

⚠️ 정직: **합성**·IRT **실 캘리브레이션(항목 모수 추정)은 실 응답 데이터 필요=게이트**(N=0). 여기선
   항목 모수를 알고 θ만 추정하는 **메커니즘 실증**(해자가 형성됐다가 아니라 방법론 결함·해법을 보임).
실행(0원): python scripts/roi_irt_demo.py
"""

from __future__ import annotations

import math
import random
import statistics

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

N_AXES = 8
GRID = [i / 10 for i in range(-30, 31)]  # θ 격자 -3..3


def logistic(x: float) -> float:
    if x < -35:
        return 1e-15
    if x > 35:
        return 1 - 1e-15
    return 1 / (1 + math.exp(-x))


def theta_mle(obs: list[tuple[int, int]], b: list[float], a: float = 1.4) -> float:
    """관측 응답 [(축j, 정오 0/1)]로 θ 최우추정(격자탐색·항목모수 기지)."""
    best_t, best_ll = 0.0, -1e18
    for t in GRID:
        ll = 0.0
        for j, correct in obs:
            p = logistic(a * (t - b[j]))
            ll += math.log(p if correct else (1 - p))
        if ll > best_ll:
            best_ll, best_t = ll, t
    return best_t


def spearman(x: list[float], y: list[float]) -> float:
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for rank, i in enumerate(order):
            r[i] = rank
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (bb - my) for a, bb in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((bb - my) ** 2 for bb in ry))
    return num / den if den else 0.0


def trial(n: int, coverage: float, diff_gap: float, seed: int) -> tuple[float, float]:
    rng = random.Random(seed)
    b = [(-diff_gap + 2 * diff_gap * j / (N_AXES - 1)) for j in range(N_AXES)]  # 난이도 격차
    true_theta, simple, irt = [], [], []
    for _ in range(n):
        th = rng.gauss(0, 1)
        true_theta.append(th)
        obs = []
        for j in range(N_AXES):
            if rng.random() > coverage:      # 희소(결측)
                continue
            p = logistic(1.4 * (th - b[j]))
            obs.append((j, 1 if rng.random() < p else 0))
        if not obs:
            obs = [(0, 0)]
        simple.append(sum(c for _, c in obs) / len(obs))     # 단순 평균(관측 정답률)
        irt.append(theta_mle(obs, b))                        # IRT-θ
    return spearman(simple, true_theta), spearman(irt, true_theta)


def calc_view(n: int, coverage: float, diff_gap: float, seed: int) -> None:
    """계산기 차용 — 벤치 매트릭스(org×8축) 진단: Avg/IRT 순위·Δ Rank·항목 b·커버리지.
    (github testofschool 인터랙티브 계산기의 |Δ Rank|>2 강조 방식 차용)."""
    rng = random.Random(seed)
    b = [(-diff_gap + 2 * diff_gap * j / (N_AXES - 1)) for j in range(N_AXES)]
    rows = []
    for i in range(n):
        th = rng.gauss(0, 1)
        obs = []
        for j in range(N_AXES):
            if rng.random() <= coverage:
                p = logistic(1.4 * (th - b[j]))
                obs.append((j, 1 if rng.random() < p else 0))
        if not obs:
            obs = [(0, 0)]
        rows.append({"i": i, "true": th, "avg": sum(c for _, c in obs) / len(obs),
                     "irt": theta_mle(obs, b), "cov": len(obs) / N_AXES})
    avg_order = sorted(range(n), key=lambda k: -rows[k]["avg"])
    irt_order = sorted(range(n), key=lambda k: -rows[k]["irt"])
    for r, k in enumerate(avg_order, 1):
        rows[k]["avg_rank"] = r
    for r, k in enumerate(irt_order, 1):
        rows[k]["irt_rank"] = r
    flagged = 0
    print("=== 계산기 차용 — 벤치 순위 신뢰도 진단 (org×8축·0원·합성·📐) ===")
    print(f"커버리지 {coverage*100:.0f}% · 난이도격차 {diff_gap} · org {n}\n")
    print(f"{'org':>4} | {'Avg점수':>7} | {'Avg순위':>7} | {'IRTθ':>6} | {'IRT순위':>7} | {'ΔRank':>6} | flag")
    for k in avg_order[:10]:
        d = rows[k]["avg_rank"] - rows[k]["irt_rank"]
        flag = "⚠️>2" if abs(d) > 2 else ""
        print(f"{k:>4} | {rows[k]['avg']:>7.2f} | {rows[k]['avg_rank']:>7} | {rows[k]['irt']:>6.2f} | {rows[k]['irt_rank']:>7} | {d:>+6} | {flag}")
    for k in range(n):
        if abs(rows[k]["avg_rank"] - rows[k]["irt_rank"]) > 2:
            flagged += 1
    print(f"\n항목(8축) 난이도 b: " + " ".join(f"A{j}:{b[j]:+.1f}" for j in range(N_AXES)))
    print(f"|Δ Rank|>2 (단순평균 순위 신뢰불가) = **{flagged}/{n} org** ({flagged/n*100:.0f}%)")
    print("→ 차용 포인트: Δ Rank 플래그로 **단순 벤치가 틀리는 org를 특정**·항목 b로 문항 품질.")
    print("⚠️ 합성·항목모수 기지·실 a/b 캘리브레이션(EM)=실 응답 데이터 게이트(N=0).")


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="IRT vs 단순평균(0원·📐)")
    ap.add_argument("--calc", action="store_true", help="계산기 차용: 벤치 매트릭스 순위 진단")
    ap.add_argument("--coverage", type=float, default=0.6)
    ap.add_argument("--diff-gap", type=float, default=2.0)
    args = ap.parse_args()
    if args.calc:
        calc_view(200, args.coverage, args.diff_gap, seed=42)
        return 0
    print("=== IRT vs 단순평균 — 진단·벤치 순위 신뢰도 (0원·합성·📐) ===")
    print("차용: Scaling Law of Evaluation Failure(2605.11205). 참 θ와 순위 상관(스피어만·↑좋음)\n")
    print(f"{'커버리지':>8} | {'난이도격차':>9} | {'단순평균 ρ':>11} | {'IRT ρ':>8} | 판정")
    for cov in (1.0, 0.8, 0.6):
        for dg in (0.5, 2.0):
            s, i = trial(400, cov, dg, seed=42)
            gap = i - s
            verdict = "IRT 우위↑" if gap > 0.03 else "동등"
            print(f"{cov*100:>7.0f}% | {dg:>9.1f} | {s:>11.3f} | {i:>8.3f} | {verdict}(Δ{gap:+.3f})")
    print("\n해석: 커버리지↓(희소)·난이도격차↑일수록 **단순평균 순위 붕괴**·IRT 견고(논문 재현).")
    print("함의: 우리 total_pct(단순합산)·업종 벤치(단순평균)는 저N서 **순위 오류 위험** → IRT로 고도화.")
    print("⚠️ 합성·항목모수 기지·**실 캘리브레이션=실 응답 데이터 게이트**(N=0). 메커니즘 실증이지 형성 아님.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
