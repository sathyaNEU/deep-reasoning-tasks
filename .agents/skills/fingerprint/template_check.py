#!/usr/bin/env python3
"""template_check.py -- Mandatory post-architect structural clone & anti-template gate (2026-12-13).

    python3 .agents/skills/fingerprint/template_check.py taskNN
    python3 .agents/skills/fingerprint/template_check.py --all
    python3 .agents/skills/fingerprint/template_check.py --selftest

Run immediately after stump-architect finishes Stages 0-2 (before Stage 3 pack generation) and again
inside precut.py and gates.py. Refuses any draw (drawn >= 2026-12-13, not APPROVED/RETIRED) that
reuses the client-banned 9-submission house skeleton (guidelines/client/anti-templating-audit-2026-12-13.md)
or clones the structural shape of an existing live, submitted, or approved build.

Seven structural checks:
  1. template.parallel_channels   BLOCK  per-unit sum of 3-4 parallel additive channels (thresholded,
                                         capped, budgeted, OR ranked) or banned/missing combination_structure
  2. template.cleaning_boilerplate BLOCK  >=3 of 4 boilerplate opening tells (mixed ISO/day-first dates,
                                         exact batch retry duplicates, TEST/CANCELLED/SANDBOX rows,
                                         generic administrative CSV distractor pair) or exact Layer-1 clone
  3. template.closeout_scaffold   BLOCK  F1/F2/F3 closed-archive scaffold, drop-one lattice, or Cartesian
                                         method grid leaking into Build brief goldens, submission.md, or XLSX
  4. template.structural_clone    BLOCK  6-axis structural vector (combination_structure, decision_form,
                                         unit_grain, input_format_mix, deliverable_set, cleaning_archetype)
                                         repeats combination_structure+decision_form of last 4 draws or any
                                         approved/submitted build, or matches >=4/6 axes of any live build
  5. template.skeleton_guard      BLOCK  any hard BLOCK from skeleton.py (closed strategies, Fellow-ID
                                         approved/retired lessons incl. state_dependent_observation_intensity,
                                         in-flight RUNS collision, house shell, or skeleton clone)
  6. template.rubric_balance      WARN/  step shares + REC (15) + IF (10) mismatch from 100 or <2 hard steps
                                  BLOCK  unable to hold a 2-hard-step miss <= 45/100
  7. template.format_monoculture  WARN   pack relies solely on flat CSVs + 1 PDF without format diversity

Zero token cost; spawns no agent; exit 0 on PASS/WARN, exit 1 on any BLOCK.
"""
import json
import os
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
CARDS_DIR = HERE / "cards"
ENFORCE_FROM = "2026-12-13"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import skeleton  # noqa: E402


def _task_dir(arg):
    p = Path(arg)
    if p.is_dir():
        return p.resolve()
    m = re.fullmatch(r"((?:[a-z]+_)?task\d+)", arg.strip())
    if m:
        return (REPO / m.group(1)).resolve()
    m = re.fullmatch(r"(\d+)", arg.strip())
    if m:
        return (REPO / ("task" + m.group(1))).resolve()
    return p.resolve()


def _read_text(path, limit=None):
    try:
        txt = Path(path).read_text(encoding="utf-8", errors="ignore")
        return txt[:limit] if limit else txt
    except Exception:
        return ""


def _section(note_text, heading):
    m = re.search(r"^##\s+" + re.escape(heading) + r"\s*$(.*?)(?=^##\s+|\Z)", note_text, re.M | re.S)
    return m.group(1).strip() if m else ""


def _xlsx_sheets(path):
    try:
        with zipfile.ZipFile(path) as zf:
            wb = zf.read("xl/workbook.xml").decode("utf-8", "ignore")
            return re.findall(r'name="([^"]+)"', wb)
    except Exception:
        return []


