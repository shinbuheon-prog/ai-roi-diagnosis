# Codex market-size section 2-7-1 v9 REFUTE (2026-07-28)

## 주장

Commit `d484f2c9cf3129083f1049ac688743f671c753ff` rewrites the complete JP section rather than applying isolated substitutions. The rewrite claims native contest-entry prose while preserving the KR argument, honesty labels, 13 required numeric tokens, won denomination, zero yen residue, and the four representative calculations.

## 반증

### Native full-section review

The rewrite is substantially more natural than v8. The table, scenario labels, derivation paragraphs, SOM formula, and caveat prose now read coherently as an application document. Most internal-memo fragments and calques are gone.

Three issues remain:

1. `??????????????` uses an unnatural collocation. A native formulation is `???????????????` or simply `???????????`.
2. `??????????????????????????????????????` has an unclear antecedent: one cannot naturally derive a value `from` a statistic that was not found. Prefer `???????????????????1??????????????????`.
3. `?????????????????????84%` changes a respondent-based global survey result into a percentage of companies. Flexera reports a percentage of surveyed respondents who identified cloud-spend management as a top challenge. Prefer `????84%?????????????????????` and retain the global respondent scope.

The first two are native-style defects. The third is an honesty/population-label strengthening relative to the evidence and should be corrected before acceptance.

### KR argument and honesty-label comparison

Preserved:

- Korea Phase 1 and Japan Phase 2 framing.
- Government-source inputs versus hypothesis-marked variables.
- No company performance or confirmed-revenue claim.
- Willingness to pay unverified, N=0, and post-pilot revision.
- 20% has no direct public tier-1/2 support; TAM depends fully on it.
- Vendor-side revenue, omission/double-counting directions, year mismatch, and no per-company operating-cost statistic.
- Derived user counts are explicitly distinguished from directly counted firms.

Potential weakening:

- KR says TAM is not capture explicitly. JP expresses this semantically as only an estimate of reachable market size, which is acceptable but slightly less explicit.
- The Flexera line strengthens respondent evidence into a company-population statement, as noted above.

### Numeric and currency preservation

All 13 required numeric tokens are present in JP section 2-7-1:

- `20,437`, `624.6?`, `6,246,489`, `69.5%`, `0.33%`, `14.6?`, `1.4?`, `280?`, `140~420`, `2.7?`, `1.37?`, `2.74?`, and `4.11?`.
- `???`: 8 occurrences.
- `?`: 0; `?`: 0.

PASS.

### Representative-value recalculation

- `(7.4 + 6.3) * 20% = 2.74` trillion won -> 2.7 trillion won.
- `210,000 * 69.5% = 145,950` -> 146,000 firms.
- `20,437 * 69.5% = 14,203.715` -> 14,000 firms.
- Rounded method `14,000 * 2% = 280` firms; exact chained value is 284.0743.

PASS.

## 판정

**REFUTED - corrections_required.** Numeric preservation, currency, arithmetic, and nearly all argument/honesty labels pass. The strict native full-section gate still fails on two phrases, and the Flexera sentence weakens source-population accuracy. The condition for changing the ledger decision to `accepted` is therefore not met.

## 변경

1. Replace `?????????` with `??????????` or `??????`.
2. Remove the unclear `????` and state directly that the per-company operating-cost estimate was not adopted because no applicable Korean statistic was found.
3. Rewrite the Flexera sentence as a respondent claim, not a company-population claim.
4. Optionally restore an explicit JP equivalent of `TAM is not capture` for exact KR/JP parity.
5. Before this closed-ledger result-path update, `python scripts/codex_ledger.py validate` returned exit 0.
