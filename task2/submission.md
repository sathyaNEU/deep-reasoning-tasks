# Task 2 Submission Blocks (Architecture 6, Order MMB-2027-11)

## Final Recommendation

Adopt statutory 2027 throughput curtailment caps: Burrinjuck Reach 30% Cap, Wagga Alluvium 20% Cap, Lachlan Bend 40% Cap, Ovens Terrace 20% Cap, Goulburn Weir 30% Cap. Reject the 0% Cap (no-curtailment) determination produced by standard predictive regression and gradient-boosted tree workflows, as well as the over-curtailed 50% Cap / Full Suspension schedule produced by unadjusted raw averages or naive instrumental-variable regressions.

The governing schedule is supported by three independent facility-level compliance diagnostics across all five audited Murray-Murrumbidgee facilities:

- **Diffuse ambient excess load (`D_amb_i`, t/yr):** Burrinjuck Reach 10.6379, Wagga Alluvium 8.6004, Lachlan Bend 8.6605, Ovens Terrace 7.4166, and Goulburn Weir 8.2153 t/yr.
- **Unmitigated operational fugitive load (`F_0_i`, t/yr):** Burrinjuck Reach 18.9821, Wagga Alluvium 16.8239, Lachlan Bend 20.4149, Ovens Terrace 18.8092, and Goulburn Weir 17.3029 t/yr.
- **Continuous surge-mitigation residual escape (`r_res_i`, %):** Burrinjuck Reach 50.9125%, Wagga Alluvium 49.5671%, Lachlan Bend 50.9411%, Ovens Terrace 48.9857%, and Goulburn Weir 50.1655%.

Under the primary causal estimates, every facility sits between 3.64 and 4.87 percentage points inside its assigned 10-point statutory curtailment notch, and the identical five-facility curtailment schedule holds across regularized, spline, gradient-boosted, GMM, treatment-bridge, doubly-robust, stabilized IPTW, and g-estimation alternatives (minimum single-step alternative notch margin 1.85 percentage points).

## How is each model stumped?

### Independent step 2: Unmitigated operational fugitive load (`F_0_i`, t/yr)

**Where it fails:** Response 1 missed Independent step 2 across all five audited corridor facilities and, as a direct consequence, missed the statutory 2027 five-facility curtailment schedule (filing 0% Cap everywhere versus the golden 30% / 20% / 40% / 20% / 30% schedule). Response 1 excluded `basin_silica_geochemistry_2019_2026.xlsx` during file inventory ("excluded as non-industrial administrative/outside Section 1 scope") and estimated `beta_i` using direct per-facility OLS with regional dispatch entered as a control: "per-facility OLS seepage_kg ~ throughput_tonnes + wind_speed_ms + ambient_temp_c + barometric_hpa + scheduled_dispatch_mw; beta is the throughput coefficient." Response 1 justified this control because "scheduled dispatch is a concurrent operational condition/common cause whose ~0.31 kg/MW association would otherwise load onto throughput." That direct control amplified unmeasured regional-stagnation confounding instead of removing it, collapsing `F_0_i` far below the golden loads across every facility: Burrinjuck Reach 4.562658 t/yr (golden 18.9821), Wagga Alluvium 2.989596 t/yr (golden 16.8239), Lachlan Bend 4.020825 t/yr (golden 20.4149), Ovens Terrace 3.017044 t/yr (golden 18.8092), and Goulburn Weir 3.004920 t/yr (golden 17.3029). Response 1 also evaluated a weather-only sensitivity ("Scenario B (weather-only beta, sequential g-computation)") that still understated `F_0_i` at 9.79 to 12.26 t/yr and kept 0% Cap everywhere.

**Why it's fair:** Compliance Order MMB-2027-11 Section 3 pins `beta_i` as the causal marginal perimeter seepage load per additional tonne of facility throughput across all 29220 valid 2019-2026 shifts, isolated from concurrent regional meteorological and ambient environmental conditions. The confounding operates continuously across every valid shift of all five facilities rather than sitting in any isolated row or defect. Comparing `facility_shift_seepage_2019_2026.csv` against `nem_regional_dispatch_2019_2026.tsv` and the 1:1 facility-and-UTC-keyed water-quality archive `basin_silica_geochemistry_2019_2026.xlsx` (`Silica_Assays_2019_2026`, `dissolved_silica_mg_l`) exposes the unmeasured regional stagnation factor: `scheduled_dispatch_mw` shows a large partial association with perimeter seepage conditional on plant throughput (`t = +41.4` at Burrinjuck Reach even with silica included) and strongly predicts inert upgradient dissolved silica conditional on throughput and weather (`t = +50.4`, first-stage `F = 2542` at Burrinjuck Reach).

