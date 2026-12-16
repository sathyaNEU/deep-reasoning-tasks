#!/usr/bin/env python3
"""holistic.py, the platform's Holistic Audit v6 filled from one task folder, in a workspace of its own.

    python3 .agents/skills/determinism-check/holistic.py taskNN                      # holistic mode (both runs saved)
    python3 .agents/skills/determinism-check/holistic.py taskNN --mode determinism   # stage 4, before the runs
    python3 .agents/skills/determinism-check/holistic.py taskNN --out /path/to/empty/dir
    python3 .agents/skills/determinism-check/holistic.py taskNN --check                 # the inputs only, no workspace

The v6 text is the client's (guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md, the platform's
blocking in-task check from 2026-12-07) and is never retyped: this script cuts the system prompt out of that file
(from its "# Holistic Audit v6" line to the line before "What the result means") and fills its {{variables}} the way
the platform does, from prompt.txt, a fresh unzip of target.zip, the answer fields of submission.md (Final
Recommendation, Supplementary Questions, Step-by-Step and Alternative Answers / Paths; never the Tags or the stump
answer) and, in holistic mode, both saved responses with the files each run produced. The golden deliverables are
never copied: the audit does not receive them. An empty or missing Alternative Answers / Paths block fills
"(empty)" with a WARN, because the audit records that as a must-fix, not a fail.

Holistic mode fills the whole audit (the task contract to the rubric example). Determinism mode, for the
pre-platform pass, keeps the audit's opening and task contract, Step 0, Part A and Part B and leaves the runs out, so
Part B's reading of the runs and its convention check wait for the holistic pass.

The workspace holds inputs/ (the pack as the solver gets it), run1_files/ and run2_files/ (holistic mode), work/
(empty, for the auditor's scripts), audit_prompt.md (the filled audit) and manifest.json (what was supplied, with
md5s, so a verdict is scoped to the cut it saw). It spawns nothing and costs nothing; the determinism-judge agent
runs the audit on it and writes runs/holistic_check_v6.md (holistic mode) or determinism_check_report.md.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CLIENT = os.path.join(REPO, "guidelines", "client", "quality-checks", "holistic-audit-v6-2026-12-07.md")
START = "# Holistic Audit v6 (agentic, with rubric)"
END = "What the result means"
FIELDS = [  # placeholder, the submission.md heading it comes from
    ("final_recommendation", "final recommendation"),
    ("supplementary_answers", "supplementary questions"),
    ("step_by_step_solution", "step-by-step"),
    ("alternatives", "alternative answers"),
]
OPTIONAL = {"alternatives": "(empty)"}   # v6: an empty box is a must-fix, never a Step 0 fail
PAIRS = [("run1.md", "run2.md"), ("response1.md", "response2.md"), ("response_1.md", "response_2.md")]


def die(msg):
    print("holistic.py: %s" % msg)
    sys.exit(2)


def task_dir(arg):
    if os.path.isdir(arg):
        return os.path.abspath(arg)
    m = re.fullmatch(r"((?:[a-z]+_)?task\d+)", arg.strip())
    if m:
        return os.path.join(REPO, m.group(1))
    m = re.fullmatch(r"(\d+)", arg.strip())
    return os.path.join(REPO, "task%s" % m.group(1)) if m else os.path.abspath(arg)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def template():
    lines = open(CLIENT, encoding="utf-8").read().splitlines()
    try:
        a = lines.index(START)
        b = lines.index(END, a)
    except ValueError:
        die("the v6 markers (%r ... %r) are not in %s" % (START, END, CLIENT))
    text = "\n".join(lines[a:b]).rstrip() + "\n"
    for name in ["prompt", "input_files"] + [f for f, _ in FIELDS] + [
            "response_1", "response_1_files", "response_2", "response_2_files"]:
        if "{{%s}}" % name not in text:
            die("the v6 template has no {{%s}}" % name)
    return text


def determinism_cut(text):
    """The audit's opening, Step 0, Part A and Part B, with the runs left out (the pre-platform pass)."""
    runs = text.index("## Model runs")
    step0 = text.index("## Step 0")
    partc = text.index("## Part C")
    note = ("## Model runs\n"
            "None yet: this is the pre-platform pass, run before the platform generates the two responses. Part B "
            "step 3's reading of the runs and step 5's convention check wait for the holistic pass; every other step "
            "of Step 0, Part A and Part B applies in full.\n\n")
    return text[:runs] + note + text[step0:partc].rstrip() + "\n"


