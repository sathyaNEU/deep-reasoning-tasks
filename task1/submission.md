## Tags

Domain: Quantitative Finance (quantitative-finance)
Task type: Portfolio Construction & Risk (portfolio-construction-risk)
Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)

## Final Recommendation

Limmat Vorsorge Cooperative should adopt the Hedged Multi-Factor Equity mandate for the 2027 strategic restructuring cycle, rejecting Buyout Expansion, Core Equity Tilt, and Unhedged Balanced. Active institutional equity demand exhibits a price elasticity of 0.5446, producing an equilibrium 2027 target-basket reallocation price impact of 38.96 bps per CHF 100 million deployed. Structural causal sovereign-rate portfolio sensitivity stands at -4.841% per +100 bps shock, implying a 2027 21-day 99% structural rate-stress capital ratio of 8.091% of NAV. Across the 320 settled buyout funds, the risk-adjusted lifetime value multiple is 0.9510x and forward 2027 net private-buyout alpha is -141.6 bps/yr after the negotiated +40.0 bps/yr fee rebate.

## Supplementary Questions

### limmat_2027_mandate_analysis.xlsx
Five-tab institutional workbook opening on the Executive Recommendation sheet with linked live formulas across Equity Market Clearing, Sovereign Rate Stress, Private Buyout Valuation, and Mandate RAROC Ranking.

1. Public equity reallocation clearing parameters (Q4 2026 equilibrium, CHF split-adjusted basis):
a. Active institutional equity price elasticity: 0.5446 (band 0.5282 to 0.5640).
b. Equilibrium 2027 target equity basket reallocation price impact: 38.96 bps per CHF 100 million deployed (band 36.20 to 47.77 bps per CHF 100 million).

2. Structural sovereign-rate sensitivity and 2027 stress capital (2,000 active Zurich/Eurozone trading days, 21-day 99% Policy/Auction regime):
a. Structural causal sovereign-rate portfolio sensitivity: -4.841% of NAV per +100 bps shock (band -5.087% to -4.440%).
b. Forward 2027 21-day 99% structural sovereign-rate stress capital ratio: 8.091% of NAV (band 7.567% to 8.611% of NAV).

3. Historical private-buyout valuation and forward 2027 net alpha (320 settled funds, net of carried interest, equal-committed-capital basis):
a. Historical liquidated private-buyout risk-adjusted lifetime value multiple: 0.9510x (band 0.9224x to 0.9795x).
b. Forward 2027 private-buyout risk-adjusted net alpha (including +40.0 bps/yr co-investment fee rebate): -141.6 bps/yr (band -186.6 to -87.39 bps/yr).

### limmat_2027_trustee_briefing.pptx
Six-slide Board of Trustees briefing opening on Slide 1 with the Hedged Multi-Factor Equity recommendation and the six headline single-step figures, followed by dedicated evidence charts and governance sensitivities matching the workbook at identical precision.

## Step-by-Step

### Independent step 1: Active institutional equity price elasticity and 2027 basket reallocation price impact
1. Converted all multi-currency holdings across 48 named institutional funds and the custodial residual free-float account in `institutional_holdings_2023_2026.csv` into CHF using quarterly FX rates in `mandate_charters_registry.sqlite`, reconciling mid-2024 share splits so quarter-end position values sum to 100% of each equity's CHF market capitalization across all 80 equities and 16 quarters (2023-Q1 through 2026-Q4).
2. Constructed each holder's counterfactual leave-one-out equal-weighted mandate-universe capacity instrument from exogenous charter eligibility sets and client fund assets in `mandate_charters_registry.sqlite` (active-class first-stage F = 11892.1), avoiding the simultaneous-clearing endogeneity of persistent stock-level latent demand.
3. Fitted investor-class equity demand regressions via two-stage least squares across passive indexers (elasticity -0.0003), active institutional funds (0.5446), quantitative arbitrage funds (0.8830), and custodial residual float (0.6072). Hurried Holdings OLS wins 5-fold cross-validation RMSE at 0.4917 vs 0.5668 (split seed 701) yet collapses active elasticity to 0.2233 and inflates basket impact to 77.02 bps per CHF 100 million; Lagged-ME 2SLS (72.91) and realized-peer 2SLS (72.96) remain similarly biased and fail exogenous mandate-capacity orthogonality at |t| = 67.20, 61.14, and 64.97 (vs 0.00 structural), while reduced-form return-on-flow OLS understates impact at 20.41 bps per CHF 100 million.
4. Inverted the 80x80 Q4 2026 fixed-AUM heterogeneous-ownership market-clearing Jacobian on the target reallocation weights in `equity_reallocation_baskets_2027.json` (where price-inelastic passive indexers hold 47.9% of the target basket vs 31.2% equal-weighted across the 80 equities, or 44.4% market-cap-weighted; a pooled elasticity shortcut omitting investor-class clearing understates impact at 24.19 bps per CHF 100 million).
5. Result: active institutional equity price elasticity = 0.5446 (band 0.5282 to 0.5640) and equilibrium 2027 basket reallocation price impact = 38.96 bps per CHF 100 million deployed (band 36.20 to 47.77 bps per CHF 100 million).

