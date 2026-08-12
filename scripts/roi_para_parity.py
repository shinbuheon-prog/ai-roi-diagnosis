#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""C7 문단 단위 KR/JP 대칭 게이트 (0원·로컬) — D3「부분 전파·정합 누락」 차단.

근거: 구조 계약 C2는 **파일 단위**로만 KR/JP를 본다. 그래서 문단이 통째로
빠져도 통과했다 — 실제 사고 3건(B-4 문단 JP 누락 · FB 유래 근거 소실 ·
DB session_id 미저장). 2026-08-12 측정에서도 §2-8 KR 5 / JP 3 격차가 있었고
그중 1건이 **실제 누락**(「외부 비평 반영·수익모델 초점화」)이었다.

무엇을 보는가: 응모서 KR 제출본 ↔ JP 제출본의 **★ 마커 문단 수를 섹션별로** 비교.

왜 단순 개수 일치가 아닌가: JP가 KR 2개 문단을 **의도적으로 병합**한 사례가 있다
(§2-8 「GTM 모션의 제3자 관찰」 + 「구조 레벨 관찰」 → 「外部観察」 1건).
개수만 보면 이 병합이 위반으로 오탐된다. 그래서 **알려진 병합을 명시 등록**하고
등록되지 않은 격차만 exit 1 로 막는다.

⚠️ 한계(정직):
  - 문단 **개수**만 본다. 내용이 실제로 대응하는지는 **판정하지 않는다**(의미 판단).
  - 병합 등록은 사람이 한다. 등록을 남발하면 게이트가 무력해진다.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
KR = ROOT / "cac2/submission/2026-06-30_응모서초안_AI운영ROI진단_B부문_제출본.md"
JP = ROOT / "cac2/submission/2026-06-30_응모서초안_AI운영ROI진단_B부문_제출본_jp.md"

MARK = "- **★"

MASTER = ROOT / "cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md"

# 알려진 의도적 병합. {섹션: (허용 수, KR 원문 앵커, JP 병합처 앵커)}
#
# ⚠️ T3(2026-08-12): 종전에는 숫자만 있었고 「주석을 남긴다」는 권고뿐이었다 —
# 빨간불을 끄는 가장 싼 방법이 **숫자 1 증가**였다(critic 지적 15: 무력화 문).
# 이제 앵커 2개를 **코드가 검사**한다. 실제 문서에서 찾을 수 없는 앵커를 등록하면
# 그 자체로 exit 1 이다. 즉 등록에 「실물을 확인했다」는 비용이 든다.
ALLOWED_MERGE: dict[str, tuple[int, str, str]] = {
    "2-8": (1, "구조 레벨 관찰", "外部観察"),
}


def section_counts(path: Path) -> dict[str, int]:
    """섹션 번호별 ★ 문단 수. 섹션 번호는 '## 2-8. …' → '2-8'."""
    counts: dict[str, int] = {}
    cur = "(head)"
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{2,3}\s+([0-9][0-9\-]*)", line)
        if m:
            cur = m.group(1).rstrip(".")
        if line.startswith(MARK):
            counts[cur] = counts.get(cur, 0) + 1
    return counts


JP_OVERRIDE: Path | None = None  # 셀프테스트에서만 합성 파일로 바꿔 끼운다


