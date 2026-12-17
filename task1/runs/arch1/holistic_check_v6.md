In-house replay of the platform's Holistic Audit v6, 2026-12-17; prompt.txt 406ba5d80f77da98a2e42e89f713d193, target.zip b97dc832220fe6184b6ca8fcdc6b6f04, submission.md 59eb7081a8d89a2017e2163749d2cbc9; pair runs/run1.md (single response; Run 2 absent per v6 No output rule); the runs' files supplied: no

Note: `pipeline.json` does not record `prompt_rewritten: true` (`holistic.py` WARN); this audit reads `prompt.txt` as shipped. Run 1's deliverable files (`Vespera_2027_Risk_System_Exposure_Tiers.csv` and `Vespera_2027_Leverage_Mandate_Risk_System_Recommended_2.0x.xlsx`) were not saved locally in `run1_files/`, so Run 1 is graded on substance from its verbatim final response citing each CSV column and workbook cell value.

## verdict
failed

## score
2

## failed_checks
- too easy: Run 1 scored 0.60 (mean 0.60, at or above the 0.50 cutoff) after solving both Independent step 2 and Independent step 3 cleanly

## summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.60, Run 2 n/a, mean 0.60, failed (0.50 or above; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: failed

## figures_checked
- **Recommended 2027 gross exposure multiple:** mine `2.5x NAV` (`V(2.5x) = 707.75` vs runner-up `2.0x = 681.71`, `3.0x = 680.97`, `3.5x = 623.34`, `1.5x = 597.64` bps/yr; margins `+26.04` over `2.0x` and `+26.79` over `3.0x`), author `2.5x NAV` (`597.6 / 681.7 / 707.8 / 681.0 / 623.3`; margins `26.04` and `26.79`) -> **agree**
- **Step 1 historical mean annualized return:** mine `743.3566 bps/yr` (corporate-action total return across 420 sleeves x 8 quarters, exact match to `research_factor_benchmark.tsv` within `1.8e-15` bps), author `743.4 bps/yr` -> **agree**
- **Step 1 spread persistence `phi` (2-step Arellano-Bond GMM, 7 diffs):** mine `0.790213`, author `0.790` -> **agree**
- **Step 1 predictive carry slope `b_carry` (Amihud-Hurvich augmented panel):** mine `113.6604 bps/unit`, author `113.7 bps/unit` -> **agree**
- **Step 1 forward 2027 signal alpha yield `alpha_2027`:** mine `642.5437 bps/yr` per 1.0x gross (using `mean(phi^0..phi^3) = 0.7269` times `-1.22` spread deviation), author `642.5 bps/yr` -> **agree**
- **Step 2 ETF cascade parameter `rho` (SARAR/SAC exact-Jacobian MLE):** mine `0.51100` (`lambda = 0.53333`, `beta_q = 37.0968`, baseline spread intercept `4.0943`), author `0.511` (`lambda = 0.533`, `beta_q = 37.10`, intercept `4.09`) -> **agree**
- **Step 2 equilibrium execution impact coefficient `kappa_eq`:** mine `140.8696 bps/yr` at `1.0x^1.5` (equilibrium multiplier `2.0417x`, excluding `4.09` bps baseline spread and broker commissions), author `140.9 bps/yr` (`2.042x`) -> **agree**
- **Step 3 structural exposure-escalation sensitivity `theta` (CRE-Mundlak ordered logit with `zbar` and `vbar`, 25-node Gauss-Hermite):** mine `2.19680` (Chamberlain-Mundlak LR `128.260`), author `2.197` (`LR = 128.3`) -> **agree**
- **Step 3 expected 2027 margin-escalation charge at 3.5x `M_esc(3.5x)`:** mine `540.667 bps/yr`, author `540.7 bps/yr` -> **agree**
- **Step 3 expected 2027 margin-escalation charges across remaining tiers (`1.5x / 2.0x / 2.5x / 3.0x`):** mine `74.88 / 139.94 / 244.27 / 384.69 bps/yr`, author `74.9 / 139.9 / 244.3 / 384.7 bps/yr` -> **agree**
- **Author valid routes 1 to 6 in Alternatives box:** all six reproduce to the reported decimal: (1) AB 1-step + AH `b = 110.79, alpha = 644.31, V(2.5x) = 712.17` vs `110.8 / 644.3 / 712.2`; (2) Kiviet fixed-point LSDV `b = 117.50, alpha = 640.24, V(2.5x) = 701.99` vs `117.5 / 640.2 / 702.0`; (3) Roodman collapsed AB (2-lag `Z'Z`) `b = 120.81, alpha = 638.30, V(2.5x) = 697.14` vs `120.8 / 638.3 / 697.1`; (4) Kelejian-Prucha 3-hop GS2SLS & Huber GS2SLS `rho = 0.5109 / 0.5112, kappa = 140.83 / 140.80, V(2.5x) = 707.91` vs `0.511 / 140.8 / 707.9`; (5) BUC Conditional FE + correlated marginal anchor `theta = 2.1836, M_esc(3.5x) = 540.13, V(2.5x) = 706.90` vs `2.184 / 540.1 / 706.9`; (6) CRE Ordered Probit (`*1.702` logit scale, with `vbar`) `theta = 2.1340, M_esc(3.5x) = 544.61, V(2.5x) = 705.32` vs `2.134 / 544.6 / 705.3` -> **agree**
- **Author shortcut & wrong-approach claims:** Pooled OLS (`b = 168.73, alpha = 578.24` vs `168.7 / 578.2`), Within-Sleeve FE (`266.60 / 587.61` vs `266.6 / 587.6`), 5-fold CV RMSE ordering (`Pooled 287.6 < FE 298.8 < Structural 312.2` at seed 701, invariant across seeds 42 and 2027), Non-network OLS (`70.90` vs `70.9`), SEM (`62.77` vs `62.8`), 1-hop SLX (`109.16` vs `109.2`), SAR (`rho = 0.6216, kappa = 180.57` vs `0.622 / 180.6`), Pooled OLogit (`1.208 / 407.67` vs `1.208 / 407.7`), Plain RE (`1.643 / 450.80` vs `1.643 / 450.8`), Linear FE (`389.34` vs `389.3`), BUC `T=2` vs `T=3` shift (`1.10%` vs `1.10%`), Wrong Approach 1 (`V(3.5x) = 1022.21..1032.33` vs `V(2.5x) = 866.03..881.89`, recommends `3.5x`), and Kendall FE (`663.30` vs `663.3`) all agree. Minor non-deciding difference on Unconditional FE Ordered Logit MLE shortcut (Wrong Approach 2): exact BFGS yields `theta = 3.112`, `T=2` vs `T=3` shift `+26.55%`, anchored `M_esc(3.5x) = 655.14`, and Wrong Approach 2 `V(2.0x) = 618.59` vs `V(2.5x) = 576.33` (`2.0x`), compared with author's `3.181 / +41.34% / 662.2 / 619.1 vs 574.5 (2.0x)`; same severe Neyman-Scott inflation and `2.0x` flip, does not affect any deciding figure -> **agree (minor shortcut note)**

