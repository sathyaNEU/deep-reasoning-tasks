#!/usr/bin/env python3
"""corelib.py: the checker every task's generator/core.py ends on (stumping §4,
references/core-method.md). The architect writes the world and the estimators; this file decides whether what they
print is a core, and at which level. It is arithmetic on the spec: nothing here reads a prompt or solves a task.

    # taskNN/generator/core.py
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".agents", "skills", "stumping"))
    import corelib
    spec = {...}                      # built from the world's arrays, never typed
    sys.exit(corelib.run(spec))       # prints the core table and CORE PASS level N, or CORE FAIL

    python3 .agents/skills/stumping/corelib.py selftest

The spec:

  call      "lines" (each member is read against its own line or lines; the default) or "top_k" (the call is the k
            members with the largest figures; give "k")
  members   {name: {"lines": [x, ...],          one line, or several for a banded call ("top_k": omit)
                    "truth": x,                  the world's own value
                    "golden": x,                 the golden estimator's figure from what the files hold
                    "family": [x, ...],          twelve or more defensible rebuilds of the golden's conventions
                    "routes": {"direct": x, "rigorous": x, ...}}}   the pack's most direct evidence read raw, and
                                                 the most rigorous standard design the pack affords; both required
  stumps    {id: {"axis": who | what | when | against | unit,
                  "opens": member,               the member this judgment brings back
                  "said_out_loud": sentence,     the stump's problem as if the prompt carried it
                  "steps_left": n,               dependent steps still to do once that sentence is known
                  "precedents": [ids],           loss or named_assumption ids in references/precedents.json
                  "sides": {"over": {member: x, ...}}}}   every member's figure with this stump alone pushed past
                                                 its fitted value to the far end a run might set (the default's
                                                 mirror) and
                                                 everything else golden; it files a wrong call too, so a run that
                                                 over-corrects the stump does not land the call
  lattice   {"S1": {member: x, ...}, "S1+S2": {...}, ...}   every member's figure with exactly those stumps made
            the hurried way and everything else golden. Required keys: each stump alone, all together (the reflex
            route), and all but one (each stump fixed alone on the reflex route).
  referee   {"slice": text, "covers_target": false, "truth": x, "golden": x, "rivals": {route: x, ...}}, or
  falsification {"check": text, "observes_target": false, "truth": x, "golden": x, "rivals": {route: x, ...}}
            what forces the call between estimators. A referee is a slice where the hidden quantity is known; a
            falsification check is a statistic of the members' own records that the golden's model reproduces and
            each rival's misses (example 17's within-group share across the deadline bands), with no file observing
            the target or a stump's quantity. One of the two is required. A referee is a calibration set first: a
            pack that ships one prices the calibrated run route on it.
  run_routes {"generous": {member: x, ...}, "calibrated": {member: x, ...} | {"none": why},
              "hedge": {member: x, ...}, "cutoff": {member: x, ...} | {"none": why}}
            the routes frontier runs were seen to take, each implemented on the world's arrays and each filing a
            wrong call (the approved sheets of
            2026-11-14; examples 16 and 17). generous: every correction the pack suggests applied in full, at the
            strength the data allows, with the estimate's uncertainty integrated into the figure (expected counts
            over a fitted spread, not a point plug). calibrated: the whole chain calibrated end to end on any slice
            that observes the target or a stump's quantity, conditioned on every other instrument shipped, and
            carried to the members ("none" only when no file observes either). hedge: every signal noticed and
            reported as a sensitivity, the face value kept as the central figure. cutoff: each signal handled by a
            filter, a threshold or a subset instead of a fitted model ("none" when no signal admits one). Across
            the lattice and these routes the misses fall on both sides of a line, so no blanket adjustment lands the
            call; each route is priced on the rubric like the rigorous standard one, its member figures read from
            its map and every other figure from the figure's "routes". A route that takes a free setting (the cut
            of a filter, the slice a calibration is run on, the share a hedge keeps) is implemented against each
            stump's own mechanism and priced over its whole family: every setting a run could choose is a further
            key "<route>:<label>" ({member: x}), and every one of them files a wrong call.
  profile   "each" (the default) or "pairs", how the call depends on the hard steps (the reviewer guide of 2026-12-08,
            guidelines/client/review-guide-2026-12-08.md). "each": every stump dropped alone moves its member's call
            (the guide's FX example: a run that does one step well and the other badly lands on a different call).
            "pairs" (v6 steps only): no stump dropped alone moves any member's call, each single shortcut leaves every
            member it moves PAIR_ROOM honest spreads or more from its line, and every pair of hard steps lost files
            a wrong call (the guide's retail example: any one short route still says sign, any two flip it). Every
            other row binds both profiles; under "pairs" a stump over-corrected alone may keep the call.
  steps     {step id: {"title": text, "stumps": [stump ids], "share": points (optional)}}   the client's spec of
            2026-12-07 (guidelines/client/guidelines-2026-12-07.md): one main recommendation fed by three or more
            independent steps, at least two of them hard. A step with one or more stumps is a hard step; a step with
            none is a demanding, fully specified step every run is expected to make. Every stump sits in exactly one
            step. A step's share defaults to an even split of the 75 points the steps share, a non-hard step held to
            20 and what it gives up spread over the hard steps, each capped at 30.
  figures   every figure the answer blocks will state (the recommendation is the call itself and is not listed).
            Each figure sentence of the blocks is one rubric criterion, all or nothing: figures stated in one
            sentence share a "sentence" id and are earned together, and a figure with none is its own sentence:
            {"id": "F3", "step": step id ("other" for a small supporting ask in the ten-point instruction bucket),
             "weight": 1.0 (relative inside its step), "sentence": id (optional),
             "member": name}                     the member's own figure: golden, family, lattice and routes are
                                                 read from the member, or
            {"id": ..., "step": ..., "golden": x, "family": [x, ...] (twelve or more), "band": [lo, hi] (optional:
             the family's range with a quarter of its width as room on each side; "exact": true for a count or a
             set, which carries neither),
             "lattice": {"S1": x, "S1+S2": x, ...},   the figure on the same keys as the members' lattice
             "routes": {"rigorous": x}}               the figure on the most rigorous standard route
            A settled build's figures carry "block" ("component" or "ask") instead (the legacy rows below).

The v6 rubric (the Holistic Audit v6, guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md, C1): the
final recommendation is one item at 15, instruction following and small supporting asks about 10 (every run earns
them), and the independent steps share 75, each step with everything that fails with it 20 to 30 and never above 30,
no single item at 20 or more. Nothing is graded across steps and there is no follow-through credit, so every graded
figure belongs to exactly one step and moves only with that step's stumps; a figure that needs two steps right is a
Combine figure and is not graded (only the call is). A route earns a criterion when every figure of its sentence sits
inside the figure's band stretched by NEAR_MISS about the golden, and never narrower than the audit's floor of 3% of
the value on each side (C1 rule 4). corelib prices every lattice key, the rigorous standard route and the runs'
routes on that rubric. The client's own arithmetic (one step lost 0.60 to 0.75, two steps lost and the call 0.35)
sets the rows: three or more steps, two or more hard; the pair test in arithmetic (a figure of one step earned on
every other step's stump lost alone); each hard step losing at least half its points with its own stump; the points
shape; two hard steps lost earning TWO_LOST_MAX or under; the reflex route REFLEX_MAX_V6 or under; one stump fixed
alone on the reflex route earning more, a third at most; the rigorous route and every run route TWO_LOST_MAX or
under; and every stump's coded one-fact shortcut (the obvious fix once its mechanism is named, "one_fact_shortcut":
{"members": {member: x}, "figures": {figure id: x}}) missing its step's band or the call (the audit's Part D step
1: a shortcut that lands both makes the step a catch, not a hard step). Level 5 is four or more steps, or three all
hard; level 4 is three steps with two hard (the audit's scores 5 and 4).

The rows bind every build not yet submitted (the client returns every earlier task and approves only tasks in this
spec), every unfiled draw and a spec with "rubric": "v6". A SUBMITTED, APPROVED or RETIRED build, or a spec with
"rubric": "legacy", meets the legacy rows instead (the rubric of 11/20: 18 to the recommendation, about 20 to the
critical components, about 53 to the asks, 9 to instruction following, a run that loses one stump at ONE_LOST_MAX or
under, the reflex route at REFLEX_MAX or under, each critical component falling with one stump alone, and the v4-ECF
rows for a card registered from V4_HARDENED_FROM), with a WARN that it must be re-rooted before any re-ship.
spec["waivers"] ({row name: the ruling, with its date}) turns the two legacy rubric rows from FAIL to WARN; no v6 row
can be waived.
"""
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AXES = ("who", "what", "when", "against", "unit")
WORTH = 3.0          # a stump's worth on its member, over the honest family's spread there
REFEREE = 3.0        # each rival's error on the referee slice, over the golden's
FAMILY_MIN = 12
STEPS_MIN = 3
BLOCKS = {"recommendation": 18.0, "components": 20.0, "asks": 53.0, "instruction": 9.0}
# Holistic Audit v4 realistic rubric model: 1 check per figure (no multi-figure sentence bundling),
# 48% combined recommend+components (matching v4's 45-55% recommend share), 7% IF, and worst-case
# Error Carried Forward (ECF) on arithmetic rollups/totals tagged "ecf": true.
V4_BLOCKS = {"recommendation": 14.0, "components": 34.0, "asks": 45.0, "instruction": 7.0}
ONE_LOST_MAX = 50.0  # what a run that loses any one stump, and nothing else, may still earn (the bar is 60)
V4_TWO_LOST_MAX = 35.0  # with 2+ stumps lost under v4-ECF, scores land in the 20s-35s (never borderline 55-65)
V4_REFLEX_MAX = 25.0    # zero-stump / naive run under v4-ECF (0 free texture/base asks)
REFLEX_MAX = 30.0    # what the reflex route (every stump lost) may earn; the design aims at the twenties
HINT_MAX = 100.0 / 3  # what fixing one stump alone on the reflex route may add
WAIVABLE = ("one stump lost, the run stays under the bar", "the reflex route on the rubric")
BAND_ROOM = 0.25     # a default band: the family's range and a quarter of its width on each side
NEAR_MISS = 1.5      # a figure counts as lost only outside its band stretched by this about the golden
INDEPENDENT_FROM = "2026-11-21T08:00:00Z"   # the client's guidelines of 11/20: the critical components independent
RUN_ROUTES = ("generous", "calibrated", "hedge", "cutoff")
PROFILES = ("each", "pairs")   # each hard stump alone moves the call, or none alone does and every pair of hard steps does
PAIR_ROOM = 2.0      # profile "pairs": a single shortcut leaves every member it moves this many honest spreads from its line
RUNS_FROM = "2026-11-21T21:45:00Z"   # the gates' opponent is the runs' recorded routes
V4_HARDENED_FROM = "2026-11-23T21:00:00Z"   # task27/task9/task1 returns: v4-ECF split rubric, coupled matrix, coded one-fact catch check
# The client's spec of 2026-12-07 (Batch 5) and its Holistic Audit v6 rubric
V6_FROM = "2026-12-07T00:00:00Z"
V6_BLOCKS = {"recommendation": 15.0, "steps": 75.0, "instruction": 10.0}
MIN_STEPS, MIN_HARD = 3, 2
STEP_MIN, STEP_MAX, ITEM_MAX = 20.0, 30.0, 20.0   # a step's share 20 to 30, never above 30; no item at 20 or more
TWO_LOST_MAX = 45.0     # two hard steps lost: the run lands under the bar of 50 with room (three steps: 35)
REFLEX_MAX_V6 = 35.0    # every stump lost: instruction following and any demanding non-hard step stay earned
BAND_FLOOR = 0.03       # the audit's floor: a modelled figure's band is at least 3% of its value on each side
SETTLED = ("SUBMITTED", "APPROVED", "RETIRED")


def _key(ids):
    return "+".join(sorted(ids))


def _band(x, lines):
    return sum(1 for l in sorted(lines) if x >= l)


