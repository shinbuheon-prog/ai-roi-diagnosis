"""로컬 소형 모델 품질 평가 — Tier-1 local provider의 C 실험 하네스 (0원·미터링 0).

목적: [구현 검토 §5·§6](strategy/2026-07-18_로컬소형모델_구현검토_…)의 「C 실험」 실물.
로컬 소형 모델(Ollama)이 우리 8원칙 진단 구조를 **따를 수 있는가**를 3지표로 측정 —
골든셋 10케이스를 로컬 모델 multi(8축 채점)로 돌려:
  ① grade 정합       : 로컬 grade vs golden expected_grade 일치율
  ② 룰 레퍼런스 일관성: 로컬 8축 점수 vs 룰 8축 점수 MAE(평균 절대 편차)
  ③ 형식 안정성       : JSON 파싱 성공률(소형 모델이 스키마를 지키나)

⚠️ 정직성(필독):
- 이건 **정확도(실고객 ground truth) 아님**. golden.json은 합성 도메인 라벨(내부).
  측정하는 것 = 「소형 로컬이 ①룰과 얼마나 일관되고 ②형식을 지키는가」 = 채택 가부의 프록시.
- 「효과 있다」 주장은 실고객 전문가 라벨 게이트 후에만(Phase2). 본 하네스는 그 전 단계.
- 로컬=미터링 0·외부 API 0(localhost)·PII 0. 비용 0(서버 전력 별도).

실행(오너 로컬):
    ollama serve ; ollama pull qwen2.5:3b
    python scripts/roi_local_eval.py --model qwen2.5:3b
    python scripts/roi_local_eval.py --dry-run       # 모델 없이 계획
    python scripts/roi_local_eval.py --selftest      # 룰을 로컬로 mock → 코드 경로 검증(MAE 0)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from roi_multiagent_diagnose import (
    AXES, axis_agent_system, rule_diagnose, call_json_local, _ollama_alive,
    DEFAULT_LOCAL_MODEL, RESULTS_DIR,
    META_KEYS, case_facts_block, axis_agent_system_primed,  # 2026-07-19 엔진으로 일원화
)
from roi_token_cost import build_user_message, write_result

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

GOLDEN = Path(__file__).resolve().parent / "roi_golden.json"


def grade_of(total_pct: float) -> str:
    """룰과 동일 공식(roi_multiagent_diagnose.rule_diagnose 준거)."""
    return ("우수" if total_pct >= 80 else "양호" if total_pct >= 60
            else "주의" if total_pct >= 40 else "ROI 위험")


# ===== 근거성 개선 실험 (A/B/C) — 2026-07-18 =====
# 근거: 공개 연구(arXiv 2603.09906·Google Research·⚠️원문 미확인·프레임만) — ①「사실 점화」
#   (관련 배경 사실을 문맥에 명시)가 인출을 돕고 ②중간 환각 1건이 결과를 크게 훼손하며
#   ③여러 경로 생성 후 **사실관계가 참인 것만 선별**(test-time selection)하면 추가 개선.
# 우리 적용: B=응답값을 명시 나열+인용 강제(점화) / C=B를 N회 생성 후 **근거성 통과분 채택**
#   (필터는 이미 있는 eval_rationales의 근거성 판정 재사용 — 로컬이라 N배 추론도 미터링 0).
# ※ case_facts_block·axis_agent_system_primed·META_KEYS는 엔진(roi_multiagent_diagnose)에서 import(2026-07-19 일원화).
def _is_grounded(case: dict, rationale: str) -> bool:
    """rationale이 케이스 응답값을 실제로 인용했는가(= eval_rationales ⑤와 동일 기준)."""
    vals = [str(v) for k, v in case.items() if k not in META_KEYS and isinstance(v, str) and v]
    return any(v in rationale for v in vals)


def score_case_local(host: str, model_id: str, case: dict, mode: str = "A", n_samples: int = 3):
    """골든 케이스 1건 8축 채점 → (local_scores, n_parsed, per_axis).
    A=현행(temp 0) / B=사실 점화(temp 0) / C=B + test-time selection(temp>0·N회·근거성 필터)."""
    um = build_user_message(case)
    facts = case_facts_block(case)
    local, per_axis = {}, {}
    cand_log = []          # C 모드 후보 전량(감사용·Codex 항목4)
    parsed_ok = 0
    for code, name, q in AXES:
        system = (axis_agent_system(code, name, q) if mode == "A"
                  else axis_agent_system_primed(code, name, q, facts))
        if mode == "C":
            # N회 생성 → 근거성 통과 첫 샘플 채택(전부 실패 시 첫 파싱본)
            # ⚠️ 선택 기준(=_is_grounded)이 지표 ⑤와 동일 → **⑤는 C에서 순환(자기충족)**·
            #    감사 가능하도록 **후보 전량(seed·grounded·score·선택 사유)** 기록(Codex 항목4).
            chosen, chosen_i = None, None
            for i in range(n_samples):
                p, _it, _ot = call_json_local(host, model_id, system, um, 200,
                                              temperature=0.7, seed=1000 + i)
                okp = isinstance(p, dict) and not p.get("_parse_error")
                gnd = okp and _is_grounded(case, str(p.get("rationale") or ""))
                cand_log.append({"axis": code, "seed": 1000 + i, "parsed": bool(okp),
                                 "grounded": bool(gnd),
                                 "score": (p.get("score") if okp else None),
                                 "selected": False})
                if okp and chosen is None:
                    chosen, chosen_i = p, len(cand_log) - 1      # 폴백 후보(첫 파싱본)
                if gnd:
                    chosen, chosen_i = p, len(cand_log) - 1      # 근거성 통과 → 채택
                    break
            if chosen_i is not None:
                cand_log[chosen_i]["selected"] = True
                cand_log[chosen_i]["select_reason"] = (
                    "grounded" if cand_log[chosen_i]["grounded"] else "fallback_first_parsed")
            p = chosen
        else:
            p, _it, _ot = call_json_local(host, model_id, system, um, 200, temperature=0.0)
        if isinstance(p, dict) and not p.get("_parse_error"):
            per_axis[code] = p
            sc = p.get("score")
            if isinstance(sc, (int, float)):
                local[code] = float(sc)
                parsed_ok += 1
    return local, parsed_ok, per_axis, cand_log


def score_case_mock(case: dict):
    """selftest용 — 룰 점수를 '로컬 출력'으로 mock(MAE 0·파싱 100% 기대).
    ★ per_axis(rationale 포함)를 반환해 **로컬 집계·per_case 경로까지 회귀 커버**
    (2026-07-19 — 구 버전은 None을 반환해 `_r` 미정의 회귀를 selftest가 통과시켰음·Codex 지적)."""
    rule = rule_diagnose(case)["axis_scores"]
    scores = {c: float(v) for c, v in rule.items()}
    vals = [str(v) for k, v in case.items() if k not in META_KEYS and isinstance(v, str) and v]
    cite = vals[0] if vals else "샘플응답"
    per_axis = {c: {"axis": c, "score": v, "rationale": f"{cite} 기준 mock 근거({c})"}
                for c, v in scores.items()}
    return scores, len(rule), per_axis, []


# ===== ① rationale(설명) 품질 프록시 — 추가 추론 0(같은 콜의 rationale 필드 재사용) =====
# ⚠️ 「설명이 유용한가」의 인간 판단이 아니라, 자동 검출 가능한 **형식·근거성·정합성** 프록시.
POSITIVE_WORDS = ("좋", "충분", "우수", "양호", "적절", "훌륭", "잘 되", "잘되", "체계적")


def eval_rationales(case: dict, per_axis: dict) -> dict:
    """4지표 카운트 — ④비어있지않음 ⑤입력근거성(환각 프록시) ⑥점수-근거 정합 ⑦다양성(복붙 검출)."""
    input_vals = [str(v) for k, v in case.items() if k not in META_KEYS and isinstance(v, str) and v]
    nonempty = grounded = consistent = 0
    texts = []
    for _code, d in per_axis.items():
        r = str(d.get("rationale") or "").strip()
        texts.append(r)
        if len(r) >= 5:
            nonempty += 1
        # ⑤ 입력 근거성: 케이스의 실제 응답값(enum)을 rationale이 언급하는가
        if any(v in r for v in input_vals):
            grounded += 1
        # ⑥ 정합: 낮은 점수(≤2)인데 긍정 표현이면 모순
        sc = d.get("score")
        contradictory = (isinstance(sc, (int, float)) and sc <= 2 and any(w in r for w in POSITIVE_WORDS))
        if not contradictory:
            consistent += 1
    return {"n": len(per_axis), "nonempty": nonempty, "grounded": grounded,
            "consistent": consistent, "uniq": len(set(t for t in texts if t))}


def main() -> int:
    ap = argparse.ArgumentParser(description="로컬 소형 모델 품질 평가(C 실험·골든셋)")
    ap.add_argument("--model", default=DEFAULT_LOCAL_MODEL, help="Ollama 모델 태그(예: qwen2.5:3b·gemma2:2b)")
    ap.add_argument("--dry-run", action="store_true", help="모델 없이 계획·케이스 수만")
    ap.add_argument("--selftest", action="store_true", help="룰을 로컬로 mock → 코드 경로 검증(MAE 0)")
    ap.add_argument("--mode", choices=["A", "B", "C"], default="A",
                    help="A=현행(temp 0·기준선) / B=사실 점화+인용 강제(temp 0) / C=B+test-time selection(temp 0.7·N회·근거성 필터)")
    ap.add_argument("--samples", type=int, default=3, help="(C 전용) 축별 생성 횟수")
    args = ap.parse_args()

    cases = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"]

    if args.dry_run:
        # 실행 경로와 **동일 공식**으로 계산(2026-07-19 수정 — C를 80콜로 오표시하던 결함)
        mult = args.samples if args.mode == "C" else 1
        n_calls = len(cases) * len(AXES) * mult
        print(f"[DRY-RUN] 모드 {args.mode} · 골든 {len(cases)}케이스 × {len(AXES)}축"
              + (f" × {mult}샘플" if mult > 1 else "")
              + f" = {n_calls}콜(로컬·미터링 0) 예정 · 모델={args.model}")
        print("실행: ollama serve && ollama pull " + args.model + " 후 --dry-run 제거.")
        return 0

    if args.selftest:
        scorer = lambda c: score_case_mock(c)
        print("=== SELFTEST (룰을 로컬로 mock — MAE 0·grade=룰 골든 일치율 기대) ===")
    else:
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        if not _ollama_alive(host):
            print(f"ERROR: Ollama 미연결({host}). `ollama serve` 후 `ollama pull {args.model}`.\n"
                  f"       로컬=미터링 0·외부 API 0·PII 0."); return 1
        scorer = lambda c: score_case_local(host, args.model, c, args.mode, args.samples)
        mode_desc = {"A": "A 현행(temp 0·기준선)", "B": "B 사실 점화+인용 강제(temp 0)",
                     "C": f"C B+test-time selection(temp 0.7·{args.samples}회·근거성 필터)"}[args.mode]
        n_calls = len(cases) * len(AXES) * (args.samples if args.mode == "C" else 1)
        print(f"=== 로컬 모델 품질 평가 (Ollama {host} · 모델={args.model} · 미터링 0)\n"
              f"    실험 모드: {mode_desc}\n"
              f"    예정 {n_calls}콜 · 로컬 CPU 기준 콜당 十수초 → **수십 분 소요 가능**(케이스별 진행 출력)",
              flush=True)

    g_hit = 0
    mae_sum = axes_total = axes_parsed = 0
    rat = {"n": 0, "nonempty": 0, "grounded": 0, "consistent": 0, "uniq": 0, "cases": 0}
    rows = []
    per_case = []      # 2026-07-19 신설 — 케이스별 결과(McNemar·bootstrap 검정의 원자료·Codex 지적)
    durations = []     # 케이스별 소요(초) — p50/p95 보고용
    for c in cases:
        _t0 = time.time()
        rule = rule_diagnose(c)
        local, n_parsed, per_axis, cand_log = scorer(c)
        _r = eval_rationales(c, per_axis) if per_axis else None  # ← 사용 전 정의(2026-07-19 회귀 수정)
        if per_axis:  # ① rationale 지표(로컬 실행 시만 — mock은 설명 미생성)
            r = _r
            rat["cases"] += 1
            for k in ("n", "nonempty", "grounded", "consistent", "uniq"):
                rat[k] += r[k]
        axes_total += len(AXES)
        axes_parsed += n_parsed
        # 룰 레퍼런스 일관성: 파싱된 축만 MAE
        diffs = [abs(local[code] - rule["axis_scores"][code]) for code, _n, _q in AXES if code in local]
        case_mae = sum(diffs) / len(diffs) if diffs else float("nan")
        if diffs:
            mae_sum += sum(diffs)
        # 로컬 grade (파싱된 축 기반·룰과 동일 공식)
        if local:
            local_total = sum(local.values()) / (len(local) * 5) * 100
            local_grade = grade_of(local_total)
        else:
            local_grade = "-"
        g_ok = local_grade == c["expected_grade"]
        g_hit += g_ok
        _dt = time.time() - _t0
        durations.append(round(_dt, 2))
        per_case.append({           # 원자료 — 쌍체 검정용(모드 간 case id로 매칭)
            "id": c["id"], "grade_match": bool(g_ok),
            "local_grade": local_grade, "expected_grade": c["expected_grade"],
            "case_mae": (round(case_mae, 4) if diffs else None),
            "axes_parsed": n_parsed, "seconds": round(_dt, 2),
            **({"candidates": cand_log} if cand_log else {}),
            **({"rationale": {k: _r[k] for k in ("n", "nonempty", "grounded", "consistent", "uniq")}}
               if _r else {}),
        })
        mark = "✅" if g_ok else "⚠️"
        # 진행 즉시 출력(80콜×수십초 = 장시간 — 무출력이면 hang과 구분 불가·2026-07-19 개선)
        print(f"  [{len(rows)+1}/{len(cases)}] {mark} {c['id']:12s} grade {local_grade}"
              f"({'=' if g_ok else '≠'}{c['expected_grade']}) · MAE {case_mae:.2f} · 파싱 {n_parsed}/8",
              flush=True)
        rows.append(f"  {mark} {c['id']:12s} local grade {local_grade}"
                    f"({'=' if g_ok else '≠'}{c['expected_grade']}) · "
                    f"MAE {case_mae:.2f} · 파싱 {n_parsed}/8")

    n = len(cases)
    parse_rate = axes_parsed / axes_total * 100 if axes_total else 0
    avg_mae = mae_sum / axes_parsed if axes_parsed else float("nan")
    print("\n[집계]")
    print(f"\n① grade 정합 {g_hit}/{n} = {g_hit/n*100:.0f}% (vs golden expected)")
    print(f"② 룰 레퍼런스 일관성 평균 MAE = {avg_mae:.3f} (0~5 척도·0=완전 일치)")
    print(f"③ 형식 안정성(JSON 파싱) = {axes_parsed}/{axes_total} = {parse_rate:.0f}%")

    rationale_summary = {}
    if rat["cases"]:
        rn = rat["n"] or 1
        pct = lambda k: rat[k] / rn * 100
        uniq_pct = rat["uniq"] / rn * 100
        print(f"\n[① rationale(설명) 품질 프록시 — 추가 추론 0]")
        print(f"④ 비어있지 않음 = {rat['nonempty']}/{rn} = {pct('nonempty'):.0f}%")
        print(f"⑤ 입력 근거성(응답값 언급·환각 프록시) = {rat['grounded']}/{rn} = {pct('grounded'):.0f}%")
        print(f"⑥ 점수-근거 정합(낮은 점수+긍정어=모순) = {rat['consistent']}/{rn} = {pct('consistent'):.0f}%")
        print(f"⑦ 다양성(축별 유니크·복붙 검출) = {rat['uniq']}/{rn} = {uniq_pct:.0f}%")
        rationale_summary = {
            "rationale_nonempty_pct": round(pct("nonempty"), 1),
            "rationale_grounded_pct": round(pct("grounded"), 1),
            "rationale_consistent_pct": round(pct("consistent"), 1),
            "rationale_unique_pct": round(uniq_pct, 1),
        }

    print("\n⚠️ 전 지표는 룰 일관성·형식·근거성 **프록시**이지 실고객 정확도·설명 유용성 아님(Phase2 인간 검수 게이트).")

    if not args.selftest:
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        p = RESULTS_DIR / f"roi_local_eval_{args.mode}_{args.model.replace(':','-')}_{ts}.json"
        saved = write_result(p, {
            "provider": "local", "model": args.model, "n_cases": n,
            "experiment_mode": args.mode,
            "mode_note": {"A": "현행 프롬프트·temp 0(기준선)",
                          "B": "사실 점화(응답값 명시)+인용 강제·temp 0",
                          "C": f"B + test-time selection(temp 0.7·{args.samples}회·근거성 통과분 채택)"}[args.mode],
            "grade_match_pct": round(g_hit / n * 100, 1),
            "avg_mae_vs_rules": round(avg_mae, 3),
            "json_parse_pct": round(parse_rate, 1),
            **rationale_summary,
            "seconds_p50": (sorted(durations)[len(durations)//2] if durations else None),
            "seconds_p95": (sorted(durations)[max(0, int(len(durations)*0.95)-1)] if durations else None),
            "seconds_total": round(sum(durations), 1) if durations else None,
            "per_case": per_case,
            "honesty": "룰 일관성·형식 안정성·설명 근거성(채택 프록시)·실고객 정확도 아님·로컬 미터링 0·비용 0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
        })
        if saved:
            print(f"→ {saved}")

    # selftest 검증: mock은 MAE 0·파싱 100% 여야 함
    if args.selftest:
        ok = abs(avg_mae) < 1e-9 and parse_rate == 100
        print(("✅ selftest PASS (MAE 0·파싱 100% — 코드 경로 정상)" if ok
               else f"❌ selftest FAIL (MAE={avg_mae}·파싱={parse_rate}%)"))
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
