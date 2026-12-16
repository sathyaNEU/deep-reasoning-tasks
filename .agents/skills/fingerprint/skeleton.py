#!/usr/bin/env python3
"""skeleton.py, the client's own duplicate test run mechanically: skeleton against skeleton, element by element.

    python3 .agents/skills/fingerprint/skeleton.py check task19            # or a scratch card .json
    python3 .agents/skills/fingerprint/skeleton.py lessons [--min 2]       # how often each lesson is already taught
    python3 .agents/skills/fingerprint/skeleton.py open                    # lessons no accepted task teaches
    python3 .agents/skills/fingerprint/skeleton.py matrix                  # every pair on file at severity 1 to 3
    python3 .agents/skills/fingerprint/skeleton.py selftest                # the calibration the rule is held to
    python3 .agents/skills/fingerprint/skeleton.py validate                # every skeleton against the vocabulary

The client compares two tasks on their skeleton, not their setting (Templated Task Examples, read 2026-11-11): the
decision form, the deciding lessons (the trap that makes the easy answer wrong), how the solver detects each, the
resolving moves, the file roles and the answer pattern. A reviewer swaps the nouns of one task into the other and
counts what carries across unchanged; a change of domain does not reset the count. Its three severities, all sent
back:

  1 near copy     the same trap, the same method and the same file roles; only the setting and the numbers change
  2 templated     the same deciding lesson inside the same scaffold, with one part re-pointed (new physics, a new
                  estimator)
  3 variant       real new work, but the step that decides the answer, or the decision skeleton around it, is
                  already in the dataset; and a lesson two accepted tasks already turn on is not taught a third time

A card carries `skeleton` (skeleton_vocab.json keys; `mechanisms` are the build's own physics as free slugs, so a near
copy that keeps the mechanism is told from a templated build that re-points it). Lineage entries carry theirs, so a
re-root is compared with its own dead architectures: re-pointing one part of a scaffold the runs already landed is
the severity 2 pattern (task4 architectures 6 to 10, task10 architectures 4 to 7). The library of everything the
client has shown us is corpus/client_skeletons.json.

guard.py check, register and heart call findings() here, so every draw meets it with no new wiring. Differentiation
never clears it. A card registered before RULE_FROM meets it as WARN (no build already past design flips to BLOCK);
every later card, and every unfiled draft, meets it in full. It reads files only and spawns nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
VOCAB = os.path.join(HERE, "skeleton_vocab.json")
LIBRARY = os.path.join(HERE, "corpus", "client_skeletons.json")
APPROVED = os.path.join(HERE, "corpus", "approved.json")
CLOSED = os.path.join(HERE, "corpus", "closed_strategies.json")
CARDS = os.path.join(HERE, "cards")
RULE_FROM = "2026-11-11T15:58:00Z"
COMBINATION_RULE_FROM = "2026-12-13"
LIST_KEYS = ("lessons", "mechanisms", "detection", "moves", "file_roles")
VOCAB_OF = {"decision_form": "decision_forms", "answer_pattern": "answer_patterns",
            "combination_structure": "combination_structures", "lessons": "lessons",
            "detection": "detections", "moves": "moves", "file_roles": "file_roles"}
# Elements every task carries, which identify nothing: they never count as a match.
GENERIC_PATTERNS = {"shortcuts_land_on_distinct_wrong_answers", "robust_call_figures_graded", "figure_crosses_bar",
                    "naive_set_swaps_members"}
# Decision forms too common to identify a skeleton on their own. Note: set_over_threshold removed 2026-12-13
# after client auditor flagged 9 submissions sharing the per-unit-threshold house shell.
GENERIC_FORMS = {"go_hold_stop_on_figure", "forecast_figure_with_range", "rank_n_name_one",
                 "pick_one_of_few_options", "dial_or_cap_setting"}
GENERIC_MOVES = {"variant_sweep_holds_call", "back_test_select_estimator", "bridge_by_contribution"}
GENERIC_ROLES = {"primary_record", "governing_standard", "unused_distractor", "field_legend_or_dictionary"}
TEACHING = {"accepted", "judgment_call", "approved"}   # our unsubmitted live builds ("on_file") teach nothing yet
SEV_NAME = {1: "near copy", 2: "templated", 3: "variant"}


def load_vocab():
    return json.load(open(VOCAB))


def _load_library_file():
    try:
        return json.load(open(LIBRARY)).get("entries", [])
    except Exception:
        return []


load_library = _load_library_file


def load_closed():
    """Load the client's 55 Overused Stumping Strategies, closed settings, synonym lesson families,
    and Fellow-ID retired lessons and house templates."""
    try:
        data = json.load(open(CLOSED))
    except Exception:
        data = {}
    by_key = {}
    for s in data.get("strategies") or []:
        for k in s.get("lesson_keys") or []:
            by_key.setdefault(k, []).append(s)
    fam_of = {}
    for fam, keys in (data.get("synonym_families") or {}).items():
        for k in keys:
            fam_of[k] = fam
    own_banned = {}
    for b in data.get("own_banned_lessons") or []:
        if isinstance(b, dict) and b.get("lesson"):
            own_banned[b["lesson"]] = b.get("reason") or "returned for Fellow-ID repeat"
    banned_combos = {}
    for b in data.get("banned_combination_structures") or []:
        if isinstance(b, dict) and b.get("id"):
            banned_combos[b["id"]] = b.get("reason") or "permanently retired house template"
    return {
        "strategies": data.get("strategies") or [],
        "by_key": by_key,
        "fam_of": fam_of,
        "families": data.get("synonym_families") or {},
        "closed_settings": data.get("closed_settings") or [],
        "own_banned": own_banned,
        "banned_combos": banned_combos,
        "as_of": data.get("as_of") or "",
    }


def pipeline_statuses():
    """Live pipeline.json status per task folder, so approval/submission lag never creates a blind spot."""
    out = {}
    try:
        for name in os.listdir(REPO):
            p = os.path.join(REPO, name, "pipeline.json")
            if os.path.isfile(p):
                try:
                    d = json.load(open(p))
                    st = str(d.get("status") or "").upper()
                    if st:
                        out[name] = st
                except Exception:
                    pass
    except Exception:
        pass
    return out


def validate(sk, vocab):
    """Every element present and keyed in the vocabulary; mechanisms free slugs."""
    errs = []
    if not isinstance(sk, dict):
        return ["skeleton is not an object"]
    for k in ("decision_form", "answer_pattern"):
        v = sk.get(k)
        if not v:
            errs.append("skeleton.%s missing" % k)
        elif v not in vocab[VOCAB_OF[k]]:
            errs.append("skeleton.%s %r is not a key in skeleton_vocab.json %s" % (k, v, VOCAB_OF[k]))
    cs = sk.get("combination_structure")
    if cs is not None:
        if not isinstance(cs, str) or cs not in (vocab.get("combination_structures") or {}):
            errs.append("skeleton.combination_structure %r is not a key in skeleton_vocab.json combination_structures" % (cs,))
    for k in LIST_KEYS:
        v = sk.get(k)
        if not isinstance(v, list) or not v:
            errs.append("skeleton.%s must be a non-empty list" % k)
            continue
        if k == "mechanisms":
            bad = [x for x in v if not isinstance(x, str) or not re.fullmatch(r"[a-z0-9_]{3,80}", x)]
            if bad:
                errs.append("skeleton.mechanisms must be lower-case slugs in the build's own physics: %s" % bad)
            continue
        bad = [x for x in v if x not in vocab[VOCAB_OF[k]]]
        if bad:
            errs.append("skeleton.%s keys not in skeleton_vocab.json %s: %s" % (k, VOCAB_OF[k], ", ".join(map(str, bad))))
    return errs


def _set(sk, k, drop=()):
    return {x for x in (sk.get(k) or []) if x not in drop}


def compare(a, b):
    """How much of skeleton a carries across into skeleton b, and the client's severity (0 when none applies)."""
    la, lb = list(a.get("lessons") or []), _set(b, "lessons")
    L = set(la) & lb
    all_l = bool(L) and set(la) <= lb
    main = bool(la) and la[0] in lb
    M = _set(a, "moves", GENERIC_MOVES) & _set(b, "moves", GENERIC_MOVES)
    K = _set(a, "mechanisms") & _set(b, "mechanisms")
    T = _set(a, "detection") & _set(b, "detection")
    D = (bool(a.get("decision_form")) and a.get("decision_form") == b.get("decision_form")
         and a.get("decision_form") not in GENERIC_FORMS)
    A = (bool(a.get("answer_pattern")) and a.get("answer_pattern") == b.get("answer_pattern")
         and a.get("answer_pattern") not in GENERIC_PATTERNS)
    ra, rb = _set(a, "file_roles", GENERIC_ROLES), _set(b, "file_roles", GENERIC_ROLES)
    J = len(ra & rb) / float(len(ra | rb)) if (ra | rb) and min(len(ra), len(rb)) >= 2 else 0.0
    sev, why = 0, ""
    if all_l and M and K and (D or A) and J >= 0.5:
        sev, why = 1, "the same trap, mechanism, method, decision form, answer pattern and file roles"
    elif all_l and M and (D or A):
        sev, why = 2, "every deciding lesson and its resolving move inside the same %s, with %s re-pointed" % (
            "decision form" if D else "answer pattern", "the mechanism" if not K else "the file roles")
    elif main and D:
        sev, why = 3, "the lesson the call turns on (%s) is already decided inside the same decision form" % la[0]
    elif L and D and A:
        sev, why = 3, "the decision skeleton (form and answer pattern) with a shared lesson (%s)" % ", ".join(sorted(L))
    elif D and A and M and J >= 0.5:
        sev, why = 3, "the decision skeleton, the resolving move and the file roles, with new lessons"
    score = 3 * len(L) + 2 * len(M) + 2 * len(K) + (2 if D else 0) + (1 if A else 0) + len(T) + 2 * J
    return {"severity": sev, "why": why, "score": score, "lessons": sorted(L), "moves": sorted(M),
            "mechanisms": sorted(K), "detection": sorted(T), "decision_form": D, "answer_pattern": A,
            "file_roles": round(J, 2), "main_shared": main, "all_lessons_shared": all_l}


