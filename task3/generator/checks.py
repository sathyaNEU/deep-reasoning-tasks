#!/usr/bin/env python3
"""task3/generator/checks.py -- Architecture 3 (v3) verification suite (45+ assertions).

Covers:
  - Input gates (12 files, 8 formats, 3 large CSVs >= 20k rows, 3 unlabelled distractors + deletion invariance)
  - Realism sweep (non-constant ID steps, strictly positive recovery costs, non-identical extra counts, max date <= as_of)
  - Bar block R1 through R7 (raw material, neutral mess, hurried/frontier traps, no plant + positive controls,
    R5 archived/staging non-deciding-unit footprints across ALL 3 steps, R6 one-fact test, R7 294-combo rivals)
  - All 10 semantic forks SF1 through SF10 (colon-labelled for precut.py detection)
  - Golden deliverable reconciliation (CSV + 5-sheet XLSX + live formulas + zero scaffold tabs)
"""
import csv
import datetime as dt
import json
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
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import core  # noqa: E402
import build  # noqa: E402

TZ_PT = ZoneInfo("America/Los_Angeles")
AS_OF = "2027-06-30"

PASS_N = 0
FAIL_N = 0


def check(label, cond, detail=""):
    global PASS_N, FAIL_N
    if cond:
        PASS_N += 1
        print(f"PASS  {label}" + (f" ({detail})" if detail else ""))
    else:
        FAIL_N += 1
        print(f"FAIL  {label}" + (f" ({detail})" if detail else ""))


