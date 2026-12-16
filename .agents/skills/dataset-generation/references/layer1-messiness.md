# Layer 1 library: data messiness by domain

This page indexes domain-authentic Layer 1 data messiness. Layer 1 makes the inputs hard to use the way real data is
hard to use: it costs the solver time and care and never decides a result. How a pack carries it: `dataset-generation`.
The card's `layer1` field lists the techniques a pack carries. Avoid the retired boilerplate quartet (mixed ISO/DMY
dates + exact batch-retry duplicates + TEST/CANCELLED rows + generic admin CSV distractors).

## The test

Would a real analyst meet this in the real source? If it exists only so that catching it flips the answer, it is a
planted defect, not Layer 1: a copied or backfilled block, a swapped or reversed series, a hidden year-to-date
column, a wrong total, a mislabelled field, a decoy memo.

**Keep it honest.** Each mess ships with what resolves it one way, the way the source really publishes it: the
changelog, crosswalk, code table, release note or stated rule. Care is rewarded and the cleaned data supports one
answer. A real source's own codebook is genuine documentation; a constructed file that explains the pack never ships.

## Eight techniques that work in every field

1. **Native release formats**: multi-sheet workbooks with title blocks and merged headers, PDFs with tables, layouts
   that change across years.
2. **Several sources for one picture**, each with its own keys, grain and timing, never designed to join.
3. **Imperfect keys**: codes in one file and names in another, ids that change across systems or years, several
   spellings of one entity, many-to-many links that need a stated rule.
4. **Vintages and revisions**: overlapping preliminary and revised releases, classification or boundary changes,
   crosswalks that split or merge units.
5. **Units, time and scale**: fiscal against calendar years, local time against UTC, nominal against real, counts
   against rates, thousands in one file and units in another.
6. **Genuine overlap**: overlapping extracts, records resubmitted after correction, one event reported by two
   parties; deduplication needs a rule a careful analyst would apply.
7. **Real coverage and missingness**: suppressed small cells, skip and reserve codes, partial years, entities
   entering or exiting, reporting thresholds.
8. **Documentation that has to be read**: the codes, tables and methodology notes a source really publishes.

## By domain

