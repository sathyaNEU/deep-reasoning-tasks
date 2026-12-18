In-house replay of the platform's Holistic Audit v6, 2026-12-18; prompt.txt fce2ac3028a41a471c0b74d77b21276c, target.zip f28ed41f46a69b69c0b47c912db19c42, submission.md a3c6018de5c22dbf2d59f6cf124b8440; pair runs/run1.md (md5 ea694c27eedd92ae070f2047bb83fd14), Run 2 omitted (single-response mode per v6 No-output rule); the runs' files supplied: no

## Output

- **verdict:** passed
- **score:** 5
- **failed_checks:** none

### summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.10, Run 2 n/a (omitted per No-output rule), mean 0.10, passed (below 0.50; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: passed

### Step 0: Pre-flight
- **Answer present:** Passed. Final recommendation, supplementary answers, step-by-step solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and alternatives box (6 valid routes, 2 tempting wrong approaches) are all populated with computed figures. Zero template closeout boilerplate (`F1`/`F2`/`F3`, drop-one lattice, Cartesian grid) appears anywhere in `submission.md`.
- **Inputs belong to this task:** Passed. All 13 input files in `inputs/` belong to Caledonian Sterling Assurance plc (`CSA-IC-2026-12C`, as-of 2026-12-31, 2027-2031 allocation cycle). Zero giveaways found across all 13 files.
- **Usable runs & environment note:** Single-response mode (`runs/run1.md`, 22,339 chars, 0 deliverable files supplied; Run 2 omitted per v6 No-output rule). Per audit instructions, Run 1 is graded from its response alone (noting that deliverable files were not supplied; every content criterion also fails purely on analytical substance). Note that `holistic.py` emitted an operational warning that `pipeline.json` does not record `prompt_rewritten`; confirm author-voice rewrite status before platform upload.

