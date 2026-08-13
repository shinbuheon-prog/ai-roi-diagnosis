"""ROI 진단 — 멀티에이전트 오케스트레이터 (컨셉 §2 「멀티에이전트 엔진」 1차 코드).

목적: 컨셉 아키텍처(strategy/2026-06-30_컨셉아키텍처_…)의 멀티에이전트 엔진을
**산문이 아니라 실행 가능한 코드**로 1차 구현. §9 「실 엔진 0·코드 0」 비판을
「코드 있음·dry-run 통과·실행=게이트(API키)」로 전환한다.

⚠️ 정직성(필독):
- 본 스크립트는 **오케스트레이션 스캐폴드**다. 「무인운영 달성」이 아니다.
- 진단 **정확도(일치율)는 미검증** — 골든셋 vs 전문가 합의 측정은 Phase2(8원칙 8팀).
  이 코드가 증명하는 것 = 「멀티에이전트 구조가 코드로 존재하고 돈다」이지 「진단이 옳다」가 아니다.
- 무build 커스터마이징 시연: org 프로파일(roi_samples.json)만 바꾸면 코드 변경 0으로
  진단 대상이 바뀐다 = 컨셉 §3의 「프로파일/데이터 기반 무build」 1차 예시.

provider (Tier·비용):
- rules : Tier-0 룰 기반 결정론(외부 API 0·토큰비 0원·디폴트)
- api   : Tier-1 미터링 API(Anthropic·고위험 검증용)
- local : Tier-1 Ollama 로컬(미터링 0·외부 API 0=localhost·PII 0·도그푸딩)
          — 컨셉 §3.5 「Ollama 로컬」 슬롯 실물화. 「라우팅=자본 배분·경량 디폴트」(8원칙 E·F)를
            우리 엔진이 로컬 소형 모델로 자기적용. ⚠️게이트 후·정확도 미검증(효과=골든셋 실측 후).

모드(--provider api|local 전용):
- single : 1콜 진단(PoC 스펙 — 1콜→JSON)
- multi  : 8축 에이전트(A~H) 병렬 채점 + 집계 에이전트 1콜 (컨셉 Phase2 비전)

실행:
    python scripts/roi_multiagent_diagnose.py                        # rules(0토큰·디폴트)
    export ANTHROPIC_API_KEY=sk-ant-... ; python … --provider api --mode multi
    ollama serve ; ollama pull qwen2.5:3b                            # 로컬 준비(오너)
    python … --provider local --model qwen2.5:3b --mode auto         # 로컬 소형·미터링 0
    python … --provider local --dry-run                             # 모델 없이 계획 검증

요구: pip install "anthropic>=0.40.0" (--provider api). local=Ollama(urllib만·무의존).
"""

from __future__ import annotations

import argparse
import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path

# 같은 scripts/ 의 토큰비 하네스에서 공통 로직 재사용(중복 방지)
from roi_token_cost import (
    extract_system_prompt, build_user_message, cost_usd, rough_tokens,
    MODEL_ALIASES, MODEL_PRICING_USD, PROMPT_PATH, SAMPLES_PATH, RESULTS_DIR,
    write_result,
)

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

# 8원칙(A~H) — CLAUDE.md §2 canonical. multi 모드의 축별 에이전트 정의.
AXES = [
    ("A", "지출 분해", "비용을 작업별로 분해하나"),
    ("B", "작업 단위", "비용=시도×단가 / 가치=성공×가치로 보나"),
    ("C", "집중점", "Top 비용 워크플로를 아나"),
    ("D", "벤치", "경량 모델을 정량 벤치하나"),
    ("E", "기본값", "루틴 디폴트가 경량인가"),
    ("F", "예외 라우팅", "고위험만 고급+교차검증인가"),
    ("G", "재가격화", "신모델 출시 시 재배정하나"),
    ("H", "중앙 게이트", "모델 호출을 단일 통제하나"),
]


def axis_agent_system(code: str, name: str, q: str) -> str:
    return (f"당신은 AI 비용 거버넌스 8원칙 중 **{code} {name}** 단일 축 전문 평가자다.\n"
            f"핵심 질문: {q}\n"
            f"기업 자기보고 현황(자기보고 추정·실측 아님)을 보고 이 축만 0~5로 채점하라.\n"
            f'JSON만 출력: {{"axis":"{code}","score":0-5,"rationale":"근거 한 줄"}}')


