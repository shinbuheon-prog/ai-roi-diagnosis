# Codex 실행 프롬프트 — 응모서 §6 가격 벤치마크 반영 REFUTE (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).
> 대상 태스크: `codex_tasks/2026-08-20_응모서가격반영_REFUTE.md`
> (`pending.json`에 `status:pending` 등록됨, 기한 2026-08-27).
> 트리거 근거: `codex_trigger_scan.py`가 `cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md`를
> `submission_argument`(최고위험) 후보로 자동 탐지. **`build_submission.py`가 이 항목 해소 전까지
> 제출본 재생성 자체를 차단 중**이라 실행이 급합니다.

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스

# A) 대화형
codex
#  → 아래 [프롬프트] 붙여넣기

# B) 비대화형(프롬프트 파일 주입)
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_2026-08-20_응모서가격반영_prompt.md)"
```

---

[프롬프트]
이 저장소(AI 운영 ROI 진단 워크스페이스)의 응모서 §6 가격 반영을 REFUTE-first로 교차검증하라.

규약: 먼저 `AGENTS.md`를 읽고 그 운영 규약을 따른다(동의하지 말고 반증하라·불확실하면 REFUTED 기본·수치는 재계산·정합은 실제 grep).

태스크: `codex_tasks/2026-08-20_응모서가격반영_REFUTE.md`의 「검증 대상 주장」 3건과 「지시」를 그대로 적용하라.
대상: `cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md` §6("비즈니스 모델·단독 P&L").

배경: 2026-08-18 시장 벤치마크(국내 시니어 AI/데이터 프리랜서 일당 32~40만원×5일 원가바닥
175~200만원 + 마진)로 산출한 1주 진단 스프린트 제안가 "약 300만원"을 §6에 추가했다. 이 응모서는
제출 문서라 과장·근거불명은 응모 실격 리스크로 직결된다.

최대 리스크(우선 검증):
- §6 문서 자체엔 벤치마크 산출식이 없어 "300만원"이 근거 없는 숫자처럼 읽히는지(산출 근거는
  이 세션의 launch/ 오퍼 문서에만 있고 응모서엔 없음 — 응모서 자체 완결성 문제).
- 이 숫자 하나 때문에 CVR·churn·ARPA까지 다 실측된 것처럼 오독될 위험.
- 표의 스트림 행(①진단 무료/②운영지원 구독) 어디에도 "1주 스프린트"가 명시되지 않아 새 카테고리를
  암묵적으로 만든 것 아닌지.

직접 실행해 대조하라:
```bash
sed -n '319,332p' cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md
grep -n "300만원\|벤치마크" launch/2026-08-13_상품화_8원칙진단스프린트_오퍼.md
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

결과 파일은 `_results/codex_submission_pricing_results.md`에
`## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함해 커밋할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.

— 2026-08-20 (오너 실행용 핸드오프)