def _extract_cleaning_tells(card, note_text, target_files):
    """Detect Michael's 4-piece boilerplate Layer-1 cleaning opening."""
    layer1_str = " ".join(card.get("layer1") or []) if isinstance(card, dict) else ""
    brief = _section(note_text, "Build brief")
    deep = _section(note_text, "Deep reasoning")
    blob = (layer1_str + "\n" + brief + "\n" + deep).lower()

    tells = []
    # (a) Mixed ISO YYYY-MM-DD and day-first DD/MM/YYYY dates
    has_iso_dmy = bool(re.search(
        r"(?:mixed|both|dual).{0,60}(?:iso|yyyy-mm-dd).{0,60}(?:dd/mm/yyyy|day-first|european|portuguese|french|italian|british|german)"
        r"|(?:dd/mm/yyyy|day-first).{0,60}(?:iso|yyyy-mm-dd)",
        blob, re.S,
    ))
    if has_iso_dmy:
        tells.append("mixed_iso_dmy_dates")

    # (b) Exact batch retry / retransmission duplicate rows
    has_retries = bool(re.search(
        r"\b(?:batch\s+retr|retransmission\s+dup|exact\s+(?:batch\s+)?dup|duplicate\s+(?:nightly|batch|scada|extract|upload|feed|sync|retry)|"
        r"retried\s+(?:batch|extract|rows|exports)|repeated\s+batch)",
        blob,
    ))
    if has_retries:
        tells.append("batch_retry_duplicates")

    # (c) TEST / CANCELLED / SANDBOX status rows stripped up front
    has_status_junk = bool(re.search(
        r"\b(?:test\s*/\s*cancelled|cancelled\s*/\s*test|test,\s*cancelled|sandbox\s+(?:rows|entries|records)|"
        r"cancelled\s+test|test\s+and\s+cancelled|diagnostic\s*/\s*test|non-active\s+test)\b",
        blob,
    ))
    if has_status_junk:
        tells.append("test_cancelled_sandbox_rows")

    # (d) Generic administrative/facilities/fleet/vegetation CSV distractor pair
    fn_blob = " ".join(target_files).lower() + "\n" + brief.lower() + "\n" + layer1_str.lower()
    admin_dist_hits = re.findall(
        r"\b(?:fleet|fuel|diesel|vehicle|vegetation|trimming|facilities|office_lease|headquarters|parking|canteen|"
        r"lighting|pallet|commuting|uniform|cleaning_contract|landscaping|datacentre_lease|bucket_inspection|sf6_gas)\b",
        fn_blob,
    )
    has_csv_distractor_pair = (len(set(admin_dist_hits)) >= 2) or bool(re.search(
        r"(?:two|2)\s+unlabelled\s+(?:operational\s+|administrative\s+)?distractors?.{0,140}\.csv",
        blob, re.S,
    ))
    if has_csv_distractor_pair:
        tells.append("generic_admin_csv_distractor_pair")

    return tells


def _extract_input_formats(note_text, target_files):
    """Classify the pack's file format mix from target/ or Design Note Build brief."""
    exts = set()
    for fn in target_files:
        ext = Path(fn).suffix.lower().lstrip(".")
        if ext:
            exts.add(ext)
    if not exts and note_text:
        brief = _section(note_text, "Build brief")
        for ext in re.findall(r"\b[\w\-]+\.(csv|tsv|xlsx|xls|pdf|json|jsonl|ndjson|sqlite|db|sqlite3|xml|html|txt|log|parquet|md|yaml|ini|conf)\b", brief, re.I):
            exts.add(ext.lower())
    if not exts:
        return "unknown"
    rich = exts - {"csv", "pdf"}
    if not rich:
        return "csv_plus_pdf_only"
    return "+".join(sorted(exts))


def _infer_unit_grain(card, note_text, prompt_txt):
    """Classify the structural decision unit grain."""
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or ""
    form = sk.get("decision_form") or ""
    blob = (
        (prompt_txt or "") + "\n"
        + str((card or {}).get("niche") or "") + "\n"
        + str((card or {}).get("driver") or "") + "\n"
        + _section(note_text, "Independent steps")[:1500]
    ).lower()

    if combo == "single_figure_and_uncertainty_bound" or form in ("certify_figure_against_line", "act_if_interval_clears_line"):
        return "system_macro_figure"
    if combo == "policy_dial_or_rule_optimization" or form in ("dial_or_cap_setting", "monitoring_rule_with_alerts"):
        return "policy_dial_or_rule"
    if combo == "multi_period_trajectory_or_timing" or form in ("forecast_figure_with_range", "timing_or_schedule_choice"):
        return "multi_period_timeline"
    if combo == "counterfactual_or_program_verdict" or form in ("go_hold_stop_on_figure", "banded_call_on_figure", "pick_one_of_few_options"):
        return "single_program_or_option_choice"
    if combo == "root_cause_reconciled_bridge" or form == "ranked_causes_bridge":
        return "aggregate_cause_bridge"
    if combo == "entity_or_schema_conformance_audit" or form == "reconciled_record_or_table":
        return "conformed_entity_table"
    if re.search(r"\b(?:five|six|seven|eight|nine|ten|twelve|\d+)\s+(?:[\w/-]+\s+){0,3}(?:districts?|regions?|corridors?|zones?|desks?|branches?|lines?|loops?|counties|provinces|cells|sleeves|areas|books)\b", blob):
        return "multi_unit_panel"
    return form or "other"


