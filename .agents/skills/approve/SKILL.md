---
name: approve
description: The author's mechanical sign-off on a built task before upload. Runs the heart and surface checks against every card and ledger row, precut and effort, the answer-block form, the leak verdict (a LEAK is refused) and the container gate, and on PASS records the approval in pipeline.json and brings the fingerprint card up to date.
argument-hint: taskNN
effort: medium
---

# /approve

The author is signing off the build in `$ARGUMENTS` before it is uploaded. Resolve a bare number or `taskN` to `taskN/`
at the repository root; if nothing is named, ask and stop. Run these in order and stop at the first failure.

1. **Heart.** `python3 .agents/skills/fingerprint/guard.py heart <task>` compares the card's `driver`,
   `driver_concrete` and `stump` with every card, lineage driver and shipped-ledger row, then runs the full
   structural check. Exit 1 is a BLOCK: relay the nearest builds and the axis to redraw. A WARN is relayed with the
   note's one-line differentiation, or its absence as a finding. An empty `stump` or `driver` is first filled from
   the note's results chain (the driver: the hardest move with the domain nouns stripped), then `guard.py validate`.
2. **Surface.** `python3 .agents/skills/fingerprint/guard.py surface <task>`. A promoted pair is a rename or a
   regeneration, not an approval.
3. **Precut and effort.** `python3 .agents/skills/stumping/precut.py <task>` exits 0 (it runs `voice-check.py` and
   `effort.py`), and `python3 .agents/skills/stumping/effort.py <task> --check-note` agrees with the note's
   `## Effort test`. A note without `## Results chain`, `## Hidden factor record` and `## Effort test` has no argued
   difficulty to approve: stop and say so.
4. **The answer blocks' form.** `python3 .agents/skills/submission-writeup/steps_block_check.py <task>` exits 0 (three
   or more `Independent step N` sections each ending on its result, none using another's, the Alternative Answers /
   Paths box), and `stump_block_check.py <task>` exits 0 once both responses are saved. The client approves only this
   form.
5. **The leak verdict.** `<task>/leak_check_report.md` exists and its verdict is not LEAK (if missing, run
   `python3 .agents/skills/leak-check/leak.py <task> --quiet`). A REVIEW passes only when every REVIEW line is
   answered in the design note; say which are not.
6. **Containers.** `python3 .agents/skills/reduce-house-fixes/scripts/audit_containers.py <task>` exits 0 on the zips to
   be uploaded; relay any FAIL with the fix route it prints (the repair is in the generator, never on the file).
7. **The judge record.** Relay `pipeline.json` `judge` (verdict and disposition) and `duplicate_check`. A build with
   no judge pass is stated plainly, not refused: the author decides.
8. **The review guide's checklist** (`guidelines/client/review-guide-2026-12-08.md`, section 7), each item relayed
   with its evidence; an item without evidence is a finding:
   1. three or more independent steps, one right and one wrong possible for every pair, each a different analysis on
      its own files: the note's `## Independent steps` and `Pair test:` (precut), corelib's "steps independent" row;
   2. two hard steps stay hard once told where to look: corelib's coded one-fact catch rows, the `## Effort test`;
   3. every definition the call depends on pinned in the prompt or a shipped file, the business meaning and not the
      method: the `## Semantic fork table` and `## Pinning list` closed (precut), the judge's population-as-named rule;
   4. no defensible route reaches another call, and the box lists the valid routes and one or two tempting wrong ones
      with what rules each out: the `steps` gate and the judge's box rule;
   5. the platform's two runs average under 50 and both miss the call for an analytical reason: owed until
      `/triage-runs`, so say so at upload and check it again at submit;
   6. every figure reproduces from the shipped files, each shortcut's included, with a seed stated for anything
      random: `figures_check.py` exit 0 and the judge's recompute;
   7. the Step-by-Step labelled Independent step 1 to N (and Combine), and 10 or more usable files in 2 or more
      categories: the `steps` gate and the input-files check (`dataset-generation`);
   8. not a reskin of an example (the handbook's 17 and the guide's two), an earlier build or anyone else's: steps 1
      and 2 above.

**On PASS:** bring the card's `answer`, `answer_source`, `spine.rows`, `deliverables`, `opening_move` and
`question_form` up to date from the submission and the prompt, then `guard.py validate <task>`; set `approved` in
`pipeline.json` to the ISO date (create the file with that one field if absent; `status` and `stage` stay); tell the
author: approved, the heart verdict line, the nearest build and its similarity.

This command commits nothing, never writes the shipped ledger, never edits the prompt, the pack or the submission,
and spawns nothing. A promoted pair is read side by side by the author: two tasks on one pattern and data structure
are duplicates.
