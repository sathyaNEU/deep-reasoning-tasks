# The judge's holistic mode against platform audits

The `determinism-judge` replays the platform's Holistic Audit v6
(`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`). This file records blind in-house replays beside
platform audit verdicts once tasks in this repository receive platform audit feedback, so in-house verdicts can be
calibrated against real platform rulings.

## Record

| Cut | Platform audit | In-house replay | Agreement |
|---|---|---|---|

## Calibration principles

- **Unpinned forks taken by runs are caught reliably.** When a run adopts a defensible alternative with nothing quoted
  against it in the prompt or governing documents, both the in-house replay and the platform audit flag `not_pinned`.
- **Be stricter than data-only refutations on definitional forks.** The audit's Part B states that "learnable from the
  data is not enough on its own", and a reading a run justifies from a document's wording is strong evidence for
  `unstated`. Whenever a run could reasonably read a governing document's wording two ways (for example, planned dates
  versus realised adoption), treat an in-house `forced` call as a review risk and pin the business definition cleanly
  in plain operational wording before submission.
- **Keep code-verified refutations quantitative.** Every methodological rival ruled out by the data must be backed by
  reproducible figures computed directly from the shipped files.
