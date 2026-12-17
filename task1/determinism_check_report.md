# Determinism Check Report: task1 (Caledonian Sterling Assurance plc, Pre-Platform Pass)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, plus house Gates A to E), 2026-12-17; `prompt.txt` `adf058850b00719b2ec88cc746f0622c`, `target.zip` `4eac53abea2c02d34485ab682d6f4080`, `submission.md` `586782714ca48ab4a3c568f8c8e47858`.

**Isolation notice:** Executed strictly inside the isolated `holistic.py` workspace (`/tmp/holistic-task1-determinism-0rwphbu0`, 13 input files plus the four written answer fields in `audit_prompt.md`), using `python3 -I` scripts in `work/`. Per the determinism-judge isolation contract, `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/` (including live Excel formulas in the `.xlsx`, `.csv`, and `.pptx` deliverables), and `task2/` were never read; cross-deliverable workbook/CSV/PPTX formula verification belongs to the build's non-isolated `gates.py` / `verify.py` checks. Difficulty pricing (Parts C and D, Gates F to H) is omitted in determinism mode.

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only in `task1/submission.md`; zero changes needed to `prompt.txt` or `target.zip`)

## Audit Summary Lines

- **correctness:** `pass_with_minor_answer_block_fixes` (all 6 graded headline figures, the 5 sleeve evaluations, exact knapsack == ranked greedy equality, the 3-sleeve approved slate, the `Authorize Full Core Expansion` program verdict, all 6 valid-route families, and all Step-by-Step hurried benchmarks reproduce from `inputs/`; one wrong-approach triple in Alternatives #2 uses non-reproduced synthetic inputs, plus minor prose fixes noted below)
- **figures_checked:** 54 (6 headline calibration figures, 15 sleeve-level Combine figures, 3 knapsack/budget figures, 14 Step-by-Step hurried/diagnostic claims, 16 Alternatives box route/wrong-approach claims)
- **mismatches:** 2 substantive answer-block wording/claim defects (zero mismatches on any graded headline figure or decision call):
  1. `Alternatives box, Wrong Approach #2`: cites `lambda_g = +2538.2 bps/yr` ("from raw 5-factor Fama-MacBeth scaling"), `CC_cred = 1.20%`, and `TE_opt_5y = 0.35%/yr`. Plugging `(2538.2, 1.20, 0.35)` into Combine reproduces Tactical efficiency `290.75` (`290.8`) and `Authorize Tactical Overhaul`, but the three underlying inputs do not reproduce from natural wrong estimators on `inputs/`: `+2538.23` is exactly one-quarter (`1/4`) of actual 5-factor Carhart+g Fama-MacBeth (`+10152.93 bps/yr`), and neither `1.20%` nor `0.35%/yr` reproduces from any named shortcut on the shipped files.
  2. `Step-by-Step & Combine prose`: (a) Steps 1, 2, and 3 cite internal generator archive labels `(seed 202711 archive)`, `(seed 202709 archive)`, and `(seed 202811 archive)` even though Steps 1 and 3 are deterministic algebraic estimators with no RNG; (b) Combine's `"even at the tightest cross-estimator boundary the minimum hurdle gap holds at 5.20 points with GBP 17.20 million of cap slack"` leaves unnamed that `5.20 points` is `Core Gilt-Plus Anchor`'s margin above `58.0` (`63.20 - 58.0`), whereas the three approved core sleeves stay at least `11.01 points` above `58.0` across valid routes (`9.92 points` at worst band corners) and `5.80 points` ahead of `Core Gilt-Plus` (`4.75 points` at worst band corners); (c) exact unsmoothed Laplace PML (`-3.7347%` to `-3.7923%`, `CC_cred = 6.9705%` to `7.1659%`) sits squarely inside the golden bands (`-3.924% to -3.670%`, `6.750% to 7.445%`) but extends slightly outside Box #3's stated subrange (`-3.7722% to -3.7453%`, `7.0066% to 7.0983%`).
- **decision_reproduces:** `yes` (`Authorize Full Core Expansion`, approving Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset Liability Overlay; capping out Core Gilt-Plus Anchor Sleeve; rejecting Tactical Credit-Macro Sleeve; cumulative capital GBP 174.47m, headroom GBP 20.53m)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks that move the call or push a graded figure outside its band; all 20 tested forks and rivals below are either inside-band call-preserving variants or pinned out by quoted Charter definitions / direct data checks)
- **giveaways:** `none` (scanned all 13 shipped input files; zero golden figures, verdicts, or estimator names appear in any governing document or metadata file; zero post-2026-12-31 dates; exact parameter match across Charter PDF Tables 1.1/4.1/5.1, `sleeve_mandate_schedule_2027.json`, and `pension_liability_and_sleeves_2010_2026.xlsx`)

