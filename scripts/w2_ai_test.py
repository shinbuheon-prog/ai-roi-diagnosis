"""W2 (6/4-6/10) AI test runner — P1-1 + P1-2 prompts against calibration N=15.

Phase 1 Week 2 의 첫 작업: framework v1.4 의 시그널 표가 임베드된 P1-1/P1-2 프롬프트를
실제 Anthropic API 로 호출해 v1.3 calibration 15건을 판정 → ground_truth 와 일치율 측정.

Phase 1 통과 게이트 (framework §8):
- AI v1 ↔ ground_truth 일치율 ≥ 70% (15건 중 11건 이상)

실행:
    export ANTHROPIC_API_KEY=sk-ant-...
    python scripts/w2_ai_test.py
    python scripts/w2_ai_test.py --only=p1-1     # P1-1만 실행
    python scripts/w2_ai_test.py --cases=cal-001,cal-005    # 특정 케이스만

출력:
    scripts/_results/w2_ai_test_<timestamp>.json  (raw results)
    scripts/_results/w2_ai_test_<timestamp>.md    (sumary report)

요구 사항 (pip install):
    anthropic >= 0.40.0  # 실제 API 실행 시에만 필요

표준 대안(OSS·선택):
    이 자체구현(AI 판정 ↔ ground_truth 일치율)은 표준 OSS로 대체/보강 가능:
    - DeepEval(G-Eval·할루시네이션, pytest형): `pip install deepeval`
      → 골든셋을 LLMTestCase로 정의, GEval 메트릭(threshold=0.70)으로 일치율 게이트.
      pytest 통합·JUnit XML로 CI 리포트. (참고: _handoff/product/2026-06-20_오픈소스_환경맥락_리서치.md)
    - Promptfoo(YAML 선언형)도 동형. 현 PoC는 경량 자체구현 유지, Phase 2에서 채용 검토.
    무결성 회귀 감시(API 무관)는 scripts/check_ai_gate.sh(CI L6)가 담당.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from calibration import CalibrationCase, load_calibration_set, validate_calibration_set

try:
    import anthropic
except ImportError:
    anthropic = None


# ---------- Constants ----------

WORKSPACE = Path(__file__).resolve().parent.parent
PROMPTS_DIR = WORKSPACE / "prompts"
P1_1_PATH = PROMPTS_DIR / "p1-1_truth_classifier_v1.md"
P1_2_PATH = PROMPTS_DIR / "p1-2_ten_items_extractor_v1.md"
RESULTS_DIR = Path(__file__).resolve().parent / "_results"

# Anthropic models — 메모리 (claude-api skill) 권장: 1M context 필요 없으면 Sonnet 4.6 / 4.5
MODEL_ID = "claude-sonnet-4-6"  # 기본 모델 (--model 로 오버라이드)

# CG-3 경량모델 벤치마크(원칙 D·E): 별칭 → 모델 ID
MODEL_ALIASES = {
    "haiku": "claude-haiku-4-5-20251001",
    "sonnet": "claude-sonnet-4-6",
    "opus": "claude-opus-4-8",
}

# 참고 단가(USD / 100만 토큰). ⚠️ 2026-01 추정·변동 가능 — 실행 전 공식 가격표로 갱신할 것.
# 비교의 핵심은 절대값이 아니라 모델 간 배율(Haiku ≈ Sonnet input 의 1/3).
MODEL_PRICING_USD = {
    "claude-haiku-4-5-20251001": {"input": 1.0, "output": 5.0},
    "claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
    "claude-opus-4-8": {"input": 15.0, "output": 75.0},
}
MAX_TOKENS = 2048
THINKING_BUDGET = 0  # extended thinking off — 구조화 출력은 thinking 필요 없음

# Prompt caching 임계값: anthropic API 는 1024+ 토큰 cache_control 마커 필요
PROMPT_CACHE_THRESHOLD = 1024


# ---------- Data structures ----------

@dataclass
class TestResult:
    case_id: str
    prompt_id: str  # "p1-1" or "p1-2"
    raw_output: str
    parsed: dict[str, Any] | None = None
    parse_error: str | None = None
    latency_ms: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation_tokens: int = 0
    cache_read_tokens: int = 0
    match: bool = False
    mismatch_reason: list[str] = field(default_factory=list)


# ---------- Helpers ----------

def extract_system_prompt(prompt_md_path: Path) -> str:
    """프롬프트 .md 파일의 §1 (System Prompt) 부분만 추출.

    프롬프트 .md 는 다음 구조:
        # P1-X ... v1
        ## 1. System Prompt (LLM 직접 입력)
        ```
        <SYSTEM PROMPT 본문>
        ```
        ## 2. User Message 포맷
        ...

    →  ## 1. ... 다음의 첫 ``` 부터 다음 ``` 사이의 텍스트만 추출.
    """
    md = prompt_md_path.read_text(encoding="utf-8")
    start = md.find("## 1.")
    if start == -1:
        raise ValueError(f"§1 섹션을 찾을 수 없음: {prompt_md_path}")
    after_section_1 = md[start:]
    fence_open = after_section_1.find("```")
    if fence_open == -1:
        raise ValueError(f"§1 의 코드 펜스를 찾을 수 없음: {prompt_md_path}")
    fence_open_end = after_section_1.find("\n", fence_open) + 1
    fence_close = after_section_1.find("```", fence_open_end)
    if fence_close == -1:
        raise ValueError(f"§1 코드 펜스 종료를 찾을 수 없음: {prompt_md_path}")
    return after_section_1[fence_open_end:fence_close].strip()


def build_user_message_p1_1(case: CalibrationCase) -> str:
    payload = {
        "review_id": case.review_id,
        "review_text": case.review_text,
        "language": case.language,
        "metadata": case.metadata,
        "context": case.context,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_user_message_p1_2(case: CalibrationCase) -> str:
    payload = {
        "review_id": case.review_id,
        "review_text": case.review_text,
        "language": case.language,
        "metadata": {
            "reference_datetime": case.metadata.get("posted_at"),
        },
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def parse_json_output(raw: str) -> tuple[dict[str, Any] | None, str | None]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```\s*$", "", text)
    try:
        return json.loads(text), None
    except json.JSONDecodeError as e:
        return None, f"JSON parse error: {e}"


# ---------- Validation against ground truth ----------

def evaluate_p1_1(parsed: dict[str, Any], ground_truth: dict[str, Any]) -> tuple[bool, list[str]]:
    """P1-1 출력 vs ground_truth 비교. 등급 정확 일치 + 시그널 IoU ≥ 0.6 = 일치."""
    mismatches: list[str] = []

    ai_grade = parsed.get("grade")
    gt_grade = ground_truth["grade"]
    if ai_grade != gt_grade:
        mismatches.append(f"grade 불일치: AI={ai_grade} vs GT={gt_grade}")

    ai_signals = set(parsed.get("signals_applied", []))
    gt_signals = set(ground_truth["signals_applied"])
    if gt_signals:
        iou = len(ai_signals & gt_signals) / len(ai_signals | gt_signals)
    else:
        iou = 1.0 if not ai_signals else 0.0
    if iou < 0.6:
        mismatches.append(f"signals IoU 부족: {iou:.2f} (AI={ai_signals} vs GT={gt_signals})")

    ai_count = parsed.get("eleven_items_filled", {}).get("count")
    gt_count = ground_truth["eleven_items_filled_count"]
    if ai_count is None or abs(ai_count - gt_count) > 1:
        mismatches.append(f"eleven_items count 차이 > 1: AI={ai_count} vs GT={gt_count}")

    return len(mismatches) == 0, mismatches


def evaluate_p1_2(parsed: dict[str, Any], ground_truth: dict[str, Any]) -> tuple[bool, list[str]]:
    """P1-2 출력 vs ground_truth 비교. filled_count 차이 ≤ 1 = 일치."""
    mismatches: list[str] = []

    ai_count = parsed.get("filled_count")
    gt_count = ground_truth["eleven_items_filled_count"]
    if ai_count is None or abs(ai_count - gt_count) > 1:
        mismatches.append(f"filled_count 차이 > 1: AI={ai_count} vs GT={gt_count}")

    return len(mismatches) == 0, mismatches


# ---------- Anthropic API call ----------

def call_anthropic(
    client: Any,
    system_prompt: str,
    user_message: str,
    model: str,
) -> tuple[str, dict[str, int], float]:
    cache_marker = (
        [{"type": "text", "text": system_prompt, "cache_control": {"type": "ephemeral"}}]
        if len(system_prompt) >= PROMPT_CACHE_THRESHOLD
        else system_prompt
    )

    t0 = time.time()
    response = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        system=cache_marker,
        messages=[{"role": "user", "content": user_message}],
    )
    latency_ms = (time.time() - t0) * 1000

    raw = "".join(
        block.text for block in response.content if getattr(block, "type", "") == "text"
    )

    usage = response.usage
    token_info = {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "cache_creation_input_tokens": getattr(usage, "cache_creation_input_tokens", 0) or 0,
        "cache_read_input_tokens": getattr(usage, "cache_read_input_tokens", 0) or 0,
    }
    return raw, token_info, latency_ms


# ---------- Main test runner ----------

def run_tests(
    cases: list[CalibrationCase],
    p1_1_system: str | None,
    p1_2_system: str | None,
    client: Any,
    model: str,
) -> list[TestResult]:
    results: list[TestResult] = []
    for case in cases:
        if p1_1_system:
            print(f"[p1-1] {case.review_id} ... ", end="", flush=True)
            raw, tokens, latency = call_anthropic(
                client, p1_1_system, build_user_message_p1_1(case), model
            )
            parsed, perr = parse_json_output(raw)
            match, mismatches = (False, [perr or "parse failed"])
            if parsed:
                match, mismatches = evaluate_p1_1(parsed, case.ground_truth)
            print(f"grade={parsed.get('grade') if parsed else '?'} match={match} latency={latency:.0f}ms")
            results.append(
                TestResult(
                    case_id=case.review_id,
                    prompt_id="p1-1",
                    raw_output=raw,
                    parsed=parsed,
                    parse_error=perr,
                    latency_ms=latency,
                    input_tokens=tokens["input_tokens"],
                    output_tokens=tokens["output_tokens"],
                    cache_creation_tokens=tokens["cache_creation_input_tokens"],
                    cache_read_tokens=tokens["cache_read_input_tokens"],
                    match=match,
                    mismatch_reason=mismatches,
                )
            )

        if p1_2_system:
            print(f"[p1-2] {case.review_id} ... ", end="", flush=True)
            raw, tokens, latency = call_anthropic(
                client, p1_2_system, build_user_message_p1_2(case), model
            )
            parsed, perr = parse_json_output(raw)
            match, mismatches = (False, [perr or "parse failed"])
            if parsed:
                match, mismatches = evaluate_p1_2(parsed, case.ground_truth)
            print(f"filled={parsed.get('filled_count') if parsed else '?'} match={match} latency={latency:.0f}ms")
            results.append(
                TestResult(
                    case_id=case.review_id,
                    prompt_id="p1-2",
                    raw_output=raw,
                    parsed=parsed,
                    parse_error=perr,
                    latency_ms=latency,
                    input_tokens=tokens["input_tokens"],
                    output_tokens=tokens["output_tokens"],
                    cache_creation_tokens=tokens["cache_creation_input_tokens"],
                    cache_read_tokens=tokens["cache_read_input_tokens"],
                    match=match,
                    mismatch_reason=mismatches,
                )
            )

    return results


# ---------- Report ----------

def summarize(results: list[TestResult]) -> dict[str, Any]:
    by_prompt: dict[str, dict[str, Any]] = {}
    for r in results:
        bp = by_prompt.setdefault(
            r.prompt_id,
            {
                "total": 0,
                "matched": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "cache_creation_tokens": 0,
                "cache_read_tokens": 0,
                "latency_ms_total": 0.0,
                "mismatches": [],
            },
        )
        bp["total"] += 1
        if r.match:
            bp["matched"] += 1
        else:
            bp["mismatches"].append({"case_id": r.case_id, "reasons": r.mismatch_reason})
        bp["input_tokens"] += r.input_tokens
        bp["output_tokens"] += r.output_tokens
        bp["cache_creation_tokens"] += r.cache_creation_tokens
        bp["cache_read_tokens"] += r.cache_read_tokens
        bp["latency_ms_total"] += r.latency_ms

    for bp in by_prompt.values():
        bp["match_rate"] = bp["matched"] / bp["total"] if bp["total"] else 0
        bp["avg_latency_ms"] = bp["latency_ms_total"] / bp["total"] if bp["total"] else 0
        bp["passes_phase1_gate"] = bp["match_rate"] >= 0.7

    return by_prompt


def write_markdown_report(summary: dict[str, Any], results: list[TestResult], out_path: Path, model: str) -> None:
    lines = [
        f"# W2 AI Test Report — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        f"**Model**: `{model}`  ",
        f"**Calibration set**: N={len({r.case_id for r in results})}",
        "",
        "## Pass/Fail Summary",
        "",
        "| Prompt | Total | Matched | Match Rate | Phase 1 Gate (≥70%) | Avg Latency (ms) |",
        "|---|---|---|---|---|---|",
    ]
    for prompt_id, bp in summary.items():
        gate = "✅ PASS" if bp["passes_phase1_gate"] else "❌ FAIL"
        lines.append(
            f"| {prompt_id} | {bp['total']} | {bp['matched']} | {bp['match_rate']:.0%} | {gate} | {bp['avg_latency_ms']:.0f} |"
        )

    lines += ["", "## Token Usage & Cache Effectiveness", "",
              "| Prompt | Input | Output | Cache Created | Cache Read | Cache Hit Rate |",
              "|---|---|---|---|---|---|"]
    for prompt_id, bp in summary.items():
        total_input = bp["input_tokens"] + bp["cache_read_tokens"]
        cache_hit = bp["cache_read_tokens"] / total_input if total_input else 0
        lines.append(
            f"| {prompt_id} | {bp['input_tokens']:,} | {bp['output_tokens']:,} | "
            f"{bp['cache_creation_tokens']:,} | {bp['cache_read_tokens']:,} | {cache_hit:.0%} |"
        )

    pricing = MODEL_PRICING_USD.get(model)
    if pricing:
        lines += ["", "## 単位経済 — 推定コスト (⚠️ 参考単価·変動あり)", "",
                  f"単価(USD/1M tok): input ${pricing['input']} · output ${pricing['output']}", "",
                  "| Prompt | Input tok | Output tok | 推定 USD | 1件あたり USD |",
                  "|---|---|---|---|---|"]
        for prompt_id, bp in summary.items():
            in_tok = bp["input_tokens"] + bp["cache_read_tokens"]
            cost = in_tok / 1e6 * pricing["input"] + bp["output_tokens"] / 1e6 * pricing["output"]
            per_case = cost / bp["total"] if bp["total"] else 0
            lines.append(f"| {prompt_id} | {in_tok:,} | {bp['output_tokens']:,} | ${cost:.4f} | ${per_case:.4f} |")

    lines += ["", "## Mismatches", ""]
    for prompt_id, bp in summary.items():
        if bp["mismatches"]:
            lines.append(f"### {prompt_id}")
            for m in bp["mismatches"]:
                lines.append(f"- **{m['case_id']}**")
                for reason in m["reasons"]:
                    lines.append(f"  - {reason}")
            lines.append("")
        else:
            lines.append(f"### {prompt_id}: ALL MATCH ✨")
            lines.append("")

    lines += ["", "## Next Actions",
              "",
              "1. Match rate < 70% 일 때: 미스 케이스의 mismatch_reason 을 분석 → 프롬프트 시그널 임계값 조정",
              "2. JSON 파싱 실패 케이스: 시스템 프롬프트의 출력 포맷 강제 항목 강화",
              "3. Cache hit rate < 50% (반복 호출 후): cache_control 위치 점검",
              "4. Latency > 5000ms 평균: max_tokens 감축 또는 모델 변경 검토",
              ""]

    out_path.write_text("\n".join(lines), encoding="utf-8")


# ---------- CLI ----------

def main() -> int:
    parser = argparse.ArgumentParser(description="W2 AI test runner — P1-1 + P1-2 calibration")
    parser.add_argument("--only", choices=["p1-1", "p1-2"], help="단일 프롬프트만 실행")
    parser.add_argument("--cases", help="특정 case_id 콤마 구분 (예: cal-001,cal-005)")
    parser.add_argument("--dry-run", action="store_true", help="API 호출 없이 프롬프트 로드만 검증")
    parser.add_argument("--model", default="sonnet",
                        help="모델 별칭(haiku/sonnet/opus) 또는 전체 ID. CG-3 경량 벤치: --model haiku")
    args = parser.parse_args()

    model_id = MODEL_ALIASES.get(args.model, args.model)
    model_slug = args.model if args.model in MODEL_ALIASES else "custom"
    print(f"Model: {model_id}  (alias: {args.model})")

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key and not args.dry_run:
        print("ERROR: ANTHROPIC_API_KEY 환경 변수가 설정되어야 합니다.")
        print("    export ANTHROPIC_API_KEY=sk-ant-...")
        return 2

    p1_1_system = extract_system_prompt(P1_1_PATH) if args.only != "p1-2" else None
    p1_2_system = extract_system_prompt(P1_2_PATH) if args.only != "p1-1" else None

    if p1_1_system:
        print(f"P1-1 system prompt: {len(p1_1_system):,} chars (cache eligible: {len(p1_1_system) >= PROMPT_CACHE_THRESHOLD})")
    if p1_2_system:
        print(f"P1-2 system prompt: {len(p1_2_system):,} chars (cache eligible: {len(p1_2_system) >= PROMPT_CACHE_THRESHOLD})")

    cases = load_calibration_set()
    validate_calibration_set(cases)
    if args.cases:
        wanted = set(args.cases.split(","))
        cases = [c for c in cases if c.review_id in wanted]
    print(f"Cases loaded: {len(cases)}  ({[c.review_id for c in cases]})")

    if args.dry_run:
        print("Dry run: v1.3 N=15 prompt load + calibration validation OK. API call skipped.")
        return 0

    if anthropic is None:
        print("ERROR: 실제 API 실행에는 'anthropic' 패키지가 필요합니다.")
        print("    pip install anthropic")
        return 2

    client = anthropic.Anthropic(api_key=api_key)
    results = run_tests(cases, p1_1_system, p1_2_system, client, model_id)
    summary = summarize(results)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    json_path = RESULTS_DIR / f"w2_ai_test_{model_slug}_{ts}.json"
    md_path = RESULTS_DIR / f"w2_ai_test_{model_slug}_{ts}.md"
    json_path.write_text(
        json.dumps(
            {
                "model": model_id,
                "summary": summary,
                "results": [
                    {
                        "case_id": r.case_id,
                        "prompt_id": r.prompt_id,
                        "match": r.match,
                        "mismatch_reason": r.mismatch_reason,
                        "parsed": r.parsed,
                        "raw_output": r.raw_output,
                        "latency_ms": r.latency_ms,
                        "input_tokens": r.input_tokens,
                        "output_tokens": r.output_tokens,
                        "cache_creation_tokens": r.cache_creation_tokens,
                        "cache_read_tokens": r.cache_read_tokens,
                    }
                    for r in results
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    write_markdown_report(summary, results, md_path, model_id)

    print()
    print("=" * 60)
    print("Summary:")
    for prompt_id, bp in summary.items():
        gate = "✅ PASS" if bp["passes_phase1_gate"] else "❌ FAIL"
        print(f"  [{prompt_id}] {bp['matched']}/{bp['total']} = {bp['match_rate']:.0%}  {gate}")
    print()
    print(f"Raw results: {json_path}")
    print(f"Markdown report: {md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