# ===== 사실 점화(fact priming) 프롬프트 — provider=local 기본 (2026-07-19 승격) =====
# 근거: A/B 실측(§11-c) — 미지시 지표 grade 정합 20→40%·정합 100%(사전 등록 판정으로 B 채택).
# api provider에는 미적용(primed는 로컬 sLM에서만 검증됨·정직성).
META_KEYS = ("id", "expected_grade", "expected_verdict", "note", "industry", "자유 서술")


def case_facts_block(case: dict) -> str:
    """케이스의 자기보고 응답값을 '항목: 값' 목록으로 — 사실 점화용."""
    return "\n".join(f"- {k}: {v}" for k, v in case.items()
                     if k not in META_KEYS and isinstance(v, str) and v)


def axis_agent_system_primed(code: str, name: str, q: str, facts: str) -> str:
    """사실 점화 + 인용 강제(추측·일반론 금지) — 로컬 sLM 검증판."""
    return (f"당신은 AI 비용 거버넌스 8원칙 중 **{code} {name}** 단일 축 전문 평가자다.\n"
            f"핵심 질문: {q}\n\n"
            f"[대상 기업의 자기보고 응답 — 판단의 유일한 근거]\n{facts}\n\n"
            f"규칙:\n"
            f"1) 위 응답 중 **이 축과 직접 관련된 항목의 값을 rationale에 그대로 인용**하라.\n"
            f"2) 응답에 없는 사실을 추측하거나 일반론으로 답하지 마라.\n"
            f"3) 자기보고 추정이며 실측이 아님을 전제로 이 축만 0~5로 채점하라.\n"
            f'JSON만 출력: {{"axis":"{code}","score":0-5,"rationale":"인용 포함 근거 한 줄"}}')


AGG_SYSTEM = (
    "당신은 8원칙 진단 집계 에이전트다. 8축 점수(0~5)를 받아 종합한다.\n"
    "다운시프트가 품질 게이트를 깨면 가치가 더 깎임을 고려(원칙 D·F). ROI 잠재는 범위·가설(📐).\n"
    'JSON만: {"total_pct":0-100,"grade":"ROI 위험|주의|양호|우수",'
    '"leaks_top3":[{"axis":"D","loss":"...","impact":"high|mid|low"}],'
    '"improvements":[{"when":"즉시|단기|중기","axis":"D","action":"..."}],'
    '"roi_potential":{"note":"📐 범위·가설 — 실측 후 확정"}}'
)


# ===== Tier-0: 룰 기반 결정론 채점 (외부 API 0 = 토큰비 0원) =====
# 9개 enum 입력 → 8축 점수. 데모 무비용 원칙을 엔진에 자기적용(8원칙 E·도그푸딩).
SCORE_SCALE = [0, 2, 3.5, 5]
FIELD_AXIS = {
    "월 AI 비용 파악": ("A", ["측정 안 함", "총액만", "작업별", "성공당"]),
    "가치 측정": ("B", ["안 함", "호출 수", "성공 작업", "단위경제"]),
    "Top 비용 워크플로 인지": ("C", ["모름", "감", "일부", "정량"]),
    "모델 벤치": ("D", ["안 함", "감", "일부", "골든셋"]),
    "루틴 디폴트 모델": ("E", ["최고급", "감 통일", "중급", "검증 경량"]),
    "고위험 처리": ("F", ["구분 없음", "감", "일부 고급", "고급+교차검증"]),
    "신모델 대응": ("G", ["안 바꿈", "가끔", "검토", "주기 재배정"]),
    "모델 호출 통제": ("H", ["제각각", "권고", "부분", "단일 게이트"]),
}


AXIS_NAME = {c: n for c, n, _q in AXES}


