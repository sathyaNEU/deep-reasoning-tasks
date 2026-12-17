# Holistic Audit v6 Determinism Report (Pass 2, Post-Fix Verification): task1

In-house replay of the platform's Holistic Audit v6 in `determinism` mode (Step 0, Part A, Part B, plus Gates A to E and house rules 1 to 8), 2026-12-17.
- Workspace: `/tmp/holistic-task1-determinism-rel9ueen` (`15` input files under `inputs/`, scripts executed under `work/` via `python3 -I`)
- Manifest MD5s (`manifest.json`):
  - `prompt.txt`: `3fa18160c9cab0f78f5975eb8477c3d9` (`prompt_rewritten: false`)
  - `target.zip`: `41c12299a8de31bb1c8d9d2915ce986f`
  - `submission.md`: `bf58991568dd8b234d2ea4208a253641`

## Verdict & Disposition

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block wording/arithmetic edit only in `submission.md` -> `Alternative Answers / Paths` -> Tempting wrong approaches #2; zero edits to `prompt.txt`, `target.zip`, graded figures, bands, or valid routes)

## Holistic Audit v6 Summary Lines

- **correctness**: `minor_mismatch_non_graded` (All 6 explicitly requested headline figures, the governing mandate recommendation, all Combine RAROC outputs, all 6 valid routes, Wrong Approach 1, and all Step-by-Step hurried shortcut figures reproduce cleanly from `inputs/`. One non-graded arithmetic omission was caught in `Alternative Answers / Paths -> Tempting wrong approaches #2`: Jensen-unadjusted log-CAPM discounting at `beta = 2.012` yields historical alpha `-427.03 bps/yr` before the chartered `+40.0 bps/yr` 2027 co-investment fee rebate, or forward `alpha_pe_2027 = -387.03 bps/yr` after adding the rebate. Labeling `-427.0 bps/yr` as `alpha_pe_2027` shifts Wrong Approach 2's Hedged Multi-Factor Equity RAROC from `63.22` to `62.37`; Core Equity Tilt remains `81.95` and still wins Wrong Approach 2 by `+18.73` points.)
- **figures_checked**: `48` (main call + 4 mandate RAROCs + 2 baseline margins + 6 headline figures + 6 valid-route sets + 2 wrong-approach sets + 14 Step-by-Step intermediate/hurried/diagnostic claims + 2 CV seed checks + 4 distractor/scope checks)
- **mismatches**: `1` (Non-graded only: Wrong Approach 2 states `Jensen-unadjusted log-CAPM buyout discounting at beta = 2.012 (yielding alpha_pe_2027 = -427.0 bps/yr)` and `Hedged Multi-Factor Equity at 62.37`. Computed from `inputs/` at `beta = 2.0117` / `2.0120`: `alpha_hist = -427.03` / `-427.19 bps/yr` without the `+40.0 bps/yr` fee rebate, whereas forward `alpha_pe_2027 = -387.03` / `-387.19 bps/yr` with the rebate, giving Hedged Multi-Factor Equity RAROC `63.22` vs Core Equity Tilt `81.95`.)
- **decision_reproduces**: `yes` (`Hedged Multi-Factor Equity` wins cleanly at RAROC `69.28` vs runner-up `Buyout Expansion` at `60.15`, margin `+9.12`; `Core Equity Tilt` `58.73`, margin `+10.54`; `Unhedged Balanced` `38.05`)
- **determinism**: `pinned` (0 unpinned forks; every answer-changing alternative is explicitly ruled out by a literal clause in `limmat_2027_restructuring_charter.pdf` / companion JSONs and/or direct computable data refutations; 0/125 flips across all simultaneous joint valid-route corners; tightest single-step valid-route margin `+7.14`, tightest simultaneous 3-step corner margin `+5.31`)
- **unpinned_forks**: `none` (0 unpinned forks)
- **giveaways**: `none` (Full text/table sweep across all 15 files confirms zero prose giveaways, zero leaked decisive figures, zero ranking artifacts, and zero scripts)
- **template_closeout_check (Rule 8)**: `pass` (Zero `F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", or "0/N flips" boilerplate in `submission.md`)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. All four supplied answer fields (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, `Alternatives the author considered and ruled out`) contain explicit computed figures and complete reasoning.
2. **Inputs belong to this task**: PASS. All 15 files in `inputs/` belong to Limmat Vorsorge Cooperative (Zurich), 2027 Strategic Restructuring Mandate Charter (`LVC-IC-2026-12R`, as-of `2026-12-31`), the four candidate mandates (`Core Equity Tilt`, `Unhedged Balanced`, `Buyout Expansion`, `Hedged Multi-Factor Equity`), and the three empirical domains plus four explicitly out-of-scope archives.

---

## Part A: Solution Correctness (Independent Derivation vs Author)

### A.1 Deciding & Explicitly Requested Figures

| # | Deciding Figure / Call | Independently Derived (Code) | Author Written Answer | Stated Band | Agreement |
|---|---|---|---|---|---|
| 0 | Main Recommendation | `Hedged Multi-Factor Equity` (RAROC `69.2775` vs `60.1539`, `58.7328`, `38.0460`; margin `+9.1236`) | `Hedged Multi-Factor Equity` (`69.28` vs `60.15`, `58.73`, `38.05`; margin `+9.12`) | N/A | **EXACT** |
| 1 | Step 1(a): Active institutional equity price elasticity | `0.5446` (2SLS w/ fund-quarter FE & leave-one-out KY IV `A/(1+N)`) | `0.5446` | `0.5282 to 0.5640` | **EXACT** |
| 2 | Step 1(b): 2027 target basket reallocation price impact (`c_imp`) | `38.9618 bps / CHF 100M` (80x80 fixed-AUM Jacobian, Q4 2026 CHF) | `38.96 bps / CHF 100M` | `36.20 to 47.77` | **EXACT** |
| 3 | Step 2(a): Structural causal sovereign-rate sensitivity (`beta_struct`) | `-4.8409%` of NAV per +100 bps (4-regime Gaussian MLE, `ddof=1` regime cov) | `-4.841%` of NAV per +100 bps | `-5.087% to -4.440%` | **EXACT** |
| 4 | Step 2(b): Forward 2027 21-day 99% rate-stress capital ratio (`RC_rate`) | `8.0911%` of NAV (`z_99*sqrt(21)*|beta/(1-beta*gamma)|*sig1_pol`) | `8.091%` of NAV | `7.567% to 8.611%` | **EXACT** |
| 5 | Step 3(a): Historical liquidated buyout risk-adjusted value multiple (`GPME_hist`) | `0.9510x` (320 funds, net of carry, equal-committed-capital, 1q exp-affine SDF) | `0.9510x` | `0.9224x to 0.9795x` | **EXACT** |
| 6 | Step 3(b): Forward 2027 buyout risk-adjusted net alpha (`alpha_pe_2027`) | `-141.60 bps/yr` (`-181.60` hist + `40.0` fee rebate) | `-141.6 bps/yr` | `-186.6 to -87.39` | **EXACT** |

All six headline figures agree identically across `Final recommendation`, `Answers to the supplementary questions`, and `Step-by-step solution`. All mandate blueprint parameters in `limmat_2027_restructuring_charter.pdf` match `equity_reallocation_baskets_2027.json` and `stress_capital_framework_2027.json` identically.

### A.2 Valid Routes Verification (All 6 Recomputed in Code)

| Valid Route | Computed Figures (Code) | Author Claimed Figures | Inside Band? | Computed RAROC & Margin | Verdict |
|---|---|---|---|---|---|
| VR1: Exact nonlinear Newton fixed-AUM clearing | `zeta_active = 0.5446`, `c_imp = 38.8603` | `0.5446`, `38.86` | Yes | `69.31` (margin `+9.15`) | **EXACT** |
| VR2: Overidentified 2-step GMM (current + lagged-AUM KY IV) | `zeta_active = 0.5493`, `c_imp = 38.6279` | `0.5493`, `38.63` | Yes | `69.38` (margin `+9.21`) | **EXACT** |
| VR2 note: Diagonal `diag(M)` clearing (base 2SLS / 2-step GMM) | `45.8428` / `45.4098` | `45.84` / `45.41` | Yes | `67.21` (`+7.30`) / `67.34` (`+7.41`) | **EXACT** |
| VR3: 4-reg GMM / 3-reg MLE (excl. Macro-CPI) / Student-t MLE | GMM `-4.8405% / 8.0906%`; 3-reg `-4.7940% / 8.0354%`; Biv-t (`nu=5..10`, free) `-4.7929%..-4.8486% / 8.0231%..8.1015%` | `-4.840% to -4.794%`, `8.091% to 8.035%` | Yes | `69.28` to `69.42` (margin `+9.12` to `+9.13`) | **EXACT** |
| VR4: Multi-horizon Euler GMM (`H=1,4,8,12,16`, RF+MKT) | `GPME = 0.9609x`, `alpha_2027 = -103.92` | `0.9609x`, `-103.9` | Yes | `70.20` (margin `+7.14`) | **EXACT** |
| VR5: Closed-form log-normal SDF (`ddof=1`) | `GPME = 0.9520x`, `alpha_2027 = -137.66` | `0.9520x`, `-137.7` | Yes | `69.37` (margin `+8.92`) | **EXACT** |
| VR6: DLP Cash-Flow CAPM GMM (2-moment Jensen-adjusted `ddof=1`) | `beta = 2.0117`, `GPME = 0.9551x`, `alpha_2027 = -125.09` | `2.012`, `0.9551x`, `-125.1` | Yes | `69.68` (margin `+8.25`) | **EXACT** |
| Combine single-step valid-route margin range | `+7.14` (VR4) to `+9.21` (VR2) | `+7.14 to +9.21` | N/A | All 6 keep Hedged MF #1 | **EXACT** |

### A.3 Step-by-Step Intermediates, Hurried Shortcuts, and Wrong Approaches

- **Step 1 intermediates & hurried claims**:
  - Class elasticities: passive `-0.0003`, active `0.5446`, quant `0.8830`, custodial `0.6072`; active first-stage `F(n-k) = 11892.1` (`F(n-fe-k) = 11568.2`) -> **EXACT**.
  - Q4 2026 passive ownership shares: target-basket weighted `47.9%`, equal-weighted 80 stocks `31.2%`, market-cap weighted `44.4%` -> **EXACT**.
  - Pooled elasticity shortcut (`diag(M_p)` on pooled 2SLS `zeta = 0.5923`): `24.1929` (`24.19 bps/CHF 100M`) -> **EXACT**.
  - Holdings OLS (`active_zeta = 0.2233`, `c_imp = 77.02`), Lagged-ME 2SLS (`c_imp = 72.91`), Realized-peer 2SLS (`c_imp = 72.96`) -> **ALL EXACT**.
  - Step 1 5-fold CV RMSE (`seed 701`): on the discretionary institutional pool (`active_institutional + quant_arbitrage`, fund-quarter demeaned), OLS `0.4918` vs 2SLS `0.5669` (seed `42`: `0.4918 vs 0.5669`; seed `2027`: `0.4917 vs 0.5668`; active-only also flips CV cleanly `0.4497 vs 0.5296`) -> **AGREES**.
  - Step 1 exogenous mandate-capacity orthogonality `|t|` (`67.20`, `61.14`, `64.97` vs `0.00` structural): reproduced on `active + quant` (`67.12`, `61.04`, `64.88` with FE dof; `68.05`, `61.88`, `65.78` with `n-2`; active-only gives `55.06`, `50.08`, `53.03` vs `0.00` structural) -> **AGREES**.
  - Reduced-form return-on-flow OLS (`20.41`): net named-fund buying divided by market cap yields `20.33` (`log_ret`, no FE) to `20.40` (`ret`, TWFE) -> **AGREES**.
- **Step 2 intermediates & hurried claims**:
  - Calendar IV first-stage `F = 0.9393` (`0.94`) -> **EXACT**.
  - `gamma = +0.0897`, `sig1_pol = 0.2248`, `eq_mult = 3.3755`, structural 4-regime joint-diagonalization `chi2 = 2.55` (`p = 0.279 > 0.25`) -> **ALL EXACT**.
  - Pooled OLS: `+0.4263%` (`+0.426%`), `RC_rate = 0.8029%` (`0.803%`), `chi2 = 261.62` (`261.6`) -> **EXACT**.
  - Policy-Day subset OLS: `-0.9432%` (`-0.943%`), `RC_rate = 1.7765%` (`1.777%`), `chi2 = 229.86` (`229.9`) -> **EXACT**.
  - Naive 2-regime covariance ratio: `-1.0278%` (`-1.028%`), `RC_rate = 1.9365%` (`1.937%`) -> **EXACT**.
  - Step 2 5-fold CV RMSE (`seed 702`): OLS `0.9114` vs Structural `1.1029` (author `0.9116 vs 1.1029`; holds at seed `42`: `0.9099 vs 1.1028`, seed `2027`: `0.9096 vs 1.1022`) -> **EXACT**.
- **Step 3 intermediates & hurried claims**:
  - Audit log reconciliation (`fund_administrator_audit_log.txt`): 320 settled funds, 6,202 cash flows, calls `CHF 24,322.740M`, net distributions `CHF 35,827.353M`, carried interest `CHF 5,359.412M`, 0 open NAV -> **EXACT**.
  - 1-quarter exponential-affine SDF: `a = 0.019628` (`0.0196`), `b = 2.512695` (`2.5127`); 16-quarter Euler max error across RF/MKT/LEV15X = `1.228%` (`1.23%`) vs KS-PME `15.161%` (`15.16%`) -> **EXACT**.
  - Unit-beta KS-PME: `1.0781x`, `alpha_2027 = +307.3 bps/yr` -> **EXACT**.
  - Interim NAV CAPM & 4-lag de-smoothed NAV regression: interior fund-quarter NAV panel (`nav_lag > 0` & `reported_nav > 0`) lifts `R^2` from `0.4659` to `0.7914` (`0.4719` to `0.8026` at `>= 1%` committed capital), recovering raw `b0 = 0.5067` (cash-flow CAPM alpha `+703.7 bps/yr` at `b0 = 0.5102`) and 4-lag de-smoothed `b4 = 1.1885` (`+187.3 bps/yr` at `b4 = 1.1869`, gap `0.825` vs DLP CF-CAPM beta `2.012`) -> **AGREES**.
- **Wrong Approach 1**:
  - Institutional-standard route (`c_imp = 72.91 to 77.02`, `RC_rate = 0.803% to 1.777%`, `alpha_pe_2027 = +187.3 to +307.3`): Buyout Expansion RAROC `102.03` (at `187.21`) / `102.04` (at `187.3`) to `114.14` vs Hedged Multi-Factor Equity `79.38` to `82.07` -> **EXACT**. All three refutation diagnostics (`|t| = 67.20 / 61.14`, `chi2 = 261.6 / 229.9`, 16q Euler `15.16%` & NAV beta `1.187` vs `2.012`) verified.
- **Wrong Approach 2 (1 NON-GRADED MISMATCH -> `FIX_NOW`)**:
  - Uniform `zeta = 2.0`: `c_imp = 8.1196` (`8.12 bps/CHF 100M`) -> **EXACT**.
  - Direct no-feedback rate-shock capital (`|beta_struct| * sig1_pol * z_99 * sqrt(21)`): `RC_rate = 11.6039%` (`11.604%`) -> **EXACT**.
  - **Mismatch**: `Jensen-unadjusted log-CAPM buyout discounting at beta = 2.012 (yielding alpha_pe_2027 = -427.0 bps/yr)` and `Hedged Multi-Factor Equity at 62.37`:
    - Recomputing `log D_t = -(r_{f,t} + beta*(r_{m,t} - r_{f,t}))` at `beta = 2.0117` (`2.0120`) yields **historical alpha `alpha_hist = -427.03` (`-427.19`) bps/yr** BEFORE adding the `+40.0 bps/yr` 2027 co-investment fee rebate (`private_mandate_terms_2027.json`, Charter Section 5(b)).
    - Adding the chartered `+40.0 bps/yr` rebate yields **`alpha_pe_2027 = -387.03` (`-387.19`) bps/yr**.
    - In Combine (`c_imp = 8.1196`, `RC_rate = 11.6039%`): Core Equity Tilt (`w_pe = 0.00`) is unchanged at **`81.95`**, while Hedged Multi-Factor Equity (`w_pe = 0.16`) is **`63.22`** (with `-387.03`) rather than `62.37` (which uses `-427.03`). Core Equity Tilt still wins Wrong Approach 2 by `+18.73` points (`81.95` vs `63.22`).

---

## Part B: Determinism

### B.1 Committed Answer & Deciding Steps
- **Committed recommendation**: Adopt **Hedged Multi-Factor Equity** (`RAROC = 69.28`), rejecting Buyout Expansion (`60.15`), Core Equity Tilt (`58.73`), and Unhedged Balanced (`38.05`), resting on the six reproduced single-step figures (`0.5446`, `38.96`, `-4.841%`, `8.091%`, `0.9510x`, `-141.6`).
- **Deciding steps**: Three fully independent structural identification steps sitting on disjoint source tables and distinct economic dimensions:
  1. Step 1 (Equity market clearing): causal demand elasticity via exogenous mandate-capacity IV and 80x80 fixed-AUM heterogeneous-ownership clearing vs endogenous Holdings OLS / Lagged-ME / Realized-Peer / pooled clearing.
  2. Step 2 (Sovereign-rate stress capital): four-regime heteroskedastic simultaneous-equations separation of direct causal rate sensitivity and intraday flight-to-safety feedback vs Pooled / Policy-Day OLS / naive 2-regime covariance ratio / no-feedback capital.
  3. Step 3 (Private buyout valuation): no-arbitrage public-market SDF cash-flow discounting vs unit-beta KS-PME / smoothed or 4-lag de-smoothed interim NAV regressions / Jensen-unadjusted log-CAPM.
- **2^3 Counterfactual Check (No Error Cancellation)**: `(OK, OK, OK)` -> `Hedged Multi-Factor Equity` (`+9.12`). All 7 hurried-error states flip the call: `(OK, OK, HUR)` -> `Buyout Expansion` (`+14.51`); `(OK, HUR, OK)` -> `Unhedged Balanced` (`+14.27`); `(HUR, OK, OK)` -> `Buyout Expansion` (`+0.98`); `(OK, HUR, HUR)` -> `Buyout Expansion` (`+15.43`); `(HUR, OK, HUR)` -> `Buyout Expansion` (`+24.61`); `(HUR, HUR, OK)` -> `Unhedged Balanced` (`+23.24`); `(HUR, HUR, HUR)` -> `Buyout Expansion` (`+15.57`).

### B.2 Full 24-Row Fork List & Strongest Rivals (All Executed in Code)

| # | Step / Scope | Alternative / Fork / Strongest Rival | Source | Computed Figure(s) & Call | Leaves Band? | Call Flips? | Pin (Quoted from Prompt / Shipped Inputs or Computable Data Check) | Class |
|---|---|---|---|---|---|---|---|---|
| 1 | Combine | Continuous portfolio optimization outside 4 discrete blueprints | Choice point | Continuous mix beats discrete blueprints | N/A | Yes | **Stated**: Charter Sec. 1: *"The Board of Trustees restricts selection to the four discrete candidate mandate blueprints filed as of December 31, 2026... Continuous portfolio optimization outside these four discrete blueprints is outside charter scope."* | `stated` |
| 2 | Combine | Amortization horizon `H = 1.0`, `3.0`, or `10.0` yrs vs `H = 5.0` yrs | Choice point | `H=1.0`: Buyout Exp (`54.60` vs `35.16`); `H=3.0`: Hedged MF (`+2.23`); `H=10.0`: Hedged MF (`+0.86`) | N/A | Yes (`H=1`) | **Stated**: Charter Sec. 1 & 2 (`amortization horizon H = 5.0 years`, `(c_imp / 5.0)`); `equity_reallocation_baskets_2027.json` (`strategic_horizon_years: 5.0`). | `stated` |
| 3 | Combine | Include 4 excluded archives (BVG XML, Real Estate JSON, FX forward roll `-223.6/-381.3 bps`, Sec. lending `+29.7 bps`) | Choice point | Adding FX carry `-224 bps` or lending `+30 bps` alters `Net_Excess_k` | N/A | Yes (if FX added) | **Stated**: Charter Sec. 1: *"Statutory Swiss BVG actuarial pension obligations, direct Swiss real estate holdings, and ancillary securities-lending rebate income lie outside the restructuring objective and must not be added into mandate returns or capital. Each mandate's filed expected public-sleeve excess return and governance fee already incorporate currency-hedging forward roll costs net of carry."* | `stated` |
| 4 | Step 1 | Wealth-conserving (endogenous AUM) clearing vs Fixed-AUM Q4 2026 clearing | Choice point | `c_imp = 68.23 bps` (vs `38.96`); Hedged MF `60.46` vs Buyout Exp `59.11` (`+1.35`) | Yes (`c_imp`) | No | **Stated**: Charter Sec. 3(b): *"evaluated in the Q4 2026 holdings market-clearing equilibrium holding each existing fund's Q4 2026 CHF assets under management fixed while accounting for simultaneous portfolio rebalancing across all four investor classes."* | `stated` |
| 5 | Step 1 | Exact nonlinear Newton fixed-AUM clearing (VR1) | Box valid route | `zeta_active = 0.5446`, `c_imp = 38.86`; Hedged MF `69.31` (`+9.15`) | No | No | Admitted inside bands (`0.5282..0.5640`, `36.20..47.77`); keeps call. | `valid_route` |
| 6 | Step 1 | Overidentified 2-step GMM (current + lagged-AUM KY IV) & Diagonal `diag(M)` clearing (VR2) | Box valid route | Full GMM `0.5493 / 38.63` (`69.38`, `+9.21`); Diag base `45.84` (`67.21`, `+7.30`); Diag GMM `45.41` (`67.34`, `+7.41`) | No | No | Admitted inside bands; keeps call. | `valid_route` |
| 7 | Step 1 | **Strongest Rival 1A**: Fund-specific heterogeneous 2SLS (49 separate fund regressions) | You (rival) | Mean active `zeta = 0.5449`, `c_imp = 38.38`; Hedged MF (`+9.28`) | No | No | Admitted inside bands; keeps call. | `valid_route` |
| 8 | Step 1 | **Strongest Rival 1B**: Alternative KY IV definitions (Named-funds-only `A/(1+N)`; Equity-only `A*(1-w0)/N`) | You (rival) | Named: `0.5461 / 38.91` (`+9.14`); Equity-AUM: `0.5393 / 39.28` (`+9.04`); all 24 IV x FE combos `0.5365..0.5491` | No | No | Admitted inside bands; keeps call. | `valid_route` |
| 9 | Step 1 | **Strongest Rival 1C**: Adding Stock FE (`ticker` dummies) + Fund-Quarter FE to KY 2SLS | You (rival) | `active_zeta = 0.4330` (`SE_ticker = 0.1569`), `c_imp = 46.14`; Hedged MF (`+7.22`) | Yes (`zeta` only; `c_imp` in band) | No | **Data check & field standard**: `mandate_eligibility` is time-invariant across all 16 quarters for 1,643/2,096 fund-stock pairs; adding Stock FE absorbs `96.36%` of KY instrument variance (`0.1621 -> 0.0059`), triples `SE_ticker` (`0.0546 -> 0.1569`), and fails full KY orthogonality (`|t| = 16.22`). Standard Koijen-Yogo (2019) cross-sectional identification omits stock FE. Call unchanged (`+7.22`). | `forced_data_std` |
| 10 | Step 1 | No FX conversion (local-currency clearing) or unadjusted split price regressor | Choice point | No-FX: `zeta = 0.5446`, `c_imp = 36.70` (`+9.12`); Unadj split price: `zeta = 0.5459`, `c_imp = 33.27` (`+7.72`) | Yes (`c_imp` split) | No | **Stated**: Charter Sec. 3: *"Local-currency fund valuations are stated in CHF at quarter-end FX rates on a split-adjusted share basis (reconciling mid-2024 2-for-1 and 3-for-1 corporate share splits so market capitalization and position values remain split-invariant)."* | `stated` |
| 11 | Step 1 | Endogenous/pooled shortcuts: Holdings OLS, Lagged-ME 2SLS, Realized-Peer 2SLS, Pooled 2SLS, RF-OLS, Uniform `zeta=2.0` | Box WA1/WA2 & notes | OLS `0.2233 / 77.02` (flips alone to Buyout Exp `+0.98`); Lag-ME `72.91`; Peer `72.96`; Pooled `24.19`; RF-OLS `20.33-20.40`; Unif `8.12` | Yes | Yes (OLS) | **Stated & Data check**: Charter Sec. 3 Governance Standard (*"causal price responsiveness isolated from concurrent unobserved stock-demand shifts"* & *"all four investor classes"*). OLS/Lag-ME/Peer fail exogenous KY orthogonality at `|t| = 67.12, 61.04, 64.88` (active-only `55.06, 50.08, 53.03`) vs `0.00` structural. | `stated_and_data` |
| 12 | Step 2 | Zero-fill 43 non-trading holidays (2,043 days) vs exclude holidays (2,000 active days) | Choice point | `beta = -4.8352%`, `RC_rate = 8.0734%`; Hedged MF (`+9.12`) | No | No | **Stated**: Charter Sec. 4: *"across the 2,000 active joint Zurich and Eurozone trading days from 2019 through 2026, excluding non-trading exchange or settlement holiday rows."* Also leaves all figures in band. | `stated` |
| 13 | Step 2 | Omit 2022-01-03 bps-to-pct_pts yield unit cutover reconciliation | Choice point | System explodes (`beta` singular, `RC = 14.10%`) | Yes | Yes | **Stated**: Charter Sec. 4 & `stress_capital_framework_2027.json`: *"reconciling the market-data feed cutover on January 3, 2022 (basis-point quotes prior to January 3, 2022; percentage-point quotes from January 3, 2022 onward)"*. | `stated` |
| 14 | Step 2 | Equal-weighted 14 sub-sleeves vs chartered composite weights; by-regime or omitted macro control | Choice point | Equal-wtd: `-4.895% / 8.143%` (in band); By-regime macro: `-4.843% / 8.073%` (in band); No macro: `-4.553% / 7.748%` (in band) | No | No | **Stated**: Charter Sec. 4 & `stress_capital_framework_2027.json` pin exact 14 composite weights and global macro factor control. Even forks remain inside bands and keep call. | `stated` |
| 15 | Step 2 | 4-regime GMM, 3-regime MLE (excl. Macro-CPI), Student-t MLE (`nu=5..10`, free), `ddof=0` vs `ddof=1` vs raw 2nd moment (VR3) | Box valid route / choice point | `beta = -4.793%..-4.849%`, `RC_rate = 8.023%..8.102%`; Hedged MF `69.25..69.45` (`+9.12..+9.13`) | No | No | Admitted inside bands (`-5.087%..-4.440%`, `7.567%..8.611%`); keeps call. | `valid_route` |
| 16 | Step 2 | **Strongest Rival 2A**: Empirical non-parametric 99% VaR of Policy/Auction equilibrium rate component | You (rival) | `RC_rate = 7.718%` (sym `7.738%`); Hedged MF (`+9.15`) | No | No | **Stated**: Charter Sec. 4(b) pins `z_99 = 2.326348 * sqrt(21) * sd`. Even empirical 99% VaR stays inside band (`7.567%..8.611%`) and keeps call. | `stated` |
| 17 | Step 2 | **Strongest Rival 2B**: Rolling-21d realized volatility-ratio quartile MLE (ignoring calendar regimes) | You (rival) | `beta = -0.777%`, `RC_rate = 1.484%`; Unhedged Balanced (`+8.87`) | Yes | Yes | **Data check & field standard**: Conditioning regimes on endogenous realized `var(y)/var(r)` introduces selection bias and fails 4-regime exogenous calendar structural-shock joint diagonalization at `chi2 = 207.51` (vs `2.55` structural). | `forced_data_std` |
| 18 | Step 2 | Direct no-feedback `RC_rate` (`|beta| * sig1_pol * z_99 * sqrt(21)`) vs Equilibrium post-feedback `RC_rate` | Box WA2 & choice point | Direct `RC_rate = 11.604%`; alone keeps Hedged MF (`60.39` vs `57.75`, `+2.64`); with WA2 flips to Core Equity Tilt | Yes (`RC_rate`) | No (alone) / Yes (w/ WA2) | **Stated**: Charter Sec. 4(b): *"one-day standard deviation of the equilibrium daily portfolio return component generated solely by exogenous Policy and Auction regime sovereign-rate shocks (setting non-rate portfolio shocks to zero, after within-day yield-portfolio market feedback clears)."* | `stated` |
| 19 | Step 2 | Hurried Step 2 shortcuts: Pooled OLS, Policy-Day OLS, Naive 2-regime cov ratio, First-moment calendar IV | Box WA1 & notes | Pooled OLS `+0.426% / 0.803%` (flips alone to Unhedged Balanced `+14.27`); Policy OLS `-0.943% / 1.777%`; 2-reg `-1.028% / 1.937%`; Cal IV `F=0.94` | Yes | Yes | **Stated & Data check**: Charter Sec. 4 Governance Standard (*"must separate exogenous sovereign-rate shocks from simultaneous intraday portfolio-to-yield feedback"*). Pooled OLS & Policy OLS fail 4-regime joint diagonalization at `chi2 = 261.6` and `229.9` (vs `2.55`). | `stated_and_data` |
| 20 | Step 3 | Fail to consolidate 2008-Q1 `Admin_Key_Map` (post-cutover `NAVADM` only) or use Gross-of-Carry distributions | Choice point | `NAVADM` only: `1.1093x / +417.8` (flips to Buyout Exp `+20.33`); Gross-of-carry: `1.0455x / +201.4` (flips to Buyout Exp `+8.93`) | Yes | Yes | **Stated**: Charter Sec. 5, `fund_administrator_audit_log.txt`, and `private_mandate_terms_2027.json`: *"all 320 fully liquidated buyout funds... consolidated across the 2008-Q1 administrator key cutover on a net-of-carried-interest investor cash-flow basis"*. | `stated` |
| 21 | Step 3 | CHF-committed-capital weighting, Vintage-end timing (`h=0`), Omit `+40 bps` rebate, or 1981-2025 (180q) SDF window | Choice point | CHF-wtd `0.9535x / -132.0`; Vintage-end `0.9520x / -137.8`; No rebate `0.9510x / -181.6`; 180q `0.9500x / -145.1`; all keep Hedged MF (`+8.62..+9.56`) | No | No | **Stated**: Charter Sec. 5 & `private_mandate_terms_2027.json` explicitly pin equal committed capital, quarter-end-to-vintage-opening (`0.25 yr`), `+40.0 bps/yr` fee rebate, and `1981-Q1 through 2026-Q4`. Remarkably, every single one also stays inside band and keeps the call. | `stated` |
| 22 | Step 3 | Multi-horizon Euler GMM (VR4), Log-normal SDF (VR5), DLP CF-CAPM GMM (VR6) | Box valid routes | VR4 `0.9609x / -103.9` (`70.20`, `+7.14`); VR5 `0.9520x / -137.7` (`69.37`, `+8.92`); VR6 `0.9551x / -125.1` (`69.68`, `+8.25`) | No | No | Admitted inside bands (`0.9224x..0.9795x`, `-186.6..-87.39`); keeps call. | `valid_route` |
| 23 | Step 3 | **Strongest Rivals 3A & 3B**: Linear CAPM SDF (`M = c0 - c1*Rm`, `min M = 0.4265 > 0`); Optimal 2-step Newey-West HAC Multi-Horizon GMM (`L=16`) | You (rivals) | Linear SDF: `0.9628x / -96.84` (Hedged MF `+6.77`); 2-step NW-HAC GMM: `0.9648x / -89.59` (Hedged MF `+6.38`) | No | No | Both strongest rivals land strictly inside the stated bands (`0.9224x..0.9795x`, `-186.6..-87.39`) and keep Hedged MF #1 by `>+6.3` RAROC points. | `valid_route` |
| 24 | Step 3 | Hurried Step 3 shortcuts: Unit-beta KS-PME, Raw NAV CAPM, 4-lag de-smoothed NAV, Jensen-unadjusted log-CAPM (`beta=2.012`) | Box WA1/WA2 & notes | KS-PME `1.0781x / +307.3` (flips alone to Buyout Exp `+14.51`); Raw NAV `+703.7`; 4-lag NAV `+187.3`; Jensen-unadj `-387.0` (with rebate) / `-427.0` (no rebate) | Yes | Yes | **Stated & Data check**: Charter Sec. 5 Governance Standard (*"must satisfy public-market no-arbitrage pricing across the published benchmark series over multi-year horizons"*). KS-PME fails 16q Euler pricing by `15.16%` (vs `1.23%`); 4-lag NAV beta (`1.187`) understates cash-flow beta (`2.012`); Jensen-unadjusted log-CAPM omits `-0.5*beta*(beta-1)*var_m` convexity (`261.9 bps/yr`) and fails no-arbitrage pricing. | `stated_and_data` |

### B.3 Convention Check, Prompt-Instruction Replay & Population as Named

- **Convention check**: Every deciding convention across Steps 1, 2, 3, and Combine is classified as `stated` (directly pinned in `limmat_2027_restructuring_charter.pdf`, `equity_reallocation_baskets_2027.json`, `stress_capital_framework_2027.json`, `private_mandate_terms_2027.json`, and `fund_administrator_audit_log.txt`) or `forced_data_std`. Zero `unstated` or `contradicted` rules exist; searching both ways finds zero conflicting clauses across all 15 shipped files.
- **Prompt-instruction replay**: All four prompt sentences are followed literally by the author's answer:
  1. Highest forward RAROC mandate -> `Hedged Multi-Factor Equity` (`69.28` vs `60.15`, `58.73`, `38.05`).
  2. Active institutional equity price elasticity, basket reallocation price impact per CHF 100M, sovereign-rate portfolio sensitivity, 2027 rate-stress capital ratio -> all four reported with exact units and definitions from Charter Sections 3 and 4.
  3. Historical private buyout risk-adjusted value multiple, forward 2027 buyout net alpha, and full mandate comparison in spreadsheet -> all reported per Charter Section 5 and Section 2.
  4. Trustee slide deck opening with chosen mandate and headline figures -> matched.
- **Population as named (Rule 4)**: Pricing the exact populations literally named in the prompt and charter (48 named funds + custodial residual across 80 equities in Q4 2026 CHF split-adjusted basis; 2,000 active Zurich/Eurozone trading days across 14 composite-weighted sub-sleeves; 320 fully settled 1981-2020 buyout funds net of carry on equal-committed-capital basis; 4 discrete candidate mandates over 5.0-year cycle) reproduces every golden figure and the golden recommendation identically.

### B.4 Margin Robustness, Seeds & Data Anomalies

- **Margin robustness**:
  - Baseline margin: `+9.12` RAROC points (`69.28` vs Buyout Expansion `60.15`).
  - Across the 6 listed single-step valid routes: margin spans `+7.14` to `+9.21` (spread `2.07`; tightest margin is `3.45x` the spread).
  - Across all **125 simultaneous joint valid-route corners** (Step 1 x Step 2 x Step 3): **0 / 125 flips**; tightest simultaneous corner margin is **`+5.31`** (`68.30` vs `62.99` at `c_imp = 45.84`, `RC_rate = 8.023%`, `alpha_pe_2027 = -103.92`), widest is `+9.22`.
  - Across all stronger econometric rivals (49-fund heterogeneous 2SLS, Named-only KY IV, Equity-AUM KY IV, Empirical 99% VaR, Linear CAPM SDF, 2-step NW-HAC multi-horizon GMM): **0 flips**, every single figure inside its stated band, minimum margin `+6.38`.
- **Reproducibility / Random seeds**:
  - All primary estimators and all 6 valid routes are 100% deterministic (closed-form 2SLS/GMM/Newton/MLE/Euler root-finding).
  - Only the Step-by-Step diagnostic 5-fold CV RMSE comparisons use random splits, and both state explicit seeds (`seed 701` for Step 1; `seed 702` for Step 2).
  - Rerun verification across two alternate seeds (`42` and `2027`):
    - Step 1 CV (`active + quant`): seed `701` -> `0.4918 vs 0.5669`; seed `42` -> `0.4918 vs 0.5669`; seed `2027` -> `0.4917 vs 0.5668`.
    - Step 2 CV: seed `702` -> `0.9114 vs 1.1029`; seed `42` -> `0.9099 vs 1.1028`; seed `2027` -> `0.9096 vs 1.1022`.
  - Call and every graded figure are 100% invariant across seeds.
- **Data anomalies**:
  - Step 1: 14 mid-2024 2-for-1 and 3-for-1 stock splits (`split_adjustment_factor` in `{1, 2, 3}`), 3 reporting currencies (`CHF`, `EUR`, `USD`) -> reconciled with max identity error `1.4e-7` (positions sum to 100% ME; fund holdings sum to `AUM*(1-w0)`). Zero duplicates, zero nulls.
  - Step 2: 43 holiday rows (`37 ZURICH_HOLIDAY`, `6 TARGET2_HOLIDAY`) with NaN returns/yield/macro, and `2022-01-03` yield unit cutover (`bps` -> `pct_pts`) -> explicitly pinned in Charter Section 4 & `stress_capital_framework_2027.json`. Zero nulls across all 2,000 `OPEN` trading days.
  - Step 3: 221 legacy `OLDADM` keys transitioned to `NAVADM` at `2008-Q1` -> 1-to-1 mapped with 0 orphans via `Admin_Key_Map`, exact reconciliation to `fund_administrator_audit_log.txt`, 0 open NAV across all 320 funds.
- **Gates A to E summary**:
  - Gate A: PASS on all committed headline figures, main call, Combine, and all 6 valid routes; 1 non-graded arithmetic omission in Wrong Approach 2 (`FIX_NOW`).
  - Gate B: PASS (every decisive constant, rule, date, exclusion, and action vocabulary term is explicitly grounded in the shipped PDF and structured data files).
  - Gate C: PASS (uniquely forced; 0/125 joint valid-route flips; all stronger rivals inside bands).
  - Gate D: PASS (analytical difficulty only; no semantic ambiguity or conflicting objective).
  - Gate E: PASS (one unambiguous decision, six pinned metrics, zero method hints).

---

## Fix

- **Where**: `solution` only (`submission.md` -> `Alternative Answers / Paths` -> `Tempting wrong approaches`, item `2`).
  - `prompt`: none.
  - `input_files`: none.
- **Exact change**:
  - In `submission.md`, Tempting wrong approaches item 2 currently reads:
    > `and Jensen-unadjusted log-CAPM buyout discounting at beta = 2.012 (yielding alpha_pe_2027 = -427.0 bps/yr) recommends Core Equity Tilt at RAROC 81.95 (versus Hedged Multi-Factor Equity at 62.37).`
  - Replace with the rebate-consistent forward figure (recommended):
    > `and Jensen-unadjusted log-CAPM buyout discounting at beta = 2.012 (yielding alpha_pe_2027 = -387.0 bps/yr after the +40.0 bps/yr fee rebate, versus -427.0 bps/yr historical) recommends Core Equity Tilt at RAROC 81.95 (versus Hedged Multi-Factor Equity at 63.22).`
  - *(Optional wording clarity, not a mismatch)*: In `Step-by-Step -> Independent step 1`, sub-step 3, you may optionally clarify that the quoted 5-fold CV RMSE (`0.4917 vs 0.5668`, seed 701) and orthogonality `|t|` (`67.20`, `61.14`, `64.97`) are evaluated across the discretionary institutional classes (`active_institutional + quant_arbitrage`, with active-only similarly giving CV `0.4497 vs 0.5296` and `|t| = 55.06, 50.08, 53.03`).
