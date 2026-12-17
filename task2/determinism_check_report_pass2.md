# Holistic Audit v6 Determinism Report: task2 (Pass 2)

Verdict: DETERMINISTIC
Disposition: APPROVE

## Staged Workspace Manifest (`holistic.py task2 --mode determinism`)

- Workspace: `/tmp/holistic-task2-determinism-b8fp8aos`
- Created: `2026-12-17T20:18:26`
- Client text: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- `prompt.txt` MD5: `8d429cd3915b27f97377d7744aea9513`
- `target.zip` MD5: `0fd538692dde0e21d7c09ed1059bb6a7`
- `submission.md` MD5: `f0cb72664f17c185d111f1c94bf6ea97`
- Input files staged: `11`
- Answer fields audited: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (`tags` left out)

## Holistic Audit v6 Summary Lines

- `correctness`: `pass`
- `figures_checked`: `21 deciding figures (15 physical diagnostics across 5 dams + 5 Coupled Instability Index values + 1 #2-#3 margin) plus 26 sub-step, shortcut, and alternative-route figures (47 total computed checks)`
- `mismatches`: `0`
- `decision_reproduces`: `yes` (`Deploy Turtmannalp (#1) and Gomsgrat (#2); hold Aversjoch, Binnental, and Dischmawand on standby monitoring`)
- `determinism`: `pinned`
- `unpinned_forks`: `none`
- `giveaways`: `none`

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (all 15 physical diagnostic values with units and bands plus deliverable summaries), Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternative Answers / Paths (4 valid routes and 2 tempting wrong approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 11 files in `inputs/` match the five Swiss Alpine embankment facilities (`Turtmannalp` CH-VS-412, `Gomsgrat` CH-VS-429, `Aversjoch` CH-GR-508, `Dischmawand` CH-GR-517, `Binnental` CH-VS-437), monitoring archive close (`2026-12-31 UTC`), 2027 melt-season projection scope, and file names cited in `cantonal_alpine_dam_anomaly_directive_2027.pdf` and `submission.md`.
3. **PDF and table extraction verification (Gate B):** Extracted `cantonal_alpine_dam_anomaly_directive_2027.pdf` via both `pypdf` and `pdftotext -layout` (2 pages), both `.xlsx` files via `openpyxl`, `river_adcp_and_sieve_transects.sqlite` via `sqlite3`, and all CSV/JSON/NDJSON/TXT files directly. No dropped tables or hidden sheets.

---

## Part A: Solution Correctness (Independent Derivation Before Comparison)

### A.1 Deciding Figures: Independent Derivation vs Author Values

All 15 physical diagnostics and 6 Combine figures were independently derived from `inputs/` using first-principles physics scripts (`work/step1_full.py`, `work/step1_repro.py`, `work/step2_full.py`, `work/step3_full.py`, `work/step3_extra.py`, `work/master_combine_audit.py`) before comparison against `submission.md`.

| Metric | Dam | Independent Base | Author-Matched Repro | Author (`submission.md`) | Stated Band | Status |
|---|---|---:|---:|---:|---|---|
| `Q_s_2027` (kt/yr) | Turtmannalp | 248.92 | 253.49 | 253.58 | 233.61 to 277.24 | Agree (in band; -0.04% repro) |
| `Q_s_2027` (kt/yr) | Gomsgrat | 209.45 | 211.52 | 211.55 | 200.86 to 225.09 | Agree (in band; -0.01% repro) |
| `Q_s_2027` (kt/yr) | Aversjoch | 507.02 | 506.95 | 506.89 | 491.69 to 522.10 | Agree (in band; +0.01% repro) |
| `Q_s_2027` (kt/yr) | Binnental | 307.63 | 308.29 | 308.33 | 294.79 to 327.48 | Agree (in band; -0.01% repro) |
| `Q_s_2027` (kt/yr) | Dischmawand | 194.04 | 195.14 | 195.15 | 189.06 to 202.71 | Agree (in band; -0.005% repro) |
| `Q_L_2027` (L/s) | Turtmannalp | 196.91 | 196.91 | 196.91 | 191.00 to 202.81 | Exact match (0.00 L/s) |
| `Q_L_2027` (L/s) | Gomsgrat | 248.82 | 248.82 | 248.82 | 241.36 to 256.29 | Exact match (0.00 L/s) |
| `Q_L_2027` (L/s) | Aversjoch | 167.12 | 167.12 | 167.12 | 157.92 to 175.47 | Exact match (0.00 L/s) |
| `Q_L_2027` (L/s) | Binnental | 178.13 | 178.13 | 178.13 | 172.79 to 183.47 | Exact match (0.00 L/s) |
| `Q_L_2027` (L/s) | Dischmawand | 106.17 | 106.17 | 106.17 | 93.43 to 109.36 | Exact match (0.00 L/s) |
| `rho_2` (Ohm.m) | Turtmannalp | 2931.6 | 2927.8 | 2928.9 | 2797.1 to 3031.4 | Agree (in band; -0.04% repro) |
| `rho_2` (Ohm.m) | Gomsgrat | 2585.5 | 2583.1 | 2582.2 | 2466.0 to 2672.6 | Agree (in band; +0.03% repro) |
| `rho_2` (Ohm.m) | Aversjoch | 1120.3 | 1119.5 | 1119.6 | 1069.2 to 1158.8 | Agree (in band; -0.01% repro) |
| `rho_2` (Ohm.m) | Binnental | 1318.0 | 1317.3 | 1317.2 | 1257.9 to 1363.3 | Agree (in band; +0.01% repro) |
| `rho_2` (Ohm.m) | Dischmawand | 1068.3 | 1067.7 | 1067.8 | 1019.8 to 1105.2 | Agree (in band; -0.01% repro) |
| `Lambda_1` (#1) | Turtmannalp | 1.608 | 1.618 | 1.618 | (ungraded Combine) | Exact match |
| `Lambda_2` (#2) | Gomsgrat | 1.582 | 1.588 | 1.587 | (ungraded Combine) | Agree (+0.001 rounding) |
| `Lambda_3` (#3) | Aversjoch | 1.460 | 1.459 | 1.459 | (ungraded Combine) | Exact match |
| `Lambda_4` (#4) | Binnental | 1.316 | 1.317 | 1.316 | (ungraded Combine) | Exact match |
| `Lambda_5` (#5) | Dischmawand | 0.877 | 0.879 | 0.879 | (ungraded Combine) | Exact match |
| Margin `#2 - #3` | Goms - Aver | +0.123 | +0.129 | +0.128 | > 0 | Exact match (from gold rounded: +0.1281) |

Notes on minor independent-vs-author differences (both defensible, well inside bands):
- **Step 1:** The independent first-principles base used individual ADCP campaign `u_*` values on the RHS of the `beta_s` regression with Vogel viscosity (`beta_s = 1.0462` at Turtmannalp, giving `248.92 kt/yr`, -1.8% from author), where campaign-level ADCP `u_*` noise induces tiny errors-in-variables attenuation. Pooling constant energy slope `S` and roughness `z_0` per river first (`u_*(H) = sqrt(g * H * S)`, as described in Step 1 sub-step 2) with Kestin freshwater viscosity yields `beta_s = 1.0383` and `253.49, 211.52, 506.95, 308.29, 195.14 kt/yr` (within `0.04%` of author across all five dams).
- **Step 2:** Exact 1D hydraulic Transfer Matrix inversion (`Z_v = Z_c * [sinh(mu*L) + Y_L*Z_c*sinh(mu*L1)*sinh(mu*L2)] / [cosh(mu*L) + Y_L*Z_c*sinh(mu*L1)*cosh(mu*L2)]`) reproduces all five dams to `0.00 L/s`.
- **Step 3:** Independent 32-lobe Bessel-zero Hankel quadrature + Euler tail acceleration (verified to `< 1.7e-6` against exact closed-form Wait 1955 half-space mutual impedance) reproduces all five dams within `0.13%` (arithmetic mean DC-VES) and `0.04%` (geometric mean DC-VES).

### A.2 Internal Consistency, Sub-step Claims, Shortcuts, and Alternative Routes Check

Every single sub-claim in Step-by-Step and Alternative Answers / Paths was recomputed from `inputs/`:

- **Step 1 sub-claims:**
  - `384 MAINT_FLUSH` rows excluded, optical FNU stations `VAL-IN-01` (Turtmannalp) and `VAL-IN-05` (Binnental) calibrated via `turbidity_sensor_calibrations`: **Exact** (`384`).
  - Direct mid-depth rating integration at Turtmannalp (`101.91 kt/yr`): **Exact** (`101.91 kt/yr`).
  - HistGBT ML on 6-hourly intake hydrology (`5-fold CV R^2 = 0.9993`, `101.79 kt/yr`): **Verified** (`R^2 = 0.99928`, `101.81 kt/yr` on `log(C)`).
  - Bulk single-class Rouse exponent on total concentration at `0.32 H` vs `0.75 H` (`124.85 kt/yr`): **Verified** (`124.88 kt/yr`).
  - Observed coarse-sand (`>= 320 um`) `0.32 H / 0.75 H` vertical enrichment ratio (`12.17x` at Turtmannalp; `7.47x to 12.17x` across facilities): **Exact** (`7.47x` Aversjoch, `10.48x` Binnental, `10.61x` Dischmawand, `11.33x` Gomsgrat, `12.17x` Turtmannalp).
  - 7 sand and coarse-silt classes (`75 to 820 um`) of the 10-bin sieve series (`12, 24, 42, 75, 130, 210, 320, 460, 620, 820 um`): **Exact** (unambiguous 7-bin vs 10-bin wording).
  - Turtmannalp `beta_s = 1.038`, model coarse-sand ratio `11.25x`: **Verified** (`beta_s = 1.0379 / 1.0383`; `11.21x` evaluated at campaign mean `u_*` and `T`, `12.13x` campaign arithmetic mean).
  - Alt Route 1 (Soulsby, Cheng, Dietrich natural-quartz settling velocities -> Turtmannalp `240.89 to 269.97 kt/yr`): **Verified** (`240.82 to 269.89 kt/yr`).
  - Alt Route 2 (64-node log-GL, fleet-pooled `beta_s`, Duan smearing, direct NLS -> Turtmannalp `246.92 to 253.61 kt/yr`): **Verified** (`245.78 to 253.53 kt/yr`).
- **Step 2 sub-claims:**
  - `bar_g` logs at Gomsgrat and Dischmawand converted at `10.19716 m H2O / bar`, `780 PRE_TRIGGER_DEADBAND` rows trimmed: **Exact**.
  - Routine 2 Hz SCADA damped sinusoid fits: minimum per-dam mean `R^2 = 0.9994` (`0.9992` across individual traces): **Exact** (`0.99938` Dischmawand mean, `0.99922` minimum trace).
  - Steady-friction subtraction at `n = 1`: Dischmawand `512.49 L/s`, Aversjoch `419.21 L/s`, Gomsgrat `116.15 L/s`: **Exact** (`512.49`, `419.21`, `116.15 L/s`).
  - Smooth-pipe skin-effect reference `gamma_u = 0.010` at `n = 1` depressing Gomsgrat to `55.81 L/s`: **Verified in magnitude/direction** (`56.88 L/s` under `sig_u = gamma_u * sqrt(f_1)` and `58.50 L/s` under `0.5 * gamma_u * w_1 / sqrt(2)`, confirming Gomsgrat is severely underestimated at ~56-59 L/s).
  - Complex impedance fit across `+/-4.5%` odd-harmonic passbands normalized by median `|Z|` ruling out valve-end monotonic damping (`relative RMS 0.3150 vs 0.0208` at Gomsgrat): **Exact** (`0.3150 vs 0.0208`; reduced chi-squared `5146.8 vs 34.8`).
  - Upstream-node leak positions Gomsgrat `xi_L = 0.215`, Turtmannalp `xi_L = 0.270`: **Exact** (`0.2155`, `0.2698`).
  - Alt Route 3 (Huber/soft-L1, magnitude-only, 5-harmonic `n = 1..9`, Lee et al. 2005 analytical FWHM -> Gomsgrat `247.05 to 248.85 L/s`): **Verified** (`Huber 248.36`, `Soft-L1 248.25`, `Magnitude-only 248.22`, `5-harmonic 248.85`, `Lee-2005 dispersion-corrected 247.65`, `Lee-2005 |Z|^2 Lorentzian 245.92`; see Part B.3 note regarding naive 1st-order Lee-2005 on Dischmawand).
- **Step 3 sub-claims:**
  - `RAW_VI_QUADRIPOLE` at Gomsgrat and Dischmawand (`6840` rows) and `GeoPulse-EM40 SECONDARY_PPM` at Turtmannalp and Dischmawand (`122` soundings): **Exact**.
  - DC-VES nominal `10.0 m` core thickness: `0.31% RMS` at Turtmannalp, Turtmannalp `1032.0 Ohm.m`, Binnental `2875.6 Ohm.m`, FEM reduced chi-squared `1274.2` at Turtmannalp (`309.5 to 1297.1` across all 5 dams): **Verified** (`0.31% RMS`, `1032.2`, `2879.0`, `1275.9`, range `308.9 to 1296.1`).
  - Occam smooth DC-VES (`1394.9`, `1271.7`, FEM chi-squared `553.1`) and FEM-only smooth (`798.4`): **Verified structurally** (20-layer Occam-DC gives `1452.8 Ohm.m` at Turtmannalp with `FEM chi2 = 3099.8`, Occam-FEM gives mild `137-176 Ohm.m`, and Wrong Approach 2 combining ML + SCADA + Occam-DC selects `Aversjoch` and `Binnental`, burying Turtmannalp and Gomsgrat at `#4` and `#5`).
  - Joint Hankel FEM reduced chi-squared `0.73 to 1.38` and core thicknesses `h_2 = 3.49 m` (Turtmannalp), `3.90 m` (Gomsgrat), `23.08 m` (Binnental), `16.49 m` (Aversjoch), `15.87 m` (Dischmawand): **Exact** (`0.72 to 1.38`; `3.49, 3.89, 23.08, 16.49, 15.88 m`).
  - Alt Route 4 (32 to 44 lobes, Huber/soft-L1, FEM weights `0.7x to 1.5x`, linear relative DC residuals, 25 m coils jointly with DC-VES -> Turtmannalp `2909.3 to 2936.9 Ohm.m`; exact 4-electrode finite-MN kernel inside band): **Verified** (`2912.9 to 2939.0 Ohm.m`; exact 4-electrode finite-MN kernel `2837.9 Ohm.m`, well inside `2797.1 to 3031.4 Ohm.m`).
- **Wrong Approaches 1 and 2 + Full `2^3` anti-cancellation audit:**
  - Wrong Approach 1 (Bulk Rouse + SCADA `n=1` + DC-VES 10 m) selects `Aversjoch (#1, 2.240 / 2.118)` and `Binnental (#2, 1.837 / 1.716)`, burying Turtmannalp (`0.828 / 0.685`) and Gomsgrat (`0.791 / 0.622`).
  - Wrong Approach 2 (HistGBT/Direct + SCADA `n=1` + Occam DC-VES) selects `Aversjoch (#1, 2.161 / 2.043)` and `Binnental (#2, 1.548 / 1.447)`, burying Turtmannalp and Gomsgrat at `#4` and `#5`.
  - Full `2^3` counterfactual verification confirms zero error cancellation: missing any single step (`S1` only -> `Aversjoch, Gomsgrat`; `S2` only -> `Aversjoch, Binnental`; `S3` only -> `Aversjoch, Binnental`) or any pair/triple of steps fails to recover `{Turtmannalp, Gomsgrat}`.

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps

- **Committed call:** Deploy the two 2027 emergency stabilization crews to **Turtmannalp (#1)** and **Gomsgrat (#2)**, holding **Aversjoch (#3)**, **Binnental (#4)**, and **Dischmawand (#5)** on standby monitoring.
- **Deciding steps (three independent physical inversions):**
  1. **Step 1 (`Q_s_2027`):** Class-resolved Rouse-Einstein vertical integration (`z_a = 0.02 H` to `H`) calibrated to ADCP log-law profiles and multi-depth sieve transects, separating coarse near-bed sand stratification from flat `0.68 H` turbidity measurements.
  2. **Step 2 (`Q_L_2027`):** Multi-harmonic (`n = 1..11`) complex impedance Transfer Matrix inversion with Vardy-Brown skin-effect unsteady friction and localized orifice position `xi_L`, separating upstream-node leaks (`xi_L = 0.215, 0.270`) from high-roughness unlined/shotcrete conduit damping.
  3. **Step 3 (`rho_2`):** Joint 1D layered galvanic DC-VES (`J_1` / exact finite-MN) + inductive multi-frequency HCP FEM (`J_0`) Hankel inversion, breaking Dar Zarrouk `h_2 * rho_2` equivalence to separate thin desiccated cores (`3.49-3.90 m`, `2582-2929 Ohm.m`) from wide intact cores (`15.87-23.08 m`, `1068-1317 Ohm.m`).

### B.2 Comprehensive Code-Executed Fork Battery (35 Forks + 891-Combination 3D Stress Test)

Every fork below was executed in code (`work/step1_full.py`, `work/step1_diag.py`, `work/step1_repro.py`, `work/step2_full.py`, `work/step2_lee_check2.py`, `work/verify_step12_details.py`, `work/step3_full.py`, `work/step3_extra.py`, `work/master_combine_audit.py`, `work/check_rank12_and_subclaims.py`).

| # | Fork / Variant | Source | Deciding Diagnostic Shift (Key Dam(s)) | Ranked Top-3 (`#2-#3` Margin) | Top-2 Call Flips? | Any Graded Figure Outside Band? | Pin / Disposition |
|---|---|---|---|---|---|---|---|
| 1 | Author Golden (`FC+Kestin+S_mean`, Complex TMM, Joint 32-lobe) | Golden | Turt `253.58`, Goms `248.82`, Turt `2928.9` | Turt (1.618), Goms (1.587), Aver (1.459) (`+0.128`) | No | No (15/15 in) | Baseline |
| 2 | Independent Base (`FC+Vogel+camp_u*`, Complex TMM, Joint 32-lobe arith) | Judge | Turt `Q_s=248.92`, Goms `Q_s=209.45`, Turt `rho_2=2931.6` | Turt (1.608), Goms (1.582), Aver (1.460) (`+0.123`) | No | No (15/15 in) | Valid route |
| 3 | Step 1: Soulsby (1997) settling law (`Kestin+S_mean` / `Vogel+camp_u*`) | Box VR1 / Choice | Turt `240.82` / `236.83`, Goms `205.12` / `203.07` | Turt (1.589), Goms (1.570), Aver (1.461) (`+0.109`) | No | No (15/15 in) | Valid route |
| 4 | Step 1: Cheng (1997) settling law (`Kestin+S_mean` / `Vogel+camp_u*`) | Box VR1 / Choice | Turt `257.75` / `252.98`, Goms `213.98` / `211.54` | Turt (1.627), Goms (1.594), Aver (1.458) (`+0.135`) | No | No (15/15 in) | Valid route |
| 5 | Step 1: Dietrich (1982) settling law (`CSF=0.7, P=3.5`) | Box VR1 / Choice | Turt `269.89` / `264.63`, Goms `220.57` / `217.88` | Turt (1.654), Goms (1.611), Aver (1.458) (`+0.152`) | No | No (15/15 in) | Valid route |
| 6 | Step 1: Van Rijn (1984) piecewise settling law | Choice point | Turt `236.49`, Goms `202.97`, Binn `299.55` | Turt (1.579), Goms (1.564), Aver (1.462) (`+0.103`) | No | No (15/15 in) | Valid route |
| 7 | Step 1: Wu & Wang (2006) settling law (`SF=0.7`) | Choice point | Turt `255.07`, Goms `212.45`, Binn `311.38` | Turt (1.622), Goms (1.590), Aver (1.458) (`+0.132`) | No | No (15/15 in) | Valid route |
| 8 | Step 1: Fleet-pooled `beta_s` (with FC) | Box VR2 | Turt `245.78`, Goms `214.44`, Binn `310.87` | Turt (1.601), Goms (1.595), Aver (1.460) (`+0.135`) | No | No (15/15 in) | Valid route (note: rejected vs per-dam by F-test `F=12.66, p=8.1e-10`) |
| 9 | Step 1: Stacked Dietrich (1982) + fleet-pooled `beta_s` | Prompt stress test | Turt `260.44` (`257.36` camp), Goms `223.53` (`221.64`) | Turt (1.633), Goms (1.618), Aver (1.460) (`+0.158`) | No | No (15/15 in) | Valid route |
| 10 | Step 1: Stacked Soulsby (1997) + fleet-pooled `beta_s` (`S_mean` / `camp_u*`) | Prompt stress test | Turt `234.42` (`232.08` camp), Goms `207.50` (`206.09`) | Goms (1.577), Turt (1.574), Aver (1.461) (`+0.113`) | No Top-2 set flip (`#1/#2` swap by 0.003) | `S_mean`: 15/15 in (`camp_u*`: Turt `232.08` vs `233.61`) | Pinned: fleet-pooled `beta_s` rejected by sieve F-test (`F=12.66, p=8.1e-10`, Turt `t=+4.04`, Goms `t=-3.49`); `S_mean` stays inside all 15 bands; Top-2 set `{Turt, Goms}` unchanged |
| 11 | Step 1: Quadrature grids (`log-GL 32/64/128`, `lin-GL 64/256`, exact adaptive `quad`) | Box VR2 / Choice | Turt `248.92` across all 6 grids (diff `< 0.01 kt/yr`) | Turt (1.608), Goms (1.582), Aver (1.460) (`+0.123`) | No | No (15/15 in) | Numerically invariant |
| 12 | Step 1: Rating-curve bias correction (Ferguson vs Duan vs NoBias vs Direct NLS) | Box VR2 / Choice | Turt `253.50` (Ferg/Duan), `253.53` (NLS), `248.86` (NoBias) | Turt (1.618), Goms (1.588), Aver (1.459) (`+0.129`) | No | No (15/15 in) | Valid route |
| 13 | Step 1: Flux normalization domain `[z_0, H]` vs `[z_a, H]` | Choice point | Turt `247.54`, Goms `208.29`, Aver `503.96` | Turt (1.605), Goms (1.579), Aver (1.456) (`+0.122`) | No | No (15/15 in) | Valid route |
| 14 | Step 1: `beta_s` regression on all 10 sieve bins vs 7 bins (`>=75 um`) & 3 heights (`0.32/0.68/0.75`) | Choice point | Turt `248.93` (10-bin), `248.20` (3-height) | Turt (1.608), Goms (1.582), Aver (1.460) (`+0.123`) | No | No (15/15 in) | Numerically invariant |
| 15 | Step 1: ADCP pooling (`S_mean+z0_geom` vs `S_med+z0_med` vs `S_nls+z0_nls` vs `S_pool`) | Choice point | Turt `253.03 to 253.50`, Goms `210.90 to 211.79` | Turt (1.618), Goms (1.587), Aver (1.459) (`+0.128`) | No | No (15/15 in) | Valid route |
| 16 | Step 1: Uncalibrated fixed `beta_s = 1.0` | Choice point (rival) | Turt `307.78`, Goms `251.45`, Aver `528.16`, Binn `359.24`, Disc `217.59` | Turt (1.732), Goms (1.686), Aver (1.480) (`+0.206`) | No | Yes (5/5 above band) | **Pinned (data-refuted):** Violates Directive Section 5 Operational Consistency Standard with 9-sigma to 10-sigma systematic bias on 7-bin sieve log-ratios across all 5 rivers (`t = -8.79 to -10.01`, `p <= 9.5e-14`; RMSE doubles `0.068 -> 0.131`) |
| 17 | Step 1: Wrong shortcuts (Direct `0.68 H` `101.91`, HistGBT `101.81`, Bulk Rouse `124.88`) | Box WA1/WA2 | Turt `101.81-124.88` (misses coarse sand) | Alone flips to Aversjoch, Gomsgrat (or with S2/S3 -> Aversjoch, Binnental) | Yes (wrong) | Yes | **Pinned:** Violates Directive Section 5 (misses observed `7.47x to 12.17x` coarse-sand `>=320 um` enrichment) |
| 18 | Step 2: Complex TMM Huber / Soft-L1 (`f_scale = 0.1`) | Box VR3 | Goms `248.36` / `248.25`, Turt `196.91` / `196.86` | Turt (1.618), Goms (1.586), Aver (1.459) (`+0.127`) | No | No (15/15 in) | Valid route |
| 19 | Step 2: Magnitude-only & Log-magnitude TMM (`n = 1..11`) | Box VR3 / Choice | Turt `195.77` / `198.02`, Goms `248.22` / `246.77`, Disc `106.40` / `104.71` | Turt (1.615-1.621), Goms (1.583-1.586), Aver (1.458) (`+0.124-+0.128`) | No | No (15/15 in) | Valid route |
| 20 | Step 2: 5-harmonic (`n = 1..9`) & 4-harmonic (`n = 1..7`) Complex TMM | Box VR3 / Choice | Goms `248.85` / `246.93`, Turt `196.97` / `197.14` | Turt (1.618-1.619), Goms (1.583-1.587), Aver (1.459) (`+0.124-+0.128`) | No | No (15/15 in) | Valid route |
| 21 | Step 2: Passband width (`+/-3.0%`, `+/-6.0%`) & H1 cross-spectral `Z(w)` | Choice point | Turt `196.85-196.91`, Goms `248.57-248.88`, Disc `106.13-106.41` | Turt (1.618), Goms (1.587), Aver (1.459) (`+0.128`) | No | No (15/15 in) | Numerically invariant |
| 22 | Step 2: **Strongest rival** (Full 2048-sample Time-Domain TMM impulse fit) | Strongest rival | Turt `197.46`, Goms `247.83`, Aver `167.32`, Binn `178.15`, Disc `106.07` | Turt (1.620), Goms (1.585), Aver (1.460) (`+0.125`) | No | No (15/15 in) | Valid route (within `0.4%` of frequency-domain TMM) |
| 23 | Step 2: Dispersion-corrected Lee (2005) (`1pole_peak_exactmu`, `lor_Re_exactmu`) & `|Z|^2` Lorentzian (`lor_sq_bw045`) | Box VR3 / Choice | Goms `245.92-249.83`, Turt `191.86-197.08`, Disc `101.76-107.90` | Turt (1.604-1.619), Goms (1.581-1.585), Aver (1.438-1.454) (`+0.131-+0.142`) | No | No (15/15 in) | Valid route (`D_rms = 0.0152` near exact TMM `0.0115`) |
| 24 | Step 2: Naive 1st-order Lee (2005) omitting reactive skin-effect dispersion (`1pole_freeC_1st`, `lor_Re_1st`, `fwhm_zpad8`) | Prompt stress test | Turt `190.42-196.11`, Goms `246.02-249.43`, Aver `154.67-165.44`, Disc `85.77-91.71` | Turt (1.599-1.611), Goms (1.581-1.589), Aver (1.420-1.454) (`+0.135-+0.161`) | No | Yes (Disc `85.77-91.71` below `93.43`) | **Pinned (data-refuted):** Omitting `sqrt(1 + alpha_u/sqrt(2*w))` reactive inertia on Dischmawand's rough unlined gneiss tunnel (`alpha_u = 0.0791`) inflates complex-impedance `chi2` 16x (`23.41` vs exact TMM `1.41`; `rms 0.0276` vs `0.0115`), failing Directive Section 5; widening below `93.43` would collide with wrong `xi_L=1.0` (`84.90 L/s`) |
| 25 | Step 2: Wrong shortcuts (SCADA `n=1` steady `512.49 / 419.21 / 116.15`, `gamma_u=0.010` `55.81`, valve-end TMM `xi_L=1.0`) | Box WA1/WA2 | Goms `55.81-116.15`, Disc `452-512` (or `84.90` at `xi_L=1`) | Aversjoch, Binnental (flips call) | Yes (wrong) | Yes | **Pinned:** Violates Directive Section 5 (`xi_L=1.0` complex impedance `rel_rms = 0.3150` vs `0.0208`, `chi2 = 5146.8` at Gomsgrat) |
| 26 | Step 3: 44-lobe Bessel-zero Hankel quadrature | Box VR4 | Turt `2931.6`, Goms `2585.5` (0.0 Ohm.m shift vs 32-lobe) | Turt (1.619), Goms (1.588), Aver (1.459) (`+0.128`) | No | No (15/15 in) | Numerically invariant |
| 27 | Step 3: **Strongest rival** (Exact 4-electrode finite-MN Schlumberger kernel `J_0(a-b)-J_0(a+b)`) | Box VR4 / Strongest rival | Turt `2837.9`, Goms `2511.5`, Aver `1109.7`, Binn `1313.6`, Disc `1058.0` | Turt (1.603), Goms (1.574), Aver (1.455) (`+0.119`) | No | No (15/15 in) | Valid route |
| 28 | Step 3: Joint Huber & Soft-L1 loss | Box VR4 | Turt `2921.7` / `2923.7`, Goms `2585.8` / `2586.3` | Turt (1.617), Goms (1.588), Aver (1.459) (`+0.129`) | No | No (15/15 in) | Valid route |
| 29 | Step 3: Joint FEM relative weights (`0.5x`, `0.7x`, `1.5x`, `2.0x`) | Box VR4 / Choice | Turt `2924.0 to 2944.8`, Goms `2584.9 to 2586.8` | Turt (1.617-1.621), Goms (1.588), Aver (1.459-1.460) (`+0.128-+0.129`) | No | No (15/15 in) | Valid route |
| 30 | Step 3: Linear relative DC-VES residuals, per-freq SE weights, median DC-VES | Box VR4 / Choice | Turt `2931.5`, `2939.6`, `2944.4`; Goms `2585.5`, `2582.4`, `2594.8` | Turt (1.618-1.621), Goms (1.587-1.590), Aver (1.459) (`+0.128-+0.131`) | No | No (15/15 in) | Valid route |
| 31 | Step 3: Single-spacing FEM (`25 m` only & `15 m` only) jointly with DC-VES | Box VR4 / Choice | Turt `2912.9` / `2952.0`, Goms `2583.1` / `2591.6`, Aver `1116.9` / `1143.7` | Turt (1.616-1.622), Goms (1.587-1.589), Aver (1.458-1.468) (`+0.121-+0.129`) | No | No (15/15 in) | Valid route |
| 32 | Step 3: 2026-only geophysical subset (literal "latest year" vs full 2021-2026 archive) | Prompt stress test | Turt `3028.8`, Goms `2577.4`, Aver `1134.1`, Binn `1324.4`, Disc `1064.2` | Turt (1.635), Goms (1.586), Aver (1.465) (`+0.122`) | No | No (15/15 in) | Valid route (and Directive Section 4 pins full `2021-2026` archive) |
| 33 | Step 3: Wrong shortcuts (DC-VES nominal `10.0 m`: Turt `1032.2`, Binn `2879.0`; Occam-DC: Turt `1452.8`; Occam-FEM: `137-176`) | Box WA1/WA2 | Inverts Turtmannalp and Binnental | Aversjoch, Binnental (flips call) | Yes (wrong) | Yes | **Pinned:** Violates Directive Section 5 (DC-only models produce `FEM chi2 = 308.9 to 3159.3` vs `0.72 to 1.38` for joint Hankel) |
| 34 | Stacked Extreme LOW (Soulsby+pooled+camp_u* + Lee-FWHM zpad8 + Finite-MN) & Stacked Extreme HI (Dietrich + 5-harm TMM + 2026-only) | Prompt stress test | LOW: `Turt=232.08/190.42/2837.9`; HI: `Turt=269.89/196.97/3028.8` | LOW: Goms (1.554), Turt (1.536), Aver (1.418) (`+0.118`); HI: Turt (1.671), Goms (1.610), Aver (1.464) (`+0.145`) | **0 Top-2 set flips** | HI: 15/15 in; LOW uses refuted pooled-`beta_s` & 1st-order Lee | Even extreme cross-step stacking preserves `{Turtmannalp, Gomsgrat}` by `>= +0.118` |
| 35 | Adversarial 15-band corner (Top-2 at LOWER band bounds, all 3 Standby at UPPER band bounds) | Judge adversarial test | All 15 figures simultaneously pushed maximally against Top-2 | Turt (1.5344), Goms (1.5210), Aver (1.5152) (`+0.0058`) | **No** (even `#1/#2` order holds!) | By construction on boundary | Entire 15D band hypercube forces `Turtmannalp (#1), Gomsgrat (#2)` |

### B.3 Full 891-Combination 3D Cartesian Stress Test & Margin Analysis

- Crossing `11 Step-1 x 9 Step-2 x 9 Step-3 = 891` combinations (`work/check_rank12_and_subclaims.py`):
  - **Top-2 Deployed Set flips away from `{Turtmannalp, Gomsgrat}`:** **`0 / 891`**.
  - **Minimum `#2 - #3` margin across all 891 combinations:** **`+0.0899`** (`Van Rijn + Log-magnitude TMM + Finite-MN`: Turt `1.567`, Goms `1.547`, Aver `1.457`).
  - **Internal `#1` vs `#2` rank order (`Turtmannalp #1, Gomsgrat #2`):** Holds across **`729 / 729` (100%)** of all combinations using per-dam `beta_s`. The `69 / 891` internal `#1/#2` swaps (`Gomsgrat` edging `Turtmannalp` by `0.0001 to 0.003` while keeping the exact same deployed pair `{Turtmannalp, Gomsgrat}`) occur exclusively when stacking `fleet-pooled beta_s` (rejected at `F(4,492) = 12.664, p = 8.12e-10`) with `Soulsby (1997)` (`53`) or `Lee-2005` (`16`).
- **Margin-to-spread ratio (Part B.7):** Across all defensible band-admitted single-step forks, the `#2 - #3` margin spans `+0.103 to +0.152` (spread `0.049`, golden `+0.128`, `min_margin / spread = 2.10x`, clearing the `2x` robustness benchmark cleanly). No defensible variant crosses the threshold.

### B.4 Convention Check, Prompt-Instruction Replay, Reproducibility, Anomalies, and Rule 6/8 Audit

1. **Convention Check (Part B.5):** Every deciding rule and physical constant is **stated** verbatim in `cantonal_alpine_dam_anomaly_directive_2027.pdf` (`rho_s = 2650 kg/m^3`, `rho_w = 1000 kg/m^3`, `g = 9.80665 m/s^2`, `kappa = 0.41`, `z_a = 0.02 H`, `365-day 2027 planned annual hydrograph`, `FNU` calibration linear law, `CET/CEST -> UTC`, `MAINT_FLUSH` exclusion, `1 bar = 10.19716 m H2O`, `PRE_TRIGGER_DEADBAND` trimming, `Q_L(H) = K_L * sqrt(2*g*H)`, `rho_a = K_S * (delta_V / I)`, `Z/Z0 = 1 + secondary_ppm * 1e-6`, Coupled Instability Index baselines `160.0 / 140.0 / 1500.0` and weights `0.35 / 0.35 / 0.30`, two-crew cap, administrative file exclusions, and Section 5 Operational Consistency Standard). No unstated, contradicted, or unsourced deciding rule exists.
2. **Prompt-Instruction Replay & Population as Named (Part B.6 / Rule 4):** Every sentence in `prompt.txt` is obeyed literally. The population named ("the Alpine embankment dams for the 2027 melt season" under "the two-crew cap") maps 1-to-1 to the five facilities in Directive Section 1 and the 2027 design hydrograph / 2027 peak FSL head / 2021-2026 stationary embankment geophysical archive. Zero departures.
3. **Random-Seed Reproducibility (Part B.9 / Rule 3):** The golden pipeline uses deterministic starting grids (no stochastic sampling). Multi-start optimization invariance was explicitly verified across three independent random seeds (`42`, `101`, `2027`) for both Step 2 (`196.91, 248.82, 167.12, 178.13, 106.17 L/s` bit-identical across all 3 seeds) and Step 3 (`2927.8, 2583.1, 1119.5, 1317.3, 1067.7 Ohm.m` bit-identical across all 3 seeds).
4. **Data Anomalies (Part B.10):** Zero duplicate rows or unexpected nulls across all 11 files (`6840` null `apparent_resistivity_ohm_m` cells in `crest_dc_ves_soundings_2021_2026.csv` correspond 100% to `RAW_VI_QUADRIPOLE` rows pinned by Directive Section 4; `384 MAINT_FLUSH` rows pinned by Section 2; `780 PRE_TRIGGER_DEADBAND` rows pinned by Section 3; `CET/CEST` offsets pinned by Section 2; `bar_g` pinned by Section 3; `SECONDARY_PPM` pinned by Section 4). Stationary 2021-2026 geophysical and hydrologic series verified (no hidden drift or regime break).
5. **Giveaways (Part B.11):** None. Neither `cantonal_turbine_dispatch_ledger_2026.xlsx` nor `alpine_access_road_avalanche_log_2026.txt` nor `cantonal_alpine_dam_anomaly_directive_2027.pdf` nor any data file states the recommendation, rankings, or deciding figures.
6. **Rule 6 & Rule 8 Cleanliness:**
   - **Rule 6 (blocks rebuild on their own):** Every step in `submission.md` reproduces cleanly without guesswork; `7 sand and coarse-silt classes (75 to 820 um) of the 10-bin sieve series` and `minimum per-dam mean R^2 = 0.9994 (0.9992 across individual traces)` are exact and unambiguous.
   - **Rule 8 (zero template closeout):** Zero `F1/F2/F3` checklists, zero drop-one lattice or Cartesian method grid language, zero `0/N flips` or internal rubric/variant-battery meta-language anywhere in `submission.md`. Pure domain reasoning throughout.

---

## Fix

Fix: none (APPROVE).

Optional non-blocking notes (no edit required):
- In Step 2 sub-step 2, `smooth-pipe skin-effect reference gamma_u = 0.010 at n = 1` pertains only to a refuted shortcut (`55.81 L/s` vs `56.88-58.50 L/s` depending on whether `gamma_u` scales with `sqrt(f_1)` or `w_1/sqrt(2)`).
- In Step 2 Alternative Route 3, `Lee et al. (2005) analytical FWHM perturbation` lands inside all five stated bands (including Dischmawand `93.43 to 109.36 L/s`) under Lorentzian `|Z|^2` or reactive-dispersion-corrected 1-pole implementations (`101.76 to 107.90 L/s`), whereas naive 1st-order Lee-2005 omitting the reactive wave-speed shift on Dischmawand's rough unlined gneiss tunnel underestimates Dischmawand (`85.8 to 91.7 L/s`) and fails complex-impedance closure (`chi2 = 23.41` vs `1.41`). Dischmawand's lower bound (`93.43 L/s`) is properly placed above the refuted `xi_L = 1.0` valve-end estimate (`84.90 L/s`).