def _calls(spec, figures):
    """The call a set of figures files: a band per member, or the top-k set."""
    members = spec["members"]
    if spec.get("call", "lines") == "top_k":
        k = int(spec.get("k", 1))
        order = sorted(members, key=lambda m: (-figures[m], m))
        return tuple(sorted(order[:k]))
    return tuple(_band(figures[m], members[m]["lines"]) for m in sorted(members))


def _member_call(spec, m, x, figures=None):
    if spec.get("call", "lines") == "top_k":
        f = dict(figures)
        f[m] = x
        return m in _calls(spec, f)
    return _band(x, spec["members"][m]["lines"])


def _room(spec, m, x, golden):
    """How far a member's figure sits from the nearest edge of its call: its nearest line, or for a top-k call the
    k-th largest of the other members' golden figures."""
    if spec.get("call", "lines") == "top_k":
        k = int(spec.get("k", 1))
        others = sorted((v for n, v in golden.items() if n != m), reverse=True)
        return abs(x - others[k - 1]) if len(others) >= k else float("inf")
    lines = spec["members"][m]["lines"]
    return min(abs(x - l) for l in lines) if lines else float("inf")


def _precedent_kinds():
    try:
        rows = json.load(open(os.path.join(HERE, "references", "precedents.json")))["precedents"]
        return {r["id"]: r["kind"] for r in rows}
    except Exception:
        return {}


def _registered(spec):
    """When the card of the task this core belongs to was registered ("" for an unfiled draw or a selftest). The
    task is read from the spec's label, or from the folder of the core.py that is running (taskNN/generator)."""
    m = re.match(r"\s*((?:[a-z]+_)?task\d+)\b", str(spec.get("task") or ""))
    if not m and not spec.get("task"):
        main = getattr(sys.modules.get("__main__"), "__file__", "") or ""
        m = re.search(r"((?:[a-z]+_)?task\d+)[\\/]generator[\\/][^\\/]+$", os.path.abspath(main)) if main else None
    if not m:
        return ""
    try:
        card = os.path.join(HERE, "..", "fingerprint", "cards", m.group(1) + ".json")
        return json.load(open(card)).get("registered") or ""
    except Exception:
        return ""


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _same(a, b):
    if _num(a) and _num(b):
        return abs(a - b) <= 1e-9 * max(1.0, abs(b))
    if isinstance(a, (list, tuple, set)) and isinstance(b, (list, tuple, set)):
        return sorted(map(str, a)) == sorted(map(str, b))
    return str(a).strip().lower() == str(b).strip().lower()


def _figures(spec, lat):
    """Every graded figure resolved to its block, weight, golden, band, family and its value on each lattice key."""
    out, problems = [], []
    members = spec.get("members") or {}
    blocks = {"component": "components", "components": "components", "ask": "asks", "asks": "asks"}
    for f in spec.get("figures") or []:
        fid = str(f.get("id") or f.get("member") or "?")
        m = f.get("member")
        if m is not None:
            if m not in members:
                problems.append("%s names no member" % fid)
                continue
            golden, family = members[m]["golden"], list(members[m].get("family") or [])
            values = {k: v.get(m) for k, v in lat.items()}
            routes = dict(members[m].get("routes") or {})
        else:
            golden, family = f.get("golden"), list(f.get("family") or [])
            values = {_key(k.split("+")): v for k, v in (f.get("lattice") or {}).items()}
            routes = {}
        routes.update(f.get("routes") or {})
        band = f.get("band")
        if band is None and _num(golden) and family:
            lo, hi = min(family + [golden]), max(family + [golden])
            band = [lo - BAND_ROOM * (hi - lo), hi + BAND_ROOM * (hi - lo)]
        block = blocks.get(str(f.get("block") or "").lower())
        step = str(f["step"]) if f.get("step") is not None else None
        if block is None and step is None:
            problems.append("%s has no step (or, on a settled build, no block)" % fid)
        exact = bool(f.get("exact")) or not _num(golden)
        if "ecf" in f or "rollup" in f:
            is_ecf = bool(f.get("ecf") or f.get("rollup"))
        else:
            # Auto-detect arithmetic rollups (totals, EUR/USD sums, shares, corridor/quarter sums) on non-member asks
            # because Holistic Audit v3/v4 routinely applies Error Carried Forward to them (task27: 18 pts, task9: 30 pts).
            is_ecf = (
                block == "asks"
                and m is None
                and bool(re.search(
                    r"(?:^|_)(?:total|sum|eur|usd|cost|avoidable|share|pct|remed_days|corridor|quarter|q[1-4]|bhv|ham|whv)(?:$|_|\d)",
                    fid.lower(),
                ))
            )
        out.append({"id": fid, "block": block, "weight": float(f.get("weight", 1.0)), "golden": golden,
                    "band": None if exact else band, "family": family, "values": values, "routes": routes,
                    "member": m, "exact": exact, "sentence": str(f.get("sentence") or fid),
                    "ecf": is_ecf, "step": step})
    return out, problems


def _v4_enforced(spec):
    if spec.get("v4_hardened"):
        return True
    reg = _registered(spec)
    return bool(reg) and reg >= V4_HARDENED_FROM


def _criteria(fs):
    """The figures of one block as rubric criteria: the figures of one sentence are one criterion."""
    crit = {}
    for f in fs:
        crit.setdefault(f["sentence"], []).append(f)
    return list(crit.values())


def _earned(f, x):
    """True when a route's value earns the figure: inside the band stretched by NEAR_MISS about the golden."""
    g, band = f["golden"], f["band"]
    if x is None:
        return False
    if not _num(g) or not _num(x) or band is None:
        return _same(x, g)
    return g - NEAR_MISS * (g - band[0]) <= x <= g + NEAR_MISS * (band[1] - g)


def _score(figs, call_right, value_of):
    """What a route earns on the rubric: instruction-following, the recommendation, and each figure it lands."""
    e = BLOCKS["instruction"] + (BLOCKS["recommendation"] if call_right else 0.0)
    for b in ("components", "asks"):
        crit = _criteria([f for f in figs if f["block"] == b])
        tot = sum(max(f["weight"] for f in c) for c in crit)
        if tot > 0:
            e += BLOCKS[b] * sum(max(f["weight"] for f in c) for c in crit
                                 if all(_earned(f, value_of(f)) for f in c)) / tot
    return e


def _score_v4(figs, call_right, value_of, apply_ecf=True):
    """Holistic Audit v4 realistic rubric score: one independent check per figure (C1.7),
    48% recommend+components (C1.2), 7% IF, and worst-case ECF credit on arithmetic rollups."""
    e = V4_BLOCKS["instruction"] + (V4_BLOCKS["recommendation"] if call_right else 0.0)
    for b in ("components", "asks"):
        fs = [f for f in figs if f["block"] == b]
        tot = sum(f["weight"] for f in fs)
        if tot > 0:
            e += V4_BLOCKS[b] * sum(
                f["weight"] for f in fs
                if (apply_ecf and f.get("ecf")) or _earned(f, value_of(f))
            ) / tot
    return e


def _status(spec):
    """The build's pipeline.json status ("" for an unfiled draw or a selftest), found the way _registered finds the
    card."""
    m = re.match(r"\s*((?:[a-z]+_)?task\d+)\b", str(spec.get("task") or ""))
    if not m and not spec.get("task"):
        main = getattr(sys.modules.get("__main__"), "__file__", "") or ""
        m = re.search(r"((?:[a-z]+_)?task\d+)[\\/]generator[\\/][^\\/]+$", os.path.abspath(main)) if main else None
    if not m:
        return ""
    try:
        pj = os.path.join(HERE, "..", "..", "..", m.group(1), "pipeline.json")
        return str(json.load(open(pj)).get("status") or "").upper()
    except Exception:
        return ""


def _mode(spec):
    """"v6" (the spec of 2026-12-07) for every build not yet submitted, an unfiled draw and a spec that asks for it;
    "legacy" for a SUBMITTED, APPROVED or RETIRED build or a spec that asks for it."""
    r = str(spec.get("rubric") or "").strip().lower()
    if r in ("v6", "legacy"):
        return r
    return "legacy" if _status(spec) in SETTLED else "v6"


def _steps(spec):
    """{step id: {"title", "stumps": [ids], "hard": bool, "share": float or None}} from spec["steps"]."""
    out = {}
    for k, v in (spec.get("steps") or {}).items():
        v = v or {}
        st = [str(s) for s in (v.get("stumps") or [])]
        out[str(k)] = {"title": str(v.get("title") or k), "stumps": st, "hard": bool(st),
                       "share": float(v["share"]) if _num(v.get("share")) else None}
    return out


def _shares(steps):
    """Each step's points out of the 75 the steps share (the audit's C1 rule 2): a declared share is kept; otherwise
    the rest is split evenly, a non-hard step is held to 20 and what it gives up goes to the hard steps, each capped
    at 30."""
    ids = sorted(steps)
    out = {k: steps[k]["share"] for k in ids if steps[k]["share"] is not None}
    rest = [k for k in ids if k not in out]
    if rest:
        even = (V6_BLOCKS["steps"] - sum(out.values())) / len(rest)
        out.update({k: even for k in rest})
        spare = 0.0
        for k in rest:
            if not steps[k]["hard"] and out[k] > STEP_MIN:
                spare += out[k] - STEP_MIN
                out[k] = STEP_MIN
        hard = [k for k in rest if steps[k]["hard"]]
        while spare > 1e-9:
            room = [k for k in hard if out[k] < STEP_MAX - 1e-9]
            if not room:
                break
            add = spare / len(room)
            for k in room:
                take = min(add, STEP_MAX - out[k])
                out[k] += take
                spare -= take
    return out


def _earned_v6(f, x):
    """_earned under the audit's floor: a modelled figure's band is never narrower than 3% of its value each side."""
    g, band = f["golden"], f["band"]
    if x is None:
        return False
    if not _num(g) or not _num(x) or band is None:
        return _same(x, g)
    lo = min(g - NEAR_MISS * (g - band[0]), g - BAND_FLOOR * abs(g))
    hi = max(g + NEAR_MISS * (band[1] - g), g + BAND_FLOOR * abs(g))
    return lo <= x <= hi


def _step_criteria(figs, step):
    return _criteria([f for f in figs if f.get("step") == step])


def _step_kept(figs, step, value_of):
    """The share of a step's criteria weight a route earns (0 to 1)."""
    crit = _step_criteria(figs, step)
    tot = sum(max(f["weight"] for f in c) for c in crit)
    if tot <= 0:
        return 0.0
    return sum(max(f["weight"] for f in c) for c in crit if all(_earned_v6(f, value_of(f)) for f in c)) / tot


def _score_v6(figs, shares, call_right, value_of):
    """What a route earns on the v6 rubric: instruction following and small asks (10, every run earns them), the
    recommendation (15) when the call is right, and each step's share by the criteria it lands."""
    e = V6_BLOCKS["instruction"] + (V6_BLOCKS["recommendation"] if call_right else 0.0)
    for k, share in shares.items():
        e += share * _step_kept(figs, k, value_of)
    return e


def _route_score(spec, figs, route, gcall, scorer=None):
    """(score, the figure with no value on the route) for a named route such as the rigorous standard one. A member
    with no value on the route is taken as right there (a forced member)."""
    members = spec["members"]
    vals = {}
    for f in figs:
        x = f["routes"].get(route)
        if x is None and f["member"] is not None:
            x = f["golden"]
        if x is None:
            return None, f["id"]
        vals[f["id"]] = x
    mfig = {m: (members[m].get("routes") or {}).get(route, members[m]["golden"]) for m in members}
    return (scorer or _score)(figs, _calls(spec, mfig) == gcall, lambda f: vals[f["id"]]), None


def _run_maps(spec):
    """({route: {member: x}} for the run routes given as a figure per member, [the routes missing or malformed])."""
    names = sorted(spec.get("members") or {})
    rr = spec.get("run_routes") or {}
    maps, absent = {}, []
    for name in RUN_ROUTES:
        v = rr.get(name)
        if isinstance(v, dict) and names and all(m in v and _num(v[m]) for m in names):
            maps[name] = {m: float(v[m]) for m in names}
        elif name in ("calibrated", "cutoff") and isinstance(v, dict) and len(str(v.get("none") or "").strip()) >= 20:
            continue
        else:
            absent.append(name)
    return maps, absent


