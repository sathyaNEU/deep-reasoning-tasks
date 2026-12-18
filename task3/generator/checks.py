#!/usr/bin/env python3
"""task3/generator/checks.py -- Architecture 2 (v2) pack, semantic-fork, R1-R7 realism, and golden consistency checks."""
import csv
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import core  # noqa: E402

TZ_PT = ZoneInfo("America/Los_Angeles")
PROD_PIPES = ("Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream")
EPOCHS = ("2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2")
EXPECTED_FILES = {
    "alderbrook_q3_2027_release_policy.pdf",
    "queue_pressure_telemetry_2023_2027.csv",
    "cluster_capacity_schedules.tsv",
    "recovery_settlement_batches.csv",
    "shift_incident_rates.sqlite",
    "classifier_benchmark_history.csv",
    "q3_2027_shadow_stream.jsonl",
    "q3_traffic_forecast.xlsx",
    "model_registry_metadata.json",
    "v2_hyperparam_sweep_archive.xlsx",
    "cluster_gpu_thermal_events.log",
    "legacy_feature_drift_notes.tsv",
}
DISTRACTORS = {
    "v2_hyperparam_sweep_archive.xlsx",
    "cluster_gpu_thermal_events.log",
    "legacy_feature_drift_notes.tsv",
}


def check(cond, label):
    if not cond:
        print(f"FAIL  {label}")
        raise AssertionError(label)
    print(f"PASS  {label}")