def arch_num(x):
    """The architecture number of a card or lineage entry, whose field is free text ('v7', 'v6 (re-root ...)', 5)."""
    m = re.search(r"\d+", str(x if x is not None else ""))
    return m.group(0) if m else "?"


def approved_set():
    try:
        return {(a["task"], str(a["architecture"])) for a in json.load(open(APPROVED)).get("approved", [])}
    except Exception:
        return set()


def entries_from_cards(cards):
    """One entry per card skeleton and per lineage skeleton. Ours teach a lesson only once approved (corpus/
    approved.json); a live build is on_file (every pair rule applies to it) and a spent architecture is screened as
    a scaffold."""
    out = []
    appr = approved_set()
    for c in cards:
        t = c.get("task") or "?"
        sk = c.get("skeleton")
        if isinstance(sk, dict) and sk:
            spent = bool(c.get("architecture_spent"))
            status = "approved" if (t, arch_num(c.get("architecture"))) in appr else ("spent" if spent else "on_file")
            out.append({"id": "%s v%s" % (t, arch_num(c.get("architecture"))), "task": t, "lineage": False,
                        "status": status, "title": (c.get("niche") or "")[:120], "skeleton": sk})
        for l in c.get("lineage") or []:
            if isinstance(l, dict) and isinstance(l.get("skeleton"), dict) and l["skeleton"]:
                out.append({"id": "%s arch %s" % (t, arch_num(l.get("architecture"))), "task": t, "lineage": True,
                            "status": "approved" if (t, arch_num(l.get("architecture"))) in appr else "spent",
                            "title": str(l.get("fate") or "")[:120], "skeleton": l["skeleton"]})
    return out


