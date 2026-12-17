#!/usr/bin/env python3
"""task3/generator/checks.py -- Comprehensive bar block (R1-R7), semantic forks (SF1-SF12),
pinning list, realism sweep, input gates, and distractor deletion assertions (50+ assertions).
"""
import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import build  # noqa: E402
import core  # noqa: E402

TZ_PT = ZoneInfo("America/Los_Angeles")
PASSES = []


def ok(label, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSES.append((label, detail))


def read_pdf_texts(pdf_path):
    r = PdfReader(pdf_path)
    t_pypdf = "\n".join(p.extract_text() or "" for p in r.pages)
    t_pdftotext = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    return t_pypdf, t_pdftotext


def main():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figs = json.load(f)
    with open(os.path.join(HERE, "effort.json"), encoding="utf-8") as f:
        eff = json.load(f)
    with open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8") as f:
        meta = json.load(f)

    ev = build.read_and_evaluate_cut_pack(TARGET_DIR)
    pdf_path = os.path.join(TARGET_DIR, "alderbrook_q3_2027_release_policy.pdf")
    t_pypdf, t_pdftotext = read_pdf_texts(pdf_path)

    # ---- POSITIVE CONTROL + ABSENCE CHECKS (H25 / leak safety) ----
    pos_ctrl = "Policy-OPS-2027-04"
    ok("PDF_positive_control_pypdf", pos_ctrl in t_pypdf, "policy id present in pypdf")
    ok("PDF_positive_control_pdftotext", pos_ctrl in t_pdftotext, "policy id present in pdftotext")
    banned_pdf_terms = [
        "noncausal", "MAR(1,1)", "Blaschke", "Gourieroux", "MBAR", "Bennett",
        "thermodynamic integration", "Laplace", "anticausal", "label shift",
        "BCTS", "MLLS", "Saerens", "BBSE", "covariate shift", "synthetic", "fictional",
    ]
    for term in banned_pdf_terms:
        ok(f"PDF_no_leak_{term}", term.lower() not in t_pypdf.lower() and term.lower() not in t_pdftotext.lower(), f"absent: {term}")

    # ---- INPUT GATES ----
    files = sorted(os.listdir(TARGET_DIR))
    ok("Gate_file_count", len(files) == 12, f"{len(files)} usable files")
    exts = {os.path.splitext(fn)[1].lower() for fn in files}
    ok("Gate_format_diversity", len(exts) >= 7, f"formats={sorted(exts)}")

    def count_csv_rows(fn):
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            return sum(1 for _ in f) - 1

    n_qp = count_csv_rows("queue_pressure_telemetry_2023_2027.csv")
    n_mc = count_csv_rows("bayesian_severity_mcmc_draws.csv")
    n_bm = count_csv_rows("classifier_benchmark_history.csv")
    ok("Gate_large_csv_1", n_qp >= 20000, f"telemetry rows={n_qp}")
    ok("Gate_large_csv_2", n_mc >= 20000, f"mcmc rows={n_mc}")
    ok("Gate_large_csv_3", n_bm >= 20000, f"benchmark rows={n_bm}")

    # ---- BAR BLOCK R1..R7 ----
    # R1: raw material (no answer-key or pre-computed target columns in any CSV)
    forbidden_cols = {"is_correct", "basin_id", "true_regime", "bias_flag", "shift_weight", "recommended_tier", "expected_q3_exposure_usd"}
    for fn in ("queue_pressure_telemetry_2023_2027.csv", "bayesian_severity_mcmc_draws.csv", "classifier_benchmark_history.csv"):
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            hdr = set(next(csv.reader(f)))
        ok(f"R1_raw_cols_{fn}", hdr.isdisjoint(forbidden_cols), f"clean headers in {fn}")

    # R2: neutral mess (cleaning recovers exact clean series/draws with zero residual drift)
    for m in core.PIPELINES:
        ok(f"R2_s1_days_{m}", ev["s1"]["diag"][m]["n_days"] == 2002, f"n_days={ev['s1']['diag'][m]['n_days']}")
        ok(f"R2_s2_sample_counts_{m}", ev["s2"]["diag"][m]["n_sample_A"] == 4000 and ev["s2"]["diag"][m]["n_sample_B"] == 2000, "exact post-warmup sample counts")
        ok(f"R2_s3_counts_{m}", ev["s3"]["diag"][m]["n_ratified"] == 10000 and ev["s3"]["diag"][m]["n_shadow"] == 7000, "exact ratified + conformed shadow counts")

    # R3: hurried figures outside bands by margin; thorough figures inside bands
    for m in core.PIPELINES:
        lo1, hi1 = ev["bands"]["P_surge"][m]
        ok(f"R3_s1_gold_in_band_{m}", lo1 <= ev["s1"]["golden"][m] <= hi1)
        ok(f"R3_s1_hurried_out_{m}", ev["s1"]["hurried"][m] < lo1 - 0.05 or ev["s1"]["hurried"][m] > hi1 + 0.05,
           f"hur={ev['s1']['hurried'][m]:.4f} vs [{lo1:.4f},{hi1:.4f}]")
        lo2, hi2 = ev["bands"]["L_post_usd"][m]
        ok(f"R3_s2_gold_in_band_{m}", lo2 <= ev["s2"]["golden"][m] * 1000 <= hi2)
        ok(f"R3_s2_hurried_out_{m}", ev["s2"]["hurried"][m] * 1000 < lo2 - 100 or ev["s2"]["hurried"][m] * 1000 > hi2 + 100,
           f"hur={ev['s2']['hurried'][m]*1000:.0f} vs [{lo2:.0f},{hi2:.0f}]")
        lo3, hi3 = ev["bands"]["N_shift"][m]
        ok(f"R3_s3_gold_in_band_{m}", lo3 <= ev["s3"]["golden"][m] <= hi3)
        ok(f"R3_s3_hurried_out_{m}", ev["s3"]["hurried"][m] < lo3 - 100 or ev["s3"]["hurried"][m] > hi3 + 100,
           f"hur={ev['s3']['hurried'][m]:.1f} vs [{lo3:.1f},{hi3:.1f}]")

    # R4: no plant / no Gate G ranking artifact
    ok("R4_no_gate_g_ranking_in_pdf", "275," not in t_pypdf and "652," not in t_pypdf and "127," not in t_pypdf, "no golden exposure in PDF")

    # R5: footprint outside deciding units (staging/archived units genuinely carry all 3 phenomena)
    # Check Canary-Edge MAR(1,1) log-likelihood gain
    sched_ce = []
    with open(os.path.join(TARGET_DIR, "cluster_capacity_schedules.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["pipeline_id"] == "Canary-Edge":
                sched_ce.append((r["effective_start_pt"], r["effective_end_pt"], float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"])))
    ce_pts = []
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["pipeline_id"] == "Canary-Edge":
                pt_d = dt.datetime.fromtimestamp(int(r["obs_epoch_utc"]), tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
                for s_dt, e_dt, b0, dv in sched_ce:
                    if s_dt <= pt_d <= e_dt:
                        ce_pts.append((pt_d, float(r["raw_queue_pressure"]) / dv - b0))
                        break
    y_ce = np.array([v for _, v in sorted(ce_pts)])
    ce_ll_gain = core.fit_mar_factorization(y_ce, "MAR11")["loglik"] - core.fit_mar_factorization(y_ce, "AR20")["loglik"]
    ok("R5_s1_staging_footprint", ce_ll_gain > 80.0, f"Canary-Edge MAR LL gain={ce_ll_gain:.1f}")

    # Check Canary-Edge disconnected basins in bayesian_severity_mcmc_draws.csv
    ce_t1 = []
    with open(os.path.join(TARGET_DIR, "bayesian_severity_mcmc_draws.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["pipeline_id"] == "Canary-Edge" and r["phase"] == "sample":
                ce_t1.append(float(r["theta_1"]))
    ce_t1 = np.array(ce_t1)
    ok("R5_s2_archived_footprint", np.sum(ce_t1 < -1.0) > 3000 and np.sum(ce_t1 > 1.0) > 1500, "Canary-Edge shows both disconnected basins")

    # Check Canary-Edge label shift in shadow stream vs benchmark
    ce_src_x = []
    with open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["pipeline_id"] == "Canary-Edge" and r["checkpoint_state"] == "ratified":
                ce_src_x.append(float(r["feat_1"]))
    ce_tgt_x = []
    with open(os.path.join(TARGET_DIR, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            if o["pipeline_id"] == "Canary-Edge":
                ce_tgt_x.append(float(o["feat_1"]) if o["schema_version"] == "1.0" else float(o["payload"]["features"]["f1"]))
    ok("R5_s3_staging_footprint", abs(np.mean(ce_tgt_x) - np.mean(ce_src_x)) > 0.25,
       f"Canary-Edge feat_1 shift={np.mean(ce_tgt_x) - np.mean(ce_src_x):+.3f}")

    # R6: one-fact test
    for h in eff["hints"]:
        ok(f"R6_hint_scope_{h['rescues'][0]}", len(h["rescues"]) == 1, f"rescues only {h['rescues']}")
    for sid in ("S1", "S2", "S3"):
        j = next(x for x in eff["factorial"]["judgments"] if x["id"] == sid)
        ok(f"R6_single_fix_still_wrong_{sid}", j["alone"]["answer"] != eff["factorial"]["golden_answer"], f"{sid} fixed alone still wrong")

    # R7: all 20+ variants land on exact golden call; nearest margin >= 2x spread
    g_call = tuple(build.tier_idx(ev["E"]["golden"][m]) for m in core.PIPELINES)
    for m_idx, m in enumerate(core.PIPELINES):
        fam = ev["E"]["family"][m]
        calls_m = {build.tier_idx(v) for v in fam}
        ok(f"R7_variants_unanimous_{m}", calls_m == {g_call[m_idx]}, f"{len(fam)} variants all tier {g_call[m_idx]+1}")
        spr = max(abs(v - ev["E"]["golden"][m]) for v in fam)
        margin = min(abs(ev["E"]["golden"][m] - cut) for cut in core.TIER_LINES)
        ok(f"R7_margin_ge_2x_spread_{m}", margin >= 2.0 * spr, f"margin={margin:.1f}k spread={spr:.1f}k ratio={margin/spr:.2f}x")

    # ---- SEMANTIC FORK TABLE SF1..SF12 ----
    t_norm = re.sub(r"\s+", " ", t_pypdf)
    with open(os.path.join(TARGET_DIR, "model_registry_metadata.json"), encoding="utf-8") as f:
        reg = json.load(f)
    prod_list = [p["pipeline_id"] for p in reg["pipelines"] if p["status"] == "production"]
    ok("SF1: production_scope", prod_list == list(core.PIPELINES) and "exclusively to pipelines designated with active production status" in t_norm)
    ok("SF2: multiplicative_identity", "E_m = P_m x L_m x N_m" in t_norm)
    ok("SF3: tier_boundaries", "180,000 inclusive to 420,000 exclusive" in t_norm and min(figs["margins_usdk"].values()) > 40.0)
    ok("SF4: five_day_horizon", "five consecutive operating days immediately following the 30 June 2027" in t_norm and "3.85" in t_norm)
    ok("SF5: metric_scale_cutover", abs(reg["metric_scale_migration"]["pre_2024_scale_divisor"] - 2.50) < 1e-9)
    ok("SF6: mar11_vs_ar2_data_refutation", all(ev["s1"]["diag"][m]["ll_gain"] > 170.0 for m in core.PIPELINES) and all(ev["s1"]["diag"][m]["ar2_sq_lag1"] > 0.10 for m in core.PIPELINES))
    ok("SF7: warmup_exclusion", "All sampler adaptation warmup iterations are excluded" in t_norm)
    ok("SF8: base_prior_beta_1", "full production base prior (full likelihood weight, scale = 1.0)" in t_norm)
    ok("SF9: basin_cut_invariance", all(abs(ev["s2"]["variants"][m][5] - ev["s2"]["golden"][m]) / ev["s2"]["golden"][m] < 0.03 for m in core.PIPELINES))
    ok("SF10: epoch_selection_invariance", all(build.tier_idx(ev["s1"]["golden"][m] * ev["s2"]["golden"][m] * ev["s3"]["variants"][m][5]) == g_call[i] for i, m in enumerate(core.PIPELINES)))
    ok("SF11: label_shift_vs_covariate_shift", all(ev["s3"]["diag"][m]["chi2_6d_gold"] < 15.0 and ev["s3"]["diag"][m]["chi2_6d_cov"] > 150.0 for m in core.PIPELINES))
    ok("SF12: severity_weights", "Benign = 0.00, Minor = 0.25, Major = 1.00, and Critical = 3.50" in t_norm)

    # ---- PINNING LIST ASSERTIONS ----
    ok("Pin_cutoffs", "180,000" in t_pypdf and "420,000" in t_pypdf)
    ok("Pin_betas_sqlite", reg["power_scaling_ladder_betas"] == list(core.S2_BETAS))
    wb_tf = openpyxl.load_workbook(os.path.join(TARGET_DIR, "q3_traffic_forecast.xlsx"), data_only=True)
    vols = {r[0]: r[3] for r in wb_tf["Q3_Volume_Forecast"].iter_rows(min_row=2, values_only=True)}
    ok("Pin_V_q3", vols["Pulse-Nowcast"] == 485 and vols["Strata-Batch"] == 830 and vols["Sentinel-Stream"] == 1000)

    # ---- REALISM SWEEP (H16, H37, no constant ID steps, max date <= as_of) ----
    def check_non_constant_ids(fn, col):
        nums = []
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            for i, r in enumerate(csv.DictReader(f)):
                if i >= 500:
                    break
                nums.append(int(re.search(r"(\d+)$", r[col]).group(1)))
        diffs = set(np.diff(nums))
        ok(f"Realism_non_const_id_{fn}", len(diffs) >= 4, f"unique id steps={len(diffs)}")

    check_non_constant_ids("queue_pressure_telemetry_2023_2027.csv", "telemetry_id")
    check_non_constant_ids("bayesian_severity_mcmc_draws.csv", "draw_uid")
    check_non_constant_ids("classifier_benchmark_history.csv", "record_id")

    # Max dates <= 2027-06-30 PT
    max_ep = 0
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            max_ep = max(max_ep, int(r["obs_epoch_utc"]))
    max_pt = dt.datetime.fromtimestamp(max_ep, tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
    ok("Realism_max_telemetry_date_le_asof", max_pt <= "2027-06-30", f"max_pt={max_pt}")

    # ---- DISTRACTOR DELETION TEST ----
    tmp = tempfile.mkdtemp(prefix="task3-nodist-")
    try:
        shutil.copytree(TARGET_DIR, os.path.join(tmp, "target"))
        for dfn in meta["distractor_files"]:
            os.remove(os.path.join(tmp, "target", dfn))
        ev_nodist = build.read_and_evaluate_cut_pack(os.path.join(tmp, "target"))
        for m in core.PIPELINES:
            ok(f"Distractor_deletion_{m}",
               abs(ev_nodist["E"]["golden"][m] - ev["E"]["golden"][m]) < 1e-12,
               "exact zero movement when all 3 distractors deleted")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---- GOLDEN DELIVERABLE CONSISTENCY ----
    with open(os.path.join(GOLDEN_DIR, "q3_2027_sla_tier_schedule.csv"), encoding="utf-8") as f:
        g_rows = list(csv.DictReader(f))
    ok("Golden_csv_rows", len(g_rows) == 3)
    for r in g_rows:
        m = r["pipeline_id"]
        ok(f"Golden_csv_match_{m}",
           abs(float(r["surge_exceedance_prob_5d"]) - round(ev["s1"]["golden"][m], 4)) < 1e-6
           and abs(float(r["expected_recovery_cost_usd"]) - round(ev["s2"]["golden"][m] * 1000.0, 0)) < 1e-6
           and abs(float(r["q3_severe_incident_equivalents"]) - round(ev["s3"]["golden"][m], 1)) < 1e-6)

    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "alderbrook_q3_2027_forecast_certification.xlsx"), data_only=False)
    ok("Golden_xlsx_tabs", wb_g.sheetnames == [
        "Release Certification", "Surge Path Dynamics", "Posterior Recovery Integration",
        "Shadow Workload Transport", "Sensitivity Summary",
    ])

    print(f"PASS checks.py: {len(PASSES)} assertions passed, 0 failed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