- **Product Analytics**: event names drifting across releases; anonymous devices stitched to users; client against server clocks and offline batches; retried and double-fired events; assignment, exposure and outcome in separate tables; nested JSON properties; internal, test and bot traffic; billing events against product accounts.
- **Marketing & Consumer Research**: survey exports with routing blanks; vendor flags for speeders and straightliners; tracker waves with changing questionnaires; ad platforms on different attribution windows; inconsistent UTM tags and campaign names; scanner sales needing a product hierarchy; promotion calendars stored as date ranges; customer lists with fuzzy duplicates and households.
- **Quantitative Finance**: unadjusted prices around splits and dividends; ticker reuse and identifier changes; delistings outside the price file; trade and quote clocks in mixed zones; trading calendars that differ across markets; futures needing a continuous series; mixed quoting conventions; holdings filings with lags and amendments.
- **Banking, Credit & Financial Risk**: monthly loan tapes with status transitions; regulatory line items renumbered across form revisions; mergers and charter changes; bureau sentinel values; ratings on several agency scales; charge-offs and recoveries in different periods; reversals and chargebacks as separate rows; rates on different bases and day counts.
- **Actuarial Science & Insurance**: claim transactions needing a triangle; endorsements and cancellations; accident, policy and calendar year bases mixed; published table grids; bordereaux in differing layouts; revised peril codes; catastrophe claims assigned to events by window; member census across valuation dates.
- **General Statistics & Data Science**: results under inconsistent conventions; resumed and crashed runs; dataset versions and split manifests; multi-rater annotations with adjudication; nested configs with implicit defaults; large prediction dumps; compute in mixed units and hardware; near duplicates across splits.
- **Biomedical & Clinical Research**: trial data split across domain tables; labs in mixed units and ranges; unscheduled and out-of-window visits; partial dates; verbatim terms coded across dictionary versions; free-text concomitant medications; assays beyond quantification limits; questionnaires needing a scoring manual.
- **Epidemiology & Public Health**: small-cell suppression; provisional counts revised later; denominators from mismatched population vintages; geographic codes changing over time; case definition and coding revisions; survey microdata with design and skip codes; overlapping reports across jurisdictions; rates on different bases and standards.
- **Pharmacology, Pharmacoepidemiology & Safety**: package codes to active ingredients; overlapping fills, early refills and reversals; spontaneous reports with versions and duplicates; verbatim reactions across dictionary versions; strength strings and dose units; labs with per-lab limits; enrolment months into spans; partial dates in case records.
- **Healthcare Delivery & Health Economics**: provider identifiers that do not line up; cost reports by worksheet, line and column; claim headers, lines and replacement bills; negotiated rates in mixed formats; coding revisions across years; suppression in public files; reserved negative codes in expenditure surveys; geographies that do not nest.
- **Economics & Econometrics**: several vintages of one series; chained real components that do not add; seasonally adjusted and unadjusted series mixed; indexes on different base periods; revised classification codes; mixed currencies, scales and fiscal years; wide panels with flag letters; top codes and imputation flags.
- **Political Science & Public Policy**: precincts redrawn between elections; canvass reports in printed layout; inconsistent legislator identities; amended finance reports beside originals; budget lines across reorganisations; opinion survey codes, waves and leaners; several policy date concepts; turnout denominators.
- **Sociology & Demography**: census geographies changing between decades; age bands that differ across tables; revised race and ethnicity categories; suppressed cells and reliability flags; linked household and person files; panels with attrition and refresher samples; vital events by occurrence or registration; attitude scales changed across waves.
- **Psychology & Behavioral Science**: reverse-keyed items; trial logs from experiment software; skip logic and several missing codes; wide panel waves with attrition; online panel screening and repeats; scale forms and anchors that change; double-coded observations; device streams on separate clocks.
- **Criminology & Justice**: incidents in linked segments; agencies reporting partial years; agency codes against jurisdictions; charge-level court records; repeat custody spells; dispatch logs with many call codes; masked locations and redrawn beats; victimisation files and series incidents.
- **Physical & Environmental Sciences**: station moves and instrument swaps; censored lab results and qualifiers; mixed units and bases; logger clocks in local, DST and UTC; wide sheets with multi-row headers; provisional and approved records overlapping; site ids that differ across systems; QC samples among field results.
- **Energy Systems & Utilities**: interval reads with estimates and gaps; hour-ending labels and DST days; fuel units and heating-value bases; plant, unit and generator ids across registries; preliminary, final and amended filings; tariffs with tiers, riders and effective dates; outage logs with staged restorations; competing capacity ratings.
- **Human Factors & Ergonomics**: sensor streams at different rates and clocks; interaction logs needing sessionisation; item-level questionnaires; anthropometric definitions that differ; safety reports mixing codes and narratives; condition orders kept apart from trial data; exposure instruments with different settings; trial files with practice, timeouts and lapses.
- **Survey Research & Official Statistics**: skip patterns and reserve codes; replicate weights and design variables; preliminary, revised and benchmarked vintages; adjusted and unadjusted series side by side; footnote symbols in numeric cells; revised industry and occupation codes; disposition and paradata files; wording and mode changes.
- **Urban & Regional Science**: small areas redrawn between vintages; address strings needing geocoding; parcels split and merged; origin-destination matrices; overlapping jurisdictions; schedules against recorded operations; house prices in mixed index forms; local land-use schemes.
- **Education & Learning Sciences**: changing school identifiers; suppressed subgroup counts; assessment scales that change; student, course and enrolment linkage; platform event logs; year and term conventions; revised programme and course codes; rubric scores across raters.
- **The six Business Operations and Finance domains** (Supply Chain & Logistics; Accounting, Audit & Compliance; Property & Real Estate Management; Purchasing & Procurement; Project & Administrative Operations; Retail Store Operations) have no section in either library: use the eight techniques above, with the system each file comes from (an ERP, a warehouse or point-of-sale system, a ledger, a lease register) as the source of its mess.