### figures_checked
- **Program verdict & approved 2027 sleeve slate:** Our value: `Authorize Full Core Expansion`, approving 3 of 5 sleeves (`Macro-Funding Premia Sleeve` Eff 79.91 / SC GBP 56.96m / Rank 1; `Sterling Corporate Carry Sleeve` Eff 73.16 / SC GBP 61.01m / Rank 2; `Real-Asset Liability Overlay` Eff 72.71 / SC GBP 56.50m / Rank 3; cumulative capital GBP 174.47m, headroom GBP 20.53m under GBP 195.0m cap), capping out `Core Gilt-Plus Anchor Sleeve` (Eff 63.26 / SC GBP 52.61m / Rank 4; 174.47 + 52.61 = 227.08m > 195.0m), and rejecting `Tactical Credit-Macro Sleeve` (Eff 46.86 < 58.0 / SC GBP 108.83m). Exact discrete knapsack maximizing net GBP return (GBP 131.23m) selects the identical 3-sleeve slate. Author's value: exact match across verdict, all 5 sleeve schedules, cumulative capital, headroom, and knapsack check. **agree**
- **lambda_g (Annualized Macro-Funding Liquidity Factor risk premium, 2008-01 to 2026-12):** Our value (Giglio-Xiu 3-pass SVD/OLS at K = 6 selected by Bai-Ng IC1/IC2/IC3 and Marchenko-Pastur edge 9.00x / 7.92x / 1.00x across 240 portfolios x 228 months): `+534.95 bps/yr` (exact `534.9502`; Appendix A.1 category-weighted variants give `+535.20` and `+531.71 bps/yr`, differing by <= 0.61%). Author's value: `+534.95 bps/yr` (band 508.2 to 609.2). **agree**
- **SR_g (Investable replicating-portfolio annualized Sharpe ratio, 2008-01 to 2026-12):** Our value: `0.6844` (category-weighted variants `0.6847` and `0.6800`). Author's value: `0.6844` (band 0.6351 to 0.7835). **agree**
- **beta_cred (Direct 1-day sterling credit-spread sensitivity, 2017 to 2026, 2,500 open London days):** Our value (multistart Fernandez-Steel Skew-t PML on whitened VAR(1) innovations; all 8 initializations converge identically to 6 decimals; dLL = +587.09 vs Gaussian; corr(e1^2, e2^2) = -0.0102; loop stability |alpha * beta| = 0.4544 < 1 vs 2.20 swapped; skew +1.74 vs -1.43): `-3.8097%` of NAV per +100 bps (exact `-3.809679%`, alpha = `-0.119276`, sigma_e1 = `0.140704`). Author's value: `-3.8097%` (band -3.924% to -3.670%). **agree**
- **CC_cred (2027 10-day 99% credit-shock solvency capital ratio):** Our value: `7.2277%` of NAV (ddof=1 whitener `7.227656%`; ddof=0 `7.226210%`). Author's value: `7.2277%` (band 6.750% to 7.445%). **agree**
- **TE_opt_5y (Optimal 5-year annualized liability-surplus tracking-error volatility, 2010 to 2026):** Our value (rank-2 Johansen VECM(p=1) on 205 compounded total-return log indices; trace 149.65 > 69.8, 52.87 > 47.9, 23.24 < 29.8; 60-month moving-average forecast-error covariance): `3.0369%/yr`. Author's value: `3.0369%/yr` (band 2.888% to 3.428%/yr). **agree**
- **h_real_5y (Optimal 5-year combined real-asset hedge weight):** Our value: `64.35%` (exact `64.3497%`: 45.70% UK Index-Linked Gilts + 18.65% UK Core Infrastructure; nominal weights 22.25% UK Long Gilts + 13.40% UK IG Credit, strictly interior positive). Author's value: `64.35%` (band 52.30% to 69.10%). **agree**
- **Verification of author's shortcut, valid-route, and wrong-approach claims:** Every valid route in Alternatives 1 through 6 and every hurried benchmark reproduces in code (Step 1: univariate FM -2325.6 / SR -0.518 & -1.446, 5F-FM +10152.9 / R^2 0.761 / residual MP spike 8.63x, PLS-CV -404.8, 4-factor PCA -545.3 / 90.6% var, Ridge-CV MSE 17.518 vs 17.523 for 6-factor PCR and +169.2 to +182.4 bps/yr across fine vs coarse alpha grids; Step 2: OLS -6.631% / 20.34%, VAR(1) Cholesky -6.630% / 20.31% / corr(e1^2, e2^2) +0.606, 2SLS lag F = 0.86, Student-t reg -6.721% / 20.59%, LAD -6.695% / 20.51%, DCC-GARCH+Cholesky -6.579% / 19.97% / +0.592; Step 3: pairwise ADF min -2.31, EW/1m-MVO spread ADF -1.55/+1.08, Ljung-Box(6) min p = 0.477 [author 0.453, both deep white noise], 1-month CV RW 6.38% < VAR-diff 6.41% < Levels-EC 7.69%, 1m-MVO 7.545% / 18.01%, VAR-diff 8.11% / 33.39%, EWMA 6.480% / 21.41%, 12m-MVO 7.502% / 46.91%, overlapping 60m MVO 3.8944% / 64.83% with 48.94% time-t cointegrating variance share and 13.59% vs 3.95% 60m OOS TE, 36m OOS TE 7.04% VECM vs 29.53% 1m-MVO and 22.24% VAR-diff; Combine wrong-approach outcomes: Hold at Anchor Sleeve at 39.40/33.62/37.08 vs Anchor 59.31, Authorize Tactical Overhaul at Macro 1089.67 / Tactical 122.69 / GBP 165.79m, Modify Expansion Slate at Real-Asset 62.79 < Anchor 63.10 / GBP 170.97m). All internal checks pass.

### alternatives_table
All 18 fork rows below were executed in Python on the unpacked `inputs/` files:

