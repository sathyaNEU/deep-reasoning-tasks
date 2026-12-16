#!/usr/bin/env python3
"""steps_block_check.py, the answer blocks in the form of 2026-12-07, checked before anything is pasted.

    python3 .agents/skills/submission-writeup/steps_block_check.py taskNN
    python3 .agents/skills/submission-writeup/steps_block_check.py --all

The client's guidelines of 12/07 (guidelines/client/guidelines-2026-12-07.md, sections 1, 6 and 9) run a format
check on the Step-by-Step block: it "fails with fewer than three labeled steps that each end in a result, or if a step
uses another step's result". The Critical Components block is gone and the Alternative Answers / Paths box is new.
So submission.md carries, in this order:

    ## Final Recommendation
    ## How is each model stumped?          (once both responses are saved; stump_block_check.py)
    ## Supplementary Questions
    ## Step-by-Step                        Independent step 1 ... N (N >= 3), each with numbered sub-steps and ending
                                           on a Result line; an optional Combine after the last step; no
                                           Recommendation section
    ## Alternative Answers / Paths         valid routes (up to 6, each with the figure it gives) or one line on why
                                           the method is forced; then 1 or 2 tempting wrong approaches, each with the
                                           figure and decision it produces and what rules it out

It fails when a block is missing or out of order, when submission.md still carries `## Critical Components`, when
the Step-by-Step has fewer than three `Independent step N` sections numbered from 1, when a step has no numbered
sub-step or does not end on a `Result` line, when a step names another step (a step uses another step's result;
only Combine may), when the Step-by-Step carries a Recommendation section, and when the box has no valid route and
no forced-method line, more than six valid routes, a route without a figure, no wrong approach or more than two, or
a wrong approach without a figure or without what rules it out.

It binds every build not yet submitted (DRAWING to RUNS, PAUSED and RETURNED): the client sends every earlier task
back, and all tasks must follow this form to be approved. A SUBMITTED or APPROVED build filed under the form of 11/20
meets it as WARN; a RETIRED one is skipped; a build with no submission.md yet passes. It spawns nothing and costs
nothing; gates.py runs it as the `steps` gate.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ORDER = ["final recommendation", "how is each model stumped?", "supplementary questions", "step-by-step",
         "alternative answers / paths"]
REQUIRED = ["final recommendation", "supplementary questions", "step-by-step", "alternative answers / paths"]
SHOWN = {"final recommendation": "Final Recommendation", "supplementary questions": "Supplementary Questions",
         "step-by-step": "Step-by-Step", "alternative answers / paths": "Alternative Answers / Paths"}
SOFT = ("SUBMITTED", "APPROVED")
SKIP = ("RETIRED",)
MIN_STEPS, MAX_VALID, MAX_WRONG = 3, 6, 2
LABEL = re.compile(r"^\s*(?:#{2,6}\s*|\*\*\s*)?Independent step\s+(\d+)\b(.*)$", re.I)
COMBINE = re.compile(r"^\s*(?:#{2,6}\s*|\*\*\s*)?Combine\b", re.I)
RECSEC = re.compile(r"^\s*(?:#{2,6}\s*|\*\*\s*)?(?:Final\s+)?Recommendation\s*(?:\*\*)?\s*:?\s*$", re.I)
SUB = re.compile(r"^\s*(?:\d+[.)]|[-*]\s)")
RESULT = re.compile(r"^\s*(?:\d+[.)]\s*|[-*]\s*)?(?:\*\*)?Result\b", re.I)
OTHER = re.compile(r"\b(?:independent\s+)?step\s+(\d+)\b|\bstep(\d+)\b|\bR(\d)\b", re.I)
FORCED = re.compile(r"\bforced\b|\bthe only (?:valid )?(?:method|route)\b", re.I)
VALID_HEAD = re.compile(r"\bvalid\b", re.I)
WRONG_HEAD = re.compile(r"\btempting\b|\bwrong approach|\bwould be wrong\b", re.I)
RULES = re.compile(r"\brul(?:es|ed|ing)?\s+(?:it\s+|them\s+)?out\b|\bpin\b|\bpinned\b|\bstandard practice\b|"
                   r"\bdata check\b|\bthe prompt\b|\bquoted?\b", re.I)
DIGIT = re.compile(r"\d")


def task_dir(arg):
    if os.path.isdir(arg):
        return os.path.abspath(arg)
    m = re.fullmatch(r"((?:[a-z]+_)?task\d+)", arg.strip())
    if m:
        return os.path.join(REPO, m.group(1))
    m = re.fullmatch(r"(\d+)", arg.strip())
    return os.path.join(REPO, "task%s" % m.group(1)) if m else os.path.abspath(arg)


def blocks(text):
    """[(heading lower-cased, body)] in file order, on '## ' headings only."""
    out, cur, buf = [], None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            if cur is not None:
                out.append((cur, "\n".join(buf)))
            cur, buf = m.group(1).strip().lower(), []
            for full in ("step-by-step", "alternative answers / paths"):   # "Step-by-Step Solution", "Alternative
                if cur.startswith(full.split(" /")[0]):                       # Answers" and the like
                    cur = full
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out.append((cur, "\n".join(buf)))
    return out


def steps_of(body):
    """The Step-by-Step split into its Independent step sections, the Combine section and what came before."""
    steps, combine, cur, head = [], None, None, []
    rec = []
    for line in body.splitlines():
        m = LABEL.match(line)
        if m:
            cur = {"n": int(m.group(1)), "title": m.group(2).strip(" :*#"), "lines": []}
            steps.append(cur)
            continue
        if COMBINE.match(line):
            combine = {"lines": []}
            cur = combine
            continue
        if RECSEC.match(line):
            rec.append(line.strip())
        if cur is None:
            head.append(line)
        else:
            cur["lines"].append(line)
    return steps, combine, rec


def check_steps(body):
    probs = []
    steps, combine, rec = steps_of(body)
    nums = [s["n"] for s in steps]
    if len(steps) < MIN_STEPS:
        probs.append("the Step-by-Step has %d 'Independent step N' section(s); the client's format check needs three "
                     "or more, each ending in its result" % len(steps))
    if nums and nums != list(range(1, len(nums) + 1)):
        probs.append("the steps are numbered %s; label them Independent step 1, 2, 3 in order" % nums)
    for s in steps:
        lines = [l for l in s["lines"] if l.strip()]
        if not any(SUB.match(l) for l in lines):
            probs.append("Independent step %d has no numbered sub-steps" % s["n"])
        if not lines or not RESULT.match(lines[-1]):
            probs.append("Independent step %d does not end on a 'Result:' line (its last line: %r)"
                         % (s["n"], (lines[-1].strip()[:60] if lines else "nothing")))
        others = set()
        for l in [s["title"]] + s["lines"]:
            for m in OTHER.finditer(l):
                k = int(next(g for g in m.groups() if g))
                if k != s["n"]:
                    others.add(k)
        if others:
            probs.append("Independent step %d names step %s: a step that uses another step's result fails the client's "
                         "format check (only Combine brings results together)" % (
                             s["n"], ", ".join(str(k) for k in sorted(others))))
    if rec:
        probs.append("the Step-by-Step carries a Recommendation section (%s); the recommendation has its own block"
                     % rec[0][:40])
    return probs, len(steps), combine is not None


def items(lines):
    """Numbered or bulleted entries, each with its continuation lines."""
    out, cur = [], None
    for l in lines:
        if re.match(r"^\s*(?:\d+[.)]|[-*])\s+", l):
            cur = [l.strip()]
            out.append(cur)
        elif cur is not None and l.strip() and not l.startswith("#"):
            cur.append(l.strip())
        elif not l.strip():
            cur = None
    return [" ".join(c) for c in out]


def check_box(body):
    probs = []
    lines = body.splitlines()
    vi = next((i for i, l in enumerate(lines) if VALID_HEAD.search(l) and not re.match(r"^\s*(?:\d+[.)]|[-*])\s", l)),
              None)
    wi = next((i for i, l in enumerate(lines) if WRONG_HEAD.search(l) and not re.match(r"^\s*(?:\d+[.)]|[-*])\s", l)),
              None)
    if wi is None:
        probs.append("the box has no 'Tempting wrong approaches' part (1 or 2, each with its figure, its decision and "
                     "what rules it out)")
        return probs, 0, 0, False
    valid_lines = lines[vi + 1:wi] if vi is not None and vi < wi else lines[:wi]
    forced = any(FORCED.search(l) for l in valid_lines) or (vi is not None and FORCED.search(lines[vi]))
    valid = items(valid_lines)
    wrong = items(lines[wi + 1:])
    if not valid and not forced:
        probs.append("the box lists no valid route and no line on why the method is forced")
    if len(valid) > MAX_VALID:
        probs.append("the box lists %d valid routes; the form takes up to 6" % len(valid))
    bare = [i + 1 for i, v in enumerate(valid) if not DIGIT.search(v)]
    if bare:
        probs.append("valid route(s) %s carry no figure (each states the figure it gives)" % bare)
    if not wrong:
        probs.append("the box lists no tempting wrong approach (1 or 2)")
    if len(wrong) > MAX_WRONG:
        probs.append("the box lists %d wrong approaches; the form takes 1 or 2" % len(wrong))
    for i, w in enumerate(wrong, 1):
        if not DIGIT.search(w):
            probs.append("wrong approach %d carries no figure (the figure and decision it produces)" % i)
        if not RULES.search(w):
            probs.append("wrong approach %d does not say what rules it out (a quoted line, a data check only the "
                         "golden's reading passes, or the field's standard practice)" % i)
    return probs, len(valid), len(wrong), bool(forced)


def check(d):
    status = ""
    try:
        status = str(json.load(open(os.path.join(d, "pipeline.json"), encoding="utf-8")).get("status", "")).upper()
    except Exception:
        pass
    if status in SKIP:
        return "PASS", "status %s, not checked" % status
    sub = os.path.join(d, "submission.md")
    if not os.path.exists(sub):
        return "PASS", "no submission.md yet"
    bl = blocks(open(sub, encoding="utf-8").read())
    heads = [h for h, _ in bl]
    probs = []
    if "critical components" in heads:
        probs.append("submission.md still carries '## Critical Components': the block was removed on 2026-12-07; each "
                     "step's result is stated in the Step-by-Step")
    missing = [r for r in REQUIRED if r not in heads]
    if missing:
        probs.append("missing block(s): %s" % ", ".join("'## %s'" % SHOWN[m] for m in missing))
    seen = [h for h in heads if h in ORDER]
    if seen != sorted(seen, key=ORDER.index):
        probs.append("blocks out of order (%s); the paste runs Final Recommendation, How is each model stumped?, "
                     "Supplementary Questions, Step-by-Step, Alternative Answers / Paths" % " > ".join(seen))
    nsteps, combine, nvalid, nwrong, forced = 0, False, 0, 0, False
    body = dict(bl)
    if "step-by-step" in body:
        p, nsteps, combine = check_steps(body["step-by-step"])
        probs += p
    if "alternative answers / paths" in body:
        p, nvalid, nwrong, forced = check_box(body["alternative answers / paths"])
        probs += p
    if probs:
        level = "WARN" if status in SOFT else "FAIL"
        tail = " (status %s, filed under the form of 11/20)" % status if status in SOFT else ""
        return level, "; ".join(probs) + tail
    return "PASS", "%d independent steps%s, each ending in its result; box: %s, %d wrong approach(es)" % (
        nsteps, " and a Combine" if combine else "", ("method forced" if forced and not nvalid else
                                                       "%d valid route(s)" % nvalid), nwrong)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--all":
        bad = 0
        dirs = [os.path.join(REPO, n) for n in os.listdir(REPO)
                if re.fullmatch(r"(?:[a-z]+_)?task\d+", n) and os.path.isdir(os.path.join(REPO, n))]
        dirs.sort(key=lambda p: (os.path.basename(p).split("task")[0], int(re.sub(r"\D", "", os.path.basename(p)) or 0)))
        for d in dirs:
            level, msg = check(d)
            bad += level == "FAIL"
            print("%-4s  %-10s %s" % (level, os.path.basename(d), msg[:220]))
        return 1 if bad else 0
    d = task_dir(argv[0])
    level, msg = check(d)
    print("%s  answer blocks: %s" % (level, msg))
    return 1 if level == "FAIL" else 0


def selftest():
    good = """## Final Recommendation
