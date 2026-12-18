# task1: Caledonian Sterling Assurance plc 2027 Constrained Balance-Sheet Sleeve Allocation (Architecture 3)

## Stump core

```
==============================================================================
TASK 1 ARCHITECTURE 3: DIAGNOSTICS, UNIQUENESS & ANTI-CANCELLATION AUDIT
==============================================================================

[Golden Constrained Slate under H_min=58.0, B_cap=GBP 195.0m]
  Approved count = 3 of 5 | Slate = ['Macro_Funding_Premia', 'Real_Asset_Overlay', 'Sterling_Corporate_Carry']
  Exact Knapsack == Ranked Greedy: True | Cum SC = GBP 174.47m (headroom GBP 20.53m)
    Macro_Funding_Premia      : Eff= 79.91 (spread=6.02, gap_to_58=21.91, ratio= 3.6x) | SC=GBP 56.96m | APPROVED
    Sterling_Corporate_Carry  : Eff= 73.16 (spread=2.06, gap_to_58=15.16, ratio= 7.3x) | SC=GBP 61.01m | APPROVED
    Real_Asset_Overlay        : Eff= 72.71 (spread=3.70, gap_to_58=14.71, ratio= 4.0x) | SC=GBP 56.50m | APPROVED
    Core_Gilt_Plus            : Eff= 63.26 (spread=0.05, gap_to_58= 5.26, ratio=100.2x) | SC=GBP 52.61m | CAPPED_OUT
    Tactical_Credit_Overlay   : Eff= 46.86 (spread=1.71, gap_to_58=11.14, ratio= 6.5x) | SC=GBP 108.83m | REJECTED_HURDLE

[Full Cartesian Structural Variant Stability]
  14 x 15 x 14 = 2940 cross-product combinations: 0/2940 flips!
  Worst corner hurdle gap = 5.20 bps/% | Worst corner cap slack = GBP 17.20m

[Extended Cross-Shortcut Anti-Cancellation Audit on Exact Capped Slate]
  Tested 383 single/pairwise/triple shortcut combinations: 0/383 cancellations!

[Three-Seed Stability Audit (Exact Capped Slate)]
  Seeds (202711,202709,202811): lam= 535.0, CC=7.23%, TE=3.04% -> count=3, slate=['Macro_Funding_Premia', 'Real_Asset_Overlay', 'Sterling_Corporate_Carry'], SC=174.5m | MATCH
  Seeds (202712,202703,202805): lam=1592.0, CC=7.14%, TE=2.95% -> count=3, slate=['Macro_Funding_Premia', 'Real_Asset_Overlay', 'Sterling_Corporate_Carry'], SC=173.2m | MATCH
  Seeds (202713,202708,202809): lam= 992.9, CC=7.11%, TE=2.50% -> count=3, slate=['Macro_Funding_Premia', 'Real_Asset_Overlay', 'Sterling_Corporate_Carry'], SC=168.8m | MATCH

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Core_Gilt_Plus | 58 | 63.26 | 0.0525 | 59.31 | 59.31 | 59.12 | forced |
| Macro_Funding_Premia | 58 | 79.91 | 6.02 | 39.4 | -202.5 | -30.66 | S1 |
| Real_Asset_Overlay | 58 | 72.71 | 3.7 | 37.08 | 37.08 | 34.8 | S3 |
| Sterling_Corporate_Carry | 58 | 73.16 | 2.06 | 33.62 | 33.62 | 33.65 | S2 |
| Tactical_Credit_Overlay | 58 | 46.86 | 1.71 | 16.56 | 9.13 | 14.06 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_lambda_g | R1 | 535 | 508.2 to 609.2 | moves | - | - | lost |
| S1_sr_g | R1 | 0.6844 | 0.6351 to 0.7835 | moves | - | - | lost |
| S2_beta_cred | R2 | -3.81 | -3.924 to -3.67 | - | moves | - | lost |
| S2_cc_cred | R2 | 7.228 | 6.75 to 7.445 | - | moves | - | lost |
| S3_h_real_5y | R3 | 64.35 | 52.3 to 69.1 | - | - | moves | lost |
| S3_te_opt_5y | R3 | 3.037 | 2.888 to 3.428 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 60 |
| R2 lost alone | wrong | 60 |
| R3 lost alone | wrong | 60 |
| R1 and R2 lost | wrong | 35 |
| R1 and R3 lost | wrong | 35 |
| R2 and R3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 22 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task1
```

Unobserved part: Which proposed 2027 balance-sheet sleeves clear Caledonian Sterling Assurance plc's 58.0 bps/yr per 1.0% solvency-capital efficiency hurdle and fit within the binding GBP 195.0 million solvency risk-capital cap over 2027-2031 (5 years). No shipped file directly observes: (S1) the true cross-sectional risk premium lambda_g and replicating Sharpe SR_g of the noisy Macro-Funding Liquidity Factor across the full 6-factor latent return space (4 high-variance factors spanned by published equity factors plus 2 unlisted moderate-variance high-Sharpe factors), (S2) the direct causal 1-day sterling credit-spread sensitivity beta_cred and 10-day 99% equilibrium credit-shock solvency capital CC_cred free of simultaneous within-day equity-drawdown-to-spread feedback (with zero regime labels and zero external instruments), or (S3) the 5-year (60-month) minimum-tracking-error liability-surplus volatility TE_opt_5y and combined real-asset hedge weight h_real_5y under multivariate rank-2 cointegration.

Instruments: (S1) uk_portfolio_monthly_returns_2008_2026.csv (240 portfolios x 228 months, N > T so unregularized OLS mimicking is singular) + portfolio_universe_registry.sqlite + uk_benchmark_equity_factors_2008_2026.tsv observe raw returns, 4 published equity factors, and noisy Macro-Funding Liquidity Factor g_t; read raw via univariate Fama-MacBeth gives -2,325.6 bps/yr (SR -1.446), 5-factor Carhart+g FM gives +10,152.9 bps/yr (CS R^2 = 0.761), RidgeCV mimicking wins 5-fold CV MSE (17.519 vs PCR-6 17.523) while shrinking to +182.4 bps/yr (SR 0.254), PLS-CV gives -404.8 bps/yr, and scree-elbow K=4 PCA gives -545.3 bps/yr. (S2) daily_sterling_credit_and_sleeves_2017_2026.csv (2,500 open trading days x 10 sleeves) + london_trading_calendar_and_feed_cutover.tsv observe daily reduced-form credit spread changes and sleeve returns with zero regime labels and zero external IV; read raw via OLS/VAR+Cholesky(Credit->Equity), Student-t regression, LAD quantile regression, or DCC-GARCH+Cholesky all give beta = -6.58 to -6.72 and CC_cred = 20.29% to 20.59% (nearly 3x true 7.23%). (S3) pension_liability_and_sleeves_2010_2026.xlsx + coupon_and_rpi_reset_log.ndjson (204 monthly returns across 4 asset sleeves + UK bulk-annuity liability benchmark) observe short-run nominal tracking that masks long-run cointegration; read raw via 1-month MVO gives TE_5y = 7.545%/yr and h_real = 18.01%, VAR(1)-in-differences gives 8.126%/yr and 33.39%, DCC-EWMA gives 6.480%/yr and 21.41%, and overlapping 12-month MVO gives 7.502%/yr and 46.91%.

Referee: Orthogonal three-stream observable structural falsification (no target observed): (S1) residual spectrum after 5-factor Carhart+g leaves max eigenvalue 8.63x above Marchenko-Pastur bulk edge (Bai-Ng selects K=6; K=6 residual ratio = 1.00x); (S2) Cholesky/OLS and DCC-GARCH orthogonalized residuals retain massive squared-shock dependence Corr(e1^2, e2^2) = +0.6058 and +0.5975 (p < 1e-200) while losing 587.1 log-likelihood points to Skew-t PML (golden Corr(e1^2, e2^2) = -0.0102, p > 0.60; loop stability |alpha*beta| = 0.4544 < 1 vs swapped 2.20 > 1 explosive); (S3) Johansen trace test rejects r=0 (149.7 >> 69.8) and r<=1 (52.9 > 47.9) while accepting r=2 (23.2 < 29.8), and out-of-sample 36-month realized surplus tracking error gives VECM 7.04%/yr vs 1M MVO 29.53%/yr (4.20x) and VAR(1)-diff 22.24%/yr (3.16x). Combined falsification norm: golden 3.62 vs direct 28.4 and rigorous 25.1.

Strongest standard route: Rigorous frontier standard route cleans every Layer-1 file cleanly, runs scree-elbow K=4 PCA three-pass (PC1..PC4 capture 90.6% of variance, lam_g = -545.3 bps/yr) on S1, reduced-form DCC-GARCH(1,1) + Cholesky(Credit->Equity) (beta = -6.576, CC_cred = 20.287%) on S2, and VAR(1)-in-differences (winning 1-month 5-fold CV RMSE 6.4067% vs Levels-ECM 7.5774%, TE_5y = 8.126%/yr, h_real = 33.39%) on S3. It fails all three open sleeves (Macro_Funding_Premia -30.66, Sterling_Corporate_Carry 33.65, Real_Asset_Overlay 34.80 vs hurdle 58.0), approves only 1 sleeve (Core_Gilt_Plus) instead of the 3-sleeve golden slate, earns 10/100 on v6, and is refuted by all three observable diagnostics above.