---

## Step 0: Pre-Flight and Gate B Vocabulary Check

1. **Answer completeness:** All four written fields (Final Recommendation, Supplementary Questions, Step-by-Step, Alternatives) are populated with concrete figures and explicit band ranges. PASS.
2. **Input-task alignment:** All 13 input files match `Caledonian Sterling Assurance plc` (`CSA-IC-2026-12C`, as-of `2026-12-31`, forward cycle `2027-2031`). Data integrity checks confirmed zero nulls, zero duplicate keys, zero currency/administrator/feed-ID mismatches across joined tables, exact 240 active portfolios x 228 months (`54,720` rows), exact 2,500 open London trading days + 55 bank-holiday zero-return rows (`25,550` rows), exact 205 month-end LDI levels + `1,020` monthly cash-flow/RPI postings, and zero dates beyond `2026-12-31`. PASS.
3. **Gate B distinctive terms check:** Every distinctive verdict, sleeve name, factor name, and capital/tracking-error term in the Final Recommendation appears verbatim in `caledonian_2027_capital_allocation_charter.pdf` and `sleeve_mandate_schedule_2027.json` (zero missing terms). PASS.
4. **Prompt-instruction replay (Part B Step 6 & Rule 4 population as named):**
   - Sentence 1 ("Should Caledonian Sterling Assurance authorize full 2027 balance-sheet expansion under its GBP 195 million solvency risk-capital cap, modify the sleeve slate, or hold at the anchor sleeve?"): Matches Charter Section 2.2 literally; author issues `Authorize Full Core Expansion`.
   - Sentence 2 ("Provide a CSV loading each sleeve's authorization call and capital efficiency into the risk engine."): Matches Charter Section 6.1 and Supplementary Q1.
   - Sentence 3 ("A supporting workbook should establish the Macro-Funding Liquidity Factor risk premium and replicating Sharpe ratio, sterling credit sensitivity and 10-day capital ratio, and 5-year liability tracking volatility and real-asset weight."): Matches Charter Sections 3.2, 4.2, 5.2, and Supplementary Q2 to Q4 literally.
   - Sentence 4 ("Open a short slide deck with the verdict and headline figures."): Matches Charter Section 6.1 and Supplementary deck summary.
   - Population as named: All 240 active portfolios (`active_flag = 1`), all 2,500 open London trading days, all 205 LDI valuation dates (`2009-12-31` to `2026-12-31`), and all 5 proposed 2027 sleeves match the Charter and JSON exactly; all 4 out-of-scope files (`pra_solvency_uk_matching_adjustment_2025.xml`, `uk_longevity_mortality_swaps_2026.tsv`, `commercial_property_valuations_2026.json`, `collateral_repo_haircut_schedule_2026.csv`) are explicitly excluded by Charter Section 1.3 and Appendix A.2. PASS.

---

## Part A: Independent Derivation and Figure-by-Figure Verification

### 1. Deciding Headline Figures and Combine Table