def _structural_vector(card, note_text="", prompt_txt="", target_files=()):
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or "undeclared"
    form = sk.get("decision_form") or "unknown"
    delivs = "+".join(sorted({Path(d).suffix.lower().lstrip(".") for d in (card.get("deliverables") or []) if Path(d).suffix})) or "unknown"
    tells = _extract_cleaning_tells(card, note_text, target_files)
    clean_arch = "boilerplate_quartet" if len(tells) >= 3 else ("mixed:" + ",".join(sorted(tells)) if tells else "custom_domain_hygiene")
    return {
        "combination_structure": combo,
        "decision_form": form,
        "unit_grain": _infer_unit_grain(card, note_text, prompt_txt),
        "input_format_mix": _extract_input_formats(note_text, target_files),
        "deliverable_set": delivs,
        "cleaning_archetype": clean_arch,
        "cleaning_tells": tells,
    }


def _check_parallel_channels(card, note_text, prompt_txt, core_txt, sub_txt):
    """Detect per-unit parallel additive channels (thresholded, capped, budgeted, OR ranked)."""
    sk = (card or {}).get("skeleton") or {}
    combo = sk.get("combination_structure") or ""
    hits = []
    if combo == "additive_channels_vs_unit_threshold":
        hits.append("skeleton.combination_structure=additive_channels_vs_unit_threshold")

    comb_sec = _section(note_text, "Independent steps") + "\n" + _section(note_text, "Stump core")
    blob = (prompt_txt + "\n" + str((card or {}).get("driver") or "") + "\n" + comb_sec + "\n" + sub_txt[:3500]).lower()

    # Pattern A: explicit E1+E2+E3(+E4) or C1+C2+C3 or S1+S2+S3 additive sum
    if re.search(
        r"\b(?:e_?tot\s*=\s*e1\s*\+\s*e2\s*\+\s*e3|"
        r"c_?tot\s*=\s*c1\s*\+\s*c2\s*\+\s*c3|"
        r"e1\s*\+\s*e2\s*\+\s*e3(?:\s*\+\s*e4)?|"
        r"c1\s*\+\s*c2\s*\+\s*c3(?:\s*\+\s*c4)?|"
        r"l1\s*\+\s*l2\s*\+\s*l3(?:\s*\+\s*l4)?|"
        r"r1\s*\+\s*r2\s*\+\s*r3(?:\s*\+\s*r4)?)",
        blob,
    ):
        hits.append("explicit_e1_plus_e2_plus_e3_sum")

    # Pattern B: prose describing 3 or 4 parallel/additive/disjoint channels/streams summed per unit
    if re.search(
        r"(?:three|four|3|4)\s+(?:mutually\s+exclusive\s+|disjoint\s+|independent\s+|parallel\s+|additive\s+){1,2}"
        r"(?:channels?|streams?|subsystems?|components?|rates?|layers?)\b.{0,180}"
        r"\b(?:sum(?:med|ming)?|additive|total\s+(?:eue|loss|saidi|burden|exposure|risk|error|rate|cost|overrun))",
        blob, re.S,
    ) or re.search(
        r"(?:exact\s+)?(?:unrounded\s+)?additive\s+sum\s+of\s+(?:three|four|3|4)\s+(?:mutually\s+exclusive|disjoint|independent|parallel)?",
        blob,
    ):
        hits.append("parallel_additive_channels_prose")

    # Pattern C: core.py combining 3-4 parallel per-unit channel dicts directly by addition
    if core_txt and re.search(
        r"\be1\[[^\]]+\]\s*\+\s*e2\[[^\]]+\]\s*\+\s*e3\[[^\]]+\]|"
        r"\bc1\[[^\]]+\]\s*\+\s*c2\[[^\]]+\]\s*\+\s*c3\[[^\]]+\]|"
        r"\b(?:e1|c1|ch1|s1)_by_\w+\[[^\]]+\]\s*\+\s*(?:e2|c2|ch2|s2)_by_\w+\[[^\]]+\]\s*\+\s*(?:e3|c3|ch3|s3)_by_\w+\[[^\]]+\]",
        core_txt,
    ):
        hits.append("core_py_per_unit_channel_sum")

    return hits