### Independent step 2: Structural sovereign-rate portfolio sensitivity and 2027 rate-stress capital ratio
1. Filtered `daily_cross_asset_returns_2019_2026.csv` to the 2,000 active joint Zurich/Eurozone trading days (excluding 43 non-trading holiday settlement rows), conformed pre-2022 basis-point sovereign yield changes to percentage points at the January 3, 2022 feed cutover, aggregated the 14 sub-sleeves via the composite weights in `stress_capital_framework_2027.json`, and partialed out the global FX/commodity macro factor.
2. Joined the four market-event calendar regimes (`Normal`, `Policy_Auction`, `Earnings_Peak`, `Macro_CPI_QuarterEnd`) from `central_bank_and_earnings_calendar.tsv` and confirmed that first-moment calendar-indicator instrumental variables fail completely (first-stage F = 0.94) because yields have zero conditional mean shift across regimes.
3. Solved the four-regime Gaussian heteroskedastic simultaneous-equations maximum likelihood system separating direct causal rate sensitivity (-4.841% per +100 bps) from intraday flight-to-safety yield feedback (+0.0897) and decontaminated Policy/Auction structural rate-shock volatility (0.2248 pct pts). Hurried Pooled OLS wins 5-fold cross-validation RMSE at 0.9116 vs 1.1029 (split seed 702) while reversing duration to +0.426% and collapsing stress capital to 0.803%; Policy-Day subset OLS (-0.943% / 1.777%) and a naive two-regime covariance ratio (-1.028% / 1.937%) also fail because equity volatility rises on Policy/Auction days. Four-regime structural-shock joint diagonalization yields chi-squared = 2.55 (p > 0.25) versus 261.6 for Pooled OLS and 229.9 for Policy-Day OLS.
4. Computed the equilibrium rate-shock multiplier (3.3755) and evaluated the chartered 21-day 99% equilibrium stress capital ratio using z_99 = 2.326348 and sqrt(21) per `stress_capital_framework_2027.json`.
5. Result: structural sovereign-rate portfolio sensitivity = -4.841% of NAV per +100 bps shock (band -5.087% to -4.440%) and 2027 21-day 99% structural rate-stress capital ratio = 8.091% of NAV (band 7.567% to 8.611% of NAV).

### Independent step 3: Historical private-buyout risk-adjusted value multiple and forward 2027 net buyout alpha
1. Consolidated all 320 fully settled buyout funds across 1981-2020 vintages in `private_buyout_cashflows_1981_2025.xlsx` via `Admin_Key_Map` across the 2008-Q1 administrator cutover, reconciling net-of-carried-interest distributions and capital calls against `fund_administrator_audit_log.txt` (zero residual open NAV) and normalizing each fund to equal committed capital per the restructuring charter.
2. Calibrated the exponential-affine public-market stochastic discount factor (a = 0.0196, b = 2.5127) on the 184 quarterly public equity and Treasury total returns in `public_benchmark_total_returns.ndjson` (1981-Q1 through 2026-Q4), verifying 16-quarter no-arbitrage Euler pricing across Treasury RF, public equity MKT, and the 1.5x geared public equity benchmark at 1.23% maximum pricing error.
3. Discounted all quarter-end capital calls and net distributions back to each fund's vintage-quarter opening to obtain the pooled risk-adjusted value multiple (0.9510x) and solved for the continuously compounded zero-NPV historical annualized net excess return (-181.6 bps/yr), then added the negotiated +40.0 bps/yr 2027 co-investment fee rebate from `private_mandate_terms_2027.json` to reach -141.6 bps/yr. Hurried unit-beta Kaplan-Schoar PME reports 1.0781x and +307.3 bps/yr while failing 16-quarter public-market Euler pricing by 15.16%; 4-lag de-smoothed interim NAV regression lifts quarterly NAV R^2 from 0.4666 to 0.8039 yet recovers an attenuated beta of 1.187 (+187.3 bps/yr) versus independent Cash-Flow CAPM GMM beta 2.012 (gap 0.825), and raw interim NAV CAPM files +703.7 bps/yr.
4. Result: historical liquidated private-buyout risk-adjusted lifetime value multiple = 0.9510x (band 0.9224x to 0.9795x) and forward 2027 private-buyout risk-adjusted net alpha = -141.6 bps/yr (band -186.6 to -87.39 bps/yr).