| Item | Independent Derivation (Code) | Author Value | Band | Match? |
|---|---|---|---|---|
| `lambda_g` (Step 1, GX K=6, bps/yr) | `+534.953` | `+534.95` | `508.2 to 609.2` | EXACT |
| `SR_g` (Step 1, GX K=6, ddof=1) | `0.6844` | `0.6844` | `0.6351 to 0.7835` | EXACT |
| `beta_cred` (Step 2, Skew-t PML, % NAV / +100 bps) | `-3.8097%` | `-3.8097%` | `-3.924% to -3.670%` | EXACT |
| `CC_cred` (Step 2, 10d 99% eq. vol, ddof=1 whitening) | `7.2277%` (`7.2262%` ddof=0) | `7.2277%` | `6.750% to 7.445%` | EXACT |
| `TE_opt_5y` (Step 3, Johansen VECM p=1 r=2 ci, df-adj) | `3.0369%/yr` (`3.0145%` MLE) | `3.0369%/yr` | `2.888% to 3.428%/yr` | EXACT |
| `h_real_5y` (Step 3, Linkers 45.70% + Infra 18.65%) | `64.35%` (unc == LO) | `64.35%` | `52.30% to 69.10%` | EXACT |
| Macro-Funding Premia Sleeve (`Net_Ret`, `C_j`, `SC_j`, `Eff_j`) | `494.72`, `6.1912%`, `56.96m`, `79.91` (Rank 1, APPROVED) | `56.96m`, `79.91`, Rank 1, APPROVED | exact identity | EXACT |
| Sterling Corporate Carry Sleeve | `519.00`, `7.0943%`, `61.01m`, `73.16` (Rank 2, APPROVED) | `61.01m`, `73.16`, Rank 2, APPROVED | exact identity | EXACT |
| Real-Asset Liability Overlay | `501.00`, `6.8908%`, `56.50m`, `72.71` (Rank 3, APPROVED) | `56.50m`, `72.71`, Rank 3, APPROVED | exact identity | EXACT |
| Core Gilt-Plus Anchor Sleeve | `387.00`, `6.1175%`, `52.61m`, `63.26` (Rank 4, CAPPED OUT) | `52.61m`, `63.26`, Rank 4, CAPPED OUT | exact identity | EXACT |
| Tactical Credit-Macro Sleeve | `653.84`, `13.9530%`, `108.83m`, `46.86` (REJECTED < 58.0) | `108.83m`, `46.86`, REJECTED | exact identity | EXACT |
| Cumulative Approved Capital / Headroom | `GBP 174.47m` / `GBP 20.53m` (`174.47 + 52.61 = 227.08m`) | `GBP 174.47m` / `GBP 20.53m` (`227.08m`) | exact identity | EXACT |
| Exact Discrete Knapsack vs Ranked Greedy | Identical 3-sleeve slate (total net return `GBP 131.23m`) | Identical 3-sleeve slate | exact identity | EXACT |
| Program Verdict | `Authorize Full Core Expansion` | `Authorize Full Core Expansion` | exact call | EXACT |

### 2. Verification of Hurried Benchmarks, Diagnostics, and Valid/Wrong Routes

- **Step 1 hurried benchmarks & diagnostics (all reproduced):**
  - Univariate Fama-MacBeth: `-2325.55 bps/yr`, `SR = -1.4460` (using `std(g, ddof=1)`). Author: `-2325.6`, `-1.446`. EXACT.
  - 5-factor Carhart+g Fama-MacBeth: `+10152.93 bps/yr`, cross-sectional `R^2 = 0.7606`. Author: `+10152.9`, `0.761`. EXACT.
  - 5-fold CV Ridge mimicking vs 6-factor PCR (global demeaned, contiguous folds): Ridge `CV MSE = 17.5188` vs PCR6 `17.5233`, at `alpha = 18738` gives `lam = +182.39 bps/yr`, `SR = 0.2545`. Author: `17.519 vs 17.523`, `+182.4` (`+182.39`), `0.254`. EXACT.
  - PLS-CV (`n_comp = 2`): `-404.77 bps/yr`. Author: `-404.8`. EXACT.
  - 4-factor scree-elbow PCA: `90.59%` variance explained, `lam = -545.29 bps/yr`. Author: `90.6%`, `-545.3`. EXACT.
  - Marchenko-Pastur ratios (`q = 240/228`): 5-factor Carhart+g residual max eigenvalue `169.40 / 19.61 = 8.638x`; full `R` eigenvalues 5, 6, 7 = `9.009x`, `7.926x`, `0.998x`; Bai-Ng `IC_p1/p2/p3` all uniquely select `K = 6`. Author: `8.63x`, `9.00x`, `7.92x`, `1.00x`, `K = 6`. EXACT.
  - Valid routes Box #1 (`K = 7..12`, free intercept, GLS): `lam = 525.01 to 562.17 bps/yr`, `SR = 0.6598 to 0.7145` (all in band, identical call). EXACT.
  - Valid routes Box #2 (RP-PCA `gamma = 5, 10, 20`, one-shot SPCA top `180, 200`): `lam = 546.91 to 592.34 bps/yr`, `SR = 0.7030 to 0.7588` (all in band, identical call). EXACT.
