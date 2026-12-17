# Determinism Check Report (Pass 2): `task1`

In-house replay of the platform's Holistic Audit v6 in `determinism` mode (Step 0, Part A, Part B, plus Gates A to E), 2026-12-16.

- **Manifest MD5s (`manifest.json`)**:
  - `prompt.txt`: `406ba5d80f77da98a2e42e89f713d193`
  - `target.zip`: `b97dc832220fe6184b6ca8fcdc6b6f04`
  - `submission.md`: `59eb7081a8d89a2017e2163749d2cbc9`
  - `input_files`: `12` (`prompt_rewritten: false`)

---

## Verdict and Disposition

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **Fix**: `none` (zero prompt, input-pack, or answer-block changes required; Section 4 of `vespera_2027_leverage_mandate.pdf` cleanly closes the Pass 1 zero-participation intercept fork)

---

## Audit Summary Lines

- **Step 0 (Pre-flight)**: PASS. Written answer blocks are complete with concrete computed figures across Final Recommendation, Supplementary Questions, Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (6 valid routes, 2 tempting wrong approaches). All 12 shipped files belong to Vespera Quantitative Partners' 2027 gross exposure mandate.
- **correctness**: `correct`
- **figures_checked**: 35 figures independently derived from `inputs/target/` before comparing (main call, 5-tier surplus curve and margins, 6 primary structural parameters and bands, 5-tier `M_esc(L)` schedule, all 6 valid routes, both tempting wrong approaches, and all Step-by-Step hurried/diagnostic benchmarks).
- **mismatches**: `0` (every graded figure, tier surplus, valid route, and wrong-approach payoff reproduces to the reported decimal precision).
- **decision_reproduces**: `yes` (`2.5x NAV`, `V(2.5x) = 707.7515 -> 707.8 bps/yr`, beating runner-up `2.0x` at `681.7111 -> 681.7 bps/yr` by `26.04 bps/yr` and `3.0x` at `680.9652 -> 681.0 bps/yr` by `26.79 bps/yr`).
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 of 20 forks run in code produce an unpinned disagreement; all 11 defensible structural-estimator and implementation variants stay inside every stated rubric band and select `2.5x`).
- **giveaways**: `none` (no shipped file states the recommendation, golden outputs, deliverable copies, or solution scripts).
- **Rule 8 (Zero template closeout)**: PASS. Zero occurrences of `F1`/`F2`/`F3`, "closed-archive", "drop-one lattice", "Cartesian method grid", "0/N flips", or em/en dashes in `submission.md`.

---

## Part A: Independent Derivation vs. Author's Answer

All figures below were derived independently in `work/` with `python3 -I` directly from the unzipped input files before comparing against `submission.md`.

| Deciding Figure | Independent Derivation | Author Value | Stated Band | Agreement |
|---|---|---|---|---|
| Recommended 2027 gross multiple `L*` | `2.5x NAV` | `2.5x NAV` | Discrete `{1.5x..3.5x}` | Exact |
| Expected 2027 surplus `V(1.5x / 2.0x / 2.5x / 3.0x / 3.5x)` | `597.64 / 681.71 / 707.75 / 680.97 / 623.34` | `597.6 / 681.7 / 707.8 / 681.0 / 623.3` | N/A (Combine) | Exact |
| Surplus margins (`2.5x vs 2.0x`, `2.5x vs 3.0x`) | `26.0404`, `26.7863 bps/yr` | `26.04`, `26.79 bps/yr` | N/A | Exact |
| Step 1 historical mean annualized total return | `743.3566 bps/yr` | `743.4 bps/yr` | Exact identity | Exact |
| Step 1 spread persistence `phi` (AB 2-step, `X_0..X_8`) | `0.790213` | `0.790` | Supporting | Exact |
| Step 1 predictive carry slope `b_carry` | `113.6604 bps/unit` | `113.7 bps/unit` | `99.2 to 127.3` | Exact |
| Step 1 forward signal alpha yield `alpha_2027` | `642.5437 bps/yr` | `642.5 bps/yr` | `635.1 to 651.4` | Exact |
| Step 2 ETF co-holding cascade `rho` (SARAR MLE) | `0.511002` | `0.511` | `0.4956 to 0.5243` | Exact |
| Step 2 shared passive-ETF flow disturbance `lambda` | `0.533334` | `0.533` | Supporting | Exact |
| Step 2 own-order slope `beta_q`, baseline intercept `c` | `37.0968 bps/unit`, `4.0943 bps` | `37.10 bps/unit`, `4.09 bps` | Supporting | Exact |
| Step 2 equilibrium execution impact `kappa_eq` (excl. `c`) | `140.8696 bps/yr` (`2.0417x` direct) | `140.9 bps/yr` (`2.042x`) | `136.7 to 144.9` | Exact |
| Step 3 margin-escalation sensitivity `theta` (CRE 25-node GH) | `2.196801` | `2.197` | `2.112 to 2.245` | Exact |
| Step 3 Chamberlain-Mundlak LR vs. Plain RE | `128.2605` | `128.3` | Diagnostic | Exact |
| Step 3 `M_esc(L)` (`1.5x / 2.0x / 2.5x / 3.0x / 3.5x`) | `74.88 / 139.94 / 244.27 / 384.69 / 540.67` | `74.9 / 139.9 / 244.3 / 384.7 / 540.7` | `525.2 to 559.8` (`3.5x`) | Exact |

