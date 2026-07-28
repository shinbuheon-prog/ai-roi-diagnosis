# PR #192 REFUTE result

- PR: #192, branch `fix/market-proxy-sweep-scope`, head `5287daf6e899df232af09ca63f2b2f7c2bef4aa1`
- Method: PR diff review, fresh temporary clone, five staged-file cases, guard execution, three-document section review, arithmetic reproduction, publisher-page source comparison, and public/submission product-name grep
- Final verdict: **FAIL**

## 주장

1. `confidential_sweep.py` now reads Korean/Japanese staged filenames with `core.quotepath=false`, and `SCOPE` should block submission/public files while allowing internal files.
2. `roi_honesty_guard.py` and `roi_contract_check.py` should not have the same quoted-path skip defect.
3. The proxy is `15.11 / 723.4 = about 2.1%`; applying it to KRW 13.7T gives about KRW 286.2B, rounded to KRW 290B.
4. The lower representative TAM should coexist consistently with SOM and user-count statements.
5. New JP prose should be native and accurately label evidence.
6. Product-name residue should be zero in submission/public scope.

## 반증

1. **The parser implementation works, but the shipped gate does not.** In a temporary clone with an injected policy file, direct staged tests produced: Korean safe submission=exit 0; Korean submission with `AI-Starter`=exit 1; internal strategy file with the same product=exit 0; Korean submission with a global confidential marker=exit 1; public deploy file with the product=exit 1. The staged filenames were printed in Korean, proving the quotepath fix works. However, a fresh clone has no `confidential_patterns.local.txt` because `.gitignore` excludes it; the scanner prints ?pattern file missing? and returns exit 0. Thus collaborators/CI receive the parser but not the three product rules. This is a release-blocking policy-distribution hole.
2. **The other guards do not share this bug.** `roi_honesty_guard.py` traverses `Path.rglob()` over the filesystem and does not consume `git diff --name-only`; `roi_contract_check.py` reads fixed `Path` targets. Therefore git quotepath cannot skip Korean names in either. Direct runs returned honesty exit 0 and contract exit 0. Their narrower/fixed scopes are separate coverage limitations, not this defect.
3. **Arithmetic passes; evidence labeling does not fully pass.** `15.11/723.4 = 0.0208874758 = 2.0887%`. Exact application gives KRW 13.7T x 2.0887% = KRW 286.158B = 2,861.6 eok; using rounded 2.1% gives 2,877 eok; both reasonably round to about 2,900 eok. The 2-3% range reproduces 2,740-4,110 eok. Gartner's 2024-11-19 release states a **2025 forecast** of $723.4B: https://www.gartner.com/en/newsroom/press-releases/2024-11-19-gartner-forecasts-worldwide-public-cloud-end-user-spending-to-total-723-billion-dollars-in-2025 . Fortune Business Insights' page states a 2025 Cloud FinOps market value of $15.11B: https://www.fortunebusinessinsights.com/cloud-finops-market-112227 . But that same page's Key Findings currently says ?USD 15.11 million,? contradicting its overview's ?billion.? The denominator is a forecast and the numerator is a private market-research estimate, not measured actuals. Calling their ratio `?? ??`, `?????`, or `???` is too strong.
4. **The lower baseline was not propagated through the section.** In all three live documents, the representative row says 2.1%/about 2,900 eok and demotes 20%/2.7T and full adoption/3.3T as excessive upper cases. Yet the earlier scenario table still labels 20%/2.74T as `base`, nearby prose says the base midpoint is the representative value, and the final caveat says TAM depends entirely on the unsupported 20% assumption. These statements directly contradict the new representative method. SOM's dimensional formula and the user counts (146k, 14k, 280; 140-420) remain internally valid because they are separate tracks, but the TAM narrative is not coherent.
5. **JP has blocking evidence-language problems.** The grammar is broadly readable, but `???????????????`, `?????`, and `????????` misdescribe forecast/estimate inputs as actual results. `????????????` is also misleading because applying a global FinOps-market/spend ratio to Korea is itself an assumption, which the next caveat admits. Prefer `????????????` and `???20%???????`.
6. **Product-name current-state grep passes but enforcement does not.** Case-insensitive grep for `AI-?Starter|AI Starter|AI??????|AI?????` across `cac2/submission`, `deploy_pages`, and appendix index files returned zero. The public JP sales sheet was removed and the appendix no longer links/bundles it. This is a current-tree pass, but item 1 means future regressions are not prevented in fresh clones.

## 판정

**FAIL.** The quotepath and SCOPE code behaves correctly when a policy file is manually supplied, the arithmetic is reproducible, the other two guards do not share the bug, and current public/submission product residue is zero. Nevertheless, the product policy is gitignored and absent in fresh checkout, the old 20% baseline contradicts the new representative TAM in all three documents, and the JP/KR wording incorrectly promotes forecast/private-estimate inputs to ?measured/actual? evidence. No ledger close was performed.

## 변경

- Created `_results/codex_pr192_results.md`.
- Did not modify submissions, scripts, or `codex_tasks/pending.json` because this was a REFUTE review and the verdict is FAIL.
- Required pre-close command `python scripts/codex_ledger.py validate` returned exit 0 before result creation.
- Minimum corrections: (1) version a non-secret scoped product-policy file and load it alongside the gitignored customer-secret file; fail closed or clearly warn when required public policy is missing, (2) relabel old 10/20/30% rows as upper sensitivities and remove the stale ?TAM entirely depends on 20%? text in KR master/KR submission/JP submission, (3) replace measured/actual labels with private-estimate proxy labels and disclose the Fortune page's unit inconsistency or choose a more stable source.
