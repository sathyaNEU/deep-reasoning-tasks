#!/usr/bin/env python3
"""
guard.py, the draw-time half of the fingerprint system.

Every build in this repo has a fingerprint card in cards/taskNN.json: what kind of project it is
(domain, subdomain, objective, shape, decision, world, spine, deliverables) and what drives its
difficulty (gap, pattern, generators, Gate G mechanism, calibration form, the driver sentence). A
new build writes its card when the draw is fixed, before the ladder is written and before any data
is cut, and this script checks it against every card already on file.

  guard.py recent [--n 12]            the last builds in draw order, one line each
  guard.py coverage                   what is spent and what has never been drawn
  guard.py suggest [--n 3] [--seed S] independent draws pushed toward fresh territory
  guard.py new taskNN                 print a blank card to fill (redirect it to a file)
  guard.py check <card.json>          BLOCK, WARN or PASS for a proposed draw
  guard.py register <card.json>       check, then file the card under cards/
  guard.py validate [taskNN ...]      every filed card against vocab.json
  guard.py show taskNN                one card, readable
  guard.py nearest taskNN|<card.json> the closest drivers in the corpus
  guard.py mechanisms [--objective O] [--gate-g G] [--strategy S]
                                      every spent driver on that ground, lineage included, one screen
  guard.py surface taskNN             after the pack is cut: clone-check's mechanical screen, then people
  guard.py names --geo <place> --seed N   draw fresh personas from that locale's name pool
  guard.py people [taskNN]            the corpus name index, or one build's personas checked against it

Run from anywhere. Exit status: 0 for PASS or WARN, 1 for BLOCK or an invalid card, 2 for a usage
error. Nothing here spawns an agent or calls a model, so it costs nothing and it runs on every draw.
The cards record identity only. Whether a build stumped is the shipped ledger's business, and
nothing in this script writes to the ledger.
"""

import argparse
import importlib.util
import json
import math
import os
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
REPO = SKILL_DIR.parent.parent.parent
# FINGERPRINT_CARDS points the guard at another folder of cards, for testing a rule change.
CARDS_DIR = Path(os.environ.get("FINGERPRINT_CARDS") or (SKILL_DIR / "cards"))
VOCAB_PATH = SKILL_DIR / "vocab.json"
LEDGER = REPO / ".agents" / "skills" / "stumping" / "references" / "shipped-ledger.md"
CLONE_FP = SKILL_DIR / "clone" / "fingerprint.py"
VOICE = REPO / ".agents" / "skills" / "guide-to-prompt" / "references" / "voice-check.py"
PEOPLE_CACHE = SKILL_DIR / ".cache" / "people.json"
sys.path.insert(0, str(SKILL_DIR))
import business  # noqa: E402  (people and business furniture)
import skeleton  # noqa: E402  (the client's skeleton test: decision form, lessons, detection, moves, file roles, answer)

# How far back the bans reach. RECENT is "your last build" widened to three, because builds are
# often drawn two or three at a time and a reviewer reads them as one batch. WINDOW is the batch a
# reviewer holds, which is what overuse is measured against.
RECENT = 3
WINDOW = 12

# Driver-sentence similarity (TF-IDF cosine over content words and word pairs). At BLOCK_SIM the
# card must carry a one-line differentiation against that build; at WARN_SIM the build is listed so
# the author reads it. Calibrated on the 2026-10-02 backfill: across pairs of drivers from different
# slots the 99.9th percentile sits under 0.10 and the only pair above 0.19 was a byte-identical
# rebuild (0.88). Text similarity separates same-mechanism pairs only weakly (AUC about 0.6), so it
# is a near-duplicate catcher; the mechanism check is the structural signature in test.same_puzzle.
BLOCK_SIM = 0.30
# The client rejects templated tasks and names one architecture in particular: the rule that decides
# the answer is left unstated while a plausible official rule is filed as the decoy. A build carrying
# it is blocked when any of the last RECENT builds carried it, and when it already appears
# TEMPLATE_CAP times in the last WINDOW. Any other stump strategy is warned against the last RECENT
# builds and at STRATEGY_WARN uses in the last WINDOW (never blocked, the author's ruling of 2026-12-08).
TEMPLATE_STRATEGY = "withheld_rule_official_decoy"
TEMPLATE_CAP = 2
STRATEGY_WARN = 3
# The second recurring architecture on the cards: the natural method reproduces every closed,
# published or certified figure in the pack, and only a condition that first appears in the forward
# window breaks it, so the certified record works as the official decoy. It carried 27 of 30
# consecutive builds, so it is capped too: never in consecutive builds, and at
# most VALIDATED_CAP of the last WINDOW.
VALIDATED_CAP = 3
# The client's three rules apply to every card drawn from this date: the card classifies its decisive step
# (only analytical may decide) and carries the analyst test and the domain test.
THREE_RULES_FROM = "2026-10-10"
# The client's bar of 2026-11-09 (guidelines/client/deep-reasoning.md): every card drawn from this date names its
# answer shape, where the weight of the work sits and the chain of areas its results run through, and the same
# chain in the same order with the same answer shape is a template whatever the data.
THROUGHOUT_FROM = "2026-11-09"
# Stump strategies whose decisive step most often turns out to be a field reading or a stated rule.
SEMANTICS_RISK = ("time_semantics", "grain_or_unit", "identity_resolution", "stated_rule_hard_construction",
                  "withheld_rule_corpus_fit")
WARN_SIM = 0.12
NICHE_SIM = 0.50

# Canonical objective per shape, from guide-to-prompt/references/shapes/README.md. The shape does
# not fix the tag; suggest uses this only to prefer a natural fit.
SHAPE_OBJECTIVE = {
    "01": "descriptive-distribution", "02": "forecasting", "03": "etl", "04": "descriptive-distribution",
    "05": "descriptive-distribution", "06": "descriptive-distribution", "07": "experiment-causal",
    "08": "descriptive-distribution", "09": "descriptive-distribution", "10": "descriptive-distribution",
    "11": "experiment-causal", "12": "root-cause", "13": "forecasting", "14": "descriptive-distribution",
    "15": "etl", "16": "descriptive-distribution", "17": "anomaly-detection", "18": "root-cause",
}

# What each shape naturally decides, so suggest does not pair a dial with an allocation.
SHAPE_DECISIONS = {
    "01": {"ranked_slate_under_cap"}, "02": {"quantity_figure", "date_or_period"},
    "03": {"quantity_figure"}, "04": {"dial_setting"}, "05": {"allocation_to_total"},
    "06": {"schedule_or_sequence", "date_or_period"}, "07": {"pick_one_of_n", "go_hold_or_stop"},
    "08": {"dial_setting", "quantity_figure"}, "09": {"pick_one_of_n", "quantity_figure"},
    "10": {"designation_set", "go_hold_or_stop"}, "11": {"go_hold_or_stop", "pick_one_of_n"},
    "12": {"root_cause_named"}, "13": {"date_or_period", "go_hold_or_stop", "dial_setting"},
    "14": {"dial_setting", "quantity_figure"}, "15": {"conformed_dataset"},
    "16": {"ranked_slate_under_cap", "pick_one_of_n"}, "17": {"date_or_period", "designation_set"},
    "18": {"root_cause_named"},
}
# Gate G mechanisms that only make sense under one objective.
GATE_OBJECTIVE = {"etl_conformance": {"etl"}, "forecasting": {"forecasting"}}

LIVE_DOMAINS = None      # filled from vocab: the client domains and the nine house domains
# Two vocab keys are objectives that early cards filed as domains. They stay in the
# vocabulary so those cards validate, and are never a legal domain for a new draw.
OBJECTIVE_NOT_DOMAIN = {"opportunity-sizing", "data-quality-monitoring-alerting"}
LIVE_OBJECTIVES = None
DRAWABLE_GATE_G = ["forecasting", "method_or_model_selection", "binding_constraint",
                   "decomposition_attribution", "signal_vs_noise_or_hold", "confirm_surface_read",
                   "etl_conformance"]

EM_DASH = chr(0x2014)


# ------------------------------------------------------------------ loading

def load_vocab():
    global LIVE_DOMAINS, LIVE_OBJECTIVES
    v = json.loads(VOCAB_PATH.read_text())
    LIVE_DOMAINS = [k for k in v["domains"] if not k.startswith("legacy") and k not in OBJECTIVE_NOT_DOMAIN]
    LIVE_OBJECTIVES = [k for k in v["objectives"] if not k.startswith("legacy")]
    return v


def task_num(task):
    m = re.search(r"(\d+)", str(task or ""))
    return int(m.group(1)) if m else 0


def load_cards(cards_dir=CARDS_DIR):
    cards = []
    # Sulfur builds are cards/taskNN.json (or <prefix>_taskNN.json); markNN is legacy.
    for p in sorted(Path(cards_dir).glob("*.json")):
        if not re.fullmatch(r"(?:[a-z]+_)?(?:task|mark)\d+\.json", p.name):
            continue
        try:
            c = json.loads(p.read_text())
        except Exception as e:
            sys.stderr.write("unreadable card %s: %s\n" % (p.name, e))
            continue
        c["_path"] = str(p)
        c["_num"] = task_num(c.get("task") or p.stem)
        cards.append(c)
    return sorted(cards, key=draw_key)


def card_is_spent(c):
    """True when this card's own architecture is spent, so no reviewer will ever read the build.

    A spent architecture's card stays on file, because its driver, stump and lineage still have to be
    screened against (the fingerprint skill, The card: a card records identity, never outcome). What it must not do is
    hold the axis bans, which exist so a reviewer does not read two similar builds side by side. A build
    that was re-rooted or paused with its architecture dead is read by nobody, and in a lane whose
    objective the taxonomy serves with few task types its axes fence off ground no live build occupies."""
    return bool(c.get("architecture_spent"))


def draw_key(c):
    """Draw order: the date drawn, then the time `register` stamped (cards filed before the stamp existed keep their
    task-number order and come ahead of stamped cards drawn the same day), then the task number."""
    return (c.get("drawn") or "0000-00-00", c.get("registered") or "", c.get("_num", task_num(c.get("task"))))


def load_candidate(arg, cards):
    """A path to a JSON card, or a task id already on file."""
    p = Path(arg)
    if p.is_file():
        c = json.loads(p.read_text())
        c["_path"] = str(p)
        c["_num"] = task_num(c.get("task"))
        return c
    for c in cards:
        if c.get("task") == arg:
            return c
    raise SystemExit("no card file or filed task called %s" % arg)


def ledger_status():
    """The strongest ledger status per task, for severity only. Reuses clone-check's parser so the
    two tools can never disagree about what a row says."""
    try:
        spec = importlib.util.spec_from_file_location("clone_fp", str(CLONE_FP))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rows = mod.parse_ledger(str(LEDGER))
        out = {}
        for task, lst in rows.items():
            best = (0, "unknown")
            for r in lst:
                rk = mod.status_rank(r.get("status"))
                if rk[0] > best[0]:
                    best = rk
            # The ledger's rows are the approved Sulfur builds, so they key the taskNN cards as they stand.
            out[task] = best[1]
        return out
    except Exception:
        return {}


# ------------------------------------------------------------------ text similarity

STOP = set("""a an and are as at be been being but by can could did do does doing for from had has
have having he her here hers him his how i if in into is it its itself just me more most my no nor
not of off on once only or other our out over own same she should so some such than that the their
them then there these they this those through to too under until up very was we were what when where
which while who whom why will with would you your one two three each every any all both either
neither whole new old also per via onto upon within without across against between among because
before after above below during whether rather instead yet still even ever never much many few lot
less least made make makes making gets get got set sets""".split())


def stem(w):
    for suf, rep, minlen in (("ies", "y", 5), ("sses", "ss", 5), ("es", "", 5), ("s", "", 4),
                             ("ing", "", 6), ("ed", "", 5)):
        if w.endswith(suf) and len(w) >= minlen:
            return w[: -len(suf)] + rep
    return w


def terms(text):
    words = [stem(w) for w in re.findall(r"[a-z]+", (text or "").lower()) if w not in STOP and len(w) > 2]
    return words + ["%s_%s" % (a, b) for a, b in zip(words, words[1:])]