### Verification of Valid Routes, Wrong Approaches, Hurried Benchmarks, and Seeds

- **Valid Routes (all 6 reproduced in code, all inside bands, all select `2.5x`)**:
  1. AB 1-step GMM + AH: `b_carry = 110.79 -> 110.8`, `alpha_2027 = 644.31 -> 644.3`, `V(2.5x) = 712.16 -> 712.2`, call `2.5x` (exact match).
  2. Kiviet fixed-point bias-corrected LSDV (`T=8`): `b_carry = 117.50 -> 117.5`, `alpha_2027 = 640.24 -> 640.2`, `V(2.5x) = 701.99 -> 702.0`, call `2.5x` (exact match).
  3. Roodman collapsed AB GMM + AH (`max_lag=2`, 1-step `I`): `b_carry = 120.81 -> 120.8`, `alpha_2027 = 638.30 -> 638.3`, `V(2.5x) = 697.14 -> 697.1`, call `2.5x` (exact match; all other collapsed lag caps `2..7` in 1-step and 2-step yield `b = 105.4 to 126.1` and `alpha = 635.3 to 647.7`, every one inside both bands and selecting `2.5x`).
  4. Kelejian-Prucha 3-hop GS2SLS (`rho = 0.5109 -> 0.511`, `kappa_eq = 140.83 -> 140.8`, `V(2.5x) = 707.91 -> 707.9`) and 3-hop Huber GS2SLS (`rho = 0.5112`, `kappa_eq = 140.80`, `V(2.5x) = 708.0`), call `2.5x` (exact match).
  5. BUC Conditional FE Ordered Logit with correlated marginal anchor: `theta = 2.1836 -> 2.184`, `M_esc(3.5x) = 540.13 -> 540.1`, `V(2.5x) = 706.90 -> 706.9`, call `2.5x` (exact match; T=2 vs. T=3 shift `1.10%`).
  6. CRE Ordered Probit (logit-scaled sensitivity `1.2538 * 1.702 = 2.134`): `M_esc(3.5x) = 544.61 -> 544.6`, `V(2.5x) = 705.32 -> 705.3`, call `2.5x` (exact match).