def library_entries():
    out = []
    for e in load_library():
        out.append({"id": e["id"], "task": e["id"], "lineage": False, "status": e.get("status", "accepted"),
                    "title": e.get("title", ""), "skeleton": e.get("skeleton") or {}, "client": True})
    return out


def carriers(lesson, entries, exclude_task=None):
    return [e for e in entries if e["status"] in TEACHING and e["task"] != exclude_task
            and lesson in (e["skeleton"].get("lessons") or [])]


def grandfathered(cand):
    reg = cand.get("registered") or ""
    return bool(reg) and reg < RULE_FROM


def _closed_setting_hits(cand, closed_settings):
    text = " ".join(str(cand.get(k) or "") for k in ("niche", "driver", "driver_concrete", "stump", "domain_test")).lower()
    if not text.strip():
        return []
    hits = []
    for cs in closed_settings:
        kws = [w.lower() for w in (cs.get("keywords") or [])]
        matched = [w for w in kws if w in text]
        if len(matched) >= 2:
            hits.append((cs["id"], cs["title"], matched))
    return hits


def findings(cand, cards, vocab=None, enforce_closed=True):
    """Guard findings for a candidate card: [{level, rule, msg, against, fix}]. Never cleared by differentiation.
    Set enforce_closed=False only in selftest when replaying historical pre-closed-list accepted examples."""
    vocab = vocab or load_vocab()
    closed = load_closed()
    pstat = pipeline_statuses()
    out = []
    gf = grandfathered(cand)
    me = cand.get("task")
    def add(level, rule, msg, against=(), fix=""):
        if gf and level == "BLOCK":
            level, msg = "WARN", msg + " (registered before the skeleton rule of %s: WARN, not BLOCK)" % RULE_FROM[:10]
        out.append({"level": level, "rule": rule, "msg": msg, "against": list(against), "fix": fix})

    sk = cand.get("skeleton")
    if not isinstance(sk, dict) or not sk:
        add("BLOCK", "skeleton.missing", "the card carries no skeleton, so the client's own duplicate test cannot run",
            fix="fill `skeleton` from the design note (the fingerprint skill, The skeleton: decision_form, "
                "answer_pattern, lessons with the one the call turns on first, mechanisms, detection, moves, "
                "file_roles; keys in skeleton_vocab.json)")
        return out
    for e in validate(sk, vocab):
        add("BLOCK", "skeleton.vocab", e, fix="use skeleton_vocab.json keys; add a key only when none is honest")
    others = [c for c in cards if c.get("task") != me]
    own = [c for c in cards if c.get("task") == me]
    pool = entries_from_cards(others) + library_entries()
    own_entries = [e for e in entries_from_cards(own) if e["lineage"] or e["id"] != "%s v%s" % (me, arch_num(cand.get("architecture")))]
    own_entries += [e for e in entries_from_cards([{"task": me, "lineage": cand.get("lineage") or []}]) if e["lineage"]]
    seen = set()
    own_entries = [e for e in own_entries if not (e["id"] in seen or seen.add(e["id"]))]
    for e in pool:
        r = compare(sk, e["skeleton"])
        if not r["severity"]:
            continue
        thin = len(sk.get("lessons") or []) <= 2
        hard = r["severity"] <= 2 or (e["status"] in TEACHING and (thin or len(r["lessons"]) >= 2))
        add("BLOCK" if hard else "WARN", "skeleton.%s" % SEV_NAME[r["severity"]].replace(" ", "_"),
            "severity %d (%s) against %s [%s]: %s" % (r["severity"], SEV_NAME[r["severity"]], e["id"], e["status"], r["why"]),
            [e["id"]], "redraw the element the match names: a new deciding lesson, or a new decision form and answer "
                       "pattern; a new setting never clears it (the client swaps the nouns and counts)")
    for e in own_entries:
        r = compare(sk, e["skeleton"])
        if r["severity"] and r["severity"] <= 2:
            add("BLOCK", "skeleton.own_lineage",
                "severity %d against this slot's own %s: %s; re-pointing one part of a scaffold the runs already "
                "landed is the templated pattern (task4 architectures 6 to 10, task10 architectures 4 to 7)"
                % (r["severity"], e["id"], r["why"]), [e["id"]],
                "a re-root changes the deciding lessons and the decision form, not one correction (stumping §9)")
        elif r["severity"] == 3:
            add("WARN", "skeleton.own_lineage", "severity 3 against this slot's own %s: %s" % (e["id"], r["why"]), [e["id"]])

    lessons = list(sk.get("lessons") or [])
    fam_of = closed["fam_of"]
    by_key = closed["by_key"]

    # Client 55-strategy closed list (2026-12-11) + James (Handshake AI) per-step ruling:
    # Each independent step feeds the decision, so NO independent step may rely on an overused strategy
    # to decide whether that step passes or fails. Any closed lesson in skeleton.lessons is a hard BLOCK.
    if enforce_closed:
        for les in lessons:
            hits = by_key.get(les) or []
            if hits:
                tags = "; ".join("%s: %s (%d tasks)" % (s["id"], s["title"], s["accepted_tasks"]) for s in hits)
                add("BLOCK", "skeleton.closed_strategy",
                    "lesson %s is on the client's 55-strategy closed list (%s): no independent step may rely on "
                    "a closed strategy to decide whether that step passes or fails (James 2026-12-11)" % (les, tags),
                    [s["id"] for s in hits],
                    "replace this step's deciding mechanism with an open lesson (python3 .agents/skills/fingerprint/skeleton.py open); "
                    "a closed phenomenon may sit only as non-deciding texture inside a step decided by a new lesson")
        for csid, cstitle, matched in _closed_setting_hits(cand, closed["closed_settings"]):
            add("BLOCK", "skeleton.closed_setting",
                "matches client closed setting %s (%s) via keywords: %s" % (csid, cstitle, ", ".join(matched)),
                [csid], "redraw in an open setting; once two accepted tasks share a setting and decision, a third is a repeat")

    everyone = pool + own_entries
    sat = {}
    for les in lessons:
        cs = carriers(les, everyone, exclude_task=me)
        sat[les] = [c["id"] for c in cs]
    taught = [les for les in lessons if len(sat[les]) >= 2]
    if lessons and len(lessons) <= 2 and lessons[0] in taught:
        add("BLOCK", "skeleton.lesson_taught",
            "the call turns on %s, already taught by %d tasks on file, and the chain has %d lesson%s: a third copy "
            "teaches little" % (lessons[0], len(sat[lessons[0]]), len(lessons), "" if len(lessons) == 1 else "s"),
            sat[lessons[0]][:6], "make another judgment the one the call turns on, and add independent judgments "
                                 "of other kinds (depth level 4 or 5); this lesson may stay as one step")
    elif lessons and 2 * len(taught) > len(lessons):
        add("BLOCK", "skeleton.lesson_taught",
            "%d of the chain's %d lessons are already taught twice or more on file (%s): the chain is assembled from "
            "lessons the dataset holds" % (len(taught), len(lessons), ", ".join(taught)),
            sorted({i for les in taught for i in sat[les]})[:8],
            "replace the taught lessons with judgments no build on file decides (skeleton.py lessons --min 2)")
    else:
        for les in taught:
            add("WARN", "skeleton.lesson_taught", "%s is already taught by %d tasks on file; it is one step among "
                "several here, never the one the call turns on" % (les, len(sat[les])), sat[les][:6])
        if lessons and len(sat[lessons[0]]) == 1:
            add("WARN", "skeleton.lesson_once", "the lesson the call turns on (%s) is already taught once (%s)"
                % (lessons[0], sat[lessons[0]][0]), sat[lessons[0]])

    # Own approved/submitted method non-reuse by exact key AND synonym family (so renaming a tag never hides a repeat,
    # and live pipeline.json SUBMITTED/APPROVED status eliminates any 24-hour approval logging lag), PLUS explicitly
    # returned Fellow-ID retired lessons (own_banned_lessons in closed_strategies.json).
    ours_entries = entries_from_cards(others)
    own_committed = [e for e in ours_entries if not e["lineage"] and (
        e["status"] == "approved" or pstat.get(e["task"]) in ("APPROVED", "SUBMITTED"))]
    own_banned = closed.get("own_banned") or {}
    if enforce_closed:
        fam_to_committed = {}
        for e in own_committed:
            for cl in (e["skeleton"].get("lessons") or []):
                fam_to_committed.setdefault(fam_of.get(cl, cl), []).append("%s (%s)" % (e["id"], cl))
        for les in lessons:
            if les in own_banned:
                add("BLOCK", "skeleton.own_approved_lesson",
                    "lesson %s is permanently retired for Fellow-ID reuse (%s)" % (les, own_banned[les]),
                    [les],
                    "replace this step with a genuinely open lesson (skeleton.py open)")
                continue
            fam = fam_of.get(les, les)
            hits = sorted(set(fam_to_committed.get(fam, [])))
            if hits:
                add("BLOCK", "skeleton.own_approved_lesson",
                    "lesson %s (family %s) repeats a method already used in our own approved/submitted tasks: "
                    "reviewers flag Fellow-ID method reuse even in a new domain" % (les, fam),
                    hits[:6],
                    "replace this step with a method family none of our approved/submitted builds use (skeleton.py open)")

    # Live in-flight collision check across synonym families: colliding with a build in RUNS is a HARD BLOCK
    # (2026-12-13 audit returned eb2d6d23 and c6f70dbb for repeating state_dependent_observation_intensity across runs).
    ours_live = [e for e in ours_entries if not e["lineage"] and e["status"] == "on_file"
                 and pstat.get(e["task"]) not in ("RETIRED", "RETURNED")]
    for les in lessons:
        fam = fam_of.get(les, les)
        in_runs = [e["id"] for e in ours_live if pstat.get(e["task"]) == "RUNS"
                   and any(fam_of.get(x, x) == fam for x in (e["skeleton"].get("lessons") or []))]
        if enforce_closed and in_runs:
            add("BLOCK", "skeleton.inflight_collision",
                "%s (family %s) is already in RUNS on another build (%s): submitting both triggers Fellow-ID method return"
                % (les, fam, ", ".join(in_runs[:4])), in_runs[:4],
                "replace this step with an open lesson not currently in RUNS (skeleton.py open)")
        else:
            mine = [e["id"] for e in ours_live
                    if any(fam_of.get(x, x) == fam for x in (e["skeleton"].get("lessons") or []))]
            if len(mine) >= 2:
                add("WARN", "skeleton.house_lesson", "%s (family %s) is on %d of our live builds: once accepted the "
                    "client reads a repeat as a house template" % (les, fam, len(mine)), mine[:6])

    # Problem combination structure check (2026-12-13 client auditor rule: permanently bans the 9-submission
    # additive_channels_vs_unit_threshold template and enforces fresh structural architecture on draws >= 2026-12-13).
    drawn_str = str(cand.get("drawn") or "")[:10]
    combo = sk.get("combination_structure")
    banned_combos = closed.get("banned_combos") or {}
    if enforce_closed:
        if combo and combo in banned_combos:
            add("BLOCK", "skeleton.banned_house_template",
                "combination_structure %r is permanently retired: %s" % (combo, banned_combos[combo]),
                [combo],
                "redesign around a genuinely different decision & combination architecture from skeleton_vocab.json combination_structures")
        elif drawn_str >= COMBINATION_RULE_FROM and not combo:
            add("BLOCK", "skeleton.combination_structure_missing",
                "cards drawn on or after %s must declare skeleton.combination_structure (proving the task does not reuse the retired additive-channels-vs-threshold template)" % COMBINATION_RULE_FROM,
                [],
                "set skeleton.combination_structure from skeleton_vocab.json combination_structures (never additive_channels_vs_unit_threshold)")
        elif combo:
            recent_combos = [
                (str(c.get("drawn") or ""), c.get("task"), (c.get("skeleton") or {}).get("combination_structure"))
                for c in others
                if not c.get("architecture_spent")
                and pstat.get(c.get("task")) not in ("RETIRED", "RETURNED")
                and (c.get("skeleton") or {}).get("combination_structure")
            ]
            recent_combos.sort(reverse=True)
            last3 = [t for _, t, cs in recent_combos[:3] if cs == combo]
            if last3:
                add("BLOCK", "skeleton.combination_structure_repeat",
                    "combination_structure %r repeats one of the last 3 draws (%s): vary how problems are built" % (combo, ", ".join(last3)),
                    last3,
                    "choose a different combination_structure from skeleton_vocab.json")

    # House shell check: never neutered by GENERIC_PATTERNS.
    form, pat = sk.get("decision_form"), sk.get("answer_pattern")
    live = [c for c in others if not c.get("architecture_spent")
            and pstat.get(c.get("task")) not in ("RETIRED", "RETURNED")
            and (c.get("skeleton") or {}).get("decision_form") == form]
    committed_form = [e["id"] for e in own_committed if (e["skeleton"] or {}).get("decision_form") == form]
    shell = [c for c in live if form not in GENERIC_FORMS and pat and pat not in GENERIC_PATTERNS
             and (c.get("skeleton") or {}).get("answer_pattern") == pat]
    if enforce_closed and form and form not in GENERIC_FORMS and len(committed_form) >= 2:
        add("BLOCK", "skeleton.house_shell",
            "decision form %s is already used by %d of our approved/submitted builds: reusing it again reads as a "
            "house template" % (form, len(committed_form)), committed_form[:8],
            "switch to a different decision form drawn from the domain's own decision (forecast with bands, bridge, "
            "dial/ceiling, schedule, go/hold/stop, reconciled table, monitoring rule)")
    elif enforce_closed and form and form not in GENERIC_FORMS and len(committed_form) >= 1 and len(live) >= 2:
        add("BLOCK", "skeleton.house_shell",
            "decision form %s is already on our approved/submitted build (%s) plus %d live builds: vary the frame "
            "instead of repeating the same shell" % (form, ", ".join(committed_form), len(live) - len(committed_form)),
            [c.get("task") for c in live][:8],
            "switch to a different decision form and pack architecture")
    elif form and len(shell) >= 2:
        add("BLOCK", "skeleton.house_shell", "decision form %s with answer pattern %s is on %d live builds: the "
            "client reads that shell on its third use as a house template" % (form, pat, len(shell)),
            [c.get("task") for c in shell][:8],
            "draw the decision form and the answer's shape from the decision's own unit (a ranked list of causes, a "
            "timeline, a forecast with bands, a bridge that adds up, per-unit diagnoses, a monitoring rule)")
    elif enforce_closed and form and form not in GENERIC_FORMS and len(live) >= 3:
        add("BLOCK", "skeleton.house_shell",
            "non-generic decision form %s is already on %d live builds (even with generic answer_pattern %s): "
            "the client flags repeated house shells" % (form, len(live), pat),
            [c.get("task") for c in live][:8],
            "switch to an under-used decision form")
    elif form and len(live) >= 4:
        add("WARN", "skeleton.house_shell", "decision form %s is on %d live builds; vary it where the decision allows"
            % (form, len(live)), [c.get("task") for c in live][:8])
    return out


def nearest(sk, entries, n=5):
    scored = []
    for e in entries:
        r = compare(sk, e["skeleton"])
        scored.append((r["severity"] or 9, -r["score"], e, r))
    scored.sort(key=lambda x: (x[0], x[1]))
    return scored[:n]


def print_table(sk, e, r):
    b = e["skeleton"]
    print("  vs %s [%s] %s" % (e["id"], e["status"], (e.get("title") or "")[:80]))
    print("     severity %s%s" % (r["severity"] or "none", (": " + r["why"]) if r["why"] else ""))
    for k in ("decision_form", "answer_pattern"):
        tag = "same" if r[k] else "new "
        print("     %-15s %s  %s | %s" % (k, tag, sk.get(k), b.get(k)))
    for k in ("lessons", "mechanisms", "detection", "moves"):
        shared = r[k]
        tag = "same" if shared and set(shared) >= set(sk.get(k) or []) else ("part" if shared else "new ")
        print("     %-15s %s  %s" % (k, tag, ", ".join(shared) if shared else "-"))
    print("     %-15s %.2f overlap (non-generic roles)" % ("file_roles", r["file_roles"]))


def load_cards():
    cards = []
    for f in sorted(os.listdir(CARDS)):
        if f.endswith(".json"):
            try:
                cards.append(json.load(open(os.path.join(CARDS, f))))
            except Exception:
                pass
    return cards


def load_candidate(arg, cards):
    if os.path.isfile(arg):
        return json.load(open(arg))
    t = arg if re.fullmatch(r"(?:[a-z]+_)?(?:task|mark)\d+", arg) else "task" + arg
    for c in cards:
        if c.get("task") == t:
            return c
    raise SystemExit("no card for %s" % arg)


def cmd_check(arg):
    cards = load_cards()
    cand = load_candidate(arg, cards)
    fs = findings(cand, cards)
    sk = cand.get("skeleton") or {}
    if sk:
        pool = entries_from_cards([c for c in cards if c.get("task") != cand.get("task")]) + library_entries()
        print("== skeleton of %s v%s: %s / %s; lessons %s" % (cand.get("task"), arch_num(cand.get("architecture")),
              sk.get("decision_form"), sk.get("answer_pattern"), ", ".join(sk.get("lessons") or [])))
        print("nearest on file (the client's element-by-element read):")
        for _, _, e, r in nearest(sk, pool):
            print_table(sk, e, r)
    lv = "BLOCK" if any(f["level"] == "BLOCK" for f in fs) else ("WARN" if fs else "PASS")
    print("\n%s  skeleton %s" % (lv, cand.get("task")))
    for f in fs:
        print("  %-5s %-24s %s%s" % (f["level"], f["rule"], f["msg"], (" against " + ", ".join(f["against"])) if f["against"] else ""))
        if f["fix"] and f["level"] == "BLOCK":
            print("        fix: %s" % f["fix"])
    return 1 if lv == "BLOCK" else 0


def cmd_lessons(min_n):
    cards = load_cards()
    entries = entries_from_cards(cards) + library_entries()
    vocab = load_vocab()
    rows = []
    for les in vocab["lessons"]:
        cs = carriers(les, entries)
        main = [c for c in cs if (c["skeleton"].get("lessons") or [None])[0] == les]
        if len(cs) >= min_n:
            rows.append((len(cs), len(main), les, [c["id"] for c in cs]))
    rows.sort(key=lambda r: (-r[0], r[2]))
    print("lessons taught on file (the client's accepted and level 3 tasks, our approved builds), most first:")
    for n, m, les, ids in rows:
        flag = "SATURATED" if n >= 2 else "once"
        print("  %-9s %2d (%d as the deciding lesson)  %-36s %s" % (flag, n, m, les, ", ".join(ids)[:150]))
    return 0


def cmd_matrix():
    cards = load_cards()
    ours = entries_from_cards(cards)
    lib = library_entries()
    hits = []
    for i, a in enumerate(ours):
        for b in ours[i + 1:] + lib:
            if a["task"] == b["task"] and not (a["lineage"] or b["lineage"]):
                continue
            r = compare(a["skeleton"], b["skeleton"])
            r2 = compare(b["skeleton"], a["skeleton"])
            s = min(x for x in (r["severity"] or 9, r2["severity"] or 9))
            if s <= 3:
                hits.append((s, a["id"], b["id"], (r if (r["severity"] or 9) == s else r2)["why"]))
    hits.sort()
    print("pairs on file at severity 1 to 3 (our builds against each other and against the client's library):")
    for s, a, b, why in hits:
        print("  %d %-11s %-26s %-28s %s" % (s, SEV_NAME[s], a, b, why[:110]))
    return 0


def cmd_validate():
    vocab = load_vocab()
    bad = 0
    for e in load_library():
        for err in validate(e.get("skeleton"), vocab):
            print("library %s: %s" % (e["id"], err)); bad += 1
    for c in load_cards():
        if c.get("skeleton"):
            for err in validate(c["skeleton"], vocab):
                print("card %s: %s" % (c.get("task"), err)); bad += 1
        for l in c.get("lineage") or []:
            if isinstance(l, dict) and l.get("skeleton"):
                for err in validate(l["skeleton"], vocab):
                    print("card %s lineage arch %s: %s" % (c.get("task"), l.get("architecture"), err)); bad += 1
    print("%s: %d problems" % ("PASS" if not bad else "FAIL", bad))
    return 1 if bad else 0


