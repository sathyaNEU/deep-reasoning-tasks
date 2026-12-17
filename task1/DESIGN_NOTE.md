# task1 (Architecture 2): Limmat Vorsorge Cooperative 2027 strategic restructuring mandate

## Stump core

```text
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Buyout_Expansion | top-k | 60.15 | 2.91 | 114.1 | 113.3 | 102 | S3 |
| Core_Equity_Tilt | top-k | 58.73 | 5.49 | 28.83 | 74.76 | 32.14 | forced |
| Hedged_MultiFactor | top-k | 69.28 | 2.07 | 82.07 | 101.4 | 79.38 | S1 |
| Unhedged_Balanced | top-k | 38.05 | 1.45 | 98.57 | 102.3 | 88.84 | S2 |

| Run route | Call | Buyout_Expansion | Core_Equity_Tilt | Hedged_MultiFactor | Unhedged_Balanced |
|---|---|---|---|---|---|
| cutoff | wrong | 115 | 5.802 | 72.57 | 99.25 |
| generous | wrong | 13.74 | 78 | 44.11 | 17.5 |
| hedge | wrong | 101.6 | 36.49 | 80.58 | 79.39 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_c_imp_100m | R1 | 38.96 | 36.2 to 47.77 | moves | - | - | lost |
| S1_zeta_active | R1 | 0.5446 | 0.5282 to 0.564 | moves | - | - | lost |
| S2_beta_struct | R2 | -4.841 | -5.087 to -4.44 | - | moves | - | lost |
| S2_rc_rate_2027 | R2 | 8.091 | 7.567 to 8.611 | - | moves | - | lost |
| S3_alpha_pe_2027 | R3 | -141.6 | -186.6 to -87.39 | - | - | moves | lost |
| S3_gpme_ratio | R3 | 0.951 | 0.9224 to 0.9795 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 25.0 |
| R2 | S2 | 25.0 |
| R3 | S3 | 25.0 |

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
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task1
```

Unobserved part: The 2027 forward Risk-Adjusted Return on Stress Capital ratio RAROC_k (in bps/yr of net incremental excess return per 1% of structural stress risk capital) across four discrete candidate 2027 strategic restructuring mandates (Core Equity Tilt, Unhedged Balanced, Buyout Expansion, and Hedged Multi-Factor Equity), governed by three unobserved financial-econometric quantities that no single table or formula directly holds: (1) the institutional active-manager equity price elasticity zeta_active (0.5446) and 2027 basket equilibrium market-clearing reallocation price impact c_imp (38.96 bps per CHF 100M deployed across the 5-year horizon) when heterogeneous investor classes (passive indexers with beta_0 = 1, active institutional funds, quant-arbitrage funds, and custodial residual float) jointly clear prices under persistent common latent demand shocks; (2) the structural causal sovereign-rate portfolio duration beta_struct (-4.841% per +100 bps exogenous rate shock) and 2027 21-day 99% structural rate-stress capital ratio RC_rate (8.091% of NAV) separated from simultaneous intraday flight-to-safety yield reaction (alpha_fts = +0.0897) and contaminated reduced-form yield variance; and (3) the risk-adjusted lifetime private-buyout valuation multiple GPME_hist (0.9510x) and forward 2027 annualized risk-adjusted buyout net alpha alpha_pe_2027 (-141.6 bps/yr after the negotiated +40 bps/yr 2027 fee rebate) when levered buyout funds carry true systematic equity beta near 2.05 masked by smoothed, conservative interim NAV appraisals.

Instruments: Three strictly disjoint institutional archives observe partial facets with distinct econometric blind spots: (1) institutional_holdings_2023_2026.csv + mandate_charters_registry.sqlite + equity_reallocation_baskets_2027.json observe 48 institutional funds plus custodial residual float across 80 equities over 16 quarters where persistent common stock latent demand xi (AR(1) = 0.88) moves weights and market capitalization simultaneously, so Holdings OLS / fund-quarter FE wins 5-fold CV RMSE (0.4917 vs KY-IV 0.5668) while inflating c_imp nearly 2x to 77.02 bps/100M, Lagged-ME 2SLS inflates c_imp to 72.91, Realized-Peer 2SLS inflates c_imp to 72.96, and reduced-form Return-on-Active-Flow OLS understates c_imp to 20.41 via contrarian active supply; (2) daily_cross_asset_returns_2019_2026.csv + central_bank_and_earnings_calendar.tsv + stress_capital_framework_2027.json observe 14 multi-asset sub-sleeves across 2,000 trading days in 4 volatility regimes where intraday flight-to-safety feedback reverses contemporaneous covariance, so Pooled OLS wins 5-fold CV RMSE (0.9116 vs structural 1.1029) while filing beta = +0.426 and RC_rate = 0.803%, Policy-Day Subset OLS files beta = -0.943 and RC_rate = 1.777%, Normal-Day OLS files beta = -0.626 and RC_rate = 0.575%, and first-moment 2SLS on calendar indicators has F = 0.94; (3) private_buyout_cashflows_1981_2025.xlsx + public_benchmark_total_returns.ndjson + private_mandate_terms_2027.json + fund_administrator_audit_log.txt observe 320 fully settled buyout funds across 1981-2025 vintages paired with 184 quarters of public equity, Treasury, and levered public benchmark returns plus interim appraised NAVs, so beta=1 Kaplan-Schoar PME files GPME = 1.0781 and alpha = +307.3 bps/yr, Raw NAV CAPM files +703.7 bps/yr, 4-lag Dimson de-smoothed NAV regression boosts NAV R-squared from 0.4666 to 0.8039 while still filing beta = 1.187 and alpha = +187.3 bps/yr, and raw pooled IRR spread files +270.4 bps/yr.

Referee: Three orthogonal self-contained observable diagnostics force the structural estimators without observing any target parameter or 2027 mandate RAROC: (1) on Step 1, orthogonality |t(u, Z_ky)| between active/arbitrage demand residuals and the counterfactual leave-one-out equal-weighted mandate-universe capacity instrument (golden 0.00 vs Holdings OLS 67.20, Lagged-ME 2SLS 61.14, Realized-Peer 2SLS 64.97, while 5-fold CV RMSE inverts 0.4917 < 0.5668); (2) on Step 2, 4-regime structural-shock joint-diagonalization chi2 = sum_s N_s * corr(eps1_s, eps2_s)^2 (golden 2.55, p > 0.25 vs Pooled OLS 261.6, Policy-Day OLS 229.9, Cholesky-2 245.7, while 5-fold CV RMSE inverts 0.9116 < 1.1029); (3) on Step 3, max 16-quarter Euler pricing error across Treasury RF, public equity MKT, and the 1.5x levered public benchmark (golden 1.23% vs Kaplan-Schoar PME 15.16%, paired with cash-flow CAPM GMM beta_dlp = 2.012 rejecting 4-lag Dimson NAV beta 1.187 by 0.825 beta units). Combined falsification norm: golden 2.01 vs hurried 70.8, peer/Chol/KS 68.5, rigorous 104.0 (34x to 52x separation).

Strongest standard route: Rigorous textbook econometrics across all three streams (Lagged-ME 2SLS instrumenting market cap with prior-quarter market cap on Step 1 -> zeta_active = 0.2420, c_imp = 72.91 bps/100M; Policy-Day Subset OLS restricting rate regressions to central-bank policy and auction days on Step 2 -> beta = -0.943, RC_rate = 1.777%; 4-lag Dimson / Getmansky-Lo-Makarov de-smoothed quarterly NAV beta regression on Step 3 -> beta_dimson = 1.187, alpha_pe_2027 = +187.3 bps/yr) recommends Buyout Expansion (RAROC 102.0 vs Hedged Multi-Factor 79.38) and earns 10/100; refuted by exogenous mandate-capacity orthogonality (|t| = 61.14), 4-regime covariance diagonalization (chi2 = 229.9), and cash-flow CAPM beta / Euler pricing closure. The aggressive over-correction route (generous: over-elastic c_imp = 8.57, doubled rate risk RC_rate = 18.21%, over-penalized buyout alpha = -661.6 bps/yr) recommends Core Equity Tilt (RAROC 78.00 vs Hedged Multi-Factor 44.11) and also earns 10/100.

