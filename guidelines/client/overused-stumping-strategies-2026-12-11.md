# Overused stumping strategies (client closed list, saved 2026-12-11)

Source: `https://project-sulfur.learn.joinhandshake.com/overused-stumping-strategies` (55 strategies across 6 families,
saved verbatim from the client portal on 2026-12-11). Enforced mechanically by `.agents/skills/fingerprint/skeleton.py`
and `guard.py` via `.agents/skills/fingerprint/corpus/closed_strategies.json`.

## Rules

Each card below is an analytical lesson that already decides the answer in two or more accepted tasks. **All 55
strategies are closed: none can be the deciding step of a new task.** If a task's answer only flips because of one of
these, it will be returned as a repeated lesson, even in a new domain and with new data. Use this page before you
build: pick a deciding step that is not here.

- **Same lesson means same fix.** Same mechanism and the same kind of fix counts as the same lesson. Changing the
  domain, the dataset or how the problem is detected does not make it new.
- **Supporting steps are fine, but NO independent step may rely on a closed strategy to decide that step.** Client
  clarification from James (Handshake AI, Slack, 2026-12-11): *"Each independent step is involved in the decision. Since
  each step is involved, none can be reliant upon a banned or overused strategy in deciding that specific step. You can
  integrate it into that independent step, but the determination of that step passing or not needs to come from
  something else."* In practice: none of the three independent hard steps may have a closed strategy as its deciding
  stump; a closed mechanism may appear only as secondary texture inside a step whose own passing or failing
  determination rests on a genuinely new, open lesson.
- **Stacking two of them is not new.** A task whose answer needs two strategies from this list, and nothing new, is
  still a repeat.
- **A setting used twice is closed.** Once two accepted tasks share a specific setting and decision, a third task there
  is a repeat even if its deciding step is new. **Closed so far:** wind farm direction-sector stops and their
  lost-energy calls.
- **Not on this list does not mean safe.** Some deciding steps are never accepted, however rare: a single hidden factor
  planted in the data, applying a rule the brief states, reading a field correctly, and replaying a rule with hindsight.
  Those can appear in a task, but they cannot decide it.
- **Data counts too.** Reusing data is allowed only when the task is very different. If a task analyses the same
  records as an accepted task (the same files, the same people or places in the same period, or the same public release
  on overlapping records), the question, deciding lesson and variables analysed must all be very different from that
  task. Same data with a similar question or the same lesson is a repeat. Using the same large public release on
  different records (another state, another site, another period) is fine.

Counts are accepted tasks whose deciding step uses the strategy.

---

## 1. Who ended up in the data (9 strategies, 55 accepted tasks)

1. **Units picked at an extreme fall back anyway (regression to the mean)** (9 tasks, Closed)
   - Trap: Units or periods were chosen because they were unusually bad or unusually good, so they drift back toward normal whatever you do.
   - Fix already used: Compare with units that had the same history but were not picked, or use the years before the selection as the baseline.

2. **Exposure went to the riskiest cases (confounding by indication)** (9 tasks, Closed)
   - Trap: Staff, managers or a rule sent the treatment, programme or resource to the cases they expected to do worst (or best), so treated and untreated cases differ in risk the data never records.
   - Fix already used: Use variation that was set from outside: a rotation, a leniency or placement rule, an as-if-random subset or an exogenous shift in who got it, as the source of the comparison.

3. **Today's file has lost the ones that died or left (survivorship)** (7 tasks, Closed)
   - Trap: The current export only holds units that survived: dead funds, removed questions, departed listings, claims still paying. Older periods have lost more of them.
   - Fix already used: Rebuild each period as it was known at the time (dated exports, point-in-time universe) or reweight by survival.

4. **Outcomes are hidden by the intervention itself** (7 tasks, Closed)
   - Trap: The people or lines flagged as risky were rescued, treated or audited, so their recorded outcome is the intervention, not the underlying risk.
   - Fix already used: Rebuild what would have happened without the intervention, using units it could not reach or a comparison where it did not run.

