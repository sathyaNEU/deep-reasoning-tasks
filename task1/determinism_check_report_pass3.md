# Determinism Check Report (Pass 3): task1 (Caledonian Sterling Assurance plc)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, plus house Gates A to E), Pass 3 verification after `/fix-determinism` (`SF11`), 2026-12-18; `prompt.txt` `fce2ac3028a41a471c0b74d77b21276c`, `target.zip` `f28ed41f46a69b69c0b47c912db19c42`, `submission.md` `a3c6018de5c22dbf2d59f6cf124b8440`.

**Isolation notice:** Executed strictly inside a fresh isolated `holistic.py` workspace (`/tmp/holistic-task1-determinism-bpo9pqio`, 13 input files plus the four written answer fields in `audit_prompt.md`), using `python3 -I` scripts in `work/`. Per the determinism-judge isolation contract, `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `runs/`, and `task2/` were never read. Difficulty pricing (Parts C and D, Gates F to H) is omitted in determinism mode.

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

## Audit Summary Lines

- **correctness:** `pass` (all 6 headline calibration figures, all 5 sleeve evaluations, Exact Knapsack == Ranked Greedy equality, the approved 3-sleeve slate, the `Authorize Full Core Expansion` verdict, all 6 valid-route families including equal-category Giglio-Xiu, both Tempting Wrong Approaches including the new overlapping-60-month empirical MVO diagnostics, and all Step-by-Step hurried benchmarks reproduce identically from `inputs/`)
- **figures_checked:** 64 (all 56 Pass 2 items plus 8 new Pass 3 claims: equal-category Giglio-Xiu `+531.71 / 0.6800` and `+535.20 / 0.6847`, Univariate FM replicating-portfolio Sharpe `-0.518`, overlapping-60m `3.8944% / 64.83%`, Combine flip `62.79 < 63.10` / `GBP 170.97m`, time-`t` EC variance share `48.94%`, non-overlapping covariance rank `2`, and chronological 60m OOS `13.59%/yr` vs `3.95%/yr`)
- **mismatches:** `none` (0 mismatches)
- **decision_reproduces:** `yes` (`Authorize Full Core Expansion`, approving Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset Liability Overlay; capping out Core Gilt-Plus Anchor Sleeve; rejecting Tactical Credit-Macro Sleeve; cumulative capital GBP 174.47m, headroom GBP 20.53m)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks; Charter Section 5.2 now explicitly pins out the 145-overlapping-60-month historical window fork verbatim alongside the mathematical and OOS refutations)
- **giveaways:** `none` (zero statistical method names or golden figures in `prompt.txt` or `caledonian_2027_capital_allocation_charter.pdf`; zero boilerplate, archive-seed tags, or em/en dashes in `submission.md`)

---

## Pass 3 Delta Verification (`SF11` Repair)

### 1. Input Pack Diff and Charter Section 5.2 Business-WHAT Pin

- **File-level diff vs Pass 2:** Exactly 1 of 13 input files changed (`caledonian_2027_capital_allocation_charter.pdf`); all 12 data and schedule files are byte-identical to Pass 2, so all 6 headline calibrations (`+534.95 bps/yr`, `0.6844`, `-3.8097%`, `7.2277%`, `3.0369%/yr`, `64.35%`) and all Combine figures (`79.91 / 73.16 / 72.71 / 63.26 / 46.86`, cumulative `GBP 174.47m`, headroom `GBP 20.53m`, `Authorize Full Core Expansion`) are completely invariant.
- **Charter Section 5.2(a) diff (exact single sentence added):**
  `"TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the balance-sheet position at 31 December 2026, not the historical spread of past 5-year windows."`
- **Pin closure check:** Explicitly and verbatim excludes unconditional 145-overlapping-60-month historical sample variance (`TE_opt_5y = 3.8944%/yr`, `h_real_5y = 64.83%`), which previously dropped Real-Asset Liability Overlay (`62.79`) below Core Gilt-Plus Anchor (`63.10`, cumulative `GBP 170.97m`) and flipped the verdict to `Modify Expansion Slate`.
- **Method-silence / zero-giveaway check:** The added sentence defines strictly the business WHAT (forward 2027-2031 outcome volatility assessed from the 31 December 2026 balance-sheet position rather than the historical spread of past 5-year windows) and contains zero statistical method terms (`cointegration`, `VECM`, `Johansen`, `error correction`, `VAR`, `DOLS`, `FMOLS`, `local projection`, `conditional variance`). Forward random-walk (`1m MVO -> 7.545%/yr`) and `VAR(1)-in-differences` (`8.126%/yr`) projections remain equally licensed as forward-looking forecasts from 31 December 2026 and continue to fail cleanly.

### 2. Rewritten `prompt.txt` Replay (`fce2ac3028a41a471c0b74d77b21276c`)

- **Prompt text (481 chars, pure ASCII, zero `&`, zero method names or file names):** Asks the exact 3-way 2027 expansion decision under the GBP 195 million risk-capital cap and requests the short opening slide deck, supporting workbook checking sleeve returns and risk assumptions, and risk-engine approval CSV.
- **Literal alignment:** Every deliverable and graded figure is requested by the prompt and pinned in detail in Charter Sections 2 through 6; zero prompt departure.

### 3. Reproduction of All New Pass 3 Claims in `submission.md`

| New Claim in `submission.md` | Independent Pass 3 Code Result | Match? |
|---|---|---|
| Alternatives #2 verbatim quote of Charter Section 5.2 sentence | Character-for-character match against `pdftotext` of Charter Section 5.2(a) | EXACT |
| 145-overlapping-60m empirical MVO (`3.8944%/yr`, `64.83%` real) | `TE = 3.8944%/yr`, `h_real = 64.83%` (`w = [34.02, 1.15, 39.71, 25.11]%`) | EXACT |
| Combine impact of overlapping 60m (`Real-Asset 62.79 < Core Gilt-Plus 63.10`, cum `GBP 170.97m`, `Modify Expansion Slate`) | Macro-Funding `79.66`, Sterling Carry `73.06`, Core Gilt-Plus `63.10` (APPROVED, cum `GBP 170.97m`), Real-Asset `62.79` (CAPPED OUT) -> `Modify Expansion Slate` | EXACT |
| Time-`t` cointegrating errors explain `48.94%` of 145 overlapping 60m surplus variance | `R^2` of overlapping 60m surplus (`w_ov60`) regressed on `[1, beta2' P_t]` = `48.94%` (`49.61%` at `w_vecm`) | EXACT |
| 204-month sample holds `3.4` non-overlapping 5-year blocks (rank-2 singular covariance) | `204 / 60 = 3.4`; 3 non-overlapping 5y blocks yield `5 x 5` covariance matrix of rank `2` | EXACT |
| Chronological 60m OOS tracking error triples to `13.59%/yr` vs `3.95%/yr` for VECM | Train through `2019-12-31` (25 OOS 60m windows through `2026-12-31`): RMS `13.59%/yr` (overlapping 60m MVO) vs `3.95%/yr` (VECM) | EXACT |
| Alternatives #1 equal-category Giglio-Xiu (`+531.71 / 0.6800` weighted PCA+WLS; `+535.20 / 0.6847` unweighted PCA+WLS) | Weighted PCA+WLS: `+531.71 bps/yr`, `SR = 0.6800`; unweighted PCA+WLS: `+535.20 bps/yr`, `SR = 0.6847` (`w_p @ R`) / `0.6848` (`eta @ V`) | EXACT |
| Step-by-Step 1.2 Univariate FM Sharpe (`-1.446` factor vol, `-0.518` replicating portfolio) | `lam = -2325.6 bps/yr`, `SR(std g) = -1.446`, `SR(replicating portfolio) = -0.518` | EXACT |

---

## Fix

None (`APPROVE`). Determinism is `pinned` with zero unpinned forks, zero mismatches, and zero giveaways across the final `prompt.txt`, `target.zip`, and `submission.md`.