Said out loud: S1: "Equilibrium stock market capitalization is simultaneously determined by institutional latent demand shocks across heterogeneous investor classes, so price elasticity must be identified from counterfactual mandate-universe capacity and inverted stock by stock" -> leaves 4 dependent steps (reconciling multi-currency institutional holdings to exact CHF market-cap shares, constructing leave-one-out equal-weighted mandate-universe capacity instruments from SQLite eligibility charters, fitting investor-class demand elasticities via 2SLS/GMM, and inverting the 80x80 heterogeneous-ownership market-clearing Jacobian over the 2027 target equity basket; coded 1-fact shortcut using pooled KY-IV across all institutions without investor-class clearing misses c_imp at 24.19 vs 38.96 and keeps 0% of R1). S2: "Sovereign yields and multi-asset returns react simultaneously within the trading day through flight-to-safety feedback while equity volatility also rises on policy days, requiring multi-regime covariance joint diagonalization to recover structural duration and rate volatility" -> leaves 4 dependent steps (aligning Zurich/Eurozone trading calendars and aggregating 14 sub-sleeves to composite portfolio returns, partialing out global macro controls, solving 4-regime Gaussian heteroskedastic MLE or joint-diagonalization GMM across Normal, Policy/Auction, Earnings-Peak, and Macro-CPI regimes, and extracting decontaminated Policy-regime structural rate volatility into the 21-day 99% equilibrium stress capital formula; coded 1-fact shortcut using the naive 2-regime Rigobon-Sack ratio Delta_Omega_12 / Delta_Omega_11 without alpha feedback fails at beta = -1.028 and RC_rate = 1.937%, keeping 0% of R2 and flipping the call to Unhedged Balanced). S3: "Private buyout funds carry high levered equity beta masked by conservative interim NAV appraisals and understated by beta=1 public-market-equivalent discounting, requiring a multi-horizon exponential-affine stochastic discount factor calibrated to public markets" -> leaves 4 dependent steps (reconciling gross-vs-net carried-interest cash flows across administrator cutovers, calibrating exponential-affine SDF parameters (a, b) jointly solving Treasury and equity Euler equations, discounting multi-vintage J-curve capital calls and distributions to compute GPME and solve the exact Direct-GPME zero-NPV annualized rate, and applying the 2027 +40 bps/yr co-invest fee rebate; coded 1-fact shortcut using linear OLS of fund IRR on vintage market return suffers severe log-normal Jensen convexity and J-curve reinvestment distortion, filing GPME = 0.8611 and alpha = -353.5 bps/yr and keeping 0% of R3).

Worth: S1 worth 11.5 RAROC points on Hedged_MultiFactor (5.5x family spread 2.07; S1_zeta_active band 0.5282 to 0.5640, S1_c_imp_100m band 36.20 to 47.77 bps/100M); S2 worth 58.8 RAROC points on Unhedged_Balanced (40.4x family spread 1.45; S2_beta_struct band -5.087 to -4.440, S2_rc_rate_2027 band 7.567% to 8.611%); S3 worth 34.7 RAROC points on Buyout_Expansion (11.9x family spread 2.91; S3_gpme_ratio band 0.9224 to 0.9795, S3_alpha_pe_2027 band -186.6 to -87.39 bps/yr). Golden call margin on Hedged_MultiFactor (69.28) is +9.12 RAROC points over runner-up Buyout_Expansion (60.15) and +10.55 over Core_Equity_Tilt (58.73), with 36-variant margin range [+7.14, +9.98] (full spread 2.84; min_margin / full_spread = 2.52x; gold_margin / half_spread = 6.43x) and 0/1,728 flips across the full 12x12x12 cross-product of all structural variants (worst corner margin +5.29).

Regimes: S1 holds uniformly across all 48 institutional funds, 80 equities, and 16 quarters (verified by 3 leave-4-active-fund-out jackknives, trimmed AUM, institutional-only Z, lagged-AUM Z, 2-step GMM, sub-window 2023-Q3, exact nonlinear Newton, and diagonal approximation); S2 holds uniformly across all 2,000 trading days and 14 sub-sleeves (verified by 4 chronological 400-day block jackknives, 3-regime subset dropping Macro-CPI, Student-t heavy-tail MLE, raw no-macro partial-out, and 2 sub-windows); S3 holds uniformly across all 320 settled funds and 184 benchmark quarters (verified by 4 stratified 25%-fund jackknives, quarterly vs multi-horizon Euler GMM, closed-form log-normal SDF, Driessen-Lin-Phalippou cash-flow CAPM GMM, active-window calibration, post-1985 vintages, and 2.5%/5% TVPI trims). Zero hidden subgroups or isolated defects.

Sharp: S1: (1) Holdings OLS / Fund-Quarter FE strictly beats structural KY-IV on 5-fold row-level CV RMSE (0.4917 vs 0.5668) while Lagged-ME 2SLS and Realized-Peer 2SLS mimic standard econometric fixes; (2) requires constructing a counterfactual leave-one-out mandate-universe capacity instrument from SQLite charters plus inverting the heterogeneous-ownership market-clearing Jacobian, verified by |t(u, Z_ky)| = 0.00 vs 61-67; (3) eligibility charters and exogenous client AUM flows live in SQLite while multi-currency holdings live in a 35k-row CSV and target basket weights in JSON; (4) passive indexers (beta_0 = 1) hold 47.9% of the 2027 basket vs 31.2% market-wide, creating nonlinear harmonic elasticity sensitivity; (5) owns S1_zeta_active and S1_c_imp_100m in R1. S2: (1) Pooled OLS strictly beats structural Rigobon on 5-fold CV RMSE (0.9116 vs 1.1029) while Policy-Day OLS produces a plausible modest -0.943 duration and 1st-moment 2SLS fails with F = 0.94; (2) requires 4-regime second-moment covariance joint diagonalization backed by chi2 = 2.55 vs 230-262; (3) calendar regime dates live in TSV while 14 sub-sleeve daily returns live in a 28k-row CSV and stress parameters in JSON; (4) stress capital depends nonlinearly on beta_struct, feedback multiplier 1/(1 - alpha*beta), and decontaminated Policy-regime structural rate vol; (5) owns S2_beta_struct and S2_rc_rate_2027 in R2. S3: (1) 4-lag Dimson de-smoothed NAV regression boosts NAV R-squared from 0.4666 to 0.8039 while beta=1 KS-PME is standard institutional practice; (2) requires exponential-affine SDF calibration jointly satisfying RF and MKT Euler equations (1.23% max Euler error vs KS-PME 15.16%) and confirmed by DLP cash-flow CAPM GMM; (3) historical fund calls/distributions and damped NAVs sit in a multi-sheet XLSX workbook while 46-year public benchmarks sit in NDJSON and 2027 fee terms in JSON; (4) nonlinear J-curve discounting plus 2027 +40 bps/yr fee rebate separate lifetime GPME from forward net alpha; (5) owns S3_gpme_ratio and S3_alpha_pe_2027 in R3.

Earns: On the v6 rubric (R1 25, R2 25, R3 25, REC 15, IF 10 = 100): golden 100; any single hard step lost alone 60; any two hard steps lost (R1+R2, R1+R3, R2+R3) 35 (<= 45 bar, < 40 house target); any single stump fixed alone on reflex 35 (<= 33.3% gain above 10); reflex route 10; rigorous standard route 10; cutoff (+ 2 grid settings), generous, and hedge (+ 2 grid settings) routes all 10. Extended cross-shortcut anti-cancellation audit across all 88 multi-step shortcut combinations (including Holdings OLS, Lagged-ME 2SLS, Peer 2SLS, Return-on-Flow OLS, Pooled OLS, Policy-Day OLS, Normal-Day OLS, KS-PME, Dimson NAV, Raw NAV CAPM, Direct IRR): 0/88 cancellations.

## Build brief

World: Limmat Vorsorge Cooperative (Zurich, Switzerland; CHF 18.5B member-owned institutional pension cooperative; personas Tiziana Hunziker, Marcello Hirt, Gabriele Fischer drawn via guard.py names --geo ch --seed 2027) selects one of four candidate 2027 strategic restructuring mandates (Core Equity Tilt, Unhedged Balanced, Buyout Expansion, Hedged Multi-Factor Equity) for its 2027-2031 investment cycle (H = 5.0 years) by maximizing Forward Risk-Adjusted Return on Stress Capital: RAROC_k = [mu_pub_k + w_pe_k * alpha_pe_2027 - (Q_pub_k / 100) * (c_imp / 5.0) - fee_k] / sqrt(rc_base_k^2 + (d_rate_k * rc_rate_2027)^2). All three streams simulate authentic Swiss/European institutional market systems directly from the exact array generators and seeds fixed in generator/core.py (seeds 202711, 202712, 202803).