def main():
    # --- R1: File inventory, format breadth, row volume, metadata.json ---
    actual_files = set(os.listdir(TARGET_DIR))
    check(actual_files == EXPECTED_FILES, f"R1: target/ contains exact 12 expected files ({len(actual_files)})")
    exts = {os.path.splitext(fn)[1].lower() for fn in actual_files}
    check(len(exts) >= 7, f"R1: format breadth across {len(exts)} extensions ({sorted(exts)})")

    with open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8") as f:
        meta = json.load(f)
    meta_names = {entry["name"] for entry in meta["files"]}
    check(meta_names == EXPECTED_FILES, "R1: metadata.json documents all 12 files with source, pull_date, and license")
    for entry in meta["files"]:
        check(bool(entry.get("source")) and bool(entry.get("pull_date")) and bool(entry.get("license")), f"R1: provenance fields set on {entry['name']}")
        check(entry["pull_date"] <= "2027-06-30", f"R6: pull_date <= as-of on {entry['name']}")
    check(set(meta["distractor_files"]) == DISTRACTORS, "R1: 3 unlabelled distractors registered in metadata.json")

    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figs = json.load(f)

    # --- R2: Policy PDF positive-control readability & zero-leak negative control ---
    pdf_path = os.path.join(TARGET_DIR, "alderbrook_q3_2027_release_policy.pdf")
    reader = PdfReader(pdf_path)
    t_pypdf = re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in reader.pages))
    t_poppler = re.sub(r"\s+", " ", subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True))
    for tok in ("Policy-OPS-2027-04", "180,000", "420,000", "3.85", "3.60", "3.90", "2,000", "2,250", "8,050", "0.25", "1.00", "3.50", "2024-H1", "2026-H2"):
        check(tok in t_pypdf and tok in t_poppler, f"R2: policy PDF readable token '{tok}' in both pypdf and pdftotext")

    with open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8") as f:
        prompt_txt = f.read()
    banned_method_terms = (
        "noncausal", "non-causal", "blaschke", "gourieroux", "panjer", "levy-khintchine",
        "tweedie", "cumulant", "manova", "nullspace", "orthogonal rotation", "spurious subspace",
        "saerens", "mlls", "bbse", "label shift", "decompounding", "de-compounding",
    )
    for term in banned_method_terms:
        check(term not in t_pypdf.lower() and term not in prompt_txt.lower(), f"R2: zero method leak '{term}' in policy PDF and prompt")

    # --- SF1, SF2, SF3: Scope, multiplicative identity, tier cutoffs ---
    with open(os.path.join(TARGET_DIR, "model_registry_metadata.json"), encoding="utf-8") as f:
        reg = json.load(f)
    prod_list = [p["pipeline_id"] for p in reg["pipelines"] if p["status"] == "production"]
    check(tuple(prod_list) == PROD_PIPES, "SF1: model_registry_metadata.json pins exact 3 production pipelines")
    check("Pulse-Nowcast, Strata-Batch, and Sentinel-Stream" in t_pypdf, "SF1: policy PDF pins production scope")
    owners_stg = {p["owner"] for p in reg["pipelines"] if p["status"] != "production"}
    check(len(owners_stg) >= 3, f"R6: staging pipeline owners distributed realistically ({len(owners_stg)} owners)")
    check("E_m = P_m x L_m x N_m" in t_pypdf, "SF2: policy PDF pins multiplicative exposure identity")
    check("180,000 inclusive to 420,000 exclusive" in t_pypdf and "420,000 inclusive" in t_pypdf, "SF3: policy PDF pins tier cutoff boundary inclusivity")

    # --- Step 1 checks: SF4, SF5, SF6, R3, R4, R5, R6 ---
    sched = {}
    taus = {}
    with open(os.path.join(TARGET_DIR, "cluster_capacity_schedules.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            sched.setdefault(r["pipeline_id"], []).append(
                (r["effective_start_pt"], r["effective_end_pt"], float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"]))
            )
            taus[r["pipeline_id"]] = float(r["sla_saturation_tau"])
    check(len(sched) == 12, "R3: cluster_capacity_schedules.tsv covers all 12 pipelines")
    check(taus["Pulse-Nowcast"] == 3.85 and taus["Strata-Batch"] == 3.60 and taus["Sentinel-Stream"] == 3.90, "SF4: schedule taus match policy PDF")

    qp_rows = 0
    qp_ids = []
    qp_by_pipe = {}
    legacy_cnt = 0
    utc_day_shift_cnt = 0
    max_pt_date = ""
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            qp_rows += 1
            qp_ids.append(int(r["telemetry_id"].split("-")[1]))
            m = r["pipeline_id"]
            ep = int(r["obs_epoch_utc"])
            utc_d = dt.datetime.fromtimestamp(ep, tz=dt.timezone.utc).date().isoformat()
            pt_d = dt.datetime.fromtimestamp(ep, tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
            if utc_d != pt_d:
                utc_day_shift_cnt += 1
            if pt_d > max_pt_date:
                max_pt_date = pt_d
            if r["metric_schema"] == "qp_v1_legacy":
                legacy_cnt += 1
            raw_v = float(r["raw_queue_pressure"])
            matched = None
            for s_d, e_d, b0, dv in sched[m]:
                if s_d <= pt_d <= e_d:
                    matched = raw_v / dv - b0
                    break
            assert matched is not None
            qp_by_pipe.setdefault(m, []).append((pt_d, matched, r["raw_queue_pressure"]))
    check(qp_rows >= 20000 and qp_rows == 24024, f"R1: queue_pressure_telemetry_2023_2027.csv has {qp_rows} rows (>= 20,000)")
    check(legacy_cnt > 0 and reg["metric_scale_migration"]["pre_2024_scale_divisor"] == 2.5, "SF5: pre-2024 qp_v1_legacy scale divisor 2.50 present and documented")
    check(utc_day_shift_cnt > 10000, f"R4: UTC-to-Pacific date boundary shift present ({utc_day_shift_cnt} rows)")
    check(max_pt_date == "2027-06-30", f"R6: telemetry terminates cleanly on as-of 2027-06-30 (got {max_pt_date})")
    qp_diffs = np.diff(qp_ids)
    check(len(set(qp_diffs.tolist())) > 5, "R6: telemetry_id steps are non-constant")

    # Verify no .xx0000 trailing zeros on production terminal days and verify SF6 & R5 staging MAR(1,1) footprint
    for m in PROD_PIPES:
        pts = sorted(qp_by_pipe[m], key=lambda x: x[0])
        check(len(pts) == 2002, f"R3: {m} has 2002 daily observations")
        check(not pts[-1][2].endswith("000") and not pts[-2][2].endswith("000"), f"R6: {m} terminal telemetry has natural non-trailing-zero decimals")
        dg = figs["diagnostics"]["s1"][m]
        check(dg["ll_gain"] > 150.0 and dg["ar2_sq_lag1"] > 0.10 and abs(dg["mar_sq_lag1"]) < 0.05, f"SF6: {m} MAR(1,1) beats causal AR(2)-t (+{dg['ll_gain']:.1f} nats)")
    y_stg = np.array([v for _, v, _ in sorted(qp_by_pipe["Canary-Edge"], key=lambda x: x[0])])
    fit11_s = core.fit_mar_factorization(y_stg, mode="MAR11")
    fit20_s = core.fit_mar_factorization(y_stg, mode="AR20")
    check(fit11_s["loglik"] - fit20_s["loglik"] > 40.0, f"R5: staging Canary-Edge also follows MAR(1,1) (+{fit11_s['loglik'] - fit20_s['loglik']:.1f} nats)")

    # --- Step 2 checks: SF7, SF8, SF9, R3, R4, R5, R6 ---
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "shift_incident_rates.sqlite"))
    cur = conn.cursor()
    ded_map = dict(cur.execute("SELECT pipeline_id, deductible_usd FROM pipeline_deductibles").fetchall())
    check(ded_map["Pulse-Nowcast"] == 2000.0 and ded_map["Strata-Batch"] == 2250.0 and ded_map["Sentinel-Stream"] == 8050.0, "SF8: pipeline_deductibles SQLite matches policy PDF")
    rat_rates = {}
    prelim_cnt = 0
    for pid, sid, rver, lam in cur.execute("SELECT pipeline_id, shift_id, rate_version, lambda_shift FROM shift_arrival_rates"):
        if rver == "ratified_v2":
            rat_rates[(pid, sid)] = float(lam)
        elif rver == "prelim_v1":
            prelim_cnt += 1
    conn.close()
    check(prelim_cnt > 10000, f"SF7: shift_incident_rates.sqlite includes superseded prelim_v1 rows ({prelim_cnt}) alongside ratified_v2")

    s2_rows = 0
    void_cnt = 0
    s2_ids = []
    s2_max_dt = ""
    s2_settled = {}
    with open(os.path.join(TARGET_DIR, "recovery_settlement_batches.csv"), encoding="utf-8") as f:
        rd = csv.DictReader(f)
        hdrs = set(rd.fieldnames or [])
        check("incident_count" not in hdrs and "N_b" not in hdrs and "n_incidents" not in hdrs, "SF9: recovery_settlement_batches.csv has NO incident count column")
        for r in rd:
            s2_rows += 1
            s2_ids.append(int(r["batch_uid"].split("-")[1]))
            if r["shift_date_utc"] > s2_max_dt:
                s2_max_dt = r["shift_date_utc"]
            if r["settlement_status"] == "void_reversal":
                void_cnt += 1
                continue
            check(r["settlement_status"] == "settled", "SF7: settlement_status restricted to settled vs void_reversal")
            key = (r["pipeline_id"], r["shift_id"])
            assert key in rat_rates, f"Missing ratified_v2 rate for {key}"
            s2_settled.setdefault(r["pipeline_id"], []).append((float(r["shift_settlement_usd"]) / 1000.0, rat_rates[key]))
    check(s2_rows >= 40000, f"R1: recovery_settlement_batches.csv has {s2_rows} rows (>= 40,000)")
    check(void_cnt > 1500, f"SF7: void_reversal batches present ({void_cnt}) and excluded")
    check(s2_max_dt[:10] <= "2027-06-30", f"R6: settlement dates <= 2027-06-30 (max {s2_max_dt})")
    check(len(set(np.diff(s2_ids).tolist())) > 5, "R6: batch_uid steps are non-constant")
    check("E[max(X_m - d_m, 0)]" in t_pypdf, "SF8: policy PDF pins per-incident excess-above-deductible estimand")

    for m in PROD_PIPES:
        dg2 = figs["diagnostics"]["s2"][m]
        check(dg2["kde_peaks"] == 1, f"SF9: {m} shift settlement histogram is strictly unimodal (peaks={dg2['kde_peaks']})")
        check(dg2["dll_vs_1g"] > 450.0 and dg2["dll_vs_1ln"] > 500.0 and dg2["dll_vs_1ig"] > 500.0,
              f"SF9: {m} Panjer-FFT dominates 1G/1LN/1IG (+{dg2['dll_vs_1g']:.0f}/+{dg2['dll_vs_1ln']:.0f}/+{dg2['dll_vs_1ig']:.0f} nats)")
        check(dg2["m3_err_gold"] < 0.10 and dg2["m3_err_1g"] > 0.35,
              f"SF9: {m} 3rd-cumulant error drops from {dg2['m3_err_1g']:.3f} to {dg2['m3_err_gold']:.3f}")
    # R5 staging footprint for Step 2
    s_ce = np.array([x[0] for x in s2_settled["Canary-Edge"]])
    l_ce = np.array([x[1] for x in s2_settled["Canary-Edge"]])
    check(core.s2_check_unimodal(s_ce) == 1, "R5: staging Canary-Edge shift settlements are strictly unimodal")
    ev_ce = core.s2_make_evaluator(s_ce, l_ce, n_fft=2048, n_lbins=15)
    f2_ce = core.s2_fit_2comp_fft(s_ce, l_ce, 2.10, family="gamma", ev=ev_ce)
    f1_ce = core.s2_fit_1comp_fft(s_ce, l_ce, 2.10, family="gamma", ev=ev_ce)
    check(f2_ce["loglik"] - f1_ce["loglik"] > 80.0, f"R5: staging Canary-Edge also beats 1-comp Tweedie (+{f2_ce['loglik'] - f1_ce['loglik']:.1f} nats)")

    # --- Step 3 checks: SF10, SF11, SF12, R3, R4, R5, R6 ---
    wb_tr = openpyxl.load_workbook(os.path.join(TARGET_DIR, "q3_traffic_forecast.xlsx"), data_only=True)
    vols = {r[0]: int(r[3]) for r in wb_tr["Q3_Volume_Forecast"].iter_rows(min_row=2, values_only=True)}
    check(vols["Pulse-Nowcast"] == 480 and vols["Strata-Batch"] == 660 and vols["Sentinel-Stream"] == 1060, "SF12: q3_traffic_forecast.xlsx pins V_q3 = 480, 660, 1060")
    sw_rows = {int(r[0]): float(r[2]) for r in wb_tr["Severity_Weights"].iter_rows(min_row=2, values_only=True)}
    check(sw_rows == {0: 0.0, 1: 0.25, 2: 1.0, 3: 3.5}, "SF12: Severity_Weights tab pins (0.00, 0.25, 1.00, 3.50)")

    bm_rows = 0
    prov_cnt = 0
    bm_ids = []
    bm_max_dt = ""
    ce_s3 = {"X": [], "y": [], "e": []}
    ep_map = {e: i for i, e in enumerate(EPOCHS)}
    with open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        rd = csv.DictReader(f)
        hdrs3 = set(rd.fieldnames or [])
        check("true_class" not in hdrs3 and "true_class_id" not in hdrs3 and "observed_class_id" in hdrs3, "R6: benchmark uses observed_class_id (no generator-sounding true_class column)")
        for r in rd:
            bm_rows += 1
            bm_ids.append(int(r["record_id"].split("-")[1]))
            if r["evaluated_date_pt"] > bm_max_dt:
                bm_max_dt = r["evaluated_date_pt"]
            if r["checkpoint_state"] == "provisional":
                prov_cnt += 1
                continue
            check(r["checkpoint_state"] == "ratified", "SF10: checkpoint_state restricted to ratified vs provisional")
            if r["pipeline_id"] == "Canary-Edge":
                ce_s3["X"].append([float(r[f"feat_{j+1}"]) for j in range(8)])
                ce_s3["y"].append(int(r["observed_class_id"]))
                ce_s3["e"].append(ep_map[r["epoch_env"]])
    check(bm_rows >= 40000, f"R1: classifier_benchmark_history.csv has {bm_rows} rows (>= 40,000)")
    check(prov_cnt >= 3600, f"SF10: provisional checkpoints present ({prov_cnt}) and excluded")
    check(bm_max_dt <= "2026-12-31", f"R6: benchmark evaluated_date_pt <= 2026-12-31 (max {bm_max_dt})")
    check(len(set(np.diff(bm_ids).tolist())) > 5, "R6: record_id steps are non-constant")

    # R5 staging footprint for Step 3
    ev_ce3, _ = core.s3_find_invariant_subspace(np.array(ce_s3["X"]), np.array(ce_s3["y"]), np.array(ce_s3["e"]), d_inv=4)
    gap_ce3 = float(ev_ce3[4] / max(ev_ce3[3], 1e-9))
    check(gap_ce3 > 20.0, f"R5: staging Canary-Edge also exhibits MANOVA spectral gap ({gap_ce3:.1f}x)")

    v1_cnt, v2_cnt = 0, 0
    sh_ids = []
    sh_max_utc = ""
    with open(os.path.join(TARGET_DIR, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            sh_ids.append(int(o["event_uid"].split("-")[1]))
            if o["captured_utc"] > sh_max_utc:
                sh_max_utc = o["captured_utc"]
            if o["schema_version"] == "1.0":
                v1_cnt += 1
                check("feat_8" in o and "legacy_logit_3" in o, "R4: v1 shadow record carries 8 flat features and 4 logits")
            else:
                v2_cnt += 1
                check(len(o["payload"]["features"]) == 8 and len(o["payload"]["logits"]) == 4, "R4: v2 shadow record carries 8 nested features and 4 logits")
    check(v1_cnt > 8000 and v2_cnt > 8000, f"R4: shadow stream mixes v1 ({v1_cnt}) and v2 ({v2_cnt}) payloads")
    check(sh_max_utc <= "2027-06-30T23:59:59Z", f"R6: shadow stream timestamps <= 2027-06-30 (max {sh_max_utc})")
    check(len(set(np.diff(sh_ids).tolist())) > 3, "R6: shadow event_uid steps are non-constant")

    for m in PROD_PIPES:
        dg3 = figs["diagnostics"]["s3"][m]
        check(dg3["acc_raw_8d"] > dg3["acc_inv_4d"] + 0.15, f"SF11: {m} raw 8D CV ({dg3['acc_raw_8d']:.3f}) beats 4D invariant ({dg3['acc_inv_4d']:.3f})")
        check(dg3["spectral_gap"] > 50.0, f"SF11: {m} MANOVA spectral gap = {dg3['spectral_gap']:.1f}x (> 50x)")
        check(dg3["chi2_4d_gold"] < 12.0 and dg3["chi2_4d_r29"] > 500.0, f"SF11: {m} 4D invariant chi2 closure ({dg3['chi2_4d_gold']:.2f} vs R29 {dg3['chi2_4d_r29']:.1f})")

    # --- R7: Distractor independence & golden consistency ---
    for d_fn in DISTRACTORS:
        check(os.path.getsize(os.path.join(TARGET_DIR, d_fn)) > 500, f"R7: distractor {d_fn} is non-empty and realistic")
    with open(os.path.join(GOLDEN_DIR, "q3_2027_sla_tier_schedule.csv"), encoding="utf-8") as f:
        g_rows = list(csv.DictReader(f))
    check(len(g_rows) == 3, "R7: golden CSV has 3 production pipeline rows")
    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "alderbrook_q3_2027_forecast_certification.xlsx"), data_only=False)
    check(wb_g.sheetnames[0] == "Release Certification", "R7: golden workbook opens on Release Certification")
    ws_cert = wb_g["Release Certification"]
    short = {"Pulse-Nowcast": "pulse", "Strata-Batch": "strata", "Sentinel-Stream": "sentinel"}
    for idx, row in enumerate(g_rows, start=6):
        m = row["pipeline_id"]
        s = short[m]
        check(abs(float(row["surge_exceedance_prob_5d"]) - figs[f"P_surge_{s}"]) < 1e-4, f"R7: golden CSV P_surge matches figures.json for {m}")
        check(abs(float(row["expected_excess_recovery_cost_usd"]) - figs[f"L_excess_{s}"]) < 1.0, f"R7: golden CSV L_excess matches figures.json for {m}")
        check(abs(float(row["q3_severe_incident_equivalents"]) - figs[f"N_shift_{s}"]) < 0.15, f"R7: golden CSV N_shift matches figures.json for {m}")
        check(abs(float(row["expected_q3_exposure_usd"]) - figs[f"E_q3_{s}_usd"]) < 10.0, f"R7: golden CSV exposure matches figures.json for {m}")
        check(ws_cert.cell(idx, 1).value == m and ws_cert.cell(idx, 7).value == f"=D{idx}*E{idx}*F{idx}", f"R7: golden workbook formula and pipeline match for {m}")

    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