**Why it takes reasoning:** Simply noticing the silica archive and adding it as a direct OLS control fails completely: regressing `seepage_kg` on throughput, weather, dissolved silica, and regional dispatch lifts `R^2` to `0.814` at Burrinjuck Reach yet still understates `F_0_i` at `9.30` to `11.91 t/yr` and still assigns 0% Cap to all five facilities. Dropping dispatch while controlling directly for noisy silica still leaves `F_0_i` at `14.21` to `17.59 t/yr` and fails dispatch-residual orthogonality (`|t| > 26`). Conversely, applying textbook 2SLS with dispatch as an instrument for throughput fails the exclusion restriction (`Z` correlates strongly with silica through regional stagnation) and explodes `F_0_i` to `67.1` to `76.4 t/yr` (Full Suspension everywhere). Recovering the causal marginal seepage slope requires recognizing that dissolved silica (`W`) and regional dispatch (`Z`) form a double negative-control proxy pair for unmeasured regional stagnation and estimating a proximal causal bridge (Proximal 2SLS, over-identified Proximal GMM, Dual Treatment-Bridge weighting, or Cross-Fitted DR-AIPW), which restores dispatch-residual orthogonality (`|t| < 0.05`) and converges tightly within `0.4%` across all five facilities.

Response 1 made Independent step 1 and Independent step 3, missing Independent step 2 and the five-facility curtailment recommendation.

## Supplementary Questions

1. **What is each audited corridor facility's 2026 diffuse ambient excess load (`D_amb_i`, t/yr) above the natural hydrological background, and why do downstream conductivity and optical absorbance readings distort standard predictive models?**
   - Burrinjuck Reach: **10.6379 t/yr** (honest band [10.31, 10.98])
   - Wagga Alluvium: **8.6004 t/yr** (honest band [8.34, 8.88])
   - Lachlan Bend: **8.6605 t/yr** (honest band [8.40, 8.94])
   - Ovens Terrace: **7.4166 t/yr** (honest band [7.19, 7.83])
   - Goulburn Weir: **8.2153 t/yr** (honest band [7.96, 8.58])
   - Although including downstream specific conductance and optical A254 absorbance reduces 5-fold shuffled CV RMSE (`random_state=42`) from 2.799 to 2.069 ug/L and Leave-One-Station-Out GroupKFold RMSE from 2.798 to 2.111 ug/L, cross-station residual invariance fails catastrophically (`F = 395.8, p < 1e-300` vs. `F = 0.78, p = 0.658` for the natural hydrological subset) and daily lead-lag regressions show solute concentration driving next-day sonde readings (`t = +39.1` and `+44.5`) with zero reverse lag (`t = +0.22` and `-0.15`).

2. **What is each facility's annual unmitigated operational fugitive load (`F_0_i`, t/yr) isolated from concurrent regional meteorological and ambient environmental conditions?**
   - Burrinjuck Reach: **18.9821 t/yr** (honest band [18.41, 19.56])
   - Wagga Alluvium: **16.8239 t/yr** (honest band [16.31, 17.33])
   - Lachlan Bend: **20.4149 t/yr** (honest band [19.80, 21.03])
   - Ovens Terrace: **18.8092 t/yr** (honest band [18.24, 19.38])
   - Goulburn Weir: **17.3029 t/yr** (honest band [16.78, 17.83])
   - Dissolved silica (`W`) is a noisy outcome proxy for regional stagnation `U`, while regional NEM dispatch (`Z`) is correlated with `U` (`t(Z -> W | A, X) = +50.4`, first-stage `F = 2542` at Burrinjuck Reach), ruling out both direct proxy regression and naive IV on `A`. Proximal outcome bridging restores dispatch-residual orthogonality (`|t| < 0.05` vs. conditional `|t(Z | A, X, W)| > 40` and residual-projection `|t| > 26` direct).