class Tfidf:
    def __init__(self, docs):
        self.df = Counter()
        for d in docs:
            self.df.update(set(terms(d)))
        self.n = max(1, len(docs))

    def vec(self, text):
        tf = Counter(terms(text))
        v = {t: (1 + math.log(c)) * math.log(1 + self.n / (1 + self.df.get(t, 0))) for t, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    def sim(self, a, b):
        va, vb = self.vec(a), self.vec(b)
        return sum(x * vb.get(t, 0.0) for t, x in va.items())


# ------------------------------------------------------------------ card helpers

def first(lst):
    for x in lst or []:
        if x and x != "none":
            return x
    return None


def decisive_mech(c):
    """The pattern that carried the decisive rung, or the decisive generator when no A to E pattern
    did. This is the thing the guard bans reusing."""
    pats = [x for x in (c.get("pattern") or []) if x]
    if pats and pats[0] != "none":
        return pats[0]
    # "none" written first means no A to E pattern carried the decisive rung, so the decisive
    # G-code did, and a pattern listed after it is only the frame.
    return first(c.get("generators")) or (first(pats) if pats else None)


def is_template(c):
    """True when the card's decisive move is the withheld rule with an official decoy, by label or by flags."""
    return c.get("stump_strategy") == TEMPLATE_STRATEGY or (
        c.get("decisive_rule_filed") is False and c.get("official_decoy") is True)


def label(c):
    arch = c.get("architecture")
    show = arch not in (None, "", "only") and (c.get("lineage") or arch not in ("v1",))
    return "%s%s" % (c.get("task"), (" (%s)" % arch) if show else "")


def drivers_of(c):
    """The card's own driver, plus every lineage driver, as (who, text, entry) for the corpus."""
    out = []
    if c.get("driver"):
        out.append((label(c), c["driver"], c))
    for e in c.get("lineage") or []:
        if e.get("driver"):
            who = "%s (%s, lineage)" % (c.get("task"), e.get("architecture") or "earlier")
            merged = dict(e)
            merged.setdefault("task", c.get("task"))
            out.append((who, e["driver"], merged))
    return out


_VOICE_MOD = None
_SHELL_CACHE = {}


def voice_mod():
    """voice-check.py as a module, for its shell reader (one definition of the shell, two tools)."""
    global _VOICE_MOD
    if _VOICE_MOD is None:
        spec = importlib.util.spec_from_file_location("voice_check", str(VOICE))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _VOICE_MOD = mod
    return _VOICE_MOD


def shell_of_task(task):
    """The prompt's shell read off taskNN/prompt.txt: question form, second-sentence opener, deliverable set.
    The portal's one Duplicate finding named exactly these beside the driver, so the
    shell is a component the guard screens, corpus-wide and with no window."""
    if task in _SHELL_CACHE:
        return _SHELL_CACHE[task]
    sh = None
    p = REPO / task / "prompt.txt"
    if p.exists():
        try:
            sh = voice_mod().shell_of(p.read_text(errors="ignore"))
        except Exception:
            sh = None
    _SHELL_CACHE[task] = sh
    return sh


def shell_key(sh):
    if not sh:
        return None
    return (sh.get("question form") or "", sh.get("second-sentence opener") or "", sh.get("deliverable set") or "")


def shell_text(key):
    return " | ".join(k or "-" for k in key)


def norm_names(c):
    names = (c.get("world") or {}).get("invented_names") or []
    return {re.sub(r"\s+", " ", n.strip().lower()) for n in names if n and len(n.strip()) > 3 and " " in n.strip()}


# The house deliverable set is a CSV, a workbook and at most a deck (guide-to-prompt section 2). A written document
# (a memo, a note or a report as Word, PDF, Markdown or text) is the rare exception and draws a WARN.
WRITTEN_FORMATS = ("docx", "doc", "pdf", "md", "txt")


def fmt_set(c):
    exts = []
    for d in c.get("deliverables") or []:
        m = re.search(r"\.([A-Za-z0-9]+)$", d.strip())
        if m:
            exts.append(m.group(1).lower())
    return tuple(sorted(set(exts)))


def spine_key(c):
    s = c.get("spine") or {}
    ent = re.sub(r"[^a-z ]", " ", (s.get("entity") or "").lower()).split()
    grn = re.sub(r"[^a-z ]", " ", (s.get("grain") or "").lower()).split()
    return (" ".join(stem(w) for w in ent if w not in STOP), " ".join(stem(w) for w in grn if w not in STOP))


def real_source(c):
    src = ((c.get("spine") or {}).get("source") or "").strip().lower()
    if not src or src.startswith("synthetic") or src in ("none", "n/a"):
        return None
    return src


# ------------------------------------------------------------------ validation

def validate_card(c, vocab, strict=False):
    errs, warns = [], []
    t = c.get("task", "")
    if not re.fullmatch(r"(?:[a-z]+_)?(?:task|mark)\d+", t or ""):
        errs.append("task must read taskNN (or <prefix>_taskNN), got %r" % t)
    if c.get("_path") and Path(c["_path"]).parent.resolve() == CARDS_DIR.resolve():
        if Path(c["_path"]).stem != t:
            errs.append("file name %s does not match task %s" % (Path(c["_path"]).name, t))

    def enum(field, allowed, value, required=True):
        if value in (None, "", []):
            if required:
                errs.append("%s is empty" % field)
            return
        if value not in allowed:
            errs.append("%s=%r is not in vocab.json" % (field, value))

    enum("domain", vocab["domains"], c.get("domain"))
    dom = c.get("domain")
    if dom in vocab["subdomains"]:
        enum("subdomain", vocab["subdomains"][dom], c.get("subdomain"))
    enum("objective", vocab["objectives"], c.get("objective"))
    if c.get("layer2_family") is not None:
        enum("layer2_family", vocab.get("layer2_families", {}), c.get("layer2_family"))
    if c.get("client_domain") is not None:
        enum("client_domain", vocab.get("client_domains", {}), c.get("client_domain"))
    if c.get("stump_class") is not None:
        enum("stump_class", vocab.get("stump_classes", {}), c.get("stump_class"))
    if c.get("answer_shape") is not None:
        enum("answer_shape", vocab.get("answer_shapes", {}), c.get("answer_shape"))
    if c.get("weight") is not None:
        enum("weight", vocab.get("weights", {}), c.get("weight"))
    for i, a in enumerate(c.get("chain_signature") or []):
        if a not in vocab.get("areas", {}):
            errs.append("chain_signature[%d]=%r is not an area in vocab.json" % (i, a))
    enum("shape", vocab["shapes"], c.get("shape"))
    enum("decision_type", vocab["decision_types"], c.get("decision_type"))
    enum("answer_unit", vocab["answer_units"], c.get("answer_unit"), required=strict)
    enum("gate_g", vocab["gate_g"], c.get("gate_g"))
    enum("calibration_form", vocab["calibration_forms"], c.get("calibration_form"), required=strict)
    enum("context_artifact", vocab["context_artifacts"], c.get("context_artifact"), required=strict)
    enum("role_family", vocab["role_families"], c.get("role_family"), required=strict)
    enum("scoring_unit", vocab["scoring_units"], c.get("scoring_unit"), required=False)
    if c.get("opening_move"):
        enum("opening_move", vocab["opening_moves"], c.get("opening_move"))
    if c.get("question_form"):
        enum("question_form", vocab["question_forms"], c.get("question_form"))
    enum("forum", vocab["forums"], c.get("forum"), required=strict)
    enum("forcing_event", vocab["forcing_events"], c.get("forcing_event"), required=strict)
    enum("org_family", vocab["org_families"], c.get("org_family"), required=strict)
    enum("stump_strategy", vocab["stump_strategies"], c.get("stump_strategy"), required=strict)
    for f in ("decisive_rule_filed", "official_decoy", "validated_decoy"):
        if c.get(f) is None:
            if strict:
                errs.append("%s is empty: true or false, see the fingerprint skill, The card" % f)
        elif not isinstance(c.get(f), bool):
            errs.append("%s must be true or false, got %r" % (f, c.get(f)))
    if strict and not ((c.get("world") or {}).get("people")):
        errs.append("world.people is empty: draw the personas with guard.py names before the pack exists")
    for g in c.get("gap") or []:
        enum("gap", vocab["gaps"], g)
    for p in c.get("pattern") or []:
        enum("pattern", vocab["patterns"], p)
    for g in c.get("generators") or []:
        enum("generators", vocab["generators"], g)
    for i, e in enumerate(c.get("lineage") or []):
        for f, allowed in (("domain", vocab["domains"]), ("objective", vocab["objectives"]),
                           ("gate_g", vocab["gate_g"]), ("decision_type", vocab["decision_types"])):
            if e.get(f) and e[f] not in allowed:
                errs.append("lineage[%d].%s=%r is not in vocab.json" % (i, f, e[f]))
        for g in e.get("gap") or []:
            if g not in vocab["gaps"]:
                errs.append("lineage[%d].gap %r is not in vocab.json" % (i, g))
        for p in e.get("pattern") or []:
            if p not in vocab["patterns"]:
                errs.append("lineage[%d].pattern %r is not in vocab.json" % (i, p))
    if not (c.get("driver") or "").strip():
        errs.append("driver is empty: one sentence, the decisive move with domain nouns stripped")
    if not ((c.get("world") or {}).get("geography") or "").strip():
        errs.append("world.geography is empty")
    if strict:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(c.get("drawn") or "")):
            errs.append("drawn is missing or not YYYY-MM-DD (required so date-gated duplicate checks cannot be skipped)")
        if not c.get("gap"):
            errs.append("gap is empty: a draw names its decisive gap")
        if not (first(c.get("pattern")) or first(c.get("generators"))):
            errs.append("pattern and generators are both empty: a draw names the decisive pattern or G-code")
        if not (c.get("stump") or "").strip():
            errs.append("stump is empty: name the wrong committed answer a competent solver files, and the step that lands them there")
        if not (c.get("niche") or "").strip():
            errs.append("niche is empty")
        if not ((c.get("spine") or {}).get("entity") or "").strip():
            errs.append("spine.entity is empty: say what one row of the spine is")
    diff = c.get("differentiation")
    if diff is not None and not isinstance(diff, dict):
        errs.append("differentiation must be an object {taskNN: one line}")

    def walk(x, path="card"):
        if isinstance(x, str):
            if EM_DASH in x:
                errs.append("em dash in %s" % path)
        elif isinstance(x, dict):
            for k, v in x.items():
                if not str(k).startswith("_"):
                    walk(v, "%s.%s" % (path, k))
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, "%s[%d]" % (path, i))
    walk(c)
    if c.get("domain", "").startswith("legacy") or c.get("objective", "") == "legacy-retired":
        warns.append("legacy domain or objective: fine on an old card, never on a new draw")
    return errs, warns


# ------------------------------------------------------------------ the check