5. **Self-selection into exposure: compare a unit with itself** (7 tasks, Closed)
   - Trap: People or operators who choose the exposure differ from those who do not, so the raw gap measures who they are.
   - Fix already used: Compare the same person, operator or unit with and without the exposure.

6. **Rows are occurrences, not the people you care about** (5 tasks, Closed)
   - Trap: The data is sampled by visit, vote or notice, so frequent visitors or people listed twice count more than once.
   - Fix already used: Link records to the person and weight each record by one over its multiplicity.

7. **The treatment changes who is left to measure** (4 tasks, Closed)
   - Trap: The intervention moves people out of the group where the outcome is recorded (they switch plan, stop working, quit before the logged step), so what remains is no longer comparable across arms.
   - Fix already used: Measure everyone as assigned, following them wherever they went, or bound the effect for the selection (trimming bounds).

8. **The missing ones are different (not missing at random)** (4 tasks, Closed)
   - Trap: Units or answers without a value are dropped or filled with the average, but whether a value is missing depends on the outcome itself.
   - Fix already used: Model the missingness with its driver, estimate the missing outcomes from cases measured later, or carry the nonrespondents' weight, so totals cover everyone.

9. **Who takes the option depends on the offer (adverse selection)** (3 tasks, Closed)
   - Trap: An option, product or rule is priced on the average customer, but the people who opt in or out are the ones it favours.
   - Fix already used: Model who will take it up and price or forecast on the takers' own risk, not the average.

---

## 2. Noise and small numbers (5 strategies, 29 accepted tasks)

10. **Small units top the ranking by chance (shrinkage)** (11 tasks, Closed)
    - Trap: The raw leaders or laggards are small or noisy units. Taking them at face value picks the wrong ones.
    - Fix already used: Shrink each unit toward its expected value by its reliability (partial pooling or an area-level model).

11. **Outcomes cluster, so item-level intervals are far too narrow** (7 tasks, Closed)
    - Trap: Outcomes come in batches by facility, lender, court, video or precinct, but the interval treats every item as independent.
    - Fix already used: Resample or cluster on the unit that drives the outcome.

12. **Units vary more than the stated error, so alert bars are too tight** (4 tasks, Closed)
    - Trap: Published standard errors or binomial chance understate the real spread, and many tests are run at once, so too many units get flagged.
    - Fix already used: Measure the real dispersion from the data, widen the bar, and correct for the number of tests.

13. **A noisy explanatory variable flattens the slope** (4 tasks, Closed)
    - Trap: The variable on the right-hand side is measured with sampling or reporting noise, so the fitted slope is pulled toward zero.
    - Fix already used: Estimate how much of its variance is real (from margins of error, repeat measures or split halves) and correct the slope.

14. **Chance coincidences counted as caused (placebo baseline)** (3 tasks, Closed)
    - Trap: Events are linked by time and place, so some matches are strangers or background exposure.
    - Fix already used: Subtract a placebo baseline built by shifting the events to other days or windows.

---

## 3. Time, follow-up and timing (14 strategies, 66 accepted tasks)

15. **Follow-up is still open, so unfinished cases are not failures (censoring)** (9 tasks, Closed)
    - Trap: Many units have not had the full window yet. Counting them as non-events, or using their planned end dates, biases the rate.
    - Fix already used: Treat unfinished follow-up as censored and complete it with survival curves, by cohort where cohorts differ.

16. **Recent counts are still filling in (reporting lag)** (7 tasks, Closed)
    - Trap: The latest periods look low because reports are still arriving, and the delay differs by route or group.
    - Fix already used: Complete recent counts with delay factors estimated for each route or group.

17. **The outcome follows accumulated past exposure, not today's level** (7 tasks, Closed)
    - Trap: The harm or response builds up over time and fades slowly, or carries on after the exposure stops, so comparing the outcome with the same period's exposure misses most of the effect.
    - Fix already used: Model the build-up and decay (a stock, a decay-weighted exposure or a distributed lag) and attribute the carry-over window to the earlier exposure.

