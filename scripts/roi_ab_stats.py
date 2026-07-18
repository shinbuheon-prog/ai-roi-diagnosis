"""A/B/C 쌍체 통계 검정 — 「차이가 우연인가」를 판정 (0원·표준 라이브러리만).

배경: 2026-07-19 Codex 교차검증 지적 — 집계 수치만 비교하고 **검정 없이 「개선」이라 단정**한
결함(예: grade 20%→40%는 n=10에서 **2건→4건**)을 교정하기 위한 하네스.

검정:
  ① grade 일치     : **McNemar exact**(쌍체 이항검정) — 불일치 쌍(b,c)만으로 p값
  ② 케이스 MAE 차이 : **paired bootstrap 95% CI**(재표본 20,000회·seed 고정)
  ③ 비율 지표 차이  : 근거성·정합·다양성의 쌍체 차이 + bootstrap CI

판정 규칙(사전 등록·Codex 채택):
  SHIP  : 품질 개선이 CI로 확인 + 시간 비용 정당화
  KEEP  : 개선이 작거나 **CI가 0을 포함**(= 우연 배제 못 함)
  TUNE  : 근거성만 오르고 MAE·grade 정체 → 선택 점수 재설계 후 재실험

⚠️ 정직성: 유의성은 **합성 골든셋 10건 안에서의 통계**일 뿐 실고객 정확도가 아니다.
   n=10은 검정력이 매우 낮아 **「유의하지 않음」이 「효과 없음」을 뜻하지 않는다**(비결정).

실행:
    python scripts/roi_ab_stats.py --a <A.json> --b <B.json>
    python scripts/roi_ab_stats.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

BOOT_N = 20000
SEED = 42


def mcnemar_exact(b: int, c: int) -> float:
    """불일치 쌍 (b: A만 정답, c: B만 정답) → 양측 exact p (이항 p=0.5)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def boot_ci(pairs: list[tuple[float, float]], iters: int = BOOT_N, seed: int = SEED):
    """쌍체 차이(b-a)의 평균과 95% CI (percentile bootstrap)."""
    if not pairs:
        return None, None, None
    rnd = random.Random(seed)
    diffs = [b - a for a, b in pairs]
    obs = sum(diffs) / len(diffs)
    means = []
    n = len(diffs)
    for _ in range(iters):
        s = sum(diffs[rnd.randrange(n)] for _ in range(n)) / n
        means.append(s)
    means.sort()
    lo = means[int(0.025 * iters)]
    hi = means[int(0.975 * iters) - 1]
    return obs, lo, hi


def load(path: str) -> dict:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    if "per_case" not in d:
        raise SystemExit(f"ERROR: {Path(path).name} 에 per_case 없음 — "
                         f"2026-07-19 이전 실행분은 집계만 저장돼 검정 불가(재실행 필요).")
    return d


def rate(pc: dict, key: str):
    """케이스별 rationale 비율(0~1) — 없으면 None."""
    r = pc.get("rationale")
    if not r or not r.get("n"):
        return None
    return r[key] / r["n"]