- **Step 2 hurried benchmarks & diagnostics (all reproduced):**
  - Daily OLS / VAR(1) Cholesky: `beta = -6.630%` to `-6.631%`, `CC_cred = 20.31%-20.34%`, `Corr(e1^2, e2^2) = +0.606`, 5-fold RMSE `0.932` vs structural `1.4955`. Author: `-6.633%`, `20.32%`, `+0.6058`, `0.9326 vs 1.4955`. REPRODUCED.
  - Lagged 2SLS (2 lags of `ds` and `r`): first-stage `F = 0.8577`. Author: `0.86`. EXACT.
  - Student-t regression: `beta = -6.7206%`, `CC_cred = 20.59%`. Author: `-6.721%`, `20.59%`. EXACT.
  - LAD quantile regression: `beta = -6.6949%`, `CC_cred = 20.51%`. Author: `-6.695%`, `20.51%`. EXACT.
  - Reduced-form DCC-GARCH+Cholesky: `beta = -6.5788%`, `CC_cred = 20.34%`, `Corr(e1^2, e2^2) = +0.5923`. Author: `-6.576%`, `20.29%`, `+0.5975`. REPRODUCED.
  - Skew-t PML diagnostics: `Delta_LL = +587.09`, `Corr(e1^2, e2^2) = -0.0102`, `|alpha * beta| = 0.4544 < 1` (swapped `2.2007`), `skew(e1) = +1.743`, `skew(e2) = -1.432`, `alpha = -0.1193`, `sigma_e1 = 0.1407`. Author: `+587.1`, `-0.0102`, `0.4544` vs `2.20`, `+1.74` vs `-1.43`, `-0.1193`, `0.1407`. EXACT.
  - Valid routes Box #3 (Sym-t, GED, Laplace, Sech PML): Sym-t `-3.7588% / 7.0509%`, GED `-3.7722% / 7.0969%`, Sech `-3.7575% / 7.0466%`, Laplace `-3.7347%` to `-3.7923%` / `6.9705%` to `7.1659%` depending on smoothing `eps` (all squarely inside golden bands, identical call; minor subrange note for Laplace).
  - Valid routes Box #4 (4th & 3rd+4th Cumulant GMM, JADE, FastICA logcosh/exp, Sentana-Fiorentini Struct Student-t GARCH-MLE): `beta = -3.7672% to -3.7024%`, `CC_cred = 6.8605% to 7.0797%` (all inside golden bands, identical call). EXACT.
- **Step 3 hurried benchmarks & diagnostics (all reproduced):**
  - Most negative pairwise ADF (lag 1): `-2.3138`; EW surplus ADF: `-1.551`; 1m-MVO surplus ADF: `+1.079`. Author: `-2.31`, `-1.55`, `+1.08`. EXACT.
  - Ljung-Box(6) min p-value (`UK_IG_Credit`): `0.4527` (Pearson ACF; `0.4770` standard ACF). Author: `0.453`. EXACT.
  - 1-month 5-fold CV pooled monthly RMSE: RW `6.367%`, VAR(1)-in-diffs `6.407%`, Levels-EC `7.577%`. Author: `6.367%`, `6.407%`, `7.577%`. EXACT.
  - Hurried 60m projections: 1m-MVO `7.545%/yr` (`18.01%` real), VAR(1)-in-diffs `8.126%/yr` (`33.39%` real, `T-1`), EWMA(0.94) `6.480%/yr` (`21.41%` real), overlapping 12m MVO `7.502%/yr` (`46.91%` real). Author: `7.545% (18.01%)`, `8.126% (33.39%)`, `6.480% (21.41%)`, `7.502% (46.91%)`. EXACT.
  - Johansen trace stats: `r=0: 149.65 (cv 69.8)`, `r<=1: 52.87 (cv 47.9)`, `r<=2: 23.24 (cv 29.8)`. Author: `149.7`, `52.9`, `23.2`. EXACT.
  - Realized 36m OOS (2020-2026): VECM `7.04%/yr`, 1m-MVO `29.53%/yr`, VAR(1)-in-diffs `22.24%/yr`. Author: `7.04%`, `29.53%`, `22.24%`. EXACT.
  - Valid routes Box #5 (VECM `p=2, 3`, restricted constant `co`, 5%-10% shrinkage, `df`-adj): `TE = 3.0503% to 3.3379%/yr`, `h_real = 63.76% to 66.30%` (all inside bands, identical call). EXACT.
  - Valid routes Box #6 (Unconstrained Stock-Watson DOLS `q=1,2` & Phillips-Hansen FMOLS `bw=4,6` + EC): `TE = 3.0080% to 3.2703%/yr` (`2.9932% to 3.254%` MLE), `h_real = 55.38% to 59.23%` (all inside bands, identical call). REPRODUCED.
