# Codex 실행 프롬프트 — Ainnect 관측 후보 절 REFUTE (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).
> 대상 태스크: `codex_tasks/2026-08-18_Ainnect관측후보_REFUTE.md`
> (`pending.json`에 `status:pending` 등록됨, 기한 2026-08-25).
> 트리거 근거: `codex_trigger_scan.py`가 커밋 b36c475에서 `strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md`를
> `bm_spec` 고위험 후보로 자동 탐지(토큰: 계약·파트너·합의).

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스

# A) 대화형
codex
#  → 아래 [프롬프트] 붙여넣기

# B) 비대화형(프롬프트 파일 주입)
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_2026-08-18_Ainnect관측후보_prompt.md)"
```

---

[프롬프트]
이 저장소(AI 운영 ROI 진단 워크스페이스)의 신규 전략 문서 절(§8)을 REFUTE-first로 교차검증하라.

규약: 먼저 `AGENTS.md`를 읽고 그 운영 규약을 따른다(동의하지 말고 반증하라·불확실하면 REFUTED 기본·수치는 재계산·정합은 실제 grep).

태스크: `codex_tasks/2026-08-18_Ainnect관측후보_REFUTE.md`의 「검증 대상 주장」과 「지시」를 그대로 적용한다.
대상: `strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md`의 §0(첫 500자)과 §8 전문.

배경: AI Summit 2026 강연(GEO·Ainnect) 청취 후 Claude가 Ainnect를 "리퍼럴 파트너 관측 후보"로 §8에
추가했다. 2026-07-29 오너 판단으로 이미 "파트너 트랙은 레인 A 단일 유지"가 §0에 명시돼 있어,
§8이 이 결정과 실질적으로 충돌하는지가 핵심 검증 포인트다.

최대 리스크(우선 검증):
- §8이 "관측 후보·레인 아님"이라 라벨링했지만, 실제 서술 톤·위치·비중이 새 정식 레인 제안처럼 읽히는지
  (라벨과 실질 내용의 불일치 — 과거 "정직 라벨은 면죄부가 아니다" 사고 패턴 재확인 필요).
- "완전 미접촉·계약 0"이 Claude가 검증할 수 없는 진술(오너만 아는 사실)인데 단정형으로 쓰이지 않았는지.
- "Schift 실행 트랙 3주 정체"가 인용 근거 파일과 실제로 일치하는지(직접 grep 대조).

직접 실행해 원문과 대조하라(코드 대 주장):
```bash
sed -n '1,15p' strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md
grep -n "레인 A 단일" strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md
sed -n '/## 8\./,$p' strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md
cat room821_collab/2026-08-16_상대제안요청_후속메일_초안.md
python scripts/roi_honesty_guard.py
python scripts/codex_trigger_scan.py
```

출력: 아래 형식 그대로 —
```
verdict: PASS | REFUTED
- 근거(파일:라인 인용) · (REFUTED 시) 정정 권고
핵심 리스크 Top3:
실측해야 할 것:
```
[끝]

---

## 끝나면
결과 전문을 Claude Code 세션에 붙여넣으면 — REFUTED면 그 자리에서 정정, PASS면 결과를 태스크 파일에 커밋.

결과 파일은 `_results/codex_ainnect_candidate_results.md`에
`## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함해 커밋할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.

— 2026-08-20 (오너 실행용 핸드오프)