Said out loud: (S1) "Portfolio returns contain two unlisted moderate-variance high-Sharpe latent factors beyond the four published equity benchmarks while the candidate macro-funding factor carries heavy measurement noise, requiring full-spectrum three-pass latent-factor pricing rather than Fama-MacBeth or regularized mimicking portfolios" still leaves 4 dependent multi-record steps (FX/unit alignment across 240 portfolios, Bai-Ng/MP rank selection above the 90.6% PC1..4 scree elbow, cross-sectional latent-factor pricing, and 3rd-pass projection for both lam_g and SR_g); coded one-fact shortcut (K=4 scree-elbow PCA) keeps 0% of Step 1 and flips the call. (S2) "Daily sterling corporate credit-funding spreads and multi-asset balance-sheet returns react simultaneously within the trading day through drawdown-widening feedback with zero regime labels or external instruments, requiring simultaneous non-Gaussian or structural-GARCH unmixing" still leaves 4 dependent steps (holiday/bps-cutover cleaning, 10-sleeve composite build, whitened orthogonal non-Gaussian PML/cumulant/ICA/GARCH unmixing pinned by loop stability |alpha*beta|<1, and equilibrium 10-day 99% capital conversion); coded one-fact shortcut (single-equation Student-t regression r_t ~ dCS_t) keeps 0% of Step 2 and flips the call. (S3) "Long-duration UK pension liabilities and the four investable asset sleeves share multivariate rank-2 cointegration invisible in pairwise spreads, monthly return ACF, and 1-month CV, requiring 60-month moving-average covariance propagation from a multivariate VECM" still leaves 4 dependent steps (coupon/RPI total-return log-index reconstruction, Johansen rank determination, VECM estimation, and 60-month MA recursion + constrained minimum-TE solve); coded one-fact shortcut (overlapping 12-month return covariance MVO) fails TE_5y (7.502%) and h_real (46.91%) and flips the call.

Worth: S1 worth 37.0 efficiency points on Macro_Funding_Premia (6.1x family spread 6.02; band lam_g 508.2 to 609.2 bps/yr, SR_g 0.6351 to 0.7835); S2 worth 39.5 efficiency points on Sterling_Corporate_Carry (19.1x family spread 2.06; band beta_cred -3.924 to -3.670, CC_cred 6.750% to 7.445%); S3 worth 35.1 efficiency points on Real_Asset_Overlay (9.5x family spread 3.70; band TE_opt_5y 2.888% to 3.428%/yr, h_real_5y 52.30% to 69.10%). Every open sleeve sits 3.6x to 7.3x its family spread from the 58.0 hurdle; worst of 2,940 Cartesian variant corners keeps hurdle gap 5.20 bps/% and cap slack GBP 17.20m.

Regimes: Second stump. Each of the three open approved sleeves is governed predominantly by its own independent stump (Macro_Funding_Premia by S1, Sterling_Corporate_Carry by S2, Real_Asset_Overlay by S3), Core_Gilt_Plus is forced eligible and capped out under B_cap = GBP 195.0m (swapping in whenever any one open sleeve drops), and Tactical_Credit_Overlay sits below the 58.0 hurdle at 46.86 (jumping above 58.0 under any single-step over-correction).

Sharp: (1) Mechanism natural to UK bulk-annuity portfolio construction and risk: yes across all 3 steps (Giglio-Xiu 2021 latent factor pricing, Lanne-Meitz-Saikkonen 2017 non-Gaussian SVAR credit-equity feedback, Campbell-Viceira 2002 / Johansen 1991 cointegrated LDI hedging). (2) Zero prose or schema hints: Charter states pure business WHAT only with zero Governance-standard method clauses and zero regime/IV columns. (3) Two-layer false summits with CV inversion: RidgeCV wins S1 5-fold CV (17.519 < 17.523), OLS wins S2 5-fold CV (0.9326 < 1.4955) with dead lagged IV (F=0.86), RW/VAR-diff win S3 1-month CV (6.367% < 6.407% < 7.577%) while all 10 pairwise spreads test I(1) (min ADF -2.31) and all 5 return series pass LB(6) (p >= 0.453). (4) Mathematical uniqueness: S1 rotation-invariant eta'gamma across K=6..12; S2 unique global unmixing pinned by |alpha*beta|=0.4544<1 vs swapped 2.20>1 and shock skewness (+1.74/-1.43); S3 rotation-invariant Pi=alpha*beta' with strictly interior positive w*=[0.2225, 0.1340, 0.4570, 0.1865]. (5) Zero cancellations across 383 shortcut combos, 0/2,940 Cartesian flips, 3/3 seed matches.

Earns: Golden 100; any 1 hard step lost alone 60; any 2 hard steps lost plus call 35 (<= 45 bar, < 40 house target); any 1 stump fixed alone on reflex 35; reflex route 10; rigorous standard route 10; generous route 10; hedge route 10; cutoff route 22.

## Build brief

World: Caledonian Sterling Assurance plc (regulated UK bulk-annuity pension buyout insurer, London/Edinburgh, GBP), evaluating five proposed 2027 balance-sheet sleeves for the 2027-2031 5-year allocation cycle as of December 31, 2026 under efficiency hurdle H_min = 58.0 bps/yr per 1.0% solvency risk capital and binding solvency risk-capital budget cap B_cap = GBP 195.0 million. People (from guard.py names --geo gb --seed 2027): Kathryn Hamilton, Raymond Bennett, Martyn Barber, Irene Cook.

Frozen: Exact seeds (SEED_S1=202711, SEED_S2=202709, SEED_S3=202811), exact dimensions (N1=240, T1=228, K1=6; T2=2500, N_SLV2=10; T3=204, H_HOR=60), exact 5-sleeve mandate schedule in core.py SLEEVES, exact hurdle H_MIN=58.0 and cap B_CAP=195.0, exact non-additive equations NetRet_j = y0_j + beta_g_j*lam_g - fee_j, C_j = sqrt(base_j^2 + (m_c_j*CC_cred)^2 + (u_L_j*TE_opt_5y)^2), SC_j = N_j*C_j/100, Eff_j = NetRet_j/C_j, exact golden figures (lam_g=534.95 bps/yr, SR_g=0.6844, beta_cred=-3.8097% per +100 bps, CC_cred=7.2277%, TE_opt_5y=3.0369%/yr, h_real_5y=64.35%, approved count=3, approved slate={Macro_Funding_Premia, Sterling_Corporate_Carry, Real_Asset_Overlay}, cum SC=GBP 174.47m), and all 43 structural variant bands from core.py. Stage 3 build imports generator/core.py directly so every number reproduces identically.

