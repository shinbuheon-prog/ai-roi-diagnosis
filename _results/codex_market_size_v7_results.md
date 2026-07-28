# Codex market-size section 2-7-1 v7 REFUTE (2026-07-28)

## 주장

Commit `a76256fbe9ef33ddbf1bd40c94fb61e44389f927` claims to resolve v6 by (1) disclosing the lack of public support for the 20% involvement rate in all three files, (2) naturalizing four JP expressions, (3) removing the JP `??` residue while preserving won-denominated values, and (4) retaining the four representative estimates.

## 반증

### 1. Disclosure synchronization

PASS. KR master, KR submission, and JP submission each contain both required disclosures:

- beside the representative TAM formula: 20% has no public basis and is an internal design assumption;
- in a dedicated caveat: no tier-1/2 source was found, FinOps Foundation/Flexera support only problem importance, and TAM depends on this assumption.

### 2. JP native-language review

Partial improvement, but not a native-quality PASS.

- `????(??)` and `?????(??)` are natural and remove the form-placeholder problem.
- `??????????????` and `????????????????` are understandable and substantially better.
- The revised explanatory and SOM sentences are generally natural.
- `???????????????` is grammatically possible but semantically misleading: 14.6?? is a derived product of two statistics, not itself a measured government value. Prefer `?????????????`.
- New phrase `???????` is stiff and non-native for an entry document. Prefer `?????????` or `???????`.
- Existing calques remain: `????`, `??Phase 2?????`, `????????0`, `????????`, `???????`, and `??????(??)`.
- `???20%???(?????)` is also an unnatural heading. Prefer `???20%???????`.
- Formal Japanese still uses ASCII `~` in ranges and internal labels `low/base/high`; these are readable but not polished contest prose.

Therefore the four targeted replacements improved the text, but new awkward wording appeared and older translation artifacts remain.

### 3. Currency gate

- KR master section: `?` 0, `?` 0.
- KR submission section: `?` 0, `?` 0.
- JP section: `??` 0 and `?` 0; all KR amount values remain denominated in `???`.

PASS.

### 4. Independent recalculation

- TAM base: `(7.4 + 6.3) * 0.20 = 2.74` trillion won -> displayed 2.7 trillion won.
- User ceiling: `210,000 * 0.695 = 145,950` -> displayed 146,000 firms.
- SAM: `20,437 * 0.695 = 14,203.715` -> displayed 14,000 firms.
- Paid PoC base: rounded method `14,000 * 0.02 = 280`; exact chain gives 284.0743 -> displayed 280 firms is consistent with the documented rounded method.

PASS.

## 판정

**REFUTED - corrections_required.** Points 1, 3, and 4 pass. Point 2 fails the requested native-language/no-new-calque gate. Because the user conditioned `accepted` on PASS, the ledger must not be changed to accepted.

## 변경

1. Replace `???????????????` with `?????????????`.
2. Replace `???????` with `???????`.
3. Naturalize the remaining opening and heading calques: `????`, `??Phase 2?????`, `????????0`, `????????`, `???????`, `??????(??)`, and `???20%???(?????)`.
4. Prefer Japanese range punctuation and `??/??/??` for formal consistency.
5. Before this closed-ledger result-path update, `python scripts/codex_ledger.py validate` returned exit 0.