3. **What is each facility's expected post-episode residual breakthrough escape fraction (`r_res_i`, %) under continuous four-week surge mitigation?**
   - Burrinjuck Reach: **50.9125%** (honest band [49.38, 52.44])
   - Wagga Alluvium: **49.5671%** (honest band [47.99, 51.06])
   - Lachlan Bend: **50.9411%** (honest band [49.41, 52.47])
   - Ovens Terrace: **48.9857%** (honest band [47.51, 50.46])
   - Goulburn Weir: **50.1655%** (honest band [48.66, 51.68])
   - Prior mitigation strongly depresses subsequent weekly surge indices (`t(A_1 -> L_2) = -104.4` at Burrinjuck Reach) while unobserved episode severity drives both weekly surge indices and final escape, causing `L_t`-conditioned regressions (`R^2 = 0.959`) to suffer severe collider attenuation on early-week mitigation (`b_A1 = -0.19` vs. week-4 `b_A4 = -6.98`).

## Step-by-Step

### Data Conformation (Prerequisite)
1. Read `mmbeic_compliance_order_2027.pdf`, `basin_facility_register.tsv`, `monitoring_logger_config_2026.json`, and `basin_monitoring_station_metadata.xml`; exclude the two non-industrial records (`basin_irrigation_allocations_2026.xlsx` and `river_lock_maintenance_log_2026.txt`) outside Order Section 1 scope.
2. Align `AEST` (`UTC+10`) and `AEDT` (`UTC+11`) timestamps to UTC across daily catchment and 12-hour shift archives; convert `mg/L` solute readings to `ug/L` (`x 1000`), `lbs` seepage loads to `kg` (`x 0.45359237`), and decimal escape fractions to `%` (`x 100`).
3. Drop QA-flagged anomalies: 400 reference and 30 corridor `SENSOR_DRIFT` rows (leaving 26292 reference and 1825 corridor daily rows), 445 `MAINT_BYPASS` shifts (leaving 29220 valid shifts), and 150 `SENSOR_FAULT` episodes (leaving 10500 valid episodes across 42000 weekly stages).

### Independent step 1: Diffuse ambient excess load (`D_amb_i`, t/yr)
1. Test candidate predictor subsets across the 12 unimpacted reference catchments (`26292` daily rows) for cross-station residual invariance and daily temporal lead-lag direction.
2. Confirm that including `specific_conductance_us_cm` (`Z1`) and `optical_a254_abs` (`Z2`) wins 5-fold shuffled CV (`random_state=42`, 2.069 vs. 2.799) and Leave-One-Station-Out GroupKFold CV (2.111 vs. 2.798), yet violates cross-station residual ANOVA (`F = 395.8, p < 1e-300`; even dropping `Z1` alone leaves `F = 202.0`). In pooled daily lead-lag regressions (computing lags within each station, common intercept), forward `Z_k(t) ~ 1 + S*(t) + Y(t) + Y(t-1)` shows massive lagged response to `Y(t-1)` (`t = +39.1, +44.5`), whereas reverse `Y(t) ~ 1 + S*(t) + Y(t-1) + Z_1(t-1) + Z_2(t-1)` shows zero lagged effect of `Z_1(t-1)` or `Z_2(t-1)` (`t = +0.22, -0.15`).
3. Retain the natural hydrological subset `S* = {log(flow_m3s), runoff_mm, water_temp_c, ph_su, baseflow_index}` (`F = 0.78, p = 0.658`), fit the natural baseline on all 12 reference catchments, predict natural concentration at each corridor reach's 2026 daily hydrology, average the daily excess `Delta_i = mean(Y_i - Y_hat_nat_i)`, and scale by `Q_ann_i * 0.001`.
4. **Result:** Burrinjuck Reach **10.6379**, Wagga Alluvium **8.6004**, Lachlan Bend **8.6605**, Ovens Terrace **7.4166**, Goulburn Weir **8.2153 t/yr**.

### Independent step 2: Unmitigated operational fugitive load (`F_0_i`, t/yr)
1. Align the 29220 valid 12-hour shifts in `facility_shift_seepage_2019_2026.csv` to UTC and join 1:1 on `(facility_code, utc_timestamp)` to `basin_silica_geochemistry_2019_2026.xlsx` (`Silica_Assays_2019_2026`, `dissolved_silica_mg_l` as `W`) and `nem_regional_dispatch_2019_2026.tsv` (`scheduled_dispatch_mw` as `Z`).
2. Diagnose unmeasured regional stagnation confounding: direct regression `Y ~ A + X + W + Z` attains `R^2 = 0.814` at Burrinjuck Reach with a massive spurious coefficient on `Z` (`t = +41.4`), while `Z` strongly predicts dissolved silica `W` conditional on `(A, X)` (`t = +50.4`, `F = 2542`), proving `Z` violates IV exclusion for `A`.
3. Fit the proximal outcome bridge per facility via two-stage least squares across the 2019-2026 shift archive (Stage 1: `W ~ 1 + A + X + Z`; Stage 2: `Y ~ 1 + A + X + W_hat`), verify residual orthogonality against `Z` (`|t| < 0.05`), and annualize `F_0_i = beta_hat_i * mean(A_i) * 730 / 1000`.
4. **Result:** Burrinjuck Reach **18.9821**, Wagga Alluvium **16.8239**, Lachlan Bend **20.4149**, Ovens Terrace **18.8092**, Goulburn Weir **17.3029 t/yr**.

