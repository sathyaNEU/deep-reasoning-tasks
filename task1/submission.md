## Tags

Domain: Quantitative Finance and Trading / Quantitative Finance
Task type: Portfolio construction & optimization
Analysis type: Opportunity Sizing & Decision Support

## Final Recommendation

Vespera Quantitative Partners should set its 2027 gross exposure multiple to 2.5x NAV, rejecting 1.5x, 2.0x, 3.0x, and 3.5x. Forward 2027 annualized signal alpha yield is 642.5 bps/yr per 1.0x gross (with unbiased predictive carry slope 113.7 bps/unit), equilibrium ETF co-holding execution impact is 140.9 bps/yr at 1.0x^1.5 (cascade parameter rho = 0.511), and expected 2027 prime-brokerage margin-escalation charges rise from 244.3 bps/yr at 2.5x to 540.7 bps/yr at 3.5x (exposure sensitivity theta = 2.197).

## Supplementary Questions

### vespera_2027_exposure_outputs.csv
Risk-engine output CSV with expected net economic surplus across the five candidate exposure tiers (1.5x to 3.5x) and the six estimated structural parameters with their defensible bands.

### vespera_2027_exposure_model.xlsx
Five-sheet executive valuation workbook opening on the 2.5x gross exposure recommendation, with dedicated schedules for the carry alpha panel, ETF network execution impact, margin stress escalation, and exposure surplus curve.

1. Forward 2027 signal alpha yield and valuation-carry predictive slope across the active sleeve panel:
a. Predictive valuation-carry slope b_carry: 113.7 bps/unit (band 99.2 to 127.3 bps/unit).
b. Forward 2027 annualized signal alpha yield alpha_2027: 642.5 bps/yr per 1.0x gross (band 635.1 to 651.4 bps/yr).

2. Equilibrium ETF co-holding execution impact cost across the liquid equity universe:
a. Endogenous ETF-arbitrage co-holding cascade parameter rho: 0.511 (band 0.4956 to 0.5243).
b. Annualized equilibrium execution impact coefficient kappa_eq: 140.9 bps/yr at 1.0x^1.5 (band 136.7 to 144.9 bps/yr).

3. Expected 2027 prime-brokerage margin-escalation risk charge across the active spread books:
a. Structural exposure-escalation sensitivity theta: 2.197 log-odds/unit (band 2.112 to 2.245).
b. Expected 2027 annual margin-escalation risk charge at 3.5x gross exposure M_esc(3.5x): 540.7 bps/yr (band 525.2 to 559.8 bps/yr; at 2.5x gross exposure, 244.3 bps/yr).

## Step-by-Step

### Independent step 1: Forward 2027 signal alpha yield from the valuation-carry panel

1. Aggregated the 26,880 intra-quarter sub-period records in `sleeve_carry_returns_2022_2026.csv` to the 420-sleeve by 8-quarter panel (`2025-Q1` through `2026-Q4`) on the corporate-action total-return basis reconciled against `research_factor_benchmark.tsv`, yielding an equal-weighted historical mean annualized return of 743.4 bps/yr and extracting opening and closing carry spreads for every sleeve-quarter.
2. Tested standard Pooled OLS (predictive slope 168.7 bps/unit, projected 2027 alpha 578.2 bps/yr) and Within-Sleeve Panel Fixed Effects (slope 266.6 bps/unit, projected 2027 alpha 587.6 bps/yr). Although Pooled OLS (5-fold CV RMSE 287.4 bps/yr, split seed 701; ordering invariant across seeds) and Within-Sleeve FE (298.8 bps/yr) beat the structural model (311.5 bps/yr) on row-level cross-validation, strong negative correlation between return innovations and persistent carry-spread innovations violates strict exogeneity: joint predetermined-lag orthogonality fails at |t| = 7.79 for Within-Sleeve FE and |t| = 2.32 for Pooled OLS (20.67 for First-Difference OLS).
3. Estimated spread persistence phi = 0.790 via 2-step Arellano-Bond dynamic-panel GMM using predetermined spread levels and fitted the Amihud-Hurvich augmented panel regression, cutting the predetermined-lag orthogonality statistic to |t| = 0.23 and recovering an unbiased predictive slope b_carry = 113.7 bps/unit.
4. Projected the as-of year-end 2026 portfolio carry-spread deviation (-1.22 spread units from `signal_universe_2027.json`) along the 4-quarter 2027 mean-reversion path from the 743.4 bps/yr historical mean return per `vespera_2027_leverage_mandate.pdf` Section 3.
5. Result: predictive carry slope b_carry = 113.7 bps/unit (band 99.2 to 127.3 bps/unit) and forward 2027 signal alpha yield alpha_2027 = 642.5 bps/yr per 1.0x gross (band 635.1 to 651.4 bps/yr).