| # | Alternative / Fork | Source | Computed Figure(s) & Call | Pin (Quoted) or Valid-Route Result | Convention Class |
|---|---|---|---|---|---|
| 1 | Step 1: Giglio-Xiu 3-pass at K = 7..12, free intercept, or diagonal GLS | box valid route #1 | lambda_g +525.01 to +562.17 bps/yr, SR_g 0.6598 to 0.7145; Authorize Full Core Expansion | Valid route; reaches author's call inside golden bands | n/a |
| 2 | Step 1: Equal-category weighting per Appendix A.1 (unw PCA + cat WLS; cat PCA + cat WLS) | box valid route #1 / choice point | lambda_g +535.20 / +531.71 bps/yr, SR_g 0.6847 / 0.6800; Authorize Full Core Expansion | Valid route; Charter Appendix A.1 ("All six categories carry equal cross-sectional weight"); moves GX by <= 0.61%, well inside bands | stated (both in band) |
| 3 | Step 1: Lettau-Pelger RP-PCA (gamma = 5, 10, 20) or Supervised PCA (top 180/200) | box valid route #2 | lambda_g +546.91 to +592.46 bps/yr, SR_g 0.7030 to 0.7589; Authorize Full Core Expansion | Valid route; reaches author's call inside golden bands | n/a |
| 4 | Step 1: Hybrid 4 observed Carhart + 2 residual PCs (3-pass); or AUM-weighted GX K=6 | you / choice point | Hybrid +536.18 (SR 0.6879); AUM-WLS +546.92 (SR 0.6975); Authorize Full Core Expansion | Valid route; reaches author's call inside golden bands | n/a |
| 5 | Step 1: 5-factor Carhart + funding Fama-MacBeth (cat-weighted Run 1; unweighted) | run 1 / box wrong #2 | Cat-WLS +10,187.60 bps/yr, SR 2.4516 (unw +10,152.93, SR 2.4634); alone flips to Authorize Tactical Overhaul (with Run 1 Step 2/3: Modify Expansion Slate) | PINNED by data diagnostic & standard practice: 5-factor residuals leave an 8.63x Marchenko-Pastur eigenvalue spike (second spike 7.66x) vs 1.00x at K = 6; Bai-Ng IC1/IC2/IC3 unanimously select K = 6; omitting two priced latent factors correlated with g causes 19x OVB | forced |
| 6 | Step 1: CV-tuned Ridge mimicking, PLS-CV, 4-factor scree PCA, univariate FM, or 7-factor direct FM [g, 4 BM, 2 res PCs] | box wrong #1 / notes / you | Ridge +169.2 to +182.4 (SR 0.24-0.25), PLS -404.8, 4-PCA -545.3, Uni-FM -2325.6 -> Hold at Anchor / Modify; 7F direct FM +400.99 (SR 0.1852) | PINNED by data diagnostics & standard practice: 4-PCA omits 9.00x and 7.92x MP spikes; g has 76.4% pure measurement noise (R^2 on 6 factors = 0.2362), causing Ridge shrinkage and weak-factor collapse in 7F direct FM (only 6.2% of portfolios have |t(beta_g)| > 1.96 vs 5.0% pure null) | forced |
| 7 | Step 1: Omitting FX translation, SONIA subtraction, or DEC-to-PCT unit scaling (or additive FX) | choice point | No FX +200.45 (SR 0.2715); No SONIA +498.60; Raw -462.03; Additive FX +535.16 (in band) | PINNED by Charter Section 3.1 & 7.1 ("exact multiplicative WM/Refinitiv 16:00 London month-end spot FX rates... subtract the matching month's 1-month SONIA risk-free rate") | stated |
| 8 | Step 2: Symmetric Student-t, GED, Exact/Smoothed Laplace, or Hyperbolic-Secant PML | box valid route #3 | beta_cred -3.7747% to -3.7453%, CC_cred 7.0066% to 7.1067%; Authorize Full Core Expansion | Valid route; reaches author's call inside golden bands | n/a |
| 9 | Step 2: JADE, 3rd+4th Cumulant GMM, FastICA (logcosh/Gaussian), Sentana-Fiorentini GARCH-t MLE, VAR(0) FS Skew-t PML | box valid route #4 / choice point | beta_cred -3.8221% to -3.7014%, CC_cred 6.8588% to 7.2705%; Authorize Full Core Expansion | Valid route; reaches author's call inside golden bands | n/a |
| 10 | Step 2: Daily OLS, VAR(1) Cholesky (credit first), Student-t reg, LAD, DCC-GARCH + Cholesky | run 1 / box wrong #1 | OLS -6.6311% / 20.3351% (Run 1); Cholesky -6.630% / 20.31%; t-reg -6.721% / 20.59%; LAD -6.695% / 20.51%; DCC -6.579% / 19.97%; flips Sterling Carry below 58.0 (Modify / Hold) | PINNED by Charter Section 4.2(a)-(b) ("holding independent non-credit balance-sheet return shocks fixed"; "attributable exclusively to standalone sterling corporate credit-funding spread shocks (with all independent non-credit balance-sheet return shocks set to zero)") AND data diagnostics: OLS/Cholesky/DCC residuals retain corr(e1^2, e2^2) = +0.606 / +0.592 vs -0.0102 for Skew-t PML (+587.09 LL gain) with loop stability |alpha*beta| = 0.4544 < 1 | stated & forced |
| 11 | Step 2: Partial-equilibrium CC_cred = 2.326348 * sqrt(10) * |beta| * sigma_e1 (ignoring 1/(1 - alpha*beta) feedback) | choice point | CC_cred 3.9434%; still approves identical 3-sleeve slate (Authorize Full Core Expansion, Tactical capped out at Eff 61.75) but moves CC_cred outside band | PINNED by exact algebra of Charter Section 4.2(b): setting e2 = 0 in the simultaneous system ds = alpha*r + e1, r = beta*ds + e2 uniquely implies r = [beta / (1 - alpha*beta)] * e1; omitting 1/(1 - alpha*beta) violates the equilibrium spread equation | stated & forced |
| 12 | Step 2: Keeping 82 UK bank holidays or omitting pre-2021-01-04 IBOX_GBP_V1 bps/100 cutover | choice point | Keep holidays (OLS) CC 20.01%; ignore V1 cutover beta -0.0674% | PINNED by Charter Section 4.1 & 7.2 ("UK bank-holiday closures... are excluded"; "all pre-cutover basis-point quotes must be divided by 100") | stated |
| 13 | Step 3: Johansen VECM (p = 2 or 3, restricted constant, 5%-10% residual shrinkage, MLE /T cov, rank r = 1 or r = 3) | box valid route #5 / choice point | TE_opt_5y 2.9495% to 3.3685%/yr, h_real_5y 62.83% to 68.14%; Authorize Full Core Expansion | Valid route; all variants reach author's call inside golden bands | n/a |
| 14 | Step 3: Stock-Watson DOLS (q = 1, 2; unconstrained & long-only) or Phillips-Hansen FMOLS (bw = 4, 6) + error-correction dynamics | box valid route #6 | TE_opt_5y 3.0080% to 3.2703%/yr (2.9781% to 3.2602% MLE), h_real_5y 55.38% to 59.23%; Authorize Full Core Expansion | Valid route; reaches author's call inside golden bands | n/a |
| 15 | Step 3: 1-month i.i.d. MVO (Run 1), VAR(1)-in-differences, EWMA, overlapping 12-month MVO | run 1 / box wrong #1 | 1m-MVO 7.5449% / 18.01% (Run 1); VAR-diff 8.11% / 33.39%; EWMA 6.480% / 21.41%; 12m-MVO 7.502% / 46.91%; flips Real-Asset below 58.0 (Modify / Hold) | PINNED by Johansen cointegration test (trace 149.65 > 69.8, 52.87 > 47.9; stationary roots 0.739 & 0.824, half-lives 2.3 & 3.6 mo) and OOS tracking error: 36m OOS 7.04%/yr (VECM) vs 29.53% (1m-MVO) and 22.24% (VAR-diff); 60m OOS 3.95% vs 32.49% and 24.70% | forced |
| 16 | Step 3 (SF11 Fork): Unconditional 145-overlapping-60-month empirical MVO or Newey-West/Bartlett long-run variance of dP (bw 6..60) | box wrong #2 / notes / you | Overlap-60m TE 3.8944%/yr, h_real 64.83% -> drops Real-Asset (62.79) below Anchor (63.10), flipping to Modify Expansion Slate; Newey-West bw 6..60 gives TE 8.09% down to 3.888%/yr | EXPLICITLY PINNED by Charter Section 5.2 (SF11): conditional variance notation Var_t[...] AND verbatim prose: "TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the balance-sheet position at 31 December 2026, not the historical spread of past 5-year windows." Corroborated by data: time-t cointegrating errors explain 48.94% of 145-window surplus variance; only 3 non-overlapping 5-year blocks exist (rank-2 singular cov); 60m OOS TE triples to 13.59% vs 3.95% (VECM). Run 1 itself cited this exact sentence to reject overlap-60m yet still missed Step 3 analytically | stated & forced |
| 17 | Step 3 (Strongest Unlisted Rival): Unrestricted VAR(1) in levels (full rank r = 5, ignoring 3 unit roots) | you | TE_opt_5y 2.7604%/yr, h_real_5y 66.93%; call STILL Authorize Full Core Expansion (Tactical Eff 48.45 < 58.0), though TE sits 0.128% below lower band | PINNED by Johansen trace (r <= 2 accepted: 23.24 < 29.8, 8.34 < 15.5, 0.03 < 3.84) and standard unit-root econometrics: unrestricted OLS VAR(1) suffers Hurwicz/Kendall downward bias on the 3 unit roots ([0.998, 0.981, 0.946] vs [1,1,1]), inducing an explosive training root (1.0207) and tripling 60m OOS TE to 11.98%/yr vs 3.95%/yr (VECM) | forced |
| 18 | Step 3 & Combine: Clean-price-only LDI indices (omitting coupon/RPI resets); or discrete knapsack vs sequential ranking | choice point | Clean-price VECM TE 3.0513%, h_real 58.19% (in band, same call); discrete knapsack selects exact identical 3-sleeve slate (GBP 174.47m) | PINNED by Charter Section 5.1 (total-return compounding identity) and Section 2.2 Step C (sequential rank approval under GBP 195.0m cap) | stated |