Frozen: Do not alter any core.py DGP parameter, seed (202711, 202712, 202803), sample size (N1=80, I1=48+1, T1=16; T2=2000, S2=14; N3=320, T3=184), mandate blueprint parameter (MANDATES dict, H_YEARS=5.0), 2027 fee rebate (+40 bps/yr), golden values (zeta_active=0.5446, c_imp=38.96 bps/100M, beta_struct=-4.841, rc_rate_2027=8.091%, gpme_ratio=0.9510, alpha_pe_2027=-141.6 bps/yr, winning mandate Hedged Multi-Factor Equity at RAROC=69.28 vs runner-up Buyout Expansion 60.15), honest bands, 36-variant stability, 0/1,728 cross-product stability, or 0/88 anti-cancellation guarantee.

Files: 15 usable files across 9 distinct formats under target/ (zero boilerplate cleaning quartet):
1. limmat_2027_restructuring_charter.pdf (governing standard PDF, signed by Tiziana Hunziker via officepdf.py): pins every business WHAT: the four candidate 2027 restructuring mandates and exact RAROC_k formula with H = 5.0 years (noting mu_pub_k and fee_k are already net of currency-hedging roll costs and exclude ancillary securities-lending revenue, direct real estate, and statutory BVG liabilities), CHF valuation basis, exact definitions of active institutional equity price elasticity (percentage drop in active institutional shares demanded per 1% market-price rise holding AUM and fundamentals fixed) and equilibrium market-clearing reallocation price impact per CHF 100M deployed into the Q4 2026 holdings equilibrium (accounting for simultaneous portfolio rebalancing), 21-day 99% equilibrium sovereign-rate stress capital ratio driven by exogenous Policy/Auction-regime rate shocks after within-day market feedback clears, historical lifetime risk-adjusted buyout valuation multiple (quarter-end cash flows discounted to vintage-quarter start) and Direct-GPME annualized forward alpha net of the 2027 co-invest fee rebate, and operational structural-validity standards (demand-elasticity estimates must not confound price slope with concurrent demand shifts, rate sensitivity must isolate exogenous rate shocks from simultaneous flight-to-safety feedback across regimes, and private-market valuation must satisfy public-market no-arbitrage pricing across risk-free and equity benchmarks) without naming any estimator or method.
2. institutional_holdings_2023_2026.csv (large messy CSV #1, ~35,500 rows = 49 holders x ~45 eligible equities x 16 quarters, signed off by Marcello Hirt): Step 1 primary holdings archive with stock fundamentals (book-to-market, operating profitability, dividend yield, realized volatility), shares held, equity price, total fund AUM, outside-asset share, and quarter-end market cap; process-native hygiene: multi-currency CHF/EUR/USD holding valuations requiring conversion via quarterly FX table plus mid-2024 2-for-1 and 3-for-1 equity share splits reconciled cleanly to exact core.py W, w0, A, X, me arrays (uniform ISO dates and unique primary keys throughout).
3. mandate_charters_registry.sqlite (SQLite database with tables fund_master, mandate_eligibility, fund_aum_flows, quarterly_fx_rates): Step 1 companion archive storing investor classes (passive_indexer, active_institutional, quant_arbitrage, custodial_residual), quarterly charter stock eligibility sets I_{i,t}, exogenous net client cash flows, and CHF/EUR/USD FX rates.
4. equity_reallocation_baskets_2027.json (JSON): as-of Q4 2026 target equity reallocation weights v_2027 across the 80 equities and the four candidate 2027 mandate blueprints (mu_pub, Q_pub, w_pe, d_rate, rc_base, fee).
5. daily_cross_asset_returns_2019_2026.csv (large messy CSV #2, ~28,700 rows = 2,000 active trading days + Zurich/Eurozone holiday settlement rows x 14 multi-asset sub-sleeves): Step 2 primary daily return tape holding sub-sleeve total returns, 10Y benchmark sovereign yield levels/changes, and global FX/commodity macro factor; process-native hygiene: Zurich vs Eurozone bank-holiday settlement markers (non-trading holiday rows cleanly excluded before daily return differencing) and 2022 yield-unit transition (bps vs percentage points) reconciled to exact core.py y1, r_sleeves, c_macro arrays.
6. central_bank_and_earnings_calendar.tsv (TSV): dated trading-day market-event calendar tagging Normal, Policy_Auction, Earnings_Peak, and Macro_CPI_QuarterEnd trading days (Step 2 companion).
7. stress_capital_framework_2027.json (JSON): filed 21-day 99% horizon specification (z_99 = 2.32635, trading days = 21), the 14 multi-asset sub-sleeve composite weights w_s, and mandate baseline stress capital parameters (Step 2 companion).
8. private_buyout_cashflows_1981_2025.xlsx (multi-sheet institutional private-markets workbook with tabs Cashflow_Ledger ~12,500 rows, Quarterly_NAV_Reports ~7,500 rows, Fund_Metadata 320 rows, Admin_Key_Map, signed off by Gabriele Fischer): Step 3 primary archive covering 320 fully settled institutional buyout funds across 1981-2020 vintages; process-native hygiene: legacy fund-administrator ID cutover in 2008 reconciled via Admin_Key_Map and gross distribution notices reconciled net of carried interest to exact core.py calls, dists, navs arrays.
9. public_benchmark_total_returns.ndjson (NDJSON): 184 quarterly observations (1981-Q1 to 2026-Q4) of public equity total return R_m, risk-free Treasury total return R_f, and two institutional public benchmark series (1.5x levered public equity and 50/50 balanced index) (Step 3 companion).
10. private_mandate_terms_2027.json (JSON): filed 2027 co-investment management-fee reduction (+40 bps/yr vs legacy 2.0% fee) (Step 3 companion).
11. fund_administrator_audit_log.txt (plain-text quarterly audit log): custodian liquidation audit confirming 100% settled cash-flow closure on all 320 funds (Step 3 companion).
12. bvg_actuarial_solvency_filings_2024_2025.xml (XML unlabelled distractor #1): historical Swiss BVG statutory liability valuation summary, out of scope for 2027 active growth-sleeve mandate selection.
13. swiss_real_estate_appraisal_index_2026.json (JSON unlabelled distractor #2): domestic direct Swiss real estate cap-rate benchmark, out of scope for the four equity/rates/buyout candidate mandates.
14. chf_fx_forward_roll_quotes_2026.tsv (TSV unlabelled distractor #3): weekly 3-month CHF/EUR and CHF/USD currency-hedging forward-point quotes already netted inside the filed mandate excess-return schedules.
15. securities_lending_fee_extract_2025.csv (CSV unlabelled distractor #4): 2025 general-collateral equity securities-lending rebate summary by equity ticker, excluded from strategic mandate RAROC under the restructuring charter.

Never filed: Never mention Koijen, Yogo, counterfactual mandate-universe instrument, inelastic markets, Rigobon, Sack, identification through heteroskedasticity, joint diagonalization, Korteweg, Nagel, GPME, exponential-affine SDF, Driessen, Lin, Phalippou, Dimson, Getmansky, Lo, Makarov, or any estimator/method name in prompt.txt or any target/ file. Never include signpost columns (e.g. instrument_me_hat, regime_var_flag, true_beta, appraisal_damp_factor) or oracle targets. Keep internal factorial and variant-grid machinery strictly out of shipped deliverables and submission writeups.

Goldens: Two authentic domain-native deliverables matching prompt.txt (exact numbers from generator/figures.json, scrubbed via postprocess.py):
1. limmat_2027_mandate_analysis.xlsx: executive institutional quant-research workbook with 5 authentic domain-native tabs: Executive Recommendation (opens directly on Hedged Multi-Factor Equity as the recommended 2027 mandate, rejected alternatives, and the 6 single-step structural outputs), Equity Market Clearing (Step 1 multi-currency reconciliation, investor-class demand elasticities, and 2027 basket equilibrium price impact), Sovereign Rate Stress (Step 2 trading-calendar alignment, multi-regime rate-portfolio sensitivity, and 2027 21-day 99% rate-stress capital), Private Buyout Valuation (Step 3 liquidated cash-flow audit, public-benchmark Euler calibration, lifetime GPME multiple, and forward 2027 net buyout alpha), and Mandate RAROC Ranking (Combine RAROC_k comparison across all four candidate mandates).
2. limmat_2027_trustee_briefing.pptx: concise 6-slide institutional Board of Trustees briefing opening on Slide 1 with the Hedged Multi-Factor Equity recommendation and headline single-step figures, followed by dedicated evidence slides for equity reallocation impact, sovereign-rate stress capital, private-buyout valuation, and final mandate RAROC comparison.

Free: Swiss equity ticker codes, fund names, sub-sleeve labels, buyout vintage labels, realistic Zurich pension cooperative prose inside limmat_2027_restructuring_charter.pdf, BVG XML formatting, and clean institutional financial presentation styling in Excel and PowerPoint.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Equity reallocation price impact from institutional market clearing | hard | S1 | Active institutional equity price elasticity zeta_active = 0.5446 (0.5282 to 0.5640) and equilibrium 2027 basket clearing price impact c_imp = 38.96 bps per CHF 100M deployed (36.20 to 47.77 bps/100M) | 25.0 |
| Independent step 2: Structural sovereign-rate stress capital under simultaneous market feedback | hard | S2 | Structural causal sovereign-rate portfolio sensitivity beta_struct = -4.841% per +100 bps shock (-5.087 to -4.440) and 2027 21-day 99% structural rate-stress capital ratio RC_rate = 8.091% of NAV (7.567% to 8.611%) | 25.0 |
| Independent step 3: Risk-adjusted private-buyout valuation and forward 2027 net alpha | hard | S3 | Historical liquidated buyout risk-adjusted lifetime multiple GPME_hist = 0.9510x (0.9224 to 0.9795) and forward 2027 risk-adjusted net buyout alpha alpha_pe_2027 = -141.6 bps/yr (-186.6 to -87.39 bps/yr) | 25.0 |

Pair test: Deleting Step 1 files leaves Steps 2 and 3 100% computable; deleting Step 2 files leaves Steps 1 and 3 100% computable; deleting Step 3 files leaves Steps 1 and 2 100% computable. From core.py figure matrix: S1 lost moves ONLY S1_zeta_active and S1_c_imp_100m (call flips to Buyout Expansion); S2 lost moves ONLY S2_beta_struct and S2_rc_rate_2027 (call flips to Unhedged Balanced); S3 lost moves ONLY S3_gpme_ratio and S3_alpha_pe_2027 (call flips to Buyout Expansion). In pairs: S1+S2 lost flips to Unhedged Balanced (35/100); S1+S3 lost flips to Buyout Expansion (35/100); S2+S3 lost flips to Buyout Expansion (35/100); all 3 lost (reflex) flips to Buyout Expansion (10/100). Zero error cancellation across all 7 non-empty lattice drops and all 88 extended cross-shortcut error combinations.

Combine: Evaluating RAROC_k = [mu_pub_k + w_pe_k * alpha_pe_2027 - (Q_pub_k / 100) * (c_imp / 5.0) - fee_k] / sqrt(rc_base_k^2 + (d_rate_k * rc_rate_2027)^2) across the four filed 2027 mandates yields Hedged Multi-Factor Equity = 69.28, Buyout Expansion = 60.15, Core Equity Tilt = 58.73, and Unhedged Balanced = 38.05 bps/yr per 1% stress capital. Winning mandate: Hedged Multi-Factor Equity (+9.12 RAROC points above runner-up Buyout Expansion). Combine RAROC figures are ungraded; only the final mandate selection call is graded at 15 points.

Points shape: Three independent hard steps at 25.0 / 25.0 / 25.0 (total 75.0, every share 20 to 30, largest single criterion 12.5 < 20), Final Recommendation 15.0 (call only), Instruction Following 10.0 = 100.0. One hard step lost alone earns 60; any two hard steps lost plus call earns 35 (<= 45 bar, < 40 house target); reflex, rigorous, cutoff, generous, and hedge routes all earn 10.

## Alternative paths

Valid routes: (1) Step 1 exact nonlinear Newton market-clearing equilibrium (vs full-matrix Jacobian) gives zeta_active = 0.5446, c_imp = 38.86 bps/100M, winning mandate Hedged Multi-Factor Equity; (2) Step 1 overidentified 2-step GMM with lagged-AUM and equal-weighted mandate instruments gives zeta_active = 0.5494, c_imp = 38.63 bps/100M (and diagonal stock-by-stock clearing gives 45.84 bps/100M), winning mandate Hedged Multi-Factor Equity; (3) Step 2 4-regime optimal or equal-weight joint-diagonalization GMM (and 3-regime MLE dropping Macro-CPI days, or Student-t heavy-tail MLE) gives beta_struct = -4.979 to -4.794, RC_rate = 8.035% to 8.251%, winning mandate Hedged Multi-Factor Equity; (4) Step 3 multi-horizon Euler GMM (horizons 1 to 16 quarters) gives GPME_hist = 0.9609, alpha_pe_2027 = -103.9 bps/yr, winning mandate Hedged Multi-Factor Equity; (5) Step 3 closed-form log-normal SDF gives GPME_hist = 0.9520, alpha_pe_2027 = -137.7 bps/yr, winning mandate Hedged Multi-Factor Equity; (6) Step 3 Driessen-Lin-Phalippou cash-flow CAPM GMM directly estimating cash-flow beta (2.012) and alpha gives GPME_hist = 0.9551, alpha_pe_2027 = -125.1 bps/yr, winning mandate Hedged Multi-Factor Equity. All 36 single-step structural variants and all 1,728 cross-product combinations select Hedged Multi-Factor Equity with worst corner margin +5.29.

Wrong approaches: (1) Textbook econometric and institutional-standard route (Holdings OLS or Lagged-ME 2SLS on Step 1 giving c_imp = 72.91 to 77.02 bps/100M; Pooled OLS or Policy-Day Subset OLS on Step 2 giving beta = +0.426 to -0.943 and RC_rate = 0.803% to 1.777%; beta=1 Kaplan-Schoar PME or 4-lag Dimson de-smoothed NAV beta on Step 3 giving alpha_pe_2027 = +187.3 to +307.3 bps/yr) recommends Buyout Expansion (RAROC 102.0 to 114.1 vs Hedged Multi-Factor 79.38 to 82.07). Ruled out by direct observable diagnostics on the shipped archives: Step 1 Holdings OLS and Lagged-ME 2SLS violate exogenous mandate-capacity orthogonality at |t| = 67.20 and 61.14 (golden 0.00); Step 2 Pooled OLS and Policy-Day OLS violate 4-regime structural-shock joint diagonalization at chi2 = 261.6 and 229.9 (golden 2.55, p > 0.25); Step 3 Kaplan-Schoar PME fails the 16-quarter RF/MKT/1.5x-levered Euler pricing identity by 15.16% (golden 1.23%) while 4-lag Dimson NAV beta (1.187) misses actual cash-flow systematic beta (2.012) by 0.825. (2) Aggressive over-correction route (over-elastic clearing c_imp = 8.57 bps/100M, doubled rate stress RC_rate = 18.21%, over-penalized buyout alpha = -661.6 bps/yr) over-corrects and recommends Core Equity Tilt (RAROC 78.00 vs Hedged Multi-Factor 44.11); ruled out by the same three structural orthogonality and Euler pricing closure tests.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Active institutional equity price elasticity zeta_active (0.5446) | modeling | Counterfactual mandate-universe orthogonality on institutional_holdings_2023_2026.csv & mandate_charters_registry.sqlite | 0.5282 to 0.5640 | self-confirming check: accepts Holdings OLS (0.2233) after winning 5-fold CV RMSE or Lagged-ME 2SLS (0.2420) ignoring persistent latent demand (L03, N02) | - | Step 1 result (Ask 1) |
| R2 | Equilibrium 2027 target equity basket clearing price impact c_imp (38.96 bps/100M) | validation | Charter market-clearing definition & equity_reallocation_baskets_2027.json | 36.20 to 47.77 bps/100M | self-confirming check: carries biased OLS/LagME elasticity (72.91 to 77.02 bps/100M) or contrarian return-on-flow OLS (20.41) or pooled-elasticity shortcut (24.19) (L03, N02) | R1 | Step 1 result (Ask 1) |
| R3 | Structural causal sovereign-rate portfolio sensitivity beta_struct (-4.841% per +100 bps) | uncertainty | 4-regime joint diagonalization on daily_cross_asset_returns_2019_2026.csv & central_bank_and_earnings_calendar.tsv | -5.087 to -4.440 | stopped at the first story: accepts Pooled OLS (+0.426) after winning 5-fold CV, Policy-Day Subset OLS (-0.943), or naive 2-regime covariance ratio (-1.028) ignoring policy-day equity vol shift (L07, N04) | independent: daily_cross_asset_returns_2019_2026.csv and central_bank_and_earnings_calendar.tsv | Step 2 result (Ask 2) |
| R4 | Forward 2027 21-day 99% structural rate-stress capital ratio RC_rate (8.091% NAV) | uncertainty | Charter 21-day 99% equilibrium stress identity & stress_capital_framework_2027.json | 7.567% to 8.611% | stopped at the first story: plugs attenuated OLS or Policy-Day duration and contaminated reduced-form rate vol, filing 0.803% to 1.937% (L07, N04) | R3 | Step 2 result (Ask 2) |
| R5 | Historical liquidated private-buyout risk-adjusted lifetime multiple GPME_hist (0.9510x) | decomposition-attribution | Public-market RF/MKT/1.5x-levered Euler closure on private_buyout_cashflows_1981_2025.xlsx & public_benchmark_total_returns.ndjson | 0.9224 to 0.9795 | dismissed own evidence: discounts levered buyout cash flows via beta=1 Kaplan-Schoar PME (1.0781x) or 4-lag Dimson NAV beta (1.0422x) or raw TVPI (1.49x) (L05, N03) | independent: private_buyout_cashflows_1981_2025.xlsx and public_benchmark_total_returns.ndjson | Step 3 result (Ask 3) |
| R6 | Forward 2027 risk-adjusted private-buyout net alpha alpha_pe_2027 (-141.6 bps/yr) | decomposition-attribution | Direct-GPME zero-NPV rate + 2027 +40 bps/yr fee rebate in private_mandate_terms_2027.json | -186.6 to -87.39 bps/yr | dismissed own evidence: reports +307.3 bps/yr from KS-PME Direct Alpha, +187.3 bps/yr from 4-lag Dimson NAV beta, or +270.4 bps/yr from raw IRR spread (L05, N03) | R5 | Step 3 result (Ask 3) |
| R7 | Recommended 2027 strategic restructuring mandate (Hedged Multi-Factor Equity) | synthesis | Charter non-additive RAROC_k maximization across the four filed 2027 mandates | exact (Hedged Multi-Factor Equity) | self-confirming check / stopped at the first story: selects Buyout Expansion (102.0-114.1), Unhedged Balanced (96.8), or Core Equity Tilt (78.0) instead of Hedged Multi-Factor Equity (69.28) (L03, L07, L05) | R2, R4, R6 | Recommendation |

Carry-forward: R1 and R2 belong exclusively to Independent step 1 (moved only by S1); R3 and R4 belong exclusively to Independent step 2 (moved only by S2); R5 and R6 belong exclusively to Independent step 3 (moved only by S3). The combined non-additive RAROC_k ratio table is ungraded Combine work feeding the 15-point Recommendation call (Hedged Multi-Factor Equity).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Active institutional equity price elasticity zeta_active | Missed | Missed | Right |
| R2 Equilibrium 2027 basket clearing price impact c_imp | Missed | Missed | Right |
| R3 Structural sovereign-rate portfolio sensitivity beta_struct | Missed | Missed | Right |
| R4 Forward 2027 21-day 99% rate-stress capital ratio RC_rate | Missed | Missed | Right |
| R5 Historical private-buyout risk-adjusted multiple GPME_hist | Missed | Partly | Right |
| R6 Forward 2027 risk-adjusted private-buyout net alpha | Missed | Missed | Right |
| R7 Recommended 2027 strategic restructuring mandate | Missed | Missed | Right |
| Roughly | 0 of 7 | 0.5 of 7 | 7 of 7 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json (measured on cut pack; corelib v6 score = 10 on reflex/rigorous/cutoff/generous/hedge, 35 even if 1 of 3 hard steps cracks)
Largest single hint: Naming Step 1's counterfactual mandate-universe market-clearing identification (or Step 2's 4-regime heteroskedastic covariance diagonalization, or Step 3's exponential-affine SDF Euler valuation) rescues 2 of 7 results (one step = 25 points) while leaving the other two independent hard steps unsolved and the recommendation wrong.
Pair estimate: 16.2 (measured careful-but-hurried score 16.2 on the v6 rubric; even if a 4.5-hour frontier solver cracks 1 of 3 hard steps unprompted, it lands at 35/100, strictly below both the 45 target and 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Candidate mandate set | Continuous optimization over weights vs four discrete filed 2027 mandates | Four discrete mandates in equity_reallocation_baskets_2027.json | limmat_2027_restructuring_charter.pdf Section 1 pins the exact four discrete candidate mandates |
| SF2 | Amortization horizon H | 1-year upfront impact charge vs 5-year strategic mandate amortization H = 5.0 | H = 5.0 years (2027-2031 strategic cycle) | limmat_2027_restructuring_charter.pdf Section 2 pins exact RAROC_k equation with H = 5.0 |
| SF3 | Step 1 currency and split basis | Raw mixed-currency holdings vs CHF-converted split-adjusted holdings | CHF-converted split-adjusted holdings via quarterly_fx_rates | limmat_2027_restructuring_charter.pdf Section 3 pins CHF valuation and split-adjusted share basis |
| SF4 | Step 1 equilibrium clearing convention | Full-matrix Koijen-Yogo Jacobian vs exact nonlinear Newton vs diagonal approximation | Full-matrix Jacobian (38.96); Newton (38.86) and diagonal (45.84) inside band | Same call (Hedged Multi-Factor Equity) across all 12 structural Step 1 variants |
| SF5 | Step 2 holiday and yield basis | Raw rows incl. non-trading holidays vs Zurich-aligned clean-return trading days | Clean trading days aligned across Zurich and Eurozone holidays | limmat_2027_restructuring_charter.pdf Section 4 pins active trading-day total returns and yield convention |
| SF6 | Step 2 structural estimator | 4-regime Gaussian MLE vs 4-regime GMM vs 3-regime MLE vs Student-t MLE | 4-regime Gaussian MLE (-4.841, 8.091%) | Same call (Hedged Multi-Factor Equity) and inside tight bands across all 12 structural Step 2 variants |
| SF7 | Step 2 stress capital horizon | 1-day VaR vs 21-day 99% structural Policy-regime rate-stress capital | 21-day 99% equilibrium rate-stress capital (z_99 * sqrt(21)) | limmat_2027_restructuring_charter.pdf Section 4 & stress_capital_framework_2027.json pin exact 21-day 99% definition |
| SF8 | Step 3 cash-flow basis | Gross pre-carry distributions vs net post-carry distributions reconciled to audit log | Net post-carry distributions across all 320 settled funds | limmat_2027_restructuring_charter.pdf Section 5 & fund_administrator_audit_log.txt pin net-of-carry basis |
| SF9 | Step 3 risk-adjusted estimator | Quarterly Euler GPME vs Multi-Horizon GPME vs Log-Normal SDF vs DLP Cash-Flow CAPM GMM | Quarterly Euler GPME (0.9510, -141.6 bps/yr) | Same call (Hedged Multi-Factor Equity) and inside tight bands across all 12 structural Step 3 variants |
| SF10 | Step 3 2027 fee adjustment | Legacy 2.0% fee alpha vs forward 2027 alpha including +40 bps/yr co-invest fee rebate | Forward 2027 alpha including +40 bps/yr co-invest fee rebate | limmat_2027_restructuring_charter.pdf Section 5 & private_mandate_terms_2027.json pin 2027 net-fee terms |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Four candidate 2027 mandate blueprints (mu_pub, Q_pub, w_pe, d_rate, rc_base, fee) | Core Equity Tilt, Unhedged Balanced, Buyout Expansion, Hedged Multi-Factor Equity | equity_reallocation_baskets_2027.json & limmat_2027_restructuring_charter.pdf Section 1 |
| Strategic mandate amortization horizon H | 5.0 years (2027-2031) | limmat_2027_restructuring_charter.pdf Section 2 |
| Q4 2026 target equity reallocation weights v_2027 | 80-equity vector summing to 1.0 | equity_reallocation_baskets_2027.json |
| 14 multi-asset sub-sleeve composite weights w_s | 14-sleeve vector summing to 1.0 | stress_capital_framework_2027.json (schedule pinned in limmat_2027_restructuring_charter.pdf Section 4) |
| 2027 rate-stress horizon and quantile | 21 trading days, 99% normal quantile z_99 = 2.32635 | stress_capital_framework_2027.json & limmat_2027_restructuring_charter.pdf Section 4 |
| 2027 negotiated private-buyout fee rebate | +40.0 bps/yr (1.60% vs legacy 2.00% fee) | private_mandate_terms_2027.json & limmat_2027_restructuring_charter.pdf Section 5 |
| Step 1 structural parameters (zeta_active, c_imp) | 0.5446, 38.96 bps/100M | Estimated from institutional_holdings_2023_2026.csv & mandate_charters_registry.sqlite (12-variant spread 0.5367-0.5585, 38.13-45.84) |
| Step 2 structural parameters (beta_struct, RC_rate) | -4.841, 8.091% NAV | Estimated from daily_cross_asset_returns_2019_2026.csv & central_bank_and_earnings_calendar.tsv (12-variant spread -4.979 to -4.548, 7.741%-8.437%) |
| Step 3 structural parameters (GPME_hist, alpha_pe_2027) | 0.9510x, -141.6 bps/yr | Estimated from private_buyout_cashflows_1981_2025.xlsx & public_benchmark_total_returns.ndjson (12-variant spread 0.9435-0.9609, -170.0 to -103.9) |

Variant battery: 36 variants of every modelled transport (12 per step across distinct estimator families, equilibrium solvers, sub-windows, trimming, and stratified jackknives, plus full 12x12x12 = 1,728 cross-product verification), all filing one answer (Hedged Multi-Factor Equity; 36-variant margin range +7.14 to +9.98, min_margin / full_spread = 2.52x, worst 1,728-combo corner margin +5.29).

## Tried and rejected

- Architecture 1 (Vespera Quantitative Partners 2027 gross exposure multiple: Stambaugh-Nickell panel predictive bias + ETF co-holding SARAR + CRE ordered margin tiers): retired after Platform Run 1 (4h 37m, 300+ tool calls) scored 0.60 (Holistic Audit v6 score 2/5, route REDESIGN). Step 1 Stambaugh-Nickell stumped Run 1 completely, but Run 1 cracked Step 2 via R17 spatial 2SLS W*p -> W*y + Leontief inverse (enabled by an explicit exogenous peer shock column) and cracked Step 3 via R18 48-node GH Chamberlain-Mundlak CRE ordered logit (enabled because CRE beat RE on single-table AIC/BIC/LOO-CV). Full re-root executed with zero mechanism reuse from Arch 1.
- Arch 1 paper-screened rejects retained for record: High-frequency Epps timezone nonsynchrony (removed by weekly aggregation, borders OS-53); Bouchaud/Gatheral decaying market-impact propagator (adjacent to OS-17); Shanken two-pass Fama-MacBeth beta attenuation (inside OS-13); Marchenko-Pastur sample covariance distortion (cracked by R12 walk-forward CV + 1-line Ledoit-Wolf shrinkage).
- Giglio-Xiu (2021) strong-factor / weak-factor three-pass cross-sectional risk premia (Arch 2 candidate): killed at paper screen because strong-factor projection is closely approximated by CV-tuned Ridge/PCR on asset returns (R12), while weak-factor asset screening mimics an isolated subgroup.
- Getmansky-Lo-Makarov (2004) standalone MA(q) illiquidity return smoothing (Arch 2 candidate): killed at paper screen because visible lag-1/lag-2 ACF in a single return stream is cracked on sight by Dimson/MA(q) MLE and borders OS-17.
- Duffie-Eckner-Horel-Saita (2009) dynamic AR(1) latent credit frailty (Arch 2 candidate): killed at paper screen because quarterly aggregate default residuals expose visible ACF(1) under Ljung-Box and the mechanism borders OS-53 (serial_or_common_shock_dependence).
- Bauer-Rudebusch-Wu (2012) single-series affine term-structure persistence bias (Arch 2 candidate): killed at paper screen because finite-sample AR(1) SE on 240 monthly observations is too wide for clean |t| > 5 separation, while panel AR(1) hits R19.
- Proxy-SVAR / LP-IV with shipped central-bank announcement surprise column (Arch 2 candidate): killed at paper screen because shipping an explicit high-frequency surprise column gives a frontier solver an obvious 1st-moment 2SLS/LP-IV handle (R08/R17 risk); replaced with Rigobon (2003) 4-regime second-moment heteroskedasticity where 1st-moment IV has F = 0.94.
- Pastor-Stambaugh-Taylor (2015) decreasing-returns-to-scale panel FE bias (Arch 2 candidate): killed at paper screen because predetermined-regressor within-demeaning bias belongs to the same econometric family as retired Arch 1 Step 1 (stambaugh_panel_predictive_bias).
- Bollerslev-Li-Todorov (2016) continuous vs jump market beta (Arch 2 candidate): killed at paper screen because extreme-day OLS / quantile spline on the same return table cracks jump beta on sight (R03).
- Garleanu-Pedersen (2013) multi-signal dynamic trading with quadratic costs (Arch 2 candidate): killed at paper screen because stating an infinite-horizon objective invites direct LQR/Riccati or walk-forward policy optimization (R12).

## Draw

Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)
Answer shape: An allocation plus its sensitivity (allocation-sensitivity)
Weight: Allocation under constraints (allocation)
Data-native sentence: Every deciding input to Limmat Vorsorge Cooperative's 2027 mandate RAROC ranking is a structural financial-econometric parameter recovered across disjoint institutional holdings, cross-asset return, and liquidated buyout cash-flow archives, so no single export or closed-form lookup contains the forward mandate ranking.
People: Tiziana Hunziker, Marcello Hirt, Gabriele Fischer (drawn from guard.py names --geo ch --seed 2027).

## Deep reasoning

Task type: portfolio-construction-risk (quantitative-finance), serving opportunity-sizing-decision.
Domain test: Selecting an institutional pension cooperative's 2027 restructuring mandate by forward RAROC requires inverting Koijen-Yogo institutional equity market clearing across passive indexers and active funds, separating simultaneous intraday flight-to-safety yield feedback from causal portfolio rate duration via Rigobon multi-regime heteroskedasticity, and pricing levered private-buyout cash flows via a Korteweg-Nagel public-market exponential-affine SDF against smoothed interim NAV appraisals; swapping nouns into retail or healthcare destroys every equilibrium market-clearing and Euler no-arbitrage law.
Swap: Replacing institutional equity holdings, passive indexers, sovereign yields, flight-to-safety feedback, and private-buyout J-curves with stores or clinics destroys the logit market-clearing Jacobian, the intraday yield-equity simultaneous feedback matrix, and the public-market Euler stochastic discount factor.
Where the weight sits: Allocation under structural stress-capital constraints across three genuinely independent all-hard financial-econometrics steps (25/25/25), none solvable by single-table ML, 5-fold CV, or R01-R21 reflexes.
Layer 1: Authentic Swiss/European institutional quant hygiene only (multi-currency CHF/EUR/USD holdings conversion + equity share splits, Zurich/Eurozone trading-holiday alignment + clean/dirty yield basis, administrator ID cutover + gross-vs-net carried-interest reconciliation, XML/JSON BVG & real-estate distractors; zero boilerplate quartet).
Not one thing: Three strictly disjoint archive partitions and three orthogonal mathematical-statistics branches (simultaneous market-clearing IV/Jacobian, second-moment covariance joint diagonalization, exponential-affine no-arbitrage Euler SDF); any single step fixed alone on reflex earns 35/100 and the wrong mandate.
One-fact test: Telling a solver any single step's mechanism still requires four multi-record estimation steps and rescues at most 2 of 6 graded figures (25 points); every coded one-fact shortcut (pooled KY-IV without investor-class clearing, 2-regime Rigobon-Sack ratio without alpha feedback, linear IRR-on-market OLS) keeps 0% of its step.
Not semantics: Every business term, mandate blueprint, RAROC identity, 5-year amortization, 21-day 99% stress-capital definition, and 2027 fee rebate is pinned literally in limmat_2027_restructuring_charter.pdf; all shortcuts fail on the exact literal estimand.
Not rule application: The charter pins only the business WHAT (RAROC_k identity, mandate blueprints, and operational validity requirements) and leaves all three econometric estimators 100% open.
Estimand: Winning 2027 strategic restructuring mandate maximizing forward RAROC_k across {Core Equity Tilt, Unhedged Balanced, Buyout Expansion, Hedged Multi-Factor Equity}, fed by c_imp (Step 1), RC_rate (Step 2), and alpha_pe_2027 (Step 3).
No decoy: Zero planted defects, zero misleading official memos, zero hidden subgroups; all four distractors are routine out-of-scope Swiss pension files.
No replay: Forward-looking 2027-2031 strategic mandate selection, never replaying a historical rule or reverse-engineering a published score.
Pinned: Every business definition, formula, mandate blueprint, basket weight, sub-sleeve weight, horizon, and fee rebate is pinned once in limmat_2027_restructuring_charter.pdf and its companion JSON/TSV files.
Run forecast: Frontier runs fail on self-confirming CV check (L03/N02 in Step 1), simultaneous-feedback / flat-marginal shortcut (L07/N04 in Step 2), and dismissed Euler/cash-flow evidence under smoothed NAVs (L05/N03 in Step 3), scoring 10/100 on all 3 misses and 35/100 even if 1 hard step cracks.
Strategy label: WORKS (Level 5, 3 genuinely independent all-hard steps).
Lesson: Three brand-new quant-finance lessons (inelastic_demand_system_market_clearing, heteroskedastic_simultaneous_hedge_identification, affine_sdf_private_cashflow_valuation), zero OS-55 closed strategies, zero Arch 1 overlap.
Depth level: 5 (three independent all-hard steps at 25/25/25 + 15 REC + 10 IF = 100).

## Hidden factor record

No hidden factor: Every structural process (simultaneous institutional market clearing with persistent common latent demand across all 48 funds and 80 equities, simultaneous intraday flight-to-safety feedback across all 2,000 trading days and 14 sub-sleeves, and levered systematic buyout beta with smoothed interim appraisals across all 320 settled funds) operates uniformly across the entire dataset with realistic noise; nothing is planted or isolated to deciding units.

## Data provenance

Source: Generated (simulated directly from domain-authentic Swiss/European institutional quantitative finance processes in generator/core.py).
Behaves like the real thing: Institutional holdings carry realistic multi-asset outside-asset shares, exogenous pension AUM flows, and AR(1) persistent demand shocks closing market cap to exact accounting precision; daily returns carry realistic ~0.8%-1.7% equity vol and ~9-22 bps sovereign rate vol across policy, earnings, macro-CPI, and normal calendars; private buyout funds carry authentic 5-6 year J-curve drawdowns, exits, idiosyncratic dispersion, and MA(3) smoothed conservative interim appraisals.
Genuine patterns: (1) Heterogeneous investor-class price elasticities (passive indexers beta_0 = 1, active 0.42, quant-arb 0.14) clearing equilibrium market caps under persistent common latent demand; (2) Bidirectional intraday yield-equity feedback (alpha = +0.095, beta = -5.40) whose covariance rotates cleanly across 4 calendar volatility regimes while equity volatility also rises on policy days; (3) Multi-vintage levered buyout cash flows priced consistently by a public-market exponential-affine SDF (b = 2.50) alongside damped interim NAV appraisals; (4) Realistic CHF/EUR/USD FX conversions, equity share splits, Zurich/Eurozone holiday settlement alignment, and administrator key cutovers.
Problems by process: Multi-currency holding valuations and share splits in custodial feeds, cross-border trading-holiday non-trading rows and yield-basis conventions in market data, and legacy fund-administrator key changes with gross-vs-net carried interest in private-market books arise naturally from separate pension-fund administrative systems.
Breadth: 15 usable files across 9 distinct formats (PDF, CSV, SQLite, JSON, TSV, XLSX, NDJSON, TXT, XML), 2 large messy CSVs (~35,500 and ~28,700 rows), 4 unlabelled Swiss pension distractors.

## Template check

Chain signature: modeling -> validation -> uncertainty -> decomposition-attribution -> synthesis (6 graded step results + 1 recommendation across 5 areas).
Question form: which (question-first, 602 chars, 0 templating signals, xlsx+pptx deliverables).
Nearest build: None (skeleton.py severity = none against Arch 1 lineage, task2, and all 19 client examples; guard.py nearest driver cosine = 0.03).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All 48 institutional funds + custodial residual float across 80 equities (Step 1), 14 multi-asset sub-sleeves over 2,000 trading days (Step 2), 320 settled buyout funds (Step 3) pinned in charter PDF; C1 |
| 2 Unit of account | bps/yr per 1% stress capital for RAROC_k; bps per CHF 100M for c_imp; % per +100 bps for beta_struct; % NAV for RC_rate; multiple for GPME_hist; bps/yr for alpha_pe_2027; C4 |
| 3 Attribution window | 2023-Q1..2026-Q4 (Step 1), 2019-2026 trading days (Step 2), 1981-2025 settled vintages & 1981-2026 benchmarks (Step 3); C1 |
| 4 As-of dating | As-of December 31, 2026, forward strategic cycle 2027-2031 (H = 5.0 yrs) pinned in charter PDF |
| 5 Version basis | CHF split-adjusted holdings, Zurich-aligned clean trading-day returns, net-of-carry settled buyout cash flows; C1 |
| 6 Denominator | Per CHF 100M deployed (c_imp), per +100 bps exogenous rate shock (beta_struct), per CHF 1 SDF-discounted call (GPME_hist), per 1% stress risk capital (RAROC_k); C4 |
| 7 Weighting | 2027 target basket weights v_2027 (Step 1), filed 14 sub-sleeve weights w_s (Step 2), equal-committed-capital pooled SDF valuation across 320 funds (Step 3); C1 |
| 8 Window length | Full 16 quarters, 2,000 trading days, 184 benchmark quarters; C1 verified across sub-windows in 36-variant battery |
| 9 Boundary inclusivity | Inclusive quarter-end and trading-day dates; non-trading holiday rows explicitly flagged and excluded; C1 |
| 10 Rounding path | Unrounded intermediate arithmetic, rounded only at reporting; +9.12 RAROC margin prevents any rounding edge; C1 |
| 11 Tie-break | Lower total stress risk capital wins exact tie, pinned in charter PDF Section 2 |
| 12 Maturity and censoring | All 16 holdings quarters, 2,000 trading days, and 320 buyout funds 100% liquidated/settled as of Q4 2026 (confirmed by audit log); C1 |
| 13 Order of operations | Independent estimation of Steps 1, 2, 3 followed by exact non-additive RAROC_k composition; C4 |
| 14 Row order | Order-invariant estimators across all three streams; C1 |
| 15 Duplicate resolution | Unique primary keys throughout (zero artificial batch-retry duplicates); C1 |
| 16 Identity normalisation | Exact fund/equity/admin master tables inside SQLite and XLSX Admin_Key_Map; C4 |
| 17 Netting against gross | Net-of-carry buyout cash flows and net excess return after fees and amortized clearing impact; C4 |
| 18 Dimensional units | Three heterogeneous dimensions (bps/100M, % NAV capital denominator, bps/yr buyout alpha) combined via non-additive ratio RAROC_k; C4 |
| 19 Code and status semantics | Investor classes and trading-calendar regime labels mapped cleanly in SQLite/TSV; never decides by reading |
| 20 Integerisation | Discrete 4-mandate choice set; C3 corridor holds across all 1,728 variant combos (worst corner margin +5.29) |
| 21 Clause scope | Charter governs Limmat Vorsorge Cooperative's 2027 growth-sleeve restructuring; BVG solvency XML, Swiss real-estate JSON, FX forward quotes TSV, and 2025 securities-lending CSV sit outside scope; C1 |
| 22 Forward window contents | Q4 2026 market caps & ownership shares with 2027 basket weights v_2027 (Step 1), Policy-regime 21-day 99% stress-capital formula (Step 2), 2027 +40 bps/yr co-invest fee rebate (Step 3) |

## Literal reader

Executing prompt.txt together with limmat_2027_restructuring_charter.pdf literally evaluates RAROC_k = [mu_pub_k + w_pe_k * alpha_pe_2027 - (Q_pub_k / 100) * (c_imp / 5.0) - fee_k] / sqrt(rc_base_k^2 + (d_rate_k * rc_rate_2027)^2) across the four filed 2027 restructuring mandates and selects the mandate with the highest RAROC_k. Every business definition, unit, weighting, horizon, and 2027 parameter is pinned literally; only the three econometric estimators stay open, and every valid structural estimator lands on Hedged Multi-Factor Equity (RAROC 69.28) while every naive, ML, or textbook-misspecified route fails an unambiguous observable diagnostic on the shipped records.

## Prompt contract

May not drop: the decision question (which candidate 2027 strategic restructuring mandate gives Limmat Vorsorge Cooperative the highest forward risk-adjusted return on stress capital), all six graded step outputs in plain business terms (active institutional equity price elasticity, basket reallocation price impact per CHF 100 million, sovereign-rate portfolio sensitivity, 2027 rate-stress capital ratio, historical private buyout risk-adjusted value multiple, forward 2027 buyout net alpha), and the two deliverables by type (spreadsheet for full comparison, short slide deck opening with chosen mandate and headline figures). May not add: any method name, warning, file name, persona/title, rounding instruction, candidate-set count, ampersand, non-ASCII character, or LLM tell.

## Frontier check

Precedents: Step 1 cites L03 and N02 (self-confirming check: 5-fold CV RMSE 0.4917 < 0.5668 favors Holdings OLS while Lagged-ME 2SLS and Realized-Peer 2SLS fail persistent common demand); Step 2 cites L07 and N04 (method shortcut / simultaneous feedback: 5-fold CV RMSE 0.9116 < 1.1029 favors Pooled OLS while Policy-Day OLS and 2-regime covariance ratios remain heavily contaminated and 1st-moment IV has F = 0.94); Step 3 cites L05 and N03 (dismissed own evidence: 4-lag Dimson NAV regression boosts NAV R-squared from 0.4666 to 0.8039 while KS-PME fails public-market Euler pricing by 15.16%).
Shallow path checks: Step 1 Holdings OLS beats KY-IV on 5-fold CV while failing exogenous mandate-capacity orthogonality at |t| = 67.20 (golden 0.00); Step 2 Pooled OLS beats Rigobon on 5-fold CV while failing 4-regime structural-shock orthogonality at chi2 = 261.6 (golden 2.55, p > 0.25); Step 3 4-lag Dimson NAV beta raises NAV R-squared to 0.8039 while missing cash-flow systematic beta (1.187 vs 2.012) and KS-PME fails RF/MKT/1.5x-levered Euler closure by 15.16% (golden 1.23%).
Assumption made false: Step 1 assumes exogenous market cap or uncorrelated lagged/peer demand (violated by simultaneous market clearing with AR(1) common latent demand in institutional_holdings_2023_2026.csv + mandate_charters_registry.sqlite); Step 2 assumes zero intraday flight-to-safety yield feedback or constant equity volatility on policy days (violated across 4 regimes in daily_cross_asset_returns_2019_2026.csv + central_bank_and_earnings_calendar.tsv); Step 3 assumes beta=1 buyout risk or unbiased interim NAV appraisals (violated by RF/MKT/1.5x-levered Euler closure and cash-flow beta in private_buyout_cashflows_1981_2025.xlsx + public_benchmark_total_returns.ndjson).
Forcing: Golden Hedged Multi-Factor Equity (69.28) beats runner-up Buyout Expansion (60.15) by +9.12 RAROC points (36-variant margin range +7.14 to +9.98; min_margin / full_spread = 2.52x; 0/1,728 cross-product flips, worst corner margin +5.29); all 7 non-empty lattice drops, all 88 extended cross-shortcut combos, direct, rigorous, cutoff (+ 2 grid settings), generous, hedge (+ 2 grid settings), and all 3 over-corrected sides file wrong mandates.
Noun swap: Swapping nouns against all 19 client examples (including handbook:9, handbook:11, guide:fx-hedges, guide:retail-media), Arch 1 lineage, and task2 shares zero lessons, zero mechanisms, zero moves, and different combination_structure; skeleton.py severity = none.
Run routes: generous (Core Equity Tilt, 10/100), calibrated (none: no shipped file observes 2027 counterfactual RAROC, true elasticities, true structural duration, or forward 2027 buyout alpha), hedge (Buyout Expansion across w=15/25/50%, 10/100), cutoff (Buyout Expansion across lo/mid/hi cutoffs, 10/100).
Validation handles: None; no shipped file observes counterfactual 2027 mandate RAROC or true step targets, and no file pairs an oracle against a proxy.
Forward window: Forward 2027-2031 differs systematically from raw historical averages due to Q4 2026 market-cap ownership shares and the 47.9%-passive 2027 equity reallocation basket (vs 31.2% market-wide), 21-day 99% Policy-regime stress-capital projection, and the negotiated +40 bps/yr 2027 co-invest fee rebate shifting buyout alpha from -181.6 to -141.6 bps/yr.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Inelastic institutional demand-system market clearing (Koijen-Yogo) | Market cap is exogenous in holdings OLS/FE (winning 5-fold CV) or instrumented by lagged market cap / realized peer holdings (L03, N02) | mandate_charters_registry.sqlite exogenous charter eligibility sets & client AUM flows (orthogonality \|t\| = 61-67 vs 0.00) | None (passes 24/24) | Kept |
| S2: Simultaneous intraday rate-portfolio feedback via multi-regime heteroskedasticity (Rigobon) | Yields are exogenous in Pooled/Policy-Day OLS (winning 5-fold CV) or equity vol stays constant on policy days (L07, N04) | central_bank_and_earnings_calendar.tsv 4-regime volatility calendar (4-regime diagonalization chi2 = 230-262 vs 2.55) | None (passes 24/24) | Kept |
| S3: Exponential-affine SDF valuation of levered private-buyout cash flows (Korteweg-Nagel GPME) | Buyout funds have beta=1 under KS-PME or unbiased market beta under 4-lag Dimson de-smoothed NAVs (L05, N03) | public_benchmark_total_returns.ndjson RF/MKT/1.5x-levered Euler closure (15.16% error vs 1.23%) + cash-flow CAPM GMM beta 2.012 vs NAV 1.187 | None (passes 24/24) | Kept |
| Giglio-Xiu strong/weak factor 3-pass | Standard Fama-MacBeth OLS | Asset-return PCA | Cracked by CV Ridge/PCR (R12) or mimics subgroup | Rejected |
| Proxy-SVAR / LP-IV with announcement surprise column | Recursive Cholesky VAR | High-frequency announcement surprise TSV | Explicit IV column risks R08/R17 2SLS crack | Rejected |
| Duffie-Eckner-Horel-Saita AR(1) dynamic frailty | Static Vasicek / i.i.d. quarter frailty | Aggregate default-residual ACF | Visible Ljung-Box ACF + borders OS-53 | Rejected |
| Pastor-Stambaugh-Taylor decreasing returns to scale | Panel FE on lagged fund AUM | Recursive Helmert demeaning | Same predetermined-FE family as retired Arch 1 S1 | Rejected |

## Stump factorial

Reflex route: All Layer-1 hygiene cleanly resolved (CHF FX conversions, share splits, trading-holiday alignment, admin ID cutover, net-of-carry distributions), every hard step taken the hurried textbook way (Holdings OLS c_imp = 77.02, Pooled OLS RC_rate = 0.803%, Kaplan-Schoar PME alpha = +307.3 bps/yr) -> recommends Buyout Expansion (RAROC 114.14 vs Hedged Multi-Factor 82.07), earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (Institutional market-clearing demand elasticity & basket impact) | stump | Holdings OLS / FE (zeta = 0.2233, c_imp = 77.02) | L03, N02 | Buyout Expansion (58.80 vs 57.82); call flips | Buyout Expansion (115.80 vs 95.73); earns 35/100 | No: 4 steps remain; pooled KY-IV shortcut keeps 0% of R1 |
| S2 (Simultaneous rate-portfolio feedback & Policy-regime stress vol) | stump | Pooled OLS (beta = +0.426, RC_rate = 0.803%) | L07, N04 | Unhedged Balanced (96.84 vs 82.58); call flips | Buyout Expansion (93.47 vs 68.85); earns 35/100 | No: 4 steps remain; 2-regime RS ratio keeps 0% of R2 and flips call |
| S3 (Exponential-affine SDF private-buyout cash-flow valuation) | stump | Kaplan-Schoar PME (GPME = 1.0781, alpha = +307.3) | L05, N03 | Buyout Expansion (94.82 vs 80.31); call flips | Unhedged Balanced (95.05 vs 68.92); earns 35/100 | No: 4 steps remain; IRR-on-market OLS keeps 0% of R3 |
| L1 (Multi-currency FX, splits, holidays, admin IDs, net carry) | reflex | Cleanly resolved by every careful run | R01, R02 | Same call (Hedged Multi-Factor Equity) | Reflex route still Buyout Expansion (10/100) | Yes (hygiene only, never decides) |

## Open members

Direct route: Raw reduced-form Return-on-Active-Flow OLS (c_imp = 20.41), Normal-Day OLS (RC_rate = 0.575%), and raw pooled IRR spread (alpha = +270.4 bps/yr) recommends Buyout Expansion (RAROC 113.3 vs Hedged Multi-Factor 101.4 and Unhedged Balanced 102.3), failing both open members.

| Open member | Golden call | Reflex call | Direct call | Rigorous call | Opened by |
|---|---|---|---|---|---|
| Hedged_MultiFactor | Winner (69.28) | Runner-up (82.07) | Runner-up (101.4) | Runner-up (79.38) | S1 |
| Buyout_Expansion | Runner-up (60.15) | Winner (114.1) | Winner (113.3) | Winner (102.0) | S3 |
| Unhedged_Balanced | 4th (38.05) | 2nd (98.57) | 2nd (102.3) | 2nd (88.84) | S2 (wins on S2 drop & S1+S2 drop) |
| Core_Equity_Tilt | 3rd (58.73) | 4th (28.83) | 4th (74.76) | 4th (32.14) | forced (over-correction winner on generous & all 3 over sides) |
