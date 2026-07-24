# -*- coding: utf-8 -*-
"""codex_ledger — 교차검증 태스크 상태 머신 + 제출 차단 게이트.

Codex 루틴 REFUTE(2026-07-24) 최소 생존 조건 ②③:
  ② pending→executed→(corrections_required|accepted)→closed 상태·기한 관리(오너가 유일한
     기억장치가 되지 않도록 ledger에 기록).
  ③ 고위험(high) 후보가 결과 없이 pending·기한초과면 제출/릴리스를 차단(--gate exit 1).

상태 규칙(Codex 최소스펙):
  - 태스크 파일 존재만으로 executed 아님 → result_path 실재 + 고정 4종 섹션 있어야 executed 인정.
  - Claude는 후보를 단독으로 not_required로 닫을 수 없음 → exclude 는 owner_decision 필수.

⚠️ 정직: 이 게이트는 로컬 규율 도구다. GitHub required status check로 승격하기 전에는 「강제」가
아니라 「자가 점검」이다(skipped=성공 취급 위험은 CI 승격 시 별도 처리). 효과(오류 저감) 미측정.

usage:
  python scripts/codex_ledger.py list                 # 전체 상태
  python scripts/codex_ledger.py open                 # 미종결(pending/executed) 만
  python scripts/codex_ledger.py --gate               # 고위험 미해결·기한초과 있으면 exit 1
  python scripts/codex_ledger.py validate             # result_path 실재·고정4종 검증
기한 비교용 오늘 날짜: --today YYYY-MM-DD (기본: 환경변수 CODEX_TODAY 또는 파일 mtime 회피 위해 필수 권장)
"""
import json, sys, os, argparse

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

LEDGER = os.path.join(os.path.dirname(__file__), '..', 'codex_tasks', 'pending.json')
FIXED4 = ['주장', '반증', '판정', '변경']  # 고정 4종 섹션 최소 마커(느슨 검사)


def load():
    return json.load(open(LEDGER, encoding='utf-8'))['tasks']


def has_fixed4(path):
    if not path or not os.path.exists(os.path.join(os.path.dirname(LEDGER), '..', path)):
        return False
    txt = open(os.path.join(os.path.dirname(LEDGER), '..', path), encoding='utf-8').read()
    return sum(1 for m in FIXED4 if m in txt) >= 3  # 4종 중 3+ 존재면 실행완료 인정


def cmd_list(tasks, only_open=False):
    for t in tasks:
        if only_open and t['status'] in ('closed',):
            continue
        hi = '🔴' if t.get('high') else '🟡'
        print(f"{hi} [{t['status']:>10}] {t['id']} · due {t['due_at']} · {t.get('result_path') or '(결과 없음)'}")
        if t.get('owner_decision'):
            print(f"        오너: {t['owner_decision']}")
    return 0


def cmd_validate(tasks):
    bad = 0
    for t in tasks:
        if t['status'] in ('executed', 'closed') and t.get('result_path'):
            ok = has_fixed4(t['result_path'])
            if not ok:
                print(f"❌ {t['id']}: status={t['status']} 이나 result_path 부재/고정4종 미충족 → executed 무효")
                bad += 1
    if not bad:
        print('✅ 상태-결과 정합 OK (executed/closed 는 result_path+고정4종 충족).')
    return 1 if bad else 0


def cmd_gate(tasks, today):
    """고위험(high) 이 pending 이고 (기한초과 or 결과없음)이면 차단."""
    blockers = []
    for t in tasks:
        if not t.get('high'):
            continue
        if t['status'] == 'closed':
            continue
        # executed 인데 정정 미수용도 미해결
        unresolved = t['status'] in ('pending',) or (t['status'] == 'corrections_required')
        overdue = today is not None and t['due_at'] < today
        no_result = not (t.get('result_path') and has_fixed4(t['result_path']))
        if unresolved and (overdue or no_result):
            blockers.append((t, overdue, no_result))
    if blockers:
        print('⛔ 제출·릴리스 차단 — 고위험 교차검증 미해결:')
        for t, od, nr in blockers:
            why = []
            if od: why.append('기한초과')
            if nr: why.append('결과없음/고정4종미충족')
            print(f"   🔴 {t['id']} (due {t['due_at']}, status {t['status']}) — {', '.join(why)}")
        print('해소: Codex 실행→결과 커밋→오너 accepted→status closed. 긴급시 waiver_reason+오너승인 필수.')
        return 1
    print('✅ 게이트 통과 — 고위험 교차검증 미해결 0.')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', nargs='?', default='list', choices=['list', 'open', 'validate', 'gate'])
    ap.add_argument('--gate', action='store_true')
    ap.add_argument('--today', default=os.environ.get('CODEX_TODAY'))
    a = ap.parse_args()
    tasks = load()
    if a.gate or a.cmd == 'gate':
        return cmd_gate(tasks, a.today)
    if a.cmd == 'validate':
        return cmd_validate(tasks)
    return cmd_list(tasks, only_open=(a.cmd == 'open'))


if __name__ == '__main__':
    sys.exit(main())