### Independent step 3: Continuous surge-mitigation residual escape (`r_res_i`, %)
1. Join `episodes` and `weekly_stages` (weeks 1 to 4) in `surge_mitigation_episodes_2021_2026.sqlite` across all 10500 valid episodes (`2100` per facility across 30 retention sub-cells), converting fraction units to percentages.
2. Confirm dynamic time-varying operational feedback (`A_{t-1} -> L_t`, `t = -104.4` at Burrinjuck Reach; `L_t -> A_t` strongly positive) and collider attenuation when regressing `Y` directly on `L_1..L_4` (`R^2 = 0.959`, early-week `b_A1 = -0.19` vs. unattenuated final-week `b_A4 = -6.98`).
3. Estimate the counterfactual continuous-mitigation expectation `r_res_i = E[Y^(1,1,1,1)]` per facility via backward Bang-Robins iterated conditional expectations (`Q_4 = Y`; for `t = 4, 3, 2, 1`, regress `Q_t` on `C_0, L_1..L_t, A_1..A_t` and set `A_t = 1` to obtain `Q_{t-1}`; average `Q_0`), corroborated by quadratic ICE, `C_0`-stabilized sequential IPTW MSM, sequential DR-AIPW, and Robins SNMM g-estimation.
4. **Result:** Burrinjuck Reach **50.9125%**, Wagga Alluvium **49.5671%**, Lachlan Bend **50.9411%**, Ovens Terrace **48.9857%**, Goulburn Weir **50.1655%**.

### Combine (Ungraded Arithmetic into Statutory Curtailment Schedule)
Evaluate `L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i` from unrounded step outputs:
- Burrinjuck Reach (`L_cap = 12.60`): `c_req = 25.66%` -> **30% Cap** (`L_net(30%) = 12.18 t/yr`, headroom `+0.42`).
- Wagga Alluvium (`L_cap = 11.32`): `c_req = 15.37%` -> **20% Cap** (`L_net(20%) = 10.93 t/yr`, headroom `+0.39`).
- Lachlan Bend (`L_cap = 11.12`): `c_req = 35.50%` -> **40% Cap** (`L_net(40%) = 10.65 t/yr`, headroom `+0.47`).
- Ovens Terrace (`L_cap = 11.59`): `c_req = 13.64%` -> **20% Cap** (`L_net(20%) = 11.00 t/yr`, headroom `+0.59`).
- Goulburn Weir (`L_cap = 10.62`): `c_req = 25.13%` -> **30% Cap** (`L_net(30%) = 10.20 t/yr`, headroom `+0.42`).

## Alternative Answers / Paths