def _check_closeout_scaffold(note_text, sub_txt, golden_sheets):
    """Detect F1/F2/F3 scaffold, drop-one lattice, and Cartesian method grid in deliverables/writeup/brief."""
    hits = []
    brief = _section(note_text, "Build brief")

    # Check golden workbook tab names (both built XLSX and planned Build brief Goldens:)
    tab_blob = " | ".join(golden_sheets).lower() + "\n" + brief.lower()
    bad_tabs = re.findall(
        r"\b(?:falsification|method\s+grid|drop[- ]one|robustness\s*&\s*routes|route\s+comparisons|"
        r"variant\s+battery|step\s*1\b.{0,40}\bstep\s*2\b.{0,40}\bstep\s*3\b|archive\s+validation)\b",
        tab_blob,
    )
    if bad_tabs:
        hits.append("boilerplate_golden_tabs(%s)" % ", ".join(sorted(set(bad_tabs))[:4]))

    # Check submission.md for internal F1/F2/F3 or drop-one/Cartesian recitation
    if sub_txt:
        if re.search(r"\bF1\b.{0,300}\bF2\b.{0,300}\bF3\b", sub_txt, re.S):
            hits.append("f1_f2_f3_in_submission_md")
        if re.search(
            r"\b(?:cartesian|drop-one|leave-one-out\s+lattice|method\s+grid|"
            r"0\s*/\s*\d[\d,]*\s+(?:cartesian\s+)?flips|\d[\d,]*\s+cartesian\s+combinations)\b",
            sub_txt, re.I,
        ):
            hits.append("drop_one_or_cartesian_in_submission_md")

    # Check if Design Note uses uniform F1..F3 closed-archive falsification across every step
    ref_match = re.search(r"^Referee:\s*(.+)$", note_text, re.M)
    if ref_match and re.search(r"\bF1\b.{0,220}\bF2\b.{0,220}\bF3\b", ref_match.group(1)):
        # Also check if Build brief or Results chain carries F1-F3 as a graded/published support step
        rc = _section(note_text, "Results chain")
        if re.search(r"\bF1\s*[-–to]+\s*F[34]\b|\bF1,\s*F2,\s*F3\b", rc):
            hits.append("uniform_f123_results_chain_step")

    return hits


def _check_rubric_balance(note_text, tdir):
    """Verify step share sum == 100 and >=2 hard steps carry enough weight to land <=45."""
    findings = []
    ind = _section(note_text, "Independent steps")
    shares = []
    hard_shares = []
    for line in ind.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", line.strip()):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 5 and re.search(r"independent\s+step|step\s*\d", cells[0], re.I):
                m_sh = re.search(r"(\d+(?:\.\d+)?)", cells[4])
                if m_sh:
                    sh = float(m_sh.group(1))
                    shares.append(sh)
                    if "hard" in cells[1].lower():
                        hard_shares.append(sh)
    if shares:
        tot = sum(shares) + 15.0 + 10.0
        if len(hard_shares) < 2:
            findings.append((
                "BLOCK", "template.rubric_balance",
                "fewer than 2 hard independent steps (%d found): client bar requires >=2 hard steps" % len(hard_shares),
                "design at least 2 deeply engineered, genuinely novel hard steps"
            ))
        elif len(hard_shares) >= 2:
            two_smallest_hard = sum(sorted(hard_shares)[:2])
            miss_two_raw = (sum(shares) + 10.0) - two_smallest_hard
            miss_two_pct = 100.0 * miss_two_raw / max(tot, 1.0)
            if len(hard_shares) >= 4:
                # Pigeonhole bound: 4 equal hard steps summing to 75 earn 18.75 each, so 2 missed + REC = 47.5% (< 50 bar)
                # and 3 missed + REC = 28.75% (<= 35.5%). Block if any 2-miss reaches >= 49.0% or 3-miss > 35.5%.
                three_smallest_hard = sum(sorted(hard_shares)[:3])
                miss_three_pct = 100.0 * ((sum(shares) + 10.0) - three_smallest_hard) / max(tot, 1.0)
                if miss_two_pct > 49.0 or miss_three_pct > 35.5:
                    findings.append((
                        "BLOCK", "template.rubric_balance",
                        "4+ hard steps: missing 2 lightest hard steps (%.1f pts) + REC leaves %.1f%% (limit <= 49.0%%) or 3 lightest leaves %.1f%% (limit <= 35.5%%)"
                        % (two_smallest_hard, miss_two_pct, miss_three_pct),
                        "balance 4 hard steps evenly (e.g. 19/19/19/18 or 17.5x4) or concentrate weight on 3 hard steps (25/25/25)"
                    ))
            elif miss_two_pct > 45.5:
                findings.append((
                    "BLOCK", "template.rubric_balance",
                    "missing the two lightest hard steps (%.1f pts) + REC (15) leaves %.1f%%/100 (> 45 bar)"
                    % (two_smallest_hard, miss_two_pct),
                    "concentrate weight on 2-3 high-quality independent steps (e.g. 27/27/21 or 25/25/25) so any 2 hard misses land <= 35-45"
                ))
        if abs(tot - 100.0) > 1.5:
            findings.append((
                "WARN", "template.rubric_balance",
                "step shares (%.1f) + REC (15) + IF (10) = %.1f (expected 100.0; avoid 95-vs-100 denominator drift)"
                % (sum(shares), tot),
                "set Independent steps shares to sum to 75.0 exactly (e.g. 25/25/25, 28/27/20, or 19/19/19/18)"
            ))
    return findings