def check(quiet: bool = False) -> int:
    def say(*a):
        if not quiet:
            print(*a)

    jp_path = JP_OVERRIDE or JP
    say("=== C7 문단 대칭 게이트 (0원·로컬) ===")
    if not KR.exists() or not jp_path.exists():
        say("⚠️ 제출본 파일 없음 — 판정 생략(통과 처리)")
        return 0

    k, j = section_counts(KR), section_counts(jp_path)
    fails, ok, notes = [], [], []

    # ── T3: ALLOWED_MERGE 등록 앵커 실재 검사 (무력화 문 차단) ──
    kr_txt = KR.read_text(encoding="utf-8")
    jp_txt = jp_path.read_text(encoding="utf-8")
    for sec, (_n, kr_anchor, jp_anchor) in ALLOWED_MERGE.items():
        if kr_anchor not in kr_txt:
            fails.append(f"ALLOWED_MERGE §{sec}: KR 앵커 「{kr_anchor}」를 KR 문서에서 찾을 수 없음 "
                         "→ 근거 없는 등록(또는 원문이 바뀜)")
        if jp_anchor not in jp_txt:
            fails.append(f"ALLOWED_MERGE §{sec}: JP 병합처 앵커 「{jp_anchor}」를 JP 문서에서 찾을 수 없음 "
                         "→ 병합이 사라졌거나 근거 없는 등록")

    # ── T2: 마스터 ↔ KR 제출본 신선도 (생성물만 보면 무성 회귀) ──
    # KR 제출본은 build_submission.py 생성물이다. 마스터만 고치고 재빌드를 안 하면
    # 이 게이트는 낡은 제출본을 검사하고 ✅를 낸다(critic 지적 5).
    if MASTER.exists():
        m = section_counts(MASTER)
        for sec in sorted(set(m) | set(k)):
            a_m, a_k = m.get(sec, 0), k.get(sec, 0)
            if a_m != a_k:
                fails.append(f"§{sec}: 마스터 {a_m} / KR 제출본 {a_k} — "
                             "제출본이 마스터와 다르다 → `python scripts/build_submission.py` 재실행 필요")

    for sec in sorted(set(k) | set(j)):
        a, b = k.get(sec, 0), j.get(sec, 0)
        allowed = ALLOWED_MERGE.get(sec, (0, "", ""))[0]
        # ⚠️ 상한 비교(2026-08-12 critic 정정): 종전 `== allowed` 는 정확 일치라,
        # 등록 섹션에서 KR 문단이 하나 줄어 대칭이 되면 「JP가 많음」이라는 **틀린 진단**을 냈다.
        # 오탐이 나면 사람이 등록부를 만지게 되고, 그 손이 곧 무력화 경로다.
        if 0 <= a - b <= allowed:
            ok.append(sec)
            if allowed and a - b == allowed:
                notes.append(f"§{sec}: KR {a} / JP {b} — 등록된 병합 {allowed}건 반영")
            elif allowed:
                notes.append(f"§{sec}: KR {a} / JP {b} — 등록 병합 {allowed}건보다 격차 작음(대칭)")
        elif a - b > allowed:
            fails.append(
                f"§{sec}: KR {a} / JP {b} — JP에 {a - b - allowed}건 부족"
                f"{'(등록 병합 ' + str(allowed) + '건 제외 후)' if allowed else ''}"
                " → 문단 누락 의심"
            )
        else:
            fails.append(f"§{sec}: KR {a} / JP {b} — JP가 {b - a + allowed}건 많음 → KR 누락 의심")

    for n in notes:
        say("  ℹ️ " + n)
    say(f"섹션 {len(ok) + len(fails)}개 검사 · 합계 KR {sum(k.values())} / JP {sum(j.values())}")

    if fails:
        say()
        for f in fails:
            say("  🔴 " + f)
        say()
        say("해소: 누락 문단을 채우거나, 의도적 병합이면 ALLOWED_MERGE 에 근거와 함께 등록.")
        return 1

    say("✅ 위반 0 — 섹션별 ★ 문단 수가 KR/JP 대칭(등록 병합 반영).")
    return 0


def selftest() -> int:
    """check() 를 **실제로 호출**해 검증한다.

    ⚠️ v1 은 판정식(`a-b > allowed`)을 셀프테스트 안에 복제해 자기와 비교했다 —
    check() 를 통째로 망가뜨려도 PASS 였다(critic 적대검증 지적). 이제 임시 파일에
    합성 누락을 만들어 check() 의 실제 exit 코드를 본다.
    """
    import tempfile

    ok = True
    k, j = section_counts(KR), section_counts(JP)
    if not k or not j:
        print("❌ 파싱 실패 — 섹션이 0개")
        return 1
    print(f"✅ 파싱 OK — KR 섹션 {len(k)}개 / JP 섹션 {len(j)}개")

    # 커버리지 정직 표기: 행 선두 불릿 ★ 만 본다(표 셀·헤딩의 ★ 는 시야 밖)
    kr_txt = KR.read_text(encoding="utf-8")
    total_star = kr_txt.count("★")
    seen = sum(k.values())
    print(f"ℹ️ 커버리지: 행 선두 불릿 ★ {seen} / 문서 전체 ★ {total_star} "
          f"({seen * 100 // max(total_star, 1)}%) — 표 셀·헤딩의 ★ 는 검사하지 않는다")

    # 현 상태에서 check() 가 통과인지 먼저 확인
    base = check(quiet=True)
    print(f"{'✅' if base == 0 else '🔴'} 현 상태 check() = {base}")

    # 합성 누락: JP 사본에서 ★ 불릿 1줄을 지우고 check() 가 1을 내는지
    jp_txt = JP.read_text(encoding="utf-8")
    lines = jp_txt.splitlines(keepends=True)
    idx = next((i for i, l in enumerate(lines) if l.startswith(MARK)), None)
    if idx is None:
        print("❌ JP에 ★ 불릿이 없어 합성 검증 불가")
        return 1
    global JP_OVERRIDE
    with tempfile.TemporaryDirectory() as td:
        fake = Path(td) / "jp_missing.md"
        fake.write_text("".join(lines[:idx] + lines[idx + 1:]), encoding="utf-8")
        JP_OVERRIDE = fake
        try:
            rc = check(quiet=True)
        finally:
            JP_OVERRIDE = None
    detected = rc == 1
    print(f"{'✅' if detected else '❌'} 합성 누락 1건 → check() = {rc} "
          f"({'검출됨' if detected else '미검출 = 게이트 무력'})")
    ok = ok and detected and base == 0

    print("--- 셀프테스트 " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        raise SystemExit(selftest())
    raise SystemExit(check())
