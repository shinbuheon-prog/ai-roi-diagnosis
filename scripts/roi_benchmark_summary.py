"""업종별 벤치 요약 — 실 응답(결과 코드) → k-익명 집계 (리시프로시티 환원물).

배경: 데모 CTA에서 응답자에게 「업종·규모별 8원칙 경향(익명 벤치)을 공개 환원」 약속.
      이 스크립트가 그 환원물을 생성 — 단 **k-익명성(셀 N<K 마스킹)** 강제로 개별 재식별 차단.
      GAS buildRoiAggregates()의 로컬판(도메인 차단으로 GAS 미수신 → 코드 회수 CSV로 집계).

정직성(불변):
  - 셀(업종×규모) N<K(=5) → **마스킹**(개별 노출·과소표본 과신 차단).
  - 전체 8축 평균은 N 병기·소N은 📐 방향값(공개 벤치 아님).
  - 정식 공개 벤치 = **N≥K 셀이 생긴 뒤**. 그 전엔 「샘플·집계 준비 완료」로만.

사용:
  python scripts/roi_benchmark_summary.py --codes _results/codes.txt   # Q10 코드(1줄 1개)
  python scripts/roi_benchmark_summary.py --selftest                  # 합성 데이터 검증
"""

from __future__ import annotations

import sys
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
from roi_result_code import parse  # noqa: E402

K_ANON = 5
# 외부 상대비교 공개 임계(2026-07-04 딥리서치 P0): k-익명(N>=5)=집계 공개 하한 /
# 상대비교(타사 대비 문구)는 셀 N>=15부터 — 재식별·비교광고 실증 리스크 이중 방지.
EXT_COMPARE_N = 15
AXES = list("ABCDEFGH")
AXIS_NAME = {"A": "지출분해", "B": "작업단위", "C": "집중점", "D": "벤치",
             "E": "기본값", "F": "예외라우팅", "G": "재가격화", "H": "중앙게이트"}
IND_LABEL = {"IT_NET": "IT·인터넷", "AD": "광고·미디어", "GAME": "게임·엔터",
             "FOOD": "식품·음료", "RETAIL": "소매", "ELEC": "전기·정밀",
             "AUTO": "자동차·기계", "ENERGY": "에너지·자원", "LOGI": "운수·물류",
             "TRAVEL": "여행·접객", "FIN": "금융", "CONST": "건설·부동산",
             "MED": "의료·헬스케어", "EDU": "교육·연구기관", "PUBLIC": "공공서비스"}
SIZE_LABEL = {1: "1-19명", 2: "20-99명", 3: "100-499명", 4: "500-999명",
              5: "1000-9999명", 6: "10,000명+"}


def summarize(rows: list[dict]) -> str:
    cells: dict[tuple, dict] = defaultdict(lambda: {"n": 0, "pct": 0, "axis": defaultdict(float)})
    axis_sum: dict[str, float] = defaultdict(float)
    n_total = len(rows)
    for r in rows:
        key = (r.get("industry") or "-", r.get("size_band") or "-")
        c = cells[key]
        c["n"] += 1
        c["pct"] += r["total_pct"]
        for a in AXES:
            v = r[f"axis_{a}"]
            c["axis"][a] += v
            axis_sum[a] += v

    out = ["# 업종별 8원칙 벤치 요약 (익명·k-익명)", ""]
    out.append(f"> 표본 N={n_total} · k-익명 임계 N≥{K_ANON}(미달 셀 마스킹) · 소N은 📐 방향값(정식 공개 벤치 아님)")
    out.append("")
    out.append("## 업종×규모 셀")
    out.append("| 업종 | 규모 | N | 평균점수 | 약축 Top2 |")
    out.append("|------|------|---|---------|-----------|")
    published = 0
    for (ind, sz), c in sorted(cells.items(), key=lambda x: -x[1]["n"]):
        il = IND_LABEL.get(ind, ind)
        sl = SIZE_LABEL.get(sz, str(sz))
        if c["n"] < K_ANON:
            out.append(f"| {il} | {sl} | {c['n']} | — | 마스킹(N<{K_ANON}) |")
        else:
            published += 1
            avg = round(c["pct"] / c["n"])
            weak = sorted(((a, c["axis"][a] / c["n"]) for a in AXES), key=lambda x: x[1])[:2]
            weak_s = ", ".join(f"{a}.{AXIS_NAME[a]}({round(v, 1)})" for a, v in weak)
            tier = "상대비교 가능" if c["n"] >= EXT_COMPARE_N else f"집계만(상대비교는 N≥{EXT_COMPARE_N}부터)"
            out.append(f"| {il} | {sl} | {c['n']} | {avg}점 | {weak_s} · {tier} |")

    out.append("")
    out.append(f"## 전체 8원칙 평균/5 (N={n_total}·📐 소N 방향값)")
    for a in AXES:
        avg = round(axis_sum[a] / n_total, 1) if n_total else 0
        out.append(f"- {a}. {AXIS_NAME[a]}: {avg}")

    out.append("")
    if published == 0:
        out.append(f"⚠️ **공개 가능 셀 0** — 전 셀 N<{K_ANON}. 정식 벤치 공개는 N≥{K_ANON} 셀부터. "
                   f"현재는 「집계 도구 준비 완료·표본 축적 중」으로 환원.")
    else:
        out.append(f"✅ 공개 가능 셀 {published}개(N≥{K_ANON}). 나머지는 마스킹 유지. "
                   f"※상대비교(타사 대비) 문구는 셀 N≥{EXT_COMPARE_N} 도달 후에만 — 그 전엔 절대 권고 중심.")
    return "\n".join(out)


def _load_codes(path: str) -> list[dict]:
    rows, skip = [], 0
    for ln in open(path, encoding="utf-8").read().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        try:
            rows.append(parse(ln))
        except ValueError:
            skip += 1
    if skip:
        print(f"# (무효 코드 {skip}건 제외)", file=sys.stderr)
    return rows


def main() -> int:
    a = sys.argv[1:]
    if not a:
        print(__doc__); return 1
    if a[0] == "--selftest":
        # 합성: 같은 셀 N=5(공개) + 다른 셀 N=2(마스킹)
        codes = [f"AIS2|rd-{i}|FIN|3|A|33333333|100|SQL|A" for i in range(5)] \
              + [f"AIS2|rd-x{i}|MED|2|O|00000000|0|none|B" for i in range(2)]
        rows = [parse(c) for c in codes]
        txt = summarize(rows)
        assert "공개 가능 셀 1개" in txt and "마스킹(N<5)" in txt, txt
        assert f"집계만(상대비교는 N≥{EXT_COMPARE_N}부터)" in txt, txt  # N=5 셀: 집계 공개하되 상대비교 불가
        assert "금융 | 100-499명 | 5 | 100점" in txt, txt
        print("✅ selftest PASS — k-익명 공개(N=5)/마스킹(N=2)/상대비교 임계(N≥15) 분기·약축 집계 정상")
        return 0
    if a[0] == "--codes" and len(a) > 1:
        print(summarize(_load_codes(a[1])))
        return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