def _run_family(spec):
    """{"<route>:<label>": {member: x}} for the further settings of the run routes (every cut, slice or share a run
    could choose), and [the keys that are malformed]."""
    names = sorted(spec.get("members") or {})
    fam, bad = {}, []
    for k, v in (spec.get("run_routes") or {}).items():
        if ":" not in str(k):
            continue
        if str(k).split(":", 1)[0] in RUN_ROUTES and isinstance(v, dict) and names and all(
                m in v and _num(v[m]) for m in names):
            fam[k] = {m: float(v[m]) for m in names}
        else:
            bad.append(str(k))
    return fam, bad


def _run_route_score(spec, figs, name, mp, gcall, scorer=None):
    """(score, the figure with no value on the route) for one of the runs' recorded routes: a member's figure from the
    route's map, every other figure from its "routes"."""
    vals = {}
    for f in figs:
        x = mp[f["member"]] if f["member"] is not None else f["routes"].get(name)
        if x is None:
            return None, f["id"]
        vals[f["id"]] = x
    return (scorer or _score)(figs, _calls(spec, mp) == gcall, lambda f: vals[f["id"]]), None


def earnings(spec):
    """{"figs", "earn": {lattice key: score}, "rigorous": score or None} for a spec whose lattice is complete."""
    lat = {_key(k.split("+")): v for k, v in (spec.get("lattice") or {}).items()}
    names = sorted(spec["members"])
    gcall = _calls(spec, {m: spec["members"][m]["golden"] for m in names})
    figs, _ = _figures(spec, lat)
    earn = {}
    for k, v in lat.items():
        if all(k in f["values"] for f in figs):
            earn[k] = _score(figs, _calls(spec, v) == gcall, lambda f, k=k: f["values"][k])
    return {"figs": figs, "earn": earn, "rigorous": _route_score(spec, figs, "rigorous", gcall)[0] if figs else None}