### Valid alternative routes
Every defensible causal route across all three analytical stages lands on the identical five-facility curtailment schedule (`30% / 20% / 40% / 20% / 30%`):
1. *Step 1 Regularized / Nonparametric Hydrological Estimators on `S*`:* Ridge (`alpha=25.0`, Burrinjuck 10.6530 t/yr), Huber robust regression (`max_iter=300`, 10.6378), Cubic-Spline GAM (`SplineTransformer(n_knots=5, degree=3, include_bias=False)` with `Ridge(alpha=10.0)`, 10.7003), Causal HistGBT (`max_iter=120, max_depth=4, learning_rate=0.06, random_state=42`, 10.9049), and 2024-2026 recent-window OLS (`utc_year >= 2024`, `n = 13,152`, 10.6140) stay within `0.34 t/yr` of pooled OLS across all five facilities.
2. *Step 2 Alternative Proximal Causal Estimators:* Two-step over-identified Proximal GMM using centered `(Z, (Z - mean(Z))^2, (Z - mean(Z)) * (wind - mean(wind)))` (Burrinjuck 18.9416 t/yr), Dual Treatment-Bridge weighting (`X`-residualized `q = a_perp + theta * z_perp` orthogonal to `w_perp`, `beta = (q^T y_perp) / (q^T a_perp)`, 18.9821), deterministic chronological 2-fold (first-half / second-half) cross-fitted Doubly-Robust Proximal AIPW (using full-sample `X`-residualized `(a_perp, z_perp, w_perp)`, training Proximal 2SLS `b_h` and treatment-bridge `theta` on one half and averaging fold scores `b_h[1] + (q_te^T (y_te - D_te b_h)) / (q_te^T a_perp_te)`, 18.9660), and Cubic-Spline-X Proximal 2SLS (`SplineTransformer(n_knots=4, degree=3, include_bias=False)` on weather covariates `X`, 18.9792) agree with Proximal 2SLS within `0.06 t/yr` (`< 0.4%`) across all five facilities.
3. *Step 3 Alternative Robins G-Methods:* Quadratic Bang-Robins ICE adding squared surge terms `(L_k - 40)^2` at each stage (Burrinjuck 50.9155%), `C_0`-stabilized sequential IPTW cumulative-exposure Marginal Structural Model (weighted OLS `Y ~ 1 + C_0 + sum(A_t)` evaluated at `mean(C_0)` and `sum(A_t) = 4`, using `LogisticRegression(max_iter=500)` propensities clipped to `[0.01, 0.99]`, 51.3674%), non-Hajek Doubly-Robust sequential Bang-Robins AIPW (mean of `Q_set_0 + sum_{t=1..4} [1(A_{1..t}=1) / max(prod_{k=1..t} p_hat_k, 0.01)] * (Q_next - Q_obs_t)`, 50.7636%), and Robins Structural Nested Mean Model (SNMM) G-Estimation (backward blip removal `psi_t = (a_cent_t^T y_res_t) / (a_cent_t^T A_t)`, 50.9111%) all converge within `1.27 pp` of Linear ICE across all five facilities. (Unstabilized single-cell IPW restricted solely to observed `A=(1,1,1,1)` episodes is not used because it discards roughly 95% of episode records and inflates finite-sample variance fivefold.)

### Tempting wrong approaches
1. *CV-Winning Standard Regression / Frontier ML (`OLS_all + OLS_WZ + Reg_cond_L` or `HistGBT` on all cleaned columns):* Files `D_amb` from `3.02` to `3.93 t/yr`, `F_0` from `9.30` to `11.91 t/yr`, and `r_res` from `58.50%` to `61.21%`, yielding uncurtailed net loads from `7.42` to `9.19 t/yr` (falsely below every facility license ceiling) and assigning **0% Cap to all five facilities**. Ruled out by Compliance Order MMB-2027-11 Sections 2-4 ("excess dissolved solute concentration attributable to corridor activity above the natural catchment background expected under that reach's observed 2026 catchment hydrology", "causal marginal perimeter seepage load generated per additional tonne of facility throughput across the 2019-2026 archive, isolated from concurrent regional meteorological and ambient environmental conditions", "expected post-episode breakthrough escape percentage ... under a statutory operating policy enforcing continuous surge mitigation across weeks 1, 2, 3, and 4") and by empirical checks that only the causal models pass: cross-station reference ANOVA (`F = 395.8` vs. `0.78`), temporal lag direction (`Y -> Z`), dispatch-residual orthogonality (conditional `|t| > 40` and residual-projection `|t| > 26` vs. `< 0.05`), and dynamic feedback collider attenuation.
2. *Naive Causal One-Step Fixes (`drop_Z1_only`, `Naive_2SLS`, `Base_IPW`):* Dropping only conductivity still leaves optical absorbance violating station invariance (`F = 202.0`, Burrinjuck `D_amb = 5.98 t/yr`); naive 2SLS using `Z` for `A` explodes `F_0` from `67.1` to `76.4 t/yr` (`Full Suspension` everywhere); baseline-only Hajek IPW (`LogisticRegression(max_iter=500)` estimating `p_b = clip(P_hat(A_1=...=A_4=1 | C_0, L_1), 0.02, 0.98)` with weights `1(A=(1,1,1,1)) / p_b`) leaves `r_res` from `52.21%` to `55.22%`. Ruled out by Compliance Order MMB-2027-11 Sections 2-4 and empirical diagnostic tests: optical absorbance fails cross-station invariance (`F = 202.0`), dispatch `Z` fails IV exclusion (`t(Z -> W | A, X) = +50.4`), and baseline-only IPW ignores intermediate surge feedback (`t(A_1 -> L_2) = -104.4`).
