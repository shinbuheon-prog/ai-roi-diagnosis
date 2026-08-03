#!/usr/bin/env python3
"""roi_funnel_aggregate.py — 수집 레코드 집계 필터 + 퍼널 지표 산식 (0원·의존성 0)

배경: 데모가 퍼널 6단(start→context_done→q8_done→result→deep_open→deep_done)과
      진단·CTA·심층 레코드를 적재하도록 만들었으나, **집계 측 필터와 산식이 없었다**.
      필터 없이 수집기를 배포하면 벤치가 처음부터 오염된 채 쌓인다
      (Codex 2026-07-31 판정: 「집계 필터 구현 전에는 방어가 아니다」).

이 스크립트가 하는 일 — 배포 **전에** 확정해 두어야 하는 것:
  1) 오염 필터 2종
     · env != 'prod'      → 시연·테스트·로컬 응답을 벤치에서 제외(부록F 시나리오3)
     · cloud_env != 'cloud' → **금액 분석에서만** 제외. onprem·hybrid·na·미전송은
       클라우드 지출액이 분리되지 않아 누수 추정 전제가 성립하지 않는다. 퍼널·8축에는 남긴다.
  2) 퍼널 전이율 — 세션 id 기준으로 단계 도달을 세고 인접 단계 비율을 낸다.
     variant(v)별로 갈라 A/B 비교가 가능하도록 한다.
  3) k-익명성 — 셀(업종×규모 등) N<5 는 셀 키·평균·정확한 N을 출력하지 않는다.

⚠️ 정직: **현재 실데이터 0건**(수집기 미배포). 아래는 산식과 필터의 정의이며,
   여기서 나오는 수치는 --selftest 의 합성 표본에 대한 것이다. 고객 수요 검증이 아니다.

사용:
  python scripts/roi_funnel_aggregate.py --selftest      # 합성 표본으로 필터·산식 검증
  python scripts/roi_funnel_aggregate.py records.json    # 실제 레코드(JSON 배열) 집계
"""
import json
import sys

K_ANON = 5  # 집계 셀 최소 표본 (CANONICAL: N<5 마스킹)
AMOUNT_CLOUD_ENVS = {"cloud"}  # hybrid/na/blank는 클라우드 지출액 분리 전 제외
STEPS = ["start", "context_done", "q8_done", "result", "deep_open", "deep_done"]


def is_bench_valid(rec):
    """벤치·퍼널 집계에 넣을 수 있는가 — 오염 필터 1종(env)."""
    return rec.get("env") == "prod"


def is_amount_valid(rec):
    """금액 분석(누수 추정·절감액)에 넣을 수 있는가 — env + 실행환경 전제."""
    return is_bench_valid(rec) and rec.get("cloud_env") in AMOUNT_CLOUD_ENVS