def check(spec):
    """Returns (rows, level). rows are (name, PASS | FAIL | WARN, detail)."""
    rows = []
    waivers = {k: v for k, v in (spec.get("waivers") or {}).items() if k in WAIVABLE}

    def row(name, ok, detail, warn=False):
        if not ok and not warn and name in waivers:
            warn, detail = True, "%s; waived by the author's ruling: %s" % (detail, waivers[name])
        rows.append((name, "PASS" if ok else ("WARN" if warn else "FAIL"), detail))
        return ok

    members, stumps, lattice = spec.get("members") or {}, spec.get("stumps") or {}, spec.get("lattice") or {}
    names = sorted(members)
    sids = sorted(stumps)
    if not row("shape", len(names) >= 2 and len(sids) >= 2,
               "%d members, %d stumps (two or more of each)" % (len(names), len(sids))):
        return rows, 0
    golden = {m: members[m]["golden"] for m in names}
    truth = {m: members[m]["truth"] for m in names}
    gcall = _calls(spec, golden)

    # 1. the golden files the world's own call
    row("golden files the truth's call", gcall == _calls(spec, truth),
        "golden %s, truth %s" % (gcall, _calls(spec, truth)))

    # 2. the honest family: twelve or more rebuilds, one call
    spread = {}
    fam_ok, short = True, []
    n_var = min(len(members[m].get("family") or []) for m in names)
    for m in names:
        fam = members[m].get("family") or []
        spread[m] = max([abs(v - golden[m]) for v in fam] or [0.0])
        if len(fam) < FAMILY_MIN:
            short.append(m)
    for i in range(n_var):
        if _calls(spec, {m: members[m]["family"][i] for m in names}) != gcall:
            fam_ok = False
    row("variant battery", not short and fam_ok,
        "%d variants, the call holds under every one" % n_var if (not short and fam_ok) else
        ("fewer than %d variants on %s" % (FAMILY_MIN, ", ".join(short)) if short else "a variant moves the call"))

    # 3. the lattice is complete (v6 adds each hard step's own stumps and every pair of hard steps)
    mode = _mode(spec)
    steps = _steps(spec) if mode == "v6" else {}
    hard_ids = sorted(k for k in steps if steps[k]["hard"])
    need = {_key([s]) for s in sids} | {_key(sids)} | {_key([t for t in sids if t != s]) for s in sids}
    for k in hard_ids:
        own = [s for s in steps[k]["stumps"] if s in stumps]
        if own:
            need.add(_key(own))
    for a, b in itertools.combinations(hard_ids, 2):
        both = [s for s in steps[a]["stumps"] + steps[b]["stumps"] if s in stumps]
        if both:
            need.add(_key(both))
    lat = {_key(k.split("+")): v for k, v in lattice.items()}
    missing = sorted(need - set(lat))
    if not row("lattice complete", not missing, "every stump alone, all together, all but one" if not missing
               else "missing: " + ", ".join(missing)):
        return rows, 0
    lcall = {k: _calls(spec, v) for k, v in lat.items()}
    reflex = lat[_key(sids)]
    rcall = lcall[_key(sids)]

    # 4. the reflex route misses, and the members it misses are the open ones
    if spec.get("call", "lines") == "top_k":
        open_members = sorted(set(gcall) ^ set(rcall))
    else:
        open_members = [m for i, m in enumerate(names) if rcall[i] != gcall[i]]
    row("reflex route misses the call", rcall != gcall, "open members: %s" % (", ".join(open_members) or "none"))

    # 5. each stump: worth a multiple, not sufficient alone, and either necessary alone (profile "each") or tolerated
    #    alone with room (profile "pairs", where every pair of hard steps lost files a wrong call)
    profile = spec.get("profile", "each")
    if profile not in PROFILES or (profile == "pairs" and mode != "v6"):
        row("profile", False, "profile %r: give \"each\" (the default) or \"pairs\" (v6 steps only)" % (profile,))
        return rows, 0
    necessary, opened = [], {}
    for s in sids:
        st = stumps[s]
        m = st.get("opens")
        alone = lat[_key([s])]
        flips = lcall[_key([s])] != gcall
        own = m in members and _member_call(spec, m, alone[m], golden) != _member_call(spec, m, golden[m], golden)
        worth = abs(alone[m] - golden[m]) if m in members else 0.0
        mult = worth / spread[m] if (m in members and spread[m] > 0) else float("inf")
        fixed = lcall[_key([t for t in sids if t != s])]
        suff = fixed == gcall
        if profile == "pairs":
            tight = ["%s %.3g from its line (%.3g needed)" % (n, _room(spec, n, alone[n], golden), PAIR_ROOM * spread[n])
                     for n in names if alone[n] != golden[n]
                     and _room(spec, n, alone[n], golden) < PAIR_ROOM * spread[n] - 1e-12]
            ok = not flips and not tight and m in members and mult >= WORTH and not suff
            row("stump %s" % s, ok,
                "dropped alone the call %s%s; worth %.3g on %s (%.1f times the family's spread %.3g); fixed alone on "
                "the reflex route %s" % (
                    "FLIPS (profile pairs: no single shortcut may move it)" if flips else "holds",
                    ("; too close to a line: " + "; ".join(tight)) if tight else
                    (" with %.0f honest spreads of room on every member it moves" % PAIR_ROOM),
                    worth, m, mult, spread.get(m, 0.0), "REACHES the call (one trick)" if suff else "still misses"))
        else:
            ok = flips and own and mult >= WORTH and not suff
            row("stump %s" % s, ok,
                "dropped alone %s its member %s (worth %.3g, %.1f times the family's spread %.3g); fixed alone on the "
                "reflex route %s" % ("moves" if own else "does NOT move", m, worth, mult, spread.get(m, 0.0),
                                     "REACHES the call (one trick)" if suff else "still misses"))
        if ok:
            necessary.append(s)
            if profile == "each":
                opened.setdefault(m, []).append(s)
        if st.get("axis") not in AXES:
            row("stump %s axis" % s, False, "axis %r is not one of %s" % (st.get("axis"), ", ".join(AXES)))
        if int(st.get("steps_left") or 0) < STEPS_MIN or not (st.get("said_out_loud") or "").strip():
            row("stump %s said out loud" % s, False,
                "the sentence that names it must leave %d or more dependent steps (stump-screen test 14)" % STEPS_MIN)
        kinds = _precedent_kinds()
        cited = st.get("precedents") or []
        bad = [p for p in cited if kinds and kinds.get(p) not in ("loss", "named_assumption")]
        if not cited or bad:
            row("stump %s precedents" % s, False, "cite loss or named_assumption ids; %s" %
                ("none cited" if not cited else "not a loss on file: " + ", ".join(bad)))
    if profile == "pairs":
        held = []
        for a, b in itertools.combinations(hard_ids, 2):
            both = [s for s in steps[a]["stumps"] + steps[b]["stumps"] if s in stumps]
            k = _key(both)
            if lcall[k] == gcall:
                held.append("%s+%s" % (a, b))
                continue
            for n in names:
                if _member_call(spec, n, lat[k][n], golden) != _member_call(spec, n, golden[n], golden):
                    opened.setdefault(n, [])
                    opened[n] += [s for s in both if s in necessary and s not in opened[n]]
        row("every pair of hard steps lost files a wrong call", len(hard_ids) >= 2 and not held,
            "no single shortcut moves the call and any two hard steps lost do (profile pairs)" if not held else
            "the call holds with %s lost, so those steps never decide it together" % ", ".join(held))

    # 6. no open member is settled by the direct or the rigorous standard route
    forced = []
    for m in open_members:
        routes = members[m].get("routes") or {}
        for want in ("direct", "rigorous"):
            if want not in routes:
                forced.append("%s has no %s route" % (m, want))
        for r, x in routes.items():
            f = dict(reflex)
            f[m] = x
            if _member_call(spec, m, x, reflex) == _member_call(spec, m, golden[m], golden):
                forced.append("%s is filed right by the %s route (%.4g)" % (m, r, x))
    row("no easier route on an open member", not forced, "; ".join(forced) or
        "the direct and the rigorous standard routes land wrong on every open member")

    # 7. distinct wrong answers
    wrong = {c for c in lcall.values() if c != gcall}
    singles = {lcall[_key([s])] for s in necessary} - {gcall}
    row("distinct wrong answers", len(wrong) >= 2, "%d distinct wrong calls across the lattice, %d among the single "
        "drops" % (len(wrong), len(singles)))

    # 8. what forces the call between estimators: a referee slice, or a falsification check on the members' records
    ref = spec.get("referee") or {}
    fal = spec.get("falsification") or {}
    for kind, obj, flag in (("referee", ref, "covers_target"), ("falsification check", fal, "observes_target")):
        if not obj:
            continue
        gerr = abs(obj["golden"] - obj["truth"])
        rerr = {r: abs(x - obj["truth"]) for r, x in (obj.get("rivals") or {}).items()}
        sep = bool(rerr) and all(e >= REFEREE * max(gerr, 1e-12) for e in rerr.values())
        row(kind, sep and obj.get(flag) is False,
            "golden off by %.3g; rivals off by %s%s" % (gerr, ", ".join("%s %.3g" % kv for kv in sorted(rerr.items())),
            "" if obj.get(flag) is False else (
                "; the slice covers the target, so it is a key, not a referee" if kind == "referee" else
                "; the check observes the target or a stump's quantity, so it is a referee: file it as one")))
    if not ref and not fal:
        row("referee", False, "no referee slice and no falsification check: the call is forced by nothing but the "
            "golden's own method")

    # 8b. the routes frontier runs were seen to take, each implemented on the world's arrays, each filing a wrong call
    rreg = _registered(spec)
    soft = bool(rreg) and rreg < RUNS_FROM
    maps, absent = _run_maps(spec)
    if ref and isinstance((spec.get("run_routes") or {}).get("calibrated"), dict) and "calibrated" not in maps:
        absent.append("calibrated (the pack ships a referee slice, and a referee is a calibration set first: price "
                      "the route that calibrates the whole chain on it and carries it to the members)")
    row("run routes listed", not absent,
        "the four routes the runs take are implemented: %s" % ", ".join(sorted(maps)) if not absent else
        "missing or not a figure for every member: %s (stumping §4)%s" % ("; ".join(absent), "; registered before the rule of %s" % RUNS_FROM[:10] if soft else ""),
        warn=soft)
    fam, badfam = _run_family(spec)
    allmaps = dict(maps, **fam)
    right = sorted(n for n, mp in allmaps.items() if _calls(spec, mp) == gcall)
    row("run routes land wrong", bool(maps) and not right and not badfam,
        ("each files a wrong call: " + "; ".join("%s %s" % (n, _calls(spec, maps[n])) for n in sorted(maps)) +
         ("; with %d further settings, every one wrong" % len(fam) if fam else ""))
        if maps and not right and not badfam else
        ("files the golden's call: " + ", ".join(right)) if right else
        ("malformed family keys: " + ", ".join(badfam)) if badfam else "no run route",
        warn=soft)
    if spec.get("call", "lines") != "top_k":
        dirs = set()
        for mp in list(lat.values()) + list(allmaps.values()):
            for m in names:
                d = _band(mp[m], members[m]["lines"]) - _band(golden[m], members[m]["lines"])
                if d:
                    dirs.add(1 if d > 0 else -1)
        row("both sides of the line", dirs == {1, -1},
            "the shortcuts and the run routes miss above and below the golden's classes" if dirs == {1, -1} else
            "every miss falls %s the golden's class, so a route that errs the other way lands the call" % ("above" if dirs == {1} else "below" if dirs == {-1} else "on neither side of"),
            warn=soft)
    for st_id in sids:
        over = (stumps[st_id].get("sides") or {}).get("over")
        if not (isinstance(over, dict) and all(m in over and _num(over[m]) for m in names)):
            row("stump %s two-sided" % st_id, False,
                "no over-corrected side: give sides.over, the golden with this stump alone pushed past its fitted "
                "value to the far end a run might set, a figure per member (stumping §4, the routes)%s" % (
                    "; registered before the rule of %s" % RUNS_FROM[:10] if soft else ""), warn=soft)
            continue
        oc = _calls(spec, {m: float(over[m]) for m in names})
        if profile == "pairs":
            row("stump %s two-sided" % st_id, True,
                "over-corrected alone the call %s (profile pairs tolerates one error either way; the pairs, the run "
                "routes and both sides of the line decide)" % ("holds" if oc == gcall else "moves (%s)" % (oc,)))
            continue
        row("stump %s two-sided" % st_id, oc != gcall,
            ("lost alone and over-corrected alone both file a wrong call (over: %s)" % (oc,)) if oc != gcall else
            "over-corrected alone it files the golden's call, so a run that errs past the fitted value lands the "
            "call", warn=soft)

    # 9. independence and weight
    axes = {stumps[s].get("axis") for s in necessary}
    row("stumps on different axes", len(axes) >= min(len(necessary), 2),
        "axes: %s" % ", ".join(sorted(a for a in axes if a)), warn=True)

    # 10. the rubric: what each route earns on the figures the answer blocks will state
    if mode == "v6":
        _v6_rows(spec, row, lat, lcall, gcall, sids, steps, hard_ids, need, maps)
        n_hard = [k for k in hard_ids if all(s in necessary for s in steps[k]["stumps"])]
        members_opened = [m for m in opened if m in open_members]
        row("open members opened by different stumps", len(members_opened) >= 2,
            "%d: %s" % (len(members_opened), "; ".join("%s by %s" % (m, "+".join(opened[m])) for m in members_opened)))
        level = 0
        if not any(r[1] == "FAIL" for r in rows) and len(steps) >= MIN_STEPS and len(n_hard) >= MIN_HARD:
            level = 5 if (len(steps) >= 4 or len(n_hard) >= 3) else 4
        return rows, level
    row("the spec of 2026-12-07", False, "a %s build filed under the rubric of 11/20 (critical components, a run "
        "that loses one stump at %.0f or under): re-root it to three or more independent steps before any re-ship"
        % (_status(spec) or "settled", ONE_LOST_MAX), warn=True)
    figs, fprob = _figures(spec, lat)
    comps = [f for f in figs if f["block"] == "components"]
    asks = [f for f in figs if f["block"] == "asks"]
    nsent = len(_criteria(asks))
    if row("graded figures listed", not fprob and 2 <= len(comps) <= 5 and len(asks) >= 2,
           "%d critical components (two to five) and %d ask figures (two or more)%s%s" % (
               len(comps), len(asks), (" in %d sentences, each one criterion" % nsent) if nsent != len(asks) else "",
               ("; " + "; ".join(fprob)) if fprob else "")):
        gaps = [f["id"] for f in figs if any(f["values"].get(k) is None for k in need)]
        loose = []
        for f in figs:
            if f["exact"]:
                continue
            if len(f["family"]) < FAMILY_MIN:
                loose.append("%s has %d variants" % (f["id"], len(f["family"])))
            elif any(not (f["band"][0] <= v <= f["band"][1]) for v in f["family"] + [f["golden"]]):
                loose.append("%s's band leaves a variant outside (a fork)" % f["id"])
        row("every graded figure banded by the battery", not gaps and not loose,
            "each figure's band holds its twelve or more variants" if not gaps and not loose else
            "; ".join((["no lattice value on " + ", ".join(gaps)] if gaps else []) + loose))
        if not gaps:
            earn = {k: _score(figs, lcall[k] == gcall, lambda f, k=k: f["values"][k]) for k in need}
            base = earn[_key(sids)]
            one = {s: earn[_key([s])] for s in sids}
            fixed = {s: earn[_key([t for t in sids if t != s])] for s in sids}
            silent = [f["id"] for f in figs if _earned(f, f["values"][_key(sids)])]
            whole = [c[0]["sentence"] for c in _criteria(asks)
                     if len(c) > 1 and all(_earned(f, f["values"][_key(sids)]) for f in c)]
            row("one stump lost, the run stays under the bar", max(one.values()) <= ONE_LOST_MAX + 1e-9,
                "a run that loses only %s (%.0f or under each; built against the strongest careful run)" % (
                    ", ".join("%s earns %.0f" % (s, one[s]) for s in sids), ONE_LOST_MAX))
            row("the reflex route on the rubric", base <= REFLEX_MAX + 1e-9,
                "every stump lost earns %.0f (%.0f or under; %.0f of it is instruction-following); figures it "
                "still lands: %s%s" % (base, REFLEX_MAX, BLOCKS["instruction"], ", ".join(silent) or "none",
                                       ("; sentences it lands whole: " + (", ".join(whole) or "none"))
                                       if nsent != len(asks) else ""))
            flat = [s for s in sids if fixed[s] <= base + 1e-9]
            rich = [s for s in sids if fixed[s] - base > HINT_MAX + 1e-9]
            row("one stump fixed alone earns more, a third at most", not flat and not rich,
                "; ".join("%s fixed alone earns %.0f" % (s, fixed[s]) for s in sids) +
                (("; no figure of its own: " + ", ".join(flat)) if flat else "") +
                (("; one sentence rescues over a third: " + ", ".join(rich)) if rich else ""))
            # The critical components are the decisive steps, kept independent: each falls with one stump alone.
            falls = {f["id"]: [s for s in sids if not _earned(f, f["values"][_key([s])])] for f in comps}
            joint = sorted(fid for fid, ss in falls.items() if len(ss) != 1)
            bare = [s for s in sids if not any(ss == [s] for ss in falls.values())]
            reg = _registered(spec)
            row("critical components independent", not joint and not bare,
                ("each falls with one stump alone: " + ", ".join("%s with %s" % (fid, falls[fid][0]) for fid in sorted(falls)))
                if not joint and not bare else "; ".join(
                    (["%s falls with %s" % (fid, "+".join(falls[fid]) or "no stump (a reflex figure)") for fid in joint]) +
                    (["no component of its own: " + ", ".join(bare)] if bare else []) +
                    ["a component is one decisive step's answer, earned whatever happens to the other steps; a figure "
                     "that falls with two stumps is an ask"] +
                    (["registered before the rule of %s" % INDEPENDENT_FROM[:10]] if reg and reg < INDEPENDENT_FROM else [])),
                warn=bool(reg) and reg < INDEPENDENT_FROM)
            rs, lacking = _route_score(spec, figs, "rigorous", gcall)
            row("the rigorous standard route on the rubric", rs is not None and rs <= ONE_LOST_MAX + 1e-9,
                ("it earns %.0f (%.0f or under)" % (rs, ONE_LOST_MAX)) if rs is not None else
                "%s has no value on the rigorous route, so the strongest run is unpriced" % lacking)
            for name in sorted(maps):
                sc, lacking = _run_route_score(spec, figs, name, maps[name], gcall)
                row("the %s route on the rubric" % name, sc is not None and sc <= ONE_LOST_MAX + 1e-9,
                    ("it earns %.0f (%.0f or under; built against the strongest careful run)" % (sc, ONE_LOST_MAX))
                    if sc is not None else "%s has no value on the %s route, so the run's route is unpriced" % (
                        lacking, name), warn=soft)

            # Holistic Audit v4 hardened checks (split 1-check criteria + worst-case ECF + coupled matrix + coded one-fact catch check)
            v4_strict = _v4_enforced(spec)
            v4_earn = {k: _score_v4(figs, lcall[k] == gcall, lambda f, k=k: f["values"][k], apply_ecf=True) for k in need}
            v4_one = {s: v4_earn[_key([s])] for s in sids}
            v4_base = v4_earn[_key(sids)]
            v4_two = {s: v4_earn[_key([t for t in sids if t != s])] for s in sids} if len(sids) >= 3 else {}
            row("v4-ECF one stump lost <= 50", max(v4_one.values()) <= ONE_LOST_MAX + 1e-9,
                "split 1-check + worst-case ECF: %s (%.0f or under each)" % (
                    ", ".join("%s=%.0f" % (s, v4_one[s]) for s in sids), ONE_LOST_MAX),
                warn=not v4_strict)
            if v4_two:
                row("v4-ECF two stumps lost <= 35", max(v4_two.values()) <= V4_TWO_LOST_MAX + 1e-9,
                    "split 1-check + worst-case ECF (1 stump fixed alone): %s (%.0f or under each; targets 30s-40s)" % (
                        ", ".join("%s_only=%.0f" % (s, v4_two[s]) for s in sids), V4_TWO_LOST_MAX),
                    warn=not v4_strict)
            row("v4-ECF reflex route <= 25", v4_base <= V4_REFLEX_MAX + 1e-9 and not silent,
                "every stump lost earns %.0f (<= %.0f); un-stumped/silent figures: %s" % (
                    v4_base, V4_REFLEX_MAX, ", ".join(silent) or "none"),
                warn=not v4_strict)
            non_ecf_asks = [f for f in asks if not f.get("ecf")]
            if non_ecf_asks:
                coupled = [f["id"] for f in non_ecf_asks
                           if sum(1 for s in sids if not _earned(f, f["values"][_key([s])])) >= 2]
                c_share = len(coupled) / float(len(non_ecf_asks))
                row("coupled figure matrix (>=50% multi-stump asks)", c_share >= 0.50 - 1e-9,
                    "%d of %d non-ECF ask figures (%.0f%%) move under 2+ independent stumps: %s" % (
                        len(coupled), len(non_ecf_asks), 100.0 * c_share, ", ".join(coupled) or "none"),
                    warn=not v4_strict)
            # Coded one-fact catch check: once told a stump's one-sentence mechanism, an obvious 1-step shortcut
            # must NOT recover both the golden call and the stump's own component band.
            comp_by_stump = {falls[fid][0]: next(f for f in comps if f["id"] == fid)
                             for fid in falls if len(falls[fid]) == 1}
            for s in sids:
                ofs = stumps[s].get("one_fact_shortcut")
                if ofs is None:
                    if v4_strict:
                        row("stump %s coded one-fact catch check" % s, False,
                            "missing one_fact_shortcut in core.py (provide the 1-step post-hint shortcut figures to prove %s is not a catch)" % s)
                    continue
                if isinstance(ofs, dict) and "members" in ofs:
                    ofs_m = {m: float(ofs["members"][m]) for m in names}
                    ofs_c = ofs.get("component")
                elif isinstance(ofs, dict) and all(m in ofs and _num(ofs[m]) for m in names):
                    ofs_m = {m: float(ofs[m]) for m in names}
                    cf = comp_by_stump.get(s)
                    ofs_c = ofs_m[cf["member"]] if (cf and cf["member"] in ofs_m) else None
                else:
                    row("stump %s coded one-fact catch check" % s, False, "malformed one_fact_shortcut on %s" % s)
                    continue
                call_landed = _calls(spec, ofs_m) == gcall
                cf = comp_by_stump.get(s)
                if cf is None:
                    # No component falls with this stump alone (the row "critical components independent" fails
                    # on it), so there is no component band to test: the shortcut is judged on the call alone.
                    ofs_c = None
                comp_landed = bool(cf and ofs_c is not None and _earned(cf, ofs_c))
                not_catch = not (call_landed and (comp_landed or ofs_c is None))
                row("stump %s coded one-fact catch check" % s, not_catch,
                    "1-step post-hint shortcut %s the call%s (%s)" % (
                        "LANDS" if call_landed else "misses",
                        (" (no component falls with %s alone, so the call decides)" % s) if cf is None else
                        ("" if ofs_c is None else (" and %s component %s" % ("LANDS" if comp_landed else "misses", cf["id"]))),
                        "genuine modeling required" if not_catch else "FAIL: this stump is a catch (Holistic Audit v4 Part D.4)"))

    members_opened = [m for m in opened if m in open_members]
    level = 0
    if not any(r[1] == "FAIL" for r in rows) and len(members_opened) >= 2:
        level = 5 if (len(members_opened) >= 3 and len(necessary) >= 3 and len(singles) >= 2) else 4
    row("open members opened by different stumps", len(members_opened) >= 2,
        "%d: %s" % (len(members_opened), "; ".join("%s by %s" % (m, "+".join(opened[m])) for m in members_opened)))
    return rows, (level if not any(r[1] == "FAIL" for r in rows) else 0)