### Combine
Evaluating the charter's non-additive RAROC equation over the 5.0-year cycle (2027-2031) from `equity_reallocation_baskets_2027.json` yields Hedged Multi-Factor Equity at 69.28 bps/yr per 1% stress capital (net excess return 450.98 bps/yr divided by 6.51% stress capital), ahead of runner-up Buyout Expansion at 60.15 (margin +9.12), Core Equity Tilt at 58.73 (margin +10.54), and Unhedged Balanced at 38.05. Out-of-scope archives (`bvg_actuarial_solvency_filings_2024_2025.xml`, `swiss_real_estate_appraisal_index_2026.json`, `chf_fx_forward_roll_quotes_2026.tsv`, and `securities_lending_fee_extract_2025.csv`) are excluded per Charter Section 1. Across the six listed single-step valid structural estimator variants, Hedged Multi-Factor Equity retains the top rank with a margin ranging from +7.14 to +9.21 RAROC points, whereas standard econometric shortcuts flip the mandate to Buyout Expansion (102.03 to 114.14) or Core Equity Tilt (81.95).

## Alternative Answers / Paths

Valid routes:
1. Exact nonlinear Newton fixed-AUM market-clearing equilibrium for the CHF 100 million equity reallocation gives c_imp = 38.86 bps per CHF 100 million (zeta_active = 0.5446), keeping Hedged Multi-Factor Equity first at RAROC 69.31.
2. Overidentified two-step GMM combining current and lagged-AUM mandate-capacity instruments gives zeta_active = 0.5493 and c_imp = 38.63 bps per CHF 100 million, keeping Hedged Multi-Factor Equity first at RAROC 69.38 (diagonal stock-by-stock clearing gives 45.84 bps and RAROC 67.21 on baseline 2SLS elasticities, or 45.41 bps and RAROC 67.34 on two-step GMM elasticities).
3. Four-regime optimal joint-diagonalization GMM (or three-regime MLE excluding Macro-CPI days, or Student-t heavy-tail MLE) gives beta_struct = -4.840% to -4.794% and RC_rate = 8.091% to 8.035%, keeping Hedged Multi-Factor Equity first at RAROC 69.28 to 69.42.
4. Multi-horizon public-market Euler GMM (horizons 1, 4, 8, 12, and 16 quarters) gives GPME_hist = 0.9609x and forward 2027 net buyout alpha = -103.9 bps/yr, keeping Hedged Multi-Factor Equity first at RAROC 70.20.
5. Closed-form log-normal public-market stochastic discount factor gives GPME_hist = 0.9520x and forward 2027 net buyout alpha = -137.7 bps/yr, keeping Hedged Multi-Factor Equity first at RAROC 69.37.
6. Driessen-Lin-Phalippou Cash-Flow CAPM GMM directly estimating buyout systematic beta (2.012) and alpha on liquidated cash flows gives GPME_hist = 0.9551x and forward 2027 net buyout alpha = -125.1 bps/yr, keeping Hedged Multi-Factor Equity first at RAROC 69.68.

Tempting wrong approaches:
1. Institutional-standard econometric route (Holdings OLS or Lagged-ME 2SLS yielding c_imp = 72.91 to 77.02 bps per CHF 100 million; Pooled OLS or Policy-Day subset OLS yielding beta = -0.943% to +0.426% and RC_rate = 0.803% to 1.777%; unit-beta Kaplan-Schoar PME or 4-lag de-smoothed NAV beta yielding buyout alpha = +187.3 to +307.3 bps/yr) recommends Buyout Expansion at RAROC 102.03 to 114.14 (versus Hedged Multi-Factor Equity at 79.38 to 82.07). Ruled out by direct data check under the charter governance standards: Holdings OLS and Lagged-ME 2SLS violate exogenous mandate-capacity orthogonality at |t| = 67.20 and 61.14 (vs 0.00); Pooled OLS and Policy-Day OLS fail four-regime structural-shock diagonalization at chi-squared = 261.6 and 229.9 (vs 2.55); and unit-beta PME fails 16-quarter public-market Euler pricing by 15.16% (vs 1.23%) while de-smoothed NAV beta (1.187) understates cash-flow systematic beta (2.012).
2. Aggressive over-correction route combining uniform over-elastic clearing (zeta = 2.0 across all investor classes yielding c_imp = 8.12 bps per CHF 100 million), direct no-feedback rate-shock capital (|beta_struct| * sig1_pol * z_99 * sqrt(21) omitting intraday yield-return feedback yielding RC_rate = 11.604%), and Jensen-unadjusted log-CAPM buyout discounting at beta = 2.012 (yielding alpha_pe_2027 = -387.0 bps/yr after the +40.0 bps/yr fee rebate) recommends Core Equity Tilt at RAROC 81.95 (versus Hedged Multi-Factor Equity at 63.22). Ruled out by direct data check against Charter Sections 3, 4, and 5 (heterogeneous investor-class clearing, equilibrium post-feedback stress capital, and no-arbitrage public-market pricing).