**Alternatives box status:** Filled and complete (6 valid routes covering every step's legitimate estimator family, all reproducing inside bands on the golden call; 2 tempting wrong approaches covering every major shortcut including Run 1's methods and the SF11 overlapping-60m fork, all backed by verified data checks and quoted Charter pins).

### prompt_instructions
1. *"Should Caledonian Sterling Assurance go ahead with full 2027 balance-sheet expansion under its GBP 195 million risk-capital cap, modify the mix of sleeves, or hold at the anchor sleeve?"* Literal solver evaluates the five proposed sleeves under the GBP 195.0m cap and 58.0 hurdle per the Charter and commits to one formal program verdict. Author's answer commits to `Authorize Full Core Expansion` under the GBP 195.0m cap. **Match.**
2. *"For the January allocation vote, a short slide deck should open with your recommendation, alongside a workbook that checks the sleeve returns and risk assumptions before funds are committed."* Literal solver produces an IC slide deck opening on slide 1 with the verdict, approved slate, budget use, and six calibration figures, plus a formula-linked workbook validating sleeve returns and risk assumptions. Author's answer matches exactly (`caledonian_2027_ic_briefing.pptx` and `caledonian_2027_capital_allocation.xlsx`). **Match.**
3. *"Once the mix is set, the risk engine needs a CSV with each sleeve's approval status to load 2027 limits."* Literal solver delivers a CSV with one row per sleeve carrying approval status and Charter Section 6.1 capital/efficiency fields. Author's answer matches exactly (`caledonian_2027_sleeve_approvals.csv`). **Match.**