def _v6_rows(spec, row, lat, lcall, gcall, sids, steps, hard_ids, need, maps):
    """The rows of the spec of 2026-12-07 (the Holistic Audit v6 rubric, C0 and C1, and Part D step 1)."""
    stumps, members = spec.get("stumps") or {}, spec.get("members") or {}
    names = sorted(members)
    in_step = {}
    for k in steps:
        for s in steps[k]["stumps"]:
            in_step.setdefault(s, []).append(k)
    unplaced = [s for s in sids if len(in_step.get(s, [])) != 1]
    ghosts = sorted({s for k in steps for s in steps[k]["stumps"] if s not in stumps})
    ok = len(steps) >= MIN_STEPS and len(hard_ids) >= MIN_HARD and not unplaced and not ghosts
    row("three or more independent steps, two or more hard", ok,
        ("%d steps, %d hard (%s)" % (len(steps), len(hard_ids), "; ".join(
            "%s %s: %s" % (k, "hard" if steps[k]["hard"] else "demanding", "+".join(steps[k]["stumps"]) or "no stump")
            for k in sorted(steps)))) if ok else "; ".join(
            (["%d steps (three or more: spec['steps'])" % len(steps)] if len(steps) < MIN_STEPS else []) +
            (["%d hard steps (two or more)" % len(hard_ids)] if len(hard_ids) < MIN_HARD else []) +
            (["a stump in no step or in two: " + ", ".join(unplaced)] if unplaced else []) +
            (["a step names no stump on file: " + ", ".join(ghosts)] if ghosts else [])))
    figs, fprob = _figures(spec, lat)
    nostep = [f["id"] for f in figs if f.get("step") not in steps and f.get("step") != "other"]
    thin = [k for k in sorted(steps) if len(_step_criteria(figs, k)) < 2]
    if not row("graded figures by step", bool(figs) and not fprob and not nostep and not thin,
               ("every figure in one step; criteria per step: " + ", ".join(
                   "%s %d" % (k, len(_step_criteria(figs, k))) for k in sorted(steps))) if figs and not (
                   fprob or nostep or thin) else "; ".join(
                   (["no graded figures"] if not figs else []) + fprob +
                   (["in no step: " + ", ".join(nostep)] if nostep else []) +
                   (["fewer than two criteria (each step needs two or more asked outputs, since no item may reach 20 "
                     "and a step carries 20 to 30): " + ", ".join(thin)] if thin else []))):
        return
    gaps = [f["id"] for f in figs if any(f["values"].get(k) is None for k in need)]
    loose = []
    for f in figs:
        if f["exact"]:
            continue
        if len(f["family"]) < FAMILY_MIN:
            loose.append("%s has %d variants" % (f["id"], len(f["family"])))
        elif any(not (f["band"][0] <= v <= f["band"][1]) for v in f["family"] + [f["golden"]]):
            loose.append("%s's band leaves a variant outside (a fork)" % f["id"])
    row("every graded figure banded by the battery", not gaps and not loose,
        "each figure's band holds its twelve or more variants" if not gaps and not loose else
        "; ".join((["no lattice value on " + ", ".join(gaps)] if gaps else []) + loose))
    if gaps:
        return
    shares = _shares(steps)

    def score(k):
        return _score_v6(figs, shares, lcall[k] == gcall, lambda f, k=k: f["values"][k])

    # the pair test in arithmetic: a figure of one step is earned on every other step's stump lost alone
    cross = []
    for f in figs:
        k = f.get("step")
        if k not in steps:
            continue
        for s in sids:
            if s in steps[k]["stumps"] or _earned_v6(f, f["values"][_key([s])]):
                continue
            cross.append("%s (%s) moves with %s (%s)" % (f["id"], k, s, (in_step.get(s) or ["no step"])[0]))
    row("steps independent (the pair test in arithmetic)", not cross,
        "no figure moves with another step's stump" if not cross else
        "; ".join(cross[:6]) + ("; and %d more" % (len(cross) - 6) if len(cross) > 6 else "") +
        "; nothing is graded across steps, so such a figure merges the steps or is a Combine figure (not graded)")
    weak = []
    for k in hard_ids:
        own = _key([s for s in steps[k]["stumps"] if s in stumps])
        kept = _step_kept(figs, k, lambda f, own=own: f["values"][own])
        if kept > 0.5 + 1e-9:
            weak.append("%s keeps %.0f%% of its points with its own stumps lost" % (k, 100.0 * kept))
    row("each hard step falls with its own stump", not weak,
        "each hard step loses half its points or more when its stumps are lost" if not weak else "; ".join(weak))
    crit_w = []
    for k in sorted(steps):
        crit = _step_criteria(figs, k)
        tot = sum(max(f["weight"] for f in c) for c in crit) or 1.0
        crit_w += [shares[k] * max(f["weight"] for f in c) / tot for c in crit]
    over = [k for k in sorted(steps) if shares[k] > STEP_MAX + 1e-9]
    under = [k for k in sorted(steps) if shares[k] < STEP_MIN - 1e-9]
    total = sum(shares.values())
    big = max(crit_w or [0.0])
    row("points shape", not over and big < ITEM_MAX - 1e-9 and abs(total - V6_BLOCKS["steps"]) <= 5.0 + 1e-9,
        "shares %s (20 to 30, never above 30; total %.1f, about 75); largest item %.1f (under 20)%s" % (
            ", ".join("%s %.1f" % (k, shares[k]) for k in sorted(steps)), total, big,
            ("; under 20: %s (four or more steps split 75 thinner, so two lost steps buy less)" % ", ".join(under))
            if under else ""))
    one = {k: score(_key([s for s in steps[k]["stumps"] if s in stumps])) for k in hard_ids}
    row("one hard step lost (the client's 0.60 to 0.75)", True,
        "; ".join("%s lost alone earns %.0f" % (k, one[k]) for k in hard_ids) +
        " (by the client's construction one missed step never clears the bar; the run must miss two)")
    two = {}
    for a, b in itertools.combinations(hard_ids, 2):
        two["%s+%s" % (a, b)] = score(_key([s for s in steps[a]["stumps"] + steps[b]["stumps"] if s in stumps]))
    row("two hard steps lost, the run lands under the bar", bool(two) and max(two.values()) <= TWO_LOST_MAX + 1e-9,
        ("; ".join("%s lost earns %.0f" % kv for kv in sorted(two.items())) +
         " (%.0f or under; the bar is the pair's average under 50, built against the strongest careful run)" % TWO_LOST_MAX)
        if two else "fewer than two hard steps")
    base = score(_key(sids))
    row("the reflex route on the v6 rubric", base <= REFLEX_MAX_V6 + 1e-9,
        "every stump lost earns %.0f (%.0f or under; %.0f of it is instruction following)" % (
            base, REFLEX_MAX_V6, V6_BLOCKS["instruction"]))
    fixed = {s: score(_key([u for u in sids if u != s])) for s in sids}
    flat = [s for s in sids if fixed[s] <= base + 1e-9]
    rich = [s for s in sids if fixed[s] - base > HINT_MAX + 1e-9]
    row("one stump fixed alone earns more, a third at most", not flat and not rich,
        "; ".join("%s fixed alone earns %.0f" % (s, fixed[s]) for s in sids) +
        (("; no figure of its own: " + ", ".join(flat)) if flat else "") +
        (("; one sentence rescues over a third: " + ", ".join(rich)) if rich else ""))
    scorer = lambda fs, cr, vo: _score_v6(fs, shares, cr, vo)
    rs, lacking = _route_score(spec, figs, "rigorous", gcall, scorer)
    row("the rigorous standard route on the v6 rubric", rs is not None and rs <= TWO_LOST_MAX + 1e-9,
        ("it earns %.0f (%.0f or under: the most rigorous standard design misses two hard steps)" % (rs, TWO_LOST_MAX))
        if rs is not None else "%s has no value on the rigorous route, so the strongest run is unpriced" % lacking)
    for name in sorted(maps):
        sc, lacking = _run_route_score(spec, figs, name, maps[name], gcall, scorer)
        row("the %s route on the v6 rubric" % name, sc is not None and sc <= TWO_LOST_MAX + 1e-9,
            ("it earns %.0f (%.0f or under; built against the strongest careful run)" % (sc, TWO_LOST_MAX))
            if sc is not None else "%s has no value on the %s route, so the run's route is unpriced" % (lacking, name))
    for s in sids:
        k = (in_step.get(s) or [None])[0]
        ofs = stumps[s].get("one_fact_shortcut")
        label = "stump %s coded one-fact catch check" % s
        if not isinstance(ofs, dict):
            row(label, False, "no one_fact_shortcut: give the obvious fix once %s's mechanism is named, as "
                "{\"members\": {member: x}, \"figures\": {figure id: x}} (the audit runs it on every hard step)" % s)
            continue
        mem = ofs.get("members") if isinstance(ofs.get("members"), dict) else {
            m: ofs[m] for m in names if m in ofs}
        if not all(m in mem and _num(mem[m]) for m in names):
            row(label, False, "one_fact_shortcut on %s gives no figure for every member" % s)
            continue
        mem = {m: float(mem[m]) for m in names}
        vals = dict(ofs.get("figures") or {})
        own_figs = [f for f in figs if f.get("step") == k]
        plain = [f for f in own_figs if f["member"] is None]
        if "component" in ofs and plain and plain[0]["id"] not in vals:
            vals[plain[0]["id"]] = ofs["component"]
        missing = [f["id"] for f in plain if f["id"] not in vals]
        if missing:
            row(label, False, "one_fact_shortcut on %s gives no value for %s (every figure of step %s)" % (
                s, ", ".join(missing), k))
            continue
        kept = _step_kept(figs, k, lambda f: mem[f["member"]] if f["member"] is not None else vals[f["id"]])
        call_landed = _calls(spec, mem) == gcall
        step_landed = kept > 0.5 + 1e-9
        row(label, not (call_landed and step_landed),
            "the one-step fix once named %s the call and keeps %.0f%% of step %s (%s)" % (
                "LANDS" if call_landed else "misses", 100.0 * kept, k,
                "a catch, not a hard step: the audit's Part D step 1" if (call_landed and step_landed) else
                "the step stays hard once named"))