18. **The baseline had already moved (own trend or a break)** (6 tasks, Closed)
    - Trap: The comparison period does not represent where the unit was heading: it was already on its own trend, the trend had flattened, a level shift sits inside the trailing window, or the background rate changed across eras.
    - Fix already used: Build the counterfactual from each unit's own recent level and trend, or from the period after the break, not from a long-run average.

19. **Another exit ends the clock first (competing risks)** (5 tasks, Closed)
    - Trap: Early repayment, revocation or a limit stops units before the event of interest, so a single-exit model misstates lifetime totals.
    - Fix already used: Model the competing exit explicitly (survival-weighted, conditional on still being open).

20. **The outcome runs on a different clock** (5 tasks, Closed)
    - Trap: Time is measured from the wrong origin or on the wrong scale: from detection when one group detects earlier, in starts instead of running hours, by age when a calendar-wide shift hit everyone.
    - Fix already used: Test which clock the outcome actually follows (a common origin, the usage counter, the calendar period) and compare on that clock.

21. **Late entry and immortal time** (4 tasks, Closed)
    - Trap: Units only enter the data after surviving for a while (late registration, joining a register late, receiving an exposure that requires survival).
    - Fix already used: Start each unit's clock at entry into observation, or compare from a landmark among those still active.

22. **Values at a measurement limit are bounds, not numbers** (4 tasks, Closed)
    - Trap: Readings below a detection limit or timeouts at a time limit are treated as exact values or dropped.
    - Fix already used: Treat them as censored bounds.

23. **An early spike inflates the average (use the settled level)** (4 tasks, Closed)
    - Trap: A launch, policy cutover or new tool produces a burst or a learning curve, so the period average is not what will last.
    - Fix already used: Index the effect by time since exposure and read the settled level.

24. **The risk depends on time since the event, and the target sits at a different point** (4 tasks, Closed)
    - Trap: The rate changes with how long it has been since a start, a move or a lapse (high early, low later, or the reverse). A pooled rate mixes every stage, but the group being decided on is mostly at one stage, so the pooled rate overstates or understates its risk.
    - Fix already used: Estimate the rate by time since the event and apply it at the target group's own durations instead of the pooled rate.

25. **Young cohorts look different only because they are young** (3 tasks, Closed)
    - Trap: An excess in recent records looks like a lag that will clear, or a shortfall looks like it will catch up.
    - Fix already used: Compare each cohort with settled cohorts at the same age to see whether the gap really closes.

26. **Repeated exposure behaves differently from a one-off** (3 tasks, Closed)
    - Trap: The trial measured isolated exposures, but the decision is a run of repeated or consecutive ones (fatigue, carryover, saturation).
    - Fix already used: Split the effect by prior exposure and carry the target schedule through it.

27. **The easy cases get used up first** (3 tasks, Closed)
    - Trap: A trial's yield came from a one-off stock of easy cases that has now run out.
    - Fix already used: Project the future rate from the replenishment flow, not the trial's average.

28. **Purchases pulled forward from later (payback)** (2 tasks, Closed)
    - Trap: A rebate or offer creates a spike that partly borrows from later months.
    - Fix already used: Measure through the payback window and net the later shortfall.

---

## 4. Carrying an effect to a new place (7 strategies, 50 accepted tasks)

29. **The pooled effect does not transfer to a target with a different mix** (17 tasks, Closed)
    - Trap: A trial or pilot ran on one population. The effect depends on some trait (caseload, remoteness, baseline rate, tenure), and the target has a very different mix of that trait.
    - Fix already used: Estimate the effect within bands of the trait and apply each band to the target's own mix instead of carrying the average.

30. **Controls were partly treated (spillover or shared resource)** (10 tasks, Closed)
    - Trap: Treated and control units share something: chargers, a labour market, a hub, a field crew, a market. The treatment changes the controls too, so the side-by-side gap is not the effect of treating everyone.
    - Fix already used: Model the outcome on how much of each unit's neighbourhood is treated, or drop contaminated controls, and read the effect at full rollout.

