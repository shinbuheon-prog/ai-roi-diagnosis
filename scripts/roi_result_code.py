"""결과 코드(AIS1) 복호 — 서버리스 데이터 축적 (0원·백엔드 없이 진단 결과 회수).

배경: GAS 익명 웹앱=도메인 차단·Forms 프로그램 POST=400 → 데모가 결과를 압축 코드로 표시,
응답자가 설문(Forms)·상담 회신에 붙여넣으면 이 스크립트로 복호 → GAS 스키마와 동일한 행으로 축적.

코드 형식(demo kr/jp 공통):
  AIS1|{id}|{industry|-}|{size}{auth}{time}|{8축 idx}|{pct}|{sql_flag}|{lp_variant|-}
  축 idx: 0→0점, 1→2점, 2→3.5점, 3→5점

사용:
  python scripts/roi_result_code.py "AIS1|rd-x|MFG|222|20123012|49|SQL|A" [코드2 ...]
  python scripts/roi_result_code.py --file codes.txt        # 한 줄 1코드 → CSV stdout
  python scripts/roi_result_code.py --selftest              # 프리뷰 실측 코드로 자가검증
"""

from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

IDX = {"0": 0, "1": 2, "2": 3.5, "3": 5}
IND = {"IT_SW", "FIN", "MFG", "RETAIL", "MED", "PUBLIC", "ETC", "-"}
HEADER = ["id", "industry", "size_band", "auth_band", "time_band",
          "axis_A", "axis_B", "axis_C", "axis_D", "axis_E", "axis_F", "axis_G", "axis_H",
          "total_pct", "sql_flag", "lp_variant"]


def parse(code: str) -> dict:
    p = code.strip().split("|")
    if len(p) != 8 or p[0] != "AIS1":
        raise ValueError(f"형식 오류(AIS1|8필드 아님): {code[:60]}")
    _, rid, ind, bands, axes, pct, sql, lp = p
    if ind not in IND:
        raise ValueError(f"industry enum 위반: {ind}")
    if len(bands) != 3 or not bands.isdigit():
        raise ValueError(f"bands 형식 오류: {bands}")
    if len(axes) != 8 or any(c not in IDX for c in axes):
        raise ValueError(f"axes 형식 오류: {axes}")
    vals = [IDX[c] for c in axes]
    pct_i = int(pct)
    # 무결성: pct 재계산 일치(위조·오타 검출)
    calc = round(sum(vals) / 40 * 100)
    if calc != pct_i:
        raise ValueError(f"pct 불일치(코드 {pct_i} vs 재계산 {calc}) — 오타/위조 의심")
    if sql not in {"SQL", "MQL", "none"}:
        raise ValueError(f"sql_flag 위반: {sql}")
    row = {"id": rid, "industry": "" if ind == "-" else ind,
           "size_band": int(bands[0]), "auth_band": int(bands[1]), "time_band": int(bands[2]),
           "total_pct": pct_i, "sql_flag": sql, "lp_variant": "" if lp == "-" else lp}
    for k, v in zip("ABCDEFGH", vals):
        row[f"axis_{k}"] = v
    return row


def to_csv(rows: list[dict]) -> str:
    lines = [",".join(HEADER)]
    for r in rows:
        lines.append(",".join(str(r[h]) for h in HEADER))
    return "\n".join(lines)


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    if args[0] == "--selftest":
        # 2026-07-02 프리뷰 실측 코드 2건(KR·JP)
        kr = parse("AIS1|rd-mr3i5o9s-8ffep|MFG|222|20123012|49|SQL|A")
        assert kr["axis_B"] == 0 and kr["axis_A"] == 3.5 and kr["total_pct"] == 49 and kr["sql_flag"] == "SQL"
        jp = parse("AIS1|rd-mr3i6kwx-nxq2l|FIN|332|01203201|40|SQL|B")
        assert jp["axis_A"] == 0 and jp["axis_E"] == 5 and jp["total_pct"] == 40 and jp["lp_variant"] == "B"
        # 음성: pct 위조 검출
        try:
            parse("AIS1|rd-x|MFG|222|20123012|99|SQL|A")
            print("🔴 위조 미검출"); return 1
        except ValueError:
            pass
        print("✅ selftest PASS — KR/JP 실측 코드 복호 일치·pct 위조 검출 OK")
        return 0
    codes: list[str] = []
    if args[0] == "--file":
        codes = [l for l in open(args[1], encoding="utf-8").read().splitlines() if l.strip()]
    else:
        codes = args
    rows, errs = [], []
    for c in codes:
        try:
            rows.append(parse(c))
        except ValueError as e:
            errs.append(str(e))
    print(to_csv(rows))
    if errs:
        print(f"\n# ⚠️ 무효 {len(errs)}건: " + " / ".join(errs[:5]), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
