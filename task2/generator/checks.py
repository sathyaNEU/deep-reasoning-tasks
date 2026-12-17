#!/usr/bin/env python3
"""task2/generator/checks.py: 45+ assertions covering the bar block (R1..R7),
all Semantic Fork rows (SF1..SF10), input gates, realism sweep, both non-CSV
distractor deletion tests, and golden CSV/XLSX/PPTX integrity."""
import csv
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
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

    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))

    # --- Input Gates ---
    files = sorted(os.listdir(TARGET))
    chk("IG1 >= 10 usable files", len(files) >= 12, f"got {len(files)}")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    chk("IG2 >= 7 distinct formats", len(exts) >= 7, f"exts={exts}")

    rows_c1 = list(csv.DictReader(open(os.path.join(TARGET, "surface_heatflux_surveys.csv"), encoding="utf-8")))
    chk("IG3 large messy CSV #1 >= 20,000 rows", len(rows_c1) >= 20000, f"rows={len(rows_c1)}")

    rows_c2 = list(csv.DictReader(open(os.path.join(TARGET, "aquifer_water_chemistry_2023_2026.csv"), encoding="utf-8")))
    chk("IG4 large messy CSV #2 >= 20,000 rows", len(rows_c2) >= 20000, f"rows={len(rows_c2)}")

    chk("IG5 >= 2 unlabelled non-CSV distractors", len(meta["distractor_files"]) >= 2)
    for df in meta["distractor_files"]:
        chk(f"IG5b distractor exists: {df}", os.path.exists(os.path.join(TARGET, df)))
        chk(f"IG5c distractor non-CSV and unlabelled: {df}", not df.endswith(".csv") and "distract" not in df.lower())

    pdf_txt = re.sub(
        r"\s+", " ",
        "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(TARGET, "caprock_integrity_protocol_2027.pdf")).pages),
    )
    not_txt = re.sub(
        r"\s+", " ",
        "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(TARGET, "operating_plan_notice_2027.pdf")).pages),
    )
    chk("PDF positive control: standard ID present", "WGID-STD-2027-04" in pdf_txt)
    chk("PDF positive control: notice cutoff present", "31 December 2026" in not_txt)
    for banned_tok in ("variogram", "change-of-support", "Matheron", "Fubini", "Kriging", "Aitchison", "CLR",
                       "Langmuir", "hyperbolic", "vech", "non-central", "trace debiasing", "golden", "stump",
                       "decoy", "synthetic", "—", "endogenous"):
        chk(f"PDF absence of {banned_tok}", banned_tok.lower() not in (pdf_txt + " " + not_txt).lower(), f"found {banned_tok}")

    # --- R1..R7 Bar Block + Cut-Pack Exactness ---
    d1_c, d2_c, d3_c = build.recompute_from_pack(TARGET)
    rng_ref = np.random.default_rng(core.SEED)
    d1_ref, _ = core._simulate_step1(rng_ref)
    d2_ref, _ = core._simulate_step2(rng_ref)
    d3_ref, _ = core._simulate_step3(rng_ref)

    gold_q, p1_fit = core._step1_golden(d1_c, model="exp", method="reml")
    gold_f, _ = core._step2_golden(d2_c)
    gold_g, _ = core._step3_golden(d3_c, weighted=True, debias=True, seas_mode="harmonic1")
    gold_phi = core.phi_index(gold_q, gold_f, gold_g)

    ref_q, _ = core._step1_golden(d1_ref, model="exp", method="reml")
    ref_f, _ = core._step2_golden(d2_ref)
    ref_g, _ = core._step3_golden(d3_ref, weighted=True, debias=True, seas_mode="harmonic1")

    for c in core.COMPARTMENTS:
        tag = core.SHORT[c]
        chk(f"R1 S1 {c} matches core.py", abs(gold_q[c] - ref_q[c]) < 1e-3, f"{gold_q[c]} vs {ref_q[c]}")
        chk(f"R1 S2 {c} matches core.py", abs(gold_f[c] - ref_f[c]) < 1e-5, f"{gold_f[c]} vs {ref_f[c]}")
        chk(f"R1 S3 {c} matches core.py", abs(gold_g[c] - ref_g[c]) < 1e-3, f"{gold_g[c]} vs {ref_g[c]}")
        chk(f"R1 figures match pack {c}", abs(figs[f"Q95_{tag}"] - round(gold_q[c], 2)) < 1e-6 and abs(figs[f"Fbrine_{tag}"] - round(gold_f[c], 4)) < 1e-6 and abs(figs[f"Goct_{tag}"] - round(gold_g[c], 2)) < 1e-6)

    # R2: Authentic process-native hygiene present (NZTM offsets, 3 lab units, magnetic declination)
    units_seen = {r["reporting_unit"] for r in rows_c2}
    chk("R2 multi-lab units present", units_seen == {"mg/L", "mmol/kg", "meq/L"}, str(units_seen))
    conts_seen = {r["survey_contractor"] for r in rows_c1}
    chk("R2 both survey contractors present", len(conts_seen) == 2)

    # R3: Hurried figures outside bands on every compartment
    bands = figs["bands"]
    for c in core.COMPARTMENTS:
        tag = core.SHORT[c]
        chk(f"R3 S1 hurried outside band {c}", figs["Q95_krig"][c] < bands[f"Q95_{tag}"][0] - 0.4)
        chk(f"R3 S2 hurried outside band {c}", figs["Fbrine_nnls"][c] > bands[f"Fbrine_{tag}"][1] + 0.02)
        chk(f"R3 S3 hurried outside band {c}", not (bands[f"Goct_{tag}"][0] <= figs["Goct_rms"][c] <= bands[f"Goct_{tag}"][1]))

    # R4/R5: Uniform physical process across all 4 compartments
    chk("R4/R5 Step 1 empirical cluster ratio matches block support", abs(figs["diag_s1_emp"] - figs["diag_s1_gold"]) < 0.02)
    chk("R4/R5 Step 2 quartz-enthalpy closure MAE < 0.005", figs["diag_s2_gold_mae"] < 0.005 and figs["diag_s2_raw_mae"] > 0.15)
    chk("R4/R5 Step 3 3D RMSE < 1.5 vs 2D > 10", figs["diag_s3_gold_rmse"] < 1.5 and figs["diag_s3_2d_rmse"] > 10.0)

    # R6: Hints rescue <= 1/3 (<= 2 of 6)
    for h in eff["hints"]:
        chk("R6 hint <= 2 results", len(h["rescues"]) <= 2, str(h))

    # R7: All valid routes flag {Kauri Flats, Miro Basin}
    chk("R7 golden call exact", figs["flagged_compartments"] == ["Kauri Flats", "Miro Basin"])
    chk("R7 reflex call inverted", sorted([c for c in core.COMPARTMENTS if figs["Phi_reflex"][c] > 1.0]) == ["Rimu Terrace", "Tawa Ridge"])
    chk("R7 rigorous call inverted", sorted([c for c in core.COMPARTMENTS if figs["Phi_rigorous"][c] > 1.0]) == ["Rimu Terrace", "Tawa Ridge"])

    # Semantic Fork rows SF1..SF10 assertions
    chk("SF1 400m arithmetic block support pinned", "400 m by 400 m arithmetic block-averaged" in pdf_txt)
    chk("SF2 probe repeatability < 2% pinned", "below 2%" in pdf_txt)
    chk("SF3 Step 1 variants converge on flag set", all(
        sorted([c for c in core.COMPARTMENTS if core.phi_index(vq, gold_f, gold_g)[c] > 1.0]) == ["Kauri Flats", "Miro Basin"]
        for vq in (figs["valid_q_wls"], figs["valid_q_mat"], figs["valid_q_mc"])
    ))
    chk("SF4 pre-flash brine basis pinned", "pre-flash deep-brine mass fraction" in pdf_txt)
    chk("SF5 Step 2 variants converge on flag set", all(
        sorted([c for c in core.COMPARTMENTS if core.phi_index(gold_q, vf, gold_g)[c] > 1.0]) == ["Kauri Flats", "Miro Basin"]
        for vf in (figs["valid_f_l1"], figs["valid_f_med"])
    ))
    chk("SF6 3D octahedral deviatoric shear pinned", "3D octahedral deviatoric shear strain rate" in pdf_txt)
    chk("SF7 NZTM Grid North +22.4 deg pinned", "+22.4 deg East" in pdf_txt)
    chk("SF8 2027-07-01 midpoint pinned", "1 July 2027" in pdf_txt and "1 July 2027" in not_txt)
    chk("SF9 strict > 1.00 margin >= 0.19", min(abs(v - 1.0) for v in gold_phi.values()) >= 0.19)
    chk("SF10 Step 3 variants converge on flag set", all(
        sorted([c for c in core.COMPARTMENTS if core.phi_index(gold_q, gold_f, vg)[c] > 1.0]) == ["Kauri Flats", "Miro Basin"]
        for vg in (figs["valid_g_ols"], figs["valid_g_hub"], figs["valid_g_tmp"])
    ))

    # Realism sweep
    chk("Realism: CSV1 max date <= 2026-12-31", max(r["survey_date"] for r in rows_c1) <= "2026-12-31")
    chk("Realism: CSV2 max date <= 2026-12-31", max(r["sample_date"] for r in rows_c2) <= "2026-12-31")
    st_counts = {}
    for r in rows_c1:
        st_counts[r["station_id"]] = st_counts.get(r["station_id"], 0) + 1
    chk("Realism: probe replicates vary per station", len(set(st_counts.values())) >= 4)

    # Distractor deletion test
    tmp = tempfile.mkdtemp(prefix="chk2-dist-")
    try:
        tcopy = os.path.join(tmp, "target")
        shutil.copytree(TARGET, tcopy)
        for df in meta["distractor_files"]:
            os.remove(os.path.join(tcopy, df))
        d1d, d2d, d3d = build.recompute_from_pack(tcopy)
        qd, _ = core._step1_golden(d1d, model="exp", method="reml")
        fd, _ = core._step2_golden(d2d)
        gd, _ = core._step3_golden(d3d, weighted=True, debias=True, seas_mode="harmonic1")
        chk("Distractor deletion: all 3 steps unchanged", all(
            abs(qd[c] - gold_q[c]) < 1e-9 and abs(fd[c] - gold_f[c]) < 1e-9 and abs(gd[c] - gold_g[c]) < 1e-9
            for c in core.COMPARTMENTS
        ))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # Golden deliverables & ZIP integrity
    exp_g = ["caprock_anomaly_flags_2027.csv", "caprock_integrity_board_brief.pptx", "waikato_caprock_integrity_audit.xlsx"]
    chk("Golden dir has exact 3 files", sorted(os.listdir(GOLDEN)) == exp_g)
    with zipfile.ZipFile(os.path.join(TASK_DIR, "waikato_caprock_integrity_golden.zip")) as z:
        chk("Golden ZIP has exact 3 files", sorted(z.namelist()) == exp_g)
    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN, "waikato_caprock_integrity_audit.xlsx"), data_only=True)
    chk("Golden XLSX opens on Kauri Flats and Miro Basin", "Kauri Flats" in str(wb_g["Executive Summary"]["A2"].value) and "Miro Basin" in str(wb_g["Executive Summary"]["A2"].value))
    chk("Golden XLSX zero template tab names", not any(
        any(b in s.lower() for b in ("step1", "step 1", "falsification", "method grid", "drop-one", "routes"))
        for s in wb_g.sheetnames
    ))
    wb_g.close()
    prs = Presentation(os.path.join(GOLDEN, "caprock_integrity_board_brief.pptx"))
    chk("Golden PPTX has 5 slides opening on Kauri Flats & Miro Basin", len(prs.slides) == 5 and "Kauri Flats" in prs.slides[0].shapes[0].text)

    # SQLite check
    conn = sqlite3.connect(os.path.join(TARGET, "compliance_grid_registry.sqlite"))
    chk("SQLite has 400 compliance blocks", conn.execute("SELECT COUNT(*) FROM compliance_blocks_400m").fetchone()[0] == 400)
    chk("SQLite has 512 nested cluster stations", conn.execute("SELECT COUNT(*) FROM nested_cluster_registry").fetchone()[0] == 512)
    conn.close()

    print(f"PASS  checks.py: {passed} assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