def check(cand, cards, vocab, status=None):
    """Every rule names the axis to redraw. BLOCK rules come from the guard's standing bans
    and similarity test, clone-check's hard tells, and the spec's legality gates. WARN rules are
    overuse across the batch a reviewer reads in one sitting."""
    status = status or {}
    findings = []

    def add(level, rule, msg, against=(), fix=""):
        findings.append({"level": level, "rule": rule, "msg": msg, "against": list(against), "fix": fix})

    errs, _ = validate_card(cand, vocab, strict=True)
    for e in errs:
        add("BLOCK", "card", e, fix="fill the card from the design note's DRAW block")

    me = cand.get("task")
    others = [c for c in cards if c.get("task") != me]
    own = [c for c in cards if c.get("task") == me]
    # This slot's own history: the filed card when the candidate is a re-root replacing it, every
    # lineage entry on file, and the lineage the draft itself lists. Never the candidate itself.
    own_entries, seen_txt = [], set()
    for c in own + [cand]:
        for who, txt, e in drivers_of(c):
            if e is cand or txt in seen_txt or (txt == cand.get("driver") and e.get("architecture") == cand.get("architecture")):
                continue
            seen_txt.add(txt)
            own_entries.append((who, txt, e))
    ordered = sorted(others, key=draw_key)
    # The bans reach the builds drawn before this one. A filed card checked again later (heart,
    # /approve) meets its own predecessors in draw order, never the builds drawn after it, which
    # met it in their own check when they were filed.
    if cand.get("drawn"):
        key = draw_key(cand)
        if not cand.get("registered"):
            # A draw not yet filed comes after everything filed that day, whether or not a card already
            # sits in its slot. The slot's filed card is the architecture this draw replaces, so testing a
            # re-root as if it were drawn before today's registrations ran the axis bans against a window
            # three builds stale: one re-root passed `check` and then BLOCKed on `heart` the moment
            # registration gave it a real stamp.
            key = (key[0], "9999", key[2])
        ordered = [c for c in ordered if draw_key(c) < key]
    live = [c for c in ordered if not card_is_spent(c)]
    recent = live[-RECENT:]
    window = ordered[-WINDOW:]
    last = live[-1:] if live else []
    diff = {k: v for k, v in (cand.get("differentiation") or {}).items() if (v or "").strip()}

    def tasks(cs):
        return [label(c) + (" [%s]" % status.get(c.get("task")) if status.get(c.get("task")) else "") for c in cs]

    # A card missing `drawn` is treated as newest (never empty string) so date-gated checks cannot be skipped.
    drawn_eff = cand.get("drawn") or "9999-99-99"

    # Legality, which is spec rather than taste.
    if cand.get("domain") not in (LIVE_DOMAINS or []):
        add("BLOCK", "legal.domain", "domain %r is not a domain in vocab.json" % cand.get("domain"),
            fix="draw a client domain (guide-to-prompt/references/domains/README.md)")
    house = vocab.get("house_domains", {})
    if cand.get("domain") in house and not cand.get("client_domain"):
        add("WARN", "domain.house", "house domain %r with no client_domain on the card" % cand.get("domain"),
            fix="name the client domain it sits in: %s" % ", ".join(house[cand.get("domain")]["maps_to"]))
    # The two layers (client two-layer task design): every new draw names its Layer 2 family and pattern
    # and its Layer 1 techniques, and the same pattern on the same data structure is a duplicate.
    if drawn_eff >= "2026-10-11":
        missing = [f for f in ("layer2_family", "layer2_pattern", "layer1") if not cand.get(f)]
        if missing:
            add("BLOCK", "two_layer.fields", "the card does not name %s" % ", ".join(missing),
                fix="fill layer2_family, layer2_pattern and layer1 from the design note's two-layer lines")
    # The three rules (client update, October 2026): the task really uses its domain, it has both layers, and
    # the step that decides the answer is analytical. A planted defect, decoy or hidden rule, a data-semantics
    # reading and a stated-rule application may sit in a task as lower rungs, never as the decisive stump.
    if drawn_eff >= THREE_RULES_FROM:
        sc = cand.get("stump_class")
        if not sc:
            add("BLOCK", "three_rules.class", "the card does not classify its decisive step (stump_class)", [],
                "classify the decisive step: analytical, planted, data_semantics or rule_application")
        elif sc != "analytical":
            add("BLOCK", "three_rules.class", "the decisive step is %s, which is banned as the decisive stump" % sc, [],
                "rebuild the stump so a strong analyst who cleaned the data and read every rule correctly still "
                "gets it wrong by doing the analysis the easy way (stumping §1)")
        for f, what in (("analyst_test", "the easy route a strong analyst takes after cleaning the data and reading "
                         "every rule correctly, and the wrong answer it gives"),
                        ("domain_test", "the field's own analysis that decides the answer, and why swapping the "
                         "nouns into another field breaks the task")):
            if not (cand.get(f) or "").strip():
                add("BLOCK", "three_rules." + f, "the card has no %s" % f, [], "write %s in one sentence" % what)
        if cand.get("stump_strategy") in SEMANTICS_RISK:
            add("WARN", "three_rules.strategy_risk", "stump strategy %s often decides on reading a field or applying "
                "a stated rule" % cand.get("stump_strategy"), [],
                "the analyst_test shows the easy analytical route that still fails once every field and rule is "
                "read correctly; if it cannot, the stump is semantics or rule application")
        # Rule 1: the task does the analysis of one of its domain's task types, and that task type serves the
        # objective in the client's taxonomy. A delivered build meets this as a WARN so the risk surfaces
        # without blocking its sign-off; a new draw or a build in flight is blocked.
        level = "WARN" if "delivered" in (status.get(cand.get("task")) or "") else "BLOCK"
        client = vocab.get("client_domains", {})
        obj, sub, dom = cand.get("objective"), cand.get("subdomain"), cand.get("domain")
        if dom in client:
            types = client[dom].get("task_types", {})
            if sub in types and obj not in types[sub]:
                add(level, "three_rules.task_type", "task type %s serves %s, not %s: the domain would be a backdrop"
                    % (sub, ", ".join(types[sub]), obj), [],
                    "draw a task type of %s that serves %s (%s), or another domain" % (
                        dom, obj, ", ".join(k for k, v in types.items() if obj in v) or "none in this domain"))
            elif sub not in types:
                serving = [k for k, v in types.items() if obj in v]
                add(level if not serving else "WARN", "three_rules.task_type",
                    "subdomain %r is not one of %s's task types" % (sub, dom), [],
                    "name the closest task type serving %s in the design note's Task type line (%s)" % (
                        obj, ", ".join(serving) or "none in this domain: redraw the domain"))
        else:
            maps = [cand.get("client_domain")] if cand.get("client_domain") else \
                (vocab.get("house_domains", {}).get(dom, {}).get("maps_to") or [])
            serving = ["%s/%s" % (d, k) for d in maps for k, v in client.get(d, {}).get("task_types", {}).items()
                       if obj in v]
            if not serving:
                add(level, "three_rules.task_type", "house domain %s sits in %s, where no task type serves %s"
                    % (dom, ", ".join(m for m in maps if m) or "no client domain", obj), [],
                    "draw a client domain with a task type serving %s" % obj)
    # Difficulty throughout (client bar of 2026-11-09): the card names the answer shape, where the weight sits and
    # the chain of areas its results run through; a chain repeated in the same order with the same answer shape is
    # a template ("A lesson can come back in a new task. A structure cannot."), and the weight and the shape rotate.
    if drawn_eff >= THROUGHOUT_FROM:
        sig = list(cand.get("chain_signature") or [])
        for f, what in (("answer_shape", "one of the fourteen answer shapes in vocab.json"),
                        ("weight", "where the weight of the work sits, one of the eleven in vocab.json")):
            if not cand.get(f):
                add("BLOCK", "throughout." + f, "the card has no %s" % f, [], "name %s" % what)
        if len(sig) < 4 or len(set(sig)) < 3:
            add("BLOCK", "throughout.chain", "chain_signature has %d results across %d areas" % (len(sig), len(set(sig))),
                [], "four or more checkable results across three or more of the fourteen areas, in the design note's "
                "Results chain order")
        shp, wt = cand.get("answer_shape"), cand.get("weight")
        twins = [c for c in others if sig and list(c.get("chain_signature") or []) == sig and shp
                 and c.get("answer_shape") == shp]
        if twins:
            add("BLOCK", "template.chain", "the same chain of areas in the same order with the same answer shape (%s)"
                % shp, tasks(twins), "move the weight or change the answer shape; a reused structure is a template "
                "even on new data")
        near = [c for c in others if c not in twins and sig and (list(c.get("chain_signature") or []) == sig or
                (shp and wt and c.get("answer_shape") == shp and c.get("weight") == wt))]
        if near:
            add("WARN", "template.chain_near", "shares the chain, or the answer shape and the weight", tasks(near),
                "say in the design note's Template check what differs")
        carded = [c for c in live if c.get("weight")]
        hit = [c for c in carded[-2:] if wt and c.get("weight") == wt]
        if hit:
            add("BLOCK", "ban.weight", "the weight sits in %s again, as in one of the last two builds" % wt, tasks(hit),
                "pick where the weight sits from one you have not leaned on recently")
        elif wt and [c for c in carded[-5:] if c.get("weight") == wt]:
            add("WARN", "overuse.weight", "the weight sits in %s in one of the last five builds" % wt,
                tasks([c for c in carded[-5:] if c.get("weight") == wt]), "vary where the hardness sits")
        shaped = [c for c in live if c.get("answer_shape")]
        hit = [c for c in shaped[-1:] if shp and c.get("answer_shape") == shp]
        if hit:
            add("BLOCK", "ban.answer_shape", "answer shape %s repeats the last build" % shp, tasks(hit),
                "draw another of the fourteen answer shapes")
    lp = cand.get("layer2_pattern")
    if lp:
        same = [c for c in cards if c.get("task") != cand.get("task") and c.get("layer2_pattern") == lp]
        grain = (cand.get("spine") or {}).get("grain")
        twin = [c for c in same if (c.get("spine") or {}).get("grain") == grain]
        if twin:
            add("BLOCK", "two_layer.duplicate", "Layer 2 pattern %s on the same data structure (%s) as an earlier build"
                % (lp, grain), tasks(twin), "pick another pattern, or a data structure the pattern has not run on")
        elif same:
            add("WARN", "two_layer.pattern_reused", "Layer 2 pattern %s already carries a build" % lp, tasks(same),
                "the design note says in one line how this build's version differs")
    if cand.get("objective") not in (LIVE_OBJECTIVES or []):
        add("BLOCK", "legal.objective", "objective %r is not one of the eight Axis 1 objectives" % cand.get("objective"),
            fix="draw one of the eight")
    if cand.get("gate_g") in ("legacy_surface_read",):
        add("BLOCK", "legal.gate_g", "a surface-read rejection is banned at any depth (Gate G v3)",
            fix="draw one of the seven FINE-numbers mechanisms")
    if cand.get("gate_g") == "statistical_rigor":
        add("BLOCK", "legal.gate_g", "statistical_rigor is supporting only and never the sole defence",
            fix="pair it under one of the seven FINE-numbers mechanisms and name that one")

    # the guard standing bans, against the builds a reviewer reads alongside this one.
    hit = [c for c in recent if (c.get("domain"), c.get("objective")) == (cand.get("domain"), cand.get("objective"))]
    if hit:
        add("BLOCK", "ban.pairing", "domain plus objective pairing repeats a recent build", tasks(hit),
            "redraw the domain or the objective")
    hit = [c for c in recent if c.get("domain") == cand.get("domain") and c.get("subdomain") == cand.get("subdomain")
           and cand.get("subdomain") not in (None, "", "other")]
    if hit:
        add("BLOCK", "ban.subdomain", "domain and subdomain both repeat a recent build", tasks(hit),
            "draw a subdomain you have not used recently")
    dm = decisive_mech(cand)
    hit = [c for c in recent if dm and decisive_mech(c) == dm]
    if hit:
        add("BLOCK", "ban.pattern", "the decisive pattern %s repeats a recent build" % dm, tasks(hit),
            "redraw the pattern that carries the decisive rung")
    cf = cand.get("calibration_form")
    hit = [c for c in recent if cf and cf not in ("none", "other") and c.get("calibration_form") == cf]
    if hit:
        add("BLOCK", "ban.calibration", "calibration form %s repeats a recent build" % cf, tasks(hit),
            "redraw the calibration form")
    rf = cand.get("role_family")
    hit = [c for c in recent if rf and rf != "other" and c.get("role_family") == rf]
    if hit:
        add("BLOCK", "ban.role", "stakeholder role family %s repeats a recent build" % rf, tasks(hit),
            "redraw the stakeholder role")
    ca = cand.get("context_artifact")
    hit = [c for c in recent if ca and ca not in ("none", "other") and c.get("context_artifact") == ca]
    if hit:
        add("BLOCK", "ban.artifact", "context-artifact type %s repeats a recent build" % ca, tasks(hit),
            "redraw the context-artifact type")
    sk = spine_key(cand)
    hit = [c for c in recent if sk[0] and spine_key(c) == sk]
    if hit:
        add("BLOCK", "ban.spine", "spine entity and grain (%s / %s) repeat a recent build" % sk, tasks(hit),
            "redraw what one row of the spine is")
    rs = real_source(cand)
    if rs:
        hit = [c for c in others if real_source(c) == rs]
        if hit:
            near = [c for c in hit if c in recent]
            add("BLOCK" if near else "WARN", "ban.source",
                "the spine derives from the same real dataset (%s)" % rs, tasks(hit),
                "draw a different source dataset")
    sh = cand.get("shape")
    hit = [c for c in live[-2:] if sh and sh not in ("other", "single-figure") and c.get("shape") == sh]
    if hit:
        add("BLOCK", "ban.shape", "prompt shape %s repeats one of the last two builds" % sh, tasks(hit),
            "pick a different shape, the shape is visible in the prompt and the deliverables")

    # Strategy-level bans. Every axis above can rotate while one stumping strategy carries build
    # after build, which is the templating the client rejects, so the strategy is banned on its own.
    # A WARN since the author's ruling of 2026-12-08 (no stump strategy is banned; a build the client returns for a
    # repeated lesson is handled when it comes back): the repeat is shown, never refused.
    st = cand.get("stump_strategy")
    hit = [c for c in recent if st and st != "other" and c.get("stump_strategy") == st]
    if hit:
        add("WARN", "ban.strategy", "stump strategy %s repeats a recent build" % st, tasks(hit),
            "prefer the stump this dataset's own analytic structure produces, see stumping §1")
    n_st = sum(1 for c in window if st and st != "other" and c.get("stump_strategy") == st)
    if n_st >= STRATEGY_WARN:
        add("WARN", "overuse.strategy", "stump strategy %s used in %d of the last %d builds" % (st, n_st, len(window)),
            fix="prefer a strategy the coverage view shows under-used")
    # Two-layer standard (client announcement 2026-10-11): difficulty comes from analytical rigour on
    # realistic data, never from a planted trap. A filed decoy, a certified record that blesses the
    # wrong method, and a withheld rule paired with a decoy are each blocked outright on a new draw.
    if cand.get("official_decoy") is True:
        add("BLOCK", "two_layer.decoy", "an official-looking rule, basis or metric is filed to give the wrong answer; "
            "a planted decoy cannot carry or frame the stump", [],
            "drop the decoy: let the wrong answer come from the shortcut a capable analyst takes, not from a filed rival")
    if cand.get("validated_decoy") is True:
        add("BLOCK", "two_layer.validated_decoy", "the closed record is built to bless the wrong method, which is a "
            "decoy in the data", [], "build a stump the closed record does not bless, or one it already refutes")
    if cand.get("validated_decoy") is True:
        hit = [c for c in last if c.get("validated_decoy") is True]
        if hit:
            add("BLOCK", "template.validated_decoy", "the wrong method reproduces every certified figure and breaks "
                "only forward, as in the last build", tasks(hit),
                "build a stump the closed record does not bless, or one it already refutes")
        hit = [c for c in window if c.get("validated_decoy") is True]
        if len(hit) >= VALIDATED_CAP:
            add("BLOCK", "template.validated_cap", "a certified record that blesses the wrong method already carries %d "
                "of the last %d builds (cap %d)" % (len(hit), len(window), VALIDATED_CAP), tasks(hit),
                "draw a different stump architecture")
    if is_template(cand):
        hit = [c for c in recent if is_template(c)]
        if hit:
            add("BLOCK", "template.withheld_rule_decoy",
                "withheld decisive rule with an official decoy repeats a recent build", tasks(hit),
                "file the decisive rule or drop the official decoy, or draw a different strategy")
        hit = [c for c in window if is_template(c)]
        if len(hit) >= TEMPLATE_CAP:
            add("BLOCK", "template.cap", "withheld decisive rule with an official decoy already carries %d of the "
                "last %d builds (cap %d)" % (len(hit), len(window), TEMPLATE_CAP), tasks(hit),
                "draw a different stump strategy")
        add("WARN", "template.flagged", "the client names this architecture as templated: the design note says "
            "in one line why this dataset, and not the habit, calls for a withheld rule")

    # Two structural signatures. The first is the guard's similarity test: gap, pattern and decision
    # type all repeating is the same puzzle in new clothes. The second is clone-check's Template
    # tier, "the gap, the pattern and the decisive rung line up": the same gap and pattern defeating
    # the solver through the same Gate G mechanism is the same driver even when the decision is cut
    # differently. On the 2026-10-02 backfill each collides on under 4 per cent of card pairs, and
    # only the second catches the one Template clone on record.
    def struct_test(rule, label, key):
        mine = key(cand)
        if not all(mine):
            return
        same = []
        for c in others:
            for who, _, e in drivers_of(c):
                if key(e) == mine:
                    same.append((c, who))
        in_win = sorted({who for c, who in same if c in window})
        older = sorted({who for c, who in same if c not in window})
        if in_win:
            add("BLOCK", rule, "%s all repeat inside the batch (%s)" % (label, ", ".join(str(m) for m in mine)),
                in_win, "redraw the gap or the pattern, a new world does not fix this")
        undiffed = [w for w in older if w.split(" ")[0] not in diff]
        if undiffed:
            spent = len({who.split(" ")[0] for _, who in same})
            fix = ("this signature is spent in %d earlier builds, so redrawing the gap or the pattern is cheaper "
                   "than %d differentiation lines" % (spent, spent) if spent >= 4 else
                   "add differentiation {taskNN: one line naming how the driver differs} or redraw")
            add("BLOCK", rule + "_older", "%s all repeat an older build, and the card carries no differentiation for it"
                % label, undiffed, fix)
        elif older:
            add("NOTE", rule + "_older", "%s repeat an older build, differentiated" % label, older)
        # A re-root that lands back on its own dead architecture repeats the failure it was meant to fix.
        if me not in diff:
            for who, _, e in own_entries:
                if key(e) == mine:
                    add("BLOCK", "test.own_lineage",
                        "this slot already tried the same %s (%s)" % (label, e.get("fate") or "an earlier architecture"),
                        [who], "a re-root has to move the decisive rung, or add differentiation {%s: one line}" % me)

    struct_test("test.same_puzzle", "decisive gap, decisive pattern and decision type",
                lambda c: (first(c.get("gap")), decisive_mech(c), c.get("decision_type") or None))
    struct_test("test.same_driver", "decisive gap, decisive pattern and Gate G mechanism",
                lambda c: (first(c.get("gap")), decisive_mech(c), c.get("gate_g") or None))

    # The shell (the guard). A reviewer reads the prompt's role sequence and the deliverable set beside the
    # driver, and the portal holds every accepted task with no window: the same shell on the same structural
    # driver as an approved or delivered build is the Duplicate finding on record, and no differentiation line
    # clears it. The shell alone repeating is a WARN the build answers at the role level, never the verb.
    mine_sh = shell_key(cand.get("shell") or shell_of_task(me))
    if mine_sh and all(mine_sh):
        mine_drv = (first(cand.get("gap")), decisive_mech(cand), cand.get("gate_g") or None)
        for c in others:
            st = status.get(c.get("task")) or ""
            if st not in ("approved", "delivered or approved", "delivered"):
                continue
            sh = shell_key(c.get("shell") or shell_of_task(c.get("task")))
            if sh != mine_sh:
                continue
            if (first(c.get("gap")), decisive_mech(c), c.get("gate_g") or None) == mine_drv and all(mine_drv):
                add("BLOCK", "shell.template", "the prompt's shell (%s) and the structural driver (%s) both repeat a build the "
                    "portal holds; a differentiation line does not clear this, the portal has no window"
                    % (shell_text(mine_sh), ", ".join(str(x) for x in mine_drv)), [label(c)],
                    "redraw the gap or the pattern, and reword the prompt at the role level (question form, second sentence, deliverable set)")
            else:
                add("WARN", "shell.repeat", "the prompt's shell (%s) repeats a build the portal holds" % shell_text(mine_sh),
                    [label(c)], "reword at the role level: lead the second sentence with the rule, the date or the use; vary the deliverable set")
        for old in cand.get("lineage_shells") or []:
            if shell_key(old) == mine_sh:
                add("BLOCK", "shell.lineage", "a re-root keeps a dead architecture's prompt shell (%s)" % shell_text(mine_sh), [me],
                    "redraw the shell with the world: question form, second sentence, deliverable set")
                break

    # Driver sentences, the reskinned clone that no axis can see.
    corpus = []
    for c in others:
        corpus.extend((c, who, txt) for who, txt, _ in drivers_of(c))
    for who, txt, e in own_entries:
        corpus.append((e, who + " [this slot]", txt))
    tf = Tfidf([t for _, _, t in corpus] + [cand.get("driver") or ""])
    sims = sorted(((tf.sim(cand.get("driver") or "", txt), c, who, txt) for c, who, txt in corpus),
                  key=lambda x: -x[0])
    blocked = [(s, who) for s, c, who, _ in sims if s >= BLOCK_SIM and who.split(" ")[0] not in diff]
    for s, who in blocked:
        add("BLOCK", "driver.text", "driver sentence reads as the same insight (similarity %.2f)" % s, [who],
            "redraw the decisive move, or add differentiation {%s: one line}" % who.split(" ")[0])
    for s, c, who, _ in sims:
        if WARN_SIM <= s < BLOCK_SIM or (s >= BLOCK_SIM and who.split(" ")[0] in diff):
            add("WARN" if who.split(" ")[0] not in diff else "NOTE", "driver.near",
                "driver sentence is close (similarity %.2f)%s" % (s, ", differentiated" if who.split(" ")[0] in diff else ""),
                [who], "read that build's design note before writing the ladder")

    # Hard tells from clone-check: a shared invented name is never produced by two independent draws.
    mine = norm_names(cand)
    for c in others:
        shared = mine & norm_names(c)
        if shared:
            add("BLOCK", "tell.names", "shares invented names: %s" % ", ".join(sorted(shared)), [label(c)],
                "rename the fiction")

    # People. Ordinary names that are not recycled, drawn from a locale pool rather than invented.
    idx = business.load_index(REPO, PEOPLE_CACHE)
    for lvl, rule, msg, against in business.check_people((cand.get("world") or {}).get("people"), idx,
                                                         [c.get("task") for c in window], me):
        add(lvl, rule, msg, against, "draw replacements with guard.py names --geo <geography> --seed <task number>")

    # Business furniture: who decides, under what deadline, in what kind of organisation. Cards
    # written before these fields existed are read off their prompt.
    def forums_of(c):
        return {c["forum"]} if c.get("forum") else set(business.derived_elements(REPO, c.get("task"))["forums"])

    def events_of(c):
        return {c["forcing_event"]} if c.get("forcing_event") else set(business.derived_elements(REPO, c.get("task"))["events"])

    fo, ev, of = cand.get("forum"), cand.get("forcing_event"), cand.get("org_family")
    if fo and fo != "other":
        hit = [c for c in recent if fo in forums_of(c)]
        if hit:
            add("BLOCK", "ban.forum", "the deciding forum (%s) repeats a recent build" % fo, tasks(hit),
                "put the call in front of a different forum, or with no formal forum at all")
        n_fo = sum(1 for c in others if fo in forums_of(c))
        if n_fo >= max(5, int(0.15 * len(others))):
            add("WARN", "overuse.forum", "%s decides in %d builds already" % (fo, n_fo),
                fix="see guard.py coverage for the forums that are rarely used")
    if ev and ev != "other":
        hit = [c for c in recent if ev in events_of(c)]
        if hit:
            add("BLOCK", "ban.forcing_event", "the forcing event (%s) repeats a recent build" % ev, tasks(hit),
                "force the call with a different kind of event")
        n_ev = sum(1 for c in others if ev in events_of(c))
        if n_ev >= max(8, int(0.25 * len(others))):
            add("WARN", "overuse.forcing_event", "%s forces the call in %d builds already" % (ev, n_ev))
    if of and of != "other":
        hit = [c for c in recent if business.org_family(c) == of]
        if hit:
            add("BLOCK", "ban.org_family", "the organisation family (%s) repeats a recent build" % of, tasks(hit),
                "set the build inside a different kind of organisation")
        n_of = sum(1 for c in others if business.org_family(c) == of)
        if n_of >= max(6, int(0.12 * len(others))):
            add("WARN", "overuse.org_family", "%s is the organisation in %d builds already" % (of, n_of))

    # Overuse across the batch, and the softer the guard axes.
    def count(field, value, cs):
        return sum(1 for c in cs if value and c.get(field) == value)

    n_dom = count("domain", cand.get("domain"), window)
    if n_dom >= 4:
        add("WARN", "overuse.domain", "domain used in %d of the last %d builds" % (n_dom, len(window)),
            fix="prefer an under-used domain, see coverage")
    n_obj = count("objective", cand.get("objective"), window)
    if n_obj >= (6 if cand.get("objective") == "forecasting" else 4):
        add("WARN", "overuse.objective", "objective used in %d of the last %d builds" % (n_obj, len(window)))
    n_sh = count("shape", sh, window) if sh not in ("other", "single-figure") else 0
    if n_sh >= 3:
        add("WARN", "overuse.shape", "shape used in %d of the last %d builds" % (n_sh, len(window)))
    gg = cand.get("gate_g")
    hit = [c for c in ordered[-2:] if gg and c.get("gate_g") == gg]
    if hit:
        add("WARN", "repeat.gate_g", "Gate G mechanism %s repeats one of the last two builds" % gg, tasks(hit),
            "vary the FINE-numbers mechanism across the batch")
    n_gg = count("gate_g", gg, window)
    if n_gg >= 5:
        add("WARN", "overuse.gate_g", "Gate G mechanism used in %d of the last %d builds" % (n_gg, len(window)))
    dt = cand.get("decision_type")
    hit = [c for c in last if dt and c.get("decision_type") == dt]
    if hit:
        add("WARN", "repeat.decision", "decision type %s repeats the last build" % dt, tasks(hit),
            "vary the answer type")
    fs = fmt_set(cand)
    hit = [c for c in recent if fs and fmt_set(c) == fs]
    if hit:
        add("WARN", "repeat.deliverables", "deliverable format set %s repeats a recent build" % "+".join(fs), tasks(hit),
            "vary what each file holds, the answer shape and the chart; never add a written document for variety")
    written = [e for e in fs if e in WRITTEN_FORMATS]
    if written:
        add("WARN", "prefer.formats", "the deliverables carry a written document (%s)" % "+".join(written),
            fix="the house set is a CSV, a workbook and at most a deck; keep a written document only where the "
                "decision's reader needs one, with the reason in the design note's Draw")
    if "pdf" in fs:
        n_pdf = sum(1 for c in window if "pdf" in fmt_set(c))
        if n_pdf >= 0.75 * max(1, len(window)):
            add("WARN", "overuse.pdf", "a PDF ships in %d of the last %d builds" % (n_pdf, len(window)),
                fix="pick the file a real analyst would produce for this decision")
    om = cand.get("opening_move")
    # every prompt under the prompt rules leads with its question, so question-first never counts as a repeat
    hit = [c for c in ordered[-2:] if om and om not in ("other", "question-first") and c.get("opening_move") == om]
    if hit:
        add("WARN", "repeat.opening", "opening move %s repeats one of the last two prompts" % om, tasks(hit),
            "lead with the question (guide-to-prompt SKILL.md)")
    qf = cand.get("question_form")
    hit = [c for c in ordered[-2:] if qf and qf != "other" and c.get("question_form") == qf]
    if hit:
        add("WARN", "repeat.question_form", "question form %s repeats one of the last two prompts" % qf, tasks(hit),
            "take the form from the decision: a count asks how many, a pick asks which, a gate asks whether (guide-to-prompt SKILL.md)")
    geo = ((cand.get("world") or {}).get("geography") or "").strip().lower()
    hit = [c for c in recent if geo and geo != "fictional" and ((c.get("world") or {}).get("geography") or "").strip().lower() == geo]
    if hit:
        add("WARN", "repeat.geography", "geography %r repeats a recent build" % geo, tasks(hit))
    tfn = Tfidf([c.get("niche") or "" for c in others] + [cand.get("niche") or ""])
    for c in others:
        s = tfn.sim(cand.get("niche") or "", c.get("niche") or "")
        if s >= NICHE_SIM:
            add("WARN", "repeat.niche", "niche reads close (similarity %.2f): %r" % (s, c.get("niche")), [label(c)])
    # The client's own duplicate test (the fingerprint skill, The skeleton): skeleton against every card, every lineage entry and
    # every task the client has shown us, with no window and no differentiation.
    try:
        for f in skeleton.findings(cand, cards):
            add(f["level"], f["rule"], f["msg"], f["against"], f["fix"])
    except Exception as e:
        add("WARN", "skeleton.error", "the skeleton screen did not run: %s" % e, fix="python3 skeleton.py validate")
    return findings, sims[:5]


