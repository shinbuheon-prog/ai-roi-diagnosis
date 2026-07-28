"""구조 계약 체크 — 「중요 룰은 프롬프트가 아니라 훅으로 강제」의 기계적 집행 (0원).

배경(2026-07-03): 프롬프트(CLAUDE.md)에만 있던 3개 룰을 코드 계약으로 승격.
  C1 demo/ ↔ deploy_pages/ 동기화 — 원본 수정 후 재드래그용 복사본이 구버전이면 커밋 차단(리스크 톱4 ④ 해소)
  C2 KR/JP 데모 결과코드 계약 일치 — 버전(AIS2)·IDX(점수→코드)·AWSC(도입상황→1자) 두 데모 동일
  C3 인코더↔디코더 계약 — 데모 JS의 AWSC ↔ scripts/roi_result_code.py 의 AWS 역매핑 일치(드리프트=회수 데이터 전손)
  C4 공개 HTML 전부 noindex 유지
  C5 PII 입력 필드 0 — email/tel input 금지(데모·공개본)

실행: python scripts/roi_contract_check.py   → 위반 시 exit 1 (pre-commit 게이트).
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
DEMO = ROOT / "demo"
DEPLOY = ROOT / "deploy_pages"
PAIRS = ["ai_roi_diagnosis_kr.html", "ai_roi_diagnosis_jp.html",
         "bench_report_IT_jp.html"]  # 환원 리포트도 동기화·noindex·PII 훅 커버(2026-07-04)

sys.path.insert(0, str(ROOT / "scripts"))
from roi_result_code import AWS as DECODER_AWS  # noqa: E402  {코드1자: 값}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def extract_map(js_src: str, name: str) -> dict:
    m = re.search(rf"const {name}=\{{([^}}]*)\}}", js_src)
    if not m:
        return {}
    return dict(re.findall(r"([A-Za-z_0-9.]+):'([^']*)'", m.group(1)))


def main() -> int:
    fails: list[str] = []
    ok: list[str] = []

    # C1 동기화
    for f in PAIRS:
        if read(DEMO / f) == read(DEPLOY / f):
            ok.append(f"C1 동기화 {f}")
        else:
            fails.append(f"C1 demo/{f} ≠ deploy_pages/{f} — 재동기화 필요: "
                         f"Copy-Item demo\\{f} deploy_pages\\ -Force (또는 cp)")

    # C2 KR/JP 계약 일치
    kr, jp = read(DEMO / PAIRS[0]), read(DEMO / PAIRS[1])
    for name in ("IDX", "AWSC"):
        mk, mj = extract_map(kr, name), extract_map(jp, name)
        if not mk or not mj:
            fails.append(f"C2 {name} 매핑 추출 실패(kr={bool(mk)}, jp={bool(mj)})")
        elif mk != mj:
            fails.append(f"C2 {name} KR≠JP: {mk} vs {mj}")
        else:
            ok.append(f"C2 {name} KR/JP 일치")
    for lang, src in (("kr", kr), ("jp", jp)):
        if "'AIS2'" in src:
            ok.append(f"C2 버전 AIS2 ({lang})")
        else:
            fails.append(f"C2 결과코드 버전 태그 'AIS2' 누락({lang}) — 인코더 드리프트 의심")

    # C3 인코더(AWSC: 값→1자) ↔ 디코더(AWS: 1자→값) 역매핑
    awsc = extract_map(kr, "AWSC")
    enc_inv = {v: k for k, v in awsc.items()}          # 1자→값
    dec = {k: v for k, v in DECODER_AWS.items() if k != "-"}
    if enc_inv == dec:
        ok.append(f"C3 인코더↔디코더 AWS 매핑 일치({len(dec)}종)")
    else:
        fails.append(f"C3 인코더↔디코더 불일치: demo {enc_inv} vs decoder {dec}")

    # C4 noindex · C5 PII 입력 필드
    publics = [DEMO / f for f in PAIRS] + [DEPLOY / f for f in PAIRS] + [DEPLOY / "index.html"]
    for p in publics:
        src = read(p)
        rel = p.relative_to(ROOT).as_posix()
        if "noindex" in src:
            ok.append(f"C4 noindex {rel}")
        else:
            fails.append(f"C4 noindex 누락: {rel}")
        if re.search(r'type="(email|tel)"', src):
            fails.append(f"C5 PII 입력 필드(email/tel) 발견: {rel} — PII 0 원칙 위반")
        else:
            ok.append(f"C5 PII 필드 0 {rel}")

    # C6 적재 계약 — 클라이언트 payload 키 ⊆ 수집기(Lambda) 저장 필드
    # 근거: 2026-07-28 사고 — 클라이언트만 스키마 v2로 올려 roi_cta가 400 거부되고
    #       신규 필드 6종이 조용히 버려졌다. 「3곳 동시 갱신」을 사람 기억이 아니라 게이트로 강제한다.
    lam = ROOT / "infra" / "roi_ingest_lambda.yaml"
    demo_kr = DEMO / "ai_roi_diagnosis_kr.html"
    if lam.exists() and demo_kr.exists():
        src = demo_kr.read_text(encoding="utf-8")
        lam_txt = lam.read_text(encoding="utf-8")
        saved = set(re.findall(r'item\["(\w+)"\]', lam_txt))
        head = lam_txt[lam_txt.find("item = {"):lam_txt.find("b = band")]
        saved |= set(re.findall(r'"(\w+)":', head))
        saved |= {"axis_" + c for c in "ABCDEFGH"}
        # 클라이언트가 payload 내부에 담는 type은 수집기에서 event_type으로 저장(이름 매핑)
        alias = {"type": "event_type"}
        missing = []
        for label, start, end in (("진단", "const p={schema_version:2", "};"),
                                  ("CTA", "const e = {", "};")):
            i = src.find(start)
            if i < 0:
                continue
            keys = set(re.findall(r'(\w+)\s*:', src[i:src.find(end, i)]))
            keys = {alias.get(k, k) for k in keys}
            for k in sorted(keys - saved):
                # 값 표현식에서 딸려온 토큰 제외(필드가 아님)
                if k in ("last", "c", "d", "code", "uid", "icpFit", "answers", "ts_local"):
                    continue
                missing.append(f"{label}.{k}")
        if missing:
            fails.append("C6 적재 계약 위반 — 수집기가 저장하지 않는 payload 키: "
                         + ", ".join(missing) + " (infra/roi_ingest_lambda.yaml 동시 갱신 필요)")
        else:
            ok.append(f"C6 적재 계약 (payload 키 ⊆ 수집기 저장 필드 {len(saved)}종)")

    print("=== 구조 계약 체크 (훅 강제·0원) ===")
    print(f"통과 {len(ok)}건" + (f" · 위반 {len(fails)}건" if fails else " · 위반 0"))
    for f in fails:
        print(f"🔴 {f}")
    if fails:
        print("\n정정 후 재커밋(exit 1).")
        return 1
    print("✅ C1 동기화 · C2 KR/JP 계약 · C3 인코더↔디코더 · C4 noindex · C5 PII 0 — 전부 일치.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