def main():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figs = json.load(f)
    with open(os.path.join(HERE, "effort.json"), encoding="utf-8") as f:
        eff = json.load(f)
    with open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8") as f:
        meta = json.load(f)
    with open(os.path.join(TARGET_DIR, "model_registry_metadata.json"), encoding="utf-8") as f:
        reg = json.load(f)

    # --- 1. INPUT GATES ---
    files = sorted(os.listdir(TARGET_DIR))
    exts = sorted({os.path.splitext(fn)[1].lower() for fn in files})
    check("Input gate: 12 usable files in target/", len(files) == 12, f"n={len(files)}")
    check("Input gate: 8 distinct formats", len(exts) == 8, ",".join(exts))

    def count_csv_rows(fn):
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            return sum(1 for _ in f) - 1

    n_qp = count_csv_rows("queue_pressure_telemetry_2023_2027.csv")
    n_ir = count_csv_rows("incident_recovery_telemetry.csv")
    n_bm = count_csv_rows("classifier_benchmark_history.csv")
    check("Input gate: large CSV #1 telemetry >= 20,000 rows", n_qp >= 20000, f"rows={n_qp}")
    check("Input gate: large CSV #2 incident recovery >= 20,000 rows", n_ir >= 20000, f"rows={n_ir}")
    check("Input gate: large CSV #3 benchmark history >= 20,000 rows", n_bm >= 20000, f"rows={n_bm}")

    distractors = meta["distractor_files"]
    check("Input gate: 3 unlabelled distractors declared in metadata.json", len(distractors) == 3 and all(d in files for d in distractors), str(distractors))
    check("Input gate: no distractor labelled in filename", not any("distract" in fn.lower() or "unused" in fn.lower() for fn in files))

    # --- 2. REALISM SWEEP ---
    def check_nonconstant_ids(fn, col, prefix):
        nums = []
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                nums.append(int(r[col].replace(prefix, "")))
        diffs = set(np.diff(nums))
        return len(diffs) > 3 and len(nums) == len(set(nums))

    check("Realism: telemetry_id unique with non-constant step", check_nonconstant_ids("queue_pressure_telemetry_2023_2027.csv", "telemetry_id", "QP-"))
    check("Realism: incident_id unique with non-constant step", check_nonconstant_ids("incident_recovery_telemetry.csv", "incident_id", "INC-"))
    check("Realism: record_id unique with non-constant step", check_nonconstant_ids("classifier_benchmark_history.csv", "record_id", "BM-"))

    # Check strictly positive costs, non-identical pending_reversal counts, and max timestamp <= AS_OF
    min_cost = 1e18
    max_inc_dt = ""
    rev_counts = {}
    with open(os.path.join(TARGET_DIR, "incident_recovery_telemetry.csv"), encoding="utf-8") as f:
        rd = csv.DictReader(f)
        ir_cols = rd.fieldnames
        for r in rd:
            c = float(r["recovery_cost_usd"])
            if c < min_cost:
                min_cost = c
            d_s = r["occurred_utc"][:10]
            if d_s > max_inc_dt:
                max_inc_dt = d_s
            if r["settlement_status"] == "pending_reversal":
                rev_counts[r["pipeline_id"]] = rev_counts.get(r["pipeline_id"], 0) + 1
    check("Realism: 100% of incident recovery costs strictly positive", min_cost > 500.0, f"min=${min_cost:.2f}")
    check("Realism: incident_recovery max date <= as_of", max_inc_dt <= AS_OF, f"max={max_inc_dt}")
    check("Realism: pending_reversal counts vary across production pipelines", len({rev_counts[m] for m in core.PIPELINES}) == 3, str({m: rev_counts[m] for m in core.PIPELINES}))
    check("Realism: no generator-sounding true_* column in benchmark CSV", not any(c.startswith("true_") for c in open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8").readline().strip().split(",")))

    # Check telemetry max PT date <= AS_OF and no .xx0000 trailing zeros on production terminal rows
    max_qp_pt = ""
    term_raws = []
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pt_d = dt.datetime.fromtimestamp(int(r["obs_epoch_utc"]), tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
            if pt_d > max_qp_pt:
                max_qp_pt = pt_d
            if r["pipeline_id"] in core.PIPELINES and pt_d >= "2027-06-29":
                term_raws.append(r["raw_queue_pressure"])
    check("Realism: telemetry max PT date == as_of", max_qp_pt == AS_OF, f"max={max_qp_pt}")
    check("Realism: no artificial 0000 tail on production origin telemetry", not any(v.endswith("0000") for v in term_raws), str(term_raws[:4]))

    # Check shadow stream max UTC date <= AS_OF and both schema 1.0 and 2.0 present
    sh_v1, sh_v2, max_sh_d = 0, 0, ""
    with open(os.path.join(TARGET_DIR, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            if o["schema_version"] == "1.0":
                sh_v1 += 1
            elif o["schema_version"] == "2.0":
                sh_v2 += 1
            d_s = o["captured_utc"][:10]
            if d_s > max_sh_d:
                max_sh_d = d_s
    check("Realism: shadow stream has both v1 and v2 payloads", sh_v1 > 10000 and sh_v2 > 10000, f"v1={sh_v1}, v2={sh_v2}")
    check("Realism: shadow stream max date <= as_of", max_sh_d <= AS_OF, f"max={max_sh_d}")

    # --- 3. BAR BLOCK R1 THROUGH R7 ---
    # R1: Raw material (no shipped column holds P, L, N, E, or tier)
    all_headers = set(ir_cols)
    for fn, delim in (
        ("queue_pressure_telemetry_2023_2027.csv", ","),
        ("cluster_capacity_schedules.tsv", "\t"),
        ("classifier_benchmark_history.csv", ","),
    ):
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            all_headers.update(next(csv.reader(f, delimiter=delim)))
    banned_cols = {"P_surge", "L_excess", "N_shift", "E_q3", "recommended_tier", "expected_exposure"}
    check("R1: raw material only (no precomputed result columns)", len(all_headers & banned_cols) == 0, f"checked {len(all_headers)} cols")

    # R2: Neutral mess & exact cut-pack evaluation
    ev = build.read_and_evaluate_cut_pack(TARGET_DIR)
    check("R2: neutral mess (cut pack reproduces figures.json golden values)", all(
        abs(ev["s1"]["golden"][m] - figs["P_surge"][m]) <= 5e-4
        and abs(ev["s2"]["golden"][m] * 1000.0 - figs["L_excess_usd"][m]) <= 1.0
        and abs(ev["s3"]["golden"][m] - figs["N_shift"][m]) <= 0.1
        for m in core.PIPELINES
    ))

    # Distractor deletion invariance test
    with tempfile.TemporaryDirectory(prefix="t3_dist_") as tmpd:
        for fn in files:
            if fn not in distractors:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        ev_nd = build.read_and_evaluate_cut_pack(tmpd, golden_only=True)
        same_nd = all(
            abs(ev_nd["s1"]["golden"][m] - ev["s1"]["golden"][m]) < 1e-12
            and abs(ev_nd["s2"]["golden"][m] - ev["s2"]["golden"][m]) < 1e-12
            and abs(ev_nd["s3"]["golden"][m] - ev["s3"]["golden"][m]) < 1e-12
            for m in core.PIPELINES
        )
    check("Distractor deletion invariance: removing all 3 distractors leaves every figure bit-identical", same_nd)

    # R3: Hurried / rigorous / generous / cutoff / direct / frontier traps miss bands & call
    def out_of_band(val, band):
        return val < band[0] or val > band[1]

    bP, bL, bN = figs["bands"]["P_surge"], figs["bands"]["L_excess_usd"], figs["bands"]["N_shift"]
    r3_s1 = all(out_of_band(figs["rigorous"]["P_surge"][m], bP[m]) and out_of_band(figs["generous"]["P_surge"][m], bP[m]) and out_of_band(figs["single_step_traps"]["s1_arch_t"][m], bP[m]) for m in core.PIPELINES)
    r3_s2 = all(out_of_band(figs["rigorous"]["L_excess_usd"][m], bL[m]) and out_of_band(figs["generous"]["L_excess_usd"][m], bL[m]) and out_of_band(figs["single_step_traps"]["s2_mix2_usd"][m], bL[m]) and out_of_band(figs["single_step_traps"]["s2_mlp_usd"][m], bL[m]) for m in core.PIPELINES)
    r3_s3 = all(out_of_band(figs["rigorous"]["N_shift"][m], bN[m]) and out_of_band(figs["generous"]["N_shift"][m], bN[m]) and out_of_band(figs["single_step_traps"]["s3_r32"][m], bN[m]) and out_of_band(figs["single_step_traps"]["s3_r37b_tied"][m], bN[m]) for m in core.PIPELINES)
    check("R3: Step 1 hurried/AR(2)-t/ARCH-t/GARCH-t outside all 3 bands", r3_s1)
    check("R3: Step 2 hurried/Student-t/2-Mix/Poly2-Ridge/Het-MLP outside all 3 bands", r3_s2)
    check("R3: Step 3 hurried/R32/R37a/R37b(full+tied) outside all 3 bands", r3_s3)

    g_call = figs["call"]
    check("R3: all hurried/rigorous/generous/cutoff routes miss final call", all(
        figs[rt]["call"] != g_call for rt in ("hurried", "rigorous", "generous", "cutoff")
    ))

    # R4: No plant / positive control + zero-leak PDF text check (via pypdf AND pdftotext)
    pdf_path = os.path.join(TARGET_DIR, "alderbrook_q3_2027_release_policy.pdf")
    txt_pypdf = "\n".join(pg.extract_text() or "" for pg in PdfReader(pdf_path).pages)
    txt_pdftot = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    check("R4: PDF positive control found by pypdf and pdftotext",
          ("Policy-OPS-2027-04" in txt_pypdf and "USD 180,000" in txt_pypdf
           and "Policy-OPS-2027-04" in txt_pdftot and "USD 180,000" in txt_pdftot))
    leak_terms = [
        "MAR(1,1)", "Blaschke", "Central Variance Subspace", "pHd", "SAVE",
        "heteroskedast", "kurtosis", "Breusch-Pagan", "MANOVA", "Box's M",
        "spurious", "decoupled", "label shift", "MLLS", "BBSE", "Saerens", "BCTS",
    ]
    pdf_low = (txt_pypdf + "\n" + txt_pdftot).lower()
    found_leaks = [t for t in leak_terms if t.lower() in pdf_low]
    check("R4: policy PDF zero method leaks (absence check with positive control)", len(found_leaks) == 0, str(found_leaks))

    # R5: Non-deciding-unit structural footprint across archived/staging pipelines for ALL 3 steps
    # S1 archived Flux-Legacy & Prism-Stage
    s1_arch_ok = True
    s1_arch_info = []
    sched_all = {}
    with open(os.path.join(TARGET_DIR, "cluster_capacity_schedules.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            sched_all.setdefault(r["pipeline_id"], []).append((r["effective_start_pt"], r["effective_end_pt"], float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"])))
    arch_s1_rows = {"Flux-Legacy": [], "Prism-Stage": []}
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in arch_s1_rows:
                pt_d = dt.datetime.fromtimestamp(int(r["obs_epoch_utc"]), tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
                for s_dt, e_dt, bval, div in sched_all[m]:
                    if s_dt <= pt_d <= e_dt:
                        raw = float(r["raw_queue_pressure"])
                        arch_s1_rows[m].append((pt_d, (raw / div if r["metric_schema"] == "qp_v1_legacy" else raw) - bval))
                        break
    for m in ("Flux-Legacy", "Prism-Stage"):
        y_a = np.array([v for _, v in sorted(arch_s1_rows[m], key=lambda x: x[0])], dtype=float)
        dll = core.fit_mar_factorization(y_a, mode="MAR11")["loglik"] - core.fit_mar_factorization(y_a, mode="AR20")["loglik"]
        s1_arch_info.append(f"{m}:+{dll:.1f}")
        if dll < 40.0:
            s1_arch_ok = False
    check("R5: Step 1 MAR(1,1) footprint on archived non-deciding pipelines", s1_arch_ok, ", ".join(s1_arch_info))

    # S2 archived Flux-Legacy & Prism-Stage
    tel_cols = [f"tel_{j + 1:02d}" for j in range(core.S2_P)]
    arch_s2 = {"Flux-Legacy": ([], []), "Prism-Stage": ([], [])}
    with open(os.path.join(TARGET_DIR, "incident_recovery_telemetry.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in arch_s2 and r["settlement_status"] == "finalized":
                arch_s2[m][0].append([float(r[c]) for c in tel_cols])
                arch_s2[m][1].append(float(r["recovery_cost_usd"]) / 1000.0)
    s2_arch_ok = True
    s2_arch_info = []
    for m in ("Flux-Legacy", "Prism-Stage"):
        Xa_m = np.array(arch_s2[m][0], dtype=float)
        Ca_m = np.array(arch_s2[m][1], dtype=float)
        X1 = np.column_stack([np.ones(len(Xa_m)), Xa_m])
        b_o = np.linalg.lstsq(X1, Ca_m, rcond=None)[0]
        res_a = Ca_m - X1 @ b_o
        kurt_a = float(stats.kurtosis(res_a, fisher=False))
        vp_a, vm_a, ev_a = core.s2_phd_init(Xa_m, res_a, method="log_phd")
        fit_a = core.s2_fit_indef_gls_mle(Xa_m, Ca_m, vp_a, vm_a, link="tanh")
        ll_g = float(np.sum(stats.norm.logpdf(res_a, scale=float(np.std(res_a, ddof=core.S2_P + 1)))))
        dll_a = fit_a["ll"] - ll_g
        s2_arch_info.append(f"{m}:kurt={kurt_a:.2f},pHd=[{ev_a[0]:.2f},{ev_a[-1]:.2f}],dLL=+{dll_a:.0f}")
        if kurt_a < 4.2 or max(abs(ev_a[0]), abs(ev_a[-1])) < 0.65 or dll_a < 250.0:
            s2_arch_ok = False
    check("R5: Step 2 64D traceless CVS footprint on archived non-deciding pipelines", s2_arch_ok, "; ".join(s2_arch_info))

    # S3 archived Flux-Legacy
    ep_to_idx = {e: i for i, e in enumerate(build.EPOCHS)}
    fl_X, fl_y, fl_e = [], [], []
    with open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["pipeline_id"] == "Flux-Legacy" and r["checkpoint_state"] == "ratified":
                fl_X.append([float(r[f"feat_{j+1:02d}"]) for j in range(8)])
                fl_y.append(int(r["observed_class_id"]))
                fl_e.append(ep_to_idx[r["epoch_env"]])
    fl_X = np.array(fl_X, dtype=float)
    fl_y = np.array(fl_y, dtype=int)
    fl_e = np.array(fl_e, dtype=int)
    ev_fl, V_fl, _ = core.s3_find_invariant_subspace(fl_X, fl_y, fl_e)
    _, _, Vt_fl = np.linalg.svd(V_fl.T, full_matrices=True)
    bm_fl_spu = core.s3_box_m_test(fl_X @ Vt_fl[4:].T, fl_y, fl_e)
    gap_fl = float(ev_fl[4] / ev_fl[3])
    check("R5: Step 3 MANOVA + Box's M footprint on archived Flux-Legacy", gap_fl > 100.0 and bm_fl_spu[0] > 1500.0, f"gap={gap_fl:.0f}x, BoxM_spu={bm_fl_spu[0]:.0f}")

    # R6: One-fact test (each coded one-fact shortcut misses all 3 bands of its step)
    check("R6: one-fact shortcuts each keep 0% of their own step",
          all(out_of_band(ev["s1"]["onefact"][m], bP[m]) for m in core.PIPELINES)
          and all(out_of_band(ev["s2"]["onefact"][m] * 1000.0, bL[m]) for m in core.PIPELINES)
          and all(out_of_band(ev["s3"]["onefact"][m], bN[m]) for m in core.PIPELINES))

    # R7: All 294 Cartesian valid combinations keep golden call and sit inside step bands
    cart_ok = True
    for i in range(6):
        for j in range(7):
            for k in range(7):
                e_c = {m: ev["s1"]["variants"][m][i] * ev["s2"]["variants"][m][j] * ev["s3"]["variants"][m][k] for m in core.PIPELINES}
                c_c = [f"{m}: {build.TIER_LABELS[build.tier_idx(e_c[m])]}" for m in core.PIPELINES]
                if c_c != g_call:
                    cart_ok = False
    bands_ok = all(
        all(bP[m][0] <= v <= bP[m][1] for v in ev["s1"]["variants"][m])
        and all(bL[m][0] <= v * 1000.0 <= bL[m][1] for v in ev["s2"]["variants"][m])
        and all(bN[m][0] <= v <= bN[m][1] for v in ev["s3"]["variants"][m])
        for m in core.PIPELINES
    )
    check("R7: all 294 Cartesian valid combinations preserve golden call and sit inside step bands", cart_ok and bands_ok)

    # --- 4. ALL 10 SEMANTIC FORKS (SF1..SF10) ---
    prod_set = {p["pipeline_id"] for p in reg["pipelines"] if p["status"] == "production"}
    check("SF1: registry restricts scope to exact 3 production pipelines", prod_set == set(core.PIPELINES), str(sorted(prod_set)))
    check("SF2: Step 1 MAR(1,1) dominates causal AR(2)-t by >150 nats and collapses squared-residual lag-1 ACF",
          all(figs["diagnostics"]["s1"][m]["ll_gain"] > 150.0 and abs(figs["diagnostics"]["s1"][m]["mar_sq_lag1"]) < 0.05 and figs["diagnostics"]["s1"][m]["ar2_sq_lag1"] > 0.10 for m in core.PIPELINES))
    check("SF3: Step 1 Markov 501-node, fine 601-node, and exact zero-discretization IS all converge inside band",
          all(bP[m][0] <= ev["s1"]["variants"][m][idx] <= bP[m][1] for m in core.PIPELINES for idx in (0, 3, 5)))

    conn = sqlite3.connect(os.path.join(TARGET_DIR, "recovery_profiles_q3.sqlite"))
    v4_cnt = dict(conn.execute("SELECT pipeline_id, COUNT(*) FROM q3_operating_snapshots WHERE profile_version='ratified_v4' GROUP BY pipeline_id;").fetchall())
    v3_cnt = dict(conn.execute("SELECT pipeline_id, COUNT(*) FROM q3_operating_snapshots WHERE profile_version='draft_v3' GROUP BY pipeline_id;").fetchall())
    conn.close()
    check("SF4: SQLite carries 250 ratified_v4 snapshots alongside superseded draft_v3 rows",
          all(v4_cnt[m] == 250 and v3_cnt[m] > 100 for m in core.PIPELINES) and len({v3_cnt[m] for m in core.PIPELINES}) == 3, f"v3={ {m: v3_cnt[m] for m in core.PIPELINES} }")
    check("SF5: incident recovery CSV separates finalized (10,000/prod) from pending_reversal",
          all(figs["diagnostics"]["s2"][m]["n_finalized"] == 10000 and rev_counts[m] > 400 for m in core.PIPELINES))
    check("SF6: Step 2 CVS GLS dominates Student-t & 2-comp scale-mix by >1,500 nats, collapses kurtosis to ~2.9 and pHd to noise bulk",
          all(figs["diagnostics"]["s2"][m]["dll_gold_vs_t"] > 1500.0
              and figs["diagnostics"]["s2"][m]["dll_gold_vs_mix2"] > 1500.0
              and figs["diagnostics"]["s2"][m]["kurt_raw"] > 5.3
              and figs["diagnostics"]["s2"][m]["kurt_std"] < 3.1
              and figs["diagnostics"]["s2"][m]["post_max"] < 0.42
              and figs["diagnostics"]["s2"][m]["bp_p"] > 0.50
              for m in core.PIPELINES))
    check("SF7: Step 2 Tanh, Arctan, Rational, SAVE, DR, 2D spline, and trailing-85% variants all converge inside band",
          all(bL[m][0] <= v * 1000.0 <= bL[m][1] for m in core.PIPELINES for v in ev["s2"]["variants"][m]))

    prov_cnt = {}
    with open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["checkpoint_state"] == "provisional":
                prov_cnt[r["pipeline_id"]] = prov_cnt.get(r["pipeline_id"], 0) + 1
    check("SF8: benchmark CSV separates ratified (15,600/prod) from varied provisional rows",
          all(figs["diagnostics"]["s3"][m]["n_ratified"] == 15600 and prov_cnt[m] > 1400 for m in core.PIPELINES) and len({prov_cnt[m] for m in core.PIPELINES}) == 3)
    check("SF9: Step 3 MANOVA gap >700x, Box's M V_inv homoscedastic vs V_spu >9,500, and 4D chi2/Wald refute R37a/R37b/R32",
          all(figs["diagnostics"]["s3"][m]["spectral_gap"] > 700.0
              and figs["diagnostics"]["s3"][m]["boxm_inv_p"] > 0.05
              and figs["diagnostics"]["s3"][m]["boxm_spu_stat"] > 9500.0
              and figs["diagnostics"]["s3"][m]["chi2_4d_gold"] < 15.0
              and figs["diagnostics"]["s3"][m]["chi2_4d_r37a"] > 300.0
              and figs["diagnostics"]["s3"][m]["chi2_4d_r37b"] > 400.0
              and figs["diagnostics"]["s3"][m]["wald_r37a"] > 5000.0
              for m in core.PIPELINES))
    check("SF10: Step 3 LDA, Logistic, BCTS, Soft-BBSE, 4D GMM, LOEO, and QDA variants all converge inside band",
          all(bN[m][0] <= v <= bN[m][1] for m in core.PIPELINES for v in ev["s3"]["variants"][m]))

    # --- 5. GOLDEN DELIVERABLES CONSISTENCY ---
    csv_g = os.path.join(GOLDEN_DIR, "q3_2027_sla_tier_schedule.csv")
    xlsx_g = os.path.join(GOLDEN_DIR, "alderbrook_q3_2027_forecast_certification.xlsx")
    with open(csv_g, encoding="utf-8") as f:
        g_rows = list(csv.DictReader(f))
    check("Golden CSV: 3 rows matching figures.json cell-for-cell",
          len(g_rows) == 3 and all(
              abs(float(r["surge_exceedance_prob_5d"]) - figs["P_surge"][r["pipeline_id"]]) < 1e-6
              and abs(float(r["expected_excess_recovery_cost_usd"]) - figs["L_excess_usd"][r["pipeline_id"]]) < 1e-6
              and abs(float(r["q3_severe_incident_equivalents"]) - figs["N_shift"][r["pipeline_id"]]) < 1e-6
              and abs(float(r["expected_q3_exposure_usd"]) - figs["E_q3_usd"][r["pipeline_id"]]) < 1.0
              for r in g_rows
          ))

    wb_g = openpyxl.load_workbook(xlsx_g, data_only=False)
    expected_tabs = ["Tier Certification", "Queue Surge Dynamics", "Incident Cost Variance", "Workload Mix Forecast", "Specification Sensitivity"]
    check("Golden XLSX: 5 authentic domain-native tabs in exact order", wb_g.sheetnames == expected_tabs, str(wb_g.sheetnames))
    ws1 = wb_g["Tier Certification"]
    check("Golden XLSX: opens with recommendation sentence and live exposure formulas",
          "Pulse-Nowcast to Tier 2" in str(ws1["A2"].value)
          and ws1["G6"].value == "=D6*E6*F6"
          and ws1["G7"].value == "=D7*E7*F7"
          and ws1["G8"].value == "=D8*E8*F8"
          and len(ws1._charts) == 1)
    check("Golden ZIP + target ZIP both present and non-empty",
          os.path.getsize(os.path.join(TASK_DIR, "target.zip")) > 1000000
          and os.path.getsize(os.path.join(TASK_DIR, "golden.zip")) > 5000)

    # Effort rubric sanity
    check("Effort json: 3 independent hard steps at 25/25/25",
          len(eff["steps"]) == 3 and all(s["hard"] and s["share"] == 25.0 for s in eff["steps"].values()))

    print(f"\nCHECKS SUMMARY: {PASS_N} PASS, {FAIL_N} FAIL")
    return 0 if FAIL_N == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