def table(spec):
    members, stumps = spec["members"], spec["stumps"]
    lat = {_key(k.split("+")): v for k, v in spec["lattice"].items()}
    reflex = lat.get(_key(sorted(stumps)), {})
    out = ["| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |", "|---|---|---|---|---|---|---|---|"]
    for m in sorted(members):
        mm = members[m]
        sp = max([abs(v - mm["golden"]) for v in mm.get("family") or []] or [0.0])
        by = [s for s in sorted(stumps) if stumps[s].get("opens") == m]
        r = mm.get("routes") or {}
        out.append("| %s | %s | %.4g | %.3g | %s | %s | %s | %s |" % (
            m, "/".join("%g" % l for l in mm.get("lines") or []) or "top-k", mm["golden"], sp,
            ("%.4g" % reflex[m]) if m in reflex else "-", ("%.4g" % r["direct"]) if "direct" in r else "-",
            ("%.4g" % r["rigorous"]) if "rigorous" in r else "-", ", ".join(by) or "forced"))
    maps, _ = _run_maps(spec)
    if maps:
        gcall = _calls(spec, {m: members[m]["golden"] for m in members})
        out += ["", "| Run route | Call | %s |" % " | ".join(sorted(members)), "|---|---|%s" % ("---|" * len(members))]
        for name in sorted(maps):
            out.append("| %s | %s | %s |" % (name, "right" if _calls(spec, maps[name]) == gcall else "wrong",
                                             " | ".join("%.4g" % maps[name][m] for m in sorted(members))))
    return "\n".join(out)


def rubric_table_v6(spec):
    """The figure exposure by step (which stump moves which graded figure) and what each route earns on the v6
    rubric."""
    stumps, members = spec["stumps"], spec["members"]
    sids = sorted(stumps)
    lat = {_key(k.split("+")): v for k, v in spec["lattice"].items()}
    names = sorted(members)
    golden = {m: members[m]["golden"] for m in names}
    gcall = _calls(spec, golden)
    figs, _ = _figures(spec, lat)
    steps = _steps(spec)
    if not figs or not steps:
        return ""
    shares = _shares(steps)
    out = ["| Figure | Step | Golden | Band (3%% floor) | %s | Reflex route |" % " | ".join("%s lost" % s for s in sids),
           "|---|---|---|---|%s---|" % ("---|" * len(sids))]

    def cell(f, k):
        x = f["values"].get(k)
        if x is None:
            return "?"
        if f["member"] is not None and _member_call(spec, f["member"], x, lat[k]) != _member_call(
                spec, f["member"], f["golden"], golden):
            return "flips"
        return "-" if _earned_v6(f, x) else "moves"

    for f in sorted(figs, key=lambda f: (str(f.get("step")), f["id"])):
        band = ("%.4g to %.4g" % tuple(f["band"])) if f["band"] else "exact"
        gold = ("%.4g" % f["golden"]) if _num(f["golden"]) else str(f["golden"])
        out.append("| %s | %s | %s | %s | %s | %s |" % (
            f["id"], f.get("step") or "?", gold, band, " | ".join(cell(f, _key([s])) for s in sids),
            {"-": "earned"}.get(cell(f, _key(sids)), "lost")))
    out += ["", "| Step | Stumps | Share |", "|---|---|---|"]
    out += ["| %s | %s | %.1f |" % (k, "+".join(steps[k]["stumps"]) or "none (demanding)", shares[k])
            for k in sorted(steps)]
    hard = sorted(k for k in steps if steps[k]["hard"])
    keys = [(_key(steps[k]["stumps"]), "%s lost alone" % k) for k in hard]
    keys += [(_key(steps[a]["stumps"] + steps[b]["stumps"]), "%s and %s lost" % (a, b))
             for a, b in itertools.combinations(hard, 2)]
    keys += [(_key([t for t in sids if t != s]), "%s fixed alone" % s) for s in sids if len(sids) > 2]
    keys += [(_key(sids), "reflex route (every stump lost)")]
    out += ["", "| Route | Call | v6 rubric |", "|---|---|---|", "| golden | right | 100 |"]
    for k, label in keys:
        if k in lat and all(f["values"].get(k) is not None for f in figs):
            right = _calls(spec, lat[k]) == gcall
            out.append("| %s | %s | %.0f |" % (label, "right" if right else "wrong",
                                              _score_v6(figs, shares, right, lambda f, k=k: f["values"][k])))
    scorer = lambda fs, cr, vo: _score_v6(fs, shares, cr, vo)
    rs, _ = _route_score(spec, figs, "rigorous", gcall, scorer)
    if rs is not None:
        mfig = {m: (members[m].get("routes") or {}).get("rigorous", golden[m]) for m in names}
        out.append("| rigorous standard route | %s | %.0f |" % ("right" if _calls(spec, mfig) == gcall else "wrong", rs))
    maps, _ = _run_maps(spec)
    for name in sorted(maps):
        sc, _ = _run_route_score(spec, figs, name, maps[name], gcall, scorer)
        if sc is not None:
            out.append("| %s run route | %s | %.0f |" % (
                name, "right" if _calls(spec, maps[name]) == gcall else "wrong", sc))
    return "\n".join(out)


def rubric_table(spec):
    """The figure exposure (which stump moves which graded figure) and what each route earns on the rubric."""
    if _mode(spec) == "v6":
        return rubric_table_v6(spec)
    stumps, members = spec["stumps"], spec["members"]
    sids = sorted(stumps)
    lat = {_key(k.split("+")): v for k, v in spec["lattice"].items()}
    names = sorted(members)
    golden = {m: members[m]["golden"] for m in names}
    gcall = _calls(spec, golden)
    figs, _ = _figures(spec, lat)
    if not figs:
        return ""
    out = ["| Figure | Block | ECF | Golden | Band | %s | Reflex route |" % " | ".join("%s lost" % s for s in sids),
           "|---|---|---|---|---|%s---|" % ("---|" * len(sids))]

    def cell(f, k):
        x = f["values"].get(k)
        if x is None:
            return "?"
        if f["member"] is not None and _member_call(spec, f["member"], x, lat[k]) != _member_call(
                spec, f["member"], f["golden"], golden):
            return "flips"
        return "-" if _earned(f, x) else "moves"

    for f in figs:
        band = ("%.4g to %.4g" % tuple(f["band"])) if f["band"] else "exact"
        gold = ("%.4g" % f["golden"]) if _num(f["golden"]) else str(f["golden"])
        out.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            f["id"], f["block"] or "?", "yes" if f.get("ecf") else "no", gold, band,
            " | ".join(cell(f, _key([s])) for s in sids),
            {"-": "earned"}.get(cell(f, _key(sids)), "lost")))
    keys = [(_key([s]), "%s lost alone" % s) for s in sids]
    keys += [(_key([t for t in sids if t != s]), "%s fixed alone" % s) for s in sids if len(sids) > 2]
    keys += [(_key(sids), "reflex route (every stump lost)")]
    out += ["", "| Route | Call | House rubric | v4-ECF rubric |", "|---|---|---|---|", "| golden | right | 100 | 100 |"]
    for k, label in keys:
        if k in lat and all(f["values"].get(k) is not None for f in figs):
            right = _calls(spec, lat[k]) == gcall
            out.append("| %s | %s | %.0f | %.0f |" % (
                label, "right" if right else "wrong",
                _score(figs, right, lambda f, k=k: f["values"][k]),
                _score_v4(figs, right, lambda f, k=k: f["values"][k], apply_ecf=True)))
    rs, _ = _route_score(spec, figs, "rigorous", gcall)
    if rs is not None:
        mfig = {m: (members[m].get("routes") or {}).get("rigorous", golden[m]) for m in names}
        rvals = {f["id"]: (f["routes"].get("rigorous") if f["routes"].get("rigorous") is not None else f["golden"]) for f in figs}
        v4_rs = _score_v4(figs, _calls(spec, mfig) == gcall, lambda f: rvals[f["id"]], apply_ecf=True)
        out.append("| rigorous standard route | %s | %.0f | %.0f |" % (
            "right" if _calls(spec, mfig) == gcall else "wrong", rs, v4_rs))
    maps, _ = _run_maps(spec)
    for name in sorted(maps):
        sc, _ = _run_route_score(spec, figs, name, maps[name], gcall)
        if sc is not None:
            rvals = {f["id"]: (maps[name][f["member"]] if f["member"] is not None else f["routes"].get(name)) for f in figs}
            v4_sc = _score_v4(figs, _calls(spec, maps[name]) == gcall, lambda f: rvals[f["id"]], apply_ecf=True)
            out.append("| %s run route | %s | %.0f | %.0f |" % (
                name, "right" if _calls(spec, maps[name]) == gcall else "wrong", sc, v4_sc))
    return "\n".join(out)


def run(spec):
    rows, level = check(spec)
    print(table(spec))
    print()
    rt = rubric_table(spec)
    if rt:
        print(rt)
        print()
    for name, lv, detail in rows:
        print("%-4s  %-40s %s" % (lv, name, detail))
    fails = sum(1 for r in rows if r[1] == "FAIL")
    print(("CORE PASS level %d  %s" % (level, spec.get("task", ""))) if level else
          ("CORE FAIL  %s: %d failing checks" % (spec.get("task", ""), fails)))
    if "--json" in sys.argv:
        print(json.dumps({"level": level, "rows": rows}))
    return 0 if level else 1


OFFSETS = (-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.15, -0.15, 0.25)
DENSE = {"S1": {"a": -4.0, "b": 1.2, "d": -1.5}, "S2": {"b": 4.0, "c": -1.2, "d": -1.3},
         "S3": {"c": -4.5, "a": -0.5, "d": -1.4}}
SPARSE = {"S1": {"a": -4.0}, "S2": {"b": 4.0}, "S3": {"c": -4.5, "a": -0.5}}


def _demo(eff=None):
    """A three-stump core on four members, each read against a line of 10: three open, one forced. Each stump flips
    one member's call and moves most of the other graded figures outside their bands without flipping them."""
    eff = eff or DENSE
    fam = lambda g, k=1.0: [g + k * d for d in OFFSETS]
    g = {"a": 12.0, "b": 8.0, "c": 12.5, "d": 15.0}
    members = {m: {"lines": [10.0], "truth": g[m] + 0.1, "golden": g[m], "family": fam(g[m]),
                   "routes": {"direct": {"a": 7.0, "b": 13.0, "c": 6.5, "d": 15.5}[m],
                              "rigorous": {"a": 8.5, "b": 11.5, "c": 8.0, "d": 15.2}[m]}} for m in g}
    over = {"S1": {"a": 15.5, "b": 10.4, "c": 12.5, "d": 15.8}, "S2": {"a": 9.6, "b": 6.0, "c": 13.0, "d": 15.5},
            "S3": {"a": 12.0, "b": 10.6, "c": 16.0, "d": 16.0}}
    stumps = {s: {"axis": ax, "opens": m, "said_out_loud": "the labelled rows are selected on the outcome",
                  "steps_left": 4, "precedents": ["L01"], "sides": {"over": over[s]}}
              for s, ax, m in (("S1", "who", "a"), ("S2", "what", "b"), ("S3", "against", "c"))}
    combos = [c for n in (1, 2, 3) for c in itertools.combinations(sorted(eff), n)]
    lattice = {"+".join(c): {m: g[m] + sum(eff[s].get(m, 0.0) for s in c) for m in g} for c in combos}
    own = {"S1": ("C1", 0.60, 0.03, 0.25, 0.52), "S2": ("C2", 0.30, 0.03, 0.55, 0.41), "S3": ("C3", 40.0, 2.0, 55.0, 47.0)}
    figures = [{"id": fid, "block": "component", "golden": gold, "family": fam(gold, k),
                "lattice": {"+".join(c): (hurried if s in c else gold) for c in combos}, "routes": {"rigorous": rig}}
               for s, (fid, gold, k, hurried, rig) in sorted(own.items())]
    figures += [{"id": m, "block": "ask", "member": m} for m in sorted(g)]
    factor = {"S1": 0.8, "S2": 1.3, "S3": 0.7}
    total = lambda c: 100.0 * (factor["S1"] if "S1" in c else 1) * (factor["S2"] if "S2" in c else 1) * (
        factor["S3"] if "S3" in c else 1)
    figures.append({"id": "X", "block": "ask", "golden": 100.0, "family": fam(100.0, 2.5),
                    "lattice": {"+".join(c): total(c) for c in combos}, "routes": {"rigorous": 84.0}})
    run_routes = {"generous": {"a": 13.4, "b": 10.5, "c": 13.6, "d": 16.2},
                  "calibrated": {"a": 9.5, "b": 8.6, "c": 12.0, "d": 15.4},
                  "hedge": {"a": 8.6, "b": 9.2, "c": 8.9, "d": 15.6},
                  "cutoff": {"a": 9.2, "b": 9.6, "c": 9.4, "d": 15.8}}
    off = {"generous": (0.70, 0.36, 47.0, 112.0), "calibrated": (0.66, 0.24, 45.0, 93.0),
           "hedge": (0.40, 0.45, 52.0, 80.0), "cutoff": (0.45, 0.40, 50.0, 88.0)}
    for i, fid in enumerate(("C1", "C2", "C3", "X")):
        f = next(f for f in figures if f["id"] == fid)
        f["routes"].update({name: off[name][i] for name in off})
    return {"task": "selftest", "rubric": "legacy", "members": members, "stumps": stumps, "lattice": lattice,
            "figures": figures,
            "referee": {"slice": "a labelled sample the target does not reach", "covers_target": False,
                        "truth": 0.60, "golden": 0.61, "rivals": {"direct": 0.25, "rigorous": 0.52}},
            "run_routes": run_routes}


