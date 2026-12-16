# Batch 5 announcement (Project Sulfur channel), read 2026-12-07

Kept verbatim as posted to the project channel by the project lead (Vincent, Handshake AI) at 10:18 PM and pasted by
the author on 2026-12-07. It sits beside `guidelines-2026-12-07.md` (the Guidelines page it points to, "What changed
on December 7, 2026") and governs where it is newer than a skill. The links in the post (the Tasking Hub, the Starter
Kits, the task tracker) were not pasted; the Guidelines page's navigation lists a "Begin here: Starter kits" page,
which is not yet filed here. Every earlier task is reviewed and sent back by the end of 2026-12-08, and every task
must follow this spec to be approved.

---

@channel The project will be unpaused shortly.

You will use this Tasking Hub for claiming tasks. This is the best way to make sure you're not reusing someone else's
starter kit. Every Starter Kit can only be used once, so do not mess this up.

- You can find all Starter Kits here and download them for your task.
- You can find the task tracker here to see the status of your task.
- The pay is still $800/approved task.

The key changes are these:

- **The bar is now 50%.** Your two model runs must average below 50%.
- **One recommendation, three or more independent steps.** Your task still has one main recommendation, but it must
  be fed by at least three independent steps (chains of analysis), and at least two of them must be hard enough to
  stump the model on their own. Independent means no step uses another step's result. Example: for a price change,
  one step estimates the sales lift and another projects the margin, so a model that gets the lift wrong can still
  get the margin right.
- **How points are split.** The steps share about 75% of the points, split roughly equally with more on harder
  steps, and no step can be worth more than 30%. The final recommendation is worth 15%, and basic instruction
  following about 10%. In practice, the model has to go wrong on two steps to land under the bar.
- **Step-by-Step format.** Label your path "Independent step 1", "Independent step 2", "Independent step 3" (and more
  if you have them), each ending in its result. A "Combine" section is optional. A QC check now runs on this block to
  make sure you're doing it correctly.
- **Critical Components has been removed.**
- **New Alternative Answers / Paths box.** List any other valid ways to reach your answer (or say why the method is
  forced), plus 1 or 2 tempting approaches that would be wrong and what rules each out. If another reasonable route
  reaches a different recommendation, pin the definition in your prompt so only one answer stands.
- **New in-task check: Holistic audit v6.** It now ends with a table of every rubric criterion and whether each run
  passed it, so you can see exactly what stumped the model and what didn't.
- **New domains.** Six new Business Operations and Finance domains: Supply Chain & Logistics; Accounting, Audit &
  Compliance; Property & Real Estate Management; Purchasing & Procurement; Project & Administrative Operations; and
  Retail Store Operations.

Everything is on the Guidelines page under "What changed on December 7, 2026", including a diagram of how the points
are shaped. All previous tasks have been reviewed already and will be sent back by EoD tomorrow. All tasks must
follow this spec to be approved.
