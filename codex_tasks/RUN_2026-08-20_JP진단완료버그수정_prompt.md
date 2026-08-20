# Codex 실행 프롬프트 — JP 데모 icpFit 이식 + 개선폭 표시 REFUTE (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).
> 대상 태스크: `codex_tasks/2026-08-20_JP진단완료버그수정_REFUTE.md`
> (`pending.json`에 `status:pending` 등록됨, 기한 2026-08-27).
> ⚠️ **이 커밋은 라이브 크래시 버그 수정을 포함합니다** — JP 데모 진단 완료 시 전원이 에러로
> 막히던 기존 버그(icpFit 미정의)를 고쳤습니다. 빠른 검증이 배포에 도움됩니다.

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스

# A) 대화형
codex
#  → 아래 [프롬프트] 붙여넣기

# B) 비대화형(프롬프트 파일 주입)
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_2026-08-20_JP진단완료버그수정_prompt.md)"
```

---

[프롬프트]
이 저장소(AI 운영 ROI 진단 워크스페이스)의 JP 데모 버그 수정 + 신규 기능을 REFUTE-first로 교차검증하라.

규약: 먼저 `AGENTS.md`를 읽고 그 운영 규약을 따른다(동의하지 말고 반증하라·불확실하면 REFUTED 기본·수치는 재계산·정합은 실제 grep).

태스크: `codex_tasks/2026-08-20_JP진단완료버그수정_REFUTE.md`의 「검증 대상 주장」 3건과 「지시」를 그대로 적용하라.

배경: JP 데모(`demo/ai_roi_diagnosis_jp.html`)의 `renderJourney()`가 `icpFit()`을 호출하는데
JP 파일엔 그 함수가 없어 진단 완료 시 전원 크래시하던 기존 버그를 발견·수정(KR 원본에서 로직 이식,
문구만 일본어 번역). 동시에 KR·JP 양쪽 진단 결과의 "약한 축 Top3"에 "이 축을 5/5로 올리면 종합
점수 +N%p" 개선폭 표시를 신규 추가.

최대 리스크(우선 검증):
- icpFit 이식이 KR과 조건·임계값이 정확히 같은지(`sed -n '951,964p' demo/ai_roi_diagnosis_kr.html`
  vs JP 파일의 이식본 대조).
- 개선폭 계산식이 실제 총점 산식(`total=answers.reduce/40*100`)과 수학적으로 일치하는지.
- KR·JP·deploy_pages 4파일이 서로 동기화됐는지.

직접 실행해 대조하라:
```bash
grep -n "function icpFit" demo/ai_roi_diagnosis_kr.html demo/ai_roi_diagnosis_jp.html
diff demo/ai_roi_diagnosis_kr.html deploy_pages/ai_roi_diagnosis_kr.html
diff demo/ai_roi_diagnosis_jp.html deploy_pages/ai_roi_diagnosis_jp.html
python scripts/roi_contract_check.py
python scripts/roi_honesty_guard.py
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
결과 전문을 Claude Code 세션에 붙여넣으면 — REFUTED는 그 자리에서 정정, PASS는 결과를 태스크 파일에 커밋.

결과 파일은 `_results/codex_jp_bugfix_delta_results.md`에
`## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함해 커밋할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.

— 2026-08-20 (오너 실행용 핸드오프)
