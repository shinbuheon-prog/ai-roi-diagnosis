# -*- coding: utf-8 -*-
"""codex_trigger_scan — 교차검증 후보의 결정론적 탐지 (Claude 판정 배제).

Codex 루틴 REFUTE(2026-07-24) 최소 생존 조건 ①: 트리거 판정을 Claude(same-model)에서
분리한다. 이 스크립트는 git diff를 고정 규칙으로 스캔해 REFUTE 후보를 표준출력·(옵션)JSON으로
낸다. Claude는 후보의 태스크 내용을 쓸 수 있으나, 후보를 단독으로 not_required로 닫을 수 없다
(제외는 오너 승인 — codex_ledger.py 참조).

⚠️ 정직: 패턴 SET 자체는 Claude가 저술했다 → same-model 잔존 위험을 「제거」가 아니라 「적용을
결정론화」한 것. 효과(오류 저감) 미측정. false pos/neg 있음(후보 탐지기이지 보증기가 아님).

usage:
  python scripts/codex_trigger_scan.py [--range <git-range>] [--json codex_tasks/pending_scan.json]
  기본 range = 스테이징(--cached). range 예: origin/main...HEAD, HEAD~1
exit: 항상 0 (advisory·비차단). 차단은 codex_ledger.py --gate 담당.
"""
import subprocess, sys, re, json, argparse, os

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── 위험 규칙: 외부 config(codex_tasks/trigger_config.json) 우선, 없으면 내장 기본값 ──
# same-model 편향 완화 = 패턴 SET을 Claude 하드코딩이 아니라 팀이 정의(ROUTINE §1).
_DEFAULT_PATHS = ('demo/', 'deploy_pages/', 'strategy/', 'cac2/', 'product/',
                  'scripts/roi_', 'CLAUDE.md', 'PROJECT_CONTEXT.md')
_DEFAULT_TOKENS = [
    r'\d[\d,\.]*\s*(%|원|엔|万|万円|배|건|명|점)', r'\$\d', r'¥\d',
    '실측', '달성', '검증', '효과', '해소', '보증', '계약', '합의', '수익', '정확도',
    '전환', 'CVR', 'churn', 'ROI', '절감', '손익분기', '벤치', '토큰비',
    'icpFit', 'starter', 'core', "fit:'", 'score', 'gate', 'route', 'SPEND_MID',
    '실제 제품', '함께 판다', '확실한', '동시에 고객', '실행 엔진', '파트너',
]
_DEFAULT_HIGH = ('demo_logic', 'submission_argument', 'canonical', 'bm_spec')

_cfg_path = os.path.join(os.path.dirname(__file__), '..', 'codex_tasks', 'trigger_config.json')
try:
    _cfg = json.load(open(_cfg_path, encoding='utf-8'))
    RISK_PATHS = tuple(_cfg.get('risk_paths') or _DEFAULT_PATHS)
    RISK_TOKENS = _cfg.get('risk_tokens') or _DEFAULT_TOKENS
    HIGH_CLASSES = tuple(_cfg.get('high_risk_classes') or _DEFAULT_HIGH)
except Exception:
    RISK_PATHS, RISK_TOKENS, HIGH_CLASSES = _DEFAULT_PATHS, _DEFAULT_TOKENS, _DEFAULT_HIGH

RISK_RE = re.compile('|'.join(RISK_TOKENS))

# 고위험 클래스(결과 없으면 제출 차단 대상 — codex_ledger 게이트가 참조)
def risk_class(path, added, removed):
    if path.startswith(('demo/', 'deploy_pages/')) and re.search(r'function\s+\w+|icpFit|score|gate|route|SPEND_MID', added+removed):
        return 'demo_logic'      # high
    if path.startswith('cac2/') and path.endswith('.md'):
        return 'submission_argument'  # high
    if 'CLAUDE.md' in path or 'canonical' in (added+removed).lower():
        return 'canonical'       # high
    if path.startswith('strategy/') or path.startswith('product/'):
        return 'bm_spec'         # high
    return 'numeric_or_copy'     # medium


def git(*args):
    # core.quotepath=false: 한글·일본어 파일명을 \354\235... 8진 이스케이프로 내보내지 않게 한다.
    # 이게 없으면 위험 경로 정규식(cac2/…·응모서…)이 한글 경로를 매칭하지 못해 트리거가 조용히 빠진다
    # (2026-07-30 발견 — confidential_sweep.py의 같은 버그와 동일 원인).
    r = subprocess.run(['git', '-c', 'core.quotepath=false', *args],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout or ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--range', default=None, help='git diff range (기본: --cached 스테이징)')
    ap.add_argument('--json', default=None, help='후보를 JSON으로 저장할 경로')
    args = ap.parse_args()

    diff_args = ['diff', '--unified=0']
    diff_args += ([args.range] if args.range else ['--cached'])
    diff = git(*diff_args)
    if not diff.strip():
        # 스테이징이 비면 직전 커밋과 비교(편의)
        diff = git('diff', '--unified=0', 'HEAD~1') if not args.range else ''

    # 파일별 added/removed 라인 수집
    files = {}
    cur = None
    for line in diff.splitlines():
        if line.startswith('+++ b/'):
            cur = line[6:]
            files.setdefault(cur, {'add': '', 'del': ''})
        elif cur and line.startswith('+') and not line.startswith('+++'):
            files[cur]['add'] += line[1:] + '\n'
        elif cur and line.startswith('-') and not line.startswith('---'):
            files[cur]['del'] += line[1:] + '\n'

    candidates = []
    for path, ch in files.items():
        if not path.startswith(RISK_PATHS):
            continue
        body = ch['add'] + ch['del']
        hits = sorted(set(m.group(0) for m in RISK_RE.finditer(body)))
        if not hits:
            continue
        # 순수 표시층인지(위험 토큰이 표시층 힌트뿐인 경우) — 그래도 계약/성과 토큰이면 유지
        rc = risk_class(path, ch['add'], ch['del'])
        candidates.append({'path': path, 'risk_class': rc,
                           'high': rc in ('demo_logic', 'submission_argument', 'canonical', 'bm_spec'),
                           'tokens': hits[:8]})

    if not candidates:
        print('✅ 트리거 후보 0 — REFUTE 태스크 불요(결정론적 판정·advisory).')
        if args.json:
            json.dump([], open(args.json, 'w', encoding='utf-8'))
        return 0

    print(f'⚠️ 교차검증 후보 {len(candidates)}건 (결정론적·Claude 판정 배제):')
    for c in candidates:
        mark = '🔴 고위험(결과 없으면 제출 차단 대상)' if c['high'] else '🟡 중위험'
        print(f'  {mark} · {c["path"]} [{c["risk_class"]}]')
        print(f'     토큰: {", ".join(c["tokens"])}')
    print('\n→ 각 고위험 후보에 codex_tasks/<날짜>_<slug>_REFUTE.md 생성 + codex_ledger.py add 로 등록.')
    print('  제외하려면 오너 승인(codex_ledger.py exclude) — Claude 단독 not_required 금지.')
    if args.json:
        json.dump(candidates, open(args.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return 0  # advisory


if __name__ == '__main__':
    sys.exit(main())