def evaluate(task_arg, enforce_all=False):
    tdir = _task_dir(task_arg)
    task = tdir.name
    all_cards = skeleton.load_cards()
    card = next((c for c in all_cards if c.get("task") == task), None)
    pstat = skeleton.pipeline_statuses()
    status = pstat.get(task, "")
    appr = skeleton.approved_set()

    note_txt = _read_text(tdir / "DESIGN_NOTE.md")
    prompt_txt = _read_text(tdir / "prompt.txt")
    core_txt = _read_text(tdir / "generator" / "core.py")
    sub_txt = _read_text(tdir / "submission.md")

    target_files = []
    if (tdir / "target").is_dir():
        target_files = sorted(f.name for f in (tdir / "target").iterdir() if f.is_file())
    golden_sheets = []
    if (tdir / "golden").is_dir():
        for xf in sorted((tdir / "golden").glob("*.xlsx")):
            golden_sheets.extend(_xlsx_sheets(xf))

    drawn = str((card or {}).get("drawn") or "")[:10]
    is_appr = bool(card and (task, skeleton.arch_num(card.get("architecture"))) in appr)
    is_retired = status in ("APPROVED", "RETIRED")
    enforce = enforce_all or (not is_appr and not is_retired and (not drawn or drawn >= ENFORCE_FROM))

    findings = []

    def add(level, rule, msg, fix=""):
        if not enforce and level == "BLOCK":
            level = "WARN"
            msg += " (grandfathered pre-%s or settled status %s)" % (ENFORCE_FROM, status or "approved")
        findings.append({"level": level, "rule": rule, "msg": msg, "fix": fix})

    if card is None:
        add("BLOCK", "template.missing_card",
            "no fingerprint card at .agents/skills/fingerprint/cards/%s.json" % task,
            "register the card via guard.py register before leaving stage 2")
        return {"task": task, "enforce": enforce, "vector": {}, "nearest": [], "findings": findings}

    # 1. Parallel additive channels check
    p_hits = _check_parallel_channels(card, note_txt, prompt_txt, core_txt, sub_txt)
    if p_hits:
        add("BLOCK", "template.parallel_channels",
            "reuses retired parallel additive-channel topology (%s): client audit 2026-12-13 bans summing 3-4 parallel channels per unit (whether thresholded, capped, budgeted, or ranked)"
            % "; ".join(p_hits),
            "redesign around a genuinely non-additive combination structure (ratio/product, policy dial/threshold optimization, single system figure + uncertainty bound, schedule/queue dispatch, counterfactual Go/Hold/Stop, multi-period trajectory, or root-cause bridge)")

    # 2. Boilerplate Layer-1 cleaning opening check
    vec = _structural_vector(card, note_txt, prompt_txt, target_files)
    tells = vec["cleaning_tells"]
    if len(tells) >= 3:
        add("BLOCK", "template.cleaning_boilerplate",
            "stacks %d/4 tells of the retired boilerplate cleaning opening (%s)" % (len(tells), ", ".join(tells)),
            "change the data layout and cleaning role (Michael 2026-12-13): replace boilerplate retries/TEST rows/mixed ISO-DMY/admin CSV distractors with authentic process-native hygiene (schema cutovers, vintage restatements, unaligned fiscal windows, multi-sheet agency books, JSON/SQLite/text logs, unit/currency transitions)")
    elif len(tells) == 2:
        add("WARN", "template.cleaning_boilerplate",
            "uses 2/4 tells of the boilerplate cleaning opening (%s); vary Layer-1 hygiene so tasks do not open the same way" % ", ".join(tells))

    # 3. Closeout scaffold check (F1/F2/F3, drop-one, Cartesian method grid)
    c_hits = _check_closeout_scaffold(note_txt, sub_txt, golden_sheets)
    if c_hits:
        add("BLOCK", "template.closeout_scaffold",
            "carries retired closeout boilerplate (%s): client audit 2026-12-13 explicitly bans closed-archive F1/F2/F3, drop-one lattices, and method grids in deliverables/writeups"
            % "; ".join(c_hits),
            "keep variant/factorial checks strictly inside core.py and DESIGN_NOTE.md; strip F1/F2/F3, drop-one, Cartesian, and Route Comparison tabs/prose from Build brief Goldens, submission.md, and golden XLSX; vary trap verification modes across steps")

    # 4. 6-axis structural clone comparison against ALL other builds
    compare_axes = ("combination_structure", "decision_form", "unit_grain", "input_format_mix", "deliverable_set", "cleaning_archetype")
    others_scored = []
    recent_live = []
    for oc in all_cards:
        ot = oc.get("task")
        if ot == task:
            continue
        ost = pstat.get(ot, "")
        if oc.get("architecture_spent") or ost in ("RETIRED", "RETURNED"):
            continue
        odir = REPO / ot
        onote = _read_text(odir / "DESIGN_NOTE.md", 16000)
        oprompt = _read_text(odir / "prompt.txt", 2000)
        otfiles = sorted(f.name for f in (odir / "target").iterdir() if f.is_file()) if (odir / "target").is_dir() else []
        ovec = _structural_vector(oc, onote, oprompt, otfiles)
        matched = [ax for ax in compare_axes if vec[ax] == ovec[ax] and vec[ax] not in ("unknown", "undeclared", "other", "custom_domain_hygiene")]
        same_combo_form = (
            vec["combination_structure"] not in ("undeclared", "")
            and vec["combination_structure"] == ovec["combination_structure"]
            and vec["decision_form"] == ovec["decision_form"]
        )
        odrawn = str(oc.get("drawn") or "")[:10]
        is_o_comm = (ost in ("APPROVED", "SUBMITTED")) or ((ot, skeleton.arch_num(oc.get("architecture"))) in appr)
        entry = {
            "task": ot,
            "arch": skeleton.arch_num(oc.get("architecture")),
            "status": ost or ("APPROVED" if is_o_comm else "LIVE"),
            "drawn": odrawn,
            "committed": is_o_comm,
            "matched_axes": matched,
            "same_combo_form": same_combo_form,
            "vector": ovec,
        }
        others_scored.append(entry)
        if not is_o_comm:
            recent_live.append(entry)

    others_scored.sort(key=lambda e: (-len(e["matched_axes"]), not e["same_combo_form"], e["drawn"]), reverse=False)
    recent_by_date = sorted(others_scored, key=lambda e: (e["drawn"], e["task"]), reverse=True)[:4]

    # Check exact combination_structure + decision_form repeat against last 4 draws or any approved/submitted build
    cf_hits = [e for e in others_scored if e["same_combo_form"] and (e["committed"] or e in recent_by_date)]
    if cf_hits:
        who = ", ".join("%s v%s [%s]" % (e["task"], e["arch"], e["status"]) for e in cf_hits[:4])
        add("BLOCK", "template.structural_clone",
            "combination_structure (%s) + decision_form (%s) repeats recent/committed build(s): %s"
            % (vec["combination_structure"], vec["decision_form"], who),
            "pick an unused combination_structure + decision_form pair from skeleton_vocab.json")

    # Check >=4/6 structural axes matching ANY live/submitted/approved build
    heavy_clones = [e for e in others_scored if len(e["matched_axes"]) >= 4]
    if heavy_clones:
        top = heavy_clones[0]
        add("BLOCK", "template.structural_clone",
            "matches %d/6 structural axes of %s v%s [%s] (%s)"
            % (len(top["matched_axes"]), top["task"], top["arch"], top["status"], ", ".join(top["matched_axes"])),
            "differentiate decision grain, combination topology, input format mix, deliverables, and cleaning hygiene before Stage 3")

    # 5. Delegate directly to skeleton.py (closed strategies, Fellow-ID banned/approved, RUNS collision, house shell)
    sk_fs = skeleton.findings(card, all_cards, enforce_closed=True)
    for f in sk_fs:
        if f["level"] == "BLOCK":
            add("BLOCK", "template.skeleton_guard", "%s: %s" % (f["rule"], f["msg"]), f.get("fix") or "")

    # 6. Rubric balance check
    for lv, rl, msg, fx in _check_rubric_balance(note_txt, tdir):
        add(lv, rl, msg, fx)

    # 7. Format monoculture check
    if vec["input_format_mix"] == "csv_plus_pdf_only":
        add("WARN", "template.format_monoculture",
            "pack uses only flat CSVs + PDF (csv_plus_pdf_only): add a 3rd domain-native format (SQLite .db, JSON/NDJSON, multi-sheet .xlsx agency table, TSV, XML, or plain-text operational log) to diversify data layout")

    return {
        "task": task,
        "arch": skeleton.arch_num(card.get("architecture")),
        "drawn": drawn,
        "status": status,
        "enforce": enforce,
        "vector": vec,
        "nearest": others_scored[:3],
        "findings": findings,
    }