- **Tempting Wrong Approaches and Step-by-Step hurried benchmarks (all reproduced)**:
  - Step 1 hurried: Pooled OLS (`b = 168.73`, `alpha = 578.24`), Within-Sleeve FE (`b = 266.60`, `alpha = 587.61`), FD OLS (`b = 609.58`), Kendall-adjusted FE (`b = 90.24`, `alpha = 663.32` at persistence factor `0.7270`).
  - Step 2 hurried: OLS (`kappa = 70.90`), Pure SEM (`kappa = 62.77`), Concentrated SAR-MLE (`rho = 0.6216`, `kappa = 180.57`), 1-hop SLX (`kappa = 109.16`). Residual spillover + Moran's I diagnostics reject OLS (`|t| = 46.0`), SEM (`25.8`), and SAR-MLE (`19.3 to 20.9`) while SARAR passes (`0.1 to 0.5`).
  - Step 3 hurried: Pooled Ordered Logit (`theta = 1.2082`, `M_esc(3.5x) = 407.67`), Plain RE Ordered Logit (`theta = 1.6427`, `M_esc(3.5x) = 450.80`), Linear FE on tier charges (`M_esc(3.5x) = 389.34`), Unconditional FE Ordered Logit MLE on within-varying books (`theta_T3 = 3.1809`, T=2 vs. T=3 shift `41.35%`, CRE-anchored `M_esc(3.5x) = 662.20`).
  - Wrong Approach 1 (`Within-Sleeve FE + OLS/SEM + Pooled/RE OLogit`): `V(3.5x) = 1022.2` to `1032.3` vs. `V(2.5x) = 866.0` to `881.9`, call `3.5x` (exact match). Refuted by predetermined-lag orthogonality failure, peer-order spillover / Moran's I (`|t| = 25.8 to 46.0`), and Chamberlain-Mundlak LR (`128.3`).
  - Wrong Approach 2 (`Kendall FE 663.3 + SAR-MLE 180.6 + UFE_CRE 662.2`): `V(2.0x) = 619.0 to 619.1` vs. `V(2.5x) = 574.5`, call `2.0x` (exact match). Refuted by SAR-MLE residual spatial autocorrelation (`|t| ~ 20`) and UFE small-panel Neyman-Scott instability (`+41.35%` shift vs. `1.10%` for BUC).
- **Randomness and Seed Stability**: All three structural estimators are deterministic. The only seeded procedure is the diagnostic 5-fold CV RMSE comparison in Step 1 (`seed = 701`, stated in `submission.md`). Across seeds `701`, `42`, `101`, `999`, and `2027`, the CV RMSE ordering is invariant (`Pooled OLS 287.4 to 287.8 < Within-Sleeve FE 294.9 to 299.4 < Structural AH 309.7 to 312.2`) and affects no graded figure or call.

---

## Part B: Fork List (20 Forks Run in Code) and Strongest Rivals

### Fork List

