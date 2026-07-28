검증 대상 커밋: 6e4aea6f5d262bfb2d6736011444daab473d7e40

# PR #192 v2 REFUTE result

- Branch: `fix/market-proxy-sweep-scope`
- Final verdict: **PASS**
- Scope: versioned masking policy, local-policy removal test, three live market-size files, proxy wording, and Fortune unit-conflict disclosure

## 주장

1. `masking_patterns.txt` is tracked and must block a product name even when the gitignored local confidential-pattern file is unavailable.
2. The three live documents must contain no stale `base | 20%`, `???? ??`, or `??????` wording; 20% must remain only as a non-representative upper scenario beside the KRW 290B representative estimate.
3. `?? ??` and `????????` must be absent.
4. The Fortune source conflict ($15.11B in body versus $15.11M in summary) must be disclosed in KR and JP.

## 반증

1. **Versioned policy and fail-closed behavior pass.** `git ls-files -- masking_patterns.txt` returned the tracked file, while `confidential_patterns.local.txt` remained gitignored. In a clean temporary clone at the target commit, the local file was created and renamed away; a Korean submission file was then injected with `AI-Starter` and staged. `scripts/confidential_sweep.py` listed the Korean filename, matched `[AI-?Starter]`, and returned exit 1. This proves the public policy works without the local customer-secret policy. The temporary clone was removed.
2. **Stale baseline residue is zero.** Commit-object grep across KR master, KR submission, and JP submission found zero instances of `base | 20%`, `???? ??`, and `??????`. The 20% row is now labeled `??-?` / `????`, under an explicit upper-scenario heading that says it is reference-only and not the representative value. All three representative rows remain about KRW 290B at 2.1%, so no baseline contradiction remains.
3. **SOM and user-count logic remains compatible.** The user track remains 146k potential users, 14k Phase-1 SAM, and 280 base PoCs (140-420 range). SOM remains `SAM companies x reach x conversion x per-case price`; it does not multiply by TAM and therefore is not invalidated by lowering the TAM representative estimate.
4. **Overstated proxy labels are gone.** Exact grep for `?? ??` and `????????` returned zero. The tables now call the numerator a private-research estimate and the denominator a forecast, explicitly saying they are not measured values. `?? ?? ?? ??` / the JP equivalent is materially more honest.
5. **Fortune unit conflict is disclosed in all three files.** KR master and KR submission each state that the source body says `$15.11B` while its summary box says `$15.11M`; JP states `??? $15.11B???box ? $15.11M`. Each explains why the body value was selected and says the inconsistency was known at adoption. The global-to-Korea application and category-scope mismatch remain labeled as assumptions/limitations.
6. **Non-blocking wording note.** KR still says the cost-management market ?actually occupies? a share of cloud spend in one introductory sentence, but the immediately adjacent table expressly classifies both inputs as estimate/forecast and not measured. This does not recreate either prohibited label or overturn the caveat hierarchy.

## 판정

**PASS.** All four previous FAIL findings are addressed at commit `6e4aea6f5d262bfb2d6736011444daab473d7e40`. The masking policy is versioned and directly blocks Korean submission content without the local file; stale 20% baseline/dependency language is gone; upper scenarios are consistent with the KRW 290B representative estimate; measured/actual proxy labels are removed; and the Fortune B/M unit conflict is disclosed in KR and JP.

## 변경

- Created `_results/codex_pr192_v2_results.md`.
- Updated `codex_tasks/pending.json` task `2026-07-28_market_size` to this result and an `accepted` decision.
- Before the accepted/closed ledger update, `python scripts/codex_ledger.py validate` returned exit 0.
- Preserved the pre-existing user modification in the KR submission file; all content checks used commit `6e4aea6f5d262bfb2d6736011444daab473d7e40` rather than the dirty worktree.
