# leak check, task1

**Verdict: REVIEW.** 15 files read, 21 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, result, golden, structural, holdings, clearing, charter, independent, private-buyout, simultaneous, reflex, regime, policy-day, single, market-clearing, feedback, rigorous, target, demand, pooled, public, levered, dimson, shortcut, pinned

## 1 file names (REVIEW 1)
- **REVIEW** `fund_administrator_audit_log.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `limmat_2027_restructuring_charter.pdf`: 14 of 25 stump-paragraph terms appear (structural, holdings, clearing, charter, private-buyout, simultaneous); read whether the document names the move

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `equity_reallocation_baskets_2027.json`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `limmat_2027_restructuring_charter.pdf`: names 7 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `stress_capital_framework_2027.json`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `private_mandate_terms_2027.json`: 1 ISO dates after 2026-12-31, e.g. 2027-01-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 50% of 2 prompts (cap 30%); second-sentence opener 'report' at 50% of 2 prompts (cap 20%); deliverable set 'pptx+xlsx' at 50% of 2 prompts (cap 35%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)


## Solver's-eye read

Isolated `leak-reader` Pass 2 read on `prompt.txt` and all 15 unpacked files from `target.zip` (post-fix cut, 2026-12-17):

### Questions 1 to 6

1. **A method or step announced:** No file names an econometric, statistical, or asset-pricing estimation method (zero mention of demand-system IV/2SLS, identification through heteroskedasticity, SVAR, or specific SDF/GPME formulas). `target/limmat_2027_restructuring_charter.pdf` states scope exclusions, populations, windows, data-basis adjustments, the RAROC combination identity, and three short `"Governance standard:"` business-WHAT clauses (causal price responsiveness isolated from concurrent stock-demand shifts; exogenous rate shocks separated from simultaneous portfolio-to-yield feedback; multi-horizon public-market no-arbitrage cash-flow discounting).
2. **Candidates already ranked:** none. (`limmat_2027_restructuring_charter.pdf`, `equity_reallocation_baskets_2027.json`, and `stress_capital_framework_2027.json` list only raw unranked blueprint inputs.)
3. **A helper-only artifact:** none. (All 15 files correspond to plausible institutional, custodial, market-data, or statutory records of Limmat Vorsorge Cooperative.)
4. **An answer leak:** none. (No file states the winning mandate, any of the six headline structural figures, or any candidate's Net_Excess, Stress_Cap, or RAROC.)
5. **A filed sentence read literally:** All literal business clauses in Charter Sections 1 to 5 (four discrete mandates, scope exclusions for the four out-of-scope archives, RAROC_k equation with H = 5.0 years and lower-stress-capital tie-break, CHF split-adjusted equity holdings and fixed-AUM Q4 2026 market-clearing impact, 2,000 OPEN trading days and 21-day 99% equilibrium Policy/Auction rate-stress capital with z_99 = 2.326348, and 320 settled equal-committed net-of-carry buyout funds with quarter-end discounting and +40.0 bps/yr 2027 fee rebate) map directly onto the golden populations and estimands.
6. **One thing:** No single file, sentence, column, or pattern makes most of the prompt routine; all three structural pillars occupy disjoint archives and turn on genuine multi-record quantitative analysis rather than reading a field, unit, or planted catch.

### Realism and dates

All pull dates, as-of dates, workbook stamps (`2026-12-23`/`2026-12-28`), and audit log timestamps (`2026-12-29`) fall on or before `2026-12-31`, with `2027-01-01` / `2027-2031` properly scoped as prospective effective dates. Zero template leftovers or impossible future historical records found.

### REVIEW verdicts

- **Sweep 1 (`fund_administrator_audit_log.txt`):** `harmless` (genuine custodial liquidation-closure reconciliation log certifying 221/221 pre-2008 legacy admin key mapping, raw cumulative cash-flow control totals, and zero open residual NAV across all 320 settled buyout funds).
- **Sweep 4 (`limmat_2027_restructuring_charter.pdf`, main-thread ruling):** `harmless` (matched words `structural`, `holdings`, `clearing`, `charter`, `private-buyout`, `simultaneous` are standard Swiss pension institutional domain vocabulary defining the business WHAT; Pass 2 `leak-reader` confirmed zero named estimators or methods and Pass 2 `determinism-judge` confirmed zero giveaways).
- **Sweep 6 (`equity_reallocation_baskets_2027.json`, `limmat_2027_restructuring_charter.pdf`, `stress_capital_framework_2027.json`):** `harmless` (exogenous candidate blueprint parameters only; none scores or ranks candidates on RAROC).
- **Sweep 9 (`private_mandate_terms_2027.json`):** `harmless` (`effective_date: 2027-01-01` is the prospective start date of the 2027-2031 mandate fee schedule filed as of `2026-12-31`).
- **Sweep 11 (`prompt.txt` shell quota, main-thread ruling):** `harmless` (two-task repository denominator makes any single form/opener/deliverable set 50%; `voice-check.py` exits 0 with zero hard failures).