### margin
- **Step 1 (`lambda_g`):** Golden `+534.95 bps/yr`; defensible variants `[525.01, 592.46]` (spread `67.45`). Nearest decision line: Macro drops below Anchor at `376.41 bps/yr` (gap `148.60 bps/yr` = `2.20x` spread; Tactical hurdle at `1947.91 bps/yr`). **clear**
- **Step 2 (`CC_cred`):** Golden `7.2277%`; defensible variants `[6.8545%, 7.2705%]` (spread `0.4160%`). Nearest decision line: Sterling Carry drops below Anchor at `9.2827%` (gap `2.0122%` = `4.84x` spread; Tactical hurdle at `4.7111%`). **clear**
- **Step 3 (`TE_opt_5y`):** Golden `3.0369%/yr`; author valid routes `[2.9781%, 3.3379%]` (spread `0.3598%`; full battery incl. rank-3 & 10% shrink `[2.9495%, 3.3685%]`, spread `0.4190%`). Nearest decision line: Real-Asset Overlay drops below Anchor at `3.8643%/yr` (gap from golden `0.8274%` = `2.30x` spread; gap from highest shrinkage variant `3.3379%` / `3.3685%` = `0.5264%` / `0.4958%`, or `1.46x` / `1.18x` spread; Real-Asset hurdle at `4.3804%`). Across the entire 3D Cartesian product of all valid routes (and even all rubric bands), zero variants cross any threshold: every core sleeve stays >= 11.01 pts above 58.0, Anchor >= 5.21 pts above 58.0, Tactical >= 8.81 pts below 58.0, and capital headroom >= GBP 17.41m. **clear (upper-tail shrinkage edge on Step 3 noted as thin note under improve)**

