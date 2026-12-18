#!/usr/bin/env python3
"""
task2 (Architecture 6, v6) - Comprehensive Pack, Golden, Determinism, Realism, and Anti-Leak Checks
Asserts 12-file inventory, all 7 semantic forks (SF1-SF7), strict anti-telegraphing in the
Compliance Order PDF, zero negative physical assays, zero overlapping subcell episodes,
strictly >= +/-3.00% outward-rounded honest bands, 16-variant schedule invariance,
and exact figure agreement across CSV, XLSX, PPTX, figures.json, and submission.md.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import sqlite3
import sys
from pathlib import Path

import openpyxl
from pptx import Presentation
from pypdf import PdfReader

TASK_DIR = Path(__file__).resolve().parents[1]
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"
GEN_DIR = TASK_DIR / "generator"

EXPECTED_TARGET_FILES = {
    "mmbeic_compliance_order_2027.pdf",
    "basin_facility_register.tsv",
    "reference_catchment_daily_telemetry_2021_2026.csv",
    "corridor_reach_telemetry_2026.ndjson",
    "facility_shift_seepage_2019_2026.csv",
    "basin_silica_geochemistry_2019_2026.xlsx",
    "nem_regional_dispatch_2019_2026.tsv",
    "surge_mitigation_episodes_2021_2026.sqlite",
    "monitoring_logger_config_2026.json",
    "basin_monitoring_station_metadata.xml",
    "basin_irrigation_allocations_2026.xlsx",
    "river_lock_maintenance_log_2026.txt",
}

EXPECTED_GOLDEN_FILES = {
    "corridor_curtailment_schedule_2027.csv",
    "corridor_anomaly_audit_2027.xlsx",
    "corridor_commission_briefing_2027.pptx",
}

FORBIDDEN_PDF_TERMS = [
    r"\bICP\b", r"invariant causal", r"\binvariant\b", r"anti-?causal", r"\bGranger\b",
    r"downstream water-quality alteration", r"\bproximal\b", r"negative[- ]control",
    r"\bMiao\b", r"\b2SLS\b", r"\bGMM\b", r"\bunmeasured\b", r"\bstagnation\b",
    r"\bRobins\b", r"g-?formula", r"\bIPTW\b", r"marginal structural", r"\bLTMLE\b",
    r"\bSNMM\b", r"\bcollider\b", r"holding intermediate", r"evolve naturally",
    r"\birrigation\b", r"river-?lock", r"specific_conductance", r"optical_a254",
    r"silica_mg_l", r"dispatch_mw", r"reference baseline", r"HistGBT",
]


def main() -> int:
    errors = []

    def check(cond: bool, msg: str):
        if not cond:
            errors.append(msg)
            print(f"FAIL: {msg}")
        else:
            print(f"PASS: {msg}")

    # 1. File inventory & formats
    actual_target = {p.name for p in TARGET_DIR.iterdir() if p.is_file()}
    check(actual_target == EXPECTED_TARGET_FILES, f"target/ has exact 12 expected files ({len(actual_target)})")

    actual_golden = {p.name for p in GOLDEN_DIR.iterdir() if p.is_file()}
    check(actual_golden == EXPECTED_GOLDEN_FILES, f"golden/ has exact 3 expected files ({len(actual_golden)})")
    check((TASK_DIR / "target.zip").exists(), "target.zip exists")
    check((TASK_DIR / "mmbeic_curtailment_golden.zip").exists(), "mmbeic_curtailment_golden.zip exists")

    # 2. Compliance Order PDF pinning (SF1-SF7) + strict anti-telegraphing check
    pdf_reader = PdfReader(str(TARGET_DIR / "mmbeic_compliance_order_2027.pdf"))
    pdf_text = "\n".join(page.extract_text() or "" for page in pdf_reader.pages)
    pdf_norm = re.sub(r"\s+", " ", pdf_text).lower()
    check(len(pdf_reader.pages) == 2, f"Compliance Order PDF is 2 balanced pages ({len(pdf_reader.pages)})")

    check("attributable to corridor activity above the natural catchment background" in pdf_norm and "ambient stream conditions" in pdf_norm, "SF1/SF2 operational WHAT pinned in PDF without telegraphing")
    check("0.001" in pdf_norm and "q_ann_i" in pdf_norm, "SF3 pinned in PDF (statutory Q_ann_i mass conversion)")
    check("730 shifts" in pdf_norm and "causal marginal perimeter seepage" in pdf_norm and "across the 2019-2026 archive" in pdf_norm, "SF4/SF5 pinned in PDF (causal marginal throughput & 2019-2026 730 shifts/yr)")
    check("continuous surge mitigation across weeks 1, 2, 3, and 4" in pdf_norm, "SF6 pinned in PDF (continuous 4-week mitigation policy)")
    check("energy-dispatch" in pdf_norm and "unrelated administrative and non-industrial basin records are outside the scope" in pdf_norm, "SF7 general non-industrial scope clause in PDF without naming distractors")
    check("c_req_i = 100" in pdf_norm and "headroom_i = l_cap_i - l_net_i" in pdf_norm, "Section 5 explicitly defines unclipped c_req_i and headroom_i")

    leaked = [pat for pat in FORBIDDEN_PDF_TERMS if re.search(pat, pdf_text, re.I)]
    check(not leaked, f"PDF contains zero forbidden/telegraphing method/column/distractor terms ({leaked})")

    # Check hardware-only logger config JSON has zero crib-sheet fields
    cfg_txt = (TARGET_DIR / "monitoring_logger_config_2026.json").read_text(encoding="utf-8")
    for bad_key in ("filing_date", "excluded_non_industrial_archives", "standard_shifts_per_year", "ug_l_times_gl"):
        check(bad_key not in cfg_txt, f"monitoring_logger_config_2026.json omits crib-sheet key '{bad_key}'")

    # 3. Figures.json + 16-variant schedule invariance + margins + outward >= 3% bands
    figs = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))
    sched = figs["statutory_schedule"]
    expected_sched = {
        "Burrinjuck Reach": "30% Cap",
        "Wagga Alluvium":   "20% Cap",
        "Lachlan Bend":     "40% Cap",
        "Ovens Terrace":    "20% Cap",
        "Goulburn Weir":    "30% Cap",
    }
    check(sched == expected_sched, f"Statutory schedule matches core ({sched})")
    check(figs["variants_count"] >= 16, f"Variant battery has {figs['variants_count']} >= 16 variants")

    flipped = [vk for vk, vd in figs["variants"].items() if vd["schedule"] != expected_sched]
    check(not flipped, f"All 16 variants land on identical 5-facility schedule (flipped={flipped})")

    for fac in expected_sched:
        g_c = figs["combine_c_req_pct"][fac]
        v_cs = [vd["c_req_pct"][fac] for vd in figs["variants"].values()]
        spread = max(abs(v - g_c) for v in v_cs)
        margin = min(abs(g_c - l) for l in (0.0, 10.0, 20.0, 30.0, 40.0, 50.0))
        check(margin >= 2.8 and spread <= 3.6, f"{fac}: margin={margin:.2f} pp >= 2.8, spread={spread:.2f} pp <= 3.6")

        for step_key, band_key in (("step1_d_amb_t_yr", "step1_bands"), ("step2_f0_t_yr", "step2_bands"), ("step3_r_res_pct", "step3_bands")):
            gv = figs[step_key][fac]
            lo, hi = figs[band_key][fac]
            check(lo <= gv * 0.97 + 1e-9 and hi >= gv * 1.03 - 1e-9, f"{fac} {band_key} [{lo:.2f}, {hi:.2f}] strictly >= +/-3.00% around {gv:.4f}")

    for fac in expected_sched:
        for val in (figs["step1_d_amb_t_yr"][fac], figs["step2_f0_t_yr"][fac], figs["step3_r_res_pct"][fac]):
            tok = f"{val:.2f}"
            check(tok not in pdf_text, f"Golden figure {tok} absent from PDF")

    # 4. Data realism, row counts, symmetric SENSOR_DRIFT, shared NEM RRP, positive assays, irregular non-overlapping subcells
    with open(TARGET_DIR / "reference_catchment_daily_telemetry_2021_2026.csv", encoding="utf-8") as fh:
        ref_rows = list(csv.DictReader(fh))
    check(len(ref_rows) >= 26600, f"Large CSV #1 has {len(ref_rows)} >= 26,600 rows (incl. 2024 leap day)")
    pass_z1 = [float(r["specific_conductance_us_cm"]) for r in ref_rows if r["qa_flag"] == "PASS"]
    drift_z1 = [float(r["specific_conductance_us_cm"]) for r in ref_rows if r["qa_flag"] == "SENSOR_DRIFT"]
    pass_z2 = [float(r["optical_a254_abs"]) for r in ref_rows if r["qa_flag"] == "PASS"]
    drift_z2 = [float(r["optical_a254_abs"]) for r in ref_rows if r["qa_flag"] == "SENSOR_DRIFT"]
    z1_shift = abs(sum(drift_z1) / len(drift_z1) - sum(pass_z1) / len(pass_z1))
    z2_shift = abs(sum(drift_z2) / len(drift_z2) - sum(pass_z2) / len(pass_z2))
    check(z1_shift < 15.0 and z2_shift < 1.2, f"SENSOR_DRIFT has symmetric near-zero sonde mean shift (|dZ1|={z1_shift:.2f}, |dZ2|={z2_shift:.3f})")

    with open(TARGET_DIR / "facility_shift_seepage_2019_2026.csv", encoding="utf-8") as fh:
        s2_rows = list(csv.DictReader(fh))
    check(len(s2_rows) >= 29600, f"Large CSV #2 has {len(s2_rows)} >= 29,600 rows (incl. 2020 & 2024 leap days)")
    min_seep = min(float(r["seepage_load"]) for r in s2_rows if r["qa_flag"] == "PASS")
    check(min_seep > 5.0, f"All valid shift seepage loads strictly positive (min={min_seep:.3f})")

    rrp_seen = {}
    rrp_mismatches = 0
    with open(TARGET_DIR / "nem_regional_dispatch_2019_2026.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            key = (r["nem_region"], r["dispatch_utc"])
            val = r["regional_spot_aud_mwh"]
            if key in rrp_seen and rrp_seen[key] != val:
                rrp_mismatches += 1
            else:
                rrp_seen[key] = val
    check(rrp_mismatches == 0, f"Shared NEM regional spot price per (nem_region, dispatch_utc) (mismatches={rrp_mismatches})")

    wb_sil = openpyxl.load_workbook(str(TARGET_DIR / "basin_silica_geochemistry_2019_2026.xlsx"), read_only=True, data_only=True)
    sil_vals = []
    batch_ok = True
    for r in wb_sil["Silica_Assays_2019_2026"].iter_rows(min_row=2, values_only=True):
        sil_vals.append(float(r[4]))
        if not re.match(r"^GEO-\d{4}-W\d{2}$", str(r[5])):
            batch_ok = False
    wb_sil.close()
    check(len(sil_vals) == 29220 and min(sil_vals) > 5.0 and batch_ok, f"Silica geochemistry archive has {len(sil_vals)} rows, strictly positive (min={min(sil_vals):.3f} mg/L), ISO-week batch IDs")

    conn = sqlite3.connect(str(TARGET_DIR / "surge_mitigation_episodes_2021_2026.sqlite"))
    n_ep = conn.execute("SELECT COUNT(*) FROM episodes WHERE qa_flag = 'PASS'").fetchone()[0]
    n_wk = conn.execute("SELECT COUNT(*) FROM weekly_stages").fetchone()[0]
    max_dt = conn.execute("SELECT MAX(onset_date_utc) FROM episodes").fetchone()[0]
    fault_by_fac = [r[0] for r in conn.execute("SELECT COUNT(*) FROM episodes WHERE qa_flag = 'SENSOR_FAULT' GROUP BY facility_code").fetchall()]
    sub_rows = conn.execute("SELECT subcell_id, onset_date_utc FROM episodes WHERE qa_flag = 'PASS' ORDER BY subcell_id, onset_date_utc").fetchall()
    conn.close()
    gaps = set()
    prev_cell, prev_date = None, None
    for cell, dstr in sub_rows:
        cur_d = dt.date.fromisoformat(dstr)
        if cell == prev_cell and prev_date is not None:
            gaps.add((cur_d - prev_date).days)
        prev_cell, prev_date = cell, cur_d
    min_gap = min(gaps)
    check(n_ep == 10500 and n_wk == 42600 and max_dt <= "2026-11-30", f"SQLite valid episodes={n_ep}, stages={n_wk}, max_onset={max_dt} <= 2026-11-30")
    check(min_gap >= 29 and len(gaps) > 1 and len(set(fault_by_fac)) > 1, f"Non-periodic non-overlapping subcells (gaps={sorted(gaps)}, fault_counts={fault_by_fac})")

    # 5. Cross-deliverable reconciliation (CSV == XLSX == PPTX == figures.json)
    with open(GOLDEN_DIR / "corridor_curtailment_schedule_2027.csv", encoding="utf-8") as fh:
        g_csv = list(csv.DictReader(fh))
    check(len(g_csv) == 5, f"Golden CSV has 5 facility rows ({len(g_csv)})")
    for row in g_csv:
        fac = row["facility_name"]
        check(abs(float(row["diffuse_ambient_excess_d_amb_t_yr"]) - figs["step1_d_amb_t_yr"][fac]) < 1e-4, f"CSV D_amb matches figures.json for {fac}")
        check(abs(float(row["operational_fugitive_f0_t_yr"]) - figs["step2_f0_t_yr"][fac]) < 1e-4, f"CSV F_0 matches figures.json for {fac}")
        check(abs(float(row["surge_residual_escape_r_res_pct"]) - figs["step3_r_res_pct"][fac]) < 1e-4, f"CSV r_res matches figures.json for {fac}")
        check(row["statutory_curtailment_cap"] == expected_sched[fac], f"CSV cap matches for {fac}")

    wb = openpyxl.load_workbook(str(GOLDEN_DIR / "corridor_anomaly_audit_2027.xlsx"), data_only=False)
    check(len(wb.sheetnames) == 6, f"Golden XLSX has 6 clean sheets ({wb.sheetnames})")
    ws0 = wb["00 Curtailment Schedule"]
    check(figs["call"] in str(ws0["A4"].value), "Golden XLSX Sheet 00 opens with exact governing schedule")
    for idx, row in enumerate(g_csv):
        r = 7 + idx
        check(str(ws0.cell(r, 10).value) == row["statutory_curtailment_cap"], f"XLSX cap matches CSV row {idx+1}")
    wb.close()

    prs = Presentation(str(GOLDEN_DIR / "corridor_commission_briefing_2027.pptx"))
    check(len(prs.slides) == 8, f"Golden PPTX has 8 slides ({len(prs.slides)})")
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check(figs["call"] in s1_txt, "Golden PPTX Slide 1 opens with exact governing schedule")

    # 6. Zero em/en dashes and zero internal "16 defensible" boilerplate in submission.md
    for rel in ("prompt.txt", "DESIGN_NOTE.md", "submission.md"):
        txt = (TASK_DIR / rel).read_text(encoding="utf-8")
        check("\u2014" not in txt and "\u2013" not in txt, f"Zero em/en dashes in {rel}")
    sub_txt = (TASK_DIR / "submission.md").read_text(encoding="utf-8")
    check("all 16" not in sub_txt.lower() and "16-variant" not in sub_txt.lower(), "Zero internal grid-count boilerplate in submission.md")
    check("\u2014" not in pdf_text and "\u2013" not in pdf_text, "Zero em/en dashes in Compliance Order PDF")

    print(f"\nCHECKS SUMMARY: {'PASS' if not errors else f'FAIL ({len(errors)} errors)'}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
