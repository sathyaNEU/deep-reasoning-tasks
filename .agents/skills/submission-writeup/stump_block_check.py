#!/usr/bin/env python3
"""stump_block_check.py, the form's stump question is answered in the paste as soon as the runs are back.

    python3 .agents/skills/submission-writeup/stump_block_check.py taskNN
    python3 .agents/skills/submission-writeup/stump_block_check.py --all

The submission form asks "How is each model stumped?" (the "Valid Stump?" field) and the answer is mandatory. The
client's guidelines of 12/07 (section 8) ask three things for each hard step the runs missed: where it fails (which
step the run got wrong and what it did instead), why it's fair (where the evidence sits and why a careful analyst
would find it) and why it takes reasoning (the analysis needed, and why it stays hard once you know where to look).
Once both responses are saved (runs/run1.md and runs/run2.md, or response1.md and response2.md), submission.md
carries `## How is each model stumped?` as the very next block after `## Final Recommendation`, before the scores are
in and whatever the route. It fails when:
- one response is on file without the other;
- both are on file and the block is missing, repeated, or anywhere but directly after the Final Recommendation;
- the block does not take both responses by name (Response 1, Response 2) or runs under 250 words;
- the block names no hard step by its Step-by-Step label (Independent step N), or lacks any of the three parts
  ("Where it fails", "Why it's fair", "Why it takes reasoning");
- a quoted phrase in it is in neither saved response, the prompt nor the generator's own text (a block left over
  from an earlier pair, or a quote typed from memory).
It binds from the moment the pair is saved: /triage-runs saves both responses and sets pipeline.json `status`
`RUNS` in the same step, scores or no scores, and from RUNS on every failure above is a FAIL, except that a
SUBMITTED build whose block predates the per-step form (2026-12-07) meets the step and part checks as WARN.
Responses on file at an earlier status (DRAWING to READY) are a WARN: either they are the current pack's pair and
the status and the block are owed now, or they are an earlier cut's pair, archived under another name or recorded
in `runs.void`. A pair recorded void passes. An APPROVED or RETURNED build without the block is a WARN (it went in
before the block was required). It passes with no response on file (the block is written from the runs, never
before them). It spawns nothing and costs nothing; gates.py runs it as the `stump` gate.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
HEAD = "How is each model stumped?"
QUOTE = re.compile(r"\"([^\"\n]{12,}?)\"|“([^”\n]{12,}?)”")
PAIRS = [("run1.md", "run2.md"), ("response1.md", "response2.md"), ("response_1.md", "response_2.md")]
BOUND = ("RUNS", "SUBMITTED")
STEP = re.compile(r"\bIndependent step\s+\d+\b", re.I)
PARTS = [("Where it fails", re.compile(r"where it fails", re.I)),
         ("Why it's fair", re.compile(r"why it(?:'|’)?s fair|why it is fair", re.I)),
         ("Why it takes reasoning", re.compile(r"why it takes (?:deep )?reasoning", re.I))]
AFTER = ("APPROVED", "RETURNED")


def task_dir(arg):
    if os.path.isdir(arg):
        return os.path.abspath(arg)
    m = re.fullmatch(r"((?:[a-z]+_)?task\d+)", arg.strip())
    if m:
        return os.path.join(REPO, m.group(1))
    m = re.fullmatch(r"(\d+)", arg.strip())
    return os.path.join(REPO, "task%s" % m.group(1)) if m else os.path.abspath(arg)


def norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'")).strip()


def find_runs(d):
    rdir = os.path.join(d, "runs")
    try:
        pj = json.load(open(os.path.join(d, "pipeline.json"), encoding="utf-8"))
        rj = pj.get("runs") or {}
        files = rj.get("files") or []
        if isinstance(files, list) and files:
            paths = [os.path.join(d, f) for f in files[:2]]
            have = [os.path.exists(p) for p in paths]
            if len(paths) == 1:
                return paths, have, True
            return paths, have, False
    except Exception:
        pass
    for a, b in PAIRS:
        pa, pb = os.path.join(rdir, a), os.path.join(rdir, b)
        if os.path.exists(pa) and os.path.exists(pb):
            return [pa, pb], [True, True], False
        if os.path.exists(pa):
            return [pa], [True], True
        if os.path.exists(pb):
            return [pa, pb], [False, True], False
    return [os.path.join(rdir, "run1.md")], [False], True


def check(d):
    runs, have, single = find_runs(d)
    if not any(have):
        return "PASS", "no response on file yet; the block is written once Response 1 is saved"
    status, void, has_active_files = "", None, False
    try:
        pj = json.load(open(os.path.join(d, "pipeline.json"), encoding="utf-8"))
        rj = pj.get("runs") or {}
        status, void = str(pj.get("status", "")).upper(), rj.get("void")
        has_active_files = bool(rj.get("files"))
        if rj.get("single_response") is True:
            single = True
    except Exception:
        pass
    if void and not has_active_files:
        return "PASS", "the run(s) on file are recorded void in pipeline.json (%s)" % str(void)[:90]
    if status not in BOUND + AFTER:
        return "WARN", ("response(s) are on file at status %s: if they are the current pack's run(s), set status RUNS "
                        "and write the block now; if an earlier cut's, archive them or record runs.void"
                        % (status or "unknown"))
    level, msg = content(d, runs, have, single=single)
    if level == "SHAPE":
        level = "WARN" if status in ("SUBMITTED",) + AFTER else "FAIL"
        if level == "WARN":
            msg += " (status %s, filed before the per-step form of 2026-12-07)" % status
    if level == "FAIL" and status in AFTER:
        return "WARN", "%s (status %s, filed before the block was required)" % (msg, status)
    return level, msg


def content(d, runs, have, single=False):
    if single:
        if not have[0]:
            return "FAIL", "single-response mode is set but %s is missing" % os.path.basename(runs[0])
    elif not all(have):
        return "FAIL", "only %s is on file; save both responses verbatim before the block" % (
            os.path.basename(runs[0]) if have[0] else os.path.basename(runs[1]))
    sub = os.path.join(d, "submission.md")
    if not os.path.exists(sub):
        return "FAIL", "responses are on file and there is no submission.md"
    text = open(sub, encoding="utf-8").read()
    heads = re.findall(r"^## (.+?)\s*$", text, re.M)
    if heads.count(HEAD) != 1:
        return "FAIL", "responses are on file and submission.md has %d '## %s' blocks (one is mandatory)" % (
            heads.count(HEAD), HEAD)
    if "Final Recommendation" not in heads:
        return "FAIL", "submission.md has no '## Final Recommendation'"
    i = heads.index("Final Recommendation")
    if i + 1 >= len(heads) or heads[i + 1] != HEAD:
        return "FAIL", "'## %s' must come directly after '## Final Recommendation' (it follows '## %s')" % (
            HEAD, heads[heads.index(HEAD) - 1] if heads.index(HEAD) else "nothing")
    block = re.search(r"^## " + re.escape(HEAD) + r"\s*$(.*?)(?=^## |\Z)", text, re.M | re.S).group(1)
    words = len(block.split())
    req_names = ("Response 1",) if single else ("Response 1", "Response 2")
    missing_names = [n for n in req_names if n not in block]
    if missing_names:
        return "FAIL", "the block does not take %s by name" % " and ".join(missing_names)
    if words < 250:
        return "FAIL", "the block runs %d words; each response, the fairness and the rigour take a paragraph" % words
    shape = []
    if not STEP.search(block):
        shape.append("names no hard step by its Step-by-Step label (Independent step N)")
    lack = [name for name, rx in PARTS if not rx.search(block)]
    if lack:
        shape.append("lacks %s (the form asks three things for each hard step the runs missed)" % ", ".join(lack))
    if shape:
        return "SHAPE", "the block " + "; ".join(shape)
    present_runs = [p for p, ok in zip(runs, have) if ok]
    hay = [norm(open(p, encoding="utf-8").read()) for p in present_runs]
    extra = [os.path.join(d, "prompt.txt")] + sorted(glob.glob(os.path.join(d, "generator", "*.py")))
    hay += [norm(open(p, encoding="utf-8", errors="ignore").read()) for p in extra if os.path.exists(p)]
    stale = []
    for m in QUOTE.finditer(block):
        q = m.group(1) or m.group(2)
        for seg in re.split(r"\s*(?:\.\.\.|…)\s*", q):
            seg = norm(seg).strip(" .,;:")
            if len(seg) >= 12 and not any(seg in h for h in hay):
                stale.append(seg[:70])
    if stale:
        return "FAIL", "%d quoted phrase(s) in the block are in neither response, the prompt nor the generator: %s" % (
            len(stale), "; ".join(repr(s) for s in stale[:3]))
    who = "Response 1 by name (single-response mode)" if single else "both responses by name"
    return "PASS", ("the block follows the Final Recommendation, %d words, %s, %d hard step(s) "
                    "named with the three parts, every quote found" % (words, who, len(set(
                        m.group(0).lower() for m in STEP.finditer(block)))))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--all":
        bad = 0
        dirs = [os.path.join(REPO, n) for n in os.listdir(REPO)
                if re.fullmatch(r"(?:[a-z]+_)?task\d+", n) and os.path.isdir(os.path.join(REPO, n))]
        dirs.sort(key=lambda p: (0 if os.path.basename(p).startswith("task") else 1,
                                 os.path.basename(p).split("task")[0], int(re.sub(r"\D", "", os.path.basename(p)) or 0)))
        for d in dirs:
            level, msg = check(d)
            bad += level == "FAIL"
            print("%-4s  %-10s %s" % (level, os.path.basename(d), msg))
        return 1 if bad else 0
    d = task_dir(argv[0])
    level, msg = check(d)
    print("%s  stump block: %s" % (level, msg))
    return 1 if level == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