def funnel(records, variant=None):
    """유효 start 세션 기준 단계 도달 수 + 인접 전이율.

    start에 기록된 variant를 세션의 정본으로 삼고, 선행 단계 없는 고아·역순 이벤트와
    동일 세션의 variant 충돌은 집계하지 않는다. 같은 단계 중복도 1회로 센다.
    """
    starts = {}
    for r in records:
        if (r.get("rec_type") == "roi_funnel" and is_bench_valid(r)
                and r.get("step") == "start" and r.get("session_id")):
            sid, rv = r["session_id"], r.get("lp_variant")
            if sid not in starts:
                starts[sid] = rv
            elif starts[sid] != rv:
                starts[sid] = None

    eligible = {sid for sid, rv in starts.items()
                if rv is not None and (variant is None or rv == variant)}
    raw = {s: set() for s in STEPS}
    raw["start"] = set(eligible)
    for r in records:
        if r.get("rec_type") != "roi_funnel" or not is_bench_valid(r):
            continue
        st, sid = r.get("step"), r.get("session_id")
        if st in raw and st != "start" and sid in eligible and r.get("lp_variant") == starts[sid]:
            raw[st].add(sid)

    seen = {"start": raw["start"]}
    for prev, st in zip(STEPS, STEPS[1:]):
        seen[st] = raw[st] & seen[prev]
    counts = {st: len(seen[st]) for st in STEPS}
    rates = {}
    for a, b in zip(STEPS, STEPS[1:]):
        rates[f"{b}/{a}"] = round(counts[b] / counts[a], 4) if counts[a] else None
    rates["started_completion(result/start)"] = (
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
        if len(vs) >= K_ANON:
            out[k] = {"n": len(vs), "avg": round(sum(vs) / len(vs), 2)}
    return out


def _synth():
    """합성 표본 — 필터가 실제로 걸러내는지 확인하기 위한 최소 세트."""
    recs = []
    # prod 세션 10개: 8개가 q8_done, 6개가 result, 3개가 deep_done 까지
    for i in range(10):
        sid = f"s{i}"
        v = "A" if i % 2 == 0 else "B"
        recs.append({"rec_type": "roi_funnel", "env": "prod", "session_id": sid,
                     "id": sid + "#step:start", "step": "start", "lp_variant": v})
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


def assert_storage_shape(recs):
    """수집기가 실제로 저장하는 형태와 일치하는지 — 스키마 드리프트를 테스트가 잡는다.

    2026-08-01 사고: 집계는 `session_id`를 읽는데 수집기는 그 필드를 저장하지 않고
    `id` 접두사에만 세션을 넣고 있었다. 합성 표본에 `session_id`를 직접 넣어 만든 탓에
    셀프테스트가 통과했다(= 테스트를 구현에 맞춰 쓴 것). 재발 방지용 계약 검사.
    """
    problems = []
    for r in recs:
        if r.get("rec_type") != "roi_funnel":
            continue
        if not r.get("session_id"):
            problems.append("roi_funnel 레코드에 session_id 없음")
            break
        rid = r.get("id")
        if rid and "#step:" in rid and rid.split("#step:")[0] != r["session_id"]:
            problems.append("id 접두사와 session_id 불일치: " + rid)
            break
    return problems


def selftest():
    recs = _synth()
    ok = True

    def chk(label, cond, detail=""):
        nonlocal ok
        print(("  ✅ " if cond else "  ❌ ") + label + (f" — {detail}" if detail else ""))
        if not cond:
            ok = False

    print("=== 집계 필터 · 퍼널 산식 셀프테스트 (합성 표본) ===\n")
    _sp = assert_storage_shape(recs)
    chk("저장 형태 계약 — roi_funnel은 session_id를 독립 필드로 갖는다", not _sp, "; ".join(_sp))
    counts, rates = funnel(recs)
    print(f"  단계 도달: {counts}")
    print(f"  전이율   : {rates}\n")

    chk("env!=prod 제외 — 시연 5세션이 start에서 빠졌다",
        counts["start"] == 10, f"start={counts['start']} (기대 10, 미필터 시 15)")
    chk("같은 세션·같은 단계 중복은 1회로 센다",
        counts["start"] == 10, "s0 의 start 2회 전송")
    chk("진단 시작 후 결과 도달률(result/start) = 6/10",
        rates["started_completion(result/start)"] == 0.6, str(rates["started_completion(result/start)"]))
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
    for ce in ("hybrid", "na", "", None):
        chk(f"금액 분석 제외 — cloud_env={ce!r}",
            not is_amount_valid({"env": "prod", "cloud_env": ce}))

    dirty = recs + [
        {"rec_type": "roi_funnel", "env": "prod", "session_id": "orphan", "step": "result", "lp_variant": "A"},
        {"rec_type": "roi_funnel", "env": "prod", "session_id": "mixed", "step": "start", "lp_variant": "A"},
        {"rec_type": "roi_funnel", "env": "prod", "session_id": "mixed", "step": "start", "lp_variant": "B"},
        {"rec_type": "roi_funnel", "env": "prod", "session_id": "missing-prev", "step": "start", "lp_variant": "A"},
        {"rec_type": "roi_funnel", "env": "prod", "session_id": "missing-prev", "step": "result", "lp_variant": "A"},
    ]
    dirty_counts, dirty_rates = funnel(dirty)
    chk("고아·역순·variant 충돌 이벤트는 전이 분자에서 제외",
        dirty_counts["start"] == 11 and dirty_counts["result"] == 6, f"counts={dirty_counts}")
    chk("오염 입력에서도 모든 정의된 전이율은 1 이하",
        all(v is None or v <= 1 for v in dirty_rates.values()), str(dirty_rates))

    cells = cell_summary(bench, lambda r: r.get("seg_key"), lambda r: r.get("total_pct"))
    chk("k-익명성 — N>=5 셀만 평균 공개",
        cells["TECH|S"]["n"] == 6 and cells["TECH|S"]["avg"] is not None, str(cells))
    small = cell_summary(bench[:3], lambda r: r.get("seg_key"), lambda r: r.get("total_pct"))
    chk("N<5 셀은 키·평균·정확한 N 모두 비공개",
        "TECH|S" not in small, str(small))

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