# Codex 실행 프롬프트 — 응모서 §1-2 요약 섹션 신설 REFUTE (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).
> 대상 태스크: `codex_tasks/2026-08-20_응모서요약섹션신설_REFUTE.md`
> (`pending.json`에 `status:pending` 등록됨, 기한 2026-08-27).

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스

# A) 대화형
codex
#  → 아래 [프롬프트] 붙여넣기

# B) 비대화형(프롬프트 파일 주입)
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_2026-08-20_응모서요약섹션신설_prompt.md)"
```

---

[프롬프트]
이 저장소(AI 운영 ROI 진단 워크스페이스)의 응모서 신규 §1-2 요약 섹션을 REFUTE-first로 교차검증하라.

규약: 먼저 `AGENTS.md`를 읽고 그 운영 규약을 따른다(동의하지 말고 반증하라·불확실하면 REFUTED 기본·수치는 재계산·정합은 실제 grep).

태스크: `codex_tasks/2026-08-20_응모서요약섹션신설_REFUTE.md`의 「검증 대상 주장」 4건과 「지시」를 그대로 적용하라.

배경: `cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md`의 §4(솔루션)·§7(차별성)은 이미 매우
상세하다. 오늘 그 내용을 압축 재구성한 신규 §1-2("핵심 기능·차별점·전략적 가치 요약")를 §1·§2
사이에 추가했다. **재구성 과정에서 원문에 없던 확정적 어조나 라벨 누락이 생기지 않았는지**가
핵심 검증 포인트다 — 이건 새 콘텐츠 검증이 아니라 "요약이 원문과 실제로 일치하는가"의 대조 검증이다.

최대 리스크(우선 검증):
- "정직: 실증 엣지 0~1개·moat 미주장" 같은 하향 라벨이 요약 과정에서 빠지거나 약해지지 않았는지.
- §7-1의 "가설"·"📐"·"검증 중" 같은 불확실성 표시가 §1-2에서 확정형으로 바뀌지 않았는지.
- 축별 개선폭(+N%p) 언급이 실제 데모 구현(오늘 커밋 5d42aa2)과 부합하는지.

직접 실행해 대조하라:
```bash
sed -n '/## 1-2\./,/## 2\./p' cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md
sed -n '291,332p' cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md
grep -n "todo-delta" demo/ai_roi_diagnosis_kr.html
python scripts/roi_honesty_guard.py
python scripts/roi_contract_check.py
```

출력: 아래 형식 그대로 —
```
verdict: PASS | REFUTED
근거(파일:라인 인용):
(REFUTED 시) 정정 권고:
```
[끝]

---

## 끝나면
결과 전문을 Claude Code 세션에 붙여넣으면 — REFUTED는 그 자리에서 정정, PASS는 결과를 태스크 파일에 커밋 후
바로 `build_submission.py`로 제출본 재생성.

결과 파일은 `_results/codex_submission_summary_section_results.md`에
`## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함해 커밋할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.

— 2026-08-20 (오너 실행용 핸드오프)