def verdict(findings):
    lv = {f["level"] for f in findings}
    return "BLOCK" if "BLOCK" in lv else "WARN" if "WARN" in lv else "PASS"


def print_check(cand, findings, nearest):
    v = verdict(findings)
    print("%s  %s  %s/%s  shape %s  gap %s  pattern %s  gate_g %s  decision %s  strategy %s%s" % (
        v, cand.get("task"), cand.get("domain"), cand.get("objective"), cand.get("shape"),
        first(cand.get("gap")), decisive_mech(cand), cand.get("gate_g"), cand.get("decision_type"),
        cand.get("stump_strategy") or "-", "  [withheld rule + official decoy]" if is_template(cand) else ""))
    for lvl in ("BLOCK", "WARN", "NOTE"):
        for f in [f for f in findings if f["level"] == lvl]:
            ag = (" against " + ", ".join(f["against"])) if f["against"] else ""
            print("  %-5s %-24s %s%s" % (lvl, f["rule"], f["msg"], ag))
            if f["fix"] and lvl != "NOTE":
                print("        fix: %s" % f["fix"])
    print("  nearest drivers:")
    for s, c, who, txt in nearest:
        print("    %.2f  %-30s %s" % (s, who, (txt or "")[:110]))
    return v


# ------------------------------------------------------------------ views

def cmd_recent(args):
    vocab = load_vocab()
    cards = load_cards()
    status = ledger_status()
    print("last %d builds in draw order (oldest first). Bans reach the last %d, overuse the last %d.\n"
          % (args.n, RECENT, WINDOW))
    for c in cards[-args.n:]:
        print("%-7s %-10s %-26s %-24s sh %-12s gap %-10s pat %-4s %-26s %-24s %-20s %-30s %s" % (
            c.get("task"), c.get("drawn") or "?", "%s/%s" % (c.get("domain"), c.get("subdomain")),
            c.get("objective"), c.get("shape"), first(c.get("gap")) or "-", decisive_mech(c) or "-",
            c.get("gate_g") or "-", c.get("calibration_form") or "-", c.get("role_family") or "-",
            (c.get("stump_strategy") or "-") + (" *T" if is_template(c) else ""), status.get(c.get("task"), "")))
    return 0


