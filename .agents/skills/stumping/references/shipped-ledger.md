# Shipped ledger

Approved builds in this repository, one row each, and nothing else: no returned, retired, or in-flight builds. A build
gets its row the day the author reports its approval. Identity (domain, gap, pattern, driver, lineage, shell) lives on
the build's fingerprint card (`../../fingerprint/cards/taskNN.json`), and the approved round's runs and review live in
`sulfur-record.md`.

**Format (parsed).** `fingerprint/clone/fingerprint.py` (`parse_ledger`) reads every line starting with `|` whose
first cell starts with a task number or prefixed task ID (`task1`) and maps the first ten cells by position: task,
status, domain, objective, gap, pattern, mechanism, calibration, artifact, decision. Later cells are for readers.
`guard.py` reads each task's status through it, keyed to the build's card, and adds each row's text to the heart
check's corpus. Keep bare task numbers as digits (`1`, not `task1`), no pipe inside a cell, and the word `approved` in
the status cell. Dates are ISO `YYYY-MM-DD` or `MM-DD`; Cal and Art are the card's calibration organ and context
artifact; Decision is the approved call.

## Approved builds

| Task | Status | Domain | Objective | Gap | Pattern | Stump mechanism | Cal | Art | Decision | Approval |
|---|---|---|---|---|---|---|---|---|---|---|
