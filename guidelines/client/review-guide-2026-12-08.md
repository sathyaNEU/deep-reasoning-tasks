# How your task is reviewed (the client's reviewer guide), read 2026-12-08

Kept verbatim as the client's own page ("How Tasks Are Reviewed", `sulfur_review_guide_2026-12-08.html`), posted to
the Sulfur channel on 2026-12-08 with this note: "We saw a low approval rate in the latest review batch, and we want
to help you get your tasks approved. Below you'll find a detailed breakdown of what makes a strong, high quality
task, along with two examples to guide you." It sits beside `guidelines-2026-12-07.md` (the spec it reviews against)
and governs where it is newer than a skill. The page's two interactive parts are typed in below: the points
calculator (section 2, its script's arithmetic) and the checklist (section 7). Its two worked examples were accepted
under the December 7 standard; the skeleton guard holds both (`guide:fx-hedges`, `guide:retail-media`) and refuses a
draw that reskins one. What the house learned from it is in `AGENTS.md` and the skills it routes to.

---

What an accepted Project Sulfur task looks like under the December 7, 2026 standard, how the points work, and how to
read the feedback you get back.

## 1. The shape of an accepted task

One main recommendation, fed by three or more independent steps. At least two of the steps are hard enough to stump a
strong model on their own.

- Independent step 1: Real estimation work, its own checkable figure
- Independent step 2: A different analysis on different evidence
- Independent step 3: Can be lighter, still its own result

Each feeds the decision, none uses another's result. Combine: one recommendation, the call the person in the prompt
has to make. Instruction following and small asks: file types, names, sheets, format.

**Accepted. Real analysis decides it.** A careful analyst who cleaned the data and read every document can still get
it wrong by doing the analysis the easy way.

**Not accepted. One thing decides it.** Applying a stated rule, a planted defect, one field reading or one hidden
factor. One sentence of hint would make the rest routine.

**Only one answer. The call is forced.** Every definition the call depends on is pinned in the prompt or a file. A
second acceptable recommendation means a pin is missing.

## 2. Try the points

The steps share about 75 of 100 points (never more than 30 each), the recommendation is worth 15 and instruction
following about 10. The two test responses must average below 50%. Click a step to mark it as missed.

The calculator on the page (typed in from its script): with 3, 4 or 5 steps, each step weighs floor(75 / steps),
the remainder going one point at a time to the first steps, capped at 30 (3 steps: 25, 25, 25; 4 steps: 19, 19, 19,
18; 5 steps: 15 each). A missed step loses its weight; "The response also gets the recommendation wrong (15)" loses
15 more; "Instruction following (10) is counted as passed." Below 50 reads "Below the bar"; exactly 50 reads "Exactly
50%: too easy"; above reads "Too easy". With "Step 2 uses step 1's result (a chain)" ticked, missing step 1 also
loses step 2. Its notes:

- No step missed: "A response that gets every step right scores 100%. Mark the steps it misses."
- One step missed: "Missing one step is never enough on its own. A response has to miss at least two steps, usually
  with the recommendation, to fall below the bar."
- Two or more missed: "Missing two independent steps and the recommendation is what an accepted task looks like from
  the test responses' side."
- A chain: "Step 2 uses step 1's result, so missing step 1 also loses step 2. That is why a chain counts as one step:
  one miss costs both."

## 3. What counts as independent

Independent means getting one step wrong never makes another step wrong. Test each pair: describe a realistic solver
who gets one right and the other wrong. If getting the first right makes the second automatic, they are one step.

**Independent. A store price change.**
- Step 1: estimate the sales lift from past promotions (demand side).
- Step 2: project the margin under the new price from cost records (cost side).
- Step 3: size the competitor response from a separate store panel.

A response that misses the lift can still get the margin right.

**One step, labelled as three. A chain.**
- Estimate the price response.
- Use that estimate to set the price.
- Use that price to forecast revenue.

Miss the first and the other two fail with it. It counts as one step, whatever the labels say.

**Not two hard steps. Two catches side by side.** A duplicated file and a region reported in thousands are two things
to notice, not two analyses. Hard to notice is not the same as hard to solve.

**Label it. How to write it up.** In the Step-by-Step, label "Independent step 1", "Independent step 2", "Independent
step 3", then an optional "Combine". The recommendation and supplementary answers go in their own boxes.

## 4. What every review checks

Each failed check is named in your feedback, with your task's own figures.

- **Correct.** Every figure in your committed answer reproduces from the shipped files. Claims about what a shortcut
  gives are checked too.
- **Only one answer.** Every definition the call depends on is pinned in the prompt or a file. Pin the business
  meaning, never the method. No defensible route lands on the other side.
- **Hard enough.** Both test responses together average below 50%, and they miss the recommendation for an analytical
  reason.
- **Three or more independent steps.** At least two hard. Chains count as one. Lookups, counts and stated procedures
  are not steps.
- **Not a one-thing flip.** The deciding step is not a stated rule, a planted defect or decoy, a field reading, a
  single hidden factor or a replay. See the overused stumping strategies page.
- **Original.** Not a repeat or template of another task, yours or anyone's. Same data is allowed only when the
  question, the deciding lesson and the analysis are all very different.
- **Really uses its domain.** The hard part needs the domain's reasoning. The domain is not a backdrop for a generic
  exercise.
- **Complete package.** 10 or more usable input files in at least 2 categories, the deliverables the prompt asks for,
  a seed for anything random, and a filled Alternative Answers / Paths box.

## 5. Fix or Rebuild: how feedback reads

Every send-back opens with one of two verdicts, then names every problem with evidence, then says exactly what to do.

**Fix and resubmit.** The task is sound at its core. The feedback gives one targeted fix per problem and how to check
it worked.
- A figure that does not reproduce
- A missing seed, file or Alternatives box
- Step-by-Step labels
- A close miss where one more genuinely hard step on the data you ship would carry it

**Rebuild the task.** The problem is the core. Patching will not work, so the feedback says what to keep and gives one
or two concrete directions.
- The test responses already reach your recommendation
- A one-thing flip decides it, with no second hard step
- Fewer than three independent steps
- A repeat or template of another task

**The unpinned definition trap.** If the test responses missed only because they took the other reading of a
definition you never pinned, pinning it removes exactly what made them miss, and the task becomes too easy. The fix
is to pin the definition and add or strengthen a genuinely hard independent step. If nothing else in the task is
hard, the verdict is Rebuild.

**An example of each verdict.**

> Verdict: Fix and resubmit. The prompt names one population, but your committed answer prices a group you recount
> yourself, and the call flips between the two.
>
> What's wrong:
> 1. The population is not pinned. On the one the prompt names, your own steps give the other call ...
> 2. There is no Alternatives box, and the Step-by-Step is not split into independent steps.
> 3. Difficulty read: the test responses split, and the miss came from analysis, not the flag reading ...
>
> How to fix it:
> 1. Pick one population and state it in the prompt ...
> 2. Add an Alternatives box ... Label the independent steps.
>
> What's working: The record linkage across the three sources is strong work ...

> Verdict: Rebuild the task. The decision comes down to one pattern built into the dates, and one sentence about it
> makes the rest routine.
>
> What's wrong:
> 1. The deciding step is one hidden factor ...
> 2. Independent steps 2 and 3 look at the same pattern from two sides. That leaves two independent steps, not
>    three.
>
> How to fix it:
> (a) Keep the data package and the forecasting model.
> (b) A patch will not work, because ...
> (c) Directions: a cost decision where the size of the excess has to be estimated ...

## 6. Why tasks came back in the first drop under the new standard

First-time submissions only, not resubmissions. Most were built before December 7, so these are the easiest things to
get right now.

| Reason | Share of sent-back first-time tasks |
|---|---|
| The call depends on an unpinned definition, or a figure does not reproduce | 49% |
| The test responses already reach the recommendation | 34% |
| Repeats a task already accepted | 9% |
| Package problems (input floor, wrong files) | 6% |
| A one-thing flip decides it | 3% |

A resubmission with no changes is returned with the same result.

## 7. Before you submit

Tick these off.

1. I can name three or more independent steps, and for each pair a solver could get one right and the other wrong.
2. At least two of those steps stay hard even after someone tells you where to look.
3. Every definition the recommendation depends on is pinned in the prompt or a shipped file, and I named the business
   meaning, not the method.
4. No defensible route reaches a different recommendation, and my Alternatives box lists the valid routes and one or
   two tempting wrong ones with what rules each out.
5. I ran my own test responses on the final version, they average below 50%, and they miss the recommendation for an
   analytical reason, not a misread.
6. Every figure in my committed answer reproduces from the shipped files, with a seed stated for anything random.
7. The Step-by-Step is labelled Independent step 1, 2, 3 (and Combine), and the package has 10 or more usable files in
   at least 2 categories.
8. This is not a reskin of an example, my own earlier task or anyone else's.

---

## Example 1: FX hedges (Quantitative Finance, accepted under the December 7 standard)

### Cut the dollar hedges on two of four pension portfolios, leave the other two

Conservador and Retiro Programado are the only hedges outside their 95% ranges (3.6 and 4.4 standard errors above the
right hedge). Buy back about US$274.6m on Conservador and close all US$373.0m on Retiro Programado.

Run 1 52%, Run 2 34%, average 43%. The task is accepted because the average is below the 50% bar.

**How the task is built: 3 independent steps, 2 hard.** Each step starts from its own data and none uses another
step's result, so a response can get one right and another wrong.

1. **Hard. The right hedge, with the old hedge taken out.** Reported returns already carry the hedge that was on (Mayor
   Riesgo averaged 23.7%). Add the hedge result back to each day's return, timed against the next day's official rate
   (TRM). Answer: right hedges 1.06%, 7.04%, 11.84%, -0.25%. Short route that goes wrong: slope of reported returns
   plus today's share puts Mayor Riesgo near 4.5%, so it wrongly gets cut. Same-day timing puts it at 22.56%.
2. **Hard. How tightly the right hedge is pinned down.** The funds react over several days, so sum the slopes over a
   lead-lag window chosen from the data, with errors that allow for the autocorrelation left over. Answer: standard
   errors 0.94, 1.90, 2.63, 1.07 points. Short route that goes wrong: monthly returns throw away about 97% of the
   observations. The ranges get so wide that nothing is flagged.
3. **Lighter. What the cuts cost per year.** Price the forward premium on the December 31 book at the tenor the book
   rolls at (79 days). Answer: about 2.04% and 2.06% a year, COP 43.5 bn given up. Short route that goes wrong:
   reading the cost off five years of realized hedge losses makes the cuts look like a COP 47 bn saving.

Combine: today's shares 4.42%, 10.33%, 16.43%, 4.44% give 3.56, 1.73, 1.74 and 4.38 standard errors off the right
hedge. Only Conservador and Retiro Programado clear 1.96, so only those two are resized.

**The prompt. What it pins down:** the target (the hedge that makes 2015 to 2019 peso returns least volatile); the
test (a 95% two-sided confidence range); how the range is chosen (as tight as the record can honestly support); what
hedge share means, and that severance and voluntary funds are out. **What it leaves to the solver:** taking the old
hedge out of the returns; which exchange-rate day the returns react to; the window and the error model; how to price
the cost. These are the analysis. Naming them in the prompt would hand over the answer.

The full prompt:

> We're redoing the dollar hedges on the four mandatory pension portfolios (Conservador, Moderado, Mayor Riesgo,
> Retiro Programado) at the January investment committee, working off the books as of December 31, 2019. The only
> reason we hedge is to keep each portfolio's peso returns as steady as we can. I don't think anyone has checked in
> years whether the current sizes still do that.
>
> The committee hates moving the book on noise, so a portfolio only gets resized if its current hedge falls outside a
> 95% two-sided confidence range for the right hedge. By right hedge I mean whatever would have made that portfolio's
> peso returns least volatile over 2015 through 2019, and we want that range as tight as the 2015 through 2019 record
> can honestly support. Hedge share is the net dollars sold against pesos through FX forwards, at the December 31
> TRM, as a percent of the portfolio's value that day. Severance and voluntary funds aren't part of this, and not
> everything in the folder matters.
>
> I need to know which portfolios to resize and to what. For each of the four, give me the right hedge share with its
> confidence range, today's share, and the change in US$ millions. I also want to know what the changes cost or save
> us per year going forward, in pesos, at year-end market terms.
>
> The committee will want a short memo with the call and the reasoning. Risk will go through the numbers, so put every
> figure in a workbook they can tie back to the SFC data line by line.

