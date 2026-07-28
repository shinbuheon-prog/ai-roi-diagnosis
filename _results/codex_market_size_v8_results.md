# Codex market-size section 2-7-1 v8 REFUTE (2026-07-28)

## 주장

Commit `b74676999427b801c14379825d256cee8dea9312` claims to naturalize all eight JP expressions identified in v7, preserve the currency gates, and retain arithmetic consistency for KRW 2.7T, 146,000 firms, 14,000 firms, and 280 paid-PoC firms.

## 반증

### Eight targeted corrections

All eight listed strings were replaced. Most replacements are natural and materially better:

- The Korea Phase-1/Japan Phase-2 sentence is now grammatical and clear.
- Willingness to pay is naturally stated as unverified.
- The public-statistics heading and company-count heading are readable.
- The 146,000 figure is correctly described as derived from published government values, not directly measured.
- The bias heading is improved to a neutral caveat heading.

Two replacements remain slightly stiff but acceptable in isolation: `????????` and the long parenthetical explaining that 146,000 is a derived estimate.

### Full-section native review

The full section still fails a strict native contest-entry prose gate because awkward expressions remain outside the enumerated eight, and some newly adjacent wording is unnatural:

- `??????????` is a calque. Prefer `???????????`.
- `???????? = ????... / ?? = ...` reads like an internal memo. Use full prose or a compact labeled list.
- `????` in the opening conflicts with `???` later and is semantically vague. Use one defined term consistently.
- `???????` and `???????????` are unnatural nominal compounds. Prefer `????????????` and `???????????`.
- `base(???)` is internal mixed-language notation. Prefer `??????????????`.
- `?????` is less natural than `??????` in Japanese prose.
- `??????????84%` is an overly compressed noun string. Prefer a complete statement such as `???????????????????84%` with its population.
- Heading `???20%???(?????)` remains conspicuously non-native. Prefer `???20%???????`.
- The caveat body still says `??????`, although the heading was corrected. Prefer `?????????????`.
- `??????????????????` is memo shorthand, not submission prose. Prefer a complete sentence explaining that no Korean source statistic was found and the derived value was therefore not adopted.
- ASCII `~`, `low/base/high`, slash-separated fragments, and middle-dot sentence chaining remain readable but reduce formal polish.

No critical mistranslation remains, but the user's explicit requirement was a native full-section review with no newly unnatural expression. That bar is not met.

### Currency verification

- KR master section 2-7-1: `?` 0 and `?` 0.
- KR submission section 2-7-1: `?` 0 and `?` 0.
- JP section 2-7-1: `??` 0 and `?` 0; KR monetary values remain in `???`.

PASS.

### Representative estimates

- `(7.4 + 6.3) * 20% = 2.74` trillion won -> 2.7 trillion won.
- `210,000 * 69.5% = 145,950` -> 146,000 firms.
- `20,437 * 69.5% = 14,203.715` -> 14,000 firms.
- Rounded method `14,000 * 2% = 280` firms; exact chain is 284.0743.

PASS.

## 판정

**REFUTED - corrections_required.** Currency and arithmetic gates pass, and all eight targeted expressions were replaced. The full-section native-language gate still fails because multiple memo-like calques and compressed noun phrases remain. The PASS condition for changing the ledger decision to `accepted` is not satisfied.

## 변경

1. Rewrite the title suffix and opening paragraph as complete native prose.
2. Replace `???????`, `???????????`, `base(???)`, and `?????`.
3. Rewrite `??????????84%` with subject, predicate, and respondent population.
4. Replace `???20%???(?????)`, the residual `??????`, and `??????????????????`.
5. Normalize Japanese range punctuation and scenario labels for formal consistency.
6. Before this closed-ledger result-path update, `python scripts/codex_ledger.py validate` returned exit 0.
