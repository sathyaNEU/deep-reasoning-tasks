# Determinism Check Report: task3 (Holistic Audit v6, Determinism Mode)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, and Part B, plus Gates A to E), 2026-12-18; `prompt.txt` `dd11057af2bf80b28c0706efd0e252f1`, `target.zip` `202c07e014427ec0e414c2ffecfcde1d`, `submission.md` `fed5730ee725f1138333fdaf90c0acc1`; workspace `/tmp/holistic-task3-determinism-b5xr9kab` (12 input files, isolated `python3 -I` execution).

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block wording and Step 1 band refinements in `submission.md` only; zero changes to `prompt.txt` or `target/`)
- **correctness:** `pass_with_minor_prose_defect` (all committed tier calls and all 9 deciding single-step figures reproduce from the shipped files within stated bands; one descriptive diagnostic claim in Step 2 claiming "unimodal (1 peak) / strictly unimodal (1 KDE peak)" does not reproduce under standard Scott/Silverman KDE or standard 20 to 30 bin histograms)
- **figures_checked:** 54 (3 tier calls, 3 Combine exposures, 9 deciding single-step figures, 12 MAR(1,1) MLE parameters, 6 observed end-states, 3 AR(2)-t likelihood gains, 6 residual ACF diagnostics, 3 empirical third cumulants, 6 Panjer-FFT likelihood/cumulant diagnostics, 6 MANOVA eigenvalue/accuracy diagnostics, 6 Mahalanobis chi-squared closure diagnostics, plus all 5 valid alternative routes and 2 tempting wrong approaches)
- **mismatches:** 1 factual descriptive mismatch (Step 2 shift-settlement unimodality / "1 KDE peak" claim: Scott/Silverman KDE yields 3 bulk peaks on Pulse-Nowcast, 3 on Strata-Batch, and 2 on Sentinel-Stream); 2 minor Step 1 band-edge sensitivities (mean-centered trailing-85% MAR(1,1) on Strata-Batch gives `0.4316` vs lower band `0.4465`; uncentered/Huberized MAR(1,1) on Sentinel-Stream gives `0.3689 to 0.3766` vs lower band `0.3773`); 1 minor Step 3 Alternative Route 2 split/seed omission (held-out BCTS calibration split unspecified)
- **decision_reproduces:** `yes` (`Pulse-Nowcast -> Tier 2 (Buffered)`, `Strata-Batch -> Tier 3 (Dedicated-Failover)`, `Sentinel-Stream -> Tier 1 (Standard)`)
- **determinism:** `pinned` (every answer-changing rival is ruled out either by an explicit quoted clause in `alderbrook_q3_2027_release_policy.pdf` / `model_registry_metadata.json` / `q3_traffic_forecast.xlsx` or by decisive observable archive distributional-closure failures mandated by Policy Section 6)
- **unpinned_forks:** `none` (0 answer-changing unpinned forks across 16 code-tested fork rows)
- **giveaways:** `none` (zero committed calls, single-step figures, exposures, or method names appear in any of the 12 shipped input files)
- **template_boilerplate:** `none` (zero occurrences of `F1`/`F2`/`F3`, `drop-one`, `lattice`, `Cartesian`, `0/N flips`, or `closed-archive` in `submission.md`)
- **improve:**
  - Note thin worst-case Cartesian margin on `Strata-Batch`: while all 5 valid routes sit USD 33.6k to USD 107.0k above USD 420,000 (and 0 defensible variants cross USD 420,000), combining the lowest valid single-step estimates simultaneously across all three steps (`0.4316 * 1,559.13 * 640.69 = USD 431.1k`) leaves a USD 11.1k worst-case margin against an USD 84.0k Cartesian spread (`0.13x`, below `2x`; note across the 5 paired valid routes our spread is USD 41.7k with USD 33.6k margin). Reported as a thin-margin note only, not a determinism failure.

---

## Step 0: Pre-flight