Renew A and B; re-tender C, rejecting the incumbent's renewal.

## Supplementary Questions
1. The figures.

## Step-by-Step
Independent step 1: Sales lift
1. Join the files.
2. Result: unit sales fell 3.2% (band 2.6% to 3.8%).

Independent step 2: Margin per unit
1. Rebuild unit cost from invoices.
2. Result: margin per unit rises from 1.84 to 2.31.

Independent step 3: Competitor response
1. Find the 22 matched stores.
2. Result: 30% of test stores were matched.

Combine
1. Step 1 and step 2 together give +0.40 per unit.

## Alternative Answers / Paths
Valid routes that reach the same answer:
1. A 10-week window gives 3.0%.
Tempting wrong approaches:
1. The standard-cost sheet gives a margin of 1.95 and a decline call; ruled out by the March date on the sheet.
"""
    cases = [
        ("a conforming paste", good, []),
        ("two steps only", good.replace("Independent step 3: Competitor response\n1. Find the 22 matched stores.\n"
                                        "2. Result: 30% of test stores were matched.\n", ""), ["three or more"]),
        ("a step naming another", good.replace("1. Rebuild unit cost from invoices.",
                                               "1. Take the lift from step 1."), ["names step 1"]),
        ("a step without a result line", good.replace("2. Result: margin per unit rises from 1.84 to 2.31.",
                                                      "2. Margin per unit rises."), ["does not end on a 'Result:'"]),
        ("critical components kept", good.replace("## Step-by-Step", "## Critical Components\n1. x\n\n## Step-by-Step"),
         ["Critical Components"]),
        ("a wrong approach with no pin", good.replace("; ruled out by the March date on the sheet", ""),
         ["what rules it out"]),
        ("no box", good[:good.index("## Alternative")], ["missing block"]),
        ("method forced", good.replace("Valid routes that reach the same answer:\n1. A 10-week window gives 3.0%.",
                                       "Valid routes: none, the method is forced by the invoice identity."), []),
    ]
    import tempfile
    ok = True
    for name, text, want in cases:
        d = tempfile.mkdtemp()
        open(os.path.join(d, "submission.md"), "w").write(text)
        json.dump({"status": "READY"}, open(os.path.join(d, "pipeline.json"), "w"))
        level, msg = check(d)
        good_case = (level == "PASS") if not want else (level == "FAIL" and all(w in msg for w in want))
        ok &= good_case
        print("  %s  %-34s %s %s" % ("PASS" if good_case else "FAIL", name, level, msg[:150]))
    print("selftest %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(selftest())
    sys.exit(main(sys.argv[1:]))