def cmd_selftest():
    """The calibration the rule is held to: the client's five send-backs at their own severities, a synthetic
    re-pointed lineage pair flagged, any approved builds in corpus/approved.json kept apart, client accepted examples
    checked, and closed-strategy / anti-templating regression tests passing."""
    lib = {e["id"]: e for e in library_entries()}
    cards = {c.get("task"): c for c in load_cards()}
    ok = True

    def expect(label, a, b, want):
        nonlocal ok
        r = compare(a, b)
        good = (r["severity"] == want) if want is not None else (r["severity"] != 0)
        ok &= good
        print("  %s  %-58s severity %s (want %s)%s" % ("PASS" if good else "FAIL", label, r["severity"] or 0,
              "any" if want is None else want, (": " + r["why"]) if r["why"] else ""))

    print("client's Templated Task Examples, submitted against existing:")
    for sub, ext, want in (("html:wholesale-connectors", "html:grocer-bays", 1),
                           ("html:shrub-root-stiffness", "html:valve-failure-on-demand", 2),
                           ("html:snowpack-trend", "html:nursing-home-citations", 2),
                           ("html:fuel-pass-through", "html:recipe-app-home-card", 3),
                           ("html:switchback-sizing", "html:b2b-experiment-sizing", 3)):
        expect("%s vs %s" % (sub[5:], ext[5:]), lib[sub]["skeleton"], lib[ext]["skeleton"], want)

    # Synthetic re-pointed lineage check (same deciding lesson + move + specific form, different mechanism):
    lin_a = {
        "decision_form": "set_over_threshold",
        "answer_pattern": "naive_set_swaps_members",
        "lessons": ["proxy_link_differs_by_arm", "calendar_grid_shift"],
        "mechanisms": ["lineage_mech_a"],
        "detection": ["second_source_at_other_grain"],
        "moves": ["simulate_with_fitted_inputs"],
        "file_roles": ["primary_record", "second_grain_source"],
    }
    lin_b = dict(lin_a, mechanisms=["lineage_mech_b"])
    expect("synthetic re-pointed lineage (one part changed)", lin_b, lin_a, 2)

    # Approved builds in corpus/approved.json (empty on a clean slate; verified pairwise once builds are approved):
    try:
        rows = json.load(open(APPROVED)).get("approved", [])
    except Exception:
        rows = []
    appr = []
    for a in rows:
        c = cards.get(a["task"]) or {}
        sk = c.get("skeleton") if arch_num(c.get("architecture")) == str(a["architecture"]) else None
        for l in c.get("lineage") or []:
            if sk is None and isinstance(l, dict) and l.get("skeleton") and arch_num(l.get("architecture")) == str(a["architecture"]):
                sk = l["skeleton"]
        appr.append(("%s v%s%s" % (a["task"], a["architecture"], (" (%s)" % a["alias"]) if a.get("alias") else ""), a["task"], sk))
    if any(sk is None for _, _, sk in appr):
        ok = False
        print("  FAIL  an approved build in corpus/approved.json has no skeleton on its card or lineage: %s"
              % ", ".join(lab for lab, _, sk in appr if sk is None))
    elif len(appr) >= 2:
        for i, (la, _, sa) in enumerate(appr):
            for lb, _, sb in appr[i + 1:]:
                expect("%s vs %s, both approved" % (la, lb), sa, sb, 0)
                expect("%s vs %s" % (lb, la), sb, sa, 0)
    else:
        print("  PASS  clean-slate corpus/approved.json (%d approved builds on file)" % len(appr))

    allc = load_cards()
    for label, task, sk in appr:
        if not sk:
            continue
        probe = {"task": "probe_selftest", "architecture": 1, "skeleton": sk}
        blocks = [f for f in findings(probe, [c for c in allc if c.get("task") != task], enforce_closed=False)
                  if f["level"] == "BLOCK"]
        good = not [f for f in blocks if f["rule"] != "skeleton.lesson_taught"]
        ok &= good
        print("  %s  %-58s %s" % ("PASS" if good else "FAIL", label + " as a new draw",
              "; ".join(f["rule"] + ": " + f["msg"][:90] for f in blocks) if blocks else "no BLOCK"))

    # Client accepted examples: verify none looks like a near copy or templated copy of another client example.
    global load_library
    base_lib = load_library()
    appr_cards = [c for c in allc if (c.get("task"), arch_num(c.get("architecture"))) in approved_set()]
    print("the client's accepted examples (the handbook's 17, the review guide's 2), checked against the rest:")
    for e in base_lib:
        if not e["id"].startswith(("handbook:", "guide:")):
            continue
        rest = [x for x in base_lib if x["id"] != e["id"]]
        load_library = (lambda rest=rest: rest)
        try:
            probe = {"task": "probe_" + re.sub(r"\W", "_", e["id"]), "architecture": 1, "skeleton": e["skeleton"]}
            blocks = [f for f in findings(probe, appr_cards, enforce_closed=False) if f["level"] == "BLOCK"]
        finally:
            load_library = _load_library_file
        rules = {f["rule"] for f in blocks}
        # Genuine lesson_taught overlap inside the client's own corpus is expected on a few handbook examples;
        # no client accepted example should ever be flagged as a near_copy or templated clone of another.
        bad_rules = rules - {"skeleton.lesson_taught"}
        good = not bad_rules
        ok &= good
        if not good:
            print("  FAIL  %-58s %s" % (e["id"], "; ".join(sorted(bad_rules))))
    print("  %s  every client accepted example clears structural clone checks" % ("PASS" if ok else "FAIL"))

    # Closed-list, retired-lesson, house-shell, and 2026-12-13 anti-templating regression tests (enforce_closed=True):
    print("closed-strategy, retired-lesson, and 2026-12-13 anti-templating regression checks:")
    vocab = load_vocab()
    closed = load_closed()
    fam_of = closed["fam_of"]
    by_key = closed["by_key"]
    own_banned = closed.get("own_banned") or {}
    pstat = pipeline_statuses()
    teach = library_entries() + entries_from_cards(allc)
    own_fams = set()
    runs_fams = set()
    for e in entries_from_cards(allc):
        if not e["lineage"] and (e["status"] == "approved" or pstat.get(e["task"]) in ("APPROVED", "SUBMITTED")):
            for cl in (e["skeleton"].get("lessons") or []):
                own_fams.add(fam_of.get(cl, cl))
        if not e["lineage"] and pstat.get(e["task"]) == "RUNS":
            for cl in (e["skeleton"].get("lessons") or []):
                runs_fams.add(fam_of.get(cl, cl))
    fresh = [les for les in vocab["lessons"]
             if not carriers(les, teach) and les not in by_key and les not in own_banned
             and fam_of.get(les, les) not in own_fams and fam_of.get(les, les) not in runs_fams][:3]

    # Synthetic live cards to verify house_shell saturation even on an empty clean-slate cards/ folder:
    synth_shell_cards = list(allc) + [
        {"task": "synth_live_%d" % i, "architecture": 1, "drawn": "2026-12-13", "skeleton": {
            "decision_form": "set_over_threshold", "answer_pattern": "naive_set_swaps_members",
            "combination_structure": "counterfactual_or_program_verdict",
            "lessons": fresh[:1], "mechanisms": ["synth_%d" % i],
            "detection": ["second_source_at_other_grain"], "moves": ["simulate_with_fitted_inputs"],
            "file_roles": ["primary_record", "second_grain_source"],
        }} for i in range(3)
    ]

    probes = [
        ("closed strategy + retired lesson + banned template", allc, {
            "task": "probe_closed_repeat", "architecture": 1, "drawn": "2026-12-13",
            "skeleton": {
                "decision_form": "set_over_threshold", "answer_pattern": "naive_set_swaps_members",
                "combination_structure": "additive_channels_vs_unit_threshold",
                "lessons": ["selection_on_peak_baseline", "state_dependent_observation_intensity"],
                "mechanisms": ["probe_closed"], "detection": ["second_source_at_other_grain"],
                "moves": ["simulate_with_fitted_inputs"], "file_roles": ["primary_record", "governing_standard"],
            },
        }, {"skeleton.closed_strategy", "skeleton.own_approved_lesson", "skeleton.banned_house_template"}),
        ("saturated non-generic house shell blocked", synth_shell_cards, {
            "task": "probe_house_shell", "architecture": 1, "drawn": "2026-12-13",
            "skeleton": {
                "decision_form": "set_over_threshold", "answer_pattern": "naive_set_swaps_members",
                "combination_structure": "counterfactual_or_program_verdict",
                "lessons": fresh,
                "mechanisms": ["probe_shell"], "detection": ["second_source_at_other_grain"],
                "moves": ["simulate_with_fitted_inputs"], "file_roles": ["primary_record", "second_grain_source"],
            },
        }, {"skeleton.house_shell"}),
        ("2026-12-13 draw missing combination_structure", allc, {
            "task": "probe_missing_combo", "architecture": 1, "drawn": "2026-12-13",
            "skeleton": {
                "decision_form": "forecast_figure_with_range", "answer_pattern": "robust_call_figures_graded",
                "lessons": fresh,
                "mechanisms": ["probe_missing"], "detection": ["second_source_at_other_grain"],
                "moves": ["simulate_with_fitted_inputs"], "file_roles": ["primary_record", "second_grain_source"],
            },
        }, {"skeleton.combination_structure_missing"}),
        ("retired state_dependent_observation_intensity blocked", allc, {
            "task": "probe_mmpp_ban", "architecture": 1, "drawn": "2026-12-13",
            "skeleton": {
                "decision_form": "forecast_figure_with_range", "answer_pattern": "robust_call_figures_graded",
                "combination_structure": "multi_period_trajectory_or_timing",
                "lessons": ["state_dependent_observation_intensity", fresh[0], fresh[1]],
                "mechanisms": ["probe_mmpp"], "detection": ["second_source_at_other_grain"],
                "moves": ["simulate_with_fitted_inputs"], "file_roles": ["primary_record", "second_grain_source"],
            },
        }, {"skeleton.own_approved_lesson"}),
    ]
    for label, card_pool, pcard, must_have in probes:
        blocks = {f["rule"] for f in findings(pcard, card_pool, enforce_closed=True) if f["level"] == "BLOCK"}
        good = must_have <= blocks
        ok &= good
        print("  %s  %-58s got %s" % ("PASS" if good else "FAIL", label, ", ".join(sorted(blocks)) or "none"))

    probe = {"task": "probe_forecast", "architecture": 1, "drawn": "2026-12-13", "skeleton": {
        "decision_form": "forecast_figure_with_range", "answer_pattern": "robust_call_figures_graded",
        "combination_structure": "multi_period_trajectory_or_timing", "lessons": fresh,
        "mechanisms": ["probe_mechanism"], "detection": ["second_source_at_other_grain"],
        "moves": ["simulate_with_fitted_inputs"], "file_roles": ["primary_record", "second_grain_source", "schedule_or_plan"]}}
    blocks = [f for f in findings(probe, allc, enforce_closed=True) if f["level"] == "BLOCK"]
    good = len(fresh) == 3 and not blocks
    ok &= good
    print("  %s  %-58s %s" % ("PASS" if good else "FAIL", "fresh open draw (%s)" % ", ".join(fresh),
          "no BLOCK" if not blocks else "; ".join(f["rule"] for f in blocks)))
    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def cmd_open():
    """The genuinely open menu for a draw: lessons NOT on the client's 55-strategy closed list, NOT taught by
    accepted client tasks, NOT retired for Fellow-ID reuse, NOT in RUNS, and NOT already used (by key or
    synonym family) in our own approved/submitted builds."""
    vocab = load_vocab()
    cards = load_cards()
    closed = load_closed()
    pstat = pipeline_statuses()
    by_key = closed["by_key"]
    fam_of = closed["fam_of"]
    own_banned = closed.get("own_banned") or {}
    teach = library_entries() + [e for e in entries_from_cards(cards) if e.get("status") in TEACHING]
    own_fams = set()
    runs_fams = set()
    for e in entries_from_cards(cards):
        if not e["lineage"] and (e["status"] == "approved" or pstat.get(e["task"]) in ("APPROVED", "SUBMITTED")):
            for cl in (e["skeleton"].get("lessons") or []):
                own_fams.add(fam_of.get(cl, cl))
        if not e["lineage"] and pstat.get(e["task"]) == "RUNS":
            for cl in (e["skeleton"].get("lessons") or []):
                runs_fams.add(fam_of.get(cl, cl))
    live = {}
    for c in cards:
        if c.get("architecture_spent") or pstat.get(c.get("task")) in ("RETIRED", "RETURNED"):
            continue
        for les in ((c.get("skeleton") or {}).get("lessons") or []):
            live.setdefault(les, []).append("%s v%s" % (c.get("task"), arch_num(c.get("architecture"))))
    rows = [(len(live.get(les, [])), les) for les in vocab["lessons"]
            if not carriers(les, teach) and les not in by_key and les not in own_banned
            and fam_of.get(les, les) not in own_fams and fam_of.get(les, les) not in runs_fams]
    rows.sort()
    print("genuinely open lessons (off closed list, untaught, unused by approved/submitted/RUNS/banned builds):")
    for n, les in rows:
        print("  %-42s %s%s" % (les, vocab["lessons"][les][:150],
                                ("   [ours: " + ", ".join(live[les][:4]) + "]") if n else ""))
    print("%d genuinely open of %d lessons (%d vocab keys mapped to the 55 closed strategies; %d Fellow-ID retired). "
          "Per James (2026-12-11) & client audit (2026-12-13), every step must turn on an open, non-colliding lesson."
          % (len(rows), len(vocab["lessons"]), len(by_key), len(own_banned)))
    return 0