31. **Gains taken from neighbours (displacement, cannibalisation, cross-border)** (7 tasks, Closed)
    - Trap: The treated unit looks better partly because nearby untreated units lost the same business, or buyers crossed a border.
    - Fix already used: Net the neighbours' loss out of the gain, and keep affected neighbours out of the comparison group.

32. **A crude gap is just composition (age or mix standardisation)** (7 tasks, Closed)
    - Trap: Two groups are compared on a raw rate, but they differ sharply in age or another composition variable.
    - Fix already used: Standardise both groups to the same composition (indirect standardisation with fine bands, or reweighting the sample to the target).

33. **Arms differ in mix because assignment odds differed by group** (4 tasks, Closed)
    - Trap: Randomisation or serving probability varied by tier, grade or segment, so the arms are not comparable as pooled.
    - Fix already used: Estimate within each assignment group and weight to the target, which often reverses the pooled sign.

34. **Where does a closed unit's demand go** (3 tasks, Closed)
    - Trap: A unit is closing and the question is how much of its demand the remaining units absorb.
    - Fix already used: Measure the diversion share from history (past closures or sold-out nights) instead of splitting it in proportion to the others' size.

35. **A fixed-count effect has to be rescaled to each unit's size** (2 tasks, Closed)
    - Trap: A past intervention removed or added a fixed number of things, but the effect is quoted as a percentage that depends on how big the unit is.
    - Fix already used: Rescale the effect to each unit's own base (business stock, job count) before applying it.

---

## 5. How it was measured or recorded (13 strategies, 96 accepted tasks)

36. **The source reads systematically high or low (calibrate on checked cases)** (26 tasks, Closed)
    - Trap: Self-reports, a planning model, a forecast or an instrument is biased against the truth, and its values are used at face value.
    - Fix already used: Measure the bias on cases where both the source and a checked value exist, and correct every reading with it (by group where the bias varies).

37. **Some groups are recorded far less completely than others** (16 tasks, Closed)
    - Trap: A count is events times the chance an event gets recorded, and that chance differs by area, channel, event type or record quality, so part of the gap between groups is recording.
    - Fix already used: Estimate each group's recording completeness from an independent source and gross it up, or compare within the same recorder, before comparing groups.

38. **The instrument changed (drift or step change)** (12 tasks, Closed)
    - Trap: A sensor, satellite or test changed partway through, so part of the trend is the measurement.
    - Fix already used: Find the break against unaffected series or arms and correct readings to one basis.

39. **Old figures are on an old basis (restate before using)** (8 tasks, Closed)
    - Trap: Past losses, costs or prices were recorded at old rates, old price levels or a cheaper valuation basis, so using them as they stand misprices today.
    - Fix already used: Restate every period to the target basis (current rates, one price date, full replacement cost, the trended level of the target year) before averaging or projecting.

40. **The survey changed, not the world** (6 tasks, Closed)
    - Trap: A redesign, a rotating panel or a recall change moves the headline: different people answered, or they were asked differently.
    - Fix already used: Bridge the two designs (first interviews only, entering panel group, contact-schedule step) before reading the change.

41. **Filled-in values hide the real pattern (imputed, allocated or placeholder values)** (5 tasks, Closed)
    - Trap: Missing answers were filled in by the publisher or the system (an allocation flag, a zero for a nil return, a placeholder value), using a rule that ignores the grouping or the change you care about, so the filled-in rows pull the comparison toward no difference or toward zero.
    - Fix already used: Identify the filled-in rows from the flags or the pattern, measure on the reported values, and reweight or value the filled-in units separately.

42. **Activity recorded where it is billed, not where people live** (4 tasks, Closed)
    - Trap: A national supplier or lab bills from one area, inflating that area's figures.
    - Fix already used: Strip the national supplier out of the local figures.