def _print_result(res):
    blocks = [f for f in res["findings"] if f["level"] == "BLOCK"]
    warns = [f for f in res["findings"] if f["level"] == "WARN"]
    verdict = "BLOCK" if blocks else ("WARN" if warns else "PASS")
    vec = res.get("vector") or {}
    print("%s  template_check (%s v%s, drawn %s, status %s)" % (
        verdict, res["task"], res.get("arch", "?"), res.get("drawn") or "?", res.get("status") or "?"))
    if vec:
        print("  shape: combo=%s | form=%s | grain=%s | formats=%s | deliv=%s | cleaning=%s" % (
            vec.get("combination_structure"), vec.get("decision_form"), vec.get("unit_grain"),
            vec.get("input_format_mix"), vec.get("deliverable_set"), vec.get("cleaning_archetype")))
    for n in res.get("nearest") or []:
        print("  nearest: %s v%s [%s] matches %d/6 (%s)" % (
            n["task"], n["arch"], n["status"], len(n["matched_axes"]), ", ".join(n["matched_axes"]) or "none"))
    for f in res["findings"]:
        print("  %-5s %-28s %s" % (f["level"], f["rule"], f["msg"]))
        if f["fix"] and f["level"] == "BLOCK":
            print("        fix: %s" % f["fix"])
    return 1 if blocks else 0