def cmd_coverage(args):
    vocab = load_vocab()
    cards = [c for c in load_cards() if c.get("domain")]
    live = [c for c in cards if not str(c.get("domain")).startswith("legacy")]
    window = cards[-WINDOW:]
    print("%d cards on file, %d in live domains. Counts are over every card; the bracket is the last %d.\n"
          % (len(cards), len(live), WINDOW))
    objs = LIVE_OBJECTIVES
    short = {"forecasting": "FCST", "root-cause": "RCA", "anomaly-detection": "ANOM",
             "experiment-causal": "EXP", "descriptive-distribution": "DESC", "etl": "ETL",
             "opportunity-sizing-decision": "OPPS", "data-quality-monitoring": "DQM",
             "comparative-explanation": "COMP"}
    print("domain x objective (count, newest task)   '.' means never built")
    print("%-28s" % "" + "".join("%-13s" % short[o] for o in objs))
    for d in LIVE_DOMAINS:
        row = "%-28s" % d
        for o in objs:
            cs = [c for c in live if c.get("domain") == d and c.get("objective") == o]
            row += "%-13s" % (("%d t%d" % (len(cs), max(c["_num"] for c in cs))) if cs else ".")
        print(row)
    empty = [(d, o) for d in LIVE_DOMAINS for o in objs
             if not any(c.get("domain") == d and c.get("objective") == o for c in live)]
    client = vocab.get("client_domains", {})
    house = vocab.get("house_domains", {})

    def serving(d, o):
        """The task types of d (or of the client domains a house domain maps to) that serve o."""
        doms = [d] if d in client else (house.get(d, {}).get("maps_to") or [])
        return ["%s/%s" % (c, k) for c in doms
                for k, objs_ in client.get(c, {}).get("task_types", {}).items() if o in objs_]

    open_cells = [(d, o, serving(d, o)) for d, o in empty]
    drawable = [(d, o, t) for d, o, t in open_cells if t]
    closed = [(d, o) for d, o, t in open_cells if not t]
    print("\nnever-built pairings a task type serves, so drawable (%d of %d): %s"
          % (len(drawable), len(empty), "; ".join("%s x %s" % (d, o) for d, o, _ in drawable) or "none"))
    print("\nnever-built pairings no task type serves, so not drawable (%d): %s"
          % (len(closed), "; ".join("%s x %s" % e for e in closed) or "none"))
    print("\nhow wide each objective's ground is: client task types the taxonomy lets it be drawn from")
    for o in objs:
        n = sum(1 for c in client.values() for k, objs_ in c.get("task_types", {}).items() if o in objs_)
        print("   %-28s %3d" % (o, n))
    print("   coverage lists the cells; `mechanisms --objective <o>` lists the drivers each cell has spent,")
    print("   and a cell is drawable again three builds later, so what binds a redraw is the driver.")

    def axis(title, field, allowed, multi=False):
        cnt, win = Counter(), Counter()
        for c in cards:
            vals = (c.get(field) or [])[:1] if multi else [c.get(field)]
            for v in vals:
                if v:
                    cnt[v] += 1
        for c in window:
            vals = (c.get(field) or [])[:1] if multi else [c.get(field)]
            for v in vals:
                if v:
                    win[v] += 1
        print("\n%s" % title)
        for k in allowed:
            if str(k).startswith("legacy"):
                continue
            print("   %-34s %3d  [%d]%s" % (k, cnt.get(k, 0), win.get(k, 0), "   never drawn" if not cnt.get(k) else ""))

    sub = Counter((c.get("domain"), c.get("subdomain")) for c in live)
    print("\nsubdomains never drawn:")
    for d in LIVE_DOMAINS:
        unused = [s for s in vocab["subdomains"][d] if s != "other" and not sub.get((d, s))]
        if unused:
            print("   %-28s %s" % (d, ", ".join(unused)))
    axis("shape (decides where the 25 criteria come from)", "shape", vocab["shapes"])
    axis("decisive gap", "gap", vocab["gaps"], multi=True)
    axis("decisive pattern", "pattern", vocab["patterns"], multi=True)
    axis("decisive generator", "generators", vocab["generators"], multi=True)
    axis("Gate G mechanism", "gate_g", vocab["gate_g"])
    axis("decision type", "decision_type", vocab["decision_types"])
    axis("calibration form", "calibration_form", vocab["calibration_forms"])
    axis("stump strategy", "stump_strategy", vocab["stump_strategies"])
    tagged = [c for c in cards if c.get("stump_strategy") or c.get("decisive_rule_filed") is not None]
    print("\nwithheld rule with an official decoy (the flagged template): %d of %d tagged builds, %d of the last %d"
          % (sum(1 for c in tagged if is_template(c)), len(tagged), sum(1 for c in window if is_template(c)), len(window)))
    print("certified record blesses the wrong method: %d of %d tagged builds, %d of the last %d"
          % (sum(1 for c in tagged if c.get("validated_decoy") is True), len(tagged),
             sum(1 for c in window if c.get("validated_decoy") is True), len(window)))
    axis("context-artifact type", "context_artifact", vocab["context_artifacts"])
    axis("stakeholder role family", "role_family", vocab["role_families"])
    axis("opening move", "opening_move", vocab["opening_moves"])
    axis("question form", "question_form", vocab["question_forms"])
    fm = Counter("+".join(fmt_set(c)) for c in window if fmt_set(c))
    print("\ndeliverable format sets in the last %d: %s" % (WINDOW, ", ".join("%s x%d" % kv for kv in fm.most_common())))
    geo = Counter(((c.get("world") or {}).get("geography") or "?").split(",")[0].strip() for c in live)
    print("geographies (first token): %s" % ", ".join("%s x%d" % kv for kv in geo.most_common(12)))
    fo, ev, of = Counter(), Counter(), Counter()
    for c in cards:
        d = business.derived_elements(REPO, c.get("task"))
        fo.update({c["forum"]} if c.get("forum") else set(d["forums"]))
        ev.update({c["forcing_event"]} if c.get("forcing_event") else set(d["events"]))
        of[business.org_family(c) or "unclassified"] += 1
    print("\ndeciding forum (builds whose prompt names it): %s" % ", ".join(
        "%s %d" % (k, fo.get(k, 0)) for k in vocab["forums"]))
    print("forcing event: %s" % ", ".join("%s %d" % (k, ev.get(k, 0)) for k in vocab["forcing_events"]))
    print("organisation family: %s" % ", ".join("%s %d" % kv for kv in of.most_common()))
    idx = business.load_index(REPO, PEOPLE_CACHE)
    f, _, _ = business.usage(idx)
    print("most recycled first names: %s" % ", ".join(
        "%s %d" % (k, len(v)) for k, v in sorted(f.items(), key=lambda kv: -len(kv[1]))[:8]))
    return 0


def cmd_suggest(args):
    vocab = load_vocab()
    cards = [c for c in load_cards() if c.get("domain")]
    rng = random.Random(args.seed if args.seed is not None else len(cards))
    recent = cards[-RECENT:]
    window = cards[-WINDOW:]

    def weights(field, values, multi=False, boost=None):
        tot, win = Counter(), Counter()
        for c in cards:
            vs = (c.get(field) or [])[:1] if multi else [c.get(field)]
            tot.update(v for v in vs if v)
        for c in window:
            vs = (c.get(field) or [])[:1] if multi else [c.get(field)]
            win.update(v for v in vs if v)
        w = []
        for v in values:
            x = 1.0 / (1.0 + tot.get(v, 0) + 3.0 * win.get(v, 0))
            if boost:
                x *= boost(v)
            w.append(x)
        return w

    def pick(values, w):
        return rng.choices(values, weights=w, k=1)[0]

    spent_puzzles, spent_drivers = set(), set()
    for c in cards:
        for _, _, e in drivers_of(c):
            spent_puzzles.add((first(e.get("gap")), decisive_mech(e), e.get("decision_type")))
            spent_drivers.add((first(e.get("gap")), decisive_mech(e), e.get("gate_g")))
    out = []
    tries = 0
    while len(out) < args.n and tries < 5000:
        tries += 1
        d = pick(LIVE_DOMAINS, weights("domain", LIVE_DOMAINS))
        subs = [s for s in vocab["subdomains"][d] if s != "other"]
        sub = pick(subs, [1.0 / (1.0 + sum(1 for c in cards if c.get("domain") == d and c.get("subdomain") == s)) for s in subs])
        served = (vocab.get("client_domains", {}).get(d, {}).get("task_types", {}) or {}).get(sub)
        objs = served or LIVE_OBJECTIVES   # a client task type serves named objectives; draw among those
        o = pick(objs, weights("objective", objs, boost=lambda v: 1.5 if v == "forecasting" else 1.0))
        shapes = [k for k in vocab["shapes"] if re.fullmatch(r"\d\d", k)]
        sh = pick(shapes, weights("shape", shapes, boost=lambda v: 3.0 if SHAPE_OBJECTIVE.get(v) == o else 1.0))
        gaps = list(vocab["gaps"])
        gp = pick(gaps, weights("gap", gaps, multi=True))
        pats = [p for p in vocab["patterns"] if p != "none"]
        pt = pick(pats, weights("pattern", pats, multi=True))
        gg = pick(DRAWABLE_GATE_G, weights("gate_g", DRAWABLE_GATE_G,
                                           boost=lambda v: 0.0 if v in GATE_OBJECTIVE and o not in GATE_OBJECTIVE[v]
                                           else 3.0 if v in GATE_OBJECTIVE else 1.0))
        cals = [k for k in vocab["calibration_forms"] if k not in ("none", "other")]
        cf = pick(cals, weights("calibration_form", cals))
        arts = [k for k in vocab["context_artifacts"] if k not in ("none", "other")]
        ca = pick(arts, weights("context_artifact", arts))
        roles = [k for k in vocab["role_families"] if k != "other"]
        rf = pick(roles, weights("role_family", roles))
        dts = sorted(SHAPE_DECISIONS.get(sh) or vocab["decision_types"])
        dt = pick(dts, weights("decision_type", dts))
        sts = [k for k in vocab["stump_strategies"] if k not in ("other", TEMPLATE_STRATEGY, "withheld_rule_corpus_fit")]
        st = pick(sts, weights("stump_strategy", sts))
        if st not in ("withheld_rule_corpus_fit", "forecast_method_backtest"):
            cf = "none"   # an organ ships only where the strategy needs one (stumping §4)
        draw = {"domain": d, "subdomain": sub, "objective": o, "shape": sh, "gap": gp, "pattern": pt,
                "gate_g": gg, "calibration_form": cf, "context_artifact": ca, "role_family": rf,
                "decision_type": dt, "stump_strategy": st}
        bad = False
        for c in recent:
            if (c.get("domain"), c.get("objective")) == (d, o) or decisive_mech(c) == pt \
                    or (cf != "none" and c.get("calibration_form") == cf) or c.get("role_family") == rf \
                    or c.get("context_artifact") == ca or (c.get("domain"), c.get("subdomain")) == (d, sub) \
                    or c.get("stump_strategy") == st:
                bad = True
        if any(c.get("shape") == sh for c in cards[-2:]):
            bad = True
        # A suggestion never lands on a spent structural signature, anywhere in the corpus or its
        # lineage, so it never draws a BLOCK from test.same_puzzle or test.same_driver.
        if (gp, pt, dt) in spent_puzzles or (gp, pt, gg) in spent_drivers:
            bad = True
        if bad or draw in out:
            continue
        out.append(draw)

    pair_count = Counter((c.get("domain"), c.get("objective")) for c in cards)
    print("Independent draws, each dimension weighted toward what has been used least, and none of them")
    print("breaking a standing ban against the last %d builds. They are starting points for the DRAW block,"
          % RECENT)
    print("not a decision: the driver, the world and the stump sentence are still yours to design.\n")
    for i, d in enumerate(out, 1):
        print("draw %d" % i)
        print("   domain      %s / %s   (pairing with %s built %d times)" % (
            d["domain"], d["subdomain"], d["objective"], pair_count.get((d["domain"], d["objective"]), 0)))
        print("   objective   %s" % d["objective"])
        print("   shape       %s %s" % (d["shape"], vocab["shapes"][d["shape"]]))
        print("   gap         %s      pattern %s (%s)" % (d["gap"], d["pattern"], vocab["patterns"][d["pattern"]]))
        print("   gate_g      %s" % d["gate_g"])
        print("   decision    %s      calibration %s" % (d["decision_type"], d["calibration_form"]))
        print("   role        %s      context artifact %s" % (d["role_family"], d["context_artifact"]))
        print("   strategy    %s (%s)\n" % (d["stump_strategy"], vocab["stump_strategies"][d["stump_strategy"]]))
    if len(out) < args.n:
        print("only %d draws satisfied the bans after %d tries" % (len(out), tries))
    return 0


TEMPLATE_KEYS = ["task", "architecture", "drawn", "slot_note", "domain", "subdomain", "niche", "objective",
                 "forum", "forcing_event", "org_family",
                 "shape", "decision_type", "answer_unit", "answer", "answer_source", "gap", "pattern",
                 "generators", "gate_g", "calibration_form", "stump_strategy", "decisive_rule_filed",
                 "official_decoy", "validated_decoy", "context_artifact", "stakeholder_role", "role_family", "scoring_unit", "spine", "world", "deliverables", "opening_move", "driver",
                 "driver_concrete", "stump", "mechanism_source", "differentiation", "lineage", "notes", "registered"]