| # | Choice Point / Fork | Source | Computed Figure(s) | Leaves Band? | Call (`L*`) | Pin / Resolution | Class |
|---|---|---|---|---|---|---|---|
| 1 | Include zero-participation baseline spread intercept (`c = 4.094 bps`) in `kappa_eq` | Pass 1 / Choice point | `kappa_eq = 156.11 bps/yr` | Yes (`kappa_eq`) | `2.5x` (margin `8.91` vs `2.0x`) | **PINNED (Stated)**: `vespera_2027_leverage_mandate.pdf` Sec. 4 defines `kappa_eq` as "strictly the variable order-induced shortfall above zero participation (zero at zero order participation, excluding any constant zero-participation baseline spread component)." | Stated |
| 2 | Continuous optimization of `L in [1.5, 3.5]` vs. discrete tiers | Choice point | `L* = 2.4742x`, `V = 707.82` | N/A | `2.474x` (nearest `2.5x`) | **PINNED (Stated)**: PDF Sec. 1: "restricted to five discrete candidate tiers... 1.5x, 2.0x, 2.5x, 3.0x, and 3.5x. Continuous intermediate multiples are outside mandate authority." | Stated |
| 3 | Apply 65.0 bps/yr financing spread to full gross `L` (not `max(L-1, 0)`) or net out `prime_broker_stock_loan_rebates_2026.tsv` | Choice point | Full `L`: `V(2.5x) = 642.75` (constant `-65` shift); GC rebate mean `4.677%` | No (constant shift) | `2.5x` (margin `26.04`) | **PINNED (Stated)**: PDF Sec. 2: "65.0 bps/yr is the contractual net prime-brokerage financing spread, already net of general-collateral stock-loan rebates, applied strictly to borrowed gross exposure above 1.0x NAV, max(L - 1.0, 0)." | Stated |
| 4 | Price-only return (exclude `corp_action_div_bps`) in Step 1 | Choice point | `b = 112.95`, `alpha = 605.51 bps/yr` | Yes (`alpha_2027`) | `2.5x` (margin `7.52` vs `2.0x`) | **PINNED (Stated)**: PDF Sec. 3: "defined on a corporate-action adjusted total-return basis: sum the price return and corporate-action dividend/split adjustment across the eight sub-periods... reconciled against the research factor benchmark adjustment schedule." | Stated |
| 5 | Step 1 horizon: (a) 1-quarter only (`pf = 1.0`); (b) shifted power `phi^1..phi^4` (`pf = 0.5745`) | Choice point | (a) `alpha = 604.69`; (b) `alpha = 663.69` | Yes (`alpha_2027`) | (a) `2.5x` (`7.11`); (b) `2.5x` (`16.21`) | **PINNED (Stated + Forced)**: PDF Sec. 3 specifies the "four-quarter average persistence factor" across `2027-Q1..Q4`; panel timing verifies `open(q_t) == close(q_{t-1})` (`max diff = 0.0`), so year-end 2026-Q4 closing deviation `-1.22` is `2027-Q1`'s opening deviation (`phi^0`), forcing `(1 + phi + phi^2 + phi^3)/4`. | Stated / Forced |
| 6 | Step 1 dynamic-panel neighbors: AB 1-step, Kiviet LSDV, Roodman collapsed AB, Huber AH, Blundell-Bond System GMM | Box valid routes + neighbor | `b = 110.8 to 120.8`, `alpha = 638.3 to 644.3` (Huber `113.0 / 643.1`; System GMM `116.4 / 640.9`) | **No** (all inside bands) | `2.5x` (all margins `20.6 to 26.3`) | All defensible dynamic-panel estimators agree inside the stated bands (`99.2 to 127.3`, `635.1 to 651.4`) and keep `2.5x`. | Valid neighbors |
| 7 | Step 1 dropping `2026-Q4` closing spread `X_8` (using `X_0..X_7` only in AB 2-step) | Choice point | `phi = 0.8417`, `b = 85.12`, `alpha = 661.68` | Yes (`b`, `alpha`) | `2.5x` (margin `17.22` vs `3.0x`) | **PINNED (Stated)**: PDF Sec. 3 requires all "eight settled quarterly cycles from 2025-Q1 through 2026-Q4... opening spread at sub-period 1 and its closing spread is the closing spread at sub-period 8"; dropping `X_8` discards the 8th settled quarter's spread transition. | Stated |
| 8 | Step 1 sleeve-by-sleeve projection using `signal_universe_2027.json` (`spread_dev_2026q4` and `equal_weight`) | Choice point | `alpha = 642.5436` (equal mean) / `642.5430` (`equal_weight` col) | **No** | `2.5x` (`26.04`) | Identical to aggregate `-1.22` formula (`642.5437`) by linearity. | Exact agreement |
| 9 | Step 2 omit USD FX conversion (use local notionals as USD) | Choice point | `rho = 0.6182`, `kappa_eq = 0.20 bps/yr` | Yes | `3.5x` | **PINNED (Stated)**: PDF Sec. 4: "All local-currency order notionals (EUR, GBP, JPY, USD) must be converted to USD using the broker schedule exchange rates before aggregating parent orders." | Stated |
| 10 | Step 2 omit `OMS_v2.4` decimal-to-bps rescaling | Choice point | `rho = -0.1510`, `kappa_eq = 25.25 bps/yr` | Yes | `3.5x` | **PINNED (Stated)**: PDF Sec. 4: "placed on a uniform basis-points scale across the full history: prior to the mid-2024 OMS v3.1 release, shortfall was stored as a decimal return fraction rather than basis points." | Stated |
| 11 | Step 2 equal-weighted parent orders within equity-wave instead of USD notional-weighted | Choice point | `rho = 0.5155`, `kappa_eq = 141.99 bps/yr` | **No** (both inside bands) | `2.5x` (margin `24.78`) | **PINNED (Stated)** by PDF Sec. 4 ("USD notional-weighted averages"), and even if equal-weighted stays inside both bands and keeps `2.5x`. | Stated |
| 12 | Step 2 network estimator neighbors: 2-hop, 3-hop, 4-hop GS2SLS and 3-hop Huber GS2SLS | Box valid routes + neighbors | `rho = 0.5109 to 0.5112`, `kappa_eq = 140.80 to 140.86` | **No** (all inside bands) | `2.5x` (margin `26.05 to 26.07`) | All defensible SARAR/GS2SLS estimators agree tightly inside bands (`0.4956 to 0.5243`, `136.7 to 144.9`) and keep `2.5x`. | Valid neighbors |
| 13 | Step 2 build `W` from `etf_constituents` (`W_dot`) instead of `pairwise_overlap` | Choice point | `rho = -0.0249`, `kappa_eq = 68.43`, `ll = -9696.0` vs `-8550.6` | Yes | `3.5x` | **PINNED (Stated + Forced)**: PDF Sec. 4 specifies "row-normalized ETF overlap weights" (matching `pairwise_overlap.overlap_weight`, row-sum `1.000000`). Data reject `W_dot` overwhelmingly (`2 * delta_ll = 2,290.8`, `sigma = 9.38` vs `7.02`). | Stated / Forced |
| 14 | Step 2 square-root participation `sqrt(q)` in SARAR MLE vs. linear `q` | Choice point | `rho = 0.5035`, `c = -34.72 bps`, `kappa_eq = 288.17`, `ll = -8824.6` | Yes | `1.5x` | **PINNED (Forced)**: Linear `q` beats `sqrt(q)` by `2 * delta_ll = 548.0` (`sigma = 7.021` vs `7.505`), and `sqrt(q)` yields an unphysical `-34.72 bps` negative zero-participation spread (vs `+4.09 bps` for linear `q`; Box-Cox `q^p` peaks cleanly at `p = 1.0`). | Forced |
| 15 | Add `broker_fee_schedule.tsv` `commission_bps` (`2.76 bps/yr` per `1x`) to `V(L)` | Choice point | `V(2.5x) = 700.85` | No | `2.5x` (margin `24.66` vs `2.0x`) | **PINNED (Stated)**: PDF Sec. 2 gives the exact 4-term `V(L)` identity without commissions; even if added, `2.5x` still wins by `24.66 bps/yr`. | Stated |
| 16 | Step 3 Gauss-Hermite quadrature order (15 nodes vs. 25 vs. 45) | Choice point | `theta = 2.1968`, `M_esc(3.5x) = 540.67` (identical to 4 decimals) | **No** | `2.5x` (`26.04`) | Converged identically across 15, 25, and 45 nodes. | Valid neighbors |
| 17 | Step 3 ordered-panel neighbors: CRE `Z_bar`-only, CRE Empirical-Bayes posterior, CRE + `Book_Registry` dummies, BUC anchored, CRE Probit | Box valid routes + neighbors | `theta = 2.134 to 2.198`, `M_esc(3.5x) = 539.60 to 544.61` | **No** (all inside bands) | `2.5x` (margins `25.23 to 26.17`) | All five defensible CRE/conditional-FE/Probit specifications stay well inside both bands (`2.112 to 2.245`, `525.2 to 559.8`) and keep `2.5x`. | Valid neighbors |
| 18 | Step 3 evaluate at historical `v = 0.0` instead of `v_2027 = 0.25` | Choice point | `M_esc(3.5x) = 514.43` | Yes (`M_esc_35`) | `2.5x` (margin `21.70` vs `3.0x`) | **PINNED (Stated)**: PDF Sec. 5 & `pb_haircut_tariff_2027.json` pin `expected_stress_vol_regime_2027 = 0.25`. | Stated |
| 19 | Step 3 evaluate using historical book mean `Z_bar * (L/2)` instead of `z_base_2027 * (L/2)` | Choice point | `M_esc(3.5x) = 538.00` | **No** (inside band) | `2.5x` (margin `25.85` vs `2.0x`) | **PINNED (Stated)** by PDF Sec. 5 (`z_base_2027_i * (L / 2.0)`), and stays inside band with `2.5x` regardless. | Stated |
| 20 | Intermediate rounding of reported 1-decimal outputs before evaluating `V(L)` | Choice point | `V(2.5x) = 707.49` | **No** | `2.5x` (margin `25.92` vs `2.0x`) | **PINNED (Stated)** by PDF Sec. 2 ("All intermediate quantities are carried unrounded"), and intermediate rounding leaves `2.5x` intact. | Stated |

