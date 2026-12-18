# leak check, task1

**Verdict: REVIEW.** 13 files read, 21 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, factor, non-gaussian, multivariate, approved, reflex, result, portfolio, macro-funding, pricing, simultaneous, rigorous, capital, independent, credit, solvency, liability, leaves, one-fact, corporate, unmixing, pinned, pension, return, coupon

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `caledonian_2027_capital_allocation_charter.pdf`: candidate 'Authorize Full Core Expansion' sits beside decision vocabulary: ...roved slate maps directly to the Investment Committee's formal 2027 program verdict: (1) Authorize Full Core Expansion when all three core expansion sleeves are approved within the GBP 195.0 million cap whil...
- **REVIEW** `caledonian_2027_capital_allocation_charter.pdf`: candidate 'Investment Committee' sits beside decision vocabulary: ...ning headroom is tested in rank order. The resulting approved slate maps directly to the Investment Committee's formal 2027 program verdict: (1) Authorize Full Core Expansion when all three core exp...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `caledonian_2027_capital_allocation_charter.pdf`: 15 of 25 stump-paragraph terms appear (factor, approved, result, portfolio, macro-funding, pricing); read whether the document names the move

## 6 ranking artifacts (REVIEW 2)
- **REVIEW** `caledonian_2027_capital_allocation_charter.pdf`: names 11 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `sleeve_mandate_schedule_2027.json`: names 8 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: shell quota: question form 'whether' at 33% of 3 prompts (cap 30%); second-sentence opener 'for' at 33% of 3 prompts (cap 20%); reword at the role level, not the verb

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)


## Solver's-eye read

Isolated `leak-reader` read only scratch copies of `prompt.txt` and unpacked `target.zip` (never `DESIGN_NOTE.md`, `submission.md`, `generator/`, or `golden/`), across Pass 1 (`MINOR`, 0 `LEAK`s), Pass 2 (`CLEAN`, 0 `LEAK`s), and Pass 3 (`CLEAN`, 0 `LEAK`s) after the `SF11` Charter Section 5.2 business-definition edit.

### Six leak-reader questions (Pass 3 final verdict: CLEAN)

1. **Method hints or econometric cues:** None. `prompt.txt` (481 bytes) is completely method-silent. Charter Section 4.2(b) uses `"standalone"`, and Charter Section 5.2(a)'s added `SF11` business definition (`"TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the balance-sheet position at 31 December 2026, not the historical spread of past 5-year windows."`) uses strictly plain ALM business wording with zero econometric buzzwords or estimator hints. No statistical estimator, decomposition, test, or modeling workflow is named or implied anywhere in `target/`.
2. **Helper, diagnostic, or data-dictionary files:** None. Every file in `target/` has an authentic Caledonian Sterling Assurance plc operational purpose (governing Charter PDF, 2027 mandate JSON, monthly portfolio CSV + SQLite registry, daily credit/sleeve CSV + London calendar TSV, monthly liability/sleeve XLSX + coupon/RPI reset NDJSON, plus four unlabelled UK bulk-annuity regulatory/market distractors).
3. **Gate-G ranking or pre-scored artifacts:** None. Neither the Charter PDF nor `sleeve_mandate_schedule_2027.json` ranks the five proposed sleeves, displays hurdle outcomes, or pre-computes capital efficiency.
4. **Realism, calendar, and metadata tells:** All five Pass 1 minor realism tells were cleanly fixed in `build.py` and verified in Pass 2: all 82 official England & Wales bank holidays (`2017-02-08` to `2026-12-31`, `2,582` weekdays, `25,820` daily CSV rows including `2026-12-28` Boxing Day Substitute as `CLOSED_BANK_HOLIDAY`), Charter Appendix B.2 sign-off moved to `29 December 2026`, consistent `T+2` London sterling gilt/credit settlement matching Section 7.2, `credit_shock_confidence_quantile = 2.326348`, administrator-based `extract_pull_date`, and weekday-only `inception_date` values.
5. **Literal-reading forks or contradictions:** None. All business definitions, dates (`<= 2026-12-31`), units, and governance scope exclusions align across all 13 files.
6. **One-fact catch or surface trick:** None. No single field, rule, or surface reading resolves any stream or flips the program verdict; all three quantitative streams remain genuinely open analytical modeling problems.

### Main-thread REVIEW line rulings

- **Sweep 3 (`caledonian_2027_capital_allocation_charter.pdf`):** Harmless. Charter Section 2.2 neutrally defines all four possible formal Investment Committee verdicts without pointing to any choice.
- **Sweep 4 (`caledonian_2027_capital_allocation_charter.pdf`):** Harmless. The 12 matched words are ordinary institutional domain terms (`sleeves`, `approved`, `result`, `portfolio`, `pricing`, `independent`, `annualized`, `corporate`, `coupon`, `pension`, `return`, `strictly`); no method or stump hint appears.
- **Sweep 6 (`caledonian_2027_capital_allocation_charter.pdf`, `sleeve_mandate_schedule_2027.json`):** Harmless. Both files supply raw mandate blueprint inputs for the five proposed sleeves without ranking or scoring them.
- **Sweep 11 (`prompt.txt`):** Harmless. Small-sample shell-quota warning (`N=3` active repo tasks, where any single prompt is 33% > 20%/30% caps); `task1` Arch 3 shell (`whether` / `for` / `csv+pptx+xlsx`) is distinct from Arch 1 and Arch 2.
