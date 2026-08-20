# Codex 실행 프롬프트 — 응모서 §6 가격 정정 확인 (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).
> 대상 태스크: `codex_tasks/2026-08-20_응모서가격정정확인_REFUTE.md` (경량·전체 재검증 아님).

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_2026-08-20_응모서가격정정확인_prompt.md)"
```

---

[프롬프트]
`codex_tasks/2026-08-20_응모서가격정정확인_REFUTE.md`의 「검증 대상 주장」 3건과 「지시」를 그대로 적용하라.
이전 REFUTE(`_results/codex_submission_pricing_results.md`)의 3개 정정 권고(산수 오류·근거 투명성·표 행)가
실제로 `cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md` §6에 반영됐는지만 확인한다. 새 REFUTE
라운드가 아니다 — 전체 재검증 불요.

```bash
sed -n '319,335p' cac2/2026-06-30_응모서초안_AI운영ROI진단_B부문.md
python scripts/roi_poc_pricing.py --days 5 --day-rate 360000 --overhead-monthly 0 --amort-clients 1 --margin-pct 65
```

출력:
```
verdict: PASS | REFUTED
근거:
```
[끝]

---

결과 파일은 `_results/codex_submission_pricing_v2_results.md`에
`## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함해 커밋할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.
