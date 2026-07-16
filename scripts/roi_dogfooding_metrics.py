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


def fix_commit_count() -> int:
    """자기 거버넌스가 잡아 되돌린 결함의 흔적(fix·정정·정합·스테일 커밋 수).
    ⚠️ 프록시 지표 — 커밋 메시지 기반이지 훅 차단 실측 아님(그건 gate_block_count)."""
    try:
        out = subprocess.run(["git", "log", "--oneline"],
                             cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=10)
        if out.returncode != 0:
            return 0
        pat = re.compile(r"fix|정정|정합|스테일|drift|중복|누락|오류", re.I)
        return sum(1 for ln in out.stdout.splitlines() if pat.search(ln))
    except Exception:
        return 0


def doc_coverage() -> str:
    """매 커밋 자동 검증 대상 문서 수(정직성 가드 스캔 출력 파싱=실측 정합)."""
    try:
        out = subprocess.run([sys.executable, str(SCRIPTS / "roi_honesty_guard.py")],
                             cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=30)
        m = re.search(r"(\d+)\s*\.md\s*\+\s*(\d+)\s*\.html", out.stdout)
        if m:
            return f"{int(m.group(1)) + int(m.group(2))}건 ({m.group(1)} .md + {m.group(2)} .html)"
        return "N/A"
    except Exception:
        return "N/A"


def gate_block_count() -> tuple:
    """pre-commit 게이트가 실제로 차단한 이벤트 수(.metrics/gate_blocks.log 실측·append-only).
    반환: (총건수, {게이트별 건수})."""
    log = ROOT / ".metrics" / "gate_blocks.log"
    by = {}
    total = 0
    try:
        for ln in log.read_text(encoding="utf-8").splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            parts = ln.split()
            if len(parts) >= 2:
                by[parts[1]] = by.get(parts[1], 0) + 1
                total += 1
    except Exception:
        pass
    return total, by


def commit_velocity() -> str:
    """커밋/일 검증 밀도(첫~마지막 커밋 날짜 실측)."""
    try:
        out = subprocess.run(["git", "log", "--format=%cI"],
                             cwd=ROOT, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=10)
        lines = [l for l in out.stdout.splitlines() if l.strip()]
        if len(lines) < 2:
            return "N/A"
        from datetime import datetime
        newest = datetime.fromisoformat(lines[0])
        oldest = datetime.fromisoformat(lines[-1])
        days = max(1, (newest - oldest).days)
        return f"약 {len(lines) // days}커밋/일 ({len(lines)}커밋 / {days}일)"
    except Exception:
        return "N/A"


def collect() -> dict:
    blocks_total, blocks_by = gate_block_count()
    return {
        "commits": git_commit_count(),
        "selftest_scripts": selftest_scripts(),
        "total_py": len(list(SCRIPTS.glob("*.py"))),
        "guard_checks": guard_check_count(),
        "contract_pass": contract_pass_count(),
        "fix_commits": fix_commit_count(),
        "doc_coverage": doc_coverage(),
        "velocity": commit_velocity(),
        "gate_blocks": blocks_total,
        "gate_blocks_by": blocks_by,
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
    o.append("## 영향범위·거버넌스 실적 (제출용 정량 후보·실측)")
    o.append("")
    o.append("| 메트릭 | 실측값 | 의미 |")
    o.append("|--------|--------|------|")
    o.append(f"| 자동 검증 대상 문서 | {m['doc_coverage']} | 매 커밋 4종 가드가 스캔하는 범위(영향범위 숫자) |")
    o.append(f"| 검증 밀도 | {m['velocity']} | 자기적용 검증 처리량(git 날짜 실측) |")
    o.append(f"| 자기 거버넌스 결함 정정 | {m['fix_commits']}건 | fix·정정·정합·스테일 커밋(프록시·시스템이 잡아 되돌린 흔적) |")
    gb = m["gate_blocks"]
    gb_detail = ", ".join(f"{k} {v}" for k, v in sorted(m["gate_blocks_by"].items())) or "아직 없음(로거 가동 시점 이후 누적)"
    o.append(f"| **게이트 실제 차단** | **{gb}건** | pre-commit이 결함을 저장소 진입 前 물리 차단한 실측(.metrics/gate_blocks.log): {gb_detail} |")
    o.append("")
    o.append("핵심: 규칙을 **프롬프트가 아니라 훅(시스템)으로 강제** → 위반 시 커밋 물리 차단(H 중앙게이트 자기적용).")
    o.append("차단 실측(gate_blocks)은 **2026-07-16 로거 가동 이후** 누적 — 그 전 차단은 로그 미기록(소급 불가·정직).")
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
    assert isinstance(m["fix_commits"], int) and m["fix_commits"] >= 0, m
    assert isinstance(m["gate_blocks"], int) and m["gate_blocks"] >= 0, m
    assert "md" in m["doc_coverage"] or m["doc_coverage"] == "N/A", m
    txt = render(m)
    assert "중앙게이트 자기적용" in txt
    assert "영향범위·거버넌스 실적" in txt
    assert "게이트 실제 차단" in txt
    print("✅ selftest PASS — 메트릭 수집·영향범위/차단 지표·자기검증 러너·렌더 정상")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        return _selftest()
    print(render(collect()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
