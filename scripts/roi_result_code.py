"""결과 코드(AIS2) 복호 — 서버리스 데이터 축적 (0원·백엔드 없이 진단 결과 회수).

배경: GAS 익명 웹앱=도메인 차단·Forms 프로그램 POST=400 → 데모가 결과를 압축 코드로 표시,
응답자가 설문(Forms Q10)·상담 회신에 붙여넣으면 이 스크립트로 복호 → GAS 스키마 행으로 축적.

코드 형식(demo kr/jp 공통·2026-07-03 본사 기준 통일 = AIS2):
  AIS2|{id}|{industry|-}|{size 1-6|-}|{aws 1자|-}|{8축 idx}|{pct}|{sql_flag}|{lp_variant|-}
  축 idx: 0→0점, 1→2점, 2→3.5점, 3→5점
  aws 1자: D 직접계약 · A 대리점경유 · 3 3개월 · 6 반년 · Y 1년 · P 1년후 · R 검토중(시기미정) · N 예정없음 · O AWS외

사용:
  python scripts/roi_result_code.py "AIS2|rd-x|AUTO|3|A|20123012|49|SQL|A" [코드2 ...]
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
IND = {"IT_NET", "AD", "GAME", "FOOD", "RETAIL", "ELEC", "AUTO", "ENERGY",
       "LOGI", "TRAVEL", "FIN", "CONST", "MED", "EDU", "PUBLIC", "-"}
AWS = {"D": "direct", "A": "agent", "3": "m3", "6": "m6",
       "Y": "y1", "P": "y1p", "R": "review", "N": "none_plan", "O": "other", "-": ""}
HEADER = ["id", "industry", "size_band", "aws_status",
          "axis_A", "axis_B", "axis_C", "axis_D", "axis_E", "axis_F", "axis_G", "axis_H",
          "total_pct", "sql_flag", "lp_variant"]


def parse(code: str) -> dict:
    p = code.strip().split("|")
    if len(p) != 9 or p[0] != "AIS2":
        hint = ("구버전 데모 코드(AIS1) — 응답자가 옛 링크 사용·재진단 요청" if p and p[0] == "AIS1"
                else "복사 잘림/오타 가능 — 응답자에게 코드 원문 재요청")
        raise ValueError(f"형식 오류(AIS2|9필드 아님): {code[:60]} → 다음: {hint}")
    _, rid, ind, size, aws, axes, pct, sql, lp = p
    if ind not in IND:
        raise ValueError(f"industry enum 위반: {ind}")
    if size != "-" and not (size.isdigit() and 1 <= int(size) <= 6):
        raise ValueError(f"size 형식 오류(1-6): {size}")
    if aws not in AWS:
        raise ValueError(f"aws 코드 위반: {aws}")
    if len(axes) != 8 or any(c not in IDX for c in axes):
        raise ValueError(f"axes 형식 오류: {axes} → 다음: 8자리(0-3)여야 함·복사 잘림 의심(원문 재요청)")
    vals = [IDX[c] for c in axes]
    pct_i = int(pct)
    calc = round(sum(vals) / 40 * 100)          # 무결성: pct 재계산 일치(위조·오타 검출)
    if calc != pct_i:
        raise ValueError(f"pct 불일치(코드 {pct_i} vs 재계산 {calc}) — 오타/위조 의심 → 다음: 원문 재요청·재발 시 해당 응답 제외(오염 방지)")
    if sql not in {"SQL", "MQL", "none"}:
        raise ValueError(f"sql_flag 위반: {sql}")
    row = {"id": rid, "industry": "" if ind == "-" else ind,
           "size_band": "" if size == "-" else int(size), "aws_status": AWS[aws],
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
        # 2026-07-03 프리뷰 실측 코드 2건(KR AUTO/대리점=SQL · JP FIN/AWS외=MQL)
        kr = parse("AIS2|rd-mr4m6jqq-vxc8k|AUTO|3|A|20123012|49|SQL|A")
        assert kr["industry"] == "AUTO" and kr["size_band"] == 3 and kr["aws_status"] == "agent" \
            and kr["axis_B"] == 0 and kr["total_pct"] == 49 and kr["sql_flag"] == "SQL"
        jp = parse("AIS2|rd-mr4mbh9y-m5b96|FIN|5|O|01203201|40|MQL|B")
        assert jp["aws_status"] == "other" and jp["size_band"] == 5 and jp["axis_E"] == 5 \
            and jp["total_pct"] == 40 and jp["lp_variant"] == "B"
        try:                                    # 음성: pct 위조 검출
            parse("AIS2|rd-x|AUTO|3|A|20123012|99|SQL|A")
            print("🔴 위조 미검출"); return 1
        except ValueError:
            pass
        try:                                    # 음성: 구 AIS1 거부
            parse("AIS1|rd-x|MFG|222|20123012|49|SQL|A")
            print("🔴 구 AIS1 미거부"); return 1
        except ValueError:
            pass
        print("✅ selftest PASS — AIS2 KR/JP 실측 복호 일치·pct 위조 검출·구 AIS1 거부")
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