def cmd_new(args):
    t = args.task if re.fullmatch(r"(?:[a-z]+_)?task\d+", args.task) else "task" + args.task
    card = {
        "task": t, "project": "sulfur", "architecture": "v1", "drawn": date.today().isoformat(), "slot_note": "",
        "domain": "<vocab domains key>", "subdomain": "<vocab subdomains[domain] item>",
        "niche": "<the unusual sub-function inside the subdomain, in this build's nouns>",
        "objective": "<vocab objectives key: the assigned analysis type>", "shape": "<vocab shapes key>",
        "decision_type": "<vocab decision_types key>", "answer_unit": "<vocab answer_units item>",
        "answer": "", "answer_source": "",
        "gap": ["<decisive gap first>"], "pattern": ["<decisive pattern first, or none>"],
        "generators": ["<decisive G-code first>"], "gate_g": "<vocab gate_g key>",
        "calibration_form": "<vocab calibration_forms key>",
        "stump_strategy": "<vocab stump_strategies key, chosen from the dataset's own analytic structure>",
        "decisive_rule_filed": "<true when a shipped sentence states the rule that decides the answer>",
        "official_decoy": "<true when a filed, official-looking rule, basis or metric gives the wrong answer>",
        "validated_decoy": "<true when the wrong method reproduces every closed, published or certified figure in the pack and only a forward condition breaks it>",
        "context_artifact": "<vocab context_artifacts key>",
        "stump_class": "<analytical; only analytical passes>",
        "analyst_test": "<the easy route a strong analyst takes with every field read and every rule applied, and the wrong answer it files>",
        "domain_test": "<the field's own analysis that decides, and why a noun swap breaks the task>",
        "layer2_family": "<vocab layer2_families key>",
        "layer2_pattern": "<<domain>/<task-type>/<n> from layer2-rigor-patterns.md, or own:<name>>",
        "layer1": ["<the Layer 1 techniques the pack carries>"],
        "stakeholder_role": "<as the prompt will state it>", "role_family": "<vocab role_families key>",
        "scoring_unit": "<vocab scoring_units item>",
        "spine": {"file": "", "rows": 0, "entity": "<one row is one ...>", "grain": "<e.g. member x month>",
                  "source": "synthetic"},
        "forum": "<vocab forums key>", "forcing_event": "<vocab forcing_events key>",
        "org_family": "<vocab org_families key>",
        "world": {"geography": "<country, state or region>", "currency": "<ISO>", "org_type": "<short>",
                  "invented_names": [], "people": ["<drawn with guard.py names, never typed from memory>"]},
        "deliverables": ["<file names the prompt will ask for>"], "opening_move": "question-first",
        "question_form": "<vocab question_forms item: the form of the leading question>",
        "driver": "<ONE sentence, the decisive move with every domain noun stripped>",
        "driver_concrete": "<ONE sentence, the decisive move in this build's own terms>",
        "stump": "<ONE sentence, the wrong committed answer a competent solver files and the step that lands them there>",
        "stump_class": "<vocab stump_classes key: analytical, every result's difficulty is analysis>",
        "answer_shape": "<vocab answer_shapes key>",
        "weight": "<vocab weights key: where most of the work sits>",
        "chain_signature": ["<vocab areas key of R1>", "<R2>", "<R3>", "<R4: four or more, three or more areas>"],
        "results": "<the results chain in one line: R1 ..., R2 ..., each a checkable result>",
        "one_fact_test": "<the most useful single sentence, and the results it rescues: N of M>",
        "strategy_label": "<WORKS | WORKS IN FORM | UNTESTED>",
        "analyst_test": "<ONE sentence: what the careful but hurried pass files on the results it loses, and why>",
        "domain_test": "<ONE sentence: the field's own analysis that decides the answer, and why swapping the nouns into another field breaks the task>",
        "mechanism_source": "design_note", "differentiation": {}, "lineage": [], "notes": "",
        "skeleton": {"decision_form": "", "answer_pattern": "", "lessons": [], "mechanisms": [], "detection": [],
                     "moves": [], "file_roles": []},
    }
    print(json.dumps(card, indent=2, ensure_ascii=False))
    return 0


def cmd_check(args):
    vocab = load_vocab()
    cards = load_cards()
    cand = load_candidate(args.card, cards)
    findings, nearest = check(cand, cards, vocab, ledger_status())
    v = print_check(cand, findings, nearest)
    return 1 if v == "BLOCK" else 0


def cmd_register(args):
    vocab = load_vocab()
    cards = load_cards()
    cand = load_candidate(args.card, cards)
    findings, nearest = check(cand, cards, vocab, ledger_status())
    v = print_check(cand, findings, nearest)
    if v == "BLOCK" and not args.force:
        print("\nnot filed: clear every BLOCK first (or --force with the reason written in the card's notes)")
        return 1
    if v == "BLOCK" and args.force and not (cand.get("notes") or "").strip():
        print("\nnot filed: --force needs the reason in the card's notes")
        return 1
    out = CARDS_DIR / ("%s.json" % cand["task"])
    clean = {k: v for k, v in cand.items() if not k.startswith("_")}
    clean["registered"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sh = shell_of_task(cand["task"])
    if sh:
        clean["shell"] = sh
    if out.exists():
        try:
            old = json.loads(out.read_text())
        except Exception:
            old = {}
        if old.get("shell") and old.get("architecture") != clean.get("architecture"):
            prior = [x for x in (old.get("lineage_shells") or []) if x] + [old["shell"]]
            clean["lineage_shells"] = prior
    out.write_text(json.dumps(clean, indent=2, ensure_ascii=False) + "\n")
    print("\nfiled %s" % out)
    return 0


def cmd_validate(args):
    vocab = load_vocab()
    cards = load_cards()
    bad = 0
    if args.tasks:
        # Each argument is a task id on file or a path to a card file; one that names neither is an error, never
        # an empty pass ("0 cards, 0 invalid" for a path the filter could not match).
        picked, seen_paths = [], set()
        for a in args.tasks:
            # A task id keeps every card that claims it, so the duplicate check below still sees them all.
            found = [c for c in cards if c.get("task") == a]
            if not found:
                try:
                    found = [load_candidate(a, cards)]
                except SystemExit as e:
                    bad += 1
                    print("%s: %s" % (a, e))
                    continue
            for c in found:
                if c.get("_path") not in seen_paths:
                    seen_paths.add(c.get("_path"))
                    picked.append(c)
        cards = picked
    sv = skeleton.load_vocab()
    for c in cards:
        errs, warns = validate_card(c, vocab)
        sk = c.get("skeleton")
        if sk:
            errs += skeleton.validate(sk, sv)
        elif not skeleton.grandfathered(c):
            errs.append("no skeleton (the fingerprint skill, The skeleton)")
        else:
            warns.append("no skeleton (registered before the skeleton rule)")
        if errs:
            bad += 1
            print("%s: %s" % (c.get("task"), "; ".join(errs)))
        elif warns and args.verbose:
            print("%s: note: %s" % (c.get("task"), "; ".join(warns)))
    seen = Counter(c.get("task") for c in cards)
    for t, n in seen.items():
        if n > 1:
            bad += 1
            print("%s: %d cards claim this task" % (t, n))
    print("%d cards, %d invalid" % (len(cards), bad))
    return 1 if bad else 0


def cmd_show(args):
    cards = load_cards()
    c = load_candidate(args.task, cards)
    clean = {k: v for k, v in c.items() if not k.startswith("_")}
    print(json.dumps(clean, indent=2, ensure_ascii=False))
    return 0


def cmd_nearest(args):
    load_vocab()
    cards = load_cards()
    cand = load_candidate(args.card, cards)
    corpus = []
    for c in cards:
        if c.get("task") == cand.get("task"):
            continue
        corpus.extend((c, who, txt) for who, txt, _ in drivers_of(c))
    tf = Tfidf([t for _, _, t in corpus] + [cand.get("driver") or ""])
    sims = sorted(((tf.sim(cand.get("driver") or "", txt), who, txt) for c, who, txt in corpus), key=lambda x: -x[0])
    print("driver: %s\n" % cand.get("driver"))
    for s, who, txt in sims[:args.n]:
        print("%.2f  %-30s %s" % (s, who, txt[:140]))
    return 0


def cmd_mechanisms(args):
    """The draw-time read of what is spent: each matching card's driver and every earlier architecture's,
    one compact block per build, so the mechanisms on file are read in one screen instead of card by card."""
    cards = load_cards()
    def hit(c):
        if args.objective and c.get("objective") != args.objective:
            return False
        if args.gate_g and c.get("gate_g") != args.gate_g:
            return False
        if args.strategy and c.get("stump_strategy") != args.strategy:
            return False
        return True
    sel = [c for c in cards if hit(c)]
    w = args.width
    for c in sel:
        gap = "/".join(c.get("gap") or []) if isinstance(c.get("gap"), list) else str(c.get("gap") or "")
        pat = "/".join(c.get("pattern") or []) if isinstance(c.get("pattern"), list) else str(c.get("pattern") or "")
        print("%s %s  %s  gap %s  pat %s  %s  %s" % (c.get("task"), c.get("drawn") or "", c.get("objective") or "",
              gap, pat, c.get("gate_g") or "", c.get("stump_strategy") or ""))
        print("   now: %s" % (c.get("driver") or "")[:w])
        for l in c.get("lineage") or []:
            if isinstance(l, dict) and l.get("driver"):
                print("   arch %s: %s  [%s]" % (l.get("architecture", "?"), l["driver"][:w], (l.get("fate") or "")[:90]))
    print("\n%d builds. Write one line on the insight each spends, then draw from what they leave." % len(sel))
    return 0


def cmd_heart(args):
    """The /approve check: the heart of the stump against every build on file. Reads the card's
    driver, driver_concrete and stump sentences and compares them against every card's driver, every
    lineage driver, every card's stump and every shipped-ledger row, then runs the structural bans
    (check) on the card. Spawns nothing. Exit 1 on BLOCK, so /approve can stop on it."""
    vocab = load_vocab()
    cards = load_cards()
    cand = load_candidate(args.task, cards)
    others = [c for c in cards if c.get("task") != cand.get("task")]
    heart = " ".join(x for x in (cand.get("driver"), cand.get("driver_concrete"), cand.get("stump")) if x)
    if not heart.strip():
        print("BLOCK  the card for %s carries no driver and no stump sentence; fill them before /approve" % cand.get("task"))
        return 1
    corpus = []
    for c in others:
        for who, txt, _ in drivers_of(c):
            corpus.append(("card driver", who, txt))
        if c.get("stump"):
            corpus.append(("card stump", label(c), c["stump"]))
    try:
        spec = importlib.util.spec_from_file_location("clone_fp", str(CLONE_FP))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for task, rows in mod.parse_ledger(str(LEDGER)).items():
            if task == cand.get("task"):
                continue
            for r in rows:
                cl = r.get("_clean", {})
                txt = " ".join(cl.get(k, "") for k in ("gap", "pattern", "mechanism", "calibration", "artifact", "decision_type"))
                if len(txt) > 40:
                    corpus.append(("ledger row", "%s %s" % (task, (cl.get("variant") or "")[:30]), txt))
    except Exception as e:
        print("note: ledger not read (%s)" % e)
    tf = Tfidf([t for _, _, t in corpus] + [heart])
    scored = sorted(((tf.sim(heart, t), kind, who, t) for kind, who, t in corpus), key=lambda x: -x[0])
    print("== HEART OF THE STUMP, %s ==" % cand.get("task"))
    print("driver: %s" % (cand.get("driver") or "")[:300])
    print("stump:  %s" % (cand.get("stump") or "")[:300])
    sh = shell_key(shell_of_task(cand.get("task")) or cand.get("shell"))
    print("shell:  %s\n" % (shell_text(sh) if sh else "(no prompt.txt yet)"))
    print("nearest on file (driver + stump text against every card, lineage and ledger row):")
    worst = 0.0
    for s, kind, who, t in scored[:args.n]:
        worst = max(worst, s)
        flag = "BLOCK" if s >= BLOCK_SIM else ("WARN " if s >= WARN_SIM else "     ")
        print("  %s %.2f  %-12s %-34s %s" % (flag, s, kind, who[:34], re.sub(r"\s+", " ", t)[:110]))
    print()
    findings, nearest = check(cand, cards, vocab, status=ledger_status())
    print_check(cand, findings, nearest)
    v = verdict(findings)
    if worst >= BLOCK_SIM and not any(f["rule"] == "driver.text" for f in findings):
        print("BLOCK  heart text similarity %.2f at or above %.2f" % (worst, BLOCK_SIM))
        v = "BLOCK"
    frame_rc = house_frame_report(cand.get("task"), cand)
    if frame_rc:
        v = "BLOCK"
    print("\nHEART VERDICT: %s" % v)
    return 1 if v == "BLOCK" else 0


def _xlsx_sheet_names(zbytes):
    import io
    import xml.etree.ElementTree as ET
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(zbytes)) as xz:
            root = ET.fromstring(xz.read("xl/workbook.xml"))
            ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            return [s.attrib.get("name", "") for s in root.findall(".//m:sheet", ns)]
    except Exception:
        return []


def _xlsx_has_text(zbytes, needle):
    import io
    import zipfile
    try:
        needle_b = needle.encode("utf-8")
        with zipfile.ZipFile(io.BytesIO(zbytes)) as xz:
            for name in xz.namelist():
                if name.endswith(".xml") and needle_b in xz.read(name):
                    return True
    except Exception:
        pass
    return False


