# Codex 교차검증 결과 — 시장규모 §2-7-1 (v5 최종)

> 정합 섹션(고정4종·Claude 정리 / **판정 주체는 Codex**·원문은 아래 「Codex 원문」에 무변경 보존).

## 주장
§2-7-1(KR 정본·KR 제출본·JP 제출본)의 시장규모·유저수 추정이 정부 공개통계로 재현 가능하고, 인용 게이트(총사업체 624.6만·6,246,489개 2023 최종 / 수행기관 NIA)를 충족한다.

## 반증 시도
- 100인이상 20,437개 ÷ 총사업체의 비중 재계산(잠정치 623.9만 사용 시 오차 발생 여부)
- SAM 20,437 × 69.5% · PoC 1~3% 산식 독립 재계산
- SOM 식의 차원 정합(원² 등 단위 오류) 검사
- JP §2-7-1 통화 표기(ウォン 유지·¥/円 오용) 검사
- 국가데이터처 최종 사업체표·NIPA의 NIA 출처 표기 원문 대조

## 판정
**PASS** (4차 REFUTE 지적 2건 해소 확인). 0.3272%≈0.33% 재현 · SAM 14,203.7社≈1.4만 · PoC 142.0~426.1社≈140~420 재현 · SOM 단위 정합 · JP 통화 오용 0 · 구값 623.9만/오기 KISA 잔재 각 0건 · ledger gate·build_submission --selftest PASS.

## 변경
- 3파일 §2-7-1: 총사업체 623.9만(잠정) → 624.6만(6,246,489개·2023 최종)
- 3파일 §2-7-1: 수행기관 KISA → NIA
- pending.json `2026-07-28_market_size` → status: closed (result_path=본 파일·최종 판정 accepted)

---

## Codex 원문 (무변경)

# Codex Market Size Section 2-7-1 v5 Final Verification (2026-07-28)

## VERDICT

**PASS.** Commit `9dea6f41e18a33c6fb2dc57c6a258f202691d7fd` resolves both citation-gate findings from the fourth REFUTE across the KR master, KR submission, and JP submission.

## Scope

- KR master section 2-7-1
- KR submission section 2-7-1
- JP submission section 2-7-1

## Independent reproduction

- 2023 final establishments: **6,246,489**, rounded to **6.246 million**.
- Establishments with 100+ employees: `15,817 + 4,620 = 20,437`.
- Share: `20,437 / 6,246,489 * 100 = 0.327175...%`, rounded to **0.33%**.
- SAM: `20,437 * 69.5% = 14,203.715`, approximately **14,000 firms**.
- PoC: `14,203.715 * 1-3% = 142.04-426.11`, expressed as the scenario range **140-420 firms**.

## Citation-gate matrix

| Gate | KR master | KR submission | JP submission | Result |
|---|---:|---:|---:|---|
| `6,246,489` | 1 | 1 | 1 | PASS |
| Rounded 6.246 million | 1 | 1 | 1 | PASS |
| `NIA` | 1 | 1 | 1 | PASS |
| Stale 6.239 million | 0 | 0 | 0 | PASS |
| Incorrect `KISA` | 0 | 0 | 0 | PASS |

## Evidence

- The official final Census on Establishments table reports 6,246,489 total establishments for 2023, including 15,817 with 100-299 employees and 4,620 with 300+ employees.
- The official NIPA page attributes the 28.0% AI-use statistic for firms with 10+ employees to the Informatization Statistics Survey, NIA.
- Commit diff and current content agree across all three files.
- `python scripts/build_submission.py --selftest`: PASS.

## Action

- Wrote `_results/codex_market_size_v5_results.md`.
- Set `2026-07-28_market_size` to `closed` in `codex_tasks/pending.json` and updated its result path to this v5 report.