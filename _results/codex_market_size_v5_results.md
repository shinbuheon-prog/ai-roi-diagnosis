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