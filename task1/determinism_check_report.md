# Determinism Audit Report (Holistic Audit v6 Replay, Determinism Mode): `task1`

- **Audit date:** 2026-12-16
- **Workspace manifest MD5s:** `prompt.txt` `406ba5d80f77da98a2e42e89f713d193`, `target.zip` `ad6eb46c184cfd5694020c0c7e77f53d`, `submission.md` `7f09833d73536658fae214c22315d296` (12 input files, pre-platform pass, no runs yet).
- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK` (one surgical WHAT-definition sentence needed in `vespera_2027_leverage_mandate.pdf` Section 4, plus minor answer-block cleanups in `submission.md`; zero change to the `2.5x` call or any golden figure).

---

## Audit Summary Lines (Holistic Audit v6, Step 0 + Part A + Part B)

- **step_0_preflight:** `PASS` (all answer blocks complete with numeric values; all 12 input files belong to Vespera Quantitative Partners 2027 leverage mandate; zero template closeout boilerplate in `submission.md`).
- **correctness:** `PASS_WITH_MINOR_NOTES` (every headline figure, golden parameter, tier surplus `V(L)`, and the `2.5x` call reproduce exactly from the shipped files; minor discrepancies on Valid Route 3 Blundell-Bond figures, exact Kendall formula in Wrong Approach 2, unstated CV fold seed in Step 1.2, and omitted mention of the SARAR intercept `4.09 bps` in Step 2.3-2.4).
- **figures_checked:** 46 figures independently derived in code from unzipped `inputs/target/` before comparison (6 headline structural parameters, 5 tier `M_esc(L)` values, 5 tier `V(L)` values, 2 runner-up margins, 6 valid routes, 12 hurried/wrong-approach estimates, 10 diagnostic test statistics).
- **mismatches:**
  1. `submission.md` Alternatives Box Valid Route 3 (Blundell-Bond System GMM): author reports `b_carry = 110.8 bps/unit, alpha_2027 = 644.3 bps/yr, V(2.5x) = 712.1 bps/yr` (duplicating AB 1-step `110.8 / 644.3 / 712.2`). Independent Blundell-Bond System GMM gives `1-step: b_carry = 114.2 bps/unit, alpha_2027 = 642.2 bps/yr, V(2.5x) = 707.0 bps/yr` and `2-step: b_carry = 119.5-120.1 bps/unit, alpha_2027 = 638.7-639.0 bps/yr, V(2.5x) = 698.3-699.0 bps/yr` (all strictly inside stated bands and selecting `2.5x`).
  2. `submission.md` Alternatives Box Tempting Wrong Approach 2 (single-series Kendall adjustment on FE): author reports `alpha_2027 = 663.3 bps/yr`; standard Kendall `phi_fe + (1 + 3*phi_fe)/T` gives `658.0 bps/yr` (`T = 8`) or `677.4 bps/yr` (`T - 1 = 7`) (both still flip the over-corrected bundle to `2.0x`).
  3. `submission.md` Step 1.2 row-level 5-fold CV RMSE (`287.4 / 298.8 / 311.5`): no fold-split seed is stated; across seeds `0, 42, 123, 2026`, Pooled is `287.4-287.6`, FE is `294.9-299.4`, and Structural is `309.9-311.7` (strict ordering holds at every seed; diagnostic only, not used in estimation).
  4. `submission.md` Step 2.3-2.4 does not state that SARAR MLE estimates a statistically significant positive intercept `const = 4.094 bps` (`SE = 1.360, t = 3.01, LR = 9.48, p = 0.0021`) which is excluded when evaluating `y_eq = (I - rho W)^{-1}(beta_q * q_2027) = 140.9 bps/yr` (Rule 6: blocks must rebuild on their own).
- **decision_reproduces:** `YES` (`2.5x NAV`, `V(2.5x) = 707.75 bps/yr` vs `V(2.0x) = 681.71 bps/yr`, margin `+26.04 bps/yr`; vs `V(3.0x) = 680.96 bps/yr`, margin `+26.79 bps/yr`).
- **determinism:** `not_pinned` (1 unpinned fork on graded figure `kappa_eq`).
- **unpinned_forks:**
  - **Fork F12 (Stream 2 SARAR intercept `const = 4.094 bps` included vs excluded in equilibrium shortfall `y_eq`):**
    - **Figure and call:** Fitting the exact golden SARAR MLE `(I - rho W) y = c + beta_q q + beta_v v + u`, `(I - lambda W) u = eps` produces `rho = 0.5110`, `lambda = 0.5333`, `beta_q = 37.10`, and a statistically significant positive constant `c = 4.094 bps` (`SE = 1.360, t = 3.01, LR(c=0) = 9.48, p = 0.0021`; confirmed by Wave-FE SARAR giving `rho = 0.5076, beta_q = 37.07` and `(c + beta_q * mean(Q))/(1 - rho) = 86.98 = mean(Y)`). Evaluating the literal conditional equilibrium implementation shortfall `E[y | q = q_2027, v = 0, u = 0] = (I - rho W)^{-1}(c + beta_q q_2027)` yields **`kappa_eq = 156.11 bps/yr`** (vs author's `140.87 bps/yr` excluding `c`), `V(2.5x) = 647.5 bps/yr` vs `V(2.0x) = 638.6 bps/yr` (margin `+8.92 bps/yr`, call remains **`2.5x`** with `0/24` flips across all valid Stream 1 x Stream 3 combinations, minimum margin `+3.82 bps/yr`).
    - **Why `NO PIN FOUND` and why `SEND_BACK` (not `FIX_NOW`):** `vespera_2027_leverage_mandate.pdf` Section 4 defines `kappa_eq` from "each equity's full-graph equilibrium implementation shortfall (bps) when the fund trades its 2027 reference participation schedule... evaluated at baseline volatility and zero exogenous ETF flow shocks" without stating that the zero-participation baseline intercept `c` must be subtracted/excluded. Thus `kappa_eq = 156.11 bps/yr` is a defensible literal reading of the fitted SARAR model that lands **+11.2 bps/yr (+8.0%) outside the stated band (`136.7 to 144.9 bps/yr`)**. Crucially, **this cannot be fixed in `submission.md` by widening the band to `156.1`**, because every wrong linear model with an intercept collapses onto the sample mean `1.82 * mean(Y) = 158.3 bps/yr` when its intercept is retained (`SAR(lam=0) with c = 155.4 bps/yr`, `1-hop SLX with c = 156.7 bps/yr`, `OLS with c = 157.3 bps/yr`), so any band admitting `156.1` also admits `SAR(lam=0)` (`155.4`) and sits within `1.2 bps/yr` of naive OLS (`157.3`)! Moreover, under that unpinned intercept-inclusive reading, naive `Within-FE (587.6) + OLS-with-intercept (157.3) + RE OLogit (450.8)` accidentally lands on `2.5x` (`V(2.5x) = 508.3` vs `V(2.0x) = 505.3`) instead of `3.5x`. A one-sentence WHAT pin in `vespera_2027_leverage_mandate.pdf` Section 4 closes both the determinism fork and the naive-OLS intercept leak simultaneously without moving any golden figure.
- **giveaways:** `NONE` (full scan across all 12 files, including PDF text and tables, JSON, TSV, XML, TXT, SQLite, XLSX, and CSV schemas; only incidental 3-digit float substrings inside the 1,500-book and 420-sleeve tables).

---

## Independent Reproduction Table (Part A)

| Deciding Quantity | Independently Derived | Author's Value | Band | Match? |
|---|---:|---:|---|---|
| Historical mean annualized sleeve return | `743.36 bps/yr` | `743.4 bps/yr` | — | Exact |
| Spread persistence `phi` (2-step AB GMM, 9 obs) | `0.79021` | `0.790` | — | Exact |
| Predictive carry slope `b_carry` (AH-FE) | `113.66 bps/unit` | `113.7 bps/unit` | `99.2 to 127.3` | Exact |
| Forward 2027 signal alpha `alpha_2027` | `642.54 bps/yr` | `642.5 bps/yr` | `635.1 to 651.4` | Exact |
| ETF co-holding cascade `rho` (SARAR MLE) | `0.51100` | `0.511` | `0.4956 to 0.5243` | Exact |
| Passive ETF shock correlation `lambda` (SARAR MLE) | `0.53333` | `0.533` | — | Exact |
| Own-order impact slope `beta_q` (SARAR MLE) | `37.10 bps/unit` | `37.10 bps/unit` | — | Exact |
| SARAR intercept `const` (statistically significant) | `4.094 bps (t=3.01)` | *(unstated)* | — | Omitted in Step 2 |
| Equilibrium execution impact `kappa_eq` (excl. `const`) | `140.87 bps/yr` | `140.9 bps/yr` | `136.7 to 144.9` | Exact (excl. `c`) |
| Equilibrium multiplier over direct impact | `2.042x` | `2.042x` | — | Exact |
| Margin exposure sensitivity `theta` (CRE OLogit, 25 GH) | `2.1968` | `2.197` | `2.112 to 2.245` | Exact |
| Chamberlain-Mundlak LR statistic (CRE vs RE) | `128.26` | `128.3` | — | Exact |
| Expected 2027 margin charges `M_esc(1.5x..3.5x)` | `74.9 / 139.9 / 244.3 / 384.7 / 540.7` | `74.9 / 139.9 / 244.3 / 384.7 / 540.7` | `3.5x: 525.2 to 559.8` | Exact |
| Expected 2027 net surplus `V(1.5x..3.5x)` | `597.6 / 681.7 / 707.8 / 681.0 / 623.3` | `597.6 / 681.7 / 707.8 / 681.0 / 623.3` | — | Exact |
| Recommended 2027 gross exposure multiple | **`2.5x NAV`** | **`2.5x NAV`** | — | Exact (`+26.04` over `2.0x`, `+26.79` over `3.0x`) |

---

## Fork Battery (21 Forks Run in Code, Part B)

| # | Fork / Convention Varied | Source | Computed Figure(s) | Call & Margin | Leaves Band? | Pin / Status |
|---|---|---|---|---|---|---|
| F01 | Continuous `L in [1.5, 3.5]` (0.01 grid) vs discrete tiers | Choice point | `L* = 2.47x`, `V = 707.82` (vs `707.75` at `2.5x`) | `2.47x` (`+0.07`) | N/A | **PINNED (stated):** Mandate Sec. 1 restricts `L` to `{1.5x, 2.0x, 2.5x, 3.0x, 3.5x}` ("Continuous intermediate multiples are outside mandate authority"). |
| F02 | Financing spread `65.0 * L` vs `65.0 * max(L - 1.0, 0)` | Choice point | `V(2.5x) = 642.7` vs `V(2.0x) = 616.7` | **`2.5x`** (`+26.0`) | No | **PINNED (stated):** Mandate Sec. 2 explicitly states `65.0 * max(L - 1.0, 0)` (no call flip anyway). |
| F03 | Stream 1: Price return only (drop `corp_action_div_bps`) | Choice point | `b = 113.0`, `alpha = 605.5`, `V(2.5x) = 615.2` | **`2.5x`** (`+7.5`) | Yes (`alpha`) | **PINNED (stated & forced):** Mandate Sec. 3 requires corporate-action total return reconciled to `research_factor_benchmark.tsv` (`TotalReturn_CorpActionAdj`, max diff `1.8e-15`). |
| F04 | Stream 1: Static carry (no 4Q mean reversion, `pf = 1.0`) | Choice point | `b = 113.7`, `alpha = 604.7`, `V(2.5x) = 613.1` | **`2.5x`** (`+7.1`) | Yes (`alpha`) | **PINNED (stated):** Mandate Sec. 3 explicitly defines the 4-quarter mean-reversion persistence factor across `2027-Q1..Q4`. |
| F05 | Stream 1: Shifted 4Q persistence `(phi+phi^2+phi^3+phi^4)/4` | Choice point | `b = 113.7`, `alpha = 663.7`, `V(2.5x) = 760.6` | **`2.5x`** (`+16.2`) | Yes (`alpha`) | **PINNED (forced):** Exact data identity `spread_close(t) == spread_open(t+1)` (max diff `0.0`) and `spread_close(2026-Q4) == carry_spread_2026q4` (`0.0`) forces `2027-Q1` opening spread deviation to `-1.22` (`phi^0`), giving `(1+phi+phi^2+phi^3)/4`. |
| F06 | Stream 1: 1-step Arellano-Bond GMM + AH-FE | Box valid #1 | `phi = 0.7954`, `b = 110.8`, `alpha = 644.3` | **`2.5x`** (`+25.9`) | No | **VALID:** Inside bands; selects `2.5x` (`V = 712.2`). |
| F07 | Stream 1: Kiviet/Nickell fixed-point bias-corrected LSDV + AH | Box valid #2 | `phi = 0.7833`, `b = 117.5`, `alpha = 640.2` | **`2.5x`** (`+24.9`) | No | **VALID:** Inside bands; selects `2.5x` (`V = 702.0`). |
| F08 | Stream 1: Blundell-Bond System GMM (1-step / 2-step) + AH | Box valid #3 | 1s: `114.2 / 642.2`; 2s: `119.5 / 639.0` | **`2.5x`** (`+24.3`) | No | **VALID:** Inside bands; selects `2.5x` (note box text typo `110.8 / 644.3`). |
| F09 | Stream 1: Huber-weighted AH-FE | Choice point | `b = 113.0`, `alpha = 643.1`, `V(2.5x) = 709.1` | **`2.5x`** (`+26.3`) | No | **VALID:** Inside bands; selects `2.5x`. |
| F10 | Stream 2: Skip USD FX conversion (use local notionals) | Choice point | `rho = 0.6182`, `kappa = 0.2`, `V(3.5x) = 1699.4` | `3.5x` (`+132.5`) | Yes (`rho, kappa`) | **PINNED (stated):** Mandate Sec. 4 requires converting EUR/GBP/JPY notionals via `broker_fee_schedule.tsv` `fx_to_usd` before dividing by USD ADV. |
| F11 | Stream 2: Skip `OMS_v2.4` decimal-to-bps rescaling | Choice point | `rho = -0.0287`, `kappa = 29.1`, `V(3.5x) = 1525.1` | `3.5x` (`+93.5`) | Yes (`rho, kappa`) | **PINNED (stated & forced):** Mandate Sec. 4 pins `OMS_v2.4` decimal fraction vs `OMS_v3.1` bps (data means `0.00874` vs `86.42`). |
| **F12** | **Stream 2: Include fitted SARAR intercept `c = 4.094` in `y_eq`** | **You / Choice point** | **`rho = 0.5110`, `kappa = 156.1`, `V(2.5x) = 647.5`** | **`2.5x`** (`+8.9`) | **YES (`kappa` +11.2 above band)** | **`NO PIN FOUND` (UNPINNED FORK):** `c = 4.094` is significant (`t = 3.01, p = 0.0021`). Mandate Sec. 4 does not exclude the zero-participation intercept from equilibrium shortfall, and widening the band to `156.1` collides with `SAR/SLX/OLS` (`155.4-157.3`). **Requires 1-sentence WHAT pin in Mandate Sec. 4.** |
| F13 | Stream 2: Fit SARAR without intercept (`c = 0` forced) | Choice point | `rho = 0.5537`, `kappa = 155.4`, `V(2.5x) = 650.2` | **`2.5x`** (`+9.7`) | Yes (`rho, kappa`) | **PINNED (data test):** Rejected by `LR(c=0) = 9.48 (p = 0.0021)` and biased relative to intercept-invariant Wave-FE SARAR (`rho = 0.5076`). |
| F14 | Stream 2: Wave-FE SARAR MLE (wave-demeaned) | Choice point | `rho = 0.5076`, `kappa = 139.8`, `V(2.5x) = 712.0` | **`2.5x`** (`+25.4`) | No | **VALID:** Inside bands; selects `2.5x`. |
| F15 | Stream 2: KP 2/3/4-hop GS2SLS & Huber GS2SLS | Box valid #4 | `rho = 0.5109-0.5113`, `kappa = 140.8-140.9` | **`2.5x`** (`+26.1`) | No | **VALID:** Inside bands; selects `2.5x` (`V = 707.9`). |
| F16 | Stream 3: CRE OLogit (`zbar` only, no `vbar`) & GH 15/40/60 + posterior | Choice point | `theta = 2.1977`, `M(3.5x) = 544.1` (post: `539.6`; GH 15-60 invariant to 6 sig figs) | **`2.5x`** (`+25.2`) | No | **VALID:** Inside bands; selects `2.5x`. |
| F17 | Stream 3: BUC Conditional FE OLogit + correlated marginal anchor | Box valid #5 | `theta = 2.1836`, `M(3.5x) = 540.1`, `V(2.5x) = 706.9` | **`2.5x`** (`+26.0`) | No | **VALID:** Inside bands; selects `2.5x`. |
| F18 | Stream 3: CRE Ordered Probit (logit-scaled `theta * 1.702`) | Box valid #6 | `theta = 2.1340`, `M(3.5x) = 544.6`, `V(2.5x) = 705.3` | **`2.5x`** (`+22.7`) | No | **VALID:** Inside bands; selects `2.5x`. |
| F19 | Stream 3: Additive exposure scaling `z_base + (L - 2.0)` | Choice point | `M(2.5x) = 273.3`, `M(3.5x) = 720.8`, `V(2.0x) = 681.7` | `2.0x` (`+3.0`) | Yes (`M`) | **PINNED (stated):** Mandate Sec. 5 explicitly pins proportional scaling `z_i(L) = z_base_2027_i * (L / 2.0)`. |
| F20 | Stream 3: Historical `z_bar * (L / 2.0)` instead of `z_base_2027` | Choice point | `M(2.5x) = 244.0`, `M(3.5x) = 538.0`, `V(2.5x) = 708.0` | **`2.5x`** (`+25.9`) | No | **PINNED (stated):** Mandate Sec. 5 & `pb_haircut_tariff_2027.json` pin `z_base_2027` (also stays inside bands and on `2.5x`). |
| F21 | Intermediate rounding to 1 decimal before `V(L)` & tie-break | Choice point | `V(2.5x) = 707.5` vs `V(2.0x) = 681.6` | **`2.5x`** (`+25.9`) | No | **PINNED (stated):** Mandate Sec. 2 carries intermediates unrounded and selects lower `L` on exact ties (no tie occurs). |

**Joint valid-route robustness:** Across all `6 x 4 x 4 = 96` combinations of valid Stream 1, Stream 2 (excl. intercept), and Stream 3 estimators, **`0/96` flip from `2.5x`**, with minimum runner-up margin **`+20.95 bps/yr`** (at `BB2 + SARAR + CRE-Probit`), exceeding `2x` the variant spread (`~5.1 bps/yr`).

---

## Strongest Standard Rivals & Tempting Wrong Approaches (Run in Code)

| Rival / Wrong Approach | Computed Parameters | Computed `V(L)` & Call | Data Refutation Pin (Recomputed) |
|---|---|---|---|
| **Standard Rival A** (`Within-FE` + `SEM GLS` + `RE OLogit`, Box WA #1b) | `alpha = 587.6`, `kappa = 62.8`, `M(3.5x) = 450.8` | `V(3.5x) = 1032.3` vs `V(2.5x) = 881.9` -> **`3.5x`** | FOD predetermined-lag `|t| = 7.34` (vs `0.23`), peer spillover `|t| = 25.41` (vs `0.49`), Chamberlain-Mundlak `LR = 128.3`. |
| **Standard Rival B** (`Within-FE` + `OLS` + `Pooled OLogit`, Box WA #1a) | `alpha = 587.6`, `kappa = 70.9`, `M(3.5x) = 407.7` | `V(3.5x) = 1022.2` vs `V(2.5x) = 866.0` -> **`3.5x`** | FOD `|t| = 7.34`, Moran's I `|t| = 45.98` / spillover `|t| = 28.84`, `LR = 128.3`. |
| **Over-corrected Rival** (`Kendall FE` + `SAR(lam=0)` + `Uncond FE OLogit`, Box WA #2) | `alpha = 658.0` (author `663.3`), `kappa = 180.6`, `theta = 3.181`, `M(3.5x) = 662.0` | `V(2.0x) = 619.2` vs `V(2.5x) = 574.7` -> **`2.0x`** | Residual Moran's I `|t| = 19.34` (vs `0.10`), Neyman-Scott `T=2` vs `T=3` shift `+41.35%` (vs BUC `+1.10%`). |
| **Single-stream rivals** (each holding other 2 streams at golden) | `Within-FE -> 2.0x`, `Pooled OLS -> 2.0x`, `SEM -> 3.5x`, `OLS -> 3.5x`, `SAR -> 2.0x`, `1-hop SLX -> 3.0x`, `RE OLogit -> 3.0x`, `Pooled OLogit -> 3.5x`, `Linear FE -> 3.5x` | Every single-stream standard rival flips away from `2.5x` | Each refuted on its own stream by direct data diagnostics pinned to Mandate Sec. 3-5. |

---

## Prompt-Instruction Replay, Reproducibility, and Gates A-E

- **Prompt-instruction replay:** Every sentence in `prompt.txt` matches the golden answer literally (single 2027 gross exposure multiple maximizing expected net economic surplus; CSV with forward signal alpha yield, equilibrium execution impact cost, expected margin escalation charges, and underlying parameters across candidate tiers; Excel workbook opening on the recommended multiple).
- **Randomness / Seeds:** All three golden estimators are 100% deterministic (closed-form 2-step AB GMM + AH-FE; deterministic exact-Jacobian SARAR MLE; deterministic 25-node Gauss-Hermite CRE Ordered Logit, invariant across 15, 25, 40, and 60 nodes to 6 significant figures). Only the diagnostic 5-fold CV RMSE in Step 1.2 is randomized (seed unstated; ordering `Pooled < FE < Structural` holds across all tested seeds).
- **Gates A-E summary:**
  - **Gate A (Correctness):** PASS (with minor notes on Blundell-Bond Route 3 typo, Kendall wording, CV seed, and Step 2 intercept disclosure).
  - **Gate B (Completeness & Action Vocabulary):** PASS (every decisive value and every distinctive term in Final Recommendation appears in `vespera_2027_leverage_mandate.pdf` and the shipped data files).
  - **Gate C (Uniqueness / Operationalization):** **FAIL** on `kappa_eq` due to Fork `F12` (`const = 4.094 bps, p = 0.0021` included vs excluded in equilibrium shortfall `y_eq`, shifting `kappa_eq` from `140.9` to `156.1 bps/yr` outside the `136.7 to 144.9` band, while any wider band collides with `SAR/SLX/OLS`).
  - **Gate D (Analytical hardness vs semantics):** **FAIL** only on Fork `F12` (purely a definition gap on whether `kappa_eq` excludes the zero-participation baseline intercept); all three analytical streams are otherwise pure econometric modeling.
  - **Gate E (Prompt unambiguous):** PASS (`prompt.txt` is clean, concise, leak-free, and pins the decision without naming methods).

---

## Exact Fix

1. **`input_files` (`vespera_2027_leverage_mandate.pdf`, Section 4 — required to close `SEND_BACK`):**
   Add one plain business-WHAT sentence at the end of Section 4 defining `kappa_eq` as strictly the **variable order-induced equilibrium market impact** (incremental shortfall above the zero-participation baseline):
   > "Equilibrium execution impact `kappa_eq` measures strictly the incremental order-size-driven market impact (zero at zero order participation), excluding any constant zero-participation baseline spread component."
   This single WHAT pin leaves the econometric HOW 100% silent, forces `y_eq(q_2027) - y_eq(0) = (I - rho W)^{-1}(beta_q * q_2027) = 140.9 bps/yr`, rules out Fork `F12` (`156.1`) as well as intercept-inclusive `OLS/SLX/SAR` (`155.4-157.3`), and preserves every golden figure and the `2.5x` recommendation verbatim.
2. **`solution` (`submission.md` — cleanups in the same pass):**
   - In **Independent step 2** (sub-steps 3-4), note the estimated zero-participation intercept (`4.09 bps`, `t = 3.01`) and state that per Section 4 it is excluded when evaluating variable order-induced equilibrium impact `kappa_eq = 140.9 bps/yr`.
   - In **Alternative Answers / Paths**, update **Valid Route 3 (Blundell-Bond System GMM)** from `110.8 / 644.3 / 712.1` to the reproduced System GMM figures (`1-step: b_carry = 114.2 bps/unit, alpha_2027 = 642.2 bps/yr, V(2.5x) = 707.0 bps/yr`, or `2-step: 119.5 / 639.0 / 699.0`, selecting `2.5x`).
   - In **Independent step 1** sub-step 2, state the 5-fold CV split seed (or report seed-invariant ordering), and in **Tempting Wrong Approach 2**, align the single-series Kendall figure with its exact formula (`658.0 bps/yr` at `T = 8`, still selecting `2.0x`).