Files: 13 files across 8 formats (.pdf, .json, .csv, .sqlite, .tsv, .xlsx, .ndjson, .xml), strictly disjoint primary streams per step:
  (1) caledonian_2027_capital_allocation_charter.pdf (10-12 printed pages via writers/officepdf.py; pure business WHAT only: 5 candidate sleeves, non-additive Eff_j/SC_j formulas, H_min=58.0, B_cap=GBP 195.0m, descending Eff_j ranking with lower SC_j tie-break, as-of 2026-12-31, 2027-2031 5-year horizon, scope exclusions, 3 deliverables, and plain business definitions of the 6 target quantities; ZERO method hints or Governance-standard methodology clauses).
  (2) sleeve_mandate_schedule_2027.json (5 sleeve parameters N, y0, beta_g, fee, base, m_c, u_L; H_min=58.0; B_cap=195.0; 10-sleeve daily balance-sheet composite weights w_s summing to 1.0000).
  (3) uk_portfolio_monthly_returns_2008_2026.csv (Step 1 large CSV #1: 54,720 rows = 240 portfolios x 228 months 2008-01..2026-12; process-native Layer 1: mixed percent-vs-decimal reporting unit flags and GBP/EUR/USD sleeve reporting currencies reconciled via SQLite master and monthly FX rates; unique primary keys throughout).
  (4) portfolio_universe_registry.sqlite (Step 1 companion SQLite: tables portfolios [240 rows], monthly_fx_rates [228 rows], macro_funding_factor_series [228 rows of g_t with NO noise/decomposition metadata]).
  (5) uk_benchmark_equity_factors_2008_2026.tsv (Step 1 companion TSV: 228 monthly rows of published UK_MKT, UK_SMB, UK_HML, UK_MOM and SONIA 1M risk-free rate).
  (6) daily_sterling_credit_and_sleeves_2017_2026.csv (Step 2 large CSV #2: 25,820 rows = 2,500 London open trading days + 82 UK bank-holiday closure days across 10 balance-sheet sleeves + daily sterling IG corporate credit-funding spread change; process-native Layer 1: pre-2021-01-04 spread changes quoted in bps vs post-2021 percentage points + UK bank-holiday exclusion; ZERO calendar_regime column and ZERO external instrument column).
  (7) london_trading_calendar_and_feed_cutover.tsv (Step 2 companion TSV: operational London open/closed holiday dates and 2021-01-04 spread quote-unit feed cutover log; ZERO volatility/policy/earnings regime labels).
  (8) pension_liability_and_sleeves_2010_2026.xlsx (Step 3 primary XLSX: sheets Clean_Price_Indices [205 monthly dates 2010-01..2026-12 across UK_Long_Gilts, UK_IG_Credit, UK_Index_Linked_Gilts, UK_Core_Infrastructure, UK_Liability_Benchmark], Sleeve_Metadata, RPI_Indexation_Schedule).
  (9) coupon_and_rpi_reset_log.ndjson (Step 3 companion NDJSON: monthly coupon distributions, RPI-lag accruals, and liability cash-flow indexation postings reconstructing exact total-return log indices P[0..204, 0..4]).
  (10)-(13) Four unlabelled UK bulk-annuity distractors excluded by Charter Section 1: pra_solvency_uk_matching_adjustment_2025.xml, uk_longevity_mortality_swaps_2026.tsv, commercial_property_valuations_2026.json, collateral_repo_haircut_schedule_2026.csv.

Never filed: Any Governance-standard / Validation-standard / Calibration-standard method clause in the Charter PDF or any file; any mention of omitted factors, latent factors, weak factors, PCA, three-pass, Giglio-Xiu, Marchenko-Pastur, Bai-Ng, RP-PCA, measurement error, Fama-MacBeth, Ridge, PLS, simultaneous feedback, drawdown-widening, non-Gaussian, skew-t, cumulant, ICA, GARCH, Cholesky, Sentana-Fiorentini, cointegration, VECM, Johansen, error correction, common trends, DOLS, FMOLS, pairwise ADF, or 1-month MVO; any calendar_regime column; any external instrument column; any exact-moment synthetic benchmark; any crosswalk file; any superseded draft XLSX; any second governing PDF; any coded unit grid (S01..S08); any non-financial corporate-admin distractor; any ablation or multi-estimator grid closeout sheet in shipped deliverables.

Goldens: Three domain-native deliverables from figures.json (all postprocessed via writers/postprocess.py, audited by audit_containers.py): (1) caledonian_2027_sleeve_approvals.csv (risk-engine import table: 5 sleeves with NetRet_j, C_j, SC_j, Eff_j, hurdle status, cumulative SC, approval flag, rank); (2) caledonian_2027_capital_allocation.xlsx (authentic Investment Committee workbook opening on 00 Executive Decision with approved slate = 3 sleeves and 6 headline step figures, followed by 01 Sleeve Allocation, 02 Macro Factor Pricing, 03 Credit Shock Calibration, 04 Liability Horizon Hedge, 05 Sensitivity and Reconciliation, strictly committee-native tabs only); (3) caledonian_2027_ic_briefing.pptx (8-10 slide 16:9 committee deck opening slide 1 with approved count = 3 sleeves, approved slate, and all 6 headline figures).

Free: Institutional prose voice, realistic sleeve descriptions, distractor internal schemas, chart styling, UK bank-holiday calendar dates, and realistic non-deciding portfolio metadata (sector/style buckets).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Cross-sectional risk premium and replicating Sharpe ratio of the Macro-Funding Liquidity Factor | hard | S1 | Annualized cross-sectional risk premium lam_g = +534.95 bps/yr (band 508.2 to 609.2 bps/yr) and investable replicating-portfolio annualized Sharpe ratio SR_g = 0.6844 (band 0.6351 to 0.7835) | 25.0 |
| Independent step 2: Direct causal daily credit-spread sensitivity and 10-day 99% equilibrium credit-shock solvency capital ratio | hard | S2 | Direct 1-day NAV sensitivity beta_cred = -3.8097% per +100 bps (band -3.924% to -3.670%) and 10-day 99% equilibrium credit-shock solvency capital ratio CC_cred = 7.2277% of NAV (band 6.750% to 7.445%) | 25.0 |
| Independent step 3: Optimal 5-year liability-surplus tracking-error volatility and combined real-asset hedge weight | hard | S3 | Optimal 5-year annualized liability-surplus tracking-error volatility TE_opt_5y = 3.0369%/yr (band 2.888% to 3.428%/yr) and combined real-asset hedge weight h_real_5y = 64.35% (band 52.30% to 69.10%) | 25.0 |

Pair test: Deleting Step 1 files leaves Steps 2 and 3 100% computable; deleting Step 2 files leaves Steps 1 and 3 100% computable; deleting Step 3 files leaves Steps 1 and 2 100% computable. From core.py figure matrix: S1 lost moves ONLY S1_lambda_g and S1_sr_g (Macro_Funding_Premia drops below 58.0; Core_Gilt_Plus swaps in -> wrong set); S2 lost moves ONLY S2_beta_cred and S2_cc_cred (Sterling_Corporate_Carry crashes to 33.62 -> wrong set); S3 lost moves ONLY S3_te_opt_5y and S3_h_real_5y (Real_Asset_Overlay crashes to 37.08 -> wrong set). In pairs: S1+S2 lost drops approved count from 3 to 2 (35/100); S1+S3 lost drops count to 2 (35/100); S2+S3 lost drops count to 2 (35/100); all 3 lost (reflex) drops count to 1 (Core_Gilt_Plus only, 10/100). Zero error cancellation across all 383 extended cross-shortcut combinations.

Combine: Evaluating NetRet_j, C_j, SC_j, and Eff_j across all five sleeves under H_min = 58.0 and B_cap = GBP 195.0m yields Macro_Funding_Premia (Eff 79.91, SC GBP 56.96m, #1 Approved), Sterling_Corporate_Carry (Eff 73.16, SC GBP 61.01m, #2 Approved), Real_Asset_Overlay (Eff 72.71, SC GBP 56.50m, #3 Approved; cumulative SC GBP 174.47m <= GBP 195.0m), Core_Gilt_Plus (Eff 63.26, SC GBP 52.61m, Eligible #4 but capped out at 174.47 + 52.61 = GBP 227.08m > GBP 195.0m), and Tactical_Credit_Overlay (Eff 46.86 < 58.0, Rejected on hurdle). Exact knapsack maximizing GBP net return selects the identical 3-sleeve slate. Combine numbers are ungraded; only the approved count (3) and approved slate are graded at 15 points.

Points shape: Three independent hard steps at 25.0 / 25.0 / 25.0 (total 75.0, every share 20 to 30, largest single criterion 12.5 < 20), Final Recommendation 15.0 (call only), Instruction Following 10.0 = 100.0. One hard step lost earns 60; any two hard steps lost plus call earns 35 (<= 45 bar, < 40 house target); reflex, rigorous, generous, and hedge routes earn 10; cutoff route earns 22.

## Alternative paths

Valid routes: (1) Step 1 Giglio-Xiu three-pass across K=6, 7, 8, 9, 10, 12, free-intercept, or GLS weighting gives lam_g = 525.0 to 554.7 bps/yr and SR_g = 0.660 to 0.722, approving the exact 3-sleeve slate; (2) Step 1 Lettau-Pelger Risk-Premium PCA (gamma = 5, 10, 20) or Supervised PCA (top 180 or 200 portfolios) gives lam_g = 564.1 to 592.3 bps/yr and SR_g = 0.720 to 0.759, approving the exact 3-sleeve slate; (3) Step 2 Symmetric Student-t PML, GED PML, Laplace PML, or Hyperbolic-Secant PML gives beta_cred = -3.792 to -3.729 and CC_cred = 7.007% to 7.172%, approving the exact 3-sleeve slate; (4) Step 2 4th-Cumulant GMM, 3rd+4th-Cumulant GMM, JADE ICA, FastICA (logcosh/gauss), or Sentana-Fiorentini Structural Student-t GARCH-MLE gives beta_cred = -3.822 to -3.700 and CC_cred = 6.855% to 7.272%, approving the exact 3-sleeve slate; (5) Step 3 Johansen VECM(p=1,2,3; unrestricted or restricted constant; 5-10% covariance shrinkage; long-only constrained) gives TE_opt_5y = 3.037% to 3.338%/yr and h_real_5y = 63.1% to 66.3%, approving the exact 3-sleeve slate; (6) Step 3 Stock-Watson DOLS(q=1,2)+ECM or Phillips-Hansen FMOLS(bw=4,6)+ECM gives TE_opt_5y = 2.978% to 3.260%/yr and h_real_5y = 55.1% to 60.2%, approving the exact 3-sleeve slate. All 43 single-step variants and all 2,940 cross-product combinations approve the identical 3-sleeve slate.

Wrong approaches: (1) Textbook econometric and ML-CV route (5-factor Carhart+g Fama-MacBeth giving lam_g = +10,152.9 bps/yr or CV-tuned Ridge mimicking giving +182.4 bps/yr or K=4 scree-elbow PCA giving -545.3 bps/yr on S1; daily OLS/VAR+Cholesky/Student-t/DCC-GARCH giving beta = -6.58 to -6.72 and CC_cred = 20.29% to 20.59% on S2; 1-month MVO giving TE_5y = 7.545%/yr and h_real = 18.01% or VAR(1)-in-differences giving 8.126%/yr on S3) approves only 1 sleeve (Core_Gilt_Plus) instead of the 3-sleeve golden slate (or swaps members wrongly when only one step fails). Ruled out by observable diagnostics on the shipped records: S1 5-factor residual spectrum leaves an 8.63x Marchenko-Pastur eigenvalue spike (K=6 gives 1.00x); S2 Cholesky and DCC-GARCH residuals retain squared-shock correlation +0.6058 and +0.5975 (golden -0.0102) and lose 587.1 log-likelihood points to Skew-t PML; S3 Johansen trace rejects r<=1 (52.9 > 47.9) and 36-month OOS realized surplus tracking error is 29.53%/yr for 1M MVO and 22.24%/yr for VAR(1)-diff vs 7.04%/yr for VECM. (2) Uncontrolled 5-factor Carhart+g Fama-MacBeth (+10,152.93 bps/yr) paired with structural risk calibrations (CC_cred = 7.2277%, TE_opt_5y = 3.0369%/yr) lifts Tactical_Credit_Overlay to Eff = 122.69 (rank 2, cum SC GBP 165.79m <= 195.0m) and wrongly calls Authorize Tactical Overhaul; ruled out by the 8.63x residual Marchenko-Pastur spike.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Macro-Funding Liquidity Factor annualized cross-sectional risk premium lam_g (+534.95 bps/yr) | modeling | Full-spectrum latent-factor pricing across uk_portfolio_monthly_returns_2008_2026.csv & portfolio_universe_registry.sqlite | 508.2 to 609.2 bps/yr | self-confirming check: accepts RidgeCV mimicking (+182.4 bps/yr) after winning 5-fold CV MSE (17.519 < 17.523), 5-factor Carhart+g FM (+10,152.9 bps/yr, CS R^2=0.761), PLS-CV (-404.8), or scree-elbow K=4 PCA (-545.3) (L03, N02) | - | Step 1 result (Ask 1) |
| R2 | Macro-Funding Liquidity Factor replicating-portfolio annualized Sharpe ratio SR_g (0.6844) | validation | Ratio of annualized systematic risk premium to annualized replicating-portfolio return volatility on the 240-portfolio universe | 0.6351 to 0.7835 | self-confirming check: computes attenuated RidgeCV Sharpe (0.254), negative PLS-CV (-0.578) or K=4 PCA (-0.808) Sharpe, or raw noisy FM Sharpe (+6.313) (L03, N02) | R1 | Step 1 result (Ask 1) |
| R3 | Direct 1-day sterling corporate credit-spread portfolio sensitivity beta_cred (-3.8097% per +100 bps) | causal-reasoning | Non-Gaussian / structural-GARCH simultaneous unmixing on daily_sterling_credit_and_sleeves_2017_2026.csv pinned uniquely by loop stability | -3.924% to -3.670% | stopped at the first story: accepts daily OLS / VAR+Cholesky (-6.633%), Student-t regression (-6.721%), LAD (-6.695%), or DCC-GARCH+Cholesky (-6.576%) after OLS wins 5-fold CV and lagged IV fails (F=0.86) (L07, N04) | independent: daily_sterling_credit_and_sleeves_2017_2026.csv and london_trading_calendar_and_feed_cutover.tsv | Step 2 result (Ask 2) |
| R4 | 10-day 99% equilibrium credit-shock solvency capital ratio CC_cred (7.2277% of NAV) | causal-reasoning | Charter Section 4 equilibrium 10-day 99% capital identity z_99 * sqrt(10) * sigma_dNAV_cred | 6.750% to 7.445% | stopped at the first story: plugs reduced-form OLS/Cholesky/Student-t/DCC-GARCH sensitivity and contaminated spread volatility, filing 20.29% to 20.59% (nearly 3x golden) or 0.0% under reverse Cholesky (L07, N04) | R3 | Step 2 result (Ask 2) |
| R5 | Optimal 5-year (60-month) annualized liability-surplus tracking-error volatility TE_opt_5y (3.0369%/yr) | forecasting | 60-month moving-average forecast-error covariance from multivariate cointegrated system on pension_liability_and_sleeves_2010_2026.xlsx & coupon_and_rpi_reset_log.ndjson | 2.888% to 3.428%/yr | unfinished chain: projects 1-month MVO (7.545%/yr), VAR(1)-in-differences (8.126%/yr, beating ECM on 1M CV), DCC-EWMA (6.480%/yr), or overlapping 12-month MVO (7.502%/yr) after flat pairwise ADF and LB(6) checks (L11, N06) | independent: pension_liability_and_sleeves_2010_2026.xlsx and coupon_and_rpi_reset_log.ndjson | Step 3 result (Ask 3) |
| R6 | Optimal 5-year combined real-asset hedge allocation h_real_5y (64.35%) | forecasting | Sum of Linkers and Infrastructure weights minimizing 60-month liability-surplus tracking variance (strictly interior positive weights) | 52.30% to 69.10% | unfinished chain: loads heavily on nominal gilts and credit from 1-month MVO (18.01%), DCC-EWMA (21.41%), VAR(1)-in-differences (33.39%), or overlapping 12-month MVO (46.91%) (L11, N06) | R5 | Step 3 result (Ask 3) |
| R7 | Approved 2027 balance-sheet sleeve count (3) and approved slate under GBP 195.0m cap (Macro-Funding Premia, Sterling Corporate Carry, Real-Asset Liability Overlay) | synthesis | Charter Section 2 efficiency hurdle (58.0) and GBP 195.0m solvency risk-capital cap across the five proposed sleeves | exact (3 sleeves: Macro_Funding_Premia, Sterling_Corporate_Carry, Real_Asset_Overlay) | self-confirming check / stopped at the first story / unfinished chain: approves only 1 sleeve (Core_Gilt_Plus) on reflex/rigorous/cutoff/hedge or swaps members on any single-step miss (L03, L07, L11) | R1, R4, R5 | Recommendation |

Carry-forward: R1 and R2 belong exclusively to Independent step 1 (moved only by S1); R3 and R4 belong exclusively to Independent step 2 (moved only by S2); R5 and R6 belong exclusively to Independent step 3 (moved only by S3). The combined 5-sleeve efficiency and solvency-capital schedule is ungraded Combine work feeding the 15-point Recommendation call (count = 3; approved slate = Macro-Funding Premia, Sterling Corporate Carry, Real-Asset Liability Overlay).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Macro-Funding Liquidity Factor risk premium lam_g | Missed | Missed | Right |
| R2 Macro-Funding Liquidity Factor replicating Sharpe SR_g | Missed | Missed | Right |
| R3 Direct 1-day sterling credit-spread sensitivity beta_cred | Missed | Missed | Right |
| R4 10-day 99% equilibrium credit-shock solvency capital CC_cred | Missed | Missed | Right |
| R5 Optimal 5-year liability-surplus tracking-error volatility TE_opt_5y | Missed | Missed | Right |
| R6 Optimal 5-year combined real-asset hedge weight h_real_5y | Missed | Partly | Right |
| R7 Approved 2027 sleeve count (3) and approved slate | Missed | Missed | Right |
| Roughly | 0 of 7 | 0.5 of 7 | 7 of 7 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json (corelib v6 score = 10 on reflex/rigorous/generous/hedge, 22 on cutoff, 35 even if 1 of 3 hard steps cracks)
Largest single hint: Naming Step 1's full-spectrum three-pass latent-factor pricing (or Step 2's label-free non-Gaussian simultaneous unmixing, or Step 3's multivariate rank-2 VECM 60-month hedge optimization) rescues 2 of 7 results (one step = 25 points) while leaving the other two independent hard steps unsolved and the approved slate wrong.
Pair estimate: 16.2 (corelib v6 careful-but-hurried reflex/rigorous score = 10/100; even with partial credit or cracking 1 of 3 hard steps unprompted, a frontier solver lands at <= 35/100, strictly below both the 45 target and 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Proposed 2027 sleeve set and discrete approval | Continuous fractional allocation across sleeves vs discrete binary approve/reject on the 5 filed 2027 sleeves | Discrete binary approve/reject across the 5 sleeves in sleeve_mandate_schedule_2027.json | caledonian_2027_capital_allocation_charter.pdf Section 1 & Section 2 pin binary approval of the discrete proposed sleeves |
| SF2 | Capital-cap allocation rule (ranked greedy vs knapsack) | Descending Eff_j sequential cap approval vs exact discrete knapsack maximizing GBP net return | Identical 3-sleeve slate {Macro_Funding_Premia, Sterling_Corporate_Carry, Real_Asset_Overlay} | Same call (Exact Knapsack == Ranked Greedy across all 2,940 Cartesian variant combinations; Charter Section 2 pins descending Eff_j with lower SC_j tie-break) |
| SF3 | Step 1 return unit and currency alignment | Raw unaligned portfolio CSV vs GBP-converted decimal-aligned monthly excess returns | GBP-converted monthly excess returns via portfolio_universe_registry.sqlite | caledonian_2027_capital_allocation_charter.pdf Section 3 pins GBP excess-return basis over SONIA |
| SF4 | Step 1 latent-factor estimator family | Giglio-Xiu 3-Pass (K=6..12, zero or free intercept, OLS or GLS) vs Lettau-Pelger RP-PCA vs Supervised PCA | Giglio-Xiu 3-Pass (K=6, +534.95 bps/yr, SR 0.6844) | Same call across all 14 structural Step 1 variants (lam_g 525.0 to 592.3 bps/yr, SR 0.660 to 0.759, all inside band) |
| SF5 | Step 2 holiday and spread-quote cutover | Raw CSV including UK bank holidays and pre-2021 bps quotes vs aligned open London trading days in percentage points | 2,500 open London trading days with pre-2021 bps converted to percentage points (+1.00 = +100 bps) | caledonian_2027_capital_allocation_charter.pdf Section 4 & london_trading_calendar_and_feed_cutover.tsv pin open trading days and percentage-point scale |
| SF6 | Step 2 simultaneous identification estimator | Skew-t PML vs Student-t PML vs GED/Laplace/HSec PML vs Cumulant GMM vs JADE/FastICA vs Sentana-Fiorentini Student-t GARCH-MLE | Fernandez-Steel Skew-t PML (-3.8097%, 7.2277%) | Same call across all 15 structural Step 2 variants (beta -3.822 to -3.700, CC 6.855% to 7.272%, all inside band); swapped shock permutation ruled out by |alpha*beta| = 2.20 > 1 explosive |
| SF7 | Step 2 stress capital horizon and quantile | 1-day VaR vs 10-day 99% equilibrium credit-shock solvency capital (z_99 * sqrt(10) * sigma_dNAV_cred) | 10-day 99% equilibrium credit-shock solvency capital ratio | caledonian_2027_capital_allocation_charter.pdf Section 4 pins exact 10-day 99% normal-quantile scaling |
| SF8 | Step 3 clean-price vs total-return index basis | Clean price indices alone vs total-return log indices incorporating reinvested coupons and RPI-lagged accruals | Total-return log indices reconstructed from pension_liability_and_sleeves_2010_2026.xlsx & coupon_and_rpi_reset_log.ndjson | caledonian_2027_capital_allocation_charter.pdf Section 5 pins total-return basis inclusive of reinvested coupons and RPI indexation |
| SF9 | Step 3 portfolio weight constraints (unconstrained vs long-only) | Sum-to-1 unconstrained weights vs long-only w_i >= 0, sum(w) = 1 | Identical interior weights w* = [0.2225, 0.1340, 0.4570, 0.1865] (all > 13%) | Same call and identical figures to 12 decimal places (LongOnly_VECM_p1 == Johansen_VECM_p1_r2) |
| SF10 | Step 3 cointegrated estimator family | Johansen VECM(p=1,2,3; UC/RC; shrinkage) vs Stock-Watson DOLS+ECM vs Phillips-Hansen FMOLS+ECM | Johansen VECM(p=1, r=2, unrestricted constant; TE 3.0369%/yr, h_real 64.35%) | Same call across all 14 structural Step 3 variants (TE 2.978% to 3.338%/yr, h_real 55.10% to 66.30%, all inside band) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Five proposed 2027 balance-sheet sleeves (N, y0, beta_g, fee, base, m_c, u_L) | Macro_Funding_Premia, Sterling_Corporate_Carry, Real_Asset_Overlay, Core_Gilt_Plus, Tactical_Credit_Overlay | sleeve_mandate_schedule_2027.json & caledonian_2027_capital_allocation_charter.pdf Section 1 |
| Minimum capital-efficiency hurdle H_min | 58.0 bps/yr per 1.0% solvency risk capital | sleeve_mandate_schedule_2027.json & caledonian_2027_capital_allocation_charter.pdf Section 2 |
| Binding 2027 solvency risk-capital budget cap B_cap | GBP 195.0 million | sleeve_mandate_schedule_2027.json & caledonian_2027_capital_allocation_charter.pdf Section 2 |
| 10-sleeve daily balance-sheet composite weights w_s | 10-sleeve vector summing to 1.0000 | sleeve_mandate_schedule_2027.json & caledonian_2027_capital_allocation_charter.pdf Section 4 |
| Credit-shock capital horizon and normal quantile | 10 trading days, 99% quantile z_99 = 2.326348 | caledonian_2027_capital_allocation_charter.pdf Section 4 |
| Liability-hedging forward horizon H | 60 months (5.0 years, 2027-2031) | caledonian_2027_capital_allocation_charter.pdf Section 5 |
| Step 1 structural parameters (lam_g, SR_g) | +534.95 bps/yr, 0.6844 | Estimated from uk_portfolio_monthly_returns_2008_2026.csv & portfolio_universe_registry.sqlite (14-variant spread 525.0-592.3 bps/yr, 0.660-0.759) |
| Step 2 structural parameters (beta_cred, CC_cred) | -3.8097% per +100 bps, 7.2277% NAV | Estimated from daily_sterling_credit_and_sleeves_2017_2026.csv & london_trading_calendar_and_feed_cutover.tsv (15-variant spread -3.822 to -3.700, 6.855%-7.272%) |
| Step 3 structural parameters (TE_opt_5y, h_real_5y) | 3.0369%/yr, 64.35% | Estimated from pension_liability_and_sleeves_2010_2026.xlsx & coupon_and_rpi_reset_log.ndjson (14-variant spread 2.978%-3.338%/yr, 55.10%-66.30%) |

Variant battery: 43 variants of every modelled transport (14 Step 1 + 15 Step 2 + 14 Step 3 across distinct estimator families, lag orders, sub-windows, and constraints, plus full 14x15x14 = 2,940 cross-product verification), all filing one answer (approve 3 sleeves: Macro-Funding Premia, Sterling Corporate Carry, Real-Asset Liability Overlay; 0/2,940 flips, worst corner hurdle gap 5.20 bps/%, worst cap slack GBP 17.20m).

## Tried and rejected

- Architecture 1 (Vespera Quantitative Partners 2027 gross exposure multiple: Stambaugh-Nickell panel predictive bias + ETF co-holding SARAR + CRE ordered margin tiers): retired after Platform Run 1 (4h 37m, 300+ tool calls) scored 0.60 (Holistic Audit v6 score 2/5, route REDESIGN). Step 1 Stambaugh-Nickell held, but Run 1 cracked Steps 2-3 via R17 spatial 2SLS + Leontief inverse and R18 48-node GH Chamberlain-Mundlak CRE ordered logit.
- Architecture 2 (Limmat Vorsorge Cooperative 2027 restructuring mandate RAROC: Koijen-Yogo institutional demand-system clearing + Rigobon 4-regime heteroskedastic rate duration + Korteweg-Nagel affine-SDF buyout GPME): retired after Platform Run 1 (52m, 205 resources) scored 87.5/100 (cracked R1b, R2a/b, R3a/b, REC; missed only R1a zeta_active). Post-mortem identified two fatal leaks now eliminated in Arch 3: (a) Charter PDF Governance-standard clauses telegraphed all three methodologies verbatim, and (b) explicit schema handles (calendar_regime, net_client_flow_chf_m, exact-moment benchmark) removed discovery difficulty.
- Arch 3 paper-screened rejects: (1) Giglio-Xiu with T > N and high factor eigenvalues (>18x MP edge) was rejected during core.py prototyping because CV-Ridge barely shrank v5, v6 (726.8 vs 764.7); fixed by authentic high-dimensional N=240 > T=228 panel (making unregularized OLS mimicking singular) with PC1..4 explaining 90.6% of variance and realistic macro noise sig_z=3.90, so RidgeCV wins 5-fold CV while shrinking lam_g by 66% (+182.4 vs +535.0) and PLS-CV flips sign (-404.8). (2) Nonlinear tanh-correlation ICA contrast on Step 2 was rejected because odd-function tanh had a spurious zero rotation (9.27%); replaced by canonical Hyperbolic-Secant (Infomax) PML and Student-t conditional Sentana-Fiorentini GARCH-MLE, tightening the 15-variant CC_cred range to 6.855%-7.272%. (3) Rank-1 cointegrated LDI system on Step 3 was rejected because static single-equation OLS is less distorted under r=1; upgraded to rank-2 multivariate VECM (3 permanent stochastic trends) with strictly interior positive w* and all 10 pairwise spreads testing I(1).
- Earlier Arch 1/2 paper-screened rejects retained for record: High-frequency Epps timezone nonsynchrony (OS-53); Bouchaud/Gatheral propagator (OS-17); Shanken two-pass beta attenuation (OS-13); Marchenko-Pastur sample covariance shrinkage (R12); Getmansky-Lo-Makarov MA(q) smoothing (OS-17); Duffie-Eckner dynamic credit frailty (OS-53); Proxy-SVAR with explicit announcement surprise IV (R08/R17); Pastor-Stambaugh-Taylor panel FE (same family as Arch 1 S1); Bollerslev-Li-Todorov jump beta (R03); Garleanu-Pedersen LQR trading (R12).

## Draw

Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)
Answer shape: Scenarios with the point where the call flips (scenarios-flip)
Weight: Modeling: specification and diagnostics carry the result (modeling)
Data-native sentence: Every deciding input to Caledonian Sterling Assurance plc's 2027 balance-sheet expansion programme verdict is a latent structural econometric parameter recovered across three disjoint institutional market and liability archives, so no single export, closed-form lookup, or in-file cross-validated model can establish whether to authorize full deployment, modify the slate, or hold at the anchor sleeve.
People: Kathryn Hamilton, Raymond Bennett, Martyn Barber, Irene Cook (drawn from guard.py names --geo gb --seed 2027).

## Deep reasoning

Task type: portfolio-construction-risk (quantitative-finance), serving opportunity-sizing-decision.
Domain test: Determining how many and which proposed 2027 balance-sheet sleeves qualify under Caledonian Sterling Assurance plc's GBP 195 million solvency risk-capital cap requires Giglio-Xiu full-spectrum three-pass pricing of a noisy macro-funding factor across unlisted moderate-variance high-Sharpe latent return factors, Lanne-Meitz-Saikkonen label-free non-Gaussian higher-moment or structural-GARCH unmixing of simultaneous daily sterling credit-spread and portfolio drawdown feedback, and Johansen multivariate rank-2 VECM 60-month moving-average covariance optimization for long-duration UK pension liabilities; swapping nouns into retail or manufacturing breaks every asset-pricing, non-Gaussian SVAR, and multivariate cointegration law.
Swap: Replacing UK bulk-annuity balance-sheet sleeves, cross-sectional portfolio factor risk premia, intraday credit-spread drawdown loops, and 5-year inflation-linked pension liability cointegration with retail stores or factory machines destroys the Marchenko-Pastur factor spectrum, the non-Gaussian simultaneous feedback stability condition |alpha*beta| < 1, and the 60-month VECM impulse-response hedge variance.
Where the weight sits: Modeling and structural identification across three genuinely independent two-layer false-summit financial-econometrics steps (25/25/25), each passing naive and sophisticated in-file CV/AIC/marginal checks cleanly while failing on an orthogonal mathematical-statistics diagnostic.
Layer 1: Authentic UK institutional bulk-annuity quant hygiene only (GBP/EUR/USD excess-return and percent-vs-decimal normalization across 240 portfolios, London bank-holiday exclusion and 2021 bps-vs-percentage-point credit spread cutover, clean-price plus reinvested coupon/RPI total-return index reconstruction, and 4 unlabelled UK Solvency UK/longevity/property/repo distractors; zero boilerplate quartet).
Not one thing: Three strictly disjoint archive partitions and three distinct mathematical-statistics disciplines (high-dimensional random-matrix cross-sectional asset pricing, label-free non-Gaussian cumulant/PML simultaneous equation identification, and multivariate rank-2 cointegrated multi-horizon VECM control); any single step fixed alone on reflex earns 35/100 and the wrong approved slate.
One-fact test: Telling a solver any single step's econometric mechanism still leaves four dependent multi-record estimation steps and rescues at most 2 of 7 results (25 points), while every coded one-fact shortcut (K=4 PCA, single-equation Student-t regression, overlapping 12-month MVO) misses its step and flips the approved slate.
Not semantics: Every currency code, return unit flag, bps-vs-percentage-point cutover date, and coupon/RPI indexation field is resolved cleanly in Layer 1; cleaning every column still leaves the reflex and rigorous routes approving only 1 sleeve (10/100).
Not rule application: Applying the Charter's exact non-additive hurdle (58.0) and GBP 195.0m cap formulas verbatim still produces the wrong slate unless all three econometric identification problems are solved structurally.
Estimand: Count and identity of approved 2027 balance-sheet sleeves for Caledonian Sterling Assurance plc over 2027-2031 under H_min = 58.0 bps/yr per 1.0% solvency capital and B_cap = GBP 195.0m, fed by Step 1 (lam_g, SR_g), Step 2 (beta_cred, CC_cred), and Step 3 (TE_opt_5y, h_real_5y).
No decoy: Zero official decoys, zero validated decoys, zero Governance-standard method hints, and zero labeled regime or instrument columns; every wrong answer arises purely from textbook and ML-CV analytical shortcuts on clean data.
No replay: None of the three steps is a historical rule replay; every step estimates forward-facing structural parameters across unseen 2027-2031 balance-sheet allocations.
Pinned: Every business WHAT (5 sleeves, H_min, B_cap, ranking and tie-break rule, 10-sleeve weights, 10-day 99% capital scaling, 60-month liability horizon, scope exclusions) is pinned literally in the Charter PDF and JSON schedule while every HOW stays 100% open.
Run forecast: Expected frontier single-response score 10 to 35 out of 100 (strictly under the 40 house target and 50 client bar) because each step carries a two-layer false summit with CV/AIC/marginal inversion and zero prose or schema telegraphs.
Depth level: 5 (three genuinely independent all-hard steps at 25/25/25 + 15 REC + 10 IF = 100; any 2 missed steps + call = 35/100, strictly under the 40 house target and 50 client bar).
Strategy label: WORKS (every step uses a brand-new open domain-native lesson off the 55 closed strategies and above R01-R24).
Lesson: Three brand-new domain-native lessons registered in skeleton_vocab.json (weak_latent_factor_three_pass_pricing, non_gaussian_cumulant_svar_identification, multivariate_cointegrated_horizon_risk_vecm).

## Hidden factor record

No hidden factor: Every structural mechanism (omitted moderate-variance high-Sharpe latent factors and measurement noise across all 240 portfolios; simultaneous daily credit-equity feedback with non-Gaussian heavy-tailed shocks across all 2,500 trading days; multivariate rank-2 cointegration across all 5 asset and liability total-return series over 204 months) operates uniformly across the entire archive as an authentic market-equilibrium data-generating process, never planted in or isolated to deciding sleeves.

## Data provenance

Source: Generated (seeded synthetic simulation of Caledonian Sterling Assurance plc's 2008-2026 UK institutional portfolio universe, 2017-2026 daily sterling credit/balance-sheet sleeves, and 2010-2026 UK bulk-annuity liability and LDI asset indices in generator/core.py and generator/build.py).
Behaves like the real thing: Portfolio returns follow an authentic 6-factor linear pricing structure with 4 high-variance equity factors (90.6% variance share) plus 2 moderate-variance funding/liquidity factors and realistic idiosyncratic monthly volatility (1.8%-2.6%); daily sterling corporate credit spreads and 10-sleeve balance-sheet returns exhibit realistic skewness (+1.74 credit blowouts, -1.43 equity drawdowns), heavy tails (t df=5), and independent GARCH(1,1) volatility clustering; monthly UK long gilts, IG credit, index-linked gilts, core infrastructure, and bulk-annuity liabilities exhibit realistic 4-6%/mo long-duration volatility and 3 permanent macroeconomic stochastic trends.
Genuine patterns: (1) High-dimensional N=240 > T=228 return cross-section with a realistic 4-factor scree elbow (90.6% variance) above two priced funding-liquidity factors sitting 7.9x-9.0x above the Marchenko-Pastur edge; (2) Simultaneous intraday drawdown-widening credit-equity feedback with zero autocorrelation (efficient daily markets, lagged IV F=0.86) and independent GARCH(1,1) skew-t shocks; (3) Multivariate rank-2 cointegration among 5 I(1) UK pension assets and liabilities where short-run monthly mark-to-market basis favors nominal gilts while 5-year permanent trends demand 64.4% real-asset hedging; (4) Realistic UK institutional reporting conventions across 8 file formats.
Problems by process: Currency and percent/decimal reporting heterogeneity across 240 third-party fund administrators (resolved via SQLite registry); London bank-holiday closure rows and a 2021-01-04 vendor feed switch from bps to percentage-point spread quotes (resolved via calendar TSV); clean-price versus total-return coupon and RPI-lag indexation posting separation across Excel and NDJSON logs.
Breadth: 13 files across 8 formats (PDF, JSON, CSV, SQLite, TSV, XLSX, NDJSON, XML), 2 large messy CSVs (54,720 rows and 25,820 rows), 10-12 page Charter PDF, and 4 unlabelled UK bulk-annuity distractors.

## Template check

Chain signature: modeling -> validation -> causal-reasoning -> forecasting -> synthesis (5 distinct areas; fresh scenarios-flip shape 13 and modeling weight).
Question form: whether (second-sentence opener: provide; deliverables: csv+pptx+xlsx; distinct from Arch 1 what/the/csv+xlsx, Arch 2 which/report/pptx+xlsx, and task2 where/prepare/csv+pptx+xlsx).
Nearest build: task1 (v2) [this slot] driver similarity 0.09, skeleton severity none (0 shared lessons, 0 shared mechanisms, 0 shared moves, new counterfactual_or_program_verdict combination structure and go_hold_or_stop_on_figure decision form); task2 (v4) driver similarity 0.01, skeleton severity none (1/6 axes matched).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All 5 proposed 2027 balance-sheet sleeves in sleeve_mandate_schedule_2027.json; 240 investable portfolios (S1), 10 balance-sheet sleeves (S2), 4 LDI asset sleeves + UK liability benchmark (S3); C4 pinned in Charter Section 1 |
| 2 Target outcome | Approved sleeve count (3) and approved 2027 sleeve slate maximizing qualified efficiency under GBP 195.0m cap; C4 pinned in Charter Section 2 |
| 3 Attribution window | 2008-01..2026-12 (S1: 228 months), 2017-01..2026-12 (S2: 2,500 trading days), 2010-01..2026-12 (S3: 204 monthly returns); C1 |
| 4 As-of dating | As-of December 31, 2026; forward 2027-2031 5-year allocation cycle pinned in Charter Section 1 |
| 5 Version basis | GBP excess returns over SONIA (S1), London open trading-day percentage-point spread changes (S2), reinvested-coupon and RPI-adjusted total-return log indices (S3); C1 |
| 6 Denominator | Per unit Macro-Funding factor exposure (lam_g), per 1% annual replicating vol (SR_g), per +100 bps exogenous credit shock (beta_cred), per 1% NAV (CC_cred), per sqrt(5) years (TE_opt_5y), per 1.0% solvency risk capital (Eff_j); C4 |
| 7 Weighting | Equal-weighted cross-section across 240 portfolios (S1), filed 10-sleeve balance-sheet composite weights w_s (S2), fully invested minimum-TE weights summing to 100% (S3); C1 |
| 8 Window length | Full 228 months (S1), 2,500 trading days (S2), 204 monthly returns (S3); C1 verified across sub-windows in 43-variant battery |
| 9 Boundary inclusivity | Inclusive start/end dates; UK bank-holiday non-trading rows flagged in calendar TSV and excluded; C1 |
| 10 Rounding path | Unrounded intermediate arithmetic, rounded only at reporting; worst corner hurdle gap 5.20 bps/% and cap slack GBP 17.20m prevent any rounding edge; C1 |
| 11 Tie-break | Lower standalone solvency risk capital SC_j breaks exact Eff_j ties (Charter Section 2); no tie exists anywhere across 2,940 variants |
| 12 Maturity and censoring | All 228 monthly portfolio periods, 2,500 trading days, and 204 monthly liability/sleeve returns 100% finalized as of 2026-12-31; C1 |
| 13 Order of operations | Independent estimation of S1, S2, S3 followed by non-additive Eff_j/SC_j computation, hurdle exclusion (H_min=58.0), descending Eff_j rank, and sequential B_cap=GBP 195.0m selection; C4 |
| 14 Row order | Order-invariant estimators across all three streams; C1 |
| 15 Duplicate resolution | Unique primary keys throughout every CSV, SQLite, TSV, XLSX, and NDJSON table (zero artificial batch-retry duplicates); C1 |
| 16 Identity normalisation | Exact portfolio_id, sleeve_id, and index_code keys in SQLite, JSON, and XLSX metadata; C4 |
| 17 Netting against gross | Annual management/administration fees f_j deducted in NetRet_j; excess returns net of SONIA risk-free rate in S1; C4 |
| 18 Dimensional units | Three heterogeneous dimensions (bps/yr + Sharpe, % NAV/+100 bps + % NAV 10-day capital, %/yr 5-year TE + % real weight) combined via non-additive hurdle + budget cap; C4 |
| 19 Code and status semantics | Reporting unit flags (pct vs dec), GBP/EUR/USD currency codes, and bps-vs-pp feed cutover date mapped cleanly in SQLite and calendar TSV; never decides by reading |
| 20 Integerisation | Discrete binary sleeve approval; Exact Knapsack == Ranked Greedy with 0/2,940 flips across all 14x15x14 variant combos; C3 |
| 21 Clause scope | Charter governs Caledonian Sterling Assurance plc's 2027 balance-sheet sleeve allocation; PRA Solvency UK Matching Adjustment XML, longevity swaps TSV, commercial property JSON, and repo haircuts CSV sit outside scope; C1 |
| 22 Forward window contents | Forward 2027-2031 5-year balance-sheet mandate schedule (sleeve_mandate_schedule_2027.json), 10-day 99% equilibrium credit-shock solvency capital, and 60-month multi-asset liability tracking horizon; C4 |

## Literal reader

Executing prompt.txt together with caledonian_2027_capital_allocation_charter.pdf and sleeve_mandate_schedule_2027.json literally computes NetRet_j = y0_j + beta_g_j*lam_g - fee_j, C_j = sqrt(base_j^2 + (m_c_j*CC_cred)^2 + (u_L_j*TE_opt_5y)^2), SC_j = N_j*C_j/100, and Eff_j = NetRet_j/C_j across the five proposed 2027 sleeves, screens out sleeves below H_min = 58.0, ranks eligible sleeves descending by Eff_j, approves sleeves sequentially within B_cap = GBP 195.0 million, and maps the resulting slate to the formal 2027 program verdict (Authorize Full Core Expansion). Every business definition, formula, horizon, unit, and exclusion is pinned literally while all three econometric methodologies remain 100% silent; every valid structural estimator issues Authorize Full Core Expansion (3 sleeves: Macro-Funding Premia, Sterling Corporate Carry, Real-Asset Liability Overlay) while every naive, ML-CV, or textbook-misspecified route fails an unambiguous observable diagnostic on the shipped data.

## Prompt contract

May not drop: the leading whether-question (full 2027 balance-sheet expansion under Caledonian Sterling Assurance's GBP 195 million risk-capital cap, modifying the mix of sleeves, or holding at the anchor sleeve) and all three deliverables by type each anchored to its own operational choice (short slide deck opening with the recommendation for the January allocation vote, workbook checking sleeve returns and risk assumptions before committing funds, CSV carrying each sleeve's approval status to load 2027 limits into the risk engine), with the six exact required calibration outputs pinned in Charter Sections 2 through 6. May not add: any method name, stacked 6-metric checklist, closing document list, compressed AI vocabulary, hint word, warning, attached file name, persona or title, rounding instruction, candidate-set count ("five sleeves"), UK spelling, ampersand, non-ASCII character, or LLM tell.

## Frontier check

Precedents: Step 1 cites L03 and N02 (self-confirming check: RidgeCV wins 5-fold CV MSE 17.519 < PCR-6 17.523 while shrinking lam_g by 66%, and 5-factor Carhart+g FM reaches CS R^2 = 0.761 while inflating lam_g 19x); Step 2 cites L07 and N04 (stopped at first story: OLS wins 5-fold CV RMSE 0.9326 < 1.4955 with dead lagged IV F = 0.86, while VAR+Cholesky, Student-t regression, LAD, and DCC-GARCH all inflate CC_cred nearly 3x); Step 3 cites L11 and N06 (unfinished chain: RW and VAR(1)-in-diff beat ECM on 1-month 5-fold CV 6.367% < 6.407% < 7.577%, all 10 pairwise spreads test I(1) with min ADF -2.31, and all 5 return series pass LB(6) with p >= 0.453).
Shallow path checks: Step 1 RidgeCV beats PCR-6 on 5-fold CV MSE while 5-factor FM residuals leave an 8.63x Marchenko-Pastur spike (golden K=6 gives 1.00x); Step 2 OLS beats structural slope on 5-fold CV RMSE while OLS/Cholesky and DCC-GARCH leave Corr(e1^2, e2^2) = +0.6058 and +0.5975 (golden -0.0102) and lose 587.1 LL to Skew-t PML; Step 3 RW/VAR-diff win 1-month CV while failing Johansen Trace (r<=1: 52.9 > 47.9) and losing 36-month OOS tracking error by 3.2x-4.2x (22.24%-29.53%/yr vs VECM 7.04%/yr).
Assumption made false: Step 1 assumes the 4 published factors span all priced systematic variance or CV-Ridge preserves moderate-variance factor risk premia (violated by 2 unlisted moderate-variance high-Sharpe factors in uk_portfolio_monthly_returns_2008_2026.csv); Step 2 assumes credit spreads are contemporaneously predetermined or Gaussian second moments identify bidirectional daily feedback (violated by non-Gaussian simultaneous credit-equity drawdown feedback in daily_sterling_credit_and_sleeves_2017_2026.csv); Step 3 assumes short-run monthly return covariances or difference-VARs scale to 5-year pension liability risk (violated by rank-2 multivariate cointegration in pension_liability_and_sleeves_2010_2026.xlsx + coupon_and_rpi_reset_log.ndjson).
Forcing: Golden 3-sleeve slate ({Macro_Funding_Premia, Sterling_Corporate_Carry, Real_Asset_Overlay}, cum SC GBP 174.47m vs GBP 195.0m cap, Authorize Full Core Expansion) holds with 0/2,940 Cartesian variant flips (worst corner hurdle gap 5.20 bps/%, worst cap slack GBP 17.20m), 3/3 independent seed matches, and 0/383 cross-shortcut cancellations; all 7 non-empty lattice drops, direct, rigorous, cutoff (+2 settings), generous, hedge (+2 settings), and all 3 over-corrected sides file wrong slates.
Noun swap: Swapping nouns against all 19 client examples, Arch 1 lineage, Arch 2 lineage, and task2 shares 0 lessons, 0 mechanisms, 0 moves, and distinct combination_structure (counterfactual_or_program_verdict); skeleton.py severity = none.
Run routes: generous (pushes Tactical_Credit_Overlay above 58.0, 10/100), calibrated (none: no shipped file observes true latent factor premia, structural credit feedback, or 2027-2031 realized sleeve efficiency), hedge (approves only Core_Gilt_Plus across w=15/25/45%, 10/100), cutoff (approves only Core_Gilt_Plus across lo/mid/hi cutoffs, 22/100).
Validation handles: None; no shipped file observes true latent premia, structural credit-shock parameters, or 2027-2031 sleeve outcomes, and no file pairs an oracle against a proxy.
Forward window: Forward 2027-2031 balance-sheet approval differs sharply from short-run historical return statistics due to 6-factor cross-sectional Macro-Funding risk pricing applied to 2027 sleeve betas, 10-day 99% equilibrium credit-shock solvency scaling, and 60-month cointegrated liability-surplus tracking variance across the 5 proposed 2027 sleeves.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Omitted moderate-variance high-Sharpe latent factors & noise in high-dimensional cross-sectional pricing (Giglio-Xiu 3-pass) | 4 published Carhart factors span priced systematic risk (5-factor FM CS R^2=0.761) or CV-Ridge/PLS mimicking preserves risk premia (wins 5-fold CV MSE) (L03, N02) | uk_portfolio_monthly_returns_2008_2026.csv 240x228 return spectrum vs Marchenko-Pastur bulk edge (e5=9.00x, e6=7.92x, 5-factor residual=8.63x vs K=6 1.00x) | None (passes 24/24) | Kept |
| S2: Label-free non-Gaussian higher-moment / structural-GARCH simultaneous daily credit-equity feedback (Lanne-Meitz-Saikkonen / Sentana-Fiorentini) | Credit spreads are predetermined within the day in OLS/VAR+Cholesky/Student-t/LAD/DCC-GARCH (OLS wins 5-fold CV, lagged IV F=0.86) (L07, N04) | Higher-moment residual independence & Skew-t PML across daily_sterling_credit_and_sleeves_2017_2026.csv (Corr(e1^2,e2^2)=+0.606 vs -0.010, dLL=+587.1, loop stability |alpha*beta|=0.454 vs 2.20) | None (passes 24/24) | Kept |
| S3: Multivariate rank-2 cointegrated 5-year liability hedging (Johansen VECM / DOLS+ECM / FMOLS+ECM) | Monthly return covariances or VAR-in-differences scale to 5-year pension liability risk after flat pairwise ADF (min -2.31), flat LB(6) (p>=0.453), and 1M CV victory (L11, N06) | Johansen trace/maxeig across total-return log indices reconstructed from pension_liability_and_sleeves_2010_2026.xlsx + coupon_and_rpi_reset_log.ndjson (Tr=[149.7, 52.9, 23.2]) + 36M OOS TE (7.04% vs 29.53%) | None (passes 24/24) | Kept |
| Giglio-Xiu with T > N and e6 > 18x MP | CV-tuned Ridge mimicking | Asset return spectrum | RidgeCV barely shrank v5, v6 (726.8 vs 764.7) | Rejected |
| Rank-1 cointegrated LDI system | Single-equation static Engle-Granger OLS | Multivariate Johansen test | Static OLS closer under r=1 without 3 permanent trends | Rejected |

## Stump factorial

Reflex route: All Layer-1 hygiene cleanly resolved (GBP excess-return & decimal alignment, UK bank-holiday exclusion & 2021 bps-to-pp cutover, coupon & RPI total-return index reconstruction), every hard step taken the hurried way (RidgeCV lam_g = +182.4 bps/yr, OLS/Cholesky CC_cred = 20.32%, 1M MVO TE_5y = 7.545%/yr) -> approves only 1 sleeve (Core_Gilt_Plus, Eff 59.31; all 3 golden sleeves crash to 33.6-39.4 < 58.0), earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (Full-spectrum 3-pass latent-factor risk premium & Sharpe) | stump | RidgeCV mimicking (+182.4 bps/yr, SR 0.254) | L03, N02 | Macro_Funding_Premia drops to 39.4 < 58; Core_Gilt_Plus swaps in (wrong set) | Approves 2 sleeves {Macro_Funding_Premia, Core_Gilt_Plus}; earns 35/100 | No: 4 steps remain; K=4 scree-elbow PCA shortcut keeps 0% of R1 and flips call |
| S2 (Label-free non-Gaussian simultaneous credit-equity unmixing) | stump | OLS / VAR+Cholesky (beta -6.633, CC 20.32%) | L07, N04 | Sterling_Corporate_Carry crashes to 33.62 < 58; Core_Gilt_Plus swaps in (wrong set) | Approves 2 sleeves {Sterling_Corporate_Carry, Core_Gilt_Plus}; earns 35/100 | No: 4 steps remain; single-equation Student-t regression keeps 0% of R2 and flips call |
| S3 (Multivariate rank-2 VECM 5-year liability hedging) | stump | 1-Month MVO (TE 7.545%/yr, h_real 18.01%) | L11, N06 | Real_Asset_Overlay crashes to 37.08 < 58; Core_Gilt_Plus swaps in (wrong set) | Approves 2 sleeves {Real_Asset_Overlay, Core_Gilt_Plus}; earns 35/100 | No: 4 steps remain; overlapping 12-month return MVO misses TE_5y and h_real and flips call |
| L1 (GBP FX/units, UK holidays/bps cutover, coupon/RPI total-return rebuild) | reflex | Cleanly resolved by every careful run | R01, R02 | Same call (3 golden sleeves) | Reflex route still approves only Core_Gilt_Plus (10/100) | Yes (hygiene only, never decides) |

## Open members

Direct route: Reading each archive raw via univariate Fama-MacBeth (lam_g = -2,325.6 bps/yr), daily OLS (CC_cred = 20.32%), and 1-month MVO (TE_5y = 7.545%/yr) crashes all three golden sleeves below 58.0 (-202.5, 33.62, 37.08) and approves only Core_Gilt_Plus (count 1 instead of 3), failing all three open members.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Macro_Funding_Premia | +21.91 above 58.0 (Eff 79.91, #1 Approved) | 6.02 | 39.40 (Rejected) | -202.50 (Rejected) | S1 |
| Sterling_Corporate_Carry | +15.16 above 58.0 (Eff 73.16, #2 Approved) | 2.06 | 33.62 (Rejected) | 33.62 (Rejected) | S2 |
| Real_Asset_Overlay | +14.71 above 58.0 (Eff 72.71, #3 Approved) | 3.70 | 37.08 (Rejected) | 37.08 (Rejected) | S3 |
| Core_Gilt_Plus | +5.26 above 58.0 (Eff 63.26, #4 Capped Out) | 0.05 | 59.31 (Approved #1) | 59.31 (Approved #1) | forced |
| Tactical_Credit_Overlay | -11.14 below 58.0 (Eff 46.86, Rejected Hurdle) | 1.71 | 16.56 (Rejected) | 9.13 (Rejected) | forced (flips above 58.0 on S1/S2/S3 over-correction and generous) |

## Leak review rulings

Every mechanical `REVIEW` line from `task1/leak_check_report.md` (0 `LEAK`s) and both isolated `leak-reader` passes (Pass 1 `MINOR`, Pass 2 `CLEAN`) is adjudicated below:

- **Sweep 3 (`caledonian_2027_capital_allocation_charter.pdf`, verdict option & Committee name):** Harmless. Charter Section 2.2 neutrally enumerates all four possible formal 2027 Investment Committee program verdicts (`Authorize Full Core Expansion`, `Authorize Modified Core Expansion`, `Authorize Tactical Overhaul`, `Hold at Core Gilt-Plus Anchor`) as part of the governing decision table without selecting, endorsing, or hinting at any outcome.
- **Sweep 4 (`caledonian_2027_capital_allocation_charter.pdf`, 12/25 stump-paragraph terms):** Harmless. Matched tokens are ordinary institutional governance words (`sleeves`, `approved`, `result`, `portfolio`, `pricing`, `independent`, `annualized`, `corporate`, `coupon`, `pension`, `return`, `strictly`) required to state business definitions; zero econometric method names, estimator hints, or textbook cues appear (Charter Section 4.2(b) replaced `"exogenous"` with `"standalone"` in Pass 2).
- **Sweep 6 (`caledonian_2027_capital_allocation_charter.pdf` and `sleeve_mandate_schedule_2027.json`, Gate G ranking check):** Harmless. Both files list the five proposed 2027 sleeves alongside neutral mandate blueprint inputs (`y0_j`, `beta_g_j`, `fee_j`, `base_j`, `m_c_j`, `u_L_j`, `N_j`); neither file ranks sleeves, computes efficiency scores, or implies a winning slate (confirmed by isolated `leak-reader` Pass 1 and Pass 2).
- **Sweep 11 (`prompt.txt`, shell quota):** Harmless. `voice-check.py` flags `whether` (33% of N=3), `for` (33% of N=3), and `csv+pptx+xlsx` (67% of N=3) purely due to the small three-task repo denominator (`task1`, `task2`, `task3`), where any single prompt holds 33% (> 20%/30% caps); the revised 480-char `task1` Arch 3 shell (`whether` / `for` / `csv+pptx+xlsx`) differs cleanly from `task1` Arch 1 (`what` / `the` / `csv+xlsx`) and Arch 2 (`which` / `report` / `pptx+xlsx`).
- **Isolated `leak-reader` Pass 1 (`MINOR`) -> Pass 2 (`CLEAN`):** All five Pass 1 realism and wording items (`"exogenous"` -> `"standalone"` in Charter 4.2(b), full 82 England & Wales bank holidays including `2026-12-28` Boxing Day Substitute, Charter sign-off moved to `29 December 2026`, uniform `T+2` London settlement, administrator-based `extract_pull_date` and weekday `inception_date`, 6-decimal JSON quantile `2.326348`) were fixed in `build.py` and verified `CLEAN` with zero regressions in Pass 2.