43. **A co-occurring change is tangled with the treatment** (4 tasks, Closed)
    - Trap: Something else changed at the same time as the treatment (a defect, a session order), so the contrast mixes the two.
    - Fix already used: Size the co-occurring factor on a control task or outcome it alone affects and divide it out.

44. **Recording drops as the thing being measured rises** (4 tasks, Closed)
    - Trap: Minor events go unrecorded more often exactly when the pressure you are studying is high (workload, deadlines, how often something happens), so the recorded effect is too small. The severe events are recorded whatever the pressure.
    - Fix already used: Anchor on the class that is always recorded, or model the recording rate against the same pressure, and rebuild the true counts before measuring the effect.

45. **Today's register is used as if it described the past** (4 tasks, Closed)
    - Trap: A current-state file overwrites old attributes, so each unit's status, setting or parent on the date that matters is not what the file shows now.
    - Fix already used: Rebuild the as-was state for each date from dated fields, change logs or operating data before fitting the history.

46. **Two sources that are not independent (capture-recapture)** (3 tasks, Closed)
    - Trap: Total incidence is estimated from two lists, but one list partly feeds the other.
    - Fix already used: Remove the dependent records before the two-source estimate.

47. **Seasons fall in different places (fieldwork timing)** (2 tasks, Closed)
    - Trap: Groups were surveyed or exposed in different seasons, so the comparison mixes in seasonality.
    - Fix already used: Estimate the month profile within fixed units and adjust everyone to an average month.

48. **Hindsight leaks into the evaluation** (2 tasks, Closed)
    - Trap: A rule or controller is judged with information it could not have had at the time.
    - Fix already used: Replay the rule with only what was known at each decision date. (Replay on its own can never be the deciding step.)

---

## 6. Model and method choice (7 strategies, 67 accepted tasks)

49. **The projection holds fixed something the change will move** (21 tasks, Closed)
    - Trap: The option changes an intermediate quantity (a lab value, a queue, waiting times, network load, follow-on events), but the forecast keeps it at today's level.
    - Fix already used: Carry the knock-on effects through period by period, letting the intermediate respond.

50. **A straight line or an average misprices the margin** (18 tasks, Closed)
    - Trap: The response bends (diminishing returns, a threshold, a power law, a rising cost curve), but one slope or a per-unit average is used to value the extra unit.
    - Fix already used: Fit the shape and value each change at its own point on the curve.

51. **Credit only what would not have happened anyway** (9 tasks, Closed)
    - Trap: A new tool, push or rule is credited with every outcome it touches, but some would have happened without it (an existing rule already catches them, the user was coming back anyway).
    - Fix already used: Build the without-it baseline and credit only the excess over it.

52. **Extrapolating past the range the data has seen** (6 tasks, Closed)
    - Trap: The decision sits beyond the observed range (heavier load, hotter days, deeper discounts), and a fit from inside that range is stretched to it.
    - Fix already used: Learn the shape at that range from units or periods that reached it, corrected for what else differs there.

53. **Things assumed independent move together (correlation or interaction)** (5 tasks, Closed)
    - Trap: Two quantities, risks or treatments are modelled separately and added up, but they rise and fall together or only matter in combination.
    - Fix already used: Measure the joint behaviour on linked cases and model it: the correlation, the interaction term or the shared shock.

54. **Scored on the same data used to choose it** (4 tasks, Closed)
    - Trap: Items, pairs or prompts were picked or tuned on one set of data, and their performance is reported on that same data or on data the tuning leaked into.
    - Fix already used: Score on genuinely held-out data: a later period, a split sample, or units the tuning never touched.

55. **The aggregate trend hides a changing mix (project each segment or vintage)** (4 tasks, Closed)
    - Trap: A total, average or growth rate is carried forward although the mix underneath it is shifting: new stock behaves unlike old, recent entrants differ from the stock, or one segment grows on its own path.
    - Fix already used: Project each segment, cohort or vintage on its own path (or price on recent entrants only) and add them back up.
