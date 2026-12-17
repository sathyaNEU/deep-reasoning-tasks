# Determinism Check Report (Pass 2): task1 (Caledonian Sterling Assurance plc)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, plus house Gates A to E), Pass 2 verification, 2026-12-17; `prompt.txt` `adf058850b00719b2ec88cc746f0622c`, `target.zip` `a98f321c24b3e8ad8eee1350bd7420a8`, `submission.md` `3e6ec9ca74cfe5d155d5834e6776134e`.

**Isolation notice:** Executed strictly inside a fresh isolated `holistic.py` workspace (`/tmp/holistic-task1-determinism-vi3u7yom`, 13 input files plus the four written answer fields in `audit_prompt.md`), using `python3 -I` scripts in `work/`. Per the determinism-judge isolation contract, `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, and `task2/` were never read. Difficulty pricing (Parts C and D, Gates F to H) is omitted in determinism mode.

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

## Audit Summary Lines

- **correctness:** `pass` (all 6 headline calibration figures, all 5 sleeve evaluations, Exact Knapsack == Ranked Greedy equality, the approved 3-sleeve slate, the `Authorize Full Core Expansion` verdict, all 6 valid-route families, both Tempting Wrong Approaches, all Step-by-Step hurried benchmarks, and all Combine cross-estimator boundary margins reproduce identically from `inputs/`)
- **figures_checked:** 56 (6 headline calibration figures, 15 sleeve-level Combine figures, 3 knapsack/budget figures, 4 cross-estimator boundary claims, 14 Step-by-Step hurried/diagnostic claims, 14 Alternatives box valid/wrong-approach claims)
- **mismatches:** `none` (0 mismatches; all 4 Pass 1 `FIX_NOW` items are cleanly resolved and verified in code)
- **decision_reproduces:** `yes` (`Authorize Full Core Expansion`, approving Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset Liability Overlay; capping out Core Gilt-Plus Anchor Sleeve; rejecting Tactical Credit-Macro Sleeve; cumulative capital GBP 174.47m, headroom GBP 20.53m)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks; Charter Section 4.2(b)'s updated wording preserves Fork #12 pinning in full, and all 20 Pass 1 forks/rivals remain unchanged or verified identically on the updated `target.zip`)
- **giveaways:** `none` (scanned updated Charter PDF, JSON, and TSV; zero golden figures, verdicts, or estimator names appear; zero post-2026-12-31 dates; zero boilerplate/seed-tag/em-dash hits in `submission.md` answer blocks)

---

## Pass 2 Delta Verification

### 1. Verification of All 4 Pass 1 `FIX_NOW` Edits in `submission.md`

| Pass 1 `FIX_NOW` Item | Pass 2 `submission.md` Text / Claim | Independent Code Reproduction on Updated `inputs/` | Status |
|---|---|---|---|
| 1. Alternatives box, Tempting Wrong Approach #2 | Uncontrolled 5-factor Carhart+g FM (`lambda_g = +10152.93 bps/yr`) + structural `CC_cred = 7.2277%`, `TE_opt_5y = 3.0369%/yr` -> Macro-Funding `1089.67`, Tactical `122.69` (rank 2, approved, cum SC `GBP 165.79m <= 195.0m`), `Authorize Tactical Overhaul`, ruled out by `8.63x` MP spike | 5-factor FM `+10152.9340 bps/yr`; Macro-Funding `1089.67` (`56.96m`, APPROVED), Tactical `122.69` (`108.83m`, APPROVED), cum SC `GBP 165.7921m <= 195.0m` -> `Authorize Tactical Overhaul` | RESOLVED (EXACT) |
| 2. Step-by-Step seed / deterministic wording | Steps 1 and 3 state closed-form algebraic SVD/OLS and generalized eigendecomposition with no random sampling; Step 2 states multistart Skew-t PML converging identically to 6 decimal places across alternative initializations; zero `(seed XXXXXX archive)` tags | Zero hits on `archive)`, `202711`, `202709`, `202811`, `drop-one`, `Cartesian`, `F1/F2/F3`, or em dashes in answer blocks | RESOLVED (EXACT) |
| 3. Combine cross-estimator boundary attribution | Primary core hurdle gap `>= 14.71`; across cross-estimator variant boundaries, approved core sleeves `>= 11.00` above `58.0`, Core Gilt-Plus `>= 5.20` above `58.0`, Tactical `>= 8.81` below `58.0`, cap slack `>= GBP 17.20m` | Exact variant grid: min core above `58.0` = `11.0024`, min Core Gilt-Plus above `58.0` = `5.2035`, min Tactical below `58.0` = `8.8068` (`8.81`), min cap slack = `GBP 17.2087m` | RESOLVED (EXACT) |
| 4. Alternatives box, Valid Route #3 Laplace subrange | Explicitly states smoothed PML (`-3.7722% to -3.7453%`, `7.0066% to 7.0983%`) and unsmoothed exact Laplace PML (`-3.7923% to -3.7347%`, `6.9705% to 7.1659%`), all inside golden bands | Matches our exact Pass 1/Pass 2 Laplace PML verification identically | RESOLVED (EXACT) |

### 2. Verification of Updated `target.zip` Files and Charter Section 4.2(b) Pinning

- **Changed input files (6 of 13 changed, 7 byte-identical):**
  - `caledonian_2027_capital_allocation_charter.pdf`: Only three targeted prose edits confirmed via full `pdftotext -layout` diff:
    1. Section 4.2(b): `"exogenous"` -> `"standalone"`, keeping `"(with all independent non-credit balance-sheet return shocks set to zero)"` verbatim. **Fork #12 pinning check:** Still 100% pinned mathematically and verbally. In the bivariate simultaneous system `u_1 = alpha*u_2 + e_1`, `u_2 = beta*u_1 + e_2` (equivalently `u = B z`), setting all independent non-credit return shocks to zero (`e_2 = 0`, `z_2 = 0`) uniquely yields `u_2|_{e_2=0} = (beta / (1 - alpha*beta)) * e_1 = B_21 * z_1`, so `sigma_{dNAV,cred} = |B_21| = |beta / (1 - alpha*beta)| * sigma_e1` and `CC_cred = 2.326348 * sqrt(10) * sigma_{dNAV,cred} = 7.2277%`.
    2. Section 7.2: Notes May 2024 North American T+1 transition while London sterling gilt and corporate bond settlement remained on `T+2` (consistent with `settlement_cycle = T+2` across all 2,582 rows of `london_trading_calendar_and_feed_cutover.tsv`).
    3. Appendix B.2: Sign-off date updated from `28 December 2026` (UK bank holiday) to `29 December 2026` (open business day, `<= 2026-12-31`).
  - `sleeve_mandate_schedule_2027.json`: `credit_shock_confidence_quantile` rounded to `2.326348` (exact match to Charter Section 4.2(b)); all sleeve parameters and composite weights identical.
  - `london_trading_calendar_and_feed_cutover.tsv` and `daily_sterling_credit_and_sleeves_2017_2026.csv`: Expanded from 55 to all 82 official England and Wales bank holidays (`2,582` calendar dates from `2017-02-08` through `2026-12-31`, `25,820` sleeve-day rows, `0` nulls, `0` duplicates, exact `2,500` `OPEN` trading days, exact `986` pre-`2021-01-04` open `IBOX_GBP_V1` bps days matching Step-by-Step line 110, `820` bank-holiday rows all exact `0.0`). Open-day composite return and spread series match Pass 1 to `<= 4.9e-11`. Including all 82 holidays shifts Skew-t PML only to `beta_cred = -3.8142%`, `CC_cred = 7.1280%` (still inside bands, identical call; Charter Section 4.1 explicitly excludes bank-holiday rows).
  - `uk_portfolio_monthly_returns_2008_2026.csv` and `portfolio_universe_registry.sqlite`: Metadata-only refresh on `extract_pull_date` (`2026-12-29` to `2026-12-31`) and `inception_date`; zero numeric diffs across all `54,720` return values, `aum_gbp_m`, `monthly_fx_rates`, and `macro_funding_factor_series`.

### 3. Full Pass 2 Headline & Combine Reproduction

| Metric | Pass 2 Code Derivation | Author Value | Band | Match? |
|---|---|---|---|---|
| `lambda_g` (Step 1, GX K=6, bps/yr) | `+534.9530` | `+534.95` | `508.2 to 609.2` | EXACT |
| `SR_g` (Step 1, GX K=6, ddof=1) | `0.684442` | `0.6844` | `0.6351 to 0.7835` | EXACT |
| `beta_cred` (Step 2, Skew-t PML, % NAV / +100 bps) | `-3.809689%` | `-3.8097%` | `-3.924% to -3.670%` | EXACT |
| `CC_cred` (Step 2, `2.326348 * sqrt(10) * |B_21|`) | `7.227689%` | `7.2277%` | `6.750% to 7.445%` | EXACT |
| `TE_opt_5y` (Step 3, Johansen VECM p=1 r=2 ci, df-adj) | `3.036880%/yr` | `3.0369%/yr` | `2.888% to 3.428%/yr` | EXACT |
| `h_real_5y` (Step 3, Linkers 45.70% + Infra 18.65%) | `64.3497%` | `64.35%` | `52.30% to 69.10%` | EXACT |
| Approved 3-Sleeve Slate & Capital | Macro-Funding `79.91` (`56.96m`), Sterling Carry `73.16` (`61.01m`), Real-Asset `72.71` (`56.50m`); Core Gilt-Plus `63.26` (`52.61m`, CAPPED OUT); Tactical `46.86` (`108.83m`, REJECTED); cum `GBP 174.47m`, headroom `GBP 20.53m`, Knapsack == Greedy | Identical | exact identity | EXACT |
| Program Verdict | `Authorize Full Core Expansion` | `Authorize Full Core Expansion` | exact call | EXACT |

---

## Fix

None (`APPROVE`). All Pass 1 `FIX_NOW` items are verified resolved, every figure and claim reproduces from `inputs/`, and the task is ready for platform upload subject to non-isolated container/deliverable gates (`gates.py`, `audit_containers.py`).
