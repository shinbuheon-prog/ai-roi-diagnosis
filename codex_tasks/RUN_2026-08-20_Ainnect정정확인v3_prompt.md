# Codex 실행 프롬프트 — Ainnect §8 정정 확인 v3 (복붙용)

> 오너가 OpenAI Codex CLI로 실행. 아래 「프롬프트」 블록을 그대로 붙여넣는다.
> 실행 위치: 이 워크스페이스 루트(`AI_ROI진단_워크스페이스/`).
> 대상 태스크: `codex_tasks/2026-08-20_Ainnect정정확인v3_REFUTE.md` (경량·1개 문장만 확인).

## 실행 (택1)
```bash
cd ~/Desktop/AIコンテスト/복기_2026/AI_ROI진단_워크스페이스
codex exec "$(sed -n '/^\[프롬프트\]/,/^\[끝\]/p' codex_tasks/RUN_2026-08-20_Ainnect정정확인v3_prompt.md)"
```

---

[프롬프트]
`codex_tasks/2026-08-20_Ainnect정정확인v3_REFUTE.md`의 「검증 대상 주장」과 「지시」를 그대로 적용하라.
v2 REFUTE(`_results/codex_ainnect_candidate_v2_results.md`)가 지적한 "§8:149 memory 상태 단정
불일치"가 이번 커밋으로 해소됐는지만 확인한다. 전체 재검증 불요.

```bash
grep -n "memory\|정본\|검증 대상" strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md | sed -n '1,10p'
sed -n '/## 8\./,$p' strategy/2026-07-23_파트너2트랙_수익화구조_Schift_Tiro파일럿.md
```

출력:
```
verdict: PASS | REFUTED
근거:
```
[끝]

---

결과 파일은 `_results/codex_ainnect_candidate_v3_results.md`에
`## 주장` `## 반증` `## 판정` `## 변경` 4개 한국어 헤딩을 포함해 커밋할 것.
상태를 closed로 갱신하기 전에 `python scripts/codex_ledger.py validate` 를 실행해 exit 0 을 확인할 것.
