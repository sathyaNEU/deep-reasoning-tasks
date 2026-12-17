# task1: Vespera Quantitative Partners 2027 gross exposure multiple

## Stump core

```text
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| L_1.5x | top-k | 597.6 | 9.23 | 613.4 | 619.2 | 633.3 | forced |
| L_2.0x | top-k | 681.7 | 12.3 | 753.2 | 753.9 | 772.6 | forced |
| L_2.5x | top-k | 707.8 | 15.4 | 866 | 858.5 | 881.9 | S1 |
| L_3.0x | top-k | 681 | 18.5 | 953.8 | 937.4 | 965.5 | forced |
| L_3.5x | top-k | 623.3 | 21.5 | 1022 | 999.5 | 1032 | S2, S3 |

| Run route | Call | L_1.5x | L_2.0x | L_2.5x | L_3.0x | L_3.5x |
|---|---|---|---|---|---|---|
| cutoff | wrong | 648.4 | 799.2 | 929.4 | 1047 | 1158 |
| generous | wrong | 574.5 | 619.1 | 574.5 | 456.1 | 314.6 |
| hedge | wrong | 579.7 | 698.4 | 786.2 | 846.7 | 887.4 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_alpha_2027 | R1 | 642.5 | 635.1 to 651.4 | moves | - | - | lost |
| S1_b_carry | R1 | 113.7 | 99.2 to 127.3 | moves | - | - | lost |
| S2_kappa_eq | R2 | 140.9 | 136.7 to 144.9 | - | moves | - | lost |
| S2_rho_cascade | R2 | 0.511 | 0.4956 to 0.5243 | - | moves | - | lost |
| S3_M_esc_35x | R3 | 540.7 | 525.2 to 559.8 | - | - | moves | lost |
| S3_theta_sens | R3 | 2.197 | 2.112 to 2.245 | - | - | moves | lost |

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

Unobserved part: The 2027 counterfactual expected net economic surplus V(L) (in bps of NAV/yr) across five discrete candidate gross exposure multiples {1.5x, 2.0x, 2.5x, 3.0x, 3.5x}, governed by three unobserved structural quantities that no single record directly holds: (1) the unbiased forward 2027 annualized signal alpha yield alpha_2027 (642.5 bps/yr) and valuation-carry predictive slope b_carry (113.7 bps/unit) under compressed year-end 2026 carry spreads (-1.22 spread units below historical mean); (2) the equilibrium ETF co-holding cross-impact cascade parameter rho (0.511, Leontief multiplier 2.045x) and annualized execution-impact coefficient kappa_eq (140.9 bps/yr at 1.0x^1.5) separated from exogenous passive-ETF flow shocks (lambda = 0.533); and (3) the structural prime-brokerage margin-escalation sensitivity theta (2.197) and forward expected annual haircut/deleverage risk charge M_esc(L) (244.3 bps/yr at 2.5x; 540.7 bps/yr at 3.5x) under correlated unobserved sub-portfolio fragility.

Instruments: Three strictly disjoint record suites observe partial facets with distinct blind spots: (1) sleeve_carry_returns_2022_2026.csv + signal_universe_2027.json + research_factor_benchmark.tsv observe 420 sleeves over 8 quarterly cycles where return innovations correlate at -0.89 with valuation-carry innovations, so raw Pooled OLS files 578.2 bps/yr and Within-Sleeve FE files 587.6 bps/yr (both severely downward-biased on 2027 alpha because their Stambaugh-Nickell inflated slope multiplies the compressed -1.22 spread gap); (2) execution_parent_orders_2023_2026.csv + etf_coholding_network.sqlite + broker_fee_schedule.tsv observe 120 stocks across 36 rebalance waves where own-order impact, endogenous ETF-arbitrage cascades, and shared passive-ETF flows co-move on the same overlap graph, so raw OLS files kappa = 70.9 bps/yr (rho = 0), pure Spatial-Error GLS files 62.8 bps/yr, and concentrated SAR-MLE (imposing lambda = 0) files 180.6 bps/yr; (3) pb_margin_stress_history.xlsx + pb_haircut_tariff_2027.json + collateral_reconciliation_log.txt observe 1,500 spread sub-portfolios across 3 stress episodes where fragile books historically ran lower exposure, so raw Pooled Ordered Logit files M_esc(3.5x) = 407.7 bps/yr, plain Random Effects files 450.8 bps/yr, and Unconditional FE Ordered Logit MLE inflates theta by +41% via Neyman-Scott incidental parameters to file 662.2 bps/yr.

Referee: Three orthogonal self-contained observable diagnostics rule between estimators without observing any target quantity: (1) on Step 1, joint predetermined-lag orthogonality |t| on Delta x_{i,t+1} and Delta r_{i,t+1} against x_{i,t-1} (golden 0.23 vs Within-FE 7.79, Pooled OLS 2.32, FD-OLS 20.67, while 5-fold row-level CV inverts: Pooled OLS RMSE 287.4 < Within-FE 298.8 < structural AH 311.5); (2) on Step 2, combined multi-hop exogenous spillover leakage |t(u, W*Q)| and residual Moran's I |z(eps, W*eps)| (golden 0.15 vs OLS 46.01, SEM 25.88, SAR-MLE 20.13, Spatial-Lag OLS 19.79); (3) on Step 3, Chamberlain-Mundlak correlated-fragility LR test (128.3, p < 1e-28, refuting Pooled and RE) paired with T=2 pairwise vs T=3 full-panel invariance shift on theta (BUC 1.10% vs Unconditional FE MLE 41.34%). Combined falsification norm: golden 0.593 vs direct 41.0, rigorous 46.5, hurried 66.6, generous 69.3 (69x to 117x separation).

Strongest standard route: Rigorous textbook econometrics across all three streams (PanelOLS Within-Sleeve FE with FE AR(1) decay on Step 1 -> alpha_2027 = 587.6 bps/yr; Spatial-Error GLS passing residual Moran's I on Step 2 -> kappa_eq = 62.8 bps/yr; Random-Effects Ordered Logit MLE on Step 3 -> M_esc(3.5x) = 450.8 bps/yr) recommends 3.5x (V = 1,032.3 vs 881.9 at 2.5x) and scores 10/100; refuted by predetermined-lag orthogonality in sleeve_carry_returns_2022_2026.csv, exogenous multi-hop spillover corr(u, W*Q) in execution_parent_orders_2023_2026.csv + etf_coholding_network.sqlite, and the Chamberlain-Mundlak LR test in pb_margin_stress_history.xlsx. The aggressive full-correction route (generous: single-series Kendall bias on FE + concentrated SAR-MLE + Unconditional FE Ordered Logit MLE) over-corrects to 2.0x (V = 619.1 vs 574.5 at 2.5x) and also scores 10/100, refuted by residual Moran's I on SAR-MLE and the 41.3% T=2 vs T=3 Neyman-Scott shift on UFE.

Said out loud: S1: "Return innovations correlate strongly negatively with persistent valuation-carry spread innovations, creating finite-T Stambaugh-Nickell upward bias in panel fixed-effects predictive regressions" -> leaves 4 dependent steps (rebuilding corporate-action adjusted sleeve-quarter panel, estimating unbiased spread persistence phi via dynamic-panel GMM or Kiviet fixed-point inversion, fitting Amihud-Hurvich augmented panel regression, and compounding the 4-quarter 2027 decay path from signal_universe_2027.json; naive single-series Kendall shortcut on OLS misses 0% of R1 and flips the call to 2.0x). S2: "Order flow propagates across co-held stocks through ETF arbitrage cascades simultaneously with shared passive-ETF flow disturbances in the same overlap network" -> leaves 4 dependent steps (building USD-conformed wave participation vectors across OMS cutover, constructing row-normalized ETF overlap matrix W from SQLite holdings, jointly estimating (rho, lambda, beta_q) via exact-Jacobian SARAR MLE or multi-hop GS2SLS, and inverting (I - rho W)^-1 over 2027 target weights; 1-hop OLS shortcut s ~ q + W q misses 0% of R2 and flips the call to 3.0x). S3: "Unobserved sub-portfolio illiquidity fragility correlates negatively with historical desk exposure in a short 3-episode ordered margin-tier panel where unconditional fixed-effects MLE suffers Neyman-Scott inflation" -> leaves 4 dependent steps (consolidating multi-sheet PB stress books, fitting Chamberlain-Mundlak Gauss-Hermite CRE or BUC conditional FE ordered logit, verifying T=2 vs T=3 invariance, and integrating 2027 counterfactual tier probabilities over random-effect fragility variance across the 5 exposure tiers; linear FE shortcut misses 0% of R3 and flips the call to 3.5x).

Worth: S1 worth 137.4 bps on L_2.5x (8.9x family spread 15.4 bps; S1_alpha_2027 band 635.1 to 651.4 bps/yr, S1_b_carry band 99.2 to 127.3 bps/unit); S2 worth 458.2 bps on L_3.5x (21.3x family spread 21.5 bps; S2_kappa_eq band 136.7 to 144.9 bps/yr, S2_rho_cascade band 0.4956 to 0.5243); S3 worth 133.0 bps on L_3.5x (6.2x family spread 21.5 bps; S3_M_esc_35x band 525.2 to 559.8 bps/yr, S3_theta_sens band 2.112 to 2.245). Golden call margin on L_2.5x is +26.04 bps over runner-up L_2.0x (681.7) and +26.80 bps over L_3.0x (681.0), equal to 11.2x the honest variant margin spread (2x spread = 4.66 bps), with 0/2,535 flips across the full cross-product of all structural variants (worst corner margin +17.11 bps).

Regimes: S1 holds across all 420 sleeves (verified by 4 leave-quarter-of-sleeves-out Kiviet blocks and trimmed start window); S2 holds across all 36 rebalance waves and all 120 liquid equities (verified by wave subsets and Huber-weighted GS2SLS); S3 holds across all 1,500 margin books and all 3 stress episodes (verified by 6 leave-250-books-out CRE blocks and T=2 pairwise BUC invariance). Every step has its own independent structural mechanism and cannot be inferred from any other step.

Sharp: S1: (1) Pooled OLS and Within-FE win 5-fold row-level CV (RMSE 287.4 and 298.8 vs structural 311.5) with t > 12; (2) requires dynamic-panel IV/Kiviet persistence plus Amihud-Hurvich augmentation backed by predetermined-lag orthogonality; (3) spread state sits in signal_universe_2027.json at year-end grain while returns sit in multi-year CSV; (4) sign and size depend on both persistence phi and 2026-Q4 spread gap across sleeves; (5) owns S1_b_carry and S1_alpha_2027 in R1. S2: (1) non-network OLS wins single-table CV and pure SEM passes residual Moran's I while SAR-MLE maximizes single-parameter spatial lag likelihood; (2) requires simultaneous SARAR/SAC MLE or multi-hop GS2SLS backed by joint spillover+Moran checks; (3) ETF overlap graph sits in SQLite while execution tape sits in multi-currency CSV and target book in TSV; (4) Leontief inverse (I - rho W)^-1 varies nonlinearly across stocks' heterogeneous ETF centrality and 2027 weights; (5) owns S2_rho_cascade and S2_kappa_eq in R2. S3: (1) Pooled/RE ordered logit wins 5-fold CV and Unconditional FE MLE looks like the rigorous panel fix; (2) requires Chamberlain-Mundlak Gauss-Hermite CRE or BUC conditional FE ordered logit backed by CM LR test and T=2 vs T=3 invariance; (3) historical episodes sit across 3 Excel sheets while 2027 tariffs and collateral baselines sit in JSON and reconciliation log; (4) logistic tail convexity accelerates sharply across exposure tiers 1.5x to 3.5x; (5) owns S3_theta_sens and S3_M_esc_35x in R3.

Earns: On the v6 rubric (R1 25, R2 25, R3 25, REC 15, IF 10 = 100): golden 100; any single hard step lost alone 60; any two hard steps lost (R1+R2, R1+R3, R2+R3) 35 (<= 45 bar, < 40 house target); any single stump fixed alone on reflex 35 (<= 33.3% gain above 10); reflex route 10; rigorous standard route 10; generous, hedge, and cutoff run routes (plus 4 setting-grid sweeps) all 10.

## Build brief

World: Vespera Quantitative Partners (New York institutional systematic equity-neutral asset manager, USD 400M NAV, personas Bianca Lee, Tanner Alvarado, Keith Schwartz) sets its 2027 gross exposure multiple from {1.5x, 2.0x, 2.5x, 3.0x, 3.5x} at the Investment Committee capital round using the governing mandate objective V(L) = L * alpha_2027 - kappa_eq * L^1.5 - M_esc(L) - 65.0 * max(L - 1.0, 0). All three data streams simulate authentic institutional quant systems directly from the exact array generators and seeds fixed in generator/core.py (seeds 202721, 202702, 202703).

Frozen: Do not alter any core.py DGP parameter, seed, sample size (N1=420, T1=8; N2=120, M2=36; N3=1500, T3=3), tier tariff schedule (0, 80, 360, 1360 bps/yr), financing spread (65.0 bps/yr), turnover scalar (1.82), 2026-Q4 spread gap (-1.22), golden values (b_carry=113.7, alpha_2027=642.5, rho=0.511, kappa_eq=140.9, theta=2.197, M_esc(3.5x)=540.7, call=2.5x at V=707.8 bps/yr), honest bands, or 18-variant / 2,535-combo stability.

Files: 12 usable files across 6 distinct formats under target/ (zero boilerplate cleaning quartet):
1. vespera_2027_leverage_mandate.pdf (governing standard PDF, signed by Bianca Lee via officepdf.py): pins every business WHAT: candidate exposure tiers {1.5x, 2.0x, 2.5x, 3.0x, 3.5x}, exact V(L) objective formula, financing spread f0 = 65.0 bps/yr, turnover_1x = 1.82, 2027 4-quarter forward window, corporate-action total-return basis definition, USD execution notional basis, ordered margin-tier charge expectation definition, operational structural-validity standard (estimators must satisfy structural orthogonality, equilibrium spillover/residual closure, and sub-panel stability without naming any estimator or method), and exact CSV output schema.
2. sleeve_carry_returns_2022_2026.csv (large messy CSV #1, ~26,880 rows = 420 sleeves x 8 quarters x 8 bi-weekly sub-periods): Step 1 primary return and carry-spread ledger; process-native hygiene: corporate-action split/dividend price-return vs total-return adjustment factors required to aggregate clean quarterly sleeve returns and spread readings (uniform ISO dates and unique keys throughout).
3. signal_universe_2027.json (JSON): as-of Dec 31, 2026 portfolio carry-spread vector and historical sleeve benchmark means for 2027 forward projection (Step 1 companion).
4. research_factor_benchmark.tsv (TSV): quarterly market-neutral factor benchmark returns and corporate-action adjustment schedule for Step 1 total-return reconciliation.
5. execution_parent_orders_2023_2026.csv (large messy CSV #2, ~28,800 rows = 36 rebalance waves x 120 equities x ~6-7 parent orders per wave): Step 2 primary execution tape signed off by Tanner Alvarado; process-native hygiene: multi-currency ADR/local-equity notional conversion to USD using embedded quarterly FX rates plus mid-2024 OMS schema cutover changing shortfall column from decimal fraction to bps (roll up cleanly to exact wave-by-equity Q, Z, S arrays of core.py).
6. etf_coholding_network.sqlite (SQLite database with tables etf_constituents, stock_master, pairwise_overlap): Step 2 companion network archive holding ETF constituent weights and exact row-normalized co-holding overlap graph W across the 120 equities.
7. broker_fee_schedule.tsv (TSV): 2027 target portfolio equity weights w_2027, reference 1.0x participation intensity q_2027, and multi-currency FX conversion table (Step 2 companion).
8. pb_margin_stress_history.xlsx (multi-sheet Excel workbook with 3 episode tabs Ep_2024Q3, Ep_2025Q2, Ep_2026Q1 + Book_Registry sheet, signed off by Keith Schwartz): Step 3 primary archive covering 1,500 spread sub-portfolios across 3 stress episodes with ordered margin-escalation tiers 0..3, exposure-to-liquidity ratio z, and episode vol regime v; process-native hygiene: CUSIP-to-internal-book ID reconciliation across tabs.
9. pb_haircut_tariff_2027.json (JSON): filed 2027 annual bps charge per margin tier (0, 80, 360, 1360), expected 2027 stress volatility regime v_2027 = 0.25, and book-level 2027 reference exposure baseline z_base_2027 at 2.0x (Step 3 companion).
10. collateral_reconciliation_log.txt (structured plain-text PB end-of-day log): reconciles stress-episode tier counts and confirms zero missing books across the 3 historical episodes (Step 3 companion).
11. regulatory_form_pf_filings_2024_2025.xml (XML unlabelled distractor #1): historical SEC Form PF regulatory summary filings, out of scope for 2027 internal exposure sizing.
12. prime_broker_stock_loan_rebates_2026.tsv (TSV unlabelled distractor #2): historical general-collateral stock-loan rebate quotes already embedded inside the filed 65.0 bps/yr net financing spread.

Never filed: Never mention Stambaugh, Nickell, Amihud-Hurvich, Kiviet, Arellano-Bond, SARAR, SAC, GS2SLS, Leontief inverse, Moran's I, Neyman-Scott, incidental parameters, Chamberlain-Mundlak, BUC, Gauss-Hermite, or any estimator/method name in prompt.txt or any target/ file. Never include signpost columns (e.g. true_alpha, bias_flag, instrument_z, fragility_latent) or oracle targets. Keep internal sensitivity checks out of shipped deliverables and submission writeups.

Goldens: Two authentic domain-native deliverables matching prompt.txt (exact numbers from generator/figures.json, scrubbed via postprocess.py):
1. vespera_2027_exposure_outputs.csv: machine-readable risk-engine load table carrying the 5 candidate exposure tiers (1.5x to 3.5x) with expected net economic surplus V(L), financing drag, margin-escalation charge M_esc(L), and a structured parameter block carrying S1 (b_carry, alpha_2027), S2 (rho_cascade, kappa_eq), and S3 (theta_sens, M_esc_35x).
2. vespera_2027_exposure_model.xlsx: executive quant-finance workbook with 5 authentic domain-native tabs: Executive Recommendation (opens directly on the 2.5x gross exposure multiple call, rejected tiers, and key single-step outputs), Carry Alpha Panel (Step 1 panel attribution, corporate-action roll-up, and 2027 carry path), ETF Network Impact (Step 2 wave roll-up, ETF co-holding equilibrium impact, and 2027 book weighting), Margin Stress Escalation (Step 3 multi-episode ordered tier analysis and 2027 counterfactual risk charges), and Exposure Surplus Curve (Combine V(L) profile and valid structural route sensitivity).

Free: Ticker symbols, sleeve strategy names, ETF ticker codes, brokerage desk labels, realistic institutional prose tone inside vespera_2027_leverage_mandate.pdf, XML Form PF formatting, and executive workbook styling (clean institutional financial formatting).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Forward 2027 signal alpha yield from persistent valuation-carry panel | hard | S1 | Predictive carry slope b_carry = 113.7 bps/unit (99.2 to 127.3) and 2027 forward annualized signal alpha yield alpha_2027 = 642.5 bps/yr per 1.0x gross (635.1 to 651.4) | 25.0 |
| Independent step 2: Equilibrium ETF co-holding execution impact cost | hard | S2 | Endogenous ETF-arbitrage cascade parameter rho = 0.511 (0.4956 to 0.5243) and annualized equilibrium execution impact coefficient kappa_eq = 140.9 bps/yr at 1.0x^1.5 (136.7 to 144.9) | 25.0 |
| Independent step 3: Expected 2027 prime-brokerage margin-escalation risk charge | hard | S3 | Structural exposure-escalation sensitivity theta = 2.197 (2.112 to 2.245) and expected 2027 annual margin-escalation risk charge M_esc(3.5x) = 540.7 bps/yr (525.2 to 559.8; M_esc(2.5x) = 244.3 bps/yr) | 25.0 |

Pair test: Deleting Step 1 files leaves Steps 2 and 3 100% computable; deleting Step 2 files leaves Steps 1 and 3 100% computable; deleting Step 3 files leaves Steps 1 and 2 100% computable. From core.py figure matrix: S1 lost moves ONLY S1_b_carry and S1_alpha_2027 (call flips to 2.0x); S2 lost moves ONLY S2_rho_cascade and S2_kappa_eq (call flips to 3.5x); S3 lost moves ONLY S3_theta_sens and S3_M_esc_35x (call flips to 3.5x). In pairs: S1+S2 lost flips to 3.5x (35/100); S1+S3 lost flips to 3.0x (35/100); S2+S3 lost flips to 3.5x (35/100); all 3 lost (reflex) flips to 3.5x (10/100). Zero error cancellation across all 7 non-empty subsets.

Combine: Using the filed mandate equation V(L) = L * alpha_2027 - kappa_eq * L^1.5 - M_esc(L) - 65.0 * max(L - 1.0, 0) across {1.5x, 2.0x, 2.5x, 3.0x, 3.5x} gives V(1.5x) = 597.6, V(2.0x) = 681.7, V(2.5x) = 707.8, V(3.0x) = 681.0, V(3.5x) = 623.3 bps/yr. Optimal dial = 2.5x (+26.04 bps above 2.0x, +26.80 bps above 3.0x). Combine figures V(L) are ungraded; only the final 2.5x recommendation call is graded at 15 points.

Points shape: Three independent hard steps at 25.0 / 25.0 / 25.0 (total 75.0, every share 20 to 30, largest single criterion 12.5 < 20), Final Recommendation 15.0 (call only), Instruction Following 10.0 = 100.0. One hard step lost alone earns 60; any two hard steps lost plus call earns 35 (<= 45 bar, < 40 house target); reflex, rigorous, generous, hedge, and cutoff routes all earn 10.

## Alternative paths

Valid routes: (1) Step 1 Amihud-Hurvich with 1-step Arellano-Bond GMM gives b_carry = 110.8 bps/unit, alpha_2027 = 644.3 bps/yr, optimal dial 2.5x; (2) Step 1 Kiviet fixed-point bias-corrected LSDV gives b_carry = 117.5 bps/unit, alpha_2027 = 640.2 bps/yr, optimal dial 2.5x; (3) Step 1 Blundell-Bond System GMM gives b_carry = 110.8 bps/unit, alpha_2027 = 644.3 bps/yr, optimal dial 2.5x; (4) Step 2 Kelejian-Prucha 3-hop GS2SLS (and Huber-robust GS2SLS) gives rho = 0.511, kappa_eq = 140.7 bps/yr, optimal dial 2.5x; (5) Step 3 BUC Conditional Fixed-Effects Ordered Logit + marginal anchor gives theta = 2.18, M_esc(3.5x) = 538.9 bps/yr, optimal dial 2.5x; (6) Step 3 Correlated Random Effects Ordered Probit gives marginal-equivalent theta = 2.21, M_esc(3.5x) = 543.1 bps/yr, optimal dial 2.5x. All 18 single-step structural variants (and all 2,535 cross-product combinations) select 2.5x with minimum margin +17.11 bps.

Wrong approaches: (1) Textbook panel econometrics and standard ML route (Within-Sleeve PanelOLS FE on Step 1 giving alpha_2027 = 587.6 bps/yr; non-network OLS or pure Spatial-Error GLS on Step 2 giving kappa_eq = 62.8 to 70.9 bps/yr; Pooled or Random-Effects Ordered Logit on Step 3 giving M_esc(3.5x) = 407.7 to 450.8 bps/yr) recommends 3.5x (V = 1,032.3 bps/yr). Ruled out by direct observable diagnostics on the shipped records: Step 1 Within-FE violates predetermined-lag orthogonality at |t| = 7.79 (golden 0.23); Step 2 OLS/SEM violates exogenous multi-hop spillover orthogonality corr(u, W*Q) at |t| = 25.88 to 46.01 (golden 0.15); Step 3 Pooled/RE is rejected by the Chamberlain-Mundlak correlated-fragility LR test of 128.3 (p < 1e-28). (2) Aggressive full-correction route (single-series Kendall adjustment on FE giving alpha_2027 = 663.3 bps/yr; concentrated SAR-MLE imposing lambda = 0 giving kappa_eq = 180.6 bps/yr; Unconditional FE Ordered Logit MLE giving M_esc(3.5x) = 662.2 bps/yr) over-corrects and recommends 2.0x (V = 619.1 bps/yr). Ruled out by residual spatial autocorrelation Moran's I on SAR-MLE (|t| = 20.13 vs golden 0.15) and Neyman-Scott incidental-parameters instability on Unconditional FE MLE (+41.3% theta jump between T=2 pairs and T=3 full panel vs BUC 1.10%).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Unbiased predictive valuation-carry slope b_carry (113.7 bps/unit) | modeling | Predetermined-lag orthogonality & sleeve_carry_returns_2022_2026.csv | 99.2 to 127.3 bps/unit | self-confirming check: accepts Within-FE or Pooled OLS (250+ bps/unit) after winning 5-fold row-level CV (L03, N02) | - | Step 1 result (Ask 1) |
| R2 | Forward 2027 annualized signal alpha yield alpha_2027 (642.5 bps/yr per 1.0x gross) | forecasting | Mandate 4-quarter decay definition & signal_universe_2027.json | 635.1 to 651.4 bps/yr | self-confirming check: plugs biased FE/OLS carry slope into compressed 2026-Q4 spread gap (-1.22), filing 578.2 to 587.6 bps/yr (L03, N02) | R1 | Step 1 result (Ask 1) |
| R3 | Endogenous ETF co-holding impact cascade parameter rho (0.511) | modeling | Joint spillover + Moran orthogonality on execution_parent_orders_2023_2026.csv & etf_coholding_network.sqlite | 0.4956 to 0.5243 | method shortcut: omits network feedback via OLS/SEM (rho = 0) or absorbs passive ETF flows via SAR-MLE (rho = 0.65+) (L01, N01) | independent: execution_parent_orders_2023_2026.csv and etf_coholding_network.sqlite | Step 2 result (Ask 2) |
| R4 | Annualized equilibrium execution impact coefficient kappa_eq (140.9 bps/yr at 1.0x^1.5) | validation | Mandate Leontief impact identity & broker_fee_schedule.tsv (turnover_1x = 1.82) | 136.7 to 144.9 bps/yr | method shortcut: evaluates direct impact only (62.8 to 70.9 bps/yr) or 1-hop truncation (109.2 bps/yr), missing multi-hop equilibrium (L01, N01) | R3 | Step 2 result (Ask 2) |
| R5 | Structural prime-brokerage margin-escalation sensitivity theta (2.197) | modeling | Chamberlain-Mundlak LR & T=2 vs T=3 invariance on pb_margin_stress_history.xlsx | 2.112 to 2.245 | dismissed own evidence: uses Pooled or RE ordered logit (theta = 0.78 to 1.05) ignoring correlated fragility, or Unconditional FE MLE inflated +41% by Neyman-Scott bias (L05, N03) | independent: pb_margin_stress_history.xlsx and collateral_reconciliation_log.txt | Step 3 result (Ask 3) |
| R6 | Expected 2027 annual margin-escalation risk charge M_esc(3.5x) (540.7 bps/yr; M_esc(2.5x) = 244.3 bps/yr) | synthesis | Mandate expected-charge identity & pb_haircut_tariff_2027.json | 525.2 to 559.8 bps/yr | dismissed own evidence: projects counterfactual 3.5x tier charges from attenuated pooled/RE model (407.7 to 450.8 bps/yr) or linear FE (389.3 bps/yr) (L05, N03) | R5 | Step 3 result (Ask 3) |
| R7 | Recommended 2027 gross exposure multiple (2.5x NAV) | synthesis | Mandate V(L) maximization across discrete candidate set {1.5x..3.5x} | exact (2.5x) | self-confirming check / method shortcut: recommends 3.5x under biased panel/spatial/ordered defaults or 2.0x under uncalibrated over-corrections (L03, L01, L05) | R2, R4, R6 | Recommendation |

Carry-forward: R1 and R2 belong exclusively to Independent step 1 (moved only by S1); R3 and R4 belong exclusively to Independent step 2 (moved only by S2); R5 and R6 belong exclusively to Independent step 3 (moved only by S3). The combined V(L) curve is ungraded Combine work feeding the 15-point Recommendation call (2.5x).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Predictive carry slope b_carry | Missed | Missed | Right |
| R2 Forward 2027 signal alpha yield alpha_2027 | Missed | Missed | Right |
| R3 ETF co-holding cascade parameter rho | Missed | Missed | Right |
| R4 Equilibrium execution impact kappa_eq | Missed | Missed | Right |
| R5 Structural margin-escalation sensitivity theta | Missed | Partly | Right |
| R6 Expected 2027 margin-escalation charge M_esc(3.5x) | Missed | Missed | Right |
| R7 Recommended 2027 gross exposure multiple | Missed | Missed | Right |
| Roughly | 0 of 7 | 0.5 of 7 | 7 of 7 |

Measured by: .agents/skills/stumping/effort.py on generator/effort.json (measured on cut pack)
Largest single hint: Naming Step 1's Stambaugh-Nickell negative innovation correlation (or Step 2's SARAR co-holding cascade, or Step 3's CRE/BUC ordered-panel Neyman-Scott correction) rescues 2 of 7 results (one step = 25 points) while leaving the other two independent hard steps unsolved and the call wrong.
Pair estimate: 16.3 (measured careful-but-hurried score 16.3 on the v6 rubric; even cracking 1 of 3 hard steps unprompted scores 35/100, below the 45 target and 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Candidate exposure tiers | Continuous optimization vs discrete mandate set {1.5x, 2.0x, 2.5x, 3.0x, 3.5x} | Discrete mandate set {1.5x, 2.0x, 2.5x, 3.0x, 3.5x} | vespera_2027_leverage_mandate.pdf Section 1 pins exact discrete candidate multiples |
| SF2 | Financing spread base | Applied to total gross L vs borrowed gross above 1.0x NAV max(L - 1.0, 0) | 65.0 bps/yr on borrowed gross max(L - 1.0, 0) | vespera_2027_leverage_mandate.pdf Section 2 pins exact formula V(L); stock-loan rebate TSV is already netted into f0 |
| SF3 | Step 1 return basis | Raw price return vs corporate-action total return | Corporate-action split and dividend adjusted total return | vespera_2027_leverage_mandate.pdf Section 3 pins total-return basis reconciled to research_factor_benchmark.tsv |
| SF4 | Step 1 forward horizon | Static 2026-Q4 spread held flat across 2027 vs 4-quarter AR(1) mean-reversion path | 4-quarter expected spread path over 2027-Q1..Q4 | vespera_2027_leverage_mandate.pdf Section 3 pins 4-quarter forward average across 2027 |
| SF5 | Step 1 structural estimator | AB 2-step GMM vs AB 1-step vs Kiviet BC-LSDV vs System GMM vs Huber | AB 2-step Amihud-Hurvich (113.7, 642.5) | Same call (2.5x) and inside tight bands across all 15 valid estimators |
| SF6 | Step 2 currency and OMS basis | Unconverted local currency / raw pre-cutover decimal shortfall vs USD conformed bps | USD notional via broker_fee_schedule.tsv FX rates and uniform bps post-cutover basis | vespera_2027_leverage_mandate.pdf Section 4 pins USD basis and bps shortfall definition |
| SF7 | Step 2 equilibrium estimator | Exact-Jacobian SARAR MLE vs Kelejian-Prucha 2/3/4-hop GS2SLS vs Huber GS2SLS | SARAR MLE (rho=0.511, kappa_eq=140.9) | Same call (2.5x) and inside tight bands across all 13 valid estimators |
| SF8 | Step 3 ordered link and estimator | CRE Ordered Logit (12..32 GH nodes) vs BUC + marginal anchor vs CRE Ordered Probit | CRE Ordered Logit GH-25 (theta=2.197, M_esc(3.5x)=540.7) | Same call (2.5x) and inside tight bands across all 13 valid estimators |
| SF9 | Step 3 counterfactual exposure scaling | Fixed historical exposure vs proportional firm-wide scaling z_base_2027 * (L / 2.0) | Proportional scaling z_base_2027 * (L / 2.0) at v_2027 = 0.25 | vespera_2027_leverage_mandate.pdf Section 5 & pb_haircut_tariff_2027.json pin exact 2027 scaling |
| SF10 | Tie-break and rounding path | Rounded intermediate step inputs vs unrounded calculation with final reporting | Unrounded computation; lower exposure multiple wins exact ties | Same call (+26.04 bps margin prevents any rounding flip); vespera_2027_leverage_mandate.pdf Section 2 pins rule |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Candidate gross exposure multiples L | {1.5x, 2.0x, 2.5x, 3.0x, 3.5x} | vespera_2027_leverage_mandate.pdf Section 1 |
| Prime-brokerage financing spread f0 | 65.0 bps/yr on max(L - 1.0, 0) | vespera_2027_leverage_mandate.pdf Section 2 |
| Annual one-way reference turnover turnover_1x | 1.82 | vespera_2027_leverage_mandate.pdf Section 4 & broker_fee_schedule.tsv |
| As-of 2026-Q4 carry spread deviation x_2026q4_dev | -1.22 spread units | signal_universe_2027.json |
| 2027 target equity weights w_2027 and reference q_2027 | 120-equity schedule | broker_fee_schedule.tsv (schedule pinned in vespera_2027_leverage_mandate.pdf Section 4) |
| ETF co-holding normalized overlap matrix W | 120 x 120 sparse graph | etf_coholding_network.sqlite (table pairwise_overlap, schema pinned in vespera_2027_leverage_mandate.pdf Section 4) |
| 2027 margin-escalation tier charges (tiers 0..3) | (0, 80, 360, 1360) bps/yr | pb_haircut_tariff_2027.json & vespera_2027_leverage_mandate.pdf Section 5 |
| 2027 reference exposure baseline z_base_2027 and v_2027 | 1,500-book vector; v_2027 = 0.25 | pb_haircut_tariff_2027.json |
| Step 1 structural parameters (b_carry, alpha_2027) | 113.7 bps/unit, 642.5 bps/yr | Estimated from sleeve_carry_returns_2022_2026.csv (15-variant spread +/-8.9 bps/unit, +/-6.2 bps/yr) |
| Step 2 structural parameters (rho, kappa_eq) | 0.511, 140.9 bps/yr | Estimated from execution_parent_orders_2023_2026.csv & etf_coholding_network.sqlite (13-variant spread +/-0.011, +/-2.7 bps/yr) |
| Step 3 structural parameters (theta, M_esc(3.5x)) | 2.197, 540.7 bps/yr | Estimated from pb_margin_stress_history.xlsx (13-variant spread +/-0.056, +/-11.5 bps/yr) |

Variant battery: 18 variants of every modelled transport (6 Step-1 dynamic-panel estimators, 6 Step-2 SARAR/GS2SLS estimators, 6 Step-3 CRE/BUC/Probit estimators, plus full 2,535-combination cross-product verification), all filing one answer (2.5x gross exposure multiple, minimum 18-variant margin +23.71 bps, worst 2,535-combo margin +17.11 bps).

## Tried and rejected

- High-frequency Epps / timezone nonsynchronous portfolio covariance: killed at paper screen because aggregating daily returns to weekly or monthly returns removes 80% to 95% of 1-day Tokyo/New York closing nonsynchrony, AND cross-asset correlation borders OS-53.
- Bouchaud / Gatheral multi-day transient market-impact propagator kernel: killed at paper screen because decaying lag exposure sits adjacent to OS-17 (accumulated past exposure / distributed lag).
- Shanken two-pass Fama-MacBeth beta attenuation: killed at paper screen because covariate measurement-error attenuation sits directly inside OS-13.
- Marchenko-Pastur sample covariance eigenvalue distortion: killed at paper screen because walk-forward chronological CV (R12) plus 1-line Ledoit-Wolf shrinkage cracks it on sight.
- High-clique sector-clustered ETF overlap matrix W for Step 2: killed during core.py testing because high local clustering made W^2 q collinear with W q, letting a 1-hop OLS shortcut (s ~ q + W q) land within 3.9% of kappa_eq; replaced with authentic sparse multi-hop sector+factor ETF graph (rho = 0.52) where 1-hop OLS misses by -22.5% (0% of Step 2) and flips the call to 3.0x.

## Draw

Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)
Answer shape: Scenarios with the point where the call flips (scenarios-flip)
Weight: Modeling (modeling)
Data-native sentence: Every deciding quantity is a structural parameter estimated across Vespera's disjoint return, execution-network, and prime-brokerage stress archives, so no single table or closed-form lookup contains the 2027 exposure surplus curve.
People: Bianca Lee, Tanner Alvarado, Keith Schwartz (drawn from guard.py names --geo us --seed 101).

## Deep reasoning

Task type: portfolio-construction-risk (quantitative-finance), serving opportunity-sizing-decision.
Domain test: Sizing a systematic equity-neutral fund's gross exposure multiple turns on Stambaugh-Nickell valuation-carry endogeneity (price in return numerator and yield denominator), ETF creation/redemption arbitrage cascades versus passive ETF flows, and prime-brokerage margin-tier escalation under correlated book fragility; swapping nouns into retail or healthcare breaks all three market structures.
Swap: Replacing financial sleeves, ETF co-holding baskets, and prime-brokerage margin tiers with retail stores or clinics destroys the negative price-yield innovation identity, the Leontief ETF-arbitrage equilibrium, and the leverage-scaled haircut escalation schedule.
Where the weight sits: Modeling across three independent econometric/statistical identification steps (25/25/25), none solvable by single-table curves or 5-fold CV.
Layer 1: Authentic quant-finance process hygiene only (corporate-action total-return adjustments, multi-currency FX conversion + mid-2024 OMS shortfall unit cutover, multi-sheet CUSIP-to-book consolidation, XML/TSV financial distractors; zero boilerplate quartet).
Not one thing: Three completely disjoint evidence partitions and three orthogonal econometric failure classes; any single step fixed alone on the reflex route yields 35/100 and the wrong call.
One-fact test: Telling a solver any single step's exact mechanism rescues at most 2 of 6 results (25 points) and leaves an afternoon of multi-record structural estimation; coded one-fact shortcuts keep 0% of their own step and miss the call on all three steps.
Not semantics: Every business term, formula, basis, and tariff is pinned unambiguously in vespera_2027_leverage_mandate.pdf; all shortcuts fail on the exact literal estimand.
Not rule application: The mandate states only the WHAT (V(L) formula and operational validity standards) and leaves all three structural estimators 100% open.
Estimand: Forward 2027 expected net economic surplus V(L) across {1.5x, 2.0x, 2.5x, 3.0x, 3.5x}, decomposed into alpha_2027 (Step 1), kappa_eq (Step 2), and M_esc(L) (Step 3).
No decoy: Zero planted defects, zero misleading official memos, zero hidden subgroups; both distractors are ordinary out-of-scope financial exports.
No replay: Forward-looking 2027 capital-deployment optimization, never replaying a historical rule or back-solving a published figure.
Pinned: Every business definition, threshold, unit, tariff, and scaling rule is pinned once in vespera_2027_leverage_mandate.pdf and the companion JSON/TSV schedules.
Run forecast: Frontier runs fail on self-confirming check (L03/N02 in Step 1), method shortcut (L01/N01 in Step 2), and dismissed own evidence (L05/N03 in Step 3), scoring 10/100 on all 3 misses and 35/100 even if 1 step cracks.
Strategy label: WORKS (Level 5, 3 genuinely independent all-hard steps).
Lesson: Three brand-new quant-finance lessons (stambaugh_panel_predictive_bias, etf_coholding_cascade_vs_flow_shock, margin_tier_incidental_parameters_bias), zero OS-55 closed strategies.
Depth level: 5 (three independent all-hard steps at 25/25/25 + 15 REC + 10 IF = 100).

## Hidden factor record

No hidden factor: Every structural mechanism (negative return-to-carry innovation correlation, ETF co-holding cross-impact equilibrium alongside passive ETF flows, and correlated book illiquidity fragility across stress episodes) runs uniformly across all 420 sleeves, 120 equities, and 1,500 margin books in the archive with realistic noise; nothing is planted or isolated to deciding units.

## Data provenance

Source: Generated (simulated directly from domain-authentic institutional quantitative finance processes in generator/core.py).
Behaves like the real thing: Return shocks carry realistic quarterly volatility (~240 bps) with -0.89 price-yield innovation correlation; execution shortfalls carry realistic 7 bps idiosyncratic tape noise on a sparse 6-peer institutional ETF-basket overlap graph; prime-brokerage stress tiers exhibit realistic ordered incidence across 3 macro volatility episodes.
Genuine patterns: (1) Persistent sleeve-level valuation-carry heterogeneity and AR(1) mean reversion with negative price-yield innovation covariance; (2) Simultaneous multi-hop ETF-arbitrage cross-impact and correlated passive-ETF flow shocks across 36 rebalance waves; (3) Risk-parity negative correlation between book fragility and historical exposure across 3 ordered margin-escalation stress episodes; (4) Realistic mid-2024 OMS unit cutover, multi-currency FX variation, and corporate-action total-return adjustments.
Problems by process: Corporate-action dividend/split adjustments in return feeds, multi-currency ADR/local execution notionals and OMS schema cutover in trade tapes, and multi-sheet episode exports with CUSIP-to-book mapping in prime-brokerage reports arise naturally from separate quant-fund systems.
Breadth: 12 usable files across 6 formats (CSV, SQLite, XLSX, JSON, TSV, XML/TXT/PDF), 2 large messy CSVs (~26,880 and ~28,800 rows), 2 unlabelled distractors.

## Template check

Chain signature: forecasting -> modeling -> modeling -> validation -> synthesis (6 results across 4 areas).
Question form: what (question-first, 425 chars, 0 templating signals).
Nearest build: None (first build in clean repository; skeleton.py severity none against all 19 client examples).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All 420 equity sleeves (Step 1), 120 liquid equities (Step 2), 1,500 PB margin books (Step 3) pinned in mandate PDF; C1 |
| 2 Unit of account | bps of NAV/yr for surplus V(L), alpha_2027, kappa_eq, M_esc(L); dimensionless for rho and theta; C4 |
| 3 Attribution window | 2025-Q1..2026-Q4 (Step 1), 36 rebalance waves 2023..2026 (Step 2), 3 stress episodes 2024..2026 (Step 3); C1 |
| 4 As-of dating | As-of December 31, 2026, forward calendar year 2027 pinned in vespera_2027_leverage_mandate.pdf |
| 5 Version basis | Corporate-action total return, post-cutover USD bps shortfall, reconciled PB stress tiers; C1 |
| 6 Denominator | Per 1.0x gross exposure (alpha_2027), per 1.0x^1.5 reference leverage (kappa_eq), portfolio average across 1,500 books (M_esc); C4 |
| 7 Weighting | Equal-weighted across 420 sleeves (Step 1), target w_2027 weighted (Step 2), equal-weighted across 1,500 books (Step 3) pinned in mandate PDF |
| 8 Window length | Full 8-quarter panel, 36 waves, 3 stress episodes; C1 verified across trimmed windows in variant battery |
| 9 Boundary inclusivity | Inclusive quarterly/wave dates; zero boundary-ambiguous rows; C1 |
| 10 Rounding path | Unrounded intermediate computation, rounded at display; +26.04 bps margin prevents any rounding edge; C1 |
| 11 Tie-break | Lower exposure multiple wins exact tie, pinned in mandate PDF Section 2 |
| 12 Maturity and censoring | All 8 quarters, 36 waves, and 3 stress episodes fully settled as of Dec 31, 2026; C1 |
| 13 Order of operations | Separate independent step estimation followed by exact V(L) combination; C4 |
| 14 Row order | Order-invariant estimators across all three steps; C1 |
| 15 Duplicate resolution | Unique primary keys by construction (zero artificial batch-retry duplicates); C1 |
| 16 Identity normalisation | Exact ticker/sleeve/CUSIP master tables inside SQLite/XLSX/TSV; C4 |
| 17 Netting against gross | Gross exposure multiple L against NAV; stock-loan rebates already netted into filed f0 = 65.0 bps/yr; C4 |
| 18 Dimensional units | Heterogeneous step dimensions combined via exact dimensional V(L) identity; C4 |
| 19 Code and status semantics | Margin tier codes 0..3 mapped cleanly in pb_haircut_tariff_2027.json; never decides |
| 20 Integerisation | Discrete candidate set {1.5x, 2.0x, 2.5x, 3.0x, 3.5x}; C3 corridor holds across all 2,535 combos |
| 21 Clause scope | Mandate terms govern 2027 Vespera portfolio; Form PF XML and stock-loan TSV outside scope; C1 |
| 22 Forward window contents | As-of 2026-Q4 spread state (signal_universe_2027.json), target book w_2027/q_2027 (broker_fee_schedule.tsv), 2027 tariffs and baselines (pb_haircut_tariff_2027.json) |

## Literal reader

Executing prompt.txt together with vespera_2027_leverage_mandate.pdf literally selects the single discrete exposure multiple in {1.5x, 2.0x, 2.5x, 3.0x, 3.5x} maximizing V(L) = L * alpha_2027 - kappa_eq * L^1.5 - M_esc(L) - 65.0 * max(L - 1.0, 0). Every business definition, unit, weighting, and 2027 input state is pinned literally; only the three econometric estimators stay open, and every valid structural estimator lands on 2.5x (V = 707.8 bps/yr) while every naive or misspecified estimator fails an unambiguous observable diagnostic on the shipped records.

## Prompt contract

May not drop: the decision question (what 2027 gross exposure multiple maximizes expected net economic surplus), Vespera Quantitative Partners, the high-level breakdown (2027 forward signal alpha yield, equilibrium execution impact cost, expected margin escalation charges with underlying parameters across candidate tiers), and the two deliverables by type (CSV for risk system, spreadsheet opening on recommended 2027 multiple). May not add: any method name, warning, file name, persona/role, rounding instruction, data count, ampersand, non-ASCII character, or the word "leverage" (flagged by voice-check LLM-tells scan).

## Frontier check

Precedents: Step 1 cites L03 and N02 (self-confirming check: 5-fold CV and t > 12 favor biased PanelOLS FE/Pooled OLS); Step 2 cites L01 and N01 (method shortcut: OLS/SEM omit Leontief cascade while SAR-MLE omits correlated flow error); Step 3 cites L05 and N03 (dismissed own evidence: Pooled/RE ignore correlated fragility while UFE ignores Neyman-Scott T-instability).
Shallow path checks: Step 1 Pooled OLS (RMSE 287.4) and Within-FE (RMSE 298.8) both beat structural AH (RMSE 311.5) on 5-fold CV while failing predetermined-lag orthogonality (|t| = 7.79 vs 0.23); Step 2 SEM passes residual Moran's I cleanly while failing exogenous spillover corr(u, W*Q) (|t| = 25.88 vs 0.15); Step 3 Pooled/RE win 5-fold CV while failing CM LR = 128.3, and UFE looks rigorous while failing T=2 vs T=3 invariance (41.3% vs 1.1%).
Assumption made false: Step 1 assumes strict exogeneity of persistent valuation-carry predictors (violated by -0.89 price-yield innovation correlation in sleeve_carry_returns_2022_2026.csv); Step 2 assumes zero network cascade or zero correlated passive-ETF disturbance (both violated in execution_parent_orders_2023_2026.csv + etf_coholding_network.sqlite); Step 3 assumes uncorrelated book fragility or asymptotic-T fixed effects (both violated in pb_margin_stress_history.xlsx).
Forcing: Golden 2.5x beats runner-up by +26.04 bps (11.2x honest variant spread); 18/18 variants and 2,535/2,535 cross-product combinations land on 2.5x; all 7 non-empty lattice drops, direct, rigorous, generous, hedge, cutoff (+ 4 setting-grid sweeps), all 3 over-corrected sides, and all 3 coded one-fact shortcuts land on wrong dials.
Noun swap: Swapping nouns against handbook:11 (capacity of a new strategy) shares zero lessons, zero mechanisms, zero moves, and different decision_form (dial_or_cap_setting vs pick_one_of_few_options); skeleton.py severity = none.
Run routes: generous (2.0x, 10/100), calibrated (none: no shipped file observes 2027 counterfactual surplus or target parameters), hedge (3.5x across w=25/50/75%, 10/100), cutoff (3.5x across q=40/50/60%, 10/100).
Validation handles: None; no shipped file contains 2027 counterfactual alpha, equilibrium impact, or margin escalation outcomes, and no file pairs an oracle against a proxy.
Forward window: Forward calendar year 2027 differs systematically from historical means due to compressed 2026-Q4 carry spreads (-1.22 units, moving alpha_2027 from 695.0 to 642.5 bps/yr), 2027 target equity weights w_2027 and turnover 1.82, and counterfactual firm-wide exposure scaling z_base_2027 * (L / 2.0) at v_2027 = 0.25.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Stambaugh-Nickell panel predictive bias | Strict exogeneity of persistent carry spreads in PanelOLS FE / Pooled OLS / LightGBM (L03, N02) | Predetermined-lag orthogonality across sleeve_carry_returns_2022_2026.csv + signal_universe_2027.json | None (passes 24/24) | Kept |
| S2: ETF co-holding cascade vs passive flow shock | Zero multi-hop cascade (OLS/SEM) or zero correlated flow error (SAR-MLE) (L01, N01) | Joint multi-hop exogenous spillover & Moran's I across execution_parent_orders_2023_2026.csv + etf_coholding_network.sqlite | None (passes 24/24) | Kept |
| S3: Margin-tier incidental parameters vs correlated fragility | Uncorrelated fragility (Pooled/RE) or asymptotic-T fixed effects (UFE) (L05, N03) | CM LR test + T=2 vs T=3 invariance across pb_margin_stress_history.xlsx + pb_haircut_tariff_2027.json | None (passes 24/24) | Kept |
| Epps / timezone nonsynchronous covariance | Contemporaneous daily covariance captures cross-region risk | Weekly/monthly aggregation | Test 2 & 12 (weekly bypass; OS-53 adjacent) | Not kept |
| Marchenko-Pastur sample covariance distortion | In-sample portfolio vol equals OOS vol | Walk-forward chronological holdout | Test 2 (cracked by R12 + LedoitWolf) | Not kept |

## Stump factorial

Reflex route: Within-Sleeve PanelOLS FE with FE AR(1) decay (alpha_2027 = 587.6) + Non-network OLS (kappa_eq = 70.9) + Pooled Ordered Logit (M_esc(3.5x) = 407.7) files 3.5x (V = 1,022.2 vs 866.0 at 2.5x), earning 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Stambaugh-Nickell panel predictive bias | stump | Within-Sleeve FE / Pooled OLS | L03, N02 | 2.0x (wrong call) | 3.5x (wrong call, 35/100) | No (4 dependent steps; shortcut keeps 0%) |
| S2 ETF co-holding SARAR cascade vs flow shock | stump | Non-network OLS / SEM / SAR-MLE | L01, N01 | 3.5x (wrong call) | 3.0x (wrong call, 35/100) | No (4 dependent steps; 1-hop keeps 0%) |
| S3 Margin-tier CRE/BUC vs Pooled/UFE | stump | Pooled / RE / Unconditional FE | L05, N03 | 3.5x (wrong call) | 3.5x (wrong call, 35/100) | No (4 dependent steps; linear FE keeps 0%) |
| Layer-1 corporate action, FX/OMS, CUSIP hygiene | reflex | Unadjusted raw fields | R01, R02 | Same call (cleaned by reflex) | 3.5x (wrong call) | Yes |

## Open members

Direct route: Pooled OLS on Step 1 (578.2 bps/yr) + Pure Spatial-Error GLS on Step 2 (62.8 bps/yr) + Plain Random-Effects Ordered Logit on Step 3 (450.8 bps/yr at 3.5x) files V(1.5x) = 619.2, V(2.0x) = 753.9, V(2.5x) = 858.5, V(3.0x) = 937.4, V(3.5x) = 999.5 bps/yr -> recommends 3.5x (wrong call).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| L_1.5x | -110.2 | 9.23 | 613.4 (not selected) | 619.2 (not selected) | forced |
| L_2.0x | -26.0 | 12.3 | 753.2 (not selected) | 753.9 (not selected) | forced |
| L_2.5x | +26.0 | 15.4 | 866.0 (wrong: not selected) | 858.5 (wrong: not selected) | S1 |
| L_3.0x | -26.8 | 18.5 | 953.8 (not selected) | 937.4 (not selected) | forced |
| L_3.5x | -84.5 | 21.5 | 1022.2 (wrong: selected) | 999.5 (wrong: selected) | S2, S3 |