def _demo_v6():
    """A three-step core in the spec of 2026-12-07: each hard step has its own stump, opens its own member and owns
    two criteria (its member's figure and a figure of its own); nothing moves with another step's stump."""
    s = _demo({"S1": {"a": -4.0}, "S2": {"b": 4.0}, "S3": {"c": -4.5}})
    s["rubric"] = "v6"
    s["steps"] = {"R1": {"title": "who is counted", "stumps": ["S1"]}, "R2": {"title": "what a unit costs",
                  "stumps": ["S2"]}, "R3": {"title": "when it lands", "stumps": ["S3"]}}
    home = {"C1": "R1", "C2": "R2", "C3": "R3", "a": "R1", "b": "R2", "c": "R3"}
    s["figures"] = [f for f in s["figures"] if f["id"] in home]
    for f in s["figures"]:
        f.pop("block", None)
        f["step"] = home[f["id"]]
    hurried = {"S1": ("C1", 0.25), "S2": ("C2", 0.55), "S3": ("C3", 55.0)}
    for sid, (fid, x) in hurried.items():
        s["stumps"][sid]["one_fact_shortcut"] = {"members": dict(s["lattice"][sid]), "figures": {fid: x}}
    return s


def _demo_pairs():
    """Profile "pairs" (the reviewer guide's retail example of 2026-12-08): three hard steps, each owning its member
    (a, b, c) and a figure of its own, none moving its member across the line of 10; the call's shared members d, e
    and f each move with all three stumps and cross only when two are lost (d with R1 and R2, e with R2 and R3, f with
    R1 and R3), so no single shortcut moves the call and every pair of hard steps does."""
    fam = lambda g, k=1.0: [g + k * d for d in OFFSETS]
    g = {"a": 13.0, "b": 7.0, "c": 13.5, "d": 15.0, "e": 5.0, "f": 15.0}
    eff = {"S1": {"a": -1.5, "d": -3.0, "e": 0.5, "f": -3.0}, "S2": {"b": 1.5, "d": -3.0, "e": 3.0, "f": -0.5},
           "S3": {"c": -1.6, "d": -0.5, "e": 3.0, "f": -3.0}}
    combos = [c for n in (1, 2, 3) for c in itertools.combinations(sorted(eff), n)]
    lattice = {"+".join(c): {m: g[m] + sum(eff[s].get(m, 0.0) for s in c) for m in g} for c in combos}
    direct = {"a": 11.0, "b": 9.0, "c": 11.5, "d": 8.0, "e": 12.0, "f": 8.0}
    rigorous = {"a": 11.4, "b": 8.6, "c": 11.8, "d": 9.2, "e": 10.8, "f": 9.4}
    members = {m: {"lines": [10.0], "truth": g[m] + 0.1, "golden": g[m], "family": fam(g[m]),
                   "routes": {"direct": direct[m], "rigorous": rigorous[m]}} for m in g}
    stumps = {}
    for s, ax, m, fid, hurried in (("S1", "who", "a", "C1", 0.25), ("S2", "what", "b", "C2", 0.55),
                                   ("S3", "against", "c", "C3", 55.0)):
        stumps[s] = {"axis": ax, "opens": m, "said_out_loud": "the comparison units grow on their own trend",
                     "steps_left": 4, "precedents": ["L01"],
                     "sides": {"over": {n: g[n] - eff[s].get(n, 0.0) for n in g}},
                     "one_fact_shortcut": {"members": dict(lattice[s]), "figures": {fid: hurried}}}
    own = {"S1": ("C1", "R1", 0.60, 0.03, 0.25, 0.52), "S2": ("C2", "R2", 0.30, 0.03, 0.55, 0.41),
           "S3": ("C3", "R3", 40.0, 2.0, 55.0, 47.0)}
    off = {"generous": (0.70, 0.36, 47.0), "calibrated": (0.66, 0.24, 45.0), "hedge": (0.40, 0.45, 52.0),
           "cutoff": (0.45, 0.40, 50.0)}
    figures = []
    for i, (s, (fid, step, gold, k, hurried, rig)) in enumerate(sorted(own.items())):
        routes = {"rigorous": rig}
        routes.update({name: off[name][i] for name in off})
        figures.append({"id": fid, "step": step, "golden": gold, "family": fam(gold, k),
                        "lattice": {"+".join(c): (hurried if s in c else gold) for c in combos}, "routes": routes})
    figures += [{"id": m, "step": step, "member": m} for m, step in (("a", "R1"), ("b", "R2"), ("c", "R3"))]
    run_routes = {"generous": {"a": 11.6, "b": 8.4, "c": 12.0, "d": 9.5, "e": 10.5, "f": 9.6},
                  "calibrated": {"a": 11.5, "b": 8.5, "c": 11.9, "d": 9.0, "e": 11.0, "f": 9.0},
                  "hedge": {"a": 11.5, "b": 8.5, "c": 11.9, "d": 8.5, "e": 11.5, "f": 8.5},
                  "cutoff": {"a": 11.8, "b": 8.3, "c": 12.1, "d": 9.8, "e": 10.2, "f": 9.9}}
    return {"task": "selftest", "rubric": "v6", "profile": "pairs", "members": members, "stumps": stumps,
            "lattice": lattice, "figures": figures, "run_routes": run_routes,
            "steps": {"R1": {"title": "who is counted", "stumps": ["S1"]},
                      "R2": {"title": "what a unit costs", "stumps": ["S2"]},
                      "R3": {"title": "when it lands", "stumps": ["S3"]}},
            "referee": {"slice": "a labelled sample the target does not reach", "covers_target": False,
                        "truth": 0.60, "golden": 0.61, "rivals": {"direct": 0.25, "rigorous": 0.52}}}