**Files.** Inputs that decide the call: sfc_valoracion_fondos_pensiones_cesantias_2015.csv to _2019.csv (5 files),
sfc_formato468_forwards_fpo_2014_2019.csv, trm_historica_1991_2019.csv. Context and distractors:
sfc_formato471_opciones_otc_fpo_2010_2019.csv, sfc_formato472_swaps_irs_ccs_cds_fpo_2019h2.csv,
sfc_fondos_pensiones_voluntarias_diario_dic2019.csv, sfc_fpo_cesantias_valor_unidad_2019h2.csv,
sfc_tasas_captacion_mercado_monetario_dic2019.csv, ley_1328_2009_reforma_financiera_multifondos.pdf,
decreto_4600_2009_fondos_cesantias_portafolios.pdf. Deliverables asked for: Hedge_review_memo_Dec2019.docx,
Hedge_review_workbook_Dec2019.xlsx.

**The Alternatives box.** This is what a complete box looks like: the other valid routes with the figure each gives,
and the tempting wrong ones with what rules each out.

Valid routes, same call:

| Route | Figure |
|---|---|
| Window one day before to two after | z 3.57, 1.81, 1.87, 4.38 |
| Same day to three days after | z 3.47, 1.82, 1.84, 4.22 |
| Three days either side | z 2.93, 1.78, 1.77, 3.63 |
| Newey-West with 5 or 10 lags | Moderado 1.68 to 1.90, Mayor Riesgo 1.69 to 1.91 |
| Friday-to-Friday weekly returns | z 2.85, 1.50, 1.48, 3.62 |
| Cost priced on the 250 to 400 day lines | 2.69%, about COP 57.0 bn, still a cost |