### reproducibility
- **no random step** (Steps 1 and 3 are closed-form SVD/OLS and generalized eigendecomposition; Step 2 continuous multistart BFGS optimization converges identically to 6 decimal places across all 8 tested starting angles `[-0.8, -0.4, 0.0, 0.3, 0.6, 0.9, 1.2, 1.5]`).

### result_map
- `R1`: Macro-Funding Liquidity Factor annualized cross-sectional risk premium (`lambda_g`) and replicating-portfolio Sharpe ratio (`SR_g`) across 240 portfolios x 228 months | Author label: `Independent step 1` | hard: `yes` | depends_on: `none` | weight share: `25%`
- `R2`: Direct 1-day sterling credit-spread sensitivity (`beta_cred`) and 10-day 99% equilibrium credit-shock solvency capital (`CC_cred`) across 2,500 open London days | Author label: `Independent step 2` | hard: `yes` | depends_on: `none` | weight share: `25%`
- `R3`: Optimal 5-year annualized liability-surplus tracking-error volatility (`TE_opt_5y`) and combined real-asset hedge weight (`h_real_5y`) across 205 month-end LDI valuations | Author label: `Independent step 3` | hard: `yes` | depends_on: `none` | weight share: `25%`
- `Combine` -> `REC`: Charter Section 2.1-2.2 non-additive sleeve capital/efficiency combination over `sleeve_mandate_schedule_2027.json` feeding the single program authorization recommendation (`Authorize Full Core Expansion`, `15%`).
- **Pair tests:**
  - `R1 vs R2`: Disjoint primary files (monthly 240-portfolio equity SQLite/CSV/TSV vs daily 10-sleeve London credit CSV/TSV), distinct economic quantities, and distinct failure modes (omitted latent factors + noisy factor vs simultaneous bidirectional feedback); a solver who runs Giglio-Xiu in R1 can still run daily OLS in R2, and vice versa.
  - `R1 vs R3`: Disjoint primary files (monthly equity panel 2008-2026 vs monthly LDI clean-price XLSX + coupon/RPI NDJSON 2009-2026), distinct economic quantities, and distinct failure modes (latent-factor pricing vs multivariate cointegration); solving R1 does not help R3, and vice versa.
  - `R2 vs R3`: Disjoint primary files (daily sterling credit/sleeves 2017-2026 vs monthly LDI indices 2009-2026), distinct economic quantities, and distinct failure modes (non-Gaussian structural ICA/PML vs Johansen VECM 60-month horizon covariance); solving R2 does not help R3, and vice versa.
- **Independent steps count:** `3 independent steps, 3 hard`.
- **One main recommendation:** Yes (`Authorize Full Core Expansion` vs `Modify Expansion Slate`, `Hold at Anchor Sleeve`, or `Authorize Tactical Overhaul`).
- **One-insight sentence:** *"Control for the two omitted latent factors and 76.4% factor measurement error via three-pass latent-factor pricing"* (rescues only Step 1 = `25%` of rubric; `2^3` counterfactual verification proves no single step or even any pair of two steps yields the golden call without the third, and even naming the mechanism inside any step still requires non-trivial multi-record econometric estimation).

### insight_type
- **none** (all three hard steps rest on genuine econometric method selection on reconciled data; zero planted defects, decoys, rule-application shortcuts, shallow hidden factors, data-semantics lotteries, or replays).

### fairness_table

| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.00% (beta_cred lower side; CC_cred upper side 3.01%; all others >= 4.90%) |
| Linked bands agree by arithmetic | yes |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