def house_frame_audit(task_name, cand=None):
    """Detect the banned 9-submission house template flagged by the client auditor on 2026-12-13:
    'coded units and a cleaning layer, then three [or four] channels, each with a quick route that a
    closed-archive check rules out. The channels are summed against a threshold, and a drop-one check
    and a method grid close it out.'
    Eight structural, pack, and deliverable tells:
      1. 5+ coded hyphenated unit IDs (e.g. MEL-EAST, VALV-01, LUIK-MAAS)
      2. Boilerplate Governing Standard/Policy + Operations Charter/Manual PDF pair
      3. Legacy code crosswalk file or workbook sheet
      4. Superseded DRAFT_2026 / PRELIM_2026 / INDICATIVE_2026 plan/frame/bid XLSX
      5. Additive parallel-channels-summed-against-threshold frame (C1+C2+C3 or E1+E2+E3+E4 vs ceiling/hurdle)
      6. Uniform closed-archive backtest scaffold (F1 / F2 / F3) across every step
      7. Drop-one check + Cartesian method grid / falsification tabs closing out golden XLSX or submission.md
      8. Uniform facilities/lease PDF + energy/fleet/pallet XLSX distractor boilerplate
    Blocks at >= 3/8 tells (WARN at 2/8), and immediately blocks when tells 5 and 7 appear together.
    Returns (findings_list, signals_list)."""
    import zipfile
    tdir = REPO / task_name
    if not tdir.is_dir():
        return [], []
    target_names = []
    target_xlsx = []
    t_sub = tdir / "target"
    t_zip = tdir / "target.zip"
    if t_sub.is_dir():
        for p in sorted(t_sub.rglob("*")):
            if p.is_file():
                rel = p.relative_to(t_sub).as_posix()
                target_names.append(rel)
                if rel.lower().endswith(".xlsx"):
                    try:
                        target_xlsx.append((rel, p.read_bytes()))
                    except Exception:
                        pass
    elif t_zip.is_file():
        try:
            with zipfile.ZipFile(t_zip) as z:
                for name in sorted(z.namelist()):
                    if name.endswith("/"):
                        continue
                    target_names.append(name)
                    if name.lower().endswith(".xlsx"):
                        target_xlsx.append((name, z.read(name)))
        except Exception:
            pass
    golden_sheets = []
    g_sub = tdir / "golden"
    g_zip = tdir / "golden.zip"
    if g_sub.is_dir():
        for p in sorted(g_sub.rglob("*.xlsx")):
            try:
                golden_sheets.extend(_xlsx_sheet_names(p.read_bytes()))
            except Exception:
                pass
    elif g_zip.is_file():
        try:
            with zipfile.ZipFile(g_zip) as z:
                for name in sorted(z.namelist()):
                    if name.lower().endswith(".xlsx"):
                        golden_sheets.extend(_xlsx_sheet_names(z.read(name)))
        except Exception:
            pass

    prompt_txt = (tdir / "prompt.txt").read_text(errors="ignore") if (tdir / "prompt.txt").is_file() else ""
    sub_txt = (tdir / "submission.md").read_text(errors="ignore") if (tdir / "submission.md").is_file() else ""
    card_txt = json.dumps(cand or {})
    if not target_names and not golden_sheets and not sub_txt and not prompt_txt:
        return [], []
    signals = []
    sig_keys = set()

    # 1. 5+ coded hyphenated unit IDs (e.g. SLAS-HAUL, BORD-NAQ, PUMP-02, LUIK-MAAS)
    code_hits = set(re.findall(r"\b[A-Z]{3,5}-[A-Z0-9]{2,5}\b", prompt_txt + "\n" + sub_txt[:4000] + "\n" + card_txt))
    code_hits = {c for c in code_hits if not re.fullmatch(r"(?:ISO|AFS|USD|EUR|PLN|DKK|SEK|NZD|CAD|NOK|GBP|CHF|AUD|JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|CSV|PDF|XLSX|PPTX|DRAFT|FINAL|BIND|STEP|ARCH|SEED|KPR|ALCO|LCR|AML|EUE|FFR|ACPU|MMPP|CTMC|LOCF|SCADA|AIC|BIC|MAE|RMSE|WLS|OLS|GLM|MLE|IPCW|AIPW|LGD|EAD|ROAC|SII|KPI|EHS|MES|SKU|PLC|IMU|CMMS|OEM|API|SQL|ETL|SLA|HQ|IT|NUTS|SURS|SNRQ|N|V|R|L|S|F|G|C|Q|H)\d*-[A-Z0-9]+", c)}
    if len(code_hits) >= 5:
        signals.append("coded_unit_grid(%d: %s)" % (len(code_hits), ", ".join(sorted(code_hits)[:5])))
        sig_keys.add("coded_unit_grid")

    # 2. Boilerplate Governing Standard/Policy/Notice + Operations Charter/Manual/Circular PDF pair
    pdf_low = [n.lower() for n in target_names if n.lower().endswith(".pdf")]
    has_gov_pdf = any(any(w in n for w in ("standard", "policy", "notice", "directive", "mandate", "brief")) for n in pdf_low)
    has_ops_pdf = any(any(w in n for w in ("charter", "manual", "handbook", "circular", "ops_note", "operations_note")) for n in pdf_low)
    if has_gov_pdf and has_ops_pdf:
        signals.append("standard_charter_pdf_pair")
        sig_keys.add("standard_charter_pdf_pair")

    # 3. Legacy code crosswalk file or workbook sheet
    has_crosswalk = any("crosswalk" in n.lower() for n in target_names)
    crosswalk_src = [n for n in target_names if "crosswalk" in n.lower()]
    for xname, xb in target_xlsx:
        for sh in _xlsx_sheet_names(xb):
            if "crosswalk" in sh.lower():
                has_crosswalk = True
                crosswalk_src.append("%s:%s" % (xname, sh))
    if has_crosswalk:
        signals.append("legacy_crosswalk(%s)" % crosswalk_src[0])
        sig_keys.add("legacy_crosswalk")

    # 4. Superseded DRAFT_2026 / PRELIM_2026 / INDICATIVE_2026 plan/frame/bid XLSX
    plan_xlsxs = [xname for xname, xb in target_xlsx
                  if any(w in xname.lower() for w in ("plan", "schedule", "tariff", "policy", "transfer", "budget", "frame", "quote", "bid", "proposal"))
                  and not any(w in xname.lower() for w in ("hq", "headquarters", "lease", "overtime", "pool_car", "pallet", "transit", "lighting", "energy"))]
    superseded_tag = ""
    for tag in ("DRAFT_2026", "PRELIM_2026", "INDICATIVE_2026", "SUPERSEDED"):
        if any(_xlsx_has_text(xb, tag) for xname, xb in target_xlsx if xname in plan_xlsxs):
            superseded_tag = tag
            break
    if plan_xlsxs and superseded_tag:
        signals.append("superseded_plan_xlsx(%s+%s)" % (plan_xlsxs[0], superseded_tag))
        sig_keys.add("superseded_plan_xlsx")

    # 5. Additive parallel-channels frame (thresholded, capped, budgeted, OR ranked to pick winner)
    note_txt = (tdir / "DESIGN_NOTE.md").read_text(errors="ignore") if (tdir / "DESIGN_NOTE.md").is_file() else ""
    blob = (prompt_txt + "\n" + sub_txt + "\n" + card_txt + "\n" + note_txt[:4000]).lower()
    step_blocks = re.split(r"(?im)^(?:#{2,6}\s*|\*\*\s*)?Independent step\s+\d+\b", sub_txt)[1:]
    result_units = []
    for sb in step_blocks:
        m_res = re.search(r"(?im)^\s*(?:\d+[.)]\s*|[-*]\s*)?(?:\*\*)?Result\b(.*)$", sb)
        tail = (m_res.group(1) if m_res else sb[-260:]).lower()
        m_u = re.search(r"\b(mwh|gwh|kwh|eur\s*m|usd\s*m|sgd\s*m|nok\s*m|chf\s*m|cad\s*m|aud\s*m|pln\s*m|brl\s*m|bps|pp|per\s*1,000)\b", tail)
        if m_u:
            result_units.append(re.sub(r"\s+", " ", m_u.group(1)))
    same_unit_channels = len(result_units) >= 3 and len(set(result_units)) == 1
    has_add_sum = same_unit_channels or bool(re.search(
        r"\b(?:c1\s*\+\s*c2\s*\+\s*c3|e1\s*\+\s*e2\s*\+\s*e3|s1\s*\+\s*s2\s*\+\s*s3|"
        r"(?:three|four)\s+(?:mutually\s+exclusive\s+|additive\s+|disjoint\s+|independent\s+){1,2}(?:channels|streams|components|subsystems|rates|layers)|"
        r"sum(?:ming|med)?\s+(?:of\s+)?(?:the\s+)?(?:three|four)\s+(?:mutually\s+exclusive\s+|additive\s+|disjoint\s+|independent\s+)?(?:channels|streams|components|subsystems|rates|exposures)|"
        r"net\s+(?:strategy\s+)?return\s*=\s*gross[^=\n]{0,60}-\s*[^=\n]{0,60}-\s*|"
        r"net\s+spread\s*=\s*[^=\n]{0,60}-\s*[^=\n]{0,60}-\s*|"
        r"total\s+(?:annual\s+)?(?:error|risk|overrun|loss|shortfall|exposure|imbalance|outage|eue|burden)\s*(?:rate)?\s*=\s*[^=\n]{0,50}\+\s*[^=\n]{0,50}\+)",
        blob,
    ))
    has_unit_decision = bool(re.search(
        r"\b(?:(?:each|which)\s+(?:supply\s+|mainland\s+|coastal\s+|regional\s+|flexibility\s+|statistical\s+|payment\s+)?(?:region|district|cluster|book|cell|corridor|zone|branch|desk|sleeve|county|counties|province|proposal|strategy)s?|per[- ]unit).{0,220}"
        r"\b(?:threshold|ceiling|cap|hurdle|floor|line|screen|wave\s*1|reserve\s+hold|certify|grant|breach|rank(?:ing|ed)?|highest|top[- ]?\d|budget)\b",
        blob, re.S,
    ))
    combo_decl = ((cand or {}).get("skeleton") or {}).get("combination_structure")
    if combo_decl == "additive_channels_vs_unit_threshold" or (has_add_sum and has_unit_decision):
        signals.append("additive_channels_parallel_frame")
        sig_keys.add("additive_channels_vs_threshold_frame")

    # 6. Uniform closed-archive F1/F2/F3 backtest scaffold in submission/deliverables
    ca_steps = sum(1 for sb in step_blocks if re.search(r"closed[- ]archive|held[- ]out\s+202[4-7]|\bf[123]\b", sb.lower()))
    if (re.search(r"\bF1\b.{0,220}\bF2\b.{0,220}\bF3\b|\bF1[-–]F3\b", sub_txt, re.S)
            or ca_steps >= 2
            or any(any(w in s.lower() for w in ("falsif", "archive_cross", "cross_check")) for s in golden_sheets)):
        signals.append("closed_archive_f123_scaffold")
        sig_keys.add("closed_archive_f123_scaffold")

    # 7. Drop-one check + Cartesian method grid / Step1-2-3 audit tabs closing out deliverables or submission.md
    gl = [s.lower() for s in golden_sheets]
    has_step_tabs = (sum(1 for s in gl if re.search(r"(^|[ _])s(tep)?[1234]([ _]|$)", s)) >= 3)
    has_grid_tabs = any(any(w in s for w in ("falsif", "method grid", "variant", "drop-one", "drop_one", "robustness & routes", "route comparisons", "routes")) for s in gl)
    has_grid_prose = bool(re.search(r"\b(?:cartesian|drop-one|leave-one-out\s+lattice|method\s+grid|\d[\d,]*\s+combinations.{0,30}0\s+flips|0\s*/\s*\d[\d,]*\s+flips|leaving\s+out\s+step\s+1)\b", sub_txt, re.I))
    if has_grid_prose or (has_step_tabs and has_grid_tabs) or has_grid_tabs:
        signals.append("drop_one_method_grid_closeout(%s)" % ("prose+tabs" if (has_grid_prose and has_grid_tabs) else ("prose" if has_grid_prose else "tabs")))
        sig_keys.add("drop_one_method_grid_closeout")

    # 8. Boilerplate facilities/office-lease PDF + energy/fleet/pallet/lighting XLSX distractor trio
    has_fac_pdf = any(any(w in n for w in ("facilit", "headquarters", "office_lease", "vault", "commuting", "kiosk")) for n in pdf_low)
    has_util_xlsx = any(any(w in n.lower() for w in ("energy", "lighting", "pallet", "fleet", "heating", "depot", "transit")) for n, _ in target_xlsx)
    if has_fac_pdf and has_util_xlsx:
        signals.append("boilerplate_facilities_energy_distractors")
        sig_keys.add("boilerplate_facilities_energy_distractors")

    # 9. Boilerplate Layer-1 cleaning opening (mixed ISO/DMY + exact batch retries + TEST/CANCELLED + admin CSV distractors)
    l1_blob = (" ".join((cand or {}).get("layer1") or []) + "\n" + note_txt[:6000]).lower()
    clean_hits = 0
    if re.search(r"(?:dd/mm/yyyy|day-first).{0,60}(?:iso|yyyy-mm-dd)|(?:iso|yyyy-mm-dd).{0,60}(?:dd/mm/yyyy|day-first)", l1_blob, re.S):
        clean_hits += 1
    if re.search(r"\b(?:batch\s+retr|retransmission\s+dup|exact\s+(?:batch\s+)?dup|duplicate\s+(?:nightly|batch|scada|extract|retry)|retried\s+(?:batch|rows))", l1_blob):
        clean_hits += 1
    if re.search(r"\b(?:test\s*/\s*cancelled|cancelled\s*/\s*test|sandbox\s+(?:rows|entries|records)|cancelled\s+test)\b", l1_blob):
        clean_hits += 1
    if len(set(re.findall(r"\b(?:fleet|fuel|diesel|vegetation|trimming|facilities|office_lease|lighting|pallet|bucket_inspection|sf6_gas)\b", " ".join(target_names).lower() + " " + l1_blob))) >= 2:
        clean_hits += 1
    if clean_hits >= 3:
        signals.append("boilerplate_cleaning_opening(%d/4)" % clean_hits)
        sig_keys.add("boilerplate_cleaning_opening")

    findings = []
    appr = skeleton.approved_set()
    is_appr = bool(cand and (task_name, skeleton.arch_num(cand.get("architecture"))) in appr)
    if not is_appr:
        combo_block = ("additive_channels_vs_threshold_frame" in sig_keys and (
            "drop_one_method_grid_closeout" in sig_keys or "coded_unit_grid" in sig_keys
            or "closed_archive_f123_scaffold" in sig_keys or "boilerplate_cleaning_opening" in sig_keys
        ))
        if len(signals) >= 3 or combo_block:
            findings.append((
                "BLOCK", "surface.house_template",
                "pack/deliverables match %d/9 tells of the client-banned 9-submission house template "
                "(coded units + boilerplate cleaning + parallel channels summed + closed-archive check + drop-one/method grid): %s"
                % (len(signals), "; ".join(signals)),
                "redesign at the root (client audit 2026-12-13): use a genuinely different decision kind, non-additive step "
                "combination structure, varied trap verification modes, authentic domain pack files and cleaning hygiene, "
                "and domain-native workbook tabs without drop-one or Cartesian method-grid closeout"
            ))
        elif len(signals) == 2:
            findings.append((
                "WARN", "surface.house_template",
                "pack/deliverables match 2/9 tells of the banned house template (%s); verify the decision frame, step graph, and deliverables are genuinely fresh"
                % "; ".join(signals),
                "remove boilerplate PDF pairs, crosswalks, boilerplate cleaning quartets, or drop-one/method-grid closeout"
            ))
        if has_crosswalk and cand:
            roles = set(((cand.get("skeleton") or {}).get("file_roles") or []))
            if roles and "crosswalk_or_migration_map" not in roles:
                findings.append((
                    "BLOCK", "surface.missing_file_role",
                    "pack ships a crosswalk (%s) but card skeleton.file_roles omits crosswalk_or_migration_map" % crosswalk_src[0],
                    "add crosswalk_or_migration_map honestly to skeleton.file_roles and re-run skeleton.py check"
                ))
    return findings, signals