### Strongest Rivals and Margin Robustness

- **Strongest non-structural standard rival (`Within-Sleeve Panel FE + Pure SEM + Plain RE Ordered Logit`)**: yields `alpha_2027 = 587.61`, `kappa_eq = 62.77`, `M_esc(3.5x) = 450.80`, recommending `3.5x` (`V(3.5x) = 1032.34` vs. `V(2.5x) = 881.89`). Refuted directly on all three shipped datasets: Within-Sleeve FE fails predetermined-lag orthogonality (`|t| = 5.34 to 7.23`, vs. `0.18 to 0.48` for AH), Pure SEM fails exogenous peer-order spillover (`|t| = 25.41`, `L2 = 25.82`), and Plain RE Ordered Logit is rejected by the Chamberlain-Mundlak LR test (`LR = 128.26`, `p < 1e-27`).
- **Strongest structural-econometrics neighbor rival (`Kiviet LSDV + 3-hop Huber GS2SLS + CRE Ordered Probit`)**: yields `alpha_2027 = 640.24`, `kappa_eq = 140.80`, `M_esc(3.5x) = 544.61`, recommending **`2.5x`** (`V(2.5x) = 699.84`, margin `21.63 bps/yr` above `2.0x`), with every parameter inside its stated band.
- **Cross-stream worst-case corners & band-edge stress**:
  - Low-alpha / high-cost structural corner (`Roodman 638.30 + SARAR 140.87 + CRE Probit`): **`2.5x`** by `20.58 bps/yr` over `2.0x`.
  - High-alpha / low-cost structural corner (`AB 1-step 644.31 + Huber GS2SLS 140.80 + CRE Posterior`): **`2.5x`** by `25.20 bps/yr` over `3.0x`.
  - Extreme band-edge corners (`(635.1, 144.9, CRE Probit)` and `(651.4, 136.7, CRE Posterior)`): **`2.5x`** by `14.45 bps/yr` and `16.56 bps/yr`, respectively.