def cmd_closed():
    """Print the client's 55 closed Overused Stumping Strategies, their mapped vocab keys, and closed settings."""
    closed = load_closed()
    print("Client Overused Stumping Strategies (as of %s): %d closed strategies" % (closed["as_of"], len(closed["strategies"])))
    print("Rule (James, Handshake AI, 2026-12-11): NO independent step may rely on any closed strategy to decide that step.\n")
    for s in closed["strategies"]:
        keys = ", ".join(s.get("lesson_keys") or []) or "(text/design check)"
        print("  %-5s (%2d tasks) %-66s [%s]" % (s["id"], s["accepted_tasks"], s["title"][:66], keys))
    print("\nClosed settings:")
    for cs in closed["closed_settings"]:
        print("  %-5s %s (keywords: %s)" % (cs["id"], cs["title"], ", ".join(cs["keywords"])))
    print("\nSynonym families enforced against our approved/submitted builds:")
    for fam, keys in sorted(closed["families"].items()):
        print("  %-32s %s" % (fam, ", ".join(keys)))
    return 0


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "open":
        return cmd_open()
    if cmd == "closed":
        return cmd_closed()
    if cmd == "check" and len(argv) > 1:
        return cmd_check(argv[1])
    if cmd == "lessons":
        n = 1
        if "--min" in argv:
            n = int(argv[argv.index("--min") + 1])
        return cmd_lessons(n)
    if cmd == "matrix":
        return cmd_matrix()
    if cmd == "validate":
        return cmd_validate()
    if cmd == "selftest":
        return cmd_selftest()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