Tempting wrong routes:
- Reported-return slope plus today's share: Mayor Riesgo near 4.5%, cut. Ruled out: it mixes the 23.7% hedge that was
  on over the window with today's.
- Monthly returns: holds all four (z 1.37, 0.95, 0.60, 1.86). Ruled out: throws away about 97% of the data, against
  "as tight as the record can honestly support".
- Same-day daily fit: Mayor Riesgo 22.57%, raised by about US$297m. Ruled out: the TRM on a date comes from the
  previous day's trading.

**How the test responses missed.**
- Run 1, 52%: measured on monthly data. Its ranges came out about 3 times too wide, so every hedge looked fine and it
  held all four. "Monthly is the record the forwards actually support."
- Run 2, 34%: used daily data but timed the hedge against the same day's exchange rate. That nearly doubled Mayor
  Riesgo's right hedge to 22.56%, so it raised that hedge by US$296.8m instead of cutting the other two.

Both missed for analytical reasons, not a misread or a planted detail. That is what the review looks for.

**The committed answer in full.**

Recommendation: Cut the hedges on Conservador and Retiro Programado, and leave Moderado and Mayor Riesgo as they are.
Conservador drops from 4.42% of the portfolio to about 1.1%, which means buying back about US$274.6 million of the
US$361.5 million sold forward. Retiro Programado's 4.44% hedge goes to zero, so all US$373.0 million comes back.
Moderado at 10.33% and Mayor Riesgo at 16.43% both fall inside their 95% ranges, so neither one moves. The cuts give
up about COP 43.5 bn a year of forward premium: they cost money, they do not save it.