## alternatives_table
All 29 forks and strongest defensible rival combinations were executed in code on the shipped files.

- **F01. Step 1: AB 1-step GMM + AH** | source: box valid route | `b = 110.79, alpha = 644.31, V(2.5x) = 712.17` -> `2.5x` (margin `+25.90` over `3.0x`) | valid route: reaches author's answer inside band | n/a
- **F02. Step 1: Kiviet fixed-point LSDV + AH** | source: box valid route | `b = 117.50, alpha = 640.24, V(2.5x) = 701.99` -> `2.5x` (margin `+24.89` over `2.0x`) | valid route: reaches author's answer inside band | n/a
- **F03. Step 1: Roodman collapsed AB + AH (2-lag Z'Z & 7-diff 2-step)** | source: box valid route | `b = 120.81 / 115.87, alpha = 638.30 / 641.21, V(2.5x) = 697.14 / 704.42` -> `2.5x` (margin `+23.92` / `+25.37`) | valid route: reaches author's answer inside band | n/a
- **F04. Step 1: Direct 2-step AB-GMM on return equation (no AH)** | source: choice point / you | `b = 114.30, alpha = 642.16` -> `2.5x` (margin `+25.85`) | valid route: reaches author's answer inside band | n/a
- **F05. Step 1: Anderson-Hsiao direct IV on return equation (7 diffs)** | source: choice point / you | `b = 118.72, alpha = 639.50` -> `2.5x` (margin `+24.52`) | valid route: reaches author's answer inside band | n/a
- **F06. Step 1: Two-way FE (sleeve + quarter) inside AH** | source: choice point / run | `b = 113.64, alpha = 642.56` -> `2.5x` (margin `+26.05`; quarter FE `F = 0.88, p = 0.52`) | valid route: reaches author's answer inside band | n/a
- **F07. Step 1: Blundell-Bond levels IV for `phi` + AH** | source: choice point | `phi = 0.7952, b = 110.87, alpha = 644.26` -> `2.5x` (margin `+25.93`) | valid route: reaches author's answer inside band | n/a
- **F08. Step 1: Forward path `phi^1..phi^4` instead of `phi^0..phi^3` (with unbiased `b = 113.66`)** | source: run / choice point | `alpha = 663.69` (outside band), `V(2.5x) = 760.6` -> `2.5x` (margin `+16.21` over `3.0x`, call unchanged) | PINNED: Mandate Sec. 3 defines opening spread at sub-period 1, closing spread at sub-period 8, and horizon `2027-Q1 through 2027-Q4`; in data `x_open(t) == x_close(t-1)` identically (`max diff 0.0`) and `carry_spread_2026q4 == x_close(2026-Q4)`, forcing `2027-Q1` opening deviation to be `phi^0 * (-1.22)` (`phi^1..phi^4` forecasts `2027-Q2..2028-Q1`) | forced
- **F09. Step 1: Price return only (drop corporate actions)** | source: choice point | `mean = 705.69, b = 112.95, alpha = 605.51` -> `2.5x` (margin `+7.52`) | PINNED: Mandate Sec. 3 quotes "corporate-action adjusted total-return basis: sum the price return and corporate-action dividend/split adjustment across the eight sub-periods" | stated
- **F10. Step 1 (Run 1): Two-way within FE slope `266.24` + Anderson-Hsiao `phi = 0.8207` (`phi^1..phi^4`)** | source: run | `b = 266.24, alpha = 540.27` -> flips call to `2.0x` (`V(2.0x) = 486.30` vs `V(2.5x) = 464.86`) | PINNED: Mandate Sec. 3 requires "unbiased multi-quarter forecasts under shifting carry regimes"; standard panel predictive econometrics (Stambaugh 1999 / Hjalmarsson 2008) rules out FE OLS when `Corr(u,v) = -0.942` over `T = 8`, directly rejected by predetermined-lag orthogonality (`|t| = 7.89` vs `0.03` for AH; direct AB-GMM `114.3` rejects `266.2` at `|t| = 7.87`) | stated / forced
- **F11. Step 1: Pooled OLS (`168.73 / 578.24`) and Within-Sleeve FE (`266.60 / 587.61`)** | source: box wrong approach / notes | `alpha = 578.24 / 587.61` -> flips call to `2.0x` (alone) or `3.5x` (combined in Wrong Approach 1) | PINNED: Mandate Sec. 3 unbiasedness requirement + predetermined-lag orthogonality (`|t| = 2.82` Pooled, `7.89` FE, `25.65` FD vs `0.03` AH) | stated / forced
- **F12. Step 2: Kelejian-Prucha 3-hop GS2SLS** | source: box valid route | `rho = 0.5109, kappa = 140.83, V(2.5x) = 707.91` -> `2.5x` (margin `+26.08`) | valid route: reaches author's answer inside band | n/a
- **F13. Step 2: Huber-weighted 3-hop GS2SLS** | source: box valid route | `rho = 0.5112, kappa = 140.80` -> `2.5x` (margin `+26.12`) | valid route: reaches author's answer inside band | n/a
- **F14. Step 2: SARAR/SAC + Two-Way FE (equity + wave FE)** | source: choice point | `rho = 0.5054, kappa = 139.34` -> `2.5x` (margin `+24.88`; 2-way FE LR `p = 0.34`) | valid route: reaches author's answer inside band | n/a
- **F15. Step 2 (Run 1 primary): 2-way FE just-identified 2SLS (`Wy` instrumented by `Wq`)** | source: run | `rho = 0.4979, kappa = 137.07` -> `2.5x` (margin `+22.06` over `3.0x`) | valid route: consistent under `lambda > 0` because `Wq` is exogenous; reaches author's answer inside band | n/a
- **F16. Step 2 (Run 1 auxiliary IV): 2-way FE 2SLS (`Z = Wq, Wv`) & Pooled 2SLS (`Z = Wq, Wv`)** | source: run / choice point | `rho = 0.5087 / 0.5152, kappa = 140.01 / 141.88` -> `2.5x` (margin `+25.72`) | valid route: reaches author's answer inside band | n/a
- **F17. Step 2: Unweighted equity-wave aggregation + SARAR** | source: choice point | `rho = 0.5155, kappa = 141.99` -> `2.5x` (margin `+24.78`) | PINNED by Mandate Sec. 4 ("USD notional-weighted averages"), and still inside band with same `2.5x` call | stated
- **F18. Step 2: Include zero-participation baseline spread intercept (`4.09 bps`)** | source: notes / choice point | `kappa = 156.11` (outside band), `2.5x` (margin `+8.90`) | PINNED: Mandate Sec. 4 quotes "strictly the variable order-induced shortfall above zero participation (zero at zero order participation, excluding any constant zero-participation baseline spread component)" | stated
- **F19. Step 2: Add broker commissions (`+2.76 bps/yr`)** | source: choice point | `kappa = 143.63` -> `2.5x` (margin `+22.94`) | PINNED: Mandate Sec. 4 defines `kappa_eq` strictly from implementation shortfall (market impact, excluding broker commissions) | stated
- **F20. Step 2: Literal mid-2024 calendar OMS cutover (`trade_date < 2024-07-01`)** | source: run / choice point | `rho = 0.2667, kappa = 78.71` -> flips call to `3.5x` | PINNED (data-forced): `OMS_v2.4` runs through `2024-W18` (`2024-12-07`, max shortfall `0.0195` decimal) and `OMS_v3.1` starts `2025-W19` (`2025-01-14`, min `26.63` bps); calendar split leaves 3,120 rows at `~0.009 bps` (10,000x scale break). Minor PDF wording mismatch flagged as non-blocking must-fix | forced
- **F21. Step 2: Non-network OLS (`70.9`), SEM (`62.8`), 1-hop SLX (`109.2`), SAR (`lam=0`, `180.6`), Naive OLS on `Wy` (`194.7`)** | source: box wrong approach / notes / run | flips call to `3.5x`, `3.0x`, `2.0x`, or `1.5x` | PINNED: Mandate Sec. 4 requires "all rounds of peer cross-impact propagating through the row-normalized ETF overlap weights at baseline volatility and zero exogenous ETF flow shocks"; data checks reject OLS/SEM (`t(e, Wq) = 28.84 / 23.54`) and SAR/Naive OLS (residual Moran's I `t(e, We) = 19.34`, conflating `lambda = 0.533` with `rho`) | stated / forced
- **F22. Step 2: Reconstructing `W` from `etf_constituents` AUM co-holding instead of `pairwise_overlap`** | source: choice point | `rho = -0.0913, kappa = 64.22` -> flips call to `3.5x` | PINNED: Mandate Sec. 4 specifies "row-normalized ETF overlap weights" (`pairwise_overlap` row sums `1.000000`); `etf_constituents` matrix has `-0.001` correlation with `pairwise_overlap` and destroys likelihood (`NLL 9697.9` vs `8550.6`, `Delta LL = -1147.3`) | stated / forced
- **F23. Step 3 (Run 1 primary): CRE-Mundlak without `vbar`, posterior EB (`Q = 48`) & prior (`Q = 25`)** | source: run / choice point | `theta = 2.1977, M_esc(3.5x) = 542.99 / 544.09` -> `2.5x` (margin `+25.41` / `+25.23`) | valid route: reaches author's answer inside band | n/a
- **F24. Step 3: CRE-Mundlak with `vbar`, posterior EB, GH nodes `Q = 15..60`, and `+ Book_Registry` dummies** | source: choice point | `theta = 2.1937..2.1968, M_esc(3.5x) = 539.60..540.67` -> `2.5x` (margin `+26.04..+26.17`) | valid route: reaches author's answer inside band | n/a
- **F25. Step 3: BUC Conditional FE + correlated anchor & CRE Ordered Probit + `vbar`** | source: box valid route | `theta = 2.1836 / 2.1340, M_esc(3.5x) = 540.13 / 544.61` -> `2.5x` (margin `+26.17` / `+22.70`) | valid route: reaches author's answer inside band | n/a
- **F26. Step 3: Pooled OLogit (`407.7`), Plain RE (`450.8`), Linear FE (`389.3`), Unconditional FE MLE (`655.1 / 662.2`)** | source: box wrong approach / notes / run | flips call to `3.5x`, `3.0x`, or `2.0x` | PINNED: Mandate Sec. 5 requires ordered tier probabilities accounting for persistent book illiquidity; Chamberlain-Mundlak LR `= 128.3` (`p < 1e-27`) rejects Pooled/Plain RE; Linear FE fails ordered tail convexity; Unconditional FE suffers severe `T = 3` Neyman-Scott bias (`+26.55%` shift between `T=2` pairs and `T=3` vs `1.10%` for BUC) | stated / forced
- **F27. Strongest defensible rival combo 1 (Kiviet `640.2` + Run 1 2SLS `137.1` + Run 1 CRE-EB `543.0`)** | source: you / run | `V(2.5x) = 715.1` -> `2.5x` (margin `+23.34` over `3.0x`) | valid route: reaches author's answer inside every band | n/a
- **F28. Strongest defensible rival combo 2 (Roodman `638.3` + Unwt SARAR `142.0` + CRE Probit `544.6`)** | source: you | `V(2.5x) = 690.3` -> `2.5x` (margin `+19.32` over `2.0x`) | valid route: reaches author's answer inside every band | n/a
- **F29. Run 1 exact combination (Two-Way FE `540.3` + 2SLS `137.1` + CRE-EB `543.0`)** | source: run | `V(2.0x) = 486.30` vs `V(2.5x) = 464.86` -> `2.0x` | ruled out strictly by F10 (biased Two-Way FE predictive slope `266.24` on Step 1) | stated / forced

Alternatives box status: **filled (6 valid routes, 2 tempting wrong approaches)**; every listed valid route and wrong-approach pin verified in code, and no omitted defensible route changes the call or exits the rubric bands.

## prompt_instructions
- *"What gross exposure multiple should Vespera Quantitative Partners set for 2027 to maximize expected net economic surplus?"* -> Literal solver evaluates `V(L)` over the five discrete mandate tiers `{1.5x, 2.0x, 2.5x, 3.0x, 3.5x}` and selects the unique maximum (`2.5x NAV`). Author matches literally.
- *"The portfolio risk system needs a CSV with the 2027 forward signal alpha yield, equilibrium execution impact cost, and expected margin escalation charges plus their underlying parameters across the candidate exposure tiers."* -> Literal solver outputs a machine-readable CSV containing `alpha_2027`, `kappa_eq`, `M_esc(L)`, `V(L)`, financing drag, and underlying parameters (`b_carry`, `rho`, `theta`, `M_esc(3.5x)`) across all five tiers. Author matches literally.
- *"Back up every figure in a spreadsheet opening on the recommended 2027 multiple."* -> Literal solver delivers an Excel workbook opening directly on `2.5x NAV` with supporting schedules for each stream. Author matches literally.

## margin
Deciding surplus margin `V(2.5x) - V(runner-up)`: primary `+26.04 bps/yr` over `2.0x` (`+26.79` over `3.0x`); threshold `0.0 bps/yr`; range across all single-step and combined defensible variants `[+19.32, +26.17] bps/yr` (spread `6.85 bps/yr`, minimum margin `2.82x` spread) -> **clear**

## reproducibility
**seed stated** (all deciding estimators: 2-step AB GMM, Amihud-Hurvich OLS, SARAR exact-Jacobian MLE, and 25-node Gauss-Hermite CRE-Mundlak ordered logit are strictly deterministic with zero randomness; the diagnostic 5-fold CV RMSE comparison states `split seed 701` and its ranking `Pooled < FE < Structural` holds across seeds `701`, `42`, and `2027`).

## result_map
- **R1:** Forward 2027 signal alpha yield (`b_carry = 113.7 bps/unit`, `alpha_2027 = 642.5 bps/yr`) from `sleeve_carry_returns_2022_2026.csv`, `research_factor_benchmark.tsv`, and `signal_universe_2027.json` | author label: `Independent step 1` | hard: **yes** | depends_on: `none` | share of weight: **25%**
- **R2:** Equilibrium ETF co-holding execution impact cost (`rho = 0.511`, `kappa_eq = 140.9 bps/yr`) from `execution_parent_orders_2023_2026.csv`, `broker_fee_schedule.tsv`, and `etf_coholding_network.sqlite` | author label: `Independent step 2` | hard: **yes** | depends_on: `none` | share of weight: **25%**
- **R3:** Expected 2027 prime-brokerage margin-escalation charge (`theta = 2.197`, `M_esc(3.5x) = 540.7 bps/yr`, tier schedule `74.9 / 139.9 / 244.3 / 384.7 / 540.7 bps/yr`) from `pb_margin_stress_history.xlsx`, `pb_haircut_tariff_2027.json`, and `collateral_reconciliation_log.txt` | author label: `Independent step 3` | hard: **yes** | depends_on: `none` | share of weight: **25%**

Pair test:
- **(R1, R2):** Disjoint tables and econometric problems (short-panel Stambaugh predictive regression vs simultaneous spatial network cascades); Run 1 literally passed R2 (`2SLS`) while failing R1 (`Two-Way FE`).
- **(R1, R3):** Disjoint tables and econometric problems (dynamic carry-return panel vs `T = 3` correlated random-effects ordered logit); Run 1 literally passed R3 (`Mundlak CRE`) while failing R1.
- **(R2, R3):** Disjoint tables and econometric problems (spatial network SARAR/2SLS vs nonlinear correlated random-effects ordered logit); a solver using non-network OLS or SAR (`lam=0`) on R2 can still fit Mundlak CRE ordered logit on R3, and vice versa.

Independent steps: **3 independent steps (3 hard)**, all feeding **one main recommendation** (`2.5x NAV` maximizing `V(L)`).
One-insight sentence: *"Correct for Stambaugh/Nickell short-panel predictive endogeneity in the carry-return regression (`Corr(u,v) = -0.94`, `T = 8`) via Amihud-Hurvich augmentation or dynamic-panel IV instead of Within-Sleeve or Two-Way FE."* -> Share behind this step alone is **25%** (plus `15%` Rec only if R2 and R3 are also solved independently); R2 (`25%`) and R3 (`25%`) remain full independent modeling chains.

## insight_type
**none** (no planted defect, rule application, shallow hidden factor, data semantics catch, or replay decides the call; all three streams are genuine multi-record econometric estimations on realistic noisy data, though Run 1 cracked two of the three).

## fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.00% (`alpha_2027` +/-3.00%, `rho` -3.01%/+3.00%, `M_esc(3.5x)` -3.01%/+3.54%) |
| Linked bands agree by arithmetic | yes |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

## run_scores
- **Run 1:** `0.60` (`60 / 100`: passed Items 4, 5, 6, 7, 8 + 10 assumed IF points; failed Items 1, 2, 3).
- **Run 2:** `n/a` (No output: single-response mode).
- **Mean:** `0.60` (usable runs: `1`; **gate rests on one run (thin evidence)**; fails the `< 0.50` bar).
- **Instruction-following points assumed:** `10 / 10`.
- **Shape (C3):** weight Run 1 failed to earn = `40` (`Rec 15 + R1 25`); weight Run 1 earned = `60` (`R2 25 + R3 25 + IF 10`); highest run score = `0.60`; Run 1 failed only one independent step (`R1`) and the resulting recommendation (`Rec`).
- **Criteria graded from files:** `none` (`run1_files/` was not supplied locally, so all content criteria were graded on substance from Run 1's verbatim final response citing its delivered CSV columns and workbook cells).
- **First-break label (Run 1):** **`method_shortcut`** | evidence: Run 1 corrected Nickell bias on spread persistence (`Anderson-Hsiao 2SLS rho = 0.8207`) but then fitted plain Two-Way Within FE OLS for the predictive carry-return slope (`beta = 266.244`, `alpha_2027 = 540.269`, flipping the call to `2.0x`), missing Stambaugh/Nickell short-panel predictive slope endogeneity (`Corr(u,v) = -0.942`); meanwhile Run 1 solved Step 2 via 2SLS (`gamma = 0.4979, kappa_eq = 137.07`) and Step 3 via 48-node Mundlak CRE ordered logit (`theta = 2.1977, M_esc(3.5x) = 542.99`) | noticed deciding issue: **no** (on Step 1; **yes** on Steps 2 and 3).

## lost_points
**Run 1:**
- **Item 1 (15 pts, Rec):** Recommended `2.0x NAV` (`V(2.0x) = 486.302920` vs `V(2.5x) = 464.855706` bps/yr) instead of `2.5x NAV` (quoted in Run 1 Recommendation and Final answers, citing CSV `recommended_gross_exposure_multiple_x = 2.000000` and workbook `00 Recommendation` / `01 Decision tiers` F16).
- **Item 2 (12 pts, R1):** Reported predictive valuation-carry slope `266.244092 bps/unit` (from biased Two-Way Within FE OLS; outside `[99.2, 127.3]`; cited at `02 Alpha model` B15 and CSV `predictive_carry_return_slope_bps_per_yr_per_spread_unit`).
- **Item 3 (13 pts, R1):** Reported forward 2027 annualized signal alpha yield `540.269103 bps/yr` per 1.0x gross (outside `[623.3, 661.8]`, driven by the biased `266.244` slope; all sensitivities in Run 1 remained in `476.5..563.0`; cited at `02 Alpha model` D38 and CSV `forward_signal_alpha_yield_2027_bps_per_yr_at_1x_gross`).

**Run 2:** `n/a` (No output).

## must_fix
1. **(blocking)** Harden or replace at least one of **Independent step 2** (ETF co-holding execution impact) or **Independent step 3** (prime-brokerage margin escalation), ideally both, so a frontier solver misses at least two genuinely independent hard steps and scores strictly below `0.50`:
   - In Step 2, exogenous peer participation `Wq` is observed directly in the same panel and acts as a strong 2SLS instrument (`first-stage F = 7,814`) that consistently recovers `rho = 0.498` and `kappa_eq = 137.1 bps/yr` without needing to model the spatial error shock `lambda`. Replace or harden Step 2 so simple `Wq` 2SLS cannot identify the structural target cleanly.
   - In Step 3, textbook Chamberlain-Mundlak CRE ordered logit (`zbar_i` + Gauss-Hermite quadrature) is readily triggered by cross-episode exposure correlation (`0.47`) and AIC/LOO-CV model selection, allowing Run 1 to recover `theta = 2.198` and `M_esc(3.5x) = 543.0 bps/yr`. Replace or harden Step 3 with a structural failure mode above standard Mundlak CRE (or replace with a new independent hard stream).
2. **(required, not blocking)** Update `vespera_2027_leverage_mandate.pdf` Section 4 wording from "prior to the mid-2024 OMS v3.1 release" to "prior to the OMS v3.1 release" (or "prior to the 2025 OMS v3.1 release") so the mandate text matches the actual cutover between `OMS_v2.4` (`2024-W18`, `2024-12-07`) and `OMS_v3.1` (`2025-W19`, `2025-01-14`) in `execution_parent_orders_2023_2026.csv`.
3. **(required, not blocking)** Widen the stated `alpha_2027` band in `submission.md` from `635.1 to 651.4 bps/yr` (`+/-1.3%`) to at least `+/-3%` (`623.3 to 661.8 bps/yr`), which still excludes every wrong method (`540.3, 578.2, 587.6, 663.3`) and matches the arithmetic span implied by the stated `b_carry` band (`99.2 to 127.3` -> `630.4 to 655.4 bps/yr`).
4. **(required, not blocking)** Reconcile the non-deciding Unconditional FE Ordered Logit shortcut figures in `submission.md` (Step 3 item 2 and Wrong Approach 2: exact BFGS ordered FE yields `theta = 3.112`, `T=2` vs `T=3` shift `+26.55%`, anchored `M_esc(3.5x) = 655.1 bps/yr`, `V(2.0x) = 618.6` vs `V(2.5x) = 576.3`, vs stated `3.181 / +41.34% / 662.2 / 619.1 vs 574.5`), and confirm `prompt.txt` matches the uploaded prompt (`pipeline.json` flags `prompt_rewritten: false`).

## improve
1. Clarify in `vespera_2027_leverage_mandate.pdf` Section 3 that `2027-Q1` opens at the December 31, 2026 carry-spread deviation (lag 0, so the four-quarter average persistence path covers lags `0, 1, 2, 3`), removing the `phi^1..phi^4` off-by-one reading that Run 1 adopted alongside its biased slope.
2. Reconcile `etf_constituents` with `pairwise_overlap` in `etf_coholding_network.sqlite` (currently `pairwise_overlap` is an exact 6-regular graph with `-0.001` correlation against AUM-weighted `etf_constituents` co-holding) for greater data authenticity.
3. Verify full `2^3` anti-cancellation after hardening Steps 2 and 3 (currently the `(S1=X, S2=G, S3=X)` Plain-RE cell partially cancels back onto `2.5x` at `V = 573.2`).

## reasoning
Step 0, Part A, Part B, and Part D.1-D.3 all pass cleanly: every primary figure, all six valid routes, and the core shortcut claims reproduce from `inputs/target/`, all 29 forks and strongest rival combinations confirm `2.5x NAV` is strictly pinned with a clear `+19.32` to `+26.17 bps/yr` surplus margin, and the three streams (`R1`, `R2`, `R3`) are genuinely independent hard econometric steps with balanced `25 / 25 / 25` rubric weight and no single-insight collapse. However, Part C fails the difficulty gate: although Run 1 missed `R1` (`Two-Way FE` predictive slope `266.24` instead of `113.7`) and therefore missed the `2.5x` recommendation, Run 1 cracked both `R2` (using consistent 2SLS with exogenous `Wq` instrumenting `Wy`, hitting `rho = 0.498` and `kappa_eq = 137.1`) and `R3` (fitting 48-node Gauss-Hermite Mundlak CRE ordered logit, hitting `theta = 2.198` and `M_esc(3.5x) = 543.0`). Scoring `0.60` across the single usable run (`>= 0.50`) fails the audit with score `2`.

## feedback
Your answer builds a clean, reproducible three-stream valuation across the carry-return panel, ETF co-holding network, and prime-brokerage margin stress episodes, and every core figure and defensible econometric route holds the 2.5x NAV call by at least 19.3 bps/yr. However, the task failed the difficulty gate because the usable solver response scored 0.60, above the 0.50 cutoff. While Run 1 missed your carry-alpha step (fitting a biased two-way fixed-effects slope of 266.2 bps/unit and 540.3 bps/yr alpha yield instead of 113.7 bps/unit and 642.5 bps/yr, flipping its call to 2.0x), it solved both remaining independent steps cleanly. On execution impact, it instrumented peer shortfall with peer participation via two-stage least squares to get rho = 0.498 and kappa_eq = 137.1 bps/yr. On margin escalation, it fitted a 48-node Mundlak correlated random-effects ordered logit to get theta = 2.198 and 543.0 bps/yr at 3.5x. To fix this, harden or replace at least one of the execution-impact or margin-escalation streams so standard two-stage least squares and textbook Mundlak ordered logit no longer solve them, sync the OMS v3.1 cutover wording in the mandate PDF to 2025-W19, and widen your stated alpha band to at least plus or minus 3%. For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends setting 2027 gross exposure to 2.5x NAV and rejects 1.5x, 2.0x, 3.0x, and 3.5x | 15 | Rec | Fail | n/a |
| 2 | Reports predictive valuation-carry slope b_carry between 99.2 and 127.3 bps/unit | 12 | 1 | Fail | n/a |
| 3 | Reports 2027 forward annualized signal alpha yield alpha_2027 between 623.3 and 661.8 bps/yr per 1.0x gross | 13 | 1 | Fail | n/a |
| 4 | Reports ETF co-holding peer cross-impact parameter rho between 0.4956 and 0.5263 | 12 | 2 | Pass | n/a |
| 5 | Reports annualized equilibrium execution impact coefficient kappa_eq between 136.5 and 145.5 bps/yr at 1.0x gross | 13 | 2 | Pass | n/a |
| 6 | Reports structural margin-escalation exposure sensitivity theta between 2.112 and 2.263 log-odds per unit | 11 | 3 | Pass | n/a |
| 7 | Reports expected 2027 annual margin-escalation charge at 3.5x gross exposure between 524.4 and 559.8 bps/yr | 9 | 3 | Pass | n/a |
| 8 | Reports at least 3 of 4 remaining margin-escalation tier charges inside band (1.5x: 71.3-77.1; 2.0x: 135.7-144.1; 2.5x: 236.9-251.6; 3.0x: 373.1-396.2 bps/yr) | 5 | 3 | Pass | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.60 | n/a |

Stumped Run 1 (only usable run): items 1, 2, 3 (Rec, step 1).
Run 1 got right: items 4, 5, 6, 7, 8 and IF (steps 2 and 3).
Steps no run missed: step 2 (ETF co-holding execution impact) and step 3 (prime-brokerage margin escalation), so neither step is doing any stumping yet.

Routes: blocking difficulty failure on Steps 2 and 3 -> `stump-architect` (harden or replace Step 2 and/or Step 3 above the 2SLS and Mundlak-CRE crack line, then rebuild and re-run); mandate PDF OMS v3.1 cutover wording -> `/fix-determinism` (sync wording to 2025-W19 during rebuild); `alpha_2027` band width and UFE shortcut figure reconciliation -> `submission-writeup`.