def selftest():
    import copy
    ok = True

    def expect(label, spec, want_level, must_fail=None):
        nonlocal ok
        rows, level = check(spec)
        failed = [r[0] for r in rows if r[1] == "FAIL"]
        good = level == want_level and (must_fail is None or any(must_fail in f for f in failed))
        ok &= good
        print("  %s  %-62s level %d%s" % ("PASS" if good else "FAIL", label, level,
                                         (" (fails: " + ", ".join(failed) + ")") if failed else ""))

    def fig(spec, fid):
        return next(f for f in spec["figures"] if f["id"] == fid)

    base = _demo()
    expect("three stumps opening three members", base, 5)
    s = copy.deepcopy(base)                     # two stumps on two members is level 4
    del s["stumps"]["S3"]
    s["lattice"] = {k: v for k, v in s["lattice"].items() if "S3" not in k}
    s["figures"] = [f for f in s["figures"] if f["id"] != "C3"]
    for f in s["figures"]:
        if "lattice" in f:
            f["lattice"] = {k: v for k, v in f["lattice"].items() if "S3" not in k}
    expect("two stumps opening two members", s, 4)
    s = copy.deepcopy(base)                     # the rigorous standard route files an open member right
    s["members"]["a"]["routes"]["rigorous"] = 11.8
    expect("an open member the rigorous route files right", s, 0, "no easier route")
    s = copy.deepcopy(base)                     # a stump worth less than three times the family's spread
    for k in s["lattice"]:
        if "S2" in k.split("+"):
            s["lattice"][k]["b"] = s["lattice"][k]["b"] - 4.0 + 2.05
    for m in s["members"]:
        s["members"][m]["family"] = [v + (0.5 if v > s["members"][m]["golden"] else -0.5 if v < s["members"][m]["golden"] else 0)
                                     for v in s["members"][m]["family"]]
    expect("a stump worth under three times the family's spread", s, 0, "stump S2")
    s = copy.deepcopy(base)                     # one trick: every member rides on one stump
    for st in ("S2", "S3"):
        for k in s["lattice"]:
            if st in k.split("+"):
                for m in s["lattice"][k]:
                    s["lattice"][k][m] = s["members"][m]["golden"] + (-4.0 if ("S1" in k.split("+") and m == "a") else 0.0)
    expect("one stump carrying the call (the others move nothing)", s, 0, "stump S")
    s = copy.deepcopy(base)                     # a referee that does not separate the golden from a rival
    s["referee"]["rivals"]["rigorous"] = 0.615
    expect("a referee the rigorous rival also passes", s, 0, "referee")
    s = copy.deepcopy(base)                     # a referee slice that covers the target is a key
    s["referee"]["covers_target"] = True
    expect("a referee slice that covers the target", s, 0, "referee")
    s = copy.deepcopy(base)                     # a stump that dies when said out loud
    s["stumps"]["S1"]["steps_left"] = 1
    expect("a stump one step from its figure once named", s, 0, "said out loud")
    s = copy.deepcopy(base)                     # a stump priced on a reflex
    s["stumps"]["S1"]["precedents"] = ["R01"]
    expect("a stump citing a reflex", s, 0, "precedents")
    # the rubric
    s = copy.deepcopy(base)                     # no graded figures: the rubric is unpriced
    s["figures"] = []
    expect("a core with no graded figures", s, 0, "graded figures")
    s = _demo(SPARSE)                           # each stump moves its own member's figure and nothing else
    expect("a run that loses one stump still clears 50 (sparse figures)", s, 0, "one stump lost")
    s = _demo(SPARSE)                           # the same figures stated in one sentence are one criterion
    for f in s["figures"]:
        if f.get("member"):
            f["sentence"] = "every member's figure"
    lost = [r for r in check(s)[0] if r[0].startswith("one stump lost")]
    good = bool(lost) and lost[0][1] == "PASS"
    ok &= good
    print("  %s  %-62s %s" % ("PASS" if good else "FAIL", "figures of one sentence earned together or not at all",
                              lost[0][2][:60] if lost else "no rubric row"))
    s = copy.deepcopy(base)                     # figures no stump touches: counts and totals every run rebuilds
    keys = list(fig(s, "X")["lattice"])
    s["figures"] += [{"id": "N%d" % i, "block": "ask", "golden": 1000 + i, "exact": True,
                      "lattice": {k: 1000 + i for k in keys}, "routes": {"rigorous": 1000 + i}} for i in range(4)]
    expect("four ask figures no stump touches", s, 0, "the reflex route on the rubric")
    s = copy.deepcopy(base)                     # a band narrower than the honest family is a fork
    fig(s, "X")["band"] = [99.5, 100.5]
    expect("a band that leaves a variant outside", s, 0, "banded by the battery")
    s = copy.deepcopy(base)                     # a stump with no figure of its own
    s["figures"] = [f for f in s["figures"] if f["id"] != "C2"]
    expect("a stump whose fix alone earns nothing", s, 0, "fixed alone")
    s = copy.deepcopy(base)                     # a component that falls with two stumps is not one step's answer
    c1 = fig(s, "C1")
    c1["lattice"] = {k: (0.25 if ("S1" in k.split("+") or "S2" in k.split("+")) else 0.60) for k in c1["lattice"]}
    expect("a critical component that falls with two stumps", s, 0, "critical components independent")
    s = copy.deepcopy(base)                     # a stump whose only figures are joint has no component of its own
    c3 = fig(s, "C3")
    c3["lattice"] = {k: (55.0 if "S1" in k.split("+") else 40.0) for k in c3["lattice"]}
    expect("a stump with no component of its own", s, 0, "critical components independent")
    s = copy.deepcopy(base)                     # the strongest run unpriced
    del fig(s, "X")["routes"]
    expect("a figure with no value on the rigorous route", s, 0, "rigorous standard route on the rubric")
    s = copy.deepcopy(base)                     # the rigorous route lands the estimated figures
    for f in s["figures"]:
        if "routes" in f:
            f["routes"]["rigorous"] = f["golden"]
    expect("a rigorous route that earns over 50", s, 0, "rigorous standard route on the rubric")
    # the runs' recorded routes
    s = copy.deepcopy(base)                     # no run routes at all
    del s["run_routes"]
    expect("a core with none of the runs' routes", s, 0, "run routes listed")
    s = copy.deepcopy(base)                     # the generous route files the golden's call
    s["run_routes"]["generous"] = {"a": 12.4, "b": 8.4, "c": 12.9, "d": 15.4}
    expect("a generous route that lands the call", s, 0, "run routes land wrong")
    s = copy.deepcopy(base)                     # a referee shipped and the calibrated route declared absent
    s["run_routes"]["calibrated"] = {"none": "no file observes the target or any stump's own quantity"}
    expect("a referee with no calibrated route priced", s, 0, "run routes listed")
    s = copy.deepcopy(base)                     # no referee, a falsification check on the members' own records
    del s["referee"]
    s["run_routes"]["calibrated"] = {"none": "no file observes the target or any stump's own quantity"}
    s["falsification"] = {"check": "the within-group share across the recording bands", "observes_target": False,
                          "truth": 0.30, "golden": 0.31, "rivals": {"hedge": 0.15, "generous": 0.40}}
    expect("a falsification check in place of a referee", s, 5)
    s2 = copy.deepcopy(s)                       # a falsification check that observes the target is a referee
    s2["falsification"]["observes_target"] = True
    expect("a falsification check that observes the target", s2, 0, "falsification check")
    s = copy.deepcopy(base)                     # every miss below the golden's classes: one-sided
    for k in s["lattice"]:
        s["lattice"][k]["b"] = min(s["lattice"][k]["b"], 9.9)
    s["run_routes"]["generous"]["b"] = 9.6
    s["run_routes"]["generous"]["a"] = 9.8
    expect("misses on one side of the line only", s, 0, "both sides of the line")
    s = copy.deepcopy(base)                     # a run route with no value on a figure
    del fig(s, "X")["routes"]["hedge"]
    expect("a run route unpriced on the rubric", s, 0, "the hedge route on the rubric")
    s = copy.deepcopy(base)                     # the calibrated route earns the estimated figures
    for f in s["figures"]:
        if "routes" in f:
            f["routes"]["calibrated"] = f["golden"]
    s["run_routes"]["calibrated"] = {"a": 9.5, "b": 8.1, "c": 12.4, "d": 15.0}
    expect("a calibrated route that earns over 50", s, 0, "the calibrated route on the rubric")
    s = copy.deepcopy(base)                     # a stump that over-corrected alone lands the call
    s["stumps"]["S3"]["sides"]["over"] = {"a": 12.0, "b": 8.0, "c": 16.0, "d": 16.0}
    expect("a stump whose over-corrected side lands the call", s, 0, "stump S3 two-sided")
    s = copy.deepcopy(base)                     # a stump with no over-corrected side
    del s["stumps"]["S2"]["sides"]
    expect("a stump with no over-corrected side", s, 0, "stump S2 two-sided")
    s = copy.deepcopy(base)                     # one setting of a run route's family lands the call
    s["run_routes"]["cutoff:k5"] = {"a": 11.0, "b": 9.0, "c": 11.5, "d": 15.0}
    s["run_routes"]["cutoff:k20"] = {"a": 9.0, "b": 9.0, "c": 9.5, "d": 15.0}
    expect("a cut-off family with one setting that lands the call", s, 0, "run routes land wrong")
    s = copy.deepcopy(base)                     # a family whose every setting files a wrong call
    s["run_routes"]["cutoff:k5"] = {"a": 11.0, "b": 10.5, "c": 11.5, "d": 15.0}
    s["run_routes"]["cutoff:k20"] = {"a": 9.0, "b": 9.0, "c": 9.5, "d": 15.0}
    expect("a cut-off family wrong at every setting", s, 5)
    # v4 hardened checks: coded one-fact catch check, v4-ECF split rubric, coupled matrix
    s = copy.deepcopy(base)
    s["v4_hardened"] = True
    for sid, comp_v in (("S1", 0.35), ("S2", 0.45), ("S3", 50.0)):
        s["stumps"][sid]["one_fact_shortcut"] = {"members": s["lattice"][sid], "component": comp_v}
    expect("v4 hardened build with coupled asks and coded one-fact checks", s, 5)
    s2 = copy.deepcopy(s)                       # one-fact shortcut lands both call and component -> catch FAIL
    s2["stumps"]["S2"]["one_fact_shortcut"] = {"members": {"a": 12.0, "b": 8.0, "c": 12.5, "d": 15.0}, "component": 0.30}
    expect("a stump whose 1-step post-hint fix lands golden (catch)", s2, 0, "coded one-fact catch check")
    s3 = copy.deepcopy(s)                       # arithmetic rollups credited via ECF push one-lost > 50
    for f in s3["figures"]:
        if f["block"] == "ask" and f["id"] in ("X", "d"):
            f["ecf"] = True
    expect("v4-ECF rollup credit pushes one-stump-lost over 50", s3, 0, "v4-ECF one stump lost")
    s4 = copy.deepcopy(s)                       # a stump whose component falls jointly: a FAIL row, never a crash
    c3 = fig(s4, "C3")
    c3["lattice"] = {k: (55.0 if "S1" in k.split("+") else 40.0) for k in c3["lattice"]}
    expect("a coded shortcut on a stump with no component of its own", s4, 0, "critical components independent")
    # the spec of 2026-12-07: three or more independent steps on the v6 rubric
    v6 = _demo_v6()
    expect("v6: three hard steps, each with its own figures", v6, 5)
    s = copy.deepcopy(v6)                       # two hard steps and one demanding step
    del s["stumps"]["S3"]
    s["steps"]["R3"]["stumps"] = []
    s["lattice"] = {k: v for k, v in s["lattice"].items() if "S3" not in k}
    for k in s["lattice"]:
        s["lattice"][k]["c"] = s["members"]["c"]["golden"]
    for f in s["figures"]:
        if "lattice" in f:
            f["lattice"] = {k: (f["golden"] if f["id"] == "C3" else v) for k, v in f["lattice"].items() if "S3" not in k}
    expect("v6: two hard steps and a demanding one", s, 4)
    s2 = copy.deepcopy(s)                       # only two steps
    del s2["steps"]["R3"]
    s2["figures"] = [f for f in s2["figures"] if f.get("step") != "R3"]
    expect("v6: two steps only", s2, 0, "three or more independent steps")
    s = copy.deepcopy(v6)                       # a figure of one step moves with another step's stump
    c2 = fig(s, "C2")
    c2["lattice"] = {k: (0.55 if ("S1" in k.split("+") or "S2" in k.split("+")) else 0.30) for k in c2["lattice"]}
    expect("v6: a figure that moves with another step's stump", s, 0, "steps independent")
    s = copy.deepcopy(v6)                       # a step with a single criterion
    s["figures"] = [f for f in s["figures"] if f["id"] != "C3"]
    s["stumps"]["S3"]["one_fact_shortcut"]["figures"] = {}
    expect("v6: a step with one criterion", s, 0, "graded figures by step")
    s = copy.deepcopy(v6)                       # a step over the 30 cap
    s["steps"]["R1"]["share"] = 35.0
    expect("v6: a step over the 30 cap", s, 0, "points shape")
    s = copy.deepcopy(v6)                       # a hard step that keeps most of its points with its stump lost
    keys = list(fig(s, "C1")["lattice"])
    s["figures"].append({"id": "E1", "step": "R1", "weight": 3.0, "golden": 412, "exact": True,
                         "lattice": {k: 412 for k in keys}, "routes": {n: 412 for n in ("rigorous", "generous",
                                                                                         "calibrated", "hedge", "cutoff")}})
    s["stumps"]["S1"]["one_fact_shortcut"]["figures"]["E1"] = 412
    expect("v6: a hard step that keeps 60% with its stump lost", s, 0, "each hard step falls")
    s = copy.deepcopy(v6)                       # four steps, two of them lost still earn 47.5
    keys = list(fig(s, "C1")["lattice"])
    s["steps"]["R4"] = {"title": "a reconciliation", "stumps": []}
    s["figures"] += [{"id": "d", "step": "R4", "member": "d"},
                     {"id": "E4", "step": "R4", "golden": 318, "exact": True, "lattice": {k: 318 for k in keys},
                      "routes": {n: 318 for n in ("rigorous", "generous", "calibrated", "hedge", "cutoff")}}]
    expect("v6: four steps where two lost still earn 47.5", s, 0, "two hard steps lost")
    s = copy.deepcopy(v6)                       # a one-step fix once named lands the call and the step
    s["stumps"]["S2"]["one_fact_shortcut"] = {"members": {m: s["members"][m]["golden"] for m in s["members"]},
                                              "figures": {"C2": 0.30}}
    expect("v6: a stump whose fix once named lands it (a catch)", s, 0, "coded one-fact catch check")
    s = copy.deepcopy(v6)                       # no coded shortcut
    del s["stumps"]["S1"]["one_fact_shortcut"]
    expect("v6: a stump with no coded shortcut", s, 0, "coded one-fact catch check")
    s = copy.deepcopy(v6)                       # the rigorous route lands two steps
    for fid in ("C1", "C2"):
        fig(s, fid)["routes"]["rigorous"] = fig(s, fid)["golden"]
    s["members"]["a"]["routes"]["rigorous"] = 12.0
    s["members"]["b"]["routes"]["rigorous"] = 8.0
    expect("v6: a rigorous route that lands two steps", s, 0, "rigorous standard route on the v6 rubric")
    # profile "pairs": no single shortcut moves the call, every pair of hard steps does
    pp = _demo_pairs()
    expect("pairs: three hard steps, any two lost flip the call", pp, 5)
    s = copy.deepcopy(pp)                       # one shortcut alone moves the call
    for k in s["lattice"]:
        if "S1" in k.split("+"):
            s["lattice"][k]["d"] -= 3.5
    expect("pairs: a single shortcut that flips the call", s, 0, "stump S1")
    s = copy.deepcopy(pp)                       # a single shortcut leaves a member inside two honest spreads
    for k in s["lattice"]:
        if k == "S2":
            s["lattice"][k]["e"] = 9.5
    expect("pairs: a single shortcut too close to the line", s, 0, "stump S2")
    s = copy.deepcopy(pp)                       # a pair of hard steps that never moves the call
    for k in s["lattice"]:
        if k == "S1+S3":
            s["lattice"][k]["f"] = 11.0
    expect("pairs: a pair of hard steps that keeps the call", s, 0, "every pair of hard steps")
    s = copy.deepcopy(pp)                       # profile "pairs" needs the v6 steps
    s["rubric"] = "legacy"
    expect("pairs: a legacy spec", s, 0, "profile")
    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:
        sys.exit(selftest())
    print(__doc__)
    sys.exit(2)