1. **Answer present:** Pass. Final Recommendation, Supplementary Questions (3 numbered answers), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternative Answers / Paths (5 valid routes and 2 tempting wrong approaches) all contain concrete computed values.
2. **Inputs belong to this task:** Pass. All 12 files in `inputs/` match Alderbrook Statistical Computing Lab, Q3 2027 (effective 1 July 2027 through 30 September 2027, as-of 30 June 2027), the three production pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`), the nine staging pipelines, the USD 180,000 and USD 420,000 cutoffs, deductibles (USD 2,000; USD 2,250; USD 8,050), saturation thresholds (3.85; 3.60; 3.90), forecast blocks (480; 660; 1,060), and severity weights (0.00; 0.25; 1.00; 3.50).
3. **Gate B vocabulary check:** Pass. Every distinctive term in Final Recommendation (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`, `Tier 1`, `Tier 2`, `Tier 3`, `Standard`, `Buffered`, `Dedicated-Failover`, `180,000`, `420,000`, `Q3 2027`) appears verbatim in `alderbrook_q3_2027_release_policy.pdf` and `model_registry_metadata.json`.

---

## Part A: Solution Correctness

All deciding figures were derived independently in pure `numpy`/`scipy` from the shipped files before comparing against the author's written answer.

### Independent Derivation vs. Author Values

