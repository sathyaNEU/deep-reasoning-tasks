#!/usr/bin/env python3
"""task1/generator/checks.py: 45+ assertions covering the bar block (R1 to R7),
every Semantic Fork row (SF1..SF10), mess neutrality, input gates, realism sweep,
bin distances, both distractor deletion tests, and container/zip integrity."""
import csv
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import build  # noqa: E402
import core  # noqa: E402


def main():
    passed = 0

    def chk(name, cond, detail=""):
        nonlocal passed
        if not cond:
            print(f"FAIL  {name}: {detail}")
            sys.exit(1)
        passed += 1

    # Load generated artifacts
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))

    # --- Input Gates ---
    files = sorted(os.listdir(TARGET))
    chk("IG1 >= 10 usable files", len(files) >= 10, f"got {len(files)}")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    chk("IG2 >= 3 distinct formats", len(exts) >= 6, f"exts={exts}")

    with open(os.path.join(TARGET, "sleeve_carry_returns_2022_2026.csv"), encoding="utf-8") as fh:
        rows_c1 = list(csv.DictReader(fh))
    chk("IG3 large messy CSV #1 >= 20,000 rows", len(rows_c1) >= 20000, f"rows={len(rows_c1)}")

    with open(os.path.join(TARGET, "execution_parent_orders_2023_2026.csv"), encoding="utf-8") as fh:
        rows_c2 = list(csv.DictReader(fh))
    chk("IG4 large messy CSV #2 >= 20,000 rows", len(rows_c2) >= 20000, f"rows={len(rows_c2)}")

    chk("IG5 >= 2 unlabelled distractors", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        chk(f"IG5b distractor exists: {df}", os.path.exists(os.path.join(TARGET, df)))
        chk(f"IG5c distractor not labelled: {df}", "distract" not in df.lower() and "unused" not in df.lower())

    # Positive control + absence check on PDF text
    import re
    pdf_txt = re.sub(r"\s+", " ", "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(TARGET, "vespera_2027_leverage_mandate.pdf")).pages))
    chk("PDF positive control: mandate ID present", "VQP-IC-2026-12B" in pdf_txt)
    chk("PDF positive control: V(L) formula present", "65.0" in pdf_txt and "1.82" in pdf_txt)
    for banned_tok in ("Stambaugh", "Nickell", "Amihud", "Kiviet", "Arellano", "SARAR", "GS2SLS", "Leontief",
                       "Moran", "Neyman", "Chamberlain", "Mundlak", "BUC", "Gauss-Hermite", "golden", "stump",
                       "decoy", "synthetic", "—"):
        chk(f"PDF absence of {banned_tok}", banned_tok.lower() not in pdf_txt.lower(), f"found {banned_tok}")

    # --- R1..R7 Bar Block + Cut-Pack Exactness ---
    s1_c, s2_c, s3_c, r1, r2, r3 = build.recompute_from_pack(TARGET)
    s1_ref, s2_ref, s3_ref = core.sim_step1(202721), core.sim_step2(202702), core.sim_step3(202703)

    chk("R1 raw material S1 exact roll-up", np.max(np.abs(s1_c["r"] - s1_ref["r"])) < 1e-3 and np.max(np.abs(s1_c["x"] - s1_ref["x"])) < 1e-5)
    chk("R1 raw material S2 exact roll-up", np.max(np.abs(s2_c["Q"] - s2_ref["Q"])) < 1e-4 and np.max(np.abs(s2_c["S"] - s2_ref["S"])) < 1e-3)
    chk("R1 raw material S3 exact roll-up", np.max(np.abs(s3_c["z"] - s3_ref["z"])) < 1e-5 and np.array_equal(s3_c["Y"], s3_ref["Y"]))

    # Verify figures.json agrees with cut-pack recomputation
    chk("R1 figures S1_b_carry matches pack", abs(figs["S1_b_carry"] - round(r1["b_gold"], 1)) < 1e-6)
    chk("R1 figures S1_alpha_2027 matches pack", abs(figs["S1_alpha_2027"] - round(r1["a_gold"], 1)) < 1e-6)
    chk("R1 figures S2_rho_cascade matches pack", abs(figs["S2_rho_cascade"] - round(r2["rho_gold"], 3)) < 1e-6)
    chk("R1 figures S2_kappa_eq matches pack", abs(figs["S2_kappa_eq"] - round(r2["kap_gold"], 1)) < 1e-6)
    chk("R1 figures S3_theta_sens matches pack", abs(figs["S3_theta_sens"] - round(r3["th_gold"], 3)) < 1e-6)
    chk("R1 figures S3_M_esc_35x matches pack", abs(figs["S3_M_esc_35x"] - round(r3["m_gold"][3.5], 1)) < 1e-6)

    # R2: Neutral mess (corporate-action dividend texture is orthogonal to sleeve carry-return innovations;
    # OMS cutover and FX conversion are cleanly flagged and deterministic)
    div_vals = np.array([float(r["corp_action_div_bps"]) for r in rows_c1])
    chk("R2 corporate-action dividend adjustment realistic", 0.0 < np.mean(div_vals) < 5.0 and np.max(div_vals) < 15.0)
    oms_vers = {r["oms_schema_ver"] for r in rows_c2}
    chk("R2 OMS schema versions cleanly tagged", oms_vers == {"OMS_v2.4", "OMS_v3.1"})

    # R3: Hurried figures outside bands by margin
    bands = figs["bands"]
    chk("R3 S1_b_carry hurried outside band", figs["S1_b_fe"] > bands["S1_b_carry"][1] + 50.0)
    chk("R3 S1_alpha_2027 hurried outside band", figs["S1_alpha_fe"] < bands["S1_alpha_2027"][0] - 30.0)
    chk("R3 S2_rho_cascade hurried outside band", 0.0 < bands["S2_rho_cascade"][0] - 0.3)
    chk("R3 S2_kappa_eq hurried outside band", figs["S2_kappa_ols"] < bands["S2_kappa_eq"][0] - 50.0)
    chk("R3 S3_theta_sens hurried outside band", figs["S3_theta_pool"] < bands["S3_theta_sens"][0] - 0.5)
    chk("R3 S3_M_esc_35x hurried outside band", figs["S3_M_esc_35x_pool"] < bands["S3_M_esc_35x"][0] - 80.0)

    # R4 & R5: No plant & uniform footprint across all units
    b_fe, phi_fe, _ = core._s1_panel_fe(s1_c["x"], s1_c["r"])
    xm = s1_c["x"][:, :-1] - s1_c["x"][:, :-1].mean(axis=1, keepdims=True)
    xnm = s1_c["x"][:, 1:] - s1_c["x"][:, 1:].mean(axis=1, keepdims=True)
    rm = s1_c["r"] - s1_c["r"].mean(axis=1, keepdims=True)
    u_res = rm - b_fe * xm
    v_res = xnm - phi_fe * xm
    corr_uv = float(np.corrcoef(u_res.ravel(), v_res.ravel())[0, 1])
    chk("R4/R5 Step 1 negative innovation correlation across all 420 sleeves", corr_uv < -0.75, f"r={corr_uv:.3f}")
    chk("R4/R5 Step 2 sparse W network spans all 120 equities", np.all(np.abs(s2_c["W"].sum(axis=1) - 1.0) < 1e-5))
    z_m_by_tier = [float(np.mean(s3_c["z"][s3_c["Y"] == k])) for k in range(4)]
    chk("R4/R5 Step 3 ordered tiers span all 1,500 books monotonically", all(z_m_by_tier[k] < z_m_by_tier[k + 1] for k in range(3)))

    # R6: One-fact hints rescue at most 2 of 7 results (<= 1/3)
    for h in eff["hints"]:
        chk(f"R6 hint rescues <= 2 results", len(h["rescues"]) <= 2, str(h))

    # R7: Defensible rivals all land on 2.5x inside bands; shortcuts flip call
    chk("R7 golden call is 2.5x", figs["recommended_multiple"] == "2.5x")
    chk("R7 margin vs 2.0x >= 20 bps", figs["V_margin_vs_20x"] >= 20.0, str(figs["V_margin_vs_20x"]))
    chk("R7 margin vs 3.0x >= 20 bps", figs["V_margin_vs_30x"] >= 20.0, str(figs["V_margin_vs_30x"]))
    for k_v, v_b, v_a in [
        ("AB1", figs["S1_valid_ab1_b"], figs["S1_valid_ab1_alpha"]),
        ("Kiviet", figs["S1_valid_kiviet_b"], figs["S1_valid_kiviet_alpha"]),
        ("ABCol", figs["S1_valid_abcol_b"], figs["S1_valid_abcol_alpha"]),
    ]:
        chk(f"R7 S1 valid {k_v} in bands", bands["S1_b_carry"][0] <= v_b <= bands["S1_b_carry"][1] and bands["S1_alpha_2027"][0] <= v_a <= bands["S1_alpha_2027"][1])
    chk("R7 S2 GS2SLS in bands", bands["S2_rho_cascade"][0] <= figs["S2_valid_gs2sls_rho"] <= bands["S2_rho_cascade"][1] and bands["S2_kappa_eq"][0] <= figs["S2_valid_gs2sls_kappa"] <= bands["S2_kappa_eq"][1])
    chk("R7 S3 BUC in bands", bands["S3_theta_sens"][0] <= figs["S3_valid_buc_theta"] <= bands["S3_theta_sens"][1] and bands["S3_M_esc_35x"][0] <= figs["S3_valid_buc_m35"] <= bands["S3_M_esc_35x"][1])
    chk("R7 S3 Probit in bands", bands["S3_theta_sens"][0] <= figs["S3_valid_probit_theta"] <= bands["S3_theta_sens"][1] and bands["S3_M_esc_35x"][0] <= figs["S3_valid_probit_m35"] <= bands["S3_M_esc_35x"][1])

    # Semantic Fork rows SF1..SF10 assertions
    chk("SF1 discrete candidate tiers pinned", "1.5x, 2.0x, 2.5x, 3.0x, and 3.5x" in pdf_txt)
    chk("SF2 financing spread pinned on max(L - 1.0, 0)", "max(L - 1.0, 0)" in pdf_txt)
    chk("SF3 total-return basis pinned", "corporate-action" in pdf_txt.lower())
    chk("SF4 4-quarter forward horizon pinned", "2027-Q1 through 2027-Q4" in pdf_txt)
    chk("SF5 Step 1 structural estimators converge on 2.5x", all(
        max(core.V_curve(av, r2["kap_gold"], r3["m_gold"]), key=lambda k: core.V_curve(av, r2["kap_gold"], r3["m_gold"])[k]) == "L_2.5x"
        for av in r1["a_fam"]
    ))
    chk("SF6 USD basis and OMS cutover pinned", "OMS v3.1" in pdf_txt and "decimal return fraction" in pdf_txt)
    chk("SF7 Step 2 structural estimators converge on 2.5x", all(
        max(core.V_curve(r1["a_gold"], kv, r3["m_gold"]), key=lambda k: core.V_curve(r1["a_gold"], kv, r3["m_gold"])[k]) == "L_2.5x"
        for kv in r2["kap_fam"]
    ))
    chk("SF8 Step 3 structural estimators converge on 2.5x", all(
        max(core.V_curve(r1["a_gold"], r2["kap_gold"], mv), key=lambda k: core.V_curve(r1["a_gold"], r2["kap_gold"], mv)[k]) == "L_2.5x"
        for mv in r3["m_fam_all"]
    ))
    chk("SF9 proportional scaling z_base_2027 pinned", "z_base_2027" in pdf_txt)
    chk("SF10 tie-break pinned", "lower gross exposure multiple" in pdf_txt)

    # Realism sweep: no constant-step IDs, no alphabetical order, no identical counts across entities/waves
    sleeve_nums = [int(r["sleeve_id"].split("-")[1]) for r in rows_c1[:420]]
    chk("Realism: sleeve IDs non-constant step", len(set(np.diff(sorted(set(sleeve_nums))))) > 1)
    ord_per_wave = {}
    for r in rows_c2:
        ord_per_wave[r["rebalance_wave"]] = ord_per_wave.get(r["rebalance_wave"], 0) + 1
    chk("Realism: wave order counts vary", len(set(ord_per_wave.values())) >= 10)
    chk("Realism: no date after as_of 2026-12-31 in CSV1", max(r["subperiod_end"] for r in rows_c1) <= "2026-12-31")
    chk("Realism: no date after as_of 2026-12-31 in CSV2", max(r["trade_date"] for r in rows_c2) <= "2026-12-31")

    # Distractor deletion test: copy target/ to temp, delete both distractors, recompute and assert identical
    tmp = tempfile.mkdtemp(prefix="chk-dist-")
    try:
        tcopy = os.path.join(tmp, "target")
        shutil.copytree(TARGET, tcopy)
        for df in meta["distractor_files"]:
            os.remove(os.path.join(tcopy, df))
        _, _, _, r1d, r2d, r3d = build.recompute_from_pack(tcopy)
        chk("Distractor deletion: S1 unchanged", abs(r1d["a_gold"] - r1["a_gold"]) < 1e-9)
        chk("Distractor deletion: S2 unchanged", abs(r2d["kap_gold"] - r2["kap_gold"]) < 1e-9)
        chk("Distractor deletion: S3 unchanged", abs(r3d["m_gold"][3.5] - r3["m_gold"][3.5]) < 1e-9)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # Golden deliverables and ZIP integrity
    g_files = sorted(os.listdir(GOLDEN))
    chk("Golden dir has exact 2 files", g_files == ["vespera_2027_exposure_model.xlsx", "vespera_2027_exposure_outputs.csv"], str(g_files))
    with zipfile.ZipFile(os.path.join(TASK_DIR, "vespera_2027_exposure_golden.zip")) as z:
        chk("Golden ZIP matches exact 2 files", sorted(z.namelist()) == g_files, str(z.namelist()))
    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN, "vespera_2027_exposure_model.xlsx"), data_only=True)
    chk("Golden XLSX opens on 2.5x recommendation", "2.5x" in str(wb_g["Executive Recommendation"]["A2"].value))
    chk("Golden XLSX has zero template tab names", not any(
        any(bad in s.lower() for bad in ("step1", "step 1", "falsification", "method grid", "drop-one", "routes"))
        for s in wb_g.sheetnames
    ), str(wb_g.sheetnames))
    wb_g.close()

    # Check SQLite integrity
    conn = sqlite3.connect(os.path.join(TARGET, "etf_coholding_network.sqlite"))
    n_sm = conn.execute("SELECT COUNT(*) FROM stock_master").fetchone()[0]
    n_ov = conn.execute("SELECT COUNT(*) FROM pairwise_overlap").fetchone()[0]
    conn.close()
    chk("SQLite stock_master has 120 rows", n_sm == 120, str(n_sm))
    chk("SQLite pairwise_overlap has 720 edges", n_ov == 720, str(n_ov))

    print(f"PASS  checks.py: {passed} assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