def blocks(path):
    """The submission.md sections by their '## ' heading, lower-cased."""
    out, cur, buf = {}, None, []
    for line in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            cur, buf = m.group(1).strip().lower(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out


def field(secs, want):
    for name, body in secs.items():
        if name.startswith(want):
            return name, body
    return None, ""


def strip_house_header(text):
    """A saved response may open on the house's own comment line (who pasted it, when); the platform's text follows."""
    return re.sub(r"\A(\s*<!--.*?-->\s*)+", "", text, flags=re.S).strip()


def find_pair(d):
    runs = os.path.join(d, "runs")
    try:
        rj = json.load(open(os.path.join(d, "pipeline.json"))).get("runs") or {}
        files = rj.get("files") or []
        if len(files) == 2 and all(os.path.isfile(os.path.join(d, f)) for f in files):
            return [os.path.join(d, f) for f in files], "pipeline.json runs.files"
        if len(files) == 1 and os.path.isfile(os.path.join(d, files[0])):
            return [os.path.join(d, files[0])], "pipeline.json runs.files (single response)"
    except Exception:
        pass
    for a, b in PAIRS:
        pa, pb = os.path.join(runs, a), os.path.join(runs, b)
        if os.path.isfile(pa) and os.path.isfile(pb):
            return [pa, pb], "runs/%s and runs/%s" % (a, b)
        if os.path.isfile(pa):
            return [pa], "runs/%s (single response)" % a
    return None, None


def safe_unzip(zpath, dest):
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            name = info.filename
            if name.startswith("/") or ".." in name.split("/"):
                die("target.zip holds an unsafe path: %s" % name)
        z.extractall(dest)


def listing(root, base):
    rows = []
    for r, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            rows.append((os.path.relpath(p, base), os.path.getsize(p)))
    rows.sort()
    return rows


def human(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "bytes" else ("%.1f %s" % (n, unit))
        n /= 1024.0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task")
    ap.add_argument("--mode", choices=("holistic", "determinism"), default="holistic")
    ap.add_argument("--out", help="an empty directory for the workspace (default: a new temporary one)")
    ap.add_argument("--check", action="store_true",
                    help="check the inputs the audit needs (the four blocks, the pair, a readable target.zip) and exit")
    a = ap.parse_args(argv)

    d = task_dir(a.task)
    t = os.path.basename(d)
    for need in ("prompt.txt", "target.zip", "submission.md"):
        if not os.path.isfile(os.path.join(d, need)):
            die("%s has no %s" % (t, need))

    secs = blocks(os.path.join(d, "submission.md"))
    fill = {"prompt": open(os.path.join(d, "prompt.txt"), encoding="utf-8").read().strip()}
    used, notes = [], []
    for key, want in FIELDS:
        name, body = field(secs, want)
        if not name or not body:
            if key in OPTIONAL:
                fill[key] = OPTIONAL[key]
                notes.append("WARN        submission.md has no '## Alternative Answers / Paths' block with text: the "
                             "audit fills it as (empty) and records a must-fix (valid routes with their figures, or why "
                             "the method is forced, and 1 or 2 tempting wrong approaches with what rules each out)")
                continue
            die("submission.md has no '## %s' block with text (the audit's Step 0 would fail: NO GOLDEN)" % want)
        fill[key] = body
        used.append(name)
    if "critical components" in secs:
        notes.append("WARN        submission.md still carries '## Critical Components': the block was removed from the "
                     "form on 2026-12-07 and the audit never receives it; state each step's result in the Step-by-Step")
    if not re.search(r"(?im)^\s*(?:#+\s*|\*\*)?independent step 1\b", fill.get("step_by_step_solution", "")):
        notes.append("WARN        the Step-by-Step has no 'Independent step 1' label: the audit maps the steps itself "
                     "and records a must-fix (stump_block_check.py, the steps format gate, fails it)")
    left_out = [n for n in secs if n not in used]

    pair, where = (None, None)
    if a.mode == "holistic":
        pair, where = find_pair(d)
        if not pair:
            die("%s has no saved pair under runs/ (run1.md and run2.md, or response1.md and response2.md); the "
                "holistic pass needs both responses, and the pre-platform pass is --mode determinism" % t)

    # the audit replays the platform's only if prompt.txt is the prompt the author uploaded (their rewrite)
    try:
        rewritten = json.load(open(os.path.join(d, "pipeline.json"))).get("prompt_rewritten")
    except Exception:
        rewritten = None
    warn = ("WARN        pipeline.json does not record prompt_rewritten: check that prompt.txt is the prompt the "
            "author uploaded, or the audit reads the draft") if a.mode == "holistic" and not rewritten else ""

    if a.check:
        with zipfile.ZipFile(os.path.join(d, "target.zip")) as z:
            bad = z.testzip()
            n = sum(1 for i in z.infolist() if not i.is_dir())
        if bad:
            die("target.zip is damaged at %s" % bad)
        print("CHECK PASS  %s, %s mode: %d files in target.zip; answer fields %s; left out: %s%s" % (
            t, a.mode, n, ", ".join(used), ", ".join(left_out) or "nothing",
            ("; pair from %s" % where) if pair else ""))
        if warn:
            print(warn)
        for n in notes:
            print(n)
        return 0

    if a.out:
        ws = os.path.abspath(a.out)
        if os.path.exists(ws) and os.listdir(ws):
            die("--out %s is not empty" % ws)
        os.makedirs(ws, exist_ok=True)
    else:
        ws = tempfile.mkdtemp(prefix="holistic-%s-%s-" % (t, a.mode))
    inputs = os.path.join(ws, "inputs")
    os.makedirs(inputs)
    os.makedirs(os.path.join(ws, "work"))
    safe_unzip(os.path.join(d, "target.zip"), inputs)
    rows = listing(inputs, ws)
    fill["input_files"] = "\n".join("- %s (%s)" % (p, human(n)) for p, n in rows) or "- (target.zip is empty)"

    manifest = {
        "task": t, "mode": a.mode, "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "prompt_rewritten": rewritten,
        "client_text": os.path.relpath(CLIENT, REPO),
        "md5": {"prompt.txt": md5(os.path.join(d, "prompt.txt")), "target.zip": md5(os.path.join(d, "target.zip")),
                "submission.md": md5(os.path.join(d, "submission.md"))},
        "answer_fields": used, "left_out_of_the_audit": left_out, "input_files": len(rows),
    }

    if a.mode == "holistic":
        texts = []
        for i, p in enumerate(pair, 1):
            texts.append(strip_house_header(open(p, encoding="utf-8").read()))
            stem = os.path.splitext(os.path.basename(p))[0]
            src = os.path.join(os.path.dirname(p), stem + "_files")
            dst = os.path.join(ws, "run%d_files" % i)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
                got = listing(dst, ws)
                fill["response_%d_files" % i] = "\n".join("- %s (%s)" % (q, human(n)) for q, n in got) \
                    or "- (the folder is empty)"
            else:
                os.makedirs(dst)
                got = []
                fill["response_%d_files" % i] = ("None were provided for this run: only its final response was "
                                                 "saved, so grade it from the response alone and say so.")
            fill["response_%d" % i] = texts[-1] or "(empty)"
            manifest["run%d" % i] = {"file": os.path.relpath(p, d), "md5": md5(p), "files": len(got),
                                     "chars": len(texts[-1])}
        manifest["pair_from"] = where
        manifest["single_response"] = len(pair) == 1
        if len(pair) == 1:
            os.makedirs(os.path.join(ws, "run2_files"), exist_ok=True)
            fill["response_2"] = (
                "(No output: the platform produced Response 1 only. Per the Unusable runs -> No output rule above, "
                "treat Run 2 as uninformative, leave it out of the gate average, and grade the gate on Run 1 alone.)"
            )
            fill["response_2_files"] = "None (platform produced Response 1 only)."
            manifest["run2"] = {"file": None, "md5": None, "files": 0, "chars": 0, "single_response": True}
            manifest["duplicate_text"] = False
        else:
            manifest["duplicate_text"] = texts[0] == texts[1]
        body = template()
    else:
        body = determinism_cut(template())
        for k in ("response_1", "response_1_files", "response_2", "response_2_files"):
            fill.setdefault(k, "")

    filled = re.sub(r"\{\{(\w+)\}\}", lambda m: fill.get(m.group(1), m.group(0)), body)
    left = sorted(set(re.findall(r"\{\{(\w+)\}\}", body)) - set(fill))
    if left:
        die("unfilled placeholders: %s" % ", ".join(left))
    open(os.path.join(ws, "audit_prompt.md"), "w", encoding="utf-8").write(filled)
    json.dump(manifest, open(os.path.join(ws, "manifest.json"), "w"), indent=1)

    print("workspace   %s" % ws)
    print("audit       %s (%s mode, %d characters)" % (os.path.join(ws, "audit_prompt.md"), a.mode, len(filled)))
    print("inputs      %d files under inputs/" % len(rows))
    print("answer      %s; left out: %s" % (", ".join(used), ", ".join(left_out) or "nothing"))
    if warn:
        print(warn)
    for n in notes:
        print(n)
    if a.mode == "holistic":
        if manifest["single_response"]:
            print("runs        %s; files: run 1 %d (single-response mode: Run 2 omitted per v6 No output rule)" % (
                where, manifest["run1"]["files"]))
        else:
            print("runs        %s; files: run 1 %d, run 2 %d%s" % (
                where, manifest["run1"]["files"], manifest["run2"]["files"],
                "; THE TWO RESPONSES ARE IDENTICAL" if manifest["duplicate_text"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
