# Determinism Audit Report (Holistic Audit v6, Determinism Mode, Pass 2): `task3`

In-house Pass 2 verification replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B, plus Gates A to E), 2026-12-18; `prompt.txt` md5 `bea185354996c87be64847576dc01740`, `target.zip` md5 `287ab738b078d517747a8035e2e293af`, `submission.md` md5 `0557fdae72c5d2f534649579b6a5fe91`; workspace `/tmp/holistic-task3-determinism-1z_xuj2i` (12 input files, isolated `python3 -I` execution).

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `pass` (all golden figures, bands, valid routes, and governing tier assignments reproduce cleanly from the fresh `target.zip` unzip with zero graded value drift)
- **figures_checked:** 30 (Pass 2 regression and fix verification: all 3 tier calls, 3 exposures, 9 golden component estimates, 9 band pairs across Supplementary Questions and Step-by-Step, plus Step 1 exact continuous routes, Step 2 radial-spline, and Step 3 odd-train/even-cal BCTS parity)
- **mismatches:** `none` (all Pass 1 `FIX_NOW` items resolved cleanly)
- **decision_reproduces:** `yes` (Pulse-Nowcast: Tier 2 Buffered; Strata-Batch: Tier 3 Dedicated-Failover; Sentinel-Stream: Tier 1 Standard)
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none`

---

## Pass 2 Verification Summary

1. **Zero graded data or figure drift (fresh unzip verification):** Recomputing from `/tmp/holistic-task3-determinism-1z_xuj2i/inputs/` confirmed every graded figure is unchanged and reproduces cleanly:
   - **Step 1 ($P_m$):** Exact continuous jittered MAR(1,1) (`0.4418, 0.4525, 0.3773`) and unjittered `[-18, 18]` 501-node Markov (`0.4357, 0.4591, 0.3744`) all sit inside the updated bands (`0.4253 to 0.4587`, `0.4390 to 0.4746`, `0.3600 to 0.4008`), matching the golden call (`0.4453, 0.4607, 0.3891`).
   - **Step 2 ($L_m$):** Rank-2 bounded-tanh indefinite CVS FGLS reproduces identically to the dollar (`USD 1,456.06`, `USD 1,749.24`, `USD 594.36` vs golden `USD 1,456`, `USD 1,749`, `USD 594`).
   - **Step 3 ($N_m$):** 4D cross-epoch MANOVA LDA-MLLS reproduces identically to 1 decimal (`452.60`, `704.11`, `608.38` vs golden `452.6`, `704.1`, `608.4`).
   - **Combine ($E_m$ & Tiers):** Unchanged (`USD 293,453` Tier 2 Buffered, `USD 567,405` Tier 3 Dedicated-Failover, `USD 140,731` Tier 1 Standard).

2. **Resolution of all Pass 1 `FIX_NOW` items:**
   - **Rule 8 template closeout wording (`Combine`):** Verified removed. Regex sweep over the updated answer blocks returned zero hits for `Cartesian`, `drop-one`, `lattice`, `F1`/`F2`/`F3`, `0/N flips`, `closed-archive`, or any Cartesian count (`294` appears solely inside Route #1's exposure value `USD 294.5 thousand`).
   - **Widened bands and cross-block consistency:** Verified every updated band appears identically in both `Supplementary Questions` and `Step-by-Step` (`2/2` occurrences each): Step 1 Strata-Batch `0.4390 to 0.4746`, Step 1 Sentinel-Stream `0.3600 to 0.4008`, and Step 2 Strata-Batch `USD 1,680 to USD 1,802`. Exact continuous MAR(1,1) Trailing-85% (`0.4306, 0.4406, 0.3727`), 0.2% trimmed/clipped (`0.4267/0.4368`, `0.4384/0.4514`, `0.3626/0.3713`), and standard 2D Gaussian RBF (`USD 1,453, 1,684, 604`) now sit cleanly inside their bands while keeping wide separation from every causal, homoskedastic, Ridge, and 8D baseline.
   - **Rule 6 self-rebuilding parameters:** All three steps now document their exact conventions in `submission.md`:
     - Step 1: 501 uniform grid nodes over `-18` to `18`, joint Student-$t$ MLE ARCH/GARCH updating conditional variance through the 30 June 2027 origin residual.
     - Step 2: 48-unit two-layer ReLU heteroskedastic NN on an 80/20 early-stopped split (`weight decay 0.01`, `75 epochs`, `seeds 25, 26, 27`); 5-by-5 squared-CVS radial-spline (`bandwidth 1.65`, `L2 penalty 2.0`).
     - Step 3: Within-epoch shared benchmark covariance ($S_W / df_W$) stated explicitly for score-anchored 8D target GMM EM; Route #2 BCTS specifies `L2 penalty 0.001` on odd-indexed training and even-indexed calibration chronologically sorted ratified rows, which verified cleanly inside all three bands (`467.62, 712.16, 594.54` under sum-loss and `467.85, 712.10, 594.94` under mean-loss; Sentinel-Stream matches `594.5` to 1 decimal).

3. **Updated `alderbrook_q3_2027_release_policy.pdf` Section 6 & polished artifacts:**
   - Section 6 now reads verbatim: *"Every estimator submitted for Q3 2027 SLA certification must satisfy observable distributional closure across Alderbrook's historical and pre-release operational archives."* This preserves the exact operational validity pin refuting causal AR/GARCH, homoskedastic/Ridge variance models, and 8D GMM/LDA shortcuts without leaking any method or diagnostic recipe.
   - Inspected `model_registry_metadata.json`, `gpu_thermal_throttle_events.log`, `inference_node_firmware_inventory.json`, and `legacy_slo_quarterly_summaries_2023_2025.xlsx`: zero giveaways, zero broken pins, and zero contradictions.

---

## Fix

- **Where:** `none` (`prompt`: none, `input_files`: none, `solution`: none). Ready for `READY` stage sign-off.
