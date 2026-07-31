#!/usr/bin/env python3
"""roi_funnel_aggregate.py — 수집 레코드 집계 필터 + 퍼널 지표 산식 (0원·의존성 0)

배경: 데모가 퍼널 6단(start→context_done→q8_done→result→deep_open→deep_done)과
      진단·CTA·심층 레코드를 적재하도록 만들었으나, **집계 측 필터와 산식이 없었다**.
      필터 없이 수집기를 배포하면 벤치가 처음부터 오염된 채 쌓인다
      (Codex 2026-07-31 판정: 「집계 필터 구현 전에는 방어가 아니다」).

이 스크립트가 하는 일 — 배포 **전에** 확정해 두어야 하는 것:
  1) 오염 필터 2종
     · env != 'prod'      → 시연·테스트·로컬 응답을 벤치에서 제외(부록F 시나리오3)
     · cloud_env == 'onprem' → **금액 분석에서만** 제외. 클라우드·API 지출을 전제로 한
       누수 추정이 성립하지 않는 표본이며, 퍼널·8축 집계에서는 유효 표본으로 남긴다.
  2) 퍼널 전이율 — 세션 id 기준으로 단계 도달을 세고 인접 단계 비율을 낸다.
     variant(v)별로 갈라 A/B 비교가 가능하도록 한다.
  3) k-익명성 — 셀(업종×규모 등) N<5 는 마스킹하여 출력하지 않는다.

⚠️ 정직: **현재 실데이터 0건**(수집기 미배포). 아래는 산식과 필터의 정의이며,
   여기서 나오는 수치는 --selftest 의 합성 표본에 대한 것이다. 고객 수요 검증이 아니다.

사용:
  python scripts/roi_funnel_aggregate.py --selftest      # 합성 표본으로 필터·산식 검증
  python scripts/roi_funnel_aggregate.py records.json    # 실제 레코드(JSON 배열) 집계
"""
import json
import sys

K_ANON = 5  # 집계 셀 최소 표본 (CANONICAL: N<5 마스킹)
STEPS = ["start", "context_done", "q8_done", "result", "deep_open", "deep_done"]


def is_bench_valid(rec):
    """벤치·퍼널 집계에 넣을 수 있는가 — 오염 필터 1종(env)."""
    return rec.get("env") == "prod"


def is_amount_valid(rec):
    """금액 분석(누수 추정·절감액)에 넣을 수 있는가 — env + 실행환경 전제."""
    return is_bench_valid(rec) and rec.get("cloud_env") != "onprem"


def funnel(records, variant=None):
    """세션 id 기준 단계 도달 수 + 인접 전이율.

    같은 세션이 같은 단계를 여러 번 보내도 1회로 센다(클라이언트 dedupe의 이중 방어).
    """
    seen = {s: set() for s in STEPS}
    for r in records:
        if r.get("rec_type") != "roi_funnel" or not is_bench_valid(r):
            continue
        if variant is not None and r.get("lp_variant") != variant:
            continue
        st, sid = r.get("step"), r.get("session_id")
        if st in seen and sid:
            seen[st].add(sid)
    counts = {s: len(seen[s]) for s in STEPS}
    rates = {}
    for a, b in zip(STEPS, STEPS[1:]):
        rates[f"{b}/{a}"] = round(counts[b] / counts[a], 4) if counts[a] else None
    # 완주율 = 마지막 필수 단계(result) / 최초 진입(start). deep_* 는 선택 단계.
    rates["completion(result/start)"] = (
        round(counts["result"] / counts["start"], 4) if counts["start"] else None
    )
    return counts, rates


def cell_summary(records, key_fn, value_fn):
    """셀별 평균 — N<5 는 마스킹(k-익명성)."""
    cells = {}
    for r in records:
        if not is_bench_valid(r):
            continue
        v = value_fn(r)
        if v is None:
            continue
        cells.setdefault(key_fn(r), []).append(v)
    out = {}
    for k, vs in cells.items():
        out[k] = {"n": len(vs), "avg": round(sum(vs) / len(vs), 2)} if len(vs) >= K_ANON \
                 else {"n": len(vs), "avg": None, "masked": True}
    return out


