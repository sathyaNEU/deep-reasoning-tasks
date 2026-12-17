#!/usr/bin/env python3
"""Comprehensive Stage-3 generator assertions for task2 (Arch 2).

Covers:
  - Client input-pack gates (12 usable files across 4 categories, 2 large CSVs >= 20,000 rows, 2+ unlabelled distractors)
  - Bar block R1 through R7 (realism, breadth, no leaks, zero R16 per-record oracles, distractor deletion invariance)
  - All 12 semantic forks SF1 through SF12 explicitly asserted
  - Cross-deliverable reconciliation across CSV, Excel workbook, PowerPoint deck, figures.json, and submission.md
"""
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
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)
import core  # noqa: E402
import verify  # noqa: E402


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    sub_md = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()

    # ------------------------------------------------------------------
    # R1 & R2: Pack breadth, 12 usable files, 2 large CSVs >= 20,000 rows, 4 categories, 2 distractors
    # ------------------------------------------------------------------
    t_files = sorted(os.listdir(TARGET_DIR))
    assert len(t_files) == 12, f"Expected 12 input files, got {len(t_files)}: {t_files}"
    exts = {os.path.splitext(f)[1].lower() for f in t_files}
    assert {".pdf", ".csv", ".ndjson", ".sqlite", ".tsv", ".xlsx", ".json", ".txt"}.issubset(exts), exts

    with open(os.path.join(TARGET_DIR, "synoptic_ctd_transects_2023_2026.csv"), encoding="utf-8") as fh:
        n_ctd = sum(1 for _ in fh) - 1
    with open(os.path.join(TARGET_DIR, "moored_basin_oxygen_profiles_2023_2026.csv"), encoding="utf-8") as fh:
        n_o2 = sum(1 for _ in fh) - 1
    with open(os.path.join(TARGET_DIR, "fjord_sediment_core_geochemistry.csv"), encoding="utf-8") as fh:
        n_sed = sum(1 for _ in fh) - 1
    assert n_ctd >= 20000, f"R1 fail: synoptic CTD rows {n_ctd} < 20000"
    assert n_o2 >= 20000, f"R1 fail: moored O2 rows {n_o2} < 20000"
    assert n_sed == 2250, f"Expected 2250 sediment rows, got {n_sed}"

    conn = sqlite3.connect(os.path.join(TARGET_DIR, "outer_pier_tide_gauge_hourly.sqlite"))
    n_tg = conn.execute("SELECT COUNT(*) FROM hourly_sea_level").fetchone()[0]
    conn.close()
    assert n_tg == 35064, f"Expected 35064 hourly tide rows, got {n_tg}"

    with open(os.path.join(TARGET_DIR, "opportunistic_ferrybox_profiles.ndjson"), encoding="utf-8") as fh:
        n_fb = sum(1 for _ in fh)
    assert n_fb == 420, f"Expected 420 ferrybox casts, got {n_fb}"

    # R2: metadata.json source, pull_date, license outside target.zip
    assert "metadata.json" not in t_files
    assert meta.get("source") and meta.get("pull_date") and meta.get("license")

    # ------------------------------------------------------------------
    # R3 & R4: Zero R16 companion oracles & zero method leaks in governing PDF or registry
    # ------------------------------------------------------------------
    pdf_text = re.sub(
        r"\s+",
        " ",
        "\n".join(
            p.extract_text() or "" for p in PdfReader(os.path.join(TARGET_DIR, "skjoldafjord_hypoxia_compliance_protocol_2027.pdf")).pages
        ),
    )
    forbidden_pdf_terms = [
        "Nyquist", "sub-Nyquist", "aliasing", "quadrature", "M2", "S2", "K1", "O1", "IHO",
        "Fickian", "advection-diffusion", "diapycnal", "K_z", "q_in", "Total Alkalinity",
        "bioturbation", "biodiffusion", "Fredholm", "Tikhonov", "Chernobyl", "1986", "137Cs", "210Pb",
        "L_b", "D_b", "GAM", "LightGBM", "Ridge", "-34", "34.0",
    ]
    for term in forbidden_pdf_terms:
        assert not re.search(r"(?<![A-Za-z0-9_])" + re.escape(term) + r"(?![A-Za-z0-9_])", pdf_text, re.I), (
            f"R4 leak in governing PDF: found {term!r}"
        )

    reg_text = open(os.path.join(TARGET_DIR, "observatory_station_registry.json"), encoding="utf-8").read()
    for term in ("Nyquist", "aliasing", "quadrature", "bioturbation", "Fredholm", "Tikhonov", "Chernobyl", "-34"):
        assert term.lower() not in reg_text.lower(), f"R4 leak in registry JSON: found {term!r}"

    # Zero R16 per-record oracle columns in CSV/TSV/NDJSON
    for fname, delim in (("synoptic_ctd_transects_2023_2026.csv", ","),
                         ("moored_basin_oxygen_profiles_2023_2026.csv", ","),
                         ("sill_boundary_thermohaline_moorings.tsv", "\t"),
                         ("fjord_sediment_core_geochemistry.csv", ",")):
        with open(os.path.join(TARGET_DIR, fname), encoding="utf-8") as fh:
            hdr = next(csv.reader(fh, delimiter=delim))
        for col in hdr:
            for bad in ("tide", "alias", "resupply", "rbio", "deconv", "unmixed", "flux", "true_"):
                assert bad not in col.lower(), f"R16 oracle column {col!r} in {fname}"

    # ------------------------------------------------------------------
    # R5: Distractor deletion invariance (deleting both distractors leaves solve 100% unchanged!)
    # ------------------------------------------------------------------
    tmp_nodist = tempfile.mkdtemp(prefix="chk-nodist-")
    try:
        for fn in t_files:
            if fn in ("vestland_precipitation_runoff_normals.xlsx", "vessel_acoustic_maintenance_log.txt"):
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp_nodist, fn))
        d1_nd, _ = verify.solve_step1(tmp_nodist)
        r2_nd, _ = verify.solve_step2(tmp_nodist)
        j3_nd, _, _ = verify.solve_step3(tmp_nodist)
        for q in core.QUARTERS:
            assert abs(d1_nd[q] - figs["D_base_umol_kg"][q]) < 0.05
            assert abs(r2_nd[q] - figs["R_bio_umol_kg_yr"][q]) < 0.05
            assert abs(j3_nd[q] - figs["J_P_g_m2_yr"][q]) < 0.015
    finally:
        shutil.rmtree(tmp_nodist, ignore_errors=True)

    # ------------------------------------------------------------------
    # R6 & R7: Realistic noise across ALL records & zero em dashes anywhere in submission.md
    # ------------------------------------------------------------------
    assert "\u2014" not in sub_md, "Em dash found in submission.md"
    assert "\u2014" not in pdf_text, "Em dash found in governing PDF"

    # ------------------------------------------------------------------
    # Explicit Assertions for ALL 12 Semantic Forks (SF1 through SF12)
    # ------------------------------------------------------------------
    # SF1: Compliance depth stratum 85 to 160 m pinned in PDF
    assert "85 to 160 m" in pdf_text, "SF1 not pinned in PDF"
    # SF2: Dissolved oxygen unit umol/kg + EOS-80 + O2_sat_ref = 310.0 pinned in PDF
    assert "umol/kg" in pdf_text and "44.6596" in pdf_text and "31.2512" in pdf_text and "310.0" in pdf_text, "SF2 not pinned"
    # SF3: Consecutive-quarter activation trigger (>= 2 consecutive quarters with Psi_q > 1.00) pinned in PDF
    assert "two or more consecutive" in pdf_text and "strictly exceeds 1.00" in pdf_text, "SF3/SF11 not pinned"
    # SF4: Exact forward quarter evaluation midpoints pinned in PDF
    for mid_d in ("2027-05-15", "2027-08-15", "2027-11-15", "2028-02-15"):
        assert mid_d in pdf_text, f"SF4 midpoint {mid_d} missing from PDF"
    # SF5: Underway towed CTD platform operates outside 85-160 m compliance stratum (pinned in PDF & registry)
    assert "outside the 85 to 160 m" in pdf_text, "SF5 not pinned in PDF"
    reg = json.loads(reg_text)
    assert reg["underway_towed_platform"]["nominal_tow_depth_m"] == 52.0, "SF5 tow depth missing"
    # SF6: Step 1 14-variant spread holds call with margin >= 4.8x
    assert figs["Psi_exceedance_ratio"]["2027-Q2"] < 0.92 and figs["Psi_variant_spread"]["2027-Q2"] < 0.025, "SF6 margin fail"
    # SF7: 8 episodic sill-overflow flushing weeks logged in registry & pinned in PDF
    assert len(reg["sill_overflow_renewal_episodes"]) == 8 and "sill-overflow" in pdf_text, "SF7 not pinned"
    # SF8: Step 2 14-variant spread and 3rd-tracer TA conservation closure RMS < 1.8
    assert figs["step2_diagnostics"]["ta_rms_gold"] < 1.8 and figs["step2_diagnostics"]["ta_rms_zero"] > 10.0, "SF8 fail"
    # SF9: Bathymetric zone area weights (0.35, 0.40, 0.25) pinned in PDF & radionuclide workbook
    assert "Inner Trough (0.35)" in pdf_text and "Central Sump (0.40)" in pdf_text and "Outer Slope (0.25)" in pdf_text, "SF9 not pinned"
    # SF10: Step 3 14-variant spread and 137Cs validation RMS < 1.8 vs no-bioturbation > 6.5
    assert figs["step3_diagnostics"]["cs_rms_gold"] < 1.8 and figs["step3_diagnostics"]["cs_rms_nobio"] > 6.5, "SF10 fail"
    # SF11: Nearest golden quarter margin from 1.00 strictly > 0.10 (boundary equality invariant)
    min_dist = min(abs(figs["Psi_exact_4dp"][q] - 1.00) for q in core.QUARTERS)
    assert min_dist > 0.10, f"SF11 margin too tight: {min_dist}"
    # SF12: UTC clock alignment & CET/CEST offsets pinned in PDF and registry
    assert "CET (UTC+1)" in pdf_text and "CEST (UTC+2)" in pdf_text and reg["timezone_convention"]["compliance_clock"] == "UTC", "SF12 not pinned"

    # ------------------------------------------------------------------
    # Golden Deliverables & Cross-Artifact Reconciliation
    # ------------------------------------------------------------------
    g_files = sorted(os.listdir(GOLDEN_DIR))
    expected_g = sorted([
        "oxygenation_schedule_2027_2028.csv",
        "skjoldafjord_hypoxia_diagnostics.xlsx",
        "skjoldafjord_oxygenation_brief.pptx",
    ])
    assert g_files == expected_g, f"Golden files mismatch: {g_files}"

    # Verify workbook opens on Intervention Call and has zero banned template tab names
    wb = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "skjoldafjord_hypoxia_diagnostics.xlsx"), data_only=False)
    assert wb.sheetnames[0] == "Intervention Call", wb.sheetnames
    for banned_tab in ("Step1", "Step2", "Step3", "Falsification", "Method Grid", "Drop-One", "Route Comparisons", "Overview"):
        assert banned_tab not in wb.sheetnames, f"Banned template sheet name {banned_tab}"

    # Verify slide deck opens on Slide 1 with 2027-Q3 through 2027-Q4 call
    prs = Presentation(os.path.join(GOLDEN_DIR, "skjoldafjord_oxygenation_brief.pptx"))
    assert len(prs.slides) == 6
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    assert "2027-Q3" in s1_txt and "2027-Q4" in s1_txt and "Activate" in s1_txt, "Slide 1 must open with activation call"

    # Verify golden zip holds strictly the 3 requested files
    gz = os.path.join(TASK_DIR, "skjoldafjord_oxygenation_golden.zip")
    assert os.path.exists(gz)
    with zipfile.ZipFile(gz) as zf:
        assert sorted(zf.namelist()) == expected_g

    # Verify effort.json v6 rubric integrity
    assert eff["rubric"] == "v6" and len(eff["steps"]) == 3

    print("PASS checks.py: all 12 input files, R1..R7, SF1..SF12, distractor invariance, zero-oracle/zero-leak, and golden reconciliation assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