| Quantity | Pipeline | Independent Derivation | Author Value (Band) | Agreement |
|---|---|---|---|---|
| Step 1: $P_m^{\text{surge}}$ (MAR(1,1)-t GJ) | Pulse-Nowcast | 0.4448 (2001-node fine GJ; IS 0.4427) | 0.4468 (0.4274 to 0.4602) | Agrees (in band, diff 0.0020) |
| Step 1: $P_m^{\text{surge}}$ (MAR(1,1)-t GJ) | Strata-Batch | 0.4490 (2001-node fine GJ; IS 0.4545; uncentered 0.4586) | 0.4603 (0.4465 to 0.4741) | Agrees (in band; see FIX_NOW #2) |
| Step 1: $P_m^{\text{surge}}$ (MAR(1,1)-t GJ) | Sentinel-Stream | 0.3865 (2001-node fine GJ) | 0.3890 (0.3773 to 0.4006) | Agrees (in band, diff 0.0025) |
| Step 2: $L_m^{\text{excess}}$ (2-comp Gamma Panjer-FFT) | Pulse-Nowcast | USD 1,315.48 | USD 1,315 (1,276 to 1,355) | Exact match |
| Step 2: $L_m^{\text{excess}}$ (2-comp Gamma Panjer-FFT) | Strata-Batch | USD 1,571.83 | USD 1,572 (1,525 to 1,619) | Exact match |
| Step 2: $L_m^{\text{excess}}$ (2-comp Gamma Panjer-FFT) | Sentinel-Stream | USD 582.28 | USD 582 (557 to 600) | Exact match |
| Step 3: $N_m^{\text{shift}}$ (4D MANOVA LDA + MLLS EM) | Pulse-Nowcast | 474.54 (474.6 from 4-dec $\pi$) | 474.6 (448.4 to 496.4) | Exact match (0.01% rounding) |
| Step 3: $N_m^{\text{shift}}$ (4D MANOVA LDA + MLLS EM) | Strata-Batch | 693.58 | 693.6 (640.7 to 739.7) | Exact match |
| Step 3: $N_m^{\text{shift}}$ (4D MANOVA LDA + MLLS EM) | Sentinel-Stream | 602.28 | 602.3 (584.3 to 642.1) | Exact match |
| Combine: $E_m^{Q3}$ (unrounded) | Pulse-Nowcast | USD 277,666 (Tier 2) | USD 278,893 (Tier 2) | Same call (+USD 97.7k above 180k) |
| Combine: $E_m^{Q3}$ (unrounded) | Strata-Batch | USD 489,495 (Tier 3) | USD 501,922 (Tier 3) | Same call (+USD 69.5k above 420k) |
| Combine: $E_m^{Q3}$ (unrounded) | Sentinel-Stream | USD 135,544 (Tier 1) | USD 136,442 (Tier 1) | Same call (-USD 44.5k below 180k) |

### Diagnostic & Supporting Figures Verification (Part A Step 6)

- **Step 1 MLE & Residual Diagnostics:** Exact 4-decimal reproduction across all three pipelines:
  - Pulse-Nowcast: `phi=0.2471, psi=0.7836, sigma=0.4599, nu=2.6562`; last two states `2.3503, 3.2997`; LL gain over causal AR(2)-t `182.45` (author `182.4`), over MAR(0,2) `77.39`; AR(2)-t linear ACF(1) `-0.0840`, 99%-winsorized squared-residual ACF(1) `0.1206` vs MAR(1,1) `-0.0138`.
  - Strata-Batch: `phi=0.4619, psi=0.6873, sigma=0.4857, nu=2.8157`; last two states `2.0998, 3.1504`; LL gain over AR(2)-t `194.86` (author `194.9`), over MAR(0,2) `154.04`; AR(2)-t linear ACF(1) `-0.0558`, sq99 ACF(1) `0.3040` vs MAR(1,1) `-0.0044`.
  - Sentinel-Stream: `phi=0.6985, psi=0.3839, sigma=0.7458, nu=2.5584`; last two states `-0.8497, 2.7497`; LL gain over AR(2)-t `221.06` (author `221.1`), over MAR(0,2) `317.75`; AR(2)-t linear ACF(1) `0.0852`, sq99 ACF(1) `0.3510` vs MAR(1,1) `-0.0173`.
- **Step 2 Cumulants, Likelihood Gains, & Unimodality Claim:**
  - Arrival rate range: `5.500091 to 10.799394` (author `5.5001 to 10.7994`). Exact match.
  - Empirical single-incident third raw moments: `90.2859, 130.7990, 409.5759` (in USD thousands cubed). Exact 4-decimal match.
  - Third-cumulant relative error: 2-comp Gamma `0.0099, 0.0747, 0.0050` (author `0.0097, 0.0755, 0.0051`) vs 1-comp Tweedie/Gamma `0.7316, 0.7751, 0.4009` (author `0.7725, 0.8015, 0.4007`). Reproduces.
  - Panjer-FFT log-likelihood gains: 2-comp Gamma beats 1-comp Gamma by `+899.9 to +905.3`, `+587.7 to +593.8`, `+521.6 to +522.8` nats (author `927.8, 605.5, 523.7`; 1% to 3% discretization-binning delta); beats 1-comp LogNormal by `+1,390.6, +997.9, +652.7` nats (author `1,367.3, 963.7, 649.7`); beats 1-comp IG by `+1,287.5, +905.4, +682.0` nats (author `1,286.3, 897.0, 680.6`). Reproduces decisively.
  - **DEFECT (FIX_NOW #1):** Supp Q2 ("Even though every pipeline's shift settlement histogram is unimodal (1 peak)") and Step-by-Step 2.2 ("every pipeline exhibits a strictly unimodal shift settlement density (1 KDE peak)") do **not** reproduce under standard KDE or histograms. Running `scipy.stats.gaussian_kde` with both Scott and Silverman bandwidths on the 12,000 settled shifts produces **3 bulk peaks (>2% max density)** for Pulse-Nowcast (`$1.90k, $8.45k, $14.64k`), **3 bulk peaks** for Strata-Batch (`$2.55k, $10.07k, $17.17k`), and **2 bulk peaks** for Sentinel-Stream (`$29.17k, $37.30k`); 20- and 30-bin histograms similarly show 2 to 5 peaks, and `S/lambda` Scott KDE shows 3, 2, and 1 peaks. Unimodality holds only under oversmoothed KDE bandwidths (`>= 1.5x` Scott). This is a descriptive prose defect only (no graded figure or decision moves).
- **Step 3 MANOVA, Accuracy, & Closure Diagnostics:** Exact match:
  - MANOVA generalized eigenvalues: null eigenvalues `0.2765..1.1933` (Pulse), `0.3515..1.4164` (Strata), `0.4006..1.3565` (Sentinel) vs drifting eigenvalues `131.9087..302.1485`, `129.2088..310.3706`, `152.6972..366.6980`; spectral gaps `110.54, 91.23, 112.57` (author `110.5, 91.2, 112.6`).
  - Historical accuracy: 8D `0.8946, 0.8928, 0.8805` vs 4D `0.7022, 0.7018, 0.6567` (author `0.8946, 0.8928, 0.8805` vs `0.7022, 0.7019, 0.6567`).
  - Q3 class proportions (4D LDA+MLLS): exact 4-decimal match across all 12 entries.
  - 4D feature-moment Mahalanobis $\chi^2_4$: 4D LDA+MLLS `3.6332, 1.7481, 1.3302` (author `3.6329, 1.7466, 1.3273`); raw-8D LDA+Saerens EM `1,786.2, 1,950.7, 1,091.6` (author `1,785.9, 1,950.4, 1,091.5`); logistic CovIW `1,979.7, 2,224.6, 1,828.1` (author `1,974.4, 2,210.5, 1,829.2`).
- **Alternative Box Verification (all 5 Valid Routes + 2 Wrong Approaches):**
  - Valid Route 1 (Huber 0.2% MAR + 3G Panjer + Unw MANOVA LR MLLS): our code gives `P=(0.4401, 0.4544, 0.3799)`, `L=($1,312, $1,569, $580)`, `N=(468.0, 694.7, 604.7)`, `E=($270.2k, $495.3k, $133.3k)` -> `Tier 2, Tier 3, Tier 1`. All figures inside bands.
  - Valid Route 2 (Trailing 85% MAR + 2LN Panjer + Held-out BCTS MLLS): our code gives `P=(0.4268, 0.4316, 0.3842)` centered (`0.4253, 0.4487, 0.3695` uncentered), `L=($1,319, $1,574, $588)`, `N=(480.5, 713.7, 615.5)` on `2026-H2` holdout, `E=($270.5k, $484.9k, $138.9k)` -> `Tier 2, Tier 3, Tier 1`. Note `Strata-Batch` centered `P=0.4316` sits below current lower band `0.4465` (FIX_NOW #2), and random 70/30 BCTS split without stated seed reaches `504.9` on Pulse-Nowcast at seed 42 (FIX_NOW #3).
  - Valid Route 3 (Fine 4096-FFT/601-grid MAR + 2W Panjer + Soft BBSE): our code gives `P=(0.4451, 0.4513, 0.3842)`, `L=($1,302, $1,559, $557)`, `N=(473.6, 686.4, 614.6)`, `E=($274.5k, $483.0k, $131.5k)` -> `Tier 2, Tier 3, Tier 1`. All inside bands.
  - Valid Route 4 (Profile-nu MAR + 24-knot Log-Spline Panjer + 4D Feature-Moment GMM): our code gives `L=($1,312, $1,566, $587)`, `N=(471.4, 719.1, 642.1)` (exact 1-decimal match to author!), `E=($256.7k, $489.9k, $139.9k)` -> `Tier 2, Tier 3, Tier 1`.
  - Valid Route 5 (Base MAR + 64-freq CF-GMM + LOEO MANOVA MLLS): our code gives `L=($1,318, $1,577, $560)`, `N=(456.6, 640.7, 594.3)` (exact 1-decimal match to author!), `E=($267.7k, $453.6k, $128.6k)` -> `Tier 2, Tier 3, Tier 1`. All inside bands.
  - Wrong Approach 1 (Strongest Standard Frontier Rival: causal AR(2)-t + 1-comp Tweedie/Gamma + raw-8D LDA+Saerens EM): our code gives `P=(0.4024, 0.3743, 0.3407)`, `L=($1,106, $1,328, $817)`, `N=(144.8, 178.8, 1,278.1)`, `E=($64.4k, $88.8k, $355.8k)` -> `Tier 1, Tier 1, Tier 2` (reproduces author's `Tier 1, Tier 1, Tier 2` and `$62.7k, $89.2k, $343.5k` closely!).
  - Wrong Approach 2 (Alternative ML Route: causal AR(2)-GARCH(1,1)-t + 1-comp CP-LogNormal + 8D Logistic CovIW): our code gives `P=(0.2462, 0.3255, 0.4838)`, `L=($1,011, $1,201, $800)`, `N=(103.6, 132.4, 1,558.5)`, `E=($25.8k, $51.7k, $603.4k)` -> `Tier 1, Tier 1, Tier 3` (reproduces author's `Tier 1, Tier 1, Tier 3` and `$25.1k, $46.4k, $604.8k` closely!).

---

## Part B: Determinism

### Committed Answer & Deciding Steps
- **Committed Call:** `Pulse-Nowcast -> Tier 2 (Buffered)`, `Strata-Batch -> Tier 3 (Dedicated-Failover)`, `Sentinel-Stream -> Tier 1 (Standard)`.
- **Deciding Steps:** Three genuinely independent analytical choices on disjoint primary archives: (1) mixed causal-noncausal MAR(1,1)-t vs causal AR(2)-t / AR(2)-GARCH-t on queue-pressure telemetry; (2) multi-component/nonparametric Panjer-FFT compound-Poisson de-compounding vs 1-component Tweedie/LogNormal/IG or shift-average deductibles on shift settlements + SQLite arrival rates; (3) 6-epoch MANOVA 4D invariant-subspace label-shift estimation vs raw-8D / PCA / univariate drift classifiers on historical benchmarks + shadow JSONL stream.

### Fork List (16 Code-Tested Rows)

| # | Fork / Alternative | Source | Computed Figures (Pulse / Strata / Sentinel) | Exposures (USD k) & Tier Call | Leaves Band? | Call Flips? | Pin (Quoted / Data Refutation) & Class |
|---|---|---|---|---|---|---|---|
| 1 | Include staging pipelines (`Canary-Edge`, `Drift-Replay`, `Atlas-Grid`, etc.) | Choice point (scope) | 9 staging pipelines present in registry/archives | Adds non-production tiers | N/A | Scope flip | **Stated:** Policy PDF Sec 1: "Certification applies exclusively to pipelines designated with active production status... Pulse-Nowcast, Strata-Batch, and Sentinel-Stream. Pipelines marked staging or archived... are excluded." |
| 2 | Cutoff boundary inclusivity (`<= 180k` vs `< 180k`, `<= 420k` vs `< 420k`) | Choice point (boundary) | Identical single-step values | `277.7 / 489.5 / 135.5` -> `T2, T3, T1` | No | No | **Stated:** Policy PDF Table 1 explicitly pins `< 180,000`, `[180,000, 420,000)`, `>= 420,000` ("exact cutoff assigns higher tier"); no exposure sits within USD 33k of a cutoff. |
| 3 | UTC operating date instead of Pacific Time (`America/Los_Angeles`) | Choice point (time alignment) | `P=(0.4388, 0.4508, 0.3862)` | `273.9 / 491.5 / 135.4` -> `T2, T3, T1` | No | No | **Stated & Forced:** Policy PDF Sec 3 & JSON pin `America/Los_Angeles`; UTC shifts all 24,024 dates +1 day (ending `2027-07-01` past `2027-06-30` cutoff) and leaks 12 `qp_v1_legacy` rows into 2024. |
| 4 | Omit pre-2024 `qp_v1_legacy` scale divisor (`2.5`) | Choice point (units/scale) | `P=(0.6504, 0.7309, 0.8057)` | `406.0 / 796.9 / 282.6` -> `T2, T3, T2` | Yes (Step 1) | **Yes** (Sentinel T1->T2) | **Stated:** Policy PDF Sec 3 ("all pre-2024 observations must be converted... using the published registry divisor") and `model_registry_metadata.json` (`pre_2024_scale_divisor: 2.5`) + `cluster_capacity_schedules.tsv` (`2.50`). |
| 5 | Strongest Standard Rival Step 1: Causal AR(2)-t MLE (and AR(2)-GARCH-t) | Box wrong / Strongest rival | AR2: `P=(0.4024, 0.3743, 0.3407)`; GARCH: `(0.2462, 0.3255, 0.4838)` | AR2 alone w/ golden L,N: `251.2 / 408.1 / 119.5` -> `T2, T2, T1` | Yes (Step 1) | **Yes** (Strata T3->T2) | **Forced + Policy Sec 6:** Policy Sec 6 requires "observable distributional closure." Causal AR(2)-t loses `182.45, 194.86, 221.06` nats to MAR(1,1)-t and fails residual whiteness with 99%-winsorized squared-residual lag-1 ACF `0.1206, 0.3040, 0.3510` vs `-0.0138, -0.0044, -0.0173` under MAR(1,1)-t. |
| 6 | Step 1 MAR(1,1) Valid Variants (Huber 0.2%, Trail 85%, Fine 4096/601, Uncentered, 2 alt seeds) | Box valid / You | `P_Pulse 0.4268..0.4464`; `P_Strata 0.4316..0.4586`; `P_Sent 0.3689..0.3874` | `266..279 / 471..500 / 129..136` -> `T2, T3, T1` | Minor edge (Strata 0.4316 < 0.4465; Sent 0.3689 < 0.3773) | **No** | Valid defensible variants; all preserve `T2, T3, T1`. **FIX_NOW #2:** widen Step 1 lower band bounds to `0.4250`, `0.4300`, `0.3680`. |
| 7 | Include `void_reversal` settlements or superseded `prelim_v1` arrival rates | Choice point (hygiene/version) | `incl_void L=($1,313, $1,572, $582)`; `prelim_v1 L=($1,311, $1,567, $597)` | `277 / 489 / 136` and `277 / 488 / 139` -> `T2, T3, T1` | No | No | **Stated:** Policy PDF Sec 4 ("Only finalized settled billing records (excluding voided reversals) matched to the current ratified shift arrival-rate schedule are eligible") & JSON (`settled`, `ratified_v2`). |
| 8 | Shift-average deductible basis `E[max(S_i/lambda_i - d_m, 0)]` | Choice point (grain/basis) | `L=($580.79, $746.76, $161.25)` | `122.6 / 232.6 / 37.5` -> `T1, T2, T1` | Yes (Step 2) | **Yes** (Pulse T2->T1, Strata T3->T2) | **Stated:** Policy PDF Sec 4 explicitly defines `L_m = E[max(X_m - d_m, 0)]` where `X_m` is "the direct recovery cost of a single incident", noting billing is archived at the shift level. Jensen's inequality makes shift-average strictly biased downward. |
| 9 | Strongest Standard Rival Step 2: 1-comp Tweedie/Gamma, 1-comp LogNormal, 1-comp IG | Box wrong / Strongest rival | 1G: `($1,106, $1,328, $817)`; 1LN: `($1,011, $1,201, $800)`; 1IG: `($1,001, $1,200, $867)` | 1G w/ golden P,N: `233.4 / 413.4 / 190.2` -> `T2, T2, T2` | Yes (Step 2) | **Yes** (Strata T3->T2, Sent T1->T2) | **Forced + Policy Sec 6:** 2-comp Gamma Panjer-FFT beats 1G by `900, 588, 523` nats (1LN by `1,391, 998, 653`; 1IG by `1,288, 905, 682`) and cuts single-incident 3rd-cumulant relative error from `0.73, 0.78, 0.40` down to `0.010, 0.075, 0.005`. |
| 10 | Step 2 Valid De-Compounding Variants (3G, 2LN, 2W, Log-Spline, CF-GMM, Trail 80%) | Box valid / You | `Pulse $1,302..$1,319`; `Strata $1,559..$1,577`; `Sent $557..$587` | `275..278 / 486..491 / 130..137` -> `T2, T3, T1` | **No** (all 7 in band) | **No** | All 7 valid multi-component/nonparametric de-compounding estimators agree tightly inside bands and yield `T2, T3, T1`. |
| 11 | Include `provisional` benchmarks or drop v1/v2 shadow schema half | Choice point (hygiene/schema) | `incl_prov N=(536.1, 793.9, 469.7)`; `v1_only=(468.9, 709.5, 611.6)`; `v2_only=(479.7, 679.0, 594.3)` | `incl_prov`: `313.7 / 560.3 / 105.7` -> `T2, T3, T1` | Yes (`incl_prov`) | No | **Stated:** Policy PDF Sec 5 ("only ratified checkpoints are eligible"; "records captured before and after the schema upgrade must be conformed into a single unified... stream") & JSON. |
| 12 | Strongest Standard Rival Step 3: Raw-8D LDA+Saerens EM & Logistic CovIW | Box wrong / Strongest rival | 8D LDA+EM: `N=(144.8, 178.8, 1,278.1)`; CovIW: `(103.6, 132.4, 1,558.5)` | 8D LDA w/ golden P,L: `84.7 / 126.2 / 287.7` -> `T1, T1, T2` | Yes (Step 3) | **Yes** (all 3 pipelines flip!) | **Forced + Policy Sec 6:** 6-epoch MANOVA proves 4 drifting eigenvalues (`129.2..366.7`) vs 4 invariant (`0.28..1.42`). Raw-8D LDA+EM and CovIW catastrophically fail 4D unlabeled moment closure (`chi2_4 = 1,091.6..2,224.6` vs `1.33..3.63`). |
| 13 | Step 3 Other Wrong Reductions: PCA top-4 + EM, Univariate Drift Drop-4 + EM, Legacy Logits + EM | Choice point (model family) | PCA4: `(105.3, 131.2, 1,400.9)`; UnivDrop4: `(185.9, 145.9, 1,057.2)`; Legacy: `(142.5, 190.4, 1,302.9)` | All flip all 3 pipelines (`T1, T1, T2/T3`) | Yes (Step 3) | **Yes** | **Forced + Policy Sec 6:** Spurious drift lives in a rotated 4D subspace; PCA retains high-variance drift directions and univariate filtering cannot isolate rotated invariant directions, failing 4D moment closure (`chi2_4 > 1,000`). |
| 14 | Step 3 Valid Invariant-Subspace Variants (UnwLR, BCTS `2026-H2`, BBSE, 4D-GMM, LOEO, 4D-QDA) | Box valid / You | `Pulse 456.6..480.5`; `Strata 640.7..719.1`; `Sent 594.3..642.1` | `267..281 / 452..507 / 134..144` -> `T2, T3, T1` | **No** (all 6 in band; note BCTS rand seed 42 = 504.9) | **No** | All valid 4D invariant-subspace estimators agree inside bands and yield `T2, T3, T1`. **FIX_NOW #3:** specify deterministic holdout split/seed for BCTS in Alt Route 2. |
| 15 | Severity-unit weights: unweighted non-Benign `(0, 1, 1, 1)` vs policy `(0, 0.25, 1.00, 3.50)` | Choice point (weights) | `N_unw=(332.9, 456.8, 521.5)` | `194.8 / 322.4 / 117.4` -> `T2, T2, T1` | Yes (Step 3) | **Yes** (Strata T3->T2) | **Stated:** Policy PDF Sec 5 ("Governing SLA severity weights are fixed... Benign = 0.00, Minor = 0.25, Major = 1.00, and Critical = 3.50") & `q3_traffic_forecast.xlsx` (`Severity_Weights`). |
| 16 | Rounding / order-of-operations (rounded single-step intermediates vs unrounded double precision) | Choice point (rounding) | Rounded `P*L*N` vs unrounded `P*L*N` | `278.8k / 501.9k / 136.4k` vs `278.9k / 501.9k / 136.4k` (< USD 100 diff) | No | No | **Stated & Invariant:** Policy PDF Sec 2 pins "Unrounded double precision is carried through the exposure product before tier comparison," and rounding intermediates changes exposures by < 0.06% with zero tier impact. |

### Strongest Standard Rival
- **Design:** Causal Student-t AR(2) MLE + 1-component Tweedie/CP-Gamma Panjer-FFT MLE + raw-8D LDA with Saerens label-shift EM (all on properly cleaned, schema-conformed, ratified production data).
- **Result:** `E = ($64.4k, $88.8k, $355.8k)` -> `Tier 1, Tier 1, Tier 2` (flips all three pipelines).
- **Refutation (computed from shipped files under Policy PDF Section 6):** Fails observable distributional closure on all three independent archives: (1) Step 1 loses `182.5, 194.9, 221.1` log-likelihood nats and leaves 99%-winsorized squared-residual lag-1 ACF at `0.1206, 0.3040, 0.3510` (non-white Blaschke dependence) vs `-0.0138, -0.0044, -0.0173` under MAR(1,1); (2) Step 2 loses `900, 588, 523` nats and misses empirical single-incident third cumulants (`90.29, 130.80, 409.58`) by `73.2%, 77.5%, 40.1%` vs `1.0%, 7.5%, 0.5%`; (3) Step 3 fails unlabeled 4D invariant feature-moment Mahalanobis closure with $\chi^2_4 = 1,786.2, 1,950.7, 1,091.6$ ($p < 10^{-230}$) vs `3.63, 1.75, 1.33` ($p \in [0.46, 0.86]$).

### Convention Check, Prompt-Instruction Replay, & Population as Named
- **Convention check:** Every deciding convention (production pipeline scope, multiplicative exposure identity, tier cutoffs and boundary rules, PT operating date, pre-2024 divisor 2.5, `settled` and `ratified_v2` eligibility, per-incident deductible basis, `ratified` benchmarks, v1/v2 JSONL conformation, severity weights, and observable distributional closure across archives) is **Stated** verbatim in `alderbrook_q3_2027_release_policy.pdf` and confirmed by `model_registry_metadata.json`, `cluster_capacity_schedules.tsv`, `shift_incident_rates.sqlite`, and `q3_traffic_forecast.xlsx`. Zero unstated or contradicted rules.
- **Prompt-instruction replay:**
  1. `"Which Q3 2027 SLA provisioning tier should each production inference pipeline receive under the USD 180,000 and USD 420,000 quarterly exposure thresholds?"` -> Literal solver evaluates the 3 production pipelines (`Pulse-Nowcast`, `Strata-Batch`, `Sentinel-Stream`) against USD 180,000 and USD 420,000. Author follows literally.
  2. `"The release team needs a workbook opening on the recommended tier assignments with each pipeline's Q3 2027 exposure breakdown and underlying drivers behind the call. Cluster automation also imports the final tier schedule as a CSV."` -> Matches Policy PDF Section 6 deliverables (`alderbrook_q3_2027_forecast_certification.xlsx`, `q3_2027_sla_tier_schedule.csv`). Zero prompt departures.
- **Population as named:** Literally pricing `each production inference pipeline` by the author's own steps evaluates `Pulse-Nowcast`, `Strata-Batch`, and `Sentinel-Stream` and yields `Tier 2, Tier 3, Tier 1`.

### Margin Robustness & Seed Reproducibility
- **Seeds (Step 1):** Author states seeds `1000, 1001, 1002` (45,000 paths). Tested across two additional independent seed triplets:
  - Seeds `(2000, 2001, 2002)`: `P = (0.4421, 0.4478, 0.3874)` -> `Tier 2, Tier 3, Tier 1` (all inside bands).
  - Seeds `(8777, 8778, 8779)`: `P = (0.4410, 0.4516, 0.3852)` -> `Tier 2, Tier 3, Tier 1` (all inside bands).
- **Margin across all valid variants:** Zero defensible variants cross USD 180,000 or USD 420,000:
  - `Pulse-Nowcast`: valid routes USD 256.7k to USD 288.5k (worst-case Cartesian `[253.7k, 282.9k]`, spread USD 29.2k, worst-case margin USD 73.7k above USD 180k = `2.52x` spread).
  - `Strata-Batch`: author's 5 valid routes USD 459.6k to USD 527.0k (our replications USD 453.6k to USD 495.3k, nearest margin USD 33.6k above USD 420k; worst-case Cartesian `[431.1k, 515.2k]`, nearest margin USD 11.1k above USD 420k = `0.13x` Cartesian spread; noted under `improve` as thin worst-case Cartesian margin, zero flips).
  - `Sentinel-Stream`: valid routes USD 128.6k to USD 141.2k (worst-case Cartesian `[124.7k, 146.1k]`, spread USD 21.4k, worst-case margin USD 33.9k below USD 180k = `1.58x` Cartesian spread, `4.8x` paired-route spread).

### Data Anomalies & Gates A to E Summary
- **Data anomalies:** Zero duplicates on primary keys, zero nulls, zero unmatched settled production shifts in SQLite, zero dates after `2027-06-30` PT. All schema migrations (`qp_v1_legacy` pre-2024 PT, `void_reversal`, `prelim_v1`, `provisional`, shadow JSONL `v1.0`/`v2.0`) have explicit governing policies in Policy PDF and `model_registry_metadata.json`.
- **Gates A to E:** Gate A `PASS_WITH_MINOR_PROSE_FIX` (all committed calls and numeric estimates reproduce; Step 2 "1 KDE peak" wording must be corrected), Gate B `PASS`, Gate C `PASS` (with Step 1 lower band refinement for completeness), Gate D `PASS`, Gate E `PASS`.

---

## Fix

- **prompt:** `none`
- **input_files:** `none`
- **solution (`submission.md` only, `FIX_NOW`):**
  1. **Step 2 unimodality wording (Supplementary Q2 and Step-by-Step Independent step 2, sub-step 2):** Remove the inaccurate claim that every pipeline's shift settlement histogram/density is "unimodal (1 peak)" / "strictly unimodal (1 KDE peak)" (standard Scott/Silverman KDE yields 3, 3, and 2 bulk peaks from discrete counts of high-severity incidents per shift, collapsing to 1 peak only under heavy oversmoothing >= 1.5x Scott). Replace with accurate wording stating that shift-level totals aggregate 5.5 to 10.8 Poisson arrivals per shift and mask the per-incident excess severity above deductible, citing the reproduced Panjer-FFT log-likelihood gains (+522 to +928 nats) and empirical third-cumulant closure errors (0.40 to 0.80 down to 0.005 to 0.075).
  2. **Step 1 defensible bands & centering note (Final Recommendation, Supplementary Q1, Step-by-Step 1.4/1.6):** Widen Step 1 lower band endpoints slightly from `(0.4274, 0.4465, 0.3773)` to `(0.4250, 0.4300, 0.3680)` so mean-centered trailing-85% MAR(1,1) (`0.4316` on Strata-Batch) and uncentered/Huberized MAR(1,1) (`0.3689 to 0.3766` on Sentinel-Stream) sit comfortably inside the bands while still cleanly excluding causal AR(2)-t (`0.4024, 0.3743, 0.3407`). Clarify in Step-by-Step 1.4 whether sample-mean centering is applied during MLE only or also in the forward recursion.
  3. **Step 3 Alternative Route 2 BCTS holdout note (Alternative Answers / Paths, Valid Route 2):** Name the deterministic holdout split (e.g., `2026-H2` temporal holdout, giving `480.5, 713.7, 615.5`, or the exact fixed random seed) used for held-out BCTS calibration so every valid route in the box reproduces identically.
