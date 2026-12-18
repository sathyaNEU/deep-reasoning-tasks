# Determinism Check Report (Pass 2 Confirmation): task3 (Holistic Audit v6, Determinism Mode)

In-house confirmation replay of the platform's Holistic Audit v6 (Step 0, Part A, and Part B, plus Gates A to E), 2026-12-18; `prompt.txt` `dd11057af2bf80b28c0706efd0e252f1` (unchanged from Pass 1), `target.zip` `202c07e014427ec0e414c2ffecfcde1d` (unchanged from Pass 1), `submission.md` `0f82ee07cd9b8c5dc391f460d4877b44` (updated from Pass 1 `fed5730ee725f1138333fdaf90c0acc1`); workspace `/tmp/holistic-task3-determinism-rph9bmhg` (12 input files, isolated `python3 -I` execution).

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `pass` (all committed tier calls, all 9 deciding single-step figures, all diagnostic figures including the newly added Step 2 Pearson dispersion figures, all 5 valid alternative routes, and both tempting wrong approaches reproduce cleanly from the shipped files)
- **figures_checked:** 57 (54 from Pass 1 plus 3 newly added Step 2 1-component Tweedie/CP-Gamma Pearson dispersion figures, plus independent re-execution of the newly specified Step 3 alternating parity BCTS split)
- **mismatches:** `none` (all three Pass 1 `FIX_NOW` items are verified closed in code)
- **decision_reproduces:** `yes` (`Pulse-Nowcast -> Tier 2 (Buffered)`, `Strata-Batch -> Tier 3 (Dedicated-Failover)`, `Sentinel-Stream -> Tier 1 (Standard)`)
- **determinism:** `pinned` (0 unpinned answer-changing forks across all 16 code-tested fork rows from Pass 1; `prompt.txt` and `target.zip` byte-identical)
- **unpinned_forks:** `none`
- **giveaways:** `none`
- **template_boilerplate:** `none`
- **improve:**
  - Retained non-blocking note from Pass 1: worst-case Cartesian combination of minimum valid single-step estimates on `Strata-Batch` (`USD 431.1k`, margin `USD 11.1k` above `USD 420,000`) is thinner than `2x` the Cartesian spread, though 0 defensible variants cross the cutoff and all 5 paired valid routes sit `USD 33.6k to USD 107.0k` above `USD 420,000`.

---

## Verification of Pass 1 `FIX_NOW` Closures (Executed in Code)

### 1. Step 2 Unimodality Removal & Pearson Dispersion Verification: CLOSED
- Confirmed `0` occurrences of `unimodal`, `1 KDE peak`, or `1 peak` across all updated answer blocks in `submission.md`.
- Independently recomputed 1-component Tweedie/CP-Gamma Pearson dispersion (`mean((S_i - lambda_i * mu_hat)^2 / (lambda_i * var_hat))` across all 12,000 `settled` shifts matched to `ratified_v2` in `shift_incident_rates.sqlite`):
  - `Pulse-Nowcast`: `0.9002` (`sum/(N-2) = 0.9004`) vs author `0.9000` (agrees to 0.0002).
  - `Strata-Batch`: `0.9165` (`sum/(N-2) = 0.9167`) vs author `0.9173` (agrees to 0.0008).
  - `Sentinel-Stream`: `0.9651` (`sum/(N-2) = 0.9653`) vs author `0.9653` (exact match).
- All Step 2 Panjer-FFT likelihood gains, empirical single-incident third cumulants, and single-incident excess severity figures remain verified intact.

### 2. Step 1 Band Widening & Centering Clarification: CLOSED
- Confirmed updated Step 1 defensible bands appear identically across Final Recommendation, Supplementary Question 1, and Step-by-Step 1.6 (`3/3` occurrences each, `0` stale occurrences of prior bounds):
  - `Pulse-Nowcast`: `0.4250 to 0.4602`
  - `Strata-Batch`: `0.4300 to 0.4741`
  - `Sentinel-Stream`: `0.3680 to 0.4006`
- Every defensible MAR(1,1) variant computed in Pass 1 (fine 2001-node centered `0.4448, 0.4490, 0.3865`; uncentered `0.4464, 0.4526, 0.3766`; Huberized 0.2% `0.4401, 0.4544, 0.3799`; trailing 85% centered `0.4268, 0.4316, 0.3842`; trailing 85% uncentered `0.4253, 0.4487, 0.3695`; fine 4096/601 `0.4451, 0.4513, 0.3842`; alternative seeds `(2000..2002)` and `(8777..8779)`) now sits strictly inside the stated bands, while causal AR(2)-t (`0.4024, 0.3743, 0.3407`) and AR(2)-GARCH-t (`0.2462, 0.3255, 0.4838`) sit strictly outside.
- Confirmed Step-by-Step 1.2 and 1.4 explicitly clarify that mean-centering is applied during conditional Student-t MLE parameter estimation only while forward Markov path recursion runs directly on the uncentered normalized residual scale.

### 3. Step 3 Alternative Route 2 Deterministic BCTS Parity Split: CLOSED
- Confirmed Alternative Answers / Paths Valid Route 2 now explicitly specifies the deterministic alternating parity split on ratified rows in archive order (`odd-indexed rows for training and even-indexed rows for BCTS calibration`).
- Independently executed this exact split in `verify_pass2.py`:
  - Odd-train / even-calibration (0-based): `Pulse-Nowcast = 456.85`, `Strata-Batch = 700.00`, `Sentinel-Stream = 610.31` (all inside bands `[448.4, 496.4]`, `[640.7, 739.7]`, `[584.3, 642.1]`; tier call `Tier 2, Tier 3, Tier 1`).
  - Even-train / odd-calibration (1-based indexing parity): `Pulse-Nowcast = 489.59`, `Strata-Batch = 680.45`, `Sentinel-Stream = 597.15` (all inside bands; tier call `Tier 2, Tier 3, Tier 1`).

---

## Gate Summary & Fix

- **Gates A to E:** Gate A `PASS`, Gate B `PASS`, Gate C `PASS`, Gate D `PASS`, Gate E `PASS`.
- **Template closeout boilerplate check:** `PASS` (0 hits across all banned patterns).
- **Fix:** `none` (prompt: `none`, input_files: `none`, solution: `none`). Ready for Stage 5 (`READY`) and platform run.