- **Margin check**: Across all defensible structural variants and combined corners, the margin to runner-up spans `20.58` to `26.32 bps/yr` (spread `5.74 bps/yr`); minimum margin (`20.58 bps/yr`) is **3.58x** the variant spread (golden margin `26.04 bps/yr` is **4.54x**), with zero threshold crossings.

---

## Prompt-Instruction Replay and Gates B to E

- **Prompt-instruction replay**: Every sentence in `prompt.txt` (425 chars, ASCII-only, zero ampersands, zero leaked methods or file names) is followed literally:
  1. "What gross exposure multiple should Vespera Quantitative Partners set for 2027 to maximize expected net economic surplus?" -> Answered directly with `2.5x NAV` (maximizing `V(L)` over the five discrete tiers pinned in `vespera_2027_leverage_mandate.pdf`).
  2. "The portfolio risk system needs a CSV with the 2027 forward signal alpha yield, equilibrium execution impact cost, and expected margin escalation charges plus their underlying parameters across the candidate exposure tiers." -> Answered in Supplementary Questions with every requested quantity and parameter reported cleanly.
  3. "Back up every figure in a spreadsheet opening on the recommended 2027 multiple." -> Matches the workbook structure stated in the answer blocks.
- **Population as named**: Pricing the exact populations named in `prompt.txt` and `vespera_2027_leverage_mandate.pdf` (420 active sleeves across 2025-Q1..2026-Q4; 120 liquid equities across 36 waves 2023..2026; 1,500 spread books across 3 stress episodes) yields `2.5x` identically.
- **Gate B vocabulary grounding**: Every distinctive term in Final Recommendation (`Vespera Quantitative Partners`, `gross exposure multiple`, `2.5x`, `NAV`, `signal alpha yield`, `carry`, `ETF`, `overlap`, `execution impact`, `prime-brokerage`, `margin-escalation`, `net economic surplus`) is directly grounded in the shipped files.
- **Data anomalies**: Zero missing values, zero duplicate IDs, zero unmapped books (`Breaks=0` verified against `collateral_reconciliation_log.txt`), zero currency or ADV mismatches. All domain heterogeneity rules (intra-quarter sub-period aggregation + corporate-action dividends, FX conversion + OMS v2.4 decimal rescaling, CUSIP/book_id crosswalk via `Book_Registry`) are explicitly pinned in `vespera_2027_leverage_mandate.pdf`.

---

## Fix

- **Where**: `none`
- **Exact change**: No changes required. Ready to proceed to READY / upload.
