"""증거 재현 러너 — 흩어진 0원 증거를 한 커맨드로 순차 재현·검증.

목적: 심사자·오너가 「주장이 실제로 재현되는가」를 단일 커맨드로 확인(재현성=신뢰 시그널).
새 주장 0 — 기존 검증된 스크립트의 오케스트레이터. 전 항목 exit 0 + 정직성 가드 green이면 통과.
전부 0원(외부 API 0콜·rules/dry-run/합성). 실 API·실고객·실수요는 게이트(재현 불가·별도).

실행: python scripts/roi_reproduce_all.py   → 요약 표 + exit code(0=전 재현).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

SCRIPTS = Path(__file__).resolve().parent
PY = sys.executable

# (라벨, 인자, 출력에서 뽑을 핵심 지표 키워드) — 증거스냅샷 §1과 1:1
STEPS = [
    ("Tier-0 진단 0토큰", ["roi_multiagent_diagnose.py"], "%"),
    ("라우팅 임계(auto·dry)", ["roi_multiagent_diagnose.py", "--provider", "api", "--mode", "auto", "--dry-run"], None),
    ("라우팅 최적화·SDR", ["roi_simulate.py", "--n", "3000", "--sweep", "--sdr"], None),
    ("룰 calibration", ["roi_golden.py"], "일치"),
    ("토큰비 하네스(dry)", ["roi_token_cost.py", "--dry-run"], None),
    ("수익모델 에이전트", ["roi_revenue_model.py"], None),
    ("단위경제(Bedrock vs 구독)", ["roi_unit_economics.py"], None),
    ("지능형 수익 라우터", ["roi_service_router.py"], None),
    ("데이터 해자 형성", ["roi_benchmark_moat.py"], None),
    ("데이터 가치사슬(구매자)", ["roi_benchmark_moat.py", "--buyers"], None),
    ("교육 모듈 체이닝(dry)", ["roi_education_generator.py", "--sample", "mid-maturity", "--weak-axes", "E", "--dry-run"], None),
    ("A/B 표본·검정력", ["roi_ab_power.py"], "close"),
    ("집계 필터·퍼널 산식(합성)", ["roi_funnel_aggregate.py", "--selftest"], "PASS"),
    ("프로젝트 P&L(대표 스탯·크레딧)", ["roi_project_pnl.py"], "이익률"),
    ("CAC/LTV·무료 BEP(획득 경제)", ["roi_cac_ltv.py"], "LTV"),
    ("영업 창구 기대매출(인입·법인)", ["roi_gateway_value.py"], "창출"),
    ("IRT vs 단순평균(순위 신뢰)", ["roi_irt_demo.py"], "IRT"),
    ("정직성 가드(문서 드리프트)", ["roi_honesty_guard.py"], "위반"),
    # 2026-07-18 추가 — Tier-1 로컬 provider 계열(모델 없이 재현 가능한 경로만)
    ("로컬 provider 계획(dry)", ["roi_multiagent_diagnose.py", "--provider", "local", "--dry-run"], None),
    ("로컬 품질 하네스(selftest)", ["roi_local_eval.py", "--selftest"], "PASS"),
    ("제출본 변환기(selftest)", ["build_submission.py", "--selftest"], "PASS"),
    ("A/B 쌍체 검정(selftest)", ["roi_ab_stats.py", "--selftest"], "PASS"),
]


def run(args: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run(
            [PY, str(SCRIPTS / args[0]), *args[1:]],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env=env, timeout=180,
        )
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:  # noqa: BLE001
        return 99, f"[실행오류] {e}"


def pick(out: str, key: str | None) -> str:
    if not key:
        return ""
    for line in out.splitlines():
        if key in line:
            return line.strip()[:70]
    return ""


def main() -> int:
    print("=== 증거 재현 러너 (0원·전 스크립트 순차 검증) ===\n")
    ok = 0
    fails = []
    for label, args, key in STEPS:
        code, out = run(args)
        passed = code == 0
        ok += passed
        mark = "✅" if passed else "❌"
        detail = pick(out, key)
        print(f"{mark} {label:<22} | exit {code}" + (f" · {detail}" if detail else ""))
        if not passed:
            fails.append((label, code, out.strip().splitlines()[-3:] if out else []))

    print(f"\n재현: {ok}/{len(STEPS)} 통과 · 전부 0원(외부 API 0콜).")
    if fails:
        print("\n실패 상세:")
        for label, code, tail in fails:
            print(f"  ❌ {label} (exit {code})")
            for t in tail:
                print(f"     {t}")
        return 1
    print("✅ 전 항목 재현·정직성 가드 green. 실 API·실고객·실수요는 게이트(재현 불가·오너).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
