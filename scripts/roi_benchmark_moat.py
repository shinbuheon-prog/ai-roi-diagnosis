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

# ── 데이터 가치사슬: 같은 진단 데이터가 N에 따라 다른 구매자에게 열린다 ──────────
# 무엇(추출) → 누구(전달) → 누가 값을 매기나(구매 동기) → 언제 열리나(N 임계)
DATA_PRODUCTS = [
    {
        "id": "P1", "name": "자격화 리드(약축·BANT·tier·적합 서비스)",
        "buyer": "본사 영업/IS-BPO", "value": "영업 준비 90%↓(우수작⑥ 검증)·원료",
        "unlock": "N≥1 (건별·집계 불요)", "absorb_risk": "高(IS-BPO 한 기능으로 흡수 가능)",
        "live": lambda n, unlocked, total: n >= 1,
    },
    {
        "id": "P2", "name": "피어 벤치마크(업종×규모 대비 내 위치)",
        "buyer": "진단 기업 본인(+재진단 stickiness)", "value": "자기 위치·개선 우선순위 → 재진단 유발=볼륨 엔진",
        "unlock": f"셀당 N≥{K_ANON} (k-익명)", "absorb_risk": "中(진단 무료 기대·WTP 낮음)",
        "live": lambda n, unlocked, total: unlocked >= 1,
    },
    {
        "id": "P3", "name": "시장 인텔리전스(업종 AI 성숙도 지수·시간축 변화)",
        "buyer": "본사 전략/경영", "value": "상품기획·타게팅·PR — 462社=1회 스냅샷 vs 우리=상시 스트림",
        "unlock": "다수 셀 충족(폭)+시간축", "absorb_risk": "低(아무도 상시 스트림 없음=창출 해자)",
        "live": lambda n, unlocked, total: unlocked >= math.ceil(total * 0.7),
    },
]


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


def buyers_view(levels: list[int], seed: int) -> None:
    """구매자 렌즈: 같은 데이터가 N에 따라 어느 구매자에게 열리는가(플라이휠)."""
    print("=== 데이터 가치사슬 — 무엇→누구→누가 값을 매기나 (0원·합성·📐) ===\n")
    for p in DATA_PRODUCTS:
        print(f"[{p['id']}] {p['name']}")
        print(f"     └ 구매자: {p['buyer']}  |  값매김: {p['value']}")
        print(f"       열림: {p['unlock']}  |  흡수위험: {p['absorb_risk']}")
    print("\n── N별 활성 데이터 상품(=열린 구매자) ──")
    print(f"{'누적 N':>7} | {'업종 커버':>8} | {'P1 리드':>7} | {'P2 벤치':>7} | {'P3 시장인텔':>10}")
    for n in levels:
        s = snapshot(n, random.Random(seed))
        u, t = s["unlocked"], s["total_ind"]
        cells = [("P1", DATA_PRODUCTS[0]), ("P2", DATA_PRODUCTS[1]), ("P3", DATA_PRODUCTS[2])]
        marks = ["✅ LIVE" if p["live"](n, u, t) else "· 대기" for _, p in cells]
        print(f"{n:>7} | {u}/{t:>6} | {marks[0]:>7} | {marks[1]:>7} | {marks[2]:>10}")
    print("\n플라이휠: P1(현금·건별) → 볼륨 → P2 unlock(재진단 stickiness) → 볼륨↑ → P3(창출 해자).")
    print("★ 창출 wedge = P1→P3 등반. P1만 팔면 IS-BPO 흡수. P3(상시 시장 스트림)만 우리 독점.")
    print("⚠️ P3는 폭(셀)은 시뮬됐으나 **시간축(재진단 delta)은 미시뮬** — 실 형성=수요 게이트 후.")
    print("⚠️ 수요측 정직성: P3를 본사 전략이 실제로 값매김하는가 = **오너/경영 확인 필요**(공급 N=0 + 수요 미확인).")


def main() -> int:
    ap = argparse.ArgumentParser(description="데이터 복리 해자 시뮬(0원·📐)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--levels", default="10,50,200,1000,5000")
    ap.add_argument("--buyers", action="store_true", help="구매자 가치사슬 렌즈(무엇→누구→값매김)")
    args = ap.parse_args()
    if args.buyers:
        buyers_view([int(x) for x in args.levels.split(",")], args.seed)
        return 0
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
