#!/usr/bin/env python3
"""roi_dogfooding_metrics.py — 도그푸딩 프로세스 메트릭 실측 (0원·git+FS 스캔)

배경: 심사 4포인트 「組織の業務改善」의 근거를 시뮬(📐)에서 **실측 가능한 프로세스 메트릭**으로 보강.
      = 1인+AI 멀티에이전트 조직이 자기 업무(신규사업 BM 검증)에 8원칙 거버넌스(특히 H 중앙게이트)를
        적용한 결과를 git·파일시스템에서 실측. **재현 가능·0원**.

⚠️ 정직 경계: 이것은 **본 프로젝트의 검증 생산성**(자기적용 도그푸딩) 실측이지,
   **고객사 조직 개선** 실측이 아니다(그건 실고객·게이트). 두 층을 혼동 금지.

사용:
  python scripts/roi_dogfooding_metrics.py            # 실측 출력(마크다운)
  python scripts/roi_dogfooding_metrics.py --selftest # 자기 일관성 검증
"""
import subprocess, sys, re
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def git_commit_count() -> str:
    try:
        out = subprocess.run(["git", "rev-list", "--count", "HEAD"],
                             cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=10)
        return out.stdout.strip() if out.returncode == 0 else "N/A(git 없음)"
    except Exception:
        return "N/A(git 없음)"


def selftest_scripts() -> list[str]:
    """--selftest 인자 분기를 실제로 가진 스크립트(자기검증 러너)."""
    out = []
    for f in sorted(SCRIPTS.glob("*.py")):
        try:
            txt = f.read_text(encoding="utf-8")
        except Exception:
            continue
        if '"--selftest"' in txt or "'--selftest'" in txt:
            out.append(f.name)
    return out


def guard_check_count() -> int:
    """정직성 가드의 CHECKS 종류 수(re.compile 개수)."""
    try:
        txt = (SCRIPTS / "roi_honesty_guard.py").read_text(encoding="utf-8")
        return len(re.findall(r"re\.compile", txt))
    except Exception:
        return 0


def contract_pass_count() -> str:
    """구조 계약 체크 통과 건수(실행 출력 파싱)."""
    try:
        out = subprocess.run([sys.executable, str(SCRIPTS / "roi_contract_check.py")],
                             cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=30)
        m = re.search(r"통과 (\d+)건", out.stdout)
        return m.group(1) if m else "N/A"
    except Exception:
        return "N/A"


def collect() -> dict:
    return {
        "commits": git_commit_count(),
        "selftest_scripts": selftest_scripts(),
        "total_py": len(list(SCRIPTS.glob("*.py"))),
        "guard_checks": guard_check_count(),
        "contract_pass": contract_pass_count(),
    }


def render(m: dict) -> str:
    o = ["# 도그푸딩 프로세스 메트릭 (실측·0원 재현)", ""]
    o.append("> 1인+AI 조직이 자기 BM 검증 업무에 8원칙 거버넌스(H 중앙게이트)를 적용한 실측.")
    o.append("> ⚠️ 검증 생산성 실측(자기적용)이지 고객사 조직 개선 실측 아님(게이트).")
    o.append("")
    o.append("| 메트릭 | 실측값 | 의미 |")
    o.append("|--------|--------|------|")
    o.append(f"| 누적 커밋 | {m['commits']} | 며칠 단위 다각 검증 밀도(git 실측) |")
    o.append(f"| 자기검증 러너(--selftest) | {len(m['selftest_scripts'])}개 | {', '.join(m['selftest_scripts'])} |")
    o.append(f"| 검증 스크립트 총계 | {m['total_py']}개 .py | 0원 재현 자산 |")
    o.append(f"| 정직성 가드 체크 | {m['guard_checks']}종 | stale·과장·통화 드리프트 자동 검출 |")
    o.append(f"| 구조 계약 자동 검증 | {m['contract_pass']}건 | 커밋마다 pre-commit 강제 |")
    o.append("")
    o.append("핵심: 규칙을 **프롬프트가 아니라 훅(시스템)으로 강제** → 위반 시 커밋 물리 차단(H 중앙게이트 자기적용).")
    return "\n".join(o)


def _selftest() -> int:
    m = collect()
    assert isinstance(m["commits"], str) and m["commits"], m
    # roi_result_code·roi_benchmark_summary는 반드시 자기검증 러너로 존재
    names = set(m["selftest_scripts"])
    assert "roi_result_code.py" in names, f"result_code selftest 누락: {names}"
    assert "roi_benchmark_summary.py" in names, f"benchmark selftest 누락: {names}"
    assert m["guard_checks"] >= 4, f"가드 체크 종류 부족: {m['guard_checks']}"
    assert m["total_py"] >= len(names), m
    txt = render(m)
    assert "중앙게이트 자기적용" in txt
    print("✅ selftest PASS — 메트릭 수집·자기검증 러너 존재·렌더 정상")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        return _selftest()
    print(render(collect()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