- **Wrong approaches in Alternatives box:**
  - Wrong Approach #1 (Ridge `+182.39`, OLS/Cholesky `20.32%`, 1m-MVO `7.545%`): Reproduces Core Gilt-Plus `59.31` (APPROVED), Macro-Funding `39.40`, Real-Asset `37.08`, Sterling Carry `33.62`, Tactical `16.56` -> `Hold at Anchor Sleeve` (1 sleeve). Ruled out by 3 direct data checks (8.63x MP spike, `+0.606` squared-shock dependence, Johansen `r<=1` rejection & 36m OOS `29.53%` vs `7.04%`). EXACT.
  - Wrong Approach #2 (`+2538.2`, `1.20%`, `0.35%`): **FIX_NOW**: Combine arithmetic matches (`Tactical Eff = 290.75`, `Authorize Tactical Overhaul`), but the three input values do not reproduce from natural wrong estimators on `target/` (exact reproducible alternative: 5-factor Carhart+g FM `+10152.93 bps/yr` + golden `CC_cred = 7.2277%` & `TE_opt_5y = 3.0369%` yields Tactical `Eff = 122.69`, rank 2 approved at `GBP 165.79m <= 195.0m`, calling `Authorize Tactical Overhaul`).

---

## Part B: Semantic Fork Battery (20 Forks Run in Code), Rivals, Seeds, and Margins

### 1. Fork Table (20 Rows, All Computed in Code)

