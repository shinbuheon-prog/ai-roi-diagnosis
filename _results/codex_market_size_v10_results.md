# Codex market-size section 2-7-1 v10 final verification (2026-07-28)

## 주장

Commit `929d46f31081a06e12edf689f422cc689d596596` claims to resolve all three v9 findings: native wording for the source-check heading, a logically clear explanation of the missing per-company operating-cost statistic, and respondent-accurate Flexera 84% wording synchronized across KR master, KR submission, and JP submission.

## 반증

No material counterexample remains.

### Native JP review

- `???????????????` is natural and appropriate for a contest-entry heading.
- The per-company operating-cost paragraph now has a clear subject and logic: no applicable Korean statistic was found; deriving a substitute from other values was considered but rejected because it would weaken the basis.
- The Flexera sentence is natural and correctly states that 84% is a share of global survey respondents, not a share of all companies.
- A complete reread found no remaining expression severe enough to constitute an internal-memo calque, mistranslation, or unnatural contest-entry sentence. Compact notation such as formula signs and scenario ranges is appropriate inside tables.

### KR/JP argument and honesty-label parity

PASS.

- KR master and KR submission both say that 84% is a respondent share and not an all-company share.
- JP conveys the identical respondent-population limitation.
- Korea Phase 1 / Japan Phase 2, hypothesis markers, no direct support for the 20% ratio, dependence of TAM on that assumption, N=0, unverified willingness to pay, vendor-side input bias, possible omission/double counting, year mismatch, and rejection of weak per-company derivation are preserved.
- No honesty label is omitted or weakened relative to the KR master.

### Numeric and currency preservation

All 13 required tokens are present in JP section 2-7-1:

`20,437`, `624.6?`, `6,246,489`, `69.5%`, `0.33%`, `14.6?`, `1.4?`, `280?`, `140~420`, `2.7?`, `1.37?`, `2.74?`, `4.11?`.

- `???`: 8 occurrences.
- `?`: 0 occurrences.
- `?`: 0 occurrences.
- KR master and KR submission section 2-7-1 also contain no `?` or `?`.

### Representative-value recalculation

- `(7.4 + 6.3) * 20% = 2.74` trillion won -> displayed 2.7 trillion won.
- `210,000 * 69.5% = 145,950` -> displayed 146,000 firms.
- `20,437 * 69.5% = 14,203.715` -> displayed 14,000 firms.
- Rounded method `14,000 * 2% = 280` firms; exact chained value is 284.0743.

All representative estimates remain consistent with the documented rounding method.

## 판정

**PASS.** Native-language quality, KR/JP honesty-label parity, Flexera respondent scope, 13 numeric tokens, currency gates, and all four representative calculations pass. The condition for setting the ledger decision to `accepted` is satisfied.

## 변경

- Wrote `_results/codex_market_size_v10_results.md`.
- Updated the closed `2026-07-28_market_size` ledger entry to this v10 result and `accepted`.
- Before this closed-ledger update, `python scripts/codex_ledger.py validate` returned exit 0.
- No submission source file required modification during this verification.
