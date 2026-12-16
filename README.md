# Deep Reasoning Tasks

Lightweight, self-contained agentic workspace for building deterministic deep-reasoning analytical tasks (`task1` up),
starting from a clean slate (empty ledger, empty cards, zero cloned task history). Everything lives natively under
`.agents/` with `AGENTS.md` as the single rulebook.

Each `taskNN/` folder holds one analytical task: `prompt.txt`, the input pack under `target/` (`target.zip`), golden
deliverables under `golden/` (golden ZIP), platform answer blocks in `submission.md`, and after platform evaluation,
`runs/`.

## Quick start

```bash
python3 .agents/skills/build-pipeline/status.py                     # task board
python3 .agents/skills/build-pipeline/status.py new                 # next free task number (starts at task1)
python3 .agents/skills/fingerprint/template_check.py taskNN         # post-design anti-template gate
python3 .agents/skills/build-pipeline/gates.py taskNN --full        # all free gates + checks + verify + rebuilds
```

Workflow commands (implemented as skills under `.agents/skills/`):

```text
/draw task1 <domain> <analysis type>      # prove Level 5 core in generator/core.py, card, design note, prompt
/build task1 <domain> <analysis type>     # end-to-end intake to READY (draw, design, build, leak reader, judge)
/build resume task1                       # resume a paused build from pipeline.json
/triage-runs task1                        # grade Response 1, run Holistic Audit v6, draft Valid Stump? block, route
/holistic-check task1 [determinism]       # replay platform Holistic Audit v6 in-house
/fix-determinism task1 <finding>          # close an unpinned fork without moving the call or graded figures
/fix-rubric task1                         # concentrate rubric points on independent hard steps
/approve task1                            # mechanical sign-off before upload
/leak-check task1                         # mechanical sweeps plus isolated leak reader
```

## Layout

| Path | Purpose |
|---|---|
| `AGENTS.md` | Single rulebook: STOP rule, client bar (2026-12-07+), 3+ independent stumps doctrine, routing, gates, git |
| `.agents/agents/` | Four subagents: `stump-architect`, `determinism-judge`, `leak-reader`, `run-triage` |
| `.agents/skills/` | Stage and command skills, gates, container writers, and `stumping/references/independent-stumps-playbook.md` |
| `.agents/skills/fingerprint/cards/` | Fingerprint cards for tasks built in this repo (starts empty) |
| `.agents/skills/stumping/references/shipped-ledger.md` | Ledger of approved builds in this repo (starts empty) |
| `guidelines/` | Active client specifications (2026-12-07+ bar, Holistic Audit v6, 55 closed strategies, anti-templating ruling) |
| `taskNN/` | Task build folders created in this repository |

## Git

One branch (`main`), always pushed to `https://github.com/sathyaNEU/deep-reasoning-tasks.git`. Stage paths by name
(never `git add -A`), force-add `target.zip`, golden ZIP, and `golden/` from READY on (`git add -f`), and run
`git pull --rebase origin main` before pushing.