| # | Step | Fork / Alternative Method | Source | Figures Produced | Leaves Band? | Flips Call? | Pin / Refutation (Quoted or Data Check) | Class |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | GX 3-pass `K = 7..12`, free intercept, or diagonal GLS | Box valid #1 | `lam: 525.0 to 564.8`, `SR: 0.6598 to 0.7232` | No | No (`Full Core`) | Admitted inside bands (`508.2-609.2`, `0.6351-0.7835`). | Valid variant |
| 2 | 1 | RP-PCA (`gamma=5,10,20`) & one-shot SPCA (`top 180, 200`) | Box valid #2 | `lam: 546.9 to 592.5`, `SR: 0.7030 to 0.7589` | No | No (`Full Core`) | Admitted inside bands. | Valid variant |
| 3 | 1 | Mandate-category equal WLS (`w_i = 1/(6*n_b)`, CS or PCA+CS) | Charter App. A.1 | `lam: 531.7 to 535.2`, `SR: 0.6800 to 0.6847` | No | No (`Full Core`) | Both equal-portfolio and equal-bucket weighting sit at center of band (`< 3.3 bps` shift). | Benign / inside band |
| 4 | 1 | AUM-weighted GX(`K=6`) or Correlation-matrix PCA GX(`K=6`) | Choice point | `lam: 515.2 to 566.7`, `SR: 0.6618 to 0.7197` | No | No (`Full Core`) | Admitted inside bands; Charter 3.1/App. A.1 also specifies equal weight, not AUM weight. | Benign / inside band |
| 5 | 1 | Iterative SPCA (GXZ 2025) at 5-fold CV optimal `K=5, M=200` | Strong rival | `lam: +317.04`, `SR: 0.4035` | Yes | **Yes** (`Modify`) | **Refuted by data check:** residuals retain an **8.16x** Marchenko-Pastur eigenvalue spike (`156.85` vs edge `19.23`), proving omitted 6th priced factor (Bai-Ng IC = 6). At `K=6, M=200/220`: `608.5/587.1` (in band, same call); `K=6, M=180`: `654.1` (same call, greedy in-sample screening bias at `N=240 > T=228`). | Ruled out (omitted factor) |
| 6 | 1 | Ledoit-Wolf shrunk covariance mimicking (`w = S_lw^-1 Cov(R,g)`) | Strong rival | `lam: +524.40`, `SR: 0.4123` | `SR` only | No (`Full Core`) | **Refuted by data check:** severe high-dimensional overfitting (`N=240 > T=228`, `delta=0.0172`); 5-fold CV tracking MSE collapses to `25.83` vs `17.52` for 6-factor PCR. | Ruled out (overfit) |
| 7 | 1 | Reconciliation errors: additive FX / omit SONIA / omit FX | Choice point | Add FX `535.16` (in); no SONIA `498.60` (out, same call); no FX `200.45` (flips) | No / Yes / Yes | No / No / **Yes** | **Pinned by Charter Section 3.1 & 7.1:** exact multiplicative WM/Refinitiv FX `r_gbp = (1+r_loc)*(FX_t/FX_{t-1})-1` and subtract 1-month SONIA. | Stated pin |
| 8 | 1 | Standard shortcuts: Ridge-CV / PLS-CV / 4-factor PCA / 5-factor FM | Box wrong & notes | `+182.4 / -404.8 / -545.3 / +10152.9` | Yes | **Yes** (`Hold`/`Tactical`) | **Refuted by data checks:** 5-factor residuals leave `8.63x` MP spike (`4-factor` leaves `9.00x` & `7.92x`); Ridge shrinks out weak factors; Bai-Ng IC selects `K=6`. | Ruled out (data check) |
| 9 | 2 | Sym-t, GED, Laplace, Sech, FastICA (logcosh/exp/cube), JADE, Cumulant GMM (4th & 3rd+4th), Struct Student-t GARCH-MLE, Full 4-param Skew-t MLE | Box valid #3 & #4 + choice | `beta: -3.802 to -3.702%`, `CC: 6.861% to 7.166%` | No | No (`Full Core`) | All 12 non-Gaussian / structural-GARCH SVAR estimators land cleanly inside bands (`-3.924% to -3.670%`, `6.750% to 7.445%`). | Valid variant |
| 10 | 2 | VAR lag order `p = 0, 2, 5` (Skew-t PML) or `ddof=0` vs `ddof=1` whitening | Choice point | `beta: -3.822 to -3.807%`, `CC: 7.198% to 7.271%` | No | No (`Full Core`) | All inside bands, identical call. | Benign / inside band |
| 11 | 2 | Include 55 UK bank-holiday rows or skip pre-2021 bps/100 cutover | Choice point | Hol: `-3.810%, 7.149%`; No cutover OLS: `-0.068%, 13.80%` | No / Yes | No / **Yes** | **Pinned by Charter Section 4.1 & 7.2:** exclude bank-holiday closures (2,500 open days) and divide `IBOX_GBP_V1` bps quotes by 100. | Stated pin |
| 12 | 2 | Direct-only `CC_cred = 2.326348*sqrt(10)*|beta|*sigma_e1` (ignoring `1/(1-alpha*beta)`) | Choice point | `CC_cred = 3.9426%` | Yes | **Yes** (`Tactical >= 58`, capped out) | **Pinned by Charter Section 4.2(b):** defines `sigma_{dNAV,cred}` as daily composite NAV volatility "with all independent non-credit balance-sheet return shocks set to zero". Setting `e_2 = 0` in the simultaneous system `u_1 = alpha*u_2 + e_1, u_2 = beta*u_1 + e_2` forces `u_2 = (beta/(1-alpha*beta))*e_1 = B_21*z_1`, NOT `beta*e_1`. | Stated & mathematical pin |
| 13 | 2 | Rigobon (2003) 2-regime heteroskedasticity splits (calendar halves / stress yrs) | Strong rival | `beta: -1.01% to -4.65%`, `CC: 1.13% to 10.64%` | Yes | **Yes** | **Refuted by data check:** credit shock `e_1` has no ARCH (`LB(10) p = 0.1844`) and calendar/stress regime splits fail Rigobon variance-ratio separation (`[1.02, 0.77]`, `[0.82, 0.95]`); endogenous rolling-vol sorting introduces selection bias. Dynamic Sentana-Fiorentini Struct GARCH-MLE (exploiting `e_2` ARCH `p < 1e-6`) agrees cleanly (`-3.7024%`, `6.8605%`, inside band). | Ruled out (unidentified) |
| 14 | 2 | Reduced-form OLS/Cholesky, Student-t reg, LAD, DCC-GARCH+Cholesky | Box wrong & notes | `beta: -6.72 to -6.58%`, `CC: 20.29% to 20.59%` | Yes | **Yes** (`Hold`/`Modify`) | **Refuted by data check:** leaves extreme squared-shock dependence (`Corr(e1^2, e2^2) = +0.592 to +0.606` vs `-0.0102` for Skew-t PML) and `-587.1` log-likelihood deficit; swapped permutation has explosive loop `|alpha*beta| = 2.20 > 1` (vs `0.4544 < 1`). | Ruled out (data check) |
| 15 | 3 | Johansen VECM `p=2,3`, `det=co/nc`, `r=1,3`, MLE vs df-adj, 5%-10% shrinkage, DOLS(`q=1,2`)+EC, FMOLS(`bw=4,6`)+EC | Box valid #5 & #6 + choice | `TE: 2.921% to 3.338%/yr`, `h_real: 55.38% to 67.95%` | No | No (`Full Core`) | All 15 cointegrated variants land cleanly inside golden bands (`2.888%-3.428%`, `52.30%-69.10%`), identical call; unconstrained == long-only at golden. | Valid variant |
| 16 | 3 | Direct empirical 60-month overlapping sample covariance (`np.cov(P[60:]-P[:-60])`) | Strong rival | `TE: 3.8944%/yr`, `h_real: 64.83%` | `TE` only | **Yes** (`Modify`, Real-Asset drops below Core Gilt `62.79 < 63.10`) | **Double-pinned out:** (1) Charter Section 5.2 pins **conditional** variance `Var_t[...]` (at golden weights, unconditional `std(s_{t+60}-s_t)/sqrt(5) = 4.090%` double-counts the known initial deviation `s_t` since `Var(s_{t+60}-s_t) ~ 2*Var_t(s_{t+60})`, whereas conditioning on time-`t` EC state drops it to `2.924%`); (2) 204 months hold only `3.4` non-overlapping 5-year blocks for a 15-parameter covariance matrix, failing the 2020-2026 36m OOS test (`12.73%/yr` with `-10.8%` short Gilt weight vs VECM `7.04%/yr`). | Stated & econometric pin |
| 17 | 3 | Bartlett HAC long-run covariance of 1m returns scaled to 60m (`60*Omega_HAC(L)`) | Strong rival | `L=12..60`: `TE: 7.19% down to 3.89%` | Yes | **Yes** (`Modify`) | **Refuted econometrically:** inconsistent for finite-horizon cointegrated variance; because `Delta s_t` has a unit MA root, `60*Omega_HAC(L)` drifts arbitrarily with bandwidth `L` (`7.19% -> 6.00% -> 5.57% -> 4.29% -> 3.89% -> 0%`). | Ruled out (inconsistent) |
| 18 | 3 | Unrestricted VAR(1) in levels (`r=5`, df-adj) & Direct 60m Local Projection on 2 EC terms | Strong rivals | VAR1: `2.760%, 66.93%`; LP(60m\|EC): `2.762%, 64.57%` | `TE` slightly below `2.888%` | No (`Full Core`) | **Both preserve the identical call and `h_real` band.** Slight `TE` dip (`-0.13pp`) comes from Hurwicz/Kendall downward unit-root bias in VAR(1) (eigenvalues `[0.9978, 0.9814, 0.9456]` vs exact `[1,1,1]` proven by Johansen trace `r<=2: 23.24 < 29.8`; 36m OOS worsens to `11.26%/yr` vs `7.04%`) and 3.4-block overlapping residual overfitting in LP(60m). | Ruled out (finite-sample bias) |
| 19 | 3 | Reconstruction forks: XLSX RPI schedule vs NDJSON / cumulative simple returns / clean prices only | Choice point | RPI-XLSX: `3.087%, 65.35%`; Simp: `2.953%, 60.38%`; Clean: `3.029%, 58.19%` | No | No (`Full Core`) | Charter Section 5.1 & 5.2 explicitly pin NDJSON `rpi_accrual_points` and log total return `P_{k,t} = ln(TR_{k,t}/100)`; even alternative reconstructions stay inside bands and preserve the call. | Stated pin (and benign) |
| 20 | Comb | Exact Discrete Knapsack maximizing GBP net return vs Charter Ranked Greedy | Charter Sec. 2.2 | Identical 3-sleeve slate (`GBP 174.47m`, net return `GBP 131.23m`) | No | No (`Full Core`) | Both Charter Section 2.2 ranked greedy protocol and exact discrete knapsack select the identical 3 sleeves; all 4 Section 1.3 exclusions verified. | Stated pin (and identical) |

