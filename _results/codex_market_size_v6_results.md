# Codex Market Size Section 2-7-1 v6 REFUTE (2026-07-28)

## 주장

Commit `42e215336acc23cce24cbb95c96ec4942c04abb8` presents representative estimates of KRW 2.7T TAM, 146,000 diagnostic-user ceiling, 14,000 Phase-1 SAM, and 280 paid-PoC conversions. The 20% governance-involvement rate is marked as a hypothesis, and the JP section is intended to express the same model in contest-entry Japanese.

## 반증

### JP native-language review

The meaning and numbers are synchronized, but the prose is not yet native contest-entry Japanese.

- `koukai toukei no genbun base` is translation-like; use the equivalent of "based on the original public-statistics sources."
- The opening `Kankoku chushin / Nihon Phase 2 option` omits particles; rewrite as a complete sentence defining Korea as Phase 1 and Japan as a Phase-2 option.
- `actual willingness-to-pay verification 0` is unnatural; state simply that willingness to pay is unverified.
- Table labels equivalent to `market size (how many yen)` and `user count (how many people/firms)` retain form placeholders and mix persons with firms. Use `market size (amount)` and `target companies (firms)`.
- Replace internal English labels `low/base/high` with formal Japanese labels, and replace `base (median)` with `base case (midpoint of the range)`.
- `uniform adoption assumption` is compressed and translation-like; say that the 69.5% cloud-use rate is assumed to apply uniformly.
- Expressions equivalent to `product of government actuals`, `company-count track`, and `public-statistics anchor` are analyst jargon. Use `calculated from government statistics`, `company-count basis`, and `public statistics used for estimation`.
- Use the Japanese range mark instead of ASCII `~` in formal prose.
- Replace `bias note (honest)` with a neutral heading equivalent to `estimation caveats`.

### Independent recalculation

- TAM base: `(7.4 + 6.3) * 20% = KRW 2.74T`; displayed **KRW 2.7T** is consistent.
- Diagnostic ceiling: `210,000 * 69.5% = 145,950`; displayed **146,000 firms** is consistent.
- SAM: `20,437 * 69.5% = 14,203.715`; displayed **14,000 firms** is consistent.
- PoC base: rounded method `14,000 * 2% = 280`; unrounded chain `14,203.715 * 2% = 284.0743`. Displayed **280 firms** is consistent with the stated rounded-SAM method.
- Range: rounded method gives `140-420`; unrounded chain gives `142.04-426.11`. The displayed range is internally consistent with its rounded input.

### Evidence for the 20% involvement rate

No tier-1 or tier-2 public source located in this review establishes that 20% of the combined Korean cloud and AI vendor-revenue pool is addressable by cost and operational governance.

- FinOps Foundation State of FinOps 2025 establishes optimization and governance as leading priorities, but gives no 20% market-involvement share.
- Flexera 2025 reports that 84% struggle to manage cloud spend, but does not translate this into a 20% share of the combined cloud-plus-AI vendor market.
- FinOps Foundation materials that mention 20% concern individual savings examples or maturity-stage illustrations, not this proposal's TAM share.
- No matching NIPA or SPRi primary statistic for a 20% governance-involvement share was found.

Required disclosure: `20% is an internal base-scenario assumption; no directly supporting public source was identified.` Therefore KRW 2.7T is a derived scenario, not a source-measured market size.

### Currency checks

- KR master and KR submission section 2-7-1: Japanese-yen word/symbol occurrences 0.
- JP submission section 2-7-1 retains Korean-won wording in all eight monetary-value occurrences. However, the placeholder table header market size (how many yen) creates one Japanese-yen word occurrence. This is not a value conversion, but it fails a literal yen-zero gate and should be replaced with market size (amount).

## 판정

**REFUTED - corrections_required.** All four representative figures are arithmetically consistent and currency treatment passes. The JP prose nevertheless contains multiple calques and form-placeholder artifacts, while the central 20% rate lacks direct tier-1/2 public support. It is defensible only as an explicitly internal scenario.

## 변경

1. Rewrite the JP section in native contest-entry prose using the alternatives above.
2. Add beside 20% in all three files: `internal base-scenario assumption; no directly supporting public source identified`, with a natural JP equivalent.
3. Clarify that government sources support only the input market values; they do not support the 20% share or the derived KRW 2.7T estimate.
4. Keep the four representative figures unchanged unless the owner selects another internal scenario rate.
5. Before this closed-ledger update, `python scripts/codex_ledger.py validate` returned exit 0.