def _selftest():
    print("== template_check.py selftest ==")
    ok = True
    # Probe 1: Synthetic additive E1+E2+E3+E4 + boilerplate cleaning + F1-F4/Cartesian MUST BLOCK
    p1_card = {
        "task": "probe_additive_quad", "architecture": 1, "drawn": "2026-12-13",
        "deliverables": ["unit_scores.csv", "summary_model.xlsx"],
        "layer1": [
            "mixed ISO YYYY-MM-DD and DD/MM/YYYY date formats",
            "exact batch retry duplicate rows",
            "TEST and CANCELLED sandbox rows filtered",
            "two unlabelled administrative distractors: facilities_parking.csv and fleet_fuel.csv",
        ],
        "skeleton": {
            "decision_form": "set_over_threshold",
            "combination_structure": "additive_channels_vs_unit_threshold",
            "answer_pattern": "naive_set_swaps_members",
            "lessons": ["state_dependent_observation_intensity"],
        },
    }
    p1_note = (
        "## Build brief\nGoldens: summary_model.xlsx (Step1, Step2, Step3, Step4, Falsification, Method Grid)\n"
        "Total per corridor: E_tot = E1 + E2 + E3 + E4 compared against 20.0M threshold across 7 corridors.\n"
        "Closed-archive F1, F2, F3, F4 checks and drop-one lattice with 0/625 Cartesian method grid flips.\n"
    )
    p1_par = _check_parallel_channels(p1_card, p1_note, "Which 7 corridors exceed the 20.0M threshold?", "", "E1 + E2 + E3 + E4")
    p1_cln = _extract_cleaning_tells(p1_card, p1_note, ["facility_leases.csv", "travel_expenses.csv"])
    p1_cls = _check_closeout_scaffold(p1_note, "F1 .. F2 .. F3 .. F4 drop-one lattice and 0/625 Cartesian flips", ["Step1", "Step2", "Step3", "Falsification"])
    g1 = bool(p1_par) and len(p1_cln) >= 3 and bool(p1_cls)
    ok &= g1
    print("  %s  synthetic additive quad template caught -> parallel=%s, clean=%d/4, closeout=%s" % (
        "PASS" if g1 else "FAIL", bool(p1_par), len(p1_cln), bool(p1_cls)))

    # Probe 2: Synthetic parallel-channels clone MUST BLOCK on parallel_channels + cleaning + closeout
    fake_card = {
        "task": "probe_clone", "architecture": 1, "drawn": "2026-12-13",
        "deliverables": ["ranking.csv", "model.xlsx"],
        "layer1": [
            "exact batch retry duplicates",
            "mixed ISO YYYY-MM-DD and DD/MM/YYYY dates",
            "cancelled test and sandbox rows",
            "two unlabelled distractors: fleet_fuel.csv and office_lease.csv",
        ],
        "skeleton": {
            "decision_form": "set_over_threshold",
            "combination_structure": "additive_channels_vs_unit_threshold",
            "answer_pattern": "naive_set_swaps_members",
            "lessons": ["state_dependent_observation_intensity"],
        },
    }
    p_hits = _check_parallel_channels(fake_card, "C_tot = C1 + C2 + C3 across 7 corridors", "", "", "")
    c_tells = _extract_cleaning_tells(fake_card, "", ["fleet_fuel.csv", "office_lease.csv"])
    cl_hits = _check_closeout_scaffold("## Build brief\nGoldens: model.xlsx (Step1, Step2, Step3, Falsification)", "F1 .. F2 .. F3 and 0/2,401 Cartesian flips", ["Step1", "Step2", "Step3", "Falsification"])
    g2 = bool(p_hits) and len(c_tells) >= 3 and bool(cl_hits)
    ok &= g2
    print("  %s  synthetic parallel-channels clone caught -> parallel=%s, clean=%d/4, closeout=%s" % (
        "PASS" if g2 else "FAIL", bool(p_hits), len(c_tells), bool(cl_hits)))

    # Probe 3: Synthetic genuinely non-templated policy-dial / single-system design MUST NOT trigger parallel/clean/closeout
    fresh_card = {
        "task": "probe_fresh", "architecture": 1, "drawn": "2026-12-13",
        "deliverables": ["tariff_trigger_schedule.csv", "reserve_calibration_model.xlsx"],
        "layer1": [
            "mid-2024 SCADA schema cutover renaming feeder telemetry columns in SQLite archive",
            "quarterly regulatory restatement vintages superseding provisional JSON notices",
        ],
        "skeleton": {
            "decision_form": "dial_or_cap_setting",
            "combination_structure": "policy_dial_or_rule_optimization",
            "answer_pattern": "figure_crosses_bar",
            "lessons": ["proxy_link_differs_by_arm", "starting_point_anchoring", "calendar_grid_shift"],
        },
    }
    fresh_note = (
        "## Build brief\nFiles: dispatch.sqlite, notices.json, tariff_book.xlsx, telemetry_2023_2026.csv, meter_reads_2023_2026.csv, rulebook.pdf\n"
        "Goldens: tariff_trigger_schedule.csv, reserve_calibration_model.xlsx (Trigger Calibration, Load Response, Loss Exposure, Settlement Ledger)\n"
        "## Independent steps\n| Step | Kind | Stumps | Own result | Share |\n|---|---|---|---|---|\n"
        "| Independent step 1: Peak load elasticity | hard | S1 | 0.42 | 27.5 |\n"
        "| Independent step 2: Reserve outage tail | hard | S2 | 14.8 MW | 27.5 |\n"
        "| Independent step 3: Settlement cost basis | demanding | S3 | 112 EUR/MWh | 20.0 |\n"
    )
    p3 = _check_parallel_channels(fresh_card, fresh_note, "What reserve trigger threshold should the operator set?", "", "Optimal threshold is 14.8 MW.")
    t3 = _extract_cleaning_tells(fresh_card, fresh_note, ["dispatch.sqlite", "notices.json", "tariff_book.xlsx", "telemetry_2023_2026.csv", "rulebook.pdf"])
    c3 = _check_closeout_scaffold(fresh_note, "Optimal threshold is 14.8 MW based on settlement balance and peak response.", ["Trigger Calibration", "Load Response", "Loss Exposure", "Settlement Ledger"])
    r3 = _check_rubric_balance(fresh_note, REPO)
    g3 = (not p3) and (len(t3) == 0) and (not c3) and (not any(x[0] == "BLOCK" for x in r3))
    ok &= g3
    print("  %s  fresh non-templated policy-dial design passes cleanly (0 blocks, formats=%s)" % (
        "PASS" if g3 else "FAIL", _extract_input_formats(fresh_note, [])))
    return 0 if ok else 1


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return _selftest()
    if argv[0] == "--all":
        bad = 0
        for p in sorted(CARDS_DIR.glob("*.json")):
            res = evaluate(p.stem)
            bad |= _print_result(res)
        return bad
    res = evaluate(argv[0])
    return _print_result(res)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