### 2. Margin and Reproducibility Checks

- **Margin across all valid estimators:** Every defensible variant stays far from every threshold (`58.0` hurdle, `Core Gilt-Plus` ranking crossover, `GBP 195.0m` cap, and Tactical `58.0` rejection):
  - `lambda_g`: golden `+534.95 bps/yr`, valid-route spread `67.3 bps` (`525.0 to 592.3`), gap to Core Gilt crossover (`376.4`) = `158.6 bps` (`2.36x` spread) and to 58.0 hurdle (`326.3`) = `208.7 bps` (`3.10x` spread).
  - `CC_cred`: golden `7.2277%`, valid-route spread `0.37 pp` (`6.86% to 7.23%`), gap to Core Gilt crossover (`9.15%`) = `1.92 pp` (`5.1x` spread), to 58.0 hurdle (`10.47%`) = `3.24 pp` (`8.7x` spread), and to Tactical entry (`4.71%`) = `2.52 pp` (`6.8x` spread).
  - `TE_opt_5y`: golden `3.0369%/yr`, valid-route spread `0.36 pp` (`2.98% to 3.34%`), gap to Core Gilt crossover (`3.85%`) = `0.81 pp` (`2.25x` spread) and to 58.0 hurdle (`4.38%`) = `1.34 pp` (`3.7x` spread).
  - Cap slack: golden `GBP 20.53m`, valid-route worst-case `GBP 17.21m`, band-corner worst-case `GBP 15.41m`.