def _synth():
    """합성 표본 — 필터가 실제로 걸러내는지 확인하기 위한 최소 세트."""
    recs = []
    # prod 세션 10개: 8개가 q8_done, 6개가 result, 3개가 deep_done 까지
    for i in range(10):
        sid = f"s{i}"
        v = "A" if i % 2 == 0 else "B"
        recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                     "step": "start", "lp_variant": v})
        recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                     "step": "context_done", "lp_variant": v})
        if i < 8:
            recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                         "step": "q8_done", "lp_variant": v})
        if i < 6:
            recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                         "step": "result", "lp_variant": v})
        if i < 3:
            recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                         "step": "deep_open", "lp_variant": v})
            recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                         "step": "deep_done", "lp_variant": v})
    # 오염 표본: 시연(test) 5세션 — 전부 완주. 필터가 없으면 완주율을 끌어올린다.
    for i in range(5):
        for st in STEPS:
            recs.append({"rec_type": "roi_funnel", "env": "test", "session_id": f"t{i}",
                         "step": st, "lp_variant": "A"})
    # 중복 전송(같은 세션·같은 단계) — 이중 방어 확인
    recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": "s0",
                 "step": "start", "lp_variant": "A"})
    # 진단 레코드: onprem 2건 포함(금액 분석에서만 제외)
    for i in range(6):
        recs.append({"rec_type": "roi_diagnosis", "env": "prod", "seg_key": "TECH|S",
                     "cloud_env": "onprem" if i < 2 else "cloud", "total_pct": 40 + i})
    return recs


def selftest():
    recs = _synth()
    ok = True

    def chk(label, cond, detail=""):
        nonlocal ok
        print(("  ✅ " if cond else "  ❌ ") + label + (f" — {detail}" if detail else ""))
        if not cond:
            ok = False

    print("=== 집계 필터 · 퍼널 산식 셀프테스트 (합성 표본) ===\n")
    counts, rates = funnel(recs)
    print(f"  단계 도달: {counts}")
    print(f"  전이율   : {rates}\n")

    chk("env!=prod 제외 — 시연 5세션이 start에서 빠졌다",
        counts["start"] == 10, f"start={counts['start']} (기대 10, 미필터 시 15)")
    chk("같은 세션·같은 단계 중복은 1회로 센다",
        counts["start"] == 10, "s0 의 start 2회 전송")
    chk("완주율(result/start) = 6/10",
        rates["completion(result/start)"] == 0.6, str(rates["completion(result/start)"]))
    chk("q8_done/context_done = 8/10", rates["q8_done/context_done"] == 0.8)
    chk("deep_done/deep_open = 3/3", rates["deep_done/deep_open"] == 1.0)

    ca, _ = funnel(recs, variant="A")
    cb, _ = funnel(recs, variant="B")
    chk("variant 분리 — A/B 합이 전체와 일치",
        ca["start"] + cb["start"] == counts["start"], f"A={ca['start']} B={cb['start']}")

    amt = [r for r in recs if r.get("rec_type") == "roi_diagnosis" and is_amount_valid(r)]
    bench = [r for r in recs if r.get("rec_type") == "roi_diagnosis" and is_bench_valid(r)]
    chk("onprem은 금액 분석에서만 제외(벤치에는 남는다)",
        len(amt) == 4 and len(bench) == 6, f"금액={len(amt)} 벤치={len(bench)}")

    cells = cell_summary(bench, lambda r: r.get("seg_key"), lambda r: r.get("total_pct"))
    chk("k-익명성 — N>=5 셀만 평균 공개",
        cells["TECH|S"]["n"] == 6 and cells["TECH|S"]["avg"] is not None, str(cells))
    small = cell_summary(bench[:3], lambda r: r.get("seg_key"), lambda r: r.get("total_pct"))
    chk("N<5 셀은 마스킹", small["TECH|S"].get("masked") is True, str(small))

    print("\n⚠️ 위 수치는 **합성 표본**에 대한 것이다. 실데이터는 0건(수집기 미배포).")
    print("=== selftest " + ("PASS" if ok else "FAIL") + " ===")
    return 0 if ok else 1


def main():
    args = sys.argv[1:]
    if not args or args[0] == "--selftest":
        return selftest()
    with open(args[0], encoding="utf-8") as fp:
        recs = json.load(fp)
    counts, rates = funnel(recs)
    print(json.dumps({"counts": counts, "rates": rates,
                      "bench_n": sum(1 for r in recs if is_bench_valid(r)),
                      "amount_n": sum(1 for r in recs if is_amount_valid(r))},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