Step-by-step solution:

Independent step 1: Each portfolio's right hedge, with the old hedge taken out
- From the five valuation files, take report row 305 (closing pesos and units) for the four portfolios at all four
  managers. Pool each portfolio by adding the values and weighting each manager's daily unit-value return by its
  value the day before. Turn the TRM validity ranges into a daily series.
- From Formato 468, keep the dollar-peso forwards and net dollars sold against dollars bought for each portfolio in
  each of the 61 month-end books. Carry each position across the following month and divide by portfolio value at the
  TRM to get a daily hedge share. Mayor Riesgo's averaged 23.7% over the window.
- Add the hedge back: unhedged return = reported return + the prior day's hedge share x the next day's TRM change. The
  returns confirm the timing: regressed on the hedge result timed both ways, the next-day version has t of -2.4 to
  -3.5 in every portfolio and the same-day version stays near 0.7 or below in absolute value.
- The right hedge is the sum of the slopes of unhedged returns on the TRM change of the same day and the next two
  days: Conservador 1.06%, Moderado 7.04%, Mayor Riesgo 11.84%, Retiro Programado -0.25%. Weekly Friday data gives
  0.77%, 6.46%, 11.12% and -0.77%.

Independent step 2: How tightly the right hedge can be pinned down
- Regress daily returns on TRM changes from three days before to three days after. For Moderado the slopes are -0.009
  on the same day, 0.113 on the next and -0.033 the day after.