### run_scores
- **Run 1:** `0.10` (`10 / 100`: `0 / 90` content, `10 / 10` instruction following assumed). Graded from final response (`runs/run1.md`) alone because deliverable files were not supplied; every single content criterion also fails purely on analytical substance.
- **Run 2:** `n/a` (omitted under single-response / v6 No-output rule).
- **Mean of usable runs:** `0.10` across `1` usable run (`gate rests on one run, thin evidence`). Passes the `< 0.50` difficulty gate by `0.40` (40 percentage points).
- **Instruction-following points assumed:** `10` (10 items at 1 point each).
- **Shape:** Weight earned by neither usable run = `90` (Items 1-7 across Rec, R1, R2, R3); weight earned by usable run = `10` (IF assumed); highest run score = `0.10`.
- **Criteria graded from files:** None (`run1_files/` empty; all content criteria graded from Run 1's response text and confirmed failed on substance).
- **Run 1 first-break label:** `method_shortcut` across all three independent steps. Evidence: Run 1 reconciled all raw data cleanly, excluded all four out-of-scope files, and obeyed Charter Section 5.2's `SF11` pin verbatim (explicitly rejecting overlapping 60-month windows), yet ran (1) category-weighted 5-factor Carhart + funding Fama-MacBeth (`+10,187.60 bps/yr`, `SR 2.4516`), (2) reduced-form daily OLS (`-6.6311%`, `20.3351%`), and (3) 1-month i.i.d. MVO (`7.5449%/yr`, `18.01%`), issuing `Modify Expansion Slate`. Noticed the deciding issue: `no` (on all three steps).

### lost_points
**Run 1 (failed all 7 content criteria, losing 90 points):**
- Item 1 (`15 pts`, `Rec`): Committed to `Modify Expansion Slate` (approving Macro-Funding Premia and Core Gilt-Plus Anchor while rejecting Sterling Corporate Carry, Real-Asset Liability Overlay, and Tactical Credit-Macro; quoted in `runs/run1.md` Recommendation & Final answers) instead of `Authorize Full Core Expansion` (deliverable files also not supplied).
- Item 2 (`13 pts`, `R1`): Reported `lambda_g = +10,187.60 bps/yr` (from category-weighted 5-factor Carhart + funding Fama-MacBeth in `runs/run1.md`), outside `+508.2 to +609.2 bps/yr`.
- Item 3 (`12 pts`, `R1`): Reported `SR_g = 2.4516` (`runs/run1.md`), outside `0.6351 to 0.7835`.
- Item 4 (`13 pts`, `R2`): Reported `beta_cred = -6.6311%` of NAV per +100 bps (from daily OLS in `runs/run1.md`), outside `-3.924% to -3.670%`.
- Item 5 (`12 pts`, `R2`): Reported `CC_cred = 20.3351%` of NAV (`runs/run1.md`), outside `6.750% to 7.445%`.
- Item 6 (`13 pts`, `R3`): Reported `TE_opt_5y = 7.5449%/yr` (from 1-month i.i.d. MVO in `runs/run1.md`), outside `2.888% to 3.428%/yr`.
- Item 7 (`12 pts`, `R3`): Reported `h_real_5y = 18.0051%` (`runs/run1.md`), outside `52.30% to 69.10%`.

### must_fix
none

### improve
1. **Step 3 upper-tail margin-to-spread note:** Every defensible Step 3 cointegration estimator stays strictly below the `3.8643%/yr` Anchor crossover (zero flips), and the golden estimate (`3.0369%`) sits `2.30x` variant spread below the line, but the highest shrinkage variant (`3.3379%` / `3.3685%`) has a `0.53%` / `0.50%` gap (`1.46x` / `1.18x` spread). Keeping this documented is good practice; no fix is required.
2. **Constituent daily sleeve correlation realism:** Pairwise correlations among the 10 constituent sleeves in `daily_sterling_credit_and_sleeves_2017_2026.csv` reach `0.991` (with `R^2` up to `0.992` on the fixed-weight composite). This does not affect or leak Step 2 (which models the aggregate composite vs credit spreads at `r = -0.948`), but slightly higher idiosyncratic sleeve noise would improve raw texture if ever regenerated.
3. **Operational capture before submission:** Confirm author-voice rewrite status (`prompt_rewritten` warning from `holistic.py`), save Run 1's exported deliverable files under `run1_files/` if available, and optionally archive a second platform run so the difficulty gate rests on a pair rather than one run.

### reasoning
All four parts of Holistic Audit v6 pass cleanly with score 5. In Part A, every headline calibration figure, sleeve schedule, knapsack check, valid-route bound, and hurried-benchmark claim reproduces from the 13 shipped input files to full precision. In Part B, all 18 forks tested in code confirm determinism is pinned: every defensible latent-factor pricing, non-Gaussian/structural-GARCH identification, and cointegration/error-correction estimator lands inside the rubric bands and issues `Authorize Full Core Expansion`, while Charter Section 5.2's `SF11` pin cleanly eliminates overlapping historical 5-year windows and unconditional spectral variance without leaking VECM or weakening Step 3. In Part C and Part D, the task rests on three genuinely independent, all-hard econometric steps (25/25/25 + 15 Rec + 10 IF) with zero error cancellation in the `2^3` counterfactual matrix; post-SF11 Run 1 cleared all data reconciliation and Charter exclusions, obeyed `SF11` verbatim, and failed all three hard steps plus the recommendation purely on analytical method shortcuts, scoring `0.10` (well below `0.50`, though resting on one run).

### feedback
Your task passes all quality, correctness, determinism, independence, and difficulty checks with a top score of 5. Every calibration figure, sleeve calculation, and alternative route reproduces from the shipped inputs, Charter Section 5.2's forward-horizon clarification cleanly rules out overlapping historical windows without hinting the cointegration method, and the solver run missed all three independent analytical steps for genuine methodological reasons (scoring 0.10). No changes are required before submission.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends Authorize Full Core Expansion (approving Macro-Funding Premia, Sterling Corporate Carry, and Real-Asset Liability Overlay; capping Anchor; rejecting Tactical) in deck, workbook, CSV. | 15 | Rec | Fail | n/a |
| 2 | Reports annualized Macro-Funding Liquidity Factor cross-sectional risk premium (lambda_g) between +508.2 and +609.2 bps/yr in workbook and deck. | 13 | 1 | Fail | n/a |
| 3 | Reports investable replicating-portfolio annualized Sharpe ratio (SR_g) between 0.6351 and 0.7835 in workbook and deck. | 12 | 1 | Fail | n/a |
| 4 | Reports direct 1-day sterling credit-spread sensitivity (beta_cred) between -3.924% and -3.670% of NAV per +100 bps in workbook and deck. | 13 | 2 | Fail | n/a |
| 5 | Reports 2027 10-day 99% credit-shock solvency capital ratio (CC_cred) between 6.750% and 7.445% of NAV in workbook and deck. | 12 | 2 | Fail | n/a |
| 6 | Reports optimal 5-year annualized liability-surplus tracking-error volatility (TE_opt_5y) between 2.888% and 3.428%/yr in workbook and deck. | 13 | 3 | Fail | n/a |
| 7 | Reports optimal 5-year combined real-asset hedge weight (h_real_5y) between 52.30% and 69.10% in workbook and deck. | 12 | 3 | Fail | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.10 | n/a |

Stumped Run 1: items 1, 2, 3, 4, 5, 6, 7 (steps Rec, 1, 2, 3).
Run 1 got right: IF items only (10/10 assumed).

### House Gates A-H Summary
- **Gate A (Correctness & grain):** PASS. All 6 headline figures, 5 sleeve rows, knapsack check, 6 valid routes, and hurried benchmarks reproduce at exact grain.
- **Gate B (Grounded facts & vocabulary):** PASS. Every threshold, formula, exclusion, reconciliation rule, and recommendation term is explicitly present in the Charter PDF and `sleeve_mandate_schedule_2027.json`; zero external dependencies.
- **Gate C (Uniquely forced & margin robustness):** PASS. All defensible estimator families across all 3 steps stay inside bands and on `Authorize Full Core Expansion`; `SF11` closes overlapping 60-month windows cleanly.
- **Gate D (Analytical hardness, not semantics):** PASS. Run 1 cleared all data cleaning and Charter rules (including `SF11`) and failed purely on econometric modeling across all 3 independent steps.
- **Gate E (Prompt pins decision, silent on method):** PASS. Decision, GBP 195m cap, and deliverables by type are pinned; methods, files, and steps remain silent.
- **Gate F (Stump power):** PASS. Live post-SF11 Run 1 scored `0.10` (`0/90` content), losing on all 3 hard steps for genuine analytical reasons.
- **Gate G (No surface-read-rejection):** PASS. `method_or_model_selection` (`analytical_non_defect`, `surface_read_dependency = no`, `sole_data_defect = no`).
- **Gate H (Sulfur standard H1-H6):** PASS. Authentic UK bulk-annuity ALM domain (H1), natural two-layer structure (H2), three independent all-hard steps with zero error cancellation and no one-fact collapse (H3-H5), and zero closed overused strategies deciding any step (H6).

Routes: none (all Holistic Audit v6 and house Gates A-H checks passed; ready for /approve workflow after confirming prompt_rewritten status)