### Independent step 2: Equilibrium ETF co-holding execution impact cost

1. Converted local-currency parent order notionals in `execution_parent_orders_2023_2026.csv` (EUR, GBP, JPY, USD) to USD using `broker_fee_schedule.tsv` exchange rates, rescaled pre-cutover `OMS_v2.4` decimal shortfall records to basis points to match `OMS_v3.1`, and rolled up to the 36-wave by 120-equity panel of participation intensity, intraday volatility, and notional-weighted implementation shortfall.
2. Joined the 120-equity panel to the row-normalized ETF co-holding overlap matrix W in `etf_coholding_network.sqlite` (`pairwise_overlap` table). Standard non-network OLS estimates kappa_eq = 70.9 bps/yr (rho = 0) and pure Spatial-Error GLS estimates 62.8 bps/yr (rho = 0), both failing exogenous peer-order spillover and residual spatial correlation checks (combined |t| = 46.01 for OLS and 25.88 for SEM). Conversely, concentrated SAR-MLE (constraining shared flow shock lambda = 0) absorbs passive ETF flows into the cascade parameter (rho = 0.622, kappa_eq = 180.6 bps/yr) and fails residual Moran's I (combined |t| = 20.13), while a 1-hop neighbor regression truncates multi-hop cascades at 109.2 bps/yr.
3. Estimated the simultaneous spatial autoregressive model with spatially autoregressive disturbances (SARAR/SAC exact-Jacobian MLE), isolating endogenous ETF-arbitrage cascade rho = 0.511, shared passive-ETF flow disturbance lambda = 0.533, own-order impact slope beta_q = 37.10 bps/unit, and zero-participation baseline spread intercept 4.09 bps (reducing combined spillover and Moran's I diagnostic to |t| = 0.15).
4. Evaluated the incremental order-size-driven full-graph equilibrium impact across the 120 equities (excluding the 4.09 bps zero-participation baseline intercept per `vespera_2027_leverage_mandate.pdf` Section 4) using the 2027 target weights, reference 1.0x participation schedule, and 1.82 annual one-way turnover in `broker_fee_schedule.tsv` (implying an equilibrium multiplier of 2.042x over direct impact).
5. Result: endogenous ETF-arbitrage cascade parameter rho = 0.511 (band 0.4956 to 0.5243) and annualized equilibrium execution impact coefficient kappa_eq = 140.9 bps/yr at 1.0x^1.5 (band 136.7 to 144.9 bps/yr).

### Independent step 3: Expected 2027 prime-brokerage margin-escalation risk charge

1. Consolidated the three historical stress episodes (`Ep_2024Q3`, `Ep_2025Q2`, `Ep_2026Q1`) in `pb_margin_stress_history.xlsx` across all 1,500 spread books by resolving CUSIP codes and internal book identifiers through `Book_Registry`, confirming zero breaks against `collateral_reconciliation_log.txt`.
2. Tested standard Pooled Ordered Logit (theta = 1.208, expected 3.5x charge 407.7 bps/yr) and plain Random-Effects Ordered Logit (theta = 1.643, 3.5x charge 450.8 bps/yr), both of which ignore the negative correlation between unobserved book illiquidity fragility and historical desk exposure (rejected by the Chamberlain-Mundlak likelihood-ratio statistic of 128.3). Linear fixed effects on tier charges misses logistic tail convexity (389.3 bps/yr at 3.5x), while Unconditional Fixed-Effects Ordered Logit MLE suffers severe Neyman-Scott incidental-parameters inflation over T = 3 episodes (theta = 3.181, 3.5x charge 662.2 bps/yr, shifting by 41.34% between T = 2 pairs and the T = 3 full panel).
3. Fitted Correlated Random Effects (Chamberlain-Mundlak) Ordered Logit via 25-node Gauss-Hermite quadrature, recovering structural sensitivity theta = 2.197 and confirming sub-panel stability against BUC Conditional Fixed-Effects Ordered Logit (T = 2 vs T = 3 shift 1.10%).
4. Evaluated expected 2027 annual margin-escalation charges across all five candidate exposure tiers by scaling each book's filed 2.0x reference exposure baseline from `pb_haircut_tariff_2027.json` proportionally (`z_base_2027 * (L / 2.0)`) at the 2027 stress volatility regime (`v_2027 = 0.25`) and integrating over the 0, 80, 360, and 1,360 bps/yr tier charges per `vespera_2027_leverage_mandate.pdf` Section 5.
5. Result: structural margin-escalation sensitivity theta = 2.197 (band 2.112 to 2.245) and expected 2027 annual margin-escalation risk charge at 3.5x gross exposure M_esc(3.5x) = 540.7 bps/yr (band 525.2 to 559.8 bps/yr; across tiers: 74.9 at 1.5x, 139.9 at 2.0x, 244.3 at 2.5x, 384.7 at 3.0x, and 540.7 bps/yr at 3.5x).

### Combine

Applying the mandate objective `V(L) = L * alpha_2027 - kappa_eq * L^1.5 - M_esc(L) - 65.0 * max(L - 1.0, 0)` across the discrete candidate tiers pinned in `vespera_2027_leverage_mandate.pdf` produces expected 2027 net economic surplus of 597.6 bps/yr at 1.5x, 681.7 bps/yr at 2.0x, 707.8 bps/yr at 2.5x, 681.0 bps/yr at 3.0x, and 623.3 bps/yr at 3.5x. Setting gross exposure to 2.5x maximizes surplus with a margin of 26.04 bps/yr above runner-up 2.0x and 26.79 bps/yr above 3.0x. The general-collateral stock-loan rebate schedule (`prime_broker_stock_loan_rebates_2026.tsv`) is already embedded inside the filed 65.0 bps/yr financing spread, and historical Form PF filings (`regulatory_form_pf_filings_2024_2025.xml`) are outside the internal sizing scope.

## Alternative Answers / Paths

Valid routes:
1. Amihud-Hurvich with 1-step Arellano-Bond GMM for the carry panel produces b_carry = 110.8 bps/unit, alpha_2027 = 644.3 bps/yr, and V(2.5x) = 712.2 bps/yr, selecting 2.5x.
2. Kiviet fixed-point bias-corrected LSDV for the carry panel produces b_carry = 117.5 bps/unit, alpha_2027 = 640.2 bps/yr, and V(2.5x) = 702.0 bps/yr, selecting 2.5x.
3. Roodman collapsed Arellano-Bond GMM with Amihud-Hurvich augmentation produces b_carry = 120.8 bps/unit, alpha_2027 = 638.3 bps/yr, and V(2.5x) = 697.1 bps/yr, selecting 2.5x.
4. Kelejian-Prucha 3-hop GS2SLS (and Huber-weighted GS2SLS) for the ETF co-holding network produces rho = 0.511, kappa_eq = 140.8 bps/yr, and V(2.5x) = 707.9 bps/yr, selecting 2.5x.
5. BUC Conditional Fixed-Effects Ordered Logit with a correlated marginal anchor produces theta = 2.184, M_esc(3.5x) = 540.1 bps/yr, and V(2.5x) = 706.9 bps/yr, selecting 2.5x.
6. Correlated Random Effects Ordered Probit (logit-scaled sensitivity) produces theta = 2.134, M_esc(3.5x) = 544.6 bps/yr, and V(2.5x) = 705.3 bps/yr, selecting 2.5x.

Tempting wrong approaches:
1. Standard textbook panel and spatial econometrics (Within-Sleeve Panel FE on carry alpha giving 587.6 bps/yr, non-network OLS or pure Spatial-Error GLS on execution impact giving 62.8 to 70.9 bps/yr, and Pooled or Random-Effects Ordered Logit on margin escalation giving 407.7 to 450.8 bps/yr at 3.5x) files V(3.5x) = 1022.2 to 1032.3 bps/yr versus V(2.5x) = 866.0 to 881.9 bps/yr and recommends 3.5x. This route is ruled out by three direct data checks pinned to the mandate's structural validity criteria: Within-Sleeve FE fails predetermined-lag orthogonality at |t| = 7.79 (vs 0.23), OLS and SEM fail exogenous peer-order spillover orthogonality at |t| = 25.88 to 46.01 (vs 0.15), and Pooled/RE ordered logit is rejected by the Chamberlain-Mundlak likelihood-ratio test of 128.3.
2. Over-corrected specification combining single-series Kendall bias adjustment on FE (alpha_2027 = 663.3 bps/yr), concentrated SAR-MLE ignoring shared passive-ETF flow shocks (kappa_eq = 180.6 bps/yr), and Unconditional Fixed-Effects Ordered Logit MLE (M_esc(3.5x) = 662.2 bps/yr) files V(2.0x) = 619.1 bps/yr versus V(2.5x) = 574.5 bps/yr and recommends 2.0x. This route is ruled out by data checks on the shipped archives: concentrated SAR-MLE leaves strong residual spatial autocorrelation across the ETF overlap graph (combined |t| = 20.13 vs 0.15) and Unconditional FE Ordered Logit exhibits severe small-panel Neyman-Scott instability (+41.34% shift between T = 2 pairs and T = 3 full panel vs 1.10% for conditional FE).