- The four slopes outside those three days are jointly zero in every portfolio (Wald p 0.78 to 0.90), and so are days
  +3 to +5 in a longer fit (p 0.59 to 0.91). Dropping day +2 would leave out a slope with t of -3.1 to -3.7. Among
  windows that keep all three nonzero slopes, this one gives the narrowest range in every portfolio, and BIC picks it
  for all four.
- Use Newey-West errors with 7 lags, the automatic choice for about 1,820 daily observations. The residuals fail
  Ljung-Box (p of 0.0006 or less) and still correlate at lag 6 (-0.075 for Moderado, -0.080 for Mayor Riesgo, against
  a ±0.046 band).
- Standard errors: 0.94, 1.90, 2.63 and 1.07 points, so the 95% ranges are -0.79% to 2.91%, 3.32% to 10.77%, 6.69% to
  17.00% and -2.34% to 1.85%.

Independent step 3: What the resizing costs per year
- From the December 31 book, take each portfolio's short dollar forwards against pesos. Leaving out one 7-day line
  that matures on January 2, the notional-weighted median tenor is 79 days, the tenor the book rolls at.
- Premium per contract = (agreed rate / spot on the trade date - 1) / tenor in years, with the TRM in force the next
  day as the spot, weighted by dollar notional.
- Result: Conservador 2.04%, Moderado 1.97%, Mayor Riesgo 1.91%, Retiro Programado 2.06% a year.

