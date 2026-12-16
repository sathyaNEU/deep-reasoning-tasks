# Run record

The platform rounds of approved builds in this repository (`shipped-ledger.md`), one row each for the approved
architecture. A build's row is written at its `APPROVED` commit from the triage `/triage-runs` left in `pipeline.json`
`runs.history` (`build-pipeline`, Stage 6). Only real platform measurements go here; an in-house estimate never gets a
row.

**Columns.** task and architecture; date (ISO); subdomain; analysis type; answer shape; weight and chain signature (the
areas of the results in order); run 1 score and its first-wrong-step class; run 2 score and its class (or `n/a` in
single-response mode); the average; the counterfactual average; the triage verdict; and the review result.

| Task | Date | Subdomain | Analysis type | Shape | Weight and chain | Run 1 | Run 1 class | Run 2 | Run 2 class | Avg | CF avg | Verdict | Review |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