def compare(A: dict, B: dict) -> int:
    ia = {c["id"]: c for c in A["per_case"]}
    ib = {c["id"]: c for c in B["per_case"]}
    ids = [i for i in ia if i in ib]
    if not ids:
        raise SystemExit("ERROR: 공통 case id 없음(쌍체 불가).")
    la, lb = A.get("experiment_mode", "A"), B.get("experiment_mode", "B")
    print(f"=== 쌍체 검정 {la} → {lb} · n={len(ids)} (합성 골든셋·0원) ===\n")

    # ① grade — McNemar
    b = sum(1 for i in ids if ia[i]["grade_match"] and not ib[i]["grade_match"])
    c = sum(1 for i in ids if not ia[i]["grade_match"] and ib[i]["grade_match"])
    ha = sum(1 for i in ids if ia[i]["grade_match"])
    hb = sum(1 for i in ids if ib[i]["grade_match"])
    p = mcnemar_exact(b, c)
    sig = "유의(p<0.05)" if p < 0.05 else "**유의하지 않음**"
    print(f"① grade 정합: {ha}/{len(ids)} → {hb}/{len(ids)} · 불일치쌍 b={b}, c={c}")
    print(f"   McNemar exact p = {p:.4f} → {sig}\n")

    # ② case MAE — paired bootstrap
    pm = [(ia[i]["case_mae"], ib[i]["case_mae"]) for i in ids
          if ia[i].get("case_mae") is not None and ib[i].get("case_mae") is not None]
    obs, lo, hi = boot_ci(pm)
    if obs is not None:
        inc0 = "**CI가 0 포함 → 우연 배제 못 함**" if lo <= 0 <= hi else "CI가 0 미포함"
        print(f"② 케이스 MAE 차이(b−a): 평균 {obs:+.4f} · 95% CI [{lo:+.4f}, {hi:+.4f}] → {inc0}\n")

    # ③ rationale 비율 지표
    for key, label in (("grounded", "⑤ 근거성(B/C=지시 순응도)"),
                       ("consistent", "⑥ 점수-근거 정합"),
                       ("uniq", "⑦ 다양성")):
        pr = [(rate(ia[i], key), rate(ib[i], key)) for i in ids]
        pr = [(x, y) for x, y in pr if x is not None and y is not None]
        if not pr:
            continue
        o, l, h = boot_ci(pr)
        inc0 = "CI 0 포함" if l <= 0 <= h else "CI 0 미포함"
        print(f"{label}: 차이 {o:+.3f} · 95% CI [{l:+.3f}, {h:+.3f}] → {inc0}")

    # 시간
    ta, tb = A.get("seconds_total"), B.get("seconds_total")
    if ta and tb:
        print(f"\n⏱ 총 소요: {ta:.0f}s → {tb:.0f}s ({tb/ta:.2f}배) · "
              f"p50 {A.get('seconds_p50')}→{B.get('seconds_p50')}s · "
              f"p95 {A.get('seconds_p95')}→{B.get('seconds_p95')}s")

    print("\n[판정 규칙] SHIP=개선이 CI로 확인+시간 정당화 / KEEP=작거나 CI 0 포함 / TUNE=근거성만 개선")
    print("⚠️ n=10은 검정력이 매우 낮다 — 「유의하지 않음」 ≠ 「효과 없음」(비결정). "
          "실고객 주장은 블라인드 실사례+인간 검수 2인·IAA ≥80% 게이트 후에만.")
    return 0


def selftest() -> int:
    ok = True
    # McNemar: b=2,c=0 → p=0.5 (n=10에서 2건 차이는 유의하지 않음)
    p = mcnemar_exact(2, 0)
    ok &= abs(p - 0.5) < 1e-9
    # 동일 데이터 → 차이 0·CI 0 포함
    pairs = [(1.0, 1.0)] * 10
    o, l, h = boot_ci(pairs, iters=2000)
    ok &= (abs(o) < 1e-9 and l <= 0 <= h)
    # b=c → p=1.0
    ok &= abs(mcnemar_exact(3, 3) - 1.0) < 1e-9
    print("✅ selftest PASS — McNemar(2,0)=0.5(2건 차이는 유의하지 않음)·동일데이터 CI 0 포함"
          if ok else "❌ selftest FAIL")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="A/B/C 쌍체 통계 검정(McNemar·bootstrap)")
    ap.add_argument("--a", help="기준 결과 JSON(per_case 포함)")
    ap.add_argument("--b", help="비교 결과 JSON(per_case 포함)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not (args.a and args.b):
        ap.error("--a 와 --b 필요 (또는 --selftest)")
    return compare(load(args.a), load(args.b))


if __name__ == "__main__":
    sys.exit(main())