Combine
- Today's shares at the December 31 TRM of 3,277.14: 4.42%, 10.33%, 16.43% and 4.44%.
- Standard errors off = (today's share - right hedge) / standard error: 3.56, 1.73, 1.74 and 4.38. Only Conservador and
  Retiro Programado clear 1.96.
- Change = (right hedge - today's share) x portfolio value / TRM: Conservador -US$274.6m, leaving 86.9m. Retiro
  Programado works out to -393.7m, more than the 373.0m on the book, so its hedge closes in full. Total -US$647.6m.
- Yearly cost = US$ cut x TRM x premium: COP 18.3 bn plus 25.1 bn, about 43.5 bn of forward premium given up.

Why this is the only answer: The prompt fixes the target (the hedge that would have made 2015 to 2019 peso returns
least volatile), the test (a 95% two-sided range) and how the range is chosen (as tight as the record can honestly
support). Daily data supports a much tighter range than monthly. That holds only once returns are lined up with the
TRM they actually react to, and the error model has to respect the autocorrelation that line-up leaves. Every window
and error setting the data does not reject keeps Conservador and Retiro Programado outside and Moderado and Mayor
Riesgo inside.

Key traps:
- Measuring the wrong hedge: reported returns already carry the historical hedge. Adding today's share to their slope
  makes Mayor Riesgo look 4.5 standard errors over-hedged.
- Same-day timing: the TRM in force on a date comes from the previous day's trading. One run regressed on the same
  day's TRM, nearly doubled Mayor Riesgo's right hedge to 22.56% and raised it by US$296.8 million.
- Monthly for safety: the other run chose 60 monthly returns as the honest record and got ranges too wide to flag
  anything, which is the opposite of "as tight as the record can honestly support".
- Cost from history: realized hedge results ran at -3.1% of notional a year for Conservador and -1.6% for Retiro
  Programado while the peso fell from 2,392 to 3,277. Reading the cost off those losses shows the cuts as a COP 47 bn
  "saving". At year-end terms they give up premium.

Takeaway for task authors: An estimation task is deep when the estimate and its precision each need their own piece
of real work: a confounder to strip out of the series and a timing and dependence structure to read from the data. A
run that does one well and the other badly should land on a different call. Read it as a difficulty profile, not a
template. A task that copies this chain of steps with new nouns is sent back.

---

## Example 2: Retail media (Marketing & Consumer Research, accepted under the December 7 standard)

### Sign the 2027 retail media package

The extra gross margin of $905,142 covers the $762,944 the package costs and leaves $142,198.

Run 1 18%, Run 2 18%, average 18%. The task is accepted because the average is below the 50% bar.

**How the task is built: 3 independent steps, 3 hard.** Each step starts from its own data and none uses another
step's result, so a response can get one right and another wrong.

1. **Hard. Extra units from the in-store screens.** The only comparison stores are 40 Express stores still building
   trade, growing about 2.5% a year faster before any screen went live. Give each one its own growth trend. Answer:
   +7.38%, 247,747 units a year. Short route that goes wrong: a plain before-and-after comparison counts the Express
   growth against the screens: about 180,000 units.
2. **Hard. Extra units from the loyalty club.** The trial lift is part fixed and part a share of buying (cartons
   0.0346 plus 12.2%), so model it and apply it to a full year of buying. Answer: 377,925 units a year. Short route
   that goes wrong: carrying six low-season trial months flat to a year: about 333,000 to 356,000 units.
3. **Hard. How units respond to the January price rise.** All three sizes rise together, so fit a cross-price matrix
   from the price history, where one size moved at a time. Answer: -9.3%, -8.7%, -6.8%. Short route that goes wrong:
   the revenue team's own-price elasticities say about -20% for every item.

Combine: package units 570,237, extra margin $905,142, all charges $762,944, $142,198 left: sign. Any one short route
alone still says sign ($31,600 to $79,500 left). Any two flip it (-$23,500 to -$59,500).

**The prompt. What it pins down:** the decision rule (sign only if extra margin covers what is paid, coupons
included); the 2027 basis (the 52 weeks to 28 November 2026); every member household in the club all year; how coupons
are priced and what gross margin means. **What it leaves to the solver:** the comparison group and its trend; the
shape of the club lift and how to annualize it; how sizes switch when all three prices rise. These are the analysis.
Naming them in the prompt would hand over the answer.

The full prompt:

> Hapgood wants us to sign its 2027 shopper media package, which keeps our aisle screens in its 150 Market stores and
> runs the Pipkin Soup Club for every member household. Do we sign? We sign only if the package's extra 2027 gross
> margin covers what we pay Hapgood, coupons included. I want the extra Pipkin units a year from the screens and from
> the club before the January price rise, the percentage change in our 2027 Hapgood units of each item from the
> January price rise, and the margin left after all charges.
>
> Treat 2027 like the 52 weeks to 28 November 2026 apart from the new prices and the package, with every household on
> the 30 November member file in the club all year. The package's extra units move with the price rise by the same
> percentage as our other units of that item. Price coupons at the club households' average monthly redemption rate
> in the trial. Gross margin is list price to Hapgood less our 2027 standard cost, item by item.
>
> I need a workbook showing each figure and how they add up, and a short deck with the call and a chart. All the data
> is attached.

**Files.** Inputs that decide the call: hapgood_stores.csv, hapgood_pipkin_pos_2024_2025.csv,
hapgood_pipkin_pos_2026ytd.csv, aisle_screens_golive_log.xlsx, club_trial_households.csv, cr_campaign_items_monthly.csv,
cr_other_pipkin_items_monthly.csv, club_coupon_redemptions.csv, pipkin_hapgood_item_margins_2027.xlsx,
pipkin_rgm_price_elasticities_hapgood.xlsx, hapgood_media_2027_proposal.pdf, hapgood_price_notice_SN-2026-118.pdf.
Context and distractors: competitor_price_checks_2026.csv, pipkin_tv_flights_2026.json, hapgood_data_notes.md.
Deliverables asked for: hapgood_2027_package_workbook.xlsx, hapgood_2027_package_deck.pptx.

**The Alternatives box.**

Valid routes, same call:

| Route | Figure |
|---|---|
| A common trend for the Express stores | 247,691 units |
| Half-year store-age bands | 244,383 units |
| A growth curve by store age | 251,031 to 259,458 units |
| The club fit by trial month | 379,700 units |
| Full-year buying grown to 2026, or restated to current prices | 385,100 or 367,300 units |
| A share-weighted price index | -8.3%, -7.4%, -8.1% |

Tempting wrong routes:
- Express stores with no growth term: 180,090 units. Ruled out: the pre-period trends are not parallel.
- The trial difference carried flat to 12 months: 333,400 units. Ruled out: the trial ran in the low season and the
  lift grows with buying.
- The trial percentage applied to a full year: 423,900 units. Ruled out: the lightest buyers' percentage lift is far
  above the heaviest buyers'.

**How the test responses missed.**
- Run 1, 18%: took all three short routes: no growth trend for the comparison stores, the club trial carried flat to a
  year, and the own-price elasticities. Said do not sign, $98,322 short.
- Run 2, 18%: took the same three short routes and said do not sign, $106,702 short. It tried a seasonal version of
  the club that pointed to signing, then set it aside on a reading of the coupon sentence. "the prompt-directed basis"

Both missed for analytical reasons, not a misread or a planted detail. That is what the review looks for.

**The committed answer in full.**

Recommendation: Sign the 2027 shopper media package. Its extra 2027 gross margin is $905,142, which covers the
$762,944 paid to Hapgood, coupons included, and leaves $142,198. The screens add 247,700 units a year and the club
377,900 before the price rise, which then takes 9.3% off each carton, 8.7% off the cups and 6.8% off the family pack.

Step-by-step solution:

Independent step 1: Extra units a year from the screens
- Stack the two POS layouts (strip UPC spaces, pad store numbers, parse both date formats), keep the latest send of
  each re-sent 2026 week, and leave refit weeks missing.
- All 150 Market stores went live between 2 and 18 March 2025, so the 40 Express stores are the only comparison.
  Before go-live, Express units rose about 2.5% a year against Market units.
- Fit log store-week Pipkin units on a screens-live flag, store effects, zone-by-week effects and a linear trend for
  each Express store: 0.0712 (+7.38%).
- Market units in the 52 weeks to 28 November 2026 are 3,605,551, all with screens, so extra units = units × (1 −
  e^−0.0712) = 247,747.

Independent step 2: Extra units a year from the club
- Take the 73,738 sampled households that were members before the 27 March 2025 split (36,974 CLUB, 36,764 HOLDOUT).
  Pre-trial months October 2024 to March 2025; trial months April to September 2025.
- CLUB households bought 0.0579 more cartons per household-month, rising from 0.040 in the lightest decile of
  pre-trial buying to 0.098 in the heaviest.
- Fit the decile differences against HOLDOUT trial buying: cartons 0.0346 + 12.2% of buying, cups 0.0007 + 2.8%,
  family 0.0002 + 2.9%.
- Apply to a full year of HOLDOUT buying (2.984 cartons, 1.292 cups, 1.638 family packs): 0.7795, 0.0451 and 0.0489
  extra per household a year.
- Times 432,646 households: cartons 337,262, cups 19,529, family 21,135, 377,925 in all. Split cartons by flavour on
  their 52-week shares.

Independent step 3: Change in 2027 units from the price rise
- Build zone-by-week regular prices for each size from the change log; every step in 2024 to 2026 moved one size in
  one zone.
- Fit each size's log weekly Market units on the log regular prices of all three sizes, promotion depth, the week
  after a promotion, store and week effects. Rows are units, columns prices (cartons, cups, family): −1.43, 0.25,
  0.48; 0.65, −1.64, 0.11; 0.68, 0.28, −1.52.
- Apply the matrix to the three increases (cartons $3.59 to $4.09, cups $4.09 to $4.59, family $5.19 to $5.89):
  −9.3%, −8.7%, −6.8%.

Combine
- Package units = (screens + club) × (1 + price change), item by item: 570,237.
- Extra gross margin at $1.47 to $1.50 per carton, $1.62 per cup pack and $2.09 per family pack: $905,142 (screens
  $381,202, club $523,940).
- Charges: screens $95 × 150 × 12 = $171,000; coupons 0.0590 per CLUB household-month × 12 × 432,646 = 306,399, face
  $229,799 and handling $30,640; club fee $311,505; programme $20,000. Total $762,944.
- Margin left $142,198: sign.

Why this is the only answer: Each figure is estimated from the file that identifies it. The Express stores are the
only untreated stores, so their own growth has to be modelled before they can stand in for the Market stores. The card
extracts show the club lift's shape across buyers and months, so it can be carried to a full year rather than scaled
from a low-season half. The price history moves one size at a time, so it identifies switching between sizes, which
matters because the January rise moves all three at once. With the three done properly the margin left is $142,198,
and every valid variant stays well above zero.

Key traps:
- Express stores as plain controls: New stores building trade grow about 2.5% a year faster than the Market stores,
  and a plain difference-in-differences counts that against the screens: 0.0512 in logs and about 180,000 units.
- The trial carried flat: Six low-season months times two misses both the seasonal pattern and the way the lift grows
  with buying. Both runs did this and got 354,000 to 356,000 units.
- The coupon sentence read as a units rule: The prompt prices coupons at the trial's average monthly redemption rate.
  That sets the coupon charge, not the club's extra units.
- Own-price elasticities on a joint rise: The revenue team's sheet gives about −20% for every item, but when all three
  sizes rise together, shoppers who would have switched have nowhere cheaper to go, and the fall is about half that.

Takeaway for task authors: A go or no-go call is deep when several volumes each need their own estimate, each has a
plausible short route, and the margin is set so that one shortcut alone does not flip the call. Ship the comparison
stores, the household panel and the price history that make each estimate checkable. Read it as a difficulty profile,
not a template. A task that copies this chain of steps with new nouns is sent back.

---

Project Sulfur reviewer guide. Full rules: the Guidelines, Deep reasoning and overused stumping strategies pages on
the Project Sulfur site.