def sdr_qualify(total_pct: int, leaks: list) -> dict:
    """AI-SDR 0차 자격화(휴리스틱·📐·미검증). 낮은 점수=높은 누수=높은 need=hot lead.
    BANT(예산·시기)가 있으면 정밀화 — 룰 샘플엔 없어 need(점수) 기반 근사."""
    # 골든셋 g04 REFUTE(2026-08-13): 총점이 높아도 최약축이 0점(완전 부재)이면 그 축은
    # 구체적 영업 갈고리(hook)가 있는 채용 신호 — "관망"이 아니라 "너처링" 대상.
    zero_axis = bool(leaks) and leaks[0].get("score") == 0
    if total_pct < 40:
        verdict, prio, action = "SQL후보", "high", "즉시 인사이드세일즈 핸드오프"
    elif total_pct < 60 or zero_axis:
        verdict, prio, action = "MQL", "mid", "너처링(상시 거버넌스 구독 제안)"
    else:
        verdict, prio, action = "저우선", "low", "관망·데이터 적재(상위 성숙)"
    top = leaks[0]["axis"] if leaks else "-"
    hook = f"{top} {AXIS_NAME.get(top, '')} 누수가 최대 — 여기부터"
    return {"verdict": verdict, "priority": prio, "next_action": action, "talk_track_hook": hook}


def rule_diagnose(sample: dict) -> dict:
    """LLM 콜 0 — enum 입력에서 8축 점수를 결정론으로 산출(토큰비 0원) + AI-SDR 자격화."""
    scores = {}
    for field, (axis, opts) in FIELD_AXIS.items():
        v = sample.get(field, "")
        scores[axis] = SCORE_SCALE[opts.index(v)] if v in opts else 0
    total = round(sum(scores.values()) / (len(scores) * 5) * 100)
    # 골든셋 g04·g09 REFUTE(2026-08-13): 평균만 보면 축 하나가 0이어도 나머지가 만점이면 "우수"가
    # 나온다(예: H=0·나머지 5 → 88%). 도메인 라벨은 "양호"를 기대 — 8축 전부 만점일 때만 "우수".
    all_axes_max = all(s == max(SCORE_SCALE) for s in scores.values())
    grade = ("우수" if (total >= 80 and all_axes_max) else "양호" if total >= 60
             else "주의" if total >= 40 else "ROI 위험")
    weak = sorted(scores.items(), key=lambda kv: kv[1])[:2]
    leaks = [{"axis": a, "score": s} for a, s in weak]
    return {"axis_scores": scores, "total_pct": total, "grade": grade,
            "leaks_top2": leaks, "sdr": sdr_qualify(total, leaks),
            "honesty": ["자기보고 추정", "룰 기반 0토큰", "ROI 잠재=가설", "SDR 자격화=휴리스틱·미검증"]}


def run_rules(samples: list) -> int:
    print(f"✅ provider=rules (Tier-0·룰 기반) · 샘플={len(samples)}건 — 외부 API 0콜·토큰비 0원")
    out = []
    for s in samples:
        d = rule_diagnose(s)
        weak = ", ".join(f"{w['axis']}({w['score']})" for w in d["leaks_top2"])
        sdr = d["sdr"]
        print(f"  - {s['id']:14s} total={d['total_pct']:3d}% · {d['grade']} · "
              f"[SDR {sdr['verdict']}/{sdr['priority']}→{sdr['next_action']}] · 약축 {weak}")
        out.append({"id": s["id"], **d, "cost_usd": 0.0})
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    saved = write_result(RESULTS_DIR / f"roi_rules_{ts}.json", {
        "provider": "rules", "cost_usd": 0.0, "results": out,
        "honesty": "룰 기반 0토큰·자기보고 추정·정확도 미검증(고위험만 Tier-1/2 승급)",
        "generated_at": datetime.now(timezone.utc).isoformat()})
    print(f"\n총 비용 $0.00 (외부 API 0콜)" + (f" · → {saved}" if saved else ""))
    return 0


def route_mode(sample: dict) -> tuple[str, str]:
    """8원칙 자기적용 라우팅(도그푸딩): E(경량 디폴트)=single, F(예외만 고급)=multi.
    임계=룰점수<40(📐·검증 시뮬 sweep로 채택: 구 OR정책 대비 비용 ~65%↓·고위험
    recall 73%→100%, roi_simulate.py --sweep). 실데이터로 재튜닝 대상."""
    score = rule_diagnose(sample)["total_pct"]
    if score < 40:
        return "multi", f"고위험(룰점수 {score}%<40)→8축 심층"
    return "single", f"루틴(룰점수 {score}%)→경량 1콜(원칙 E)"


def _parse_json_blob(txt: str):
    """LLM 텍스트에서 첫 { ~ 마지막 } 추출·파싱(공통)."""
    try:
        s = txt[txt.find("{"): txt.rfind("}") + 1]
        return json.loads(s)
    except Exception:
        return {"_raw": txt[:200], "_parse_error": True}