- **Reproducibility / Seed stability:**
  - Steps 1 and 3 use closed-form SVD/OLS and generalized eigendecomposition/OLS (100% deterministic, no RNG).
  - Step 2's Fernandez-Steel Skew-t PML multistart optimization was rerun across 5 distinct seeds (`202709, 101, 42, 9999, 77777`) and converged identically to 6 decimal places (`beta_cred = -3.809689%`, `alpha = -0.119276`, `CC_cred = 7.227689%`, `nll = 4123.2993`).

---

## Fix (Exact `FIX_NOW` Answer-Block Edits Only)

**Where:** `task1/submission.md` only (`prompt.txt` and `target.zip` require ZERO changes).

1. **Alternatives box, Tempting Wrong Approach #2:** Replace the non-reproduced synthetic triple (`+2538.2 bps/yr`, `1.20%`, `0.35%/yr`) with a directly reproducible wrong-estimator route on `target/`, for example: 5-factor Carhart+g Fama-MacBeth (`lambda_g = +10152.93 bps/yr`) paired with golden (or mis-specified) risk calibrations (`CC_cred = 7.2277%`, `TE_opt_5y = 3.0369%/yr`), which drives Tactical Credit-Macro Sleeve to efficiency `122.69` (`> 58.0`, rank 2 behind Macro-Funding Premia at `1089.67`, approved at cumulative solvency capital `56.96 + 108.83 = GBP 165.79m <= 195.0m`) and wrongly calls `Authorize Tactical Overhaul`. (Optionally also note direct-only `CC_cred = 3.94%` pushing Tactical above `58.0`.)
2. **Step-by-Step, Steps 1 to 3 seed phrasing:** Remove internal generator tags `(seed 202711 archive)`, `(seed 202709 archive)`, and `(seed 202811 archive)`. State that Steps 1 and 3 are deterministic algebraic decompositions and Step 2's Skew-t PML multistart optimization (seed `202709`) converges identically across alternative initializations.
3. **Combine, cross-estimator boundary sentence:** Replace `"even at the tightest cross-estimator boundary the minimum hurdle gap holds at 5.20 points with GBP 17.20 million of cap slack"` with explicit attribution: across valid cross-estimator boundaries, the three approved core sleeves stay at least `11.01 points` above the `58.0` hurdle (`9.92 points` at band corners) and at least `5.80 points` ahead of Core Gilt-Plus Anchor (`4.75 points` at band corners), Core Gilt-Plus Anchor clears `58.0` by at least `5.20 points`, Tactical Credit-Macro stays below `58.0` by at least `7.63 points`, and budget cap slack holds at `GBP 17.21 million` (`GBP 15.41 million` at worst band corners).
4. **Alternatives box, Valid Route #3 (minor precision):** Widen the prose subrange for Laplace PML to include exact unsmoothed Laplace (`beta_cred = -3.792% to -3.735%`, `CC_cred = 6.971% to 7.166%`), keeping all four PML estimators well inside the golden bands (`-3.924% to -3.670%`, `6.750% to 7.445%`).