def house_frame_report(task_name, cand=None):
    findings, signals = house_frame_audit(task_name, cand)
    if not signals and not findings:
        return 0
    print("\n== HOUSE-TEMPLATE FRAME AUDIT (%s: %d/8 tells) ==" % (task_name, len(signals)))
    if signals:
        print("  tells: %s" % "; ".join(signals))
    for lvl, rule, msg, fix in findings:
        print("  %-5s %-24s %s" % (lvl, rule, msg))
        if fix:
            print("        fix: %s" % fix)
    if not findings:
        print("  PASS  frame does not repeat the client-banned 9-submission house template")
    return 1 if any(f[0] == "BLOCK" for f in findings) else 0


def cmd_surface(args):
    """After the pack is cut: clone-check's mechanical screen, focused on this build. It profiles
    files, schemas, row counts, numeric signatures and masked prompt wording, and spawns nothing.
    The adjudicated /clone-check stays author-triggered."""
    t = args.task if re.fullmatch(r"(?:[a-z]+_)?task\d+", args.task) else "task" + args.task
    r = subprocess.run([sys.executable, str(CLONE_FP), "extract"], cwd=str(REPO))
    if r.returncode:
        return r.returncode
    rc = subprocess.run([sys.executable, str(CLONE_FP), "screen", "--focus", t], cwd=str(REPO)).returncode
    print("\n== PEOPLE IN THE CUT PACK (generators introduce names the card never planned) ==")
    prc = people_report(t)
    cards = load_cards()
    cand = next((c for c in cards if c.get("task") == t), None)
    frc = house_frame_report(t, cand)
    return max(rc, prc, frc)


def cmd_audit_queue(args):
    """Audit every non-approved, non-retired live build in RUNS / READY / SUBMITTED against the 55 closed
    strategies, own approved method reuse, house shells, and the 6-tell pack house-template screen."""
    load_vocab()
    sv = skeleton.load_vocab()
    cards = load_cards()
    pstat = skeleton.pipeline_statuses()
    appr = skeleton.approved_set()
    wanted = set(s.upper() for s in (args.status or ["RUNS", "READY", "SUBMITTED"]))
    rows = []
    for c in cards:
        t = c.get("task")
        st = pstat.get(t, "?")
        if st not in wanted:
            continue
        if (t, skeleton.arch_num(c.get("architecture"))) in appr:
            continue
        sfind = [f for f in skeleton.findings(c, cards, vocab=sv, enforce_closed=True) if f["level"] == "BLOCK"]
        ffind, sigs = house_frame_audit(t, c)
        fblocks = [f for f in ffind if f[0] == "BLOCK"]
        rules = sorted({f["rule"] for f in sfind} | {f[1] for f in fblocks})
        ver = "BLOCK" if rules else ("WARN" if len(sigs) >= 3 else "CLEAR")
        rows.append((0 if ver == "BLOCK" else (1 if ver == "WARN" else 2), st, t, ver, len(sigs), rules))
    rows.sort()
    print("Duplicate / closed-strategy risk audit across %s builds (%d total):\n" % ("/".join(sorted(wanted)), len(rows)))
    for _, st, t, ver, ns, rules in rows:
        print("  %-5s %-9s %-10s frame=%d/6  %s" % (ver, st, t, ns, ", ".join(rules) if rules else "ok"))
    blocked = sum(1 for r in rows if r[3] == "BLOCK")
    print("\nSummary: %d BLOCK, %d WARN, %d CLEAR" % (
        blocked, sum(1 for r in rows if r[3] == "WARN"), sum(1 for r in rows if r[3] == "CLEAR")))
    return 1 if blocked else 0


def people_report(t):
    load_vocab()
    cards = load_cards()
    idx = business.load_index(REPO, PEOPLE_CACHE, refresh=True)
    found = ["%s %s" % fl for fl in business.people_in_build(REPO / t)]
    ordered = [c.get("task") for c in sorted(cards, key=draw_key) if c.get("task") != t][-WINDOW:]
    issues = business.check_people(found, idx, ordered, t)
    print("personas found in %s: %s" % (t, ", ".join(found) or "none"))
    for lvl, rule, msg, against in issues:
        print("  %-5s %-14s %s%s" % (lvl, rule, msg, (" against " + ", ".join(against)) if against else ""))
    planned = set(((next((c for c in cards if c.get("task") == t), {}) or {}).get("world") or {}).get("people") or [])
    unplanned = [n for n in found if n not in planned]
    if unplanned:
        print("  NOTE  not on the card: %s (add them to world.people)" % ", ".join(unplanned))
    return 1 if any(i[0] == "BLOCK" for i in issues) else 0


def cmd_people(args):
    """The corpus name index, or one build's personas checked against it."""
    if args.task:
        return people_report(args.task if re.fullmatch(r"(?:[a-z]+_)?task\d+", args.task) else "task" + args.task)
    idx = business.load_index(REPO, PEOPLE_CACHE, refresh=args.refresh)
    f, l, full = business.usage(idx)
    top = lambda d, n: ", ".join("%s %d" % (k, len(v)) for k, v in sorted(d.items(), key=lambda kv: -len(kv[1]))[:n])
    print("%d personas across %d builds that name anyone\n" % (len(full), sum(1 for v in idx["builds"].values() if v)))
    print("first names by builds: %s\n" % top(f, 30))
    print("surnames by builds: %s\n" % top(l, 20))
    print("full names by builds: %s" % top(full, 12))
    return 0


def cmd_names(args):
    """Draw personas from the locale's own name pool, skipping every name the check would block."""
    load_vocab()
    cards = sorted(load_cards(), key=draw_key)
    idx = business.load_index(REPO, PEOPLE_CACHE)
    matched = True
    if args.locale:
        loc = args.locale
    else:
        loc, matched = business.locale_for(args.geo, strict=True)
    recent = [c.get("task") for c in cards][-WINDOW:]
    names = business.suggest_people(idx, recent, loc, args.n, args.seed)
    print("locale %s, seed %d. Paste the ones you use into world.people.\n" % (loc, args.seed))
    if args.geo and not matched:
        print("  WARN  no locale is mapped for %r, so this is the en_US pool and the names are not"
              % args.geo)
        print("        this geography's. Every unmapped geography shares that pool, so two builds in")
        print("        different unmapped countries draw the same people at one seed and people.* then")
        print("        blocks the second. Pass --locale, or add the geography to business.LOCALE_FOR_GEO.\n")
    for nm in names:
        print("  " + nm)
    return 0


SLOT_STOP = set("""about above after against along among around because before behind below beside
between beyond cannot could during each either every first from have having inside into itself
least less like made makes many more most much must never next none only other over same
several since some such than that their them then there these they this those through under
until upon very what when where which while whose will with within without would
after already always another anything being below cannot carry carries decide decided decides
decisive design different enough every everything filed files following gives given goes holds
instead itself least leave leaves little means moved moves nothing number numbers once order
other others part parts rather read reads really record records right rules same says screen
screens second sense sets shows side something sort still take taken takes thing things think""".split())


def slot_terms(text):
    """Content words of a driver sentence, for searching slot notes."""
    words = re.findall(r"[a-z][a-z-]{3,}", text.lower())
    return sorted(set(w for w in words if w not in SLOT_STOP))


def cmd_slots(a):
    """Search every slot's design note and pipeline.json for a mechanism's own words.

    The card corpus holds only mechanisms that were registered. A mechanism screened dead before a card
    was written lives in that number's design note and pipeline.json alone, so `recent`, `mechanisms`,
    `nearest` and `heart` cannot see it. This searches that text."""
    terms = [t.lower() for t in (a.terms or [])]
    if a.driver:
        terms += slot_terms(a.driver)
    terms = sorted(set(t for t in terms if len(t) >= 4))
    if not terms:
        print("give one or more terms, or --driver '<the driver sentence>'")
        return 1
    need = a.min_terms
    hits = {}
    paths = sorted(p for d in REPO.iterdir() if d.is_dir() and re.fullmatch(r"(?:[a-z]+_)?task\d+", d.name)
                   for p in (d / "DESIGN_NOTE.md", d / "pipeline.json") if p.is_file())
    for path in paths:
        task = path.parent.name
        if a.skip and task == a.skip:
            continue
        try:
            lines = path.read_text(errors="replace").split("\n")
        except Exception:
            continue
        head = ""
        for i, line in enumerate(lines, 1):
            if line.startswith("## "):
                head = re.sub(r"[`*]", "", line[3:]).strip()
            low = line.lower()
            got = [t for t in terms if t in low]
            if len(got) >= need:
                d = hits.setdefault(task, {"terms": set(), "lines": []})
                d["terms"].update(got)
                if len(d["lines"]) < a.lines:
                    d["lines"].append((path.name, i, head, line.strip()[:a.width], got))
    if not hits:
        print("no slot note mentions %d or more of: %s" % (need, ", ".join(terms[:14])))
        return 0
    order = sorted(hits.items(), key=lambda kv: (-len(kv[1]["terms"]), kv[0]))
    print("slot notes mentioning %d or more of: %s\n" % (need, ", ".join(terms[:14])))
    for task, d in order[:a.n]:
        print("%s  %d terms: %s" % (task, len(d["terms"]), ", ".join(sorted(d["terms"])[:10])))
        for fname, i, head, line, got in d["lines"]:
            print("   %s:%d  %s" % (fname, i, ("[%s] " % head if head else "") + line))
        print()
    print("A hit is not a repeat. Read the line, and if it is the same insight, that mechanism is spent:")
    print("a screen recorded in a slot note is as dead as one recorded on a card.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("recent"); s.add_argument("--n", type=int, default=WINDOW); s.set_defaults(fn=cmd_recent)
    s = sub.add_parser("coverage"); s.set_defaults(fn=cmd_coverage)
    s = sub.add_parser("suggest"); s.add_argument("--n", type=int, default=3); s.add_argument("--seed", type=int)
    s.set_defaults(fn=cmd_suggest)
    s = sub.add_parser("new"); s.add_argument("task"); s.set_defaults(fn=cmd_new)
    s = sub.add_parser("check"); s.add_argument("card"); s.set_defaults(fn=cmd_check)
    s = sub.add_parser("register"); s.add_argument("card"); s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_register)
    s = sub.add_parser("validate"); s.add_argument("tasks", nargs="*"); s.add_argument("--verbose", action="store_true")
    s.set_defaults(fn=cmd_validate)
    s = sub.add_parser("show"); s.add_argument("task"); s.set_defaults(fn=cmd_show)
    s = sub.add_parser("nearest"); s.add_argument("card"); s.add_argument("--n", type=int, default=8)
    s.set_defaults(fn=cmd_nearest)
    s = sub.add_parser("mechanisms"); s.add_argument("--objective"); s.add_argument("--gate-g", dest="gate_g")
    s.add_argument("--strategy"); s.add_argument("--width", type=int, default=260); s.set_defaults(fn=cmd_mechanisms)
    s = sub.add_parser("surface"); s.add_argument("task"); s.set_defaults(fn=cmd_surface)
    s = sub.add_parser("heart"); s.add_argument("task"); s.add_argument("--n", type=int, default=10)
    s.set_defaults(fn=cmd_heart)
    s = sub.add_parser("audit-queue"); s.add_argument("--status", nargs="*"); s.set_defaults(fn=cmd_audit_queue)
    s = sub.add_parser("people"); s.add_argument("task", nargs="?"); s.add_argument("--refresh", action="store_true")
    s.set_defaults(fn=cmd_people)
    s = sub.add_parser("slots"); s.add_argument("terms", nargs="*"); s.add_argument("--driver", default="")
    s.add_argument("--min-terms", dest="min_terms", type=int, default=2); s.add_argument("--n", type=int, default=12)
    s.add_argument("--lines", type=int, default=3); s.add_argument("--width", type=int, default=170)
    s.add_argument("--skip", default=""); s.set_defaults(fn=cmd_slots)
    s = sub.add_parser("names"); s.add_argument("--geo", default=""); s.add_argument("--locale", default="")
    s.add_argument("--n", type=int, default=10); s.add_argument("--seed", type=int, required=True)
    s.set_defaults(fn=cmd_names)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