def call_json(client, model_id: str, system: str, user: str, max_tokens: int):
    """Anthropic API 1콜 → (parsed_json|None, in_tok, out_tok)."""
    resp = client.messages.create(
        model=model_id, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": user}],
    )
    txt = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    return _parse_json_blob(txt), resp.usage.input_tokens, resp.usage.output_tokens


DEFAULT_LOCAL_MODEL = "qwen2.5:3b"  # 로컬 소형 instruct 기본(개발자 3대장=Qwen3.5·Gemma4·LFM2.5 계열)


def _ollama_alive(host: str) -> bool:
    """Ollama 로컬 서버 생존 확인(localhost·외부 네트워크 아님)."""
    import urllib.request
    try:
        with urllib.request.urlopen(f"{host}/api/tags", timeout=3):
            return True
    except Exception:
        return False


def call_json_local(host: str, model_id: str, system: str, user: str, max_tokens: int,
                    temperature: float = 0.0, seed: int | None = None):
    """Ollama 로컬 1콜 → (parsed_json|None, prompt_tok, eval_tok).
    외부 API 0·미터링 0(localhost 루프백)·urllib만(무의존). format=json.
    temperature 기본 0=결정론(재현). >0은 test-time selection용 다양성 확보 시에만."""
    import urllib.request
    opts = {"num_predict": max_tokens, "temperature": temperature}
    if seed is not None:
        opts["seed"] = seed
    body = json.dumps({
        "model": model_id, "stream": False, "format": "json",
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "options": opts,
    }).encode("utf-8")
    req = urllib.request.Request(f"{host}/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    txt = data.get("message", {}).get("content", "")
    return _parse_json_blob(txt), data.get("prompt_eval_count", 0), data.get("eval_count", 0)


def main() -> int:
    ap = argparse.ArgumentParser(description="ROI 멀티에이전트 진단 오케스트레이터(스캐폴드)")
    ap.add_argument("--provider", choices=["rules", "api", "local"], default="rules",
                    help="rules=Tier-0 룰 0토큰(디폴트) / api=미터링 API(고위험 검증) / local=Ollama 로컬(미터링 0·PII 0·도그푸딩)")
    ap.add_argument("--mode", choices=["single", "multi", "auto"], default="auto",
                    help="(--provider api|local 전용) auto=8원칙 자기적용 라우팅(경량 디폴트·고위험만 multi)")
    ap.add_argument("--only", help="특정 샘플 id만")
    ap.add_argument("--model", default="sonnet", help="haiku/sonnet/opus 또는 전체 ID")
    ap.add_argument("--dry-run", action="store_true", help="API 없이 오케스트레이션 계획·토큰 추정")
    ap.add_argument("--max-tokens", type=int, default=700)
    args = ap.parse_args()

    if args.provider == "local":
        model_id = DEFAULT_LOCAL_MODEL if args.model == "sonnet" else args.model  # Ollama 태그(가격표 무관)
    else:
        model_id = MODEL_ALIASES.get(args.model, args.model)
        if model_id not in MODEL_PRICING_USD:
            print(f"ERROR: 미등록 모델 '{model_id}'"); return 2

    system_full = extract_system_prompt(PROMPT_PATH.read_text(encoding="utf-8"))
    samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8"))["samples"]
    if args.only:
        samples = [s for s in samples if s["id"] == args.only]
        if not samples:
            print(f"ERROR: 샘플 '{args.only}' 없음"); return 2

    # Tier-0 디폴트: 외부 API 0·토큰비 0원 (확장성). 고위험만 --provider api로 승급.
    if args.provider == "rules":
        return run_rules(samples)

    routed = [(s, *(route_mode(s) if args.mode == "auto" else (args.mode, "지정"))) for s in samples]
    print(f"✅ 모드={args.mode} · 모델={model_id} · 샘플={len(samples)}건 · 진단프롬프트 {len(system_full)}자")
    print("⚠️ 스캐폴드: 정확도(일치율) 미검증 — 구조 동작 증명용. 진단 옳음은 Phase2 골든셋 후.")
    print("\n[라우팅 — 8원칙 E(경량 디폴트)·F(예외만 고급)·H(중앙 게이트) 자기적용 / 임계=📐 가설]")
    for s, m, why in routed:
        print(f"  - {s['id']:14s} → {m:6s} ({why})")

    if args.dry_run:
        print("\n[DRY-RUN 토큰 추정 · 거침 — 실값 아님]")
        sysA = rough_tokens(axis_agent_system("A", "지출 분해", "x"))
        for s, m, why in routed:
            um = rough_tokens(build_user_message(s))
            if m == "single":
                est, calls = rough_tokens(system_full) + um, "1콜"
            else:
                est, calls = 8 * (sysA + um) + (200 + um), "9콜"  # 8축 + 집계
            print(f"  - {s['id']:14s} 입력≈{est:6d}tok ({calls})")
        print("\n구성 정상. 무build 시연: roi_samples.json 프로파일만 바꾸면 코드 변경 0.")
        print("실측: export ANTHROPIC_API_KEY=... 후 --dry-run 제거.")
        return 0

    # ----- 실 실행: provider별 콜러·비용 함수 추상화 -----
    if args.provider == "local":
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        if not _ollama_alive(host):
            print(f"ERROR: Ollama 미연결({host}). `ollama serve` 후 `ollama pull {model_id}`.\n"
                  f"       로컬=미터링 0·외부 API 0·PII 0 (Tier-1 도그푸딩·컨셉 §3.5)."); return 1
        def caller(system, user, mt): return call_json_local(host, model_id, system, user, mt)
        def cost_of(it, ot): return 0.0  # 로컬=미터링 0
        print(f"✅ provider=local (Ollama {host}) · 모델={model_id} — 미터링 0·외부 API 0·PII 0")
    else:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            print("ERROR: ANTHROPIC_API_KEY 미설정."); return 1
        if anthropic is None:
            print("ERROR: pip install \"anthropic>=0.40.0\""); return 1
        client = anthropic.Anthropic(api_key=api_key)
        def caller(system, user, mt): return call_json(client, model_id, system, user, mt)
        def cost_of(it, ot): return cost_usd(model_id, it, ot)

    results, tot_cost = [], 0.0
    for s, eff_mode, why in routed:
        um = build_user_message(s)
        rec = {"id": s["id"], "mode": eff_mode, "route_reason": why}
        if eff_mode == "single":
            parsed, it, ot = caller(system_full, um, args.max_tokens)
            c = cost_of(it, ot)
            rec.update(diagnosis=parsed, cost_usd=round(c, 6), calls=1)
        else:
            axis_scores, ci, co = {}, 0, 0
            facts = case_facts_block(s) if args.provider == "local" else None  # B 채택(§11-c)
            for code, name, q in AXES:
                sys_prompt = (axis_agent_system_primed(code, name, q, facts) if facts
                              else axis_agent_system(code, name, q))
                p, it, ot = caller(sys_prompt, um, 200)
                axis_scores[code] = p
                ci += it; co += ot
            agg_user = "8축 채점 결과:\n" + json.dumps(axis_scores, ensure_ascii=False)
            agg, it, ot = caller(AGG_SYSTEM, agg_user, args.max_tokens)
            ci += it; co += ot
            c = cost_of(ci, co)
            rec.update(axis_scores=axis_scores, aggregate=agg, cost_usd=round(c, 6), calls=9)
        tot_cost += rec["cost_usd"]
        print(f"  - {s['id']:14s} ${rec['cost_usd']:.5f} ({rec['calls']}콜)")
        results.append(rec)

    honesty = ("스캐폴드 — 정확도 미검증(Phase2 골든셋). "
               + ("provider=local: 미터링 0·외부 API 0·PII 0(로컬). 비용 0=서버 자원(전력) 별도·품질=소형 모델 실측 전 📐."
                  if args.provider == "local"
                  else "비용=USD 실청구, 원/엔 환산 별도."))
    summary = {
        "provider": args.provider, "mode": args.mode, "model": model_id, "n": len(results),
        "total_cost_usd": round(tot_cost, 6),
        "avg_cost_usd": round(tot_cost / len(results), 6) if results else 0,
        "honesty": honesty,
        "results": results, "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    saved = write_result(RESULTS_DIR / f"roi_multiagent_{args.mode}_{args.model}_{ts}.json", summary)
    print(f"\n총 ${tot_cost:.5f} USD · 평균 ${summary['avg_cost_usd']:.5f}/건"
          + (f" · → {saved}" if saved else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
