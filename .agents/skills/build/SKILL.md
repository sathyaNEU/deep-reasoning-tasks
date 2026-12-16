---
name: build
description: Build one Sulfur task end to end, or resume one from its pipeline.json. The stump-architect designs the core (intake, draw, design) unless /draw did, then this thread executes the Build brief (the pack, the goldens, the answer blocks), runs the leak reader and the determinism judge together and takes the build to READY.
argument-hint: taskNN <domain> <analysis type> [starter kit path] | new <domain> <analysis type> | resume taskNN | taskNN from <stage>
model: opus
effort: high
---

# /build

Run the pipeline for `$ARGUMENTS`. Invoke `build-pipeline` first: the stages, gates, effort, commits, `pipeline.json`
and re-rooting are its business. The bar and the banned designs are in `AGENTS.md`.

- `taskNN <domain> <analysis type>`: the number (`status.py new` gives the next free one), the assigned domain (one of
  the 27, as its vocab key) and analysis type (one of the nine, the card's `objective`); a claimed starter kit's path
  becomes the pack's spine candidate. `new <domain> <analysis type>` takes the next free number.
- `resume taskNN` or `taskNN from <stage>`: read `pipeline.json` (`status`, `stage`, `resume`), the note's
  `## Tried and rejected` and `runs/`, re-check that stage's gate, and continue. The frontmatter's model and effort hold
  only for this turn, so a build is always continued this way, never with a bare reply.
- A build back from the platform goes to `/triage-runs`; a landed call returns as `/build taskNN from 2`.

**Run the stages in order**, each stage's skills invoked before its work and each left only when its gate holds.

1. **Stages 0 to 2 are the architect's.** Unless a note with its Stump core and Build brief passes `precut.py` and
   `template_check.py`, spawn one `stump-architect` (this command licenses it) with the number, the domain, the analysis
   type, any starter kit and, for a re-root, the paths of `runs/` and the reviews; do no design work while it runs. On
   its return run `python3 .agents/skills/fingerprint/template_check.py taskNN`, `precut.py taskNN`, and
   `python3 taskNN/generator/core.py` (**all three exit 0, 0 BLOCK**, or resume the architect immediately with the
   blocking output; never enter Stage 3 on a templated or cloned structure), show the draw in ten lines, commit
   `DRAWN (taskNN)` and carry on without stopping. A build `/draw` designed starts at stage 3 only after
   `template_check.py taskNN` exits 0.
2. **The brief is executed, not improved.** Read `## Stump core` and `## Build brief` first. The generator imports the
   world from `core.py` and adds the organisation's systems, the files, the mess and the documents. If the cut pack
   breaks a core assertion, a route lands on the wrong side of its line, a member turns forced, or settling a fork
   needs a sentence that names a result's work, stop and resume the architect (`SendMessage`, or a new one briefed
   with the note and the failing figure). Never widen a margin, narrow a rival, file a method or add an effect.
3. **Stage 3** ends when `python3 .agents/skills/build-pipeline/gates.py taskNN --full` is green and the realism sweep
   is done.
4. **Stage 4** spawns `leak-reader` and `determinism-judge` (determinism mode) in one message, in the background; this
   command licenses both. Meanwhile bring the card current and write the pre-ship check. Fix every finding in one
   generator pass; re-judge only when a fix moved a graded figure, the prompt or the pack.
5. **Stage 5.** `gates.py taskNN` on the final cut; cut `target.zip` and the golden ZIP (exactly the requested files),
   run `audit_containers.py taskNN` on them and stop on any FAIL; set `READY`, commit `READY (taskNN): <call>`, push.

Pack, golden and block repairs run in this thread; core repairs go to the architect. Spawn a fresh build agent only
near the context limit, briefed with `pipeline.json`, the note and the findings. Write `pipeline.json` at every stage
boundary. A blocker is removed in this session, never left as a pause. Create no file the skills do not name.

**Report at READY**: the call; each independent step with its hurried figure against the golden; the effort test and
its largest single hint; the leak line; the duplicate line (heart verdict, nearest build); the judge's verdict; the
pair estimate; the paths of `prompt.txt`, `target.zip` and the golden ZIP; the answer blocks ready to paste. Then the
author's next step: rewrite the prompt in their own words (`voice-check.py taskNN --rewrite`), upload it with
`target.zip`, generate the two runs and run `/triage-runs taskNN`.
