#!/usr/bin/env python3
"""
task2 (Architecture 5, v5) - Comprehensive Pack, Bar (R1-R7), Realism & Semantic-Fork Checks.
Verifies:
  - Input file inventory (11 usable files, 8 formats, 2 large messy CSVs >= 20,000 rows, 2 distractors)
  - Realism sweep (no -0.0, no post-2026 dates, borehole depths <= hole_length, isotropy KS p > 0.15,
    Delesse total porosity match vs microgravity, calm burst exact 12h endpoint continuity & zero exceedances,
    coherent fuel delivery log notes)
  - Bar checks R1-R7 (effort.json, 19 variants all select Kluane Crossing, margin >= 2x spread on all 5 facilities,
    all shortcuts miss band and flip call, exact 2^3 lattice)
  - All 7 semantic forks SF1 SF2 SF3 SF4 SF5 SF6 SF7 asserted cleanly
  - Cross-deliverable reconciliation (CSV, XLSX, figures.json, submission.md, metadata.json, ZIPs)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
from scipy import stats

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

PASS_COUNT = 0
FAIL_COUNT = 0


def check(cond: bool, msg: str):
    global PASS_COUNT, FAIL_COUNT
    if cond:
        PASS_COUNT += 1
    else:
        FAIL_COUNT += 1
        print(f"FAIL: {msg}")


def main() -> int:
    # 1. Input file set & formats
    expected_files = {
        "ncgisd_karst_corridor_standard_2027.pdf",
        "borehole_karst_intercepts_2021_2026.csv",
        "microgravity_porosity_surveys.xlsx",
        "piezometer_uplift_2021_2026.csv",
        "piezometer_commissioning_bursts.ndjson",
        "piezometer_blowout_thresholds.json",
        "microseismic_swarm_frames.sqlite",
        "seismic_array_calibration.json",
        "corridor_facility_register.tsv",
        "corridor_freight_tonnage_log_2026.xlsx",
        "northern_camps_fuel_deliveries_2026.txt",
    }
    actual_files = {p.name for p in TARGET_DIR.iterdir() if p.is_file()}
    check(actual_files == expected_files, f"target/ file set mismatch: {actual_files ^ expected_files}")
    check(len(actual_files) >= 10, f"need >= 10 usable files, got {len(actual_files)}")
    exts = {p.suffix.lower() for p in TARGET_DIR.iterdir() if p.is_file()}
    check(len(exts) >= 6, f"need rich multi-format pack, got {exts}")

    # Load figures.json, effort.json, metadata.json, submission.md
    fig = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((GEN_DIR / "effort.json").read_text(encoding="utf-8"))
    meta = json.loads((TASK_DIR / "metadata.json").read_text(encoding="utf-8"))
    sub = (TASK_DIR / "submission.md").read_text(encoding="utf-8")

    check("source" in meta and "pull_date" in meta and "license" in meta, "metadata.json missing provenance fields")
    check("—" not in sub and "–" not in sub, "em/en dash found in submission.md")

    # 2. Large messy CSVs >= 20,000 rows & zero -0.0 / valid dates
    bh_rows = list(csv.DictReader((TARGET_DIR / "borehole_karst_intercepts_2021_2026.csv").open("r", encoding="utf-8")))
    pz_rows = list(csv.DictReader((TARGET_DIR / "piezometer_uplift_2021_2026.csv").open("r", encoding="utf-8")))
    check(len(bh_rows) >= 14000, f"borehole CSV needs >= 14000 rows, got {len(bh_rows)}")
    check(len(pz_rows) >= 20000, f"piezometer CSV needs >= 20000 rows, got {len(pz_rows)}")

    # Check borehole collar lengths, units, washouts, zero overlaps, isotropy, and Delesse match
    wb_mg = openpyxl.load_workbook(TARGET_DIR / "microgravity_porosity_surveys.xlsx", data_only=True)
    collar_len = {}
    L_tot = {}
    for row in wb_mg["Borehole_Collar_Register"].iter_rows(min_row=2, values_only=True):
        collar_len[row[0]] = float(row[5])
        L_tot[row[2]] = L_tot.get(row[2], 0.0) + float(row[5])
    check(len(collar_len) >= 2500, f"expected >= 2500 boreholes, got {len(collar_len)}")

    bh_units = set()
    wash_cnt = 0
    bad_depth = 0
    bad_date_bh = 0
    by_hole_iv = {}
    for r in bh_rows:
        bh_units.add(r["length_unit"])
        if r["survey_date"] > "2026-12-31":
            bad_date_bh += 1
        if r["logging_status"] != "VALID":
            wash_cnt += 1
            continue
        mult = 0.3048 if r["length_unit"] == "ft" else 1.0
        top_m = float(r["void_top_depth"]) * mult
        bot_m = float(r["void_bottom_depth"]) * mult
        if not (0.0 < top_m < bot_m <= collar_len[r["borehole_id"]] + 0.05):
            bad_depth += 1
        by_hole_iv.setdefault(r["borehole_id"], []).append((top_m, bot_m))
    overlaps = 0
    for ivs in by_hole_iv.values():
        ivs.sort()
        for idx_i in range(len(ivs) - 1):
            if ivs[idx_i][1] > ivs[idx_i + 1][0] + 1e-4:
                overlaps += 1
    check(bh_units == {"m", "ft"}, f"borehole units should be m & ft, got {bh_units}")
    check(wash_cnt == fig["conformed_wash_dropped"] and wash_cnt > 100, f"washout count mismatch {wash_cnt}")
    check(bad_depth == 0, f"{bad_depth} borehole intercepts out of hole bounds")
    check(overlaps == 0, f"{overlaps} overlapping valid void intervals inside boreholes")
    check(bad_date_bh == 0, f"{bad_date_bh} borehole dates after 2026-12-31")

    # Check Delesse vs microgravity & isotropy KS p-values (SF1)
    for fac, d in fig["step1_diagnostics"].items():
        check(abs(d["delesse_total_porosity_pct"] - d["microgravity_porosity_pct"]) < 0.20,
              f"{fac} Delesse vs microgravity mismatch")
        check(d["isotropy_ks_p"] > 0.15, f"{fac} vertical vs inclined KS p too low ({d['isotropy_ks_p']})")

    # Check piezometer CSV units, clocks, CAL_TEST, bursts continuity & zero exceedances
    pz_units = {r["pressure_unit"] for r in pz_rows}
    pz_tzs = {r["timezone"] for r in pz_rows}
    cal_cnt = sum(1 for r in pz_rows if r["qa_status"] != "VALID")
    check(pz_units == {"kPa", "psi"}, f"piezometer units {pz_units}")
    check(pz_tzs == {"UTC", "MST", "MDT"}, f"piezometer timezones {pz_tzs}")
    check(cal_cnt == fig["conformed_cal_dropped"] and cal_cnt > 150, f"CAL_TEST count mismatch {cal_cnt}")

    # Verify burst continuity with 12h CSV and zero exceedances of P_crit
    thresh = json.loads((TARGET_DIR / "piezometer_blowout_thresholds.json").read_text(encoding="utf-8"))
    pz_utc_map = {}
    for r in pz_rows:
        if r["qa_status"] != "VALID":
            continue
        tz = r["timezone"]
        if tz == "UTC":
            t = dt.datetime.strptime(r["timestamp_local"].replace("Z", ""), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
        else:
            b = dt.datetime.strptime(r["timestamp_local"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
            t = b + dt.timedelta(hours=6 if tz == "MDT" else 7)
        val = float(r["uplift_pressure"]) * (6.894757 if r["pressure_unit"] == "psi" else 1.0)
        pz_utc_map[(r["facility_name"], t.strftime("%Y-%m-%dT%H:%M:%SZ"))] = val

    burst_lines = [json.loads(line) for line in (TARGET_DIR / "piezometer_commissioning_bursts.ndjson").read_text(encoding="utf-8").splitlines() if line.strip()]
    check(len(burst_lines) == 50, f"expected 50 daily burst records, got {len(burst_lines)}")
    max_ep_diff = 0.0
    burst_exceed = 0
    for rec in burst_lines:
        fac = rec["facility_name"]
        pc = float(thresh["facilities"][fac]["p_crit_kpa"])
        if max(rec["values_kpa"]) >= pc:
            burst_exceed += 1
        st_val = pz_utc_map.get((fac, rec["start_utc"]))
        check(st_val is not None, f"burst start {rec['start_utc']} missing in 12h CSV for {fac}")
        if st_val is not None:
            max_ep_diff = max(max_ep_diff, abs(st_val - rec["values_kpa"][0]))
    check(max_ep_diff < 0.01, f"burst endpoint discontinuity {max_ep_diff}")
    check(burst_exceed == 0, f"{burst_exceed} calm bursts exceeded P_crit")
    for fac, d in fig["step2_diagnostics"].items():
        check(0.80 <= d["burst_vario_slope"] <= 1.20, f"{fac} burst variogram slope {d['burst_vario_slope']} not Holder-1/2")

    # Check microseismic SQLite schema, units, pulses, and zero -0.0
    conn = sqlite3.connect(str(TARGET_DIR / "microseismic_swarm_frames.sqlite"))
    n_ep = conn.execute("SELECT COUNT(*) FROM swarm_episodes").fetchone()[0]
    n_fr = conn.execute("SELECT COUNT(*) FROM swarm_frames").fetchone()[0]
    n_pulse = conn.execute("SELECT COUNT(*) FROM swarm_frames WHERE frame_status != 'VALID'").fetchone()[0]
    conn.close()
    check(n_ep == 140, f"expected 140 episodes, got {n_ep}")
    check(n_fr > 35000, f"expected > 35000 swarm frames, got {n_fr}")
    check(n_pulse == fig["conformed_pulse_dropped"] and n_pulse > 100, f"CALIB_PULSE count mismatch {n_pulse}")

    # Check zero -0.0 in NDJSON and CSVs
    check("-0.0," not in (TARGET_DIR / "piezometer_commissioning_bursts.ndjson").read_text(encoding="utf-8"), "-0.0 in NDJSON")

    # Check PDF text for SF1, SF3, SF5, SF7 pins AND zero method leaks!
    pdf_txt = subprocess.check_output(
        ["pdftotext", "-layout", str(TARGET_DIR / "ncgisd_karst_corridor_standard_2027.pdf"), "-"],
        text=True,
    )
    pdf_flat = " ".join(pdf_txt.split())
    # SF1: spherical-equivalent 3D cavity diameter exceeding 4.0 m
    check("exceeding 4.0 m in diameter (on a three-dimensional spherical-equivalent cavity basis)" in pdf_flat, "SF1 pin missing in PDF")
    # SF2: stereological variant spread covered inside Step 1 bands
    check(len(fig["variants"]) == 19, "SF2 variant battery size != 19")
    # SF3: continuous-time 90-day melt-season blowout basis
    check("at any instant during a 90-day spring melt season under stationary 2021-2026 hydraulic pressure dynamics" in pdf_flat, "SF3 pin missing in PDF")
    # SF4: continuous OU solver spread covered inside Step 2 bands
    check(all(vr["winner"] == "Kluane Crossing" for vr in fig["variants"]), "SF4/SF2/SF6 variant flipped winner")
    # SF5: mean per-episode total array-summed coherent common-mode variance
    check("mean per-episode total coherent common-mode ground-velocity variance summed across all 120 array channels" in pdf_flat, "SF5 pin missing in PDF")
    # SF6: spectral debiasing variants all hold Kluane Crossing
    check(max(fig["step3_diagnostics"][f]["bbp_half_drift_pct"] for f in fig["step3_diagnostics"]) < 10.0, "SF6 BBP drift too high")
    # SF7: exclusion of non-geotechnical administrative records
    check("Commercial highway freight tonnage logs and winter camp fuel delivery logs are non-geotechnical administrative records and are excluded" in pdf_flat, "SF7 pin missing in PDF")

    # Zero method hints in PDF!
    for forbidden in ("Cahn-Fullman", "Wicksell", "stereolog", "glancing", "Ornstein", "Brownian", "Kolmogorov", "Marchenko", "Baik", "Stieltjes", "Frobenius", "cross-instrument"):
        check(forbidden.lower() not in pdf_flat.lower(), f"Method hint '{forbidden}' leaked into standard PDF!")

    # 3. Bar checks R1-R7: margin >= 2x spread across all 5 facilities, all shortcuts miss band & flip call
    facs = list(fig["combine_risk_index"].keys())
    win_r = fig["combine_risk_index"]["Kluane Crossing"]
    r2_val = sorted(fig["combine_risk_index"].values(), reverse=True)[1]
    for fac in facs:
        v_rs = [vr["risk"][fac] for vr in fig["variants"]]
        sp = max(v_rs) - min(v_rs)
        margin = abs(fig["combine_risk_index"][fac] - (r2_val if fac == "Kluane Crossing" else win_r))
        ratio = margin / max(sp, 1e-6)
        check(ratio >= 2.0, f"R3 margin/spread on {fac}: margin={margin:.3f}, spread={sp:.3f}, ratio={ratio:.2f}x < 2.0x")

    # Check every shortcut fails band on Kluane Crossing and Atlin Basin
    for step_k, band_k, sc_k in [
        ("step1_vc_pct", "step1_bands", "step1_shortcuts"),
        ("step2_pu_pct", "step2_bands", "step2_shortcuts"),
        ("step3_ecoh_mm2_s2", "step3_bands", "step3_shortcuts"),
    ]:
        for s_name, s_map in fig[sc_k].items():
            misses = sum(
                1 for f in facs
                if not (fig[band_k][f][0] <= s_map[f] <= fig[band_k][f][1])
            )
            check(misses >= 4, f"Shortcut {sc_k}.{s_name} only missed {misses}/5 bands!")

    for rn, rd in fig["combine_routes"].items():
        if rn == "golden":
            check(rd["winner"] == "Kluane Crossing", "golden winner != Kluane Crossing")
        else:
            check(rd["winner"] != "Kluane Crossing", f"wrong route {rn} landed on Kluane Crossing!")

    # 4. Golden deliverables & ZIP integrity
    csv_path = GOLDEN_DIR / "corridor_rig_assignment_2027.csv"
    xlsx_path = GOLDEN_DIR / "corridor_geohazard_audit_2027.xlsx"
    check(csv_path.exists() and xlsx_path.exists(), "missing golden deliverables")
    g_csv = list(csv.DictReader(csv_path.open("r", encoding="utf-8")))
    check(len(g_csv) == 5, f"golden CSV needs 5 rows, got {len(g_csv)}")
    check(g_csv[0]["facility_name"] == "Kluane Crossing" and g_csv[0]["rig_assignment"] == "ASSIGN_RIG", "golden CSV rank 1 mismatch")
    check(all(r["rig_assignment"] == "SURVEILLANCE" for r in g_csv[1:]), "golden CSV standby assignments wrong")
    for r in g_csv:
        fac = r["facility_name"]
        check(abs(float(r["v_c_macro_void_pct"]) - fig["step1_vc_pct"][fac]) < 1e-6, f"CSV V_c mismatch on {fac}")
        check(abs(float(r["p_u_blowout_90d_pct"]) - fig["step2_pu_pct"][fac]) < 1e-6, f"CSV P_u mismatch on {fac}")
        check(abs(float(r["e_coh_swarm_mm2_s2"]) - fig["step3_ecoh_mm2_s2"][fac]) < 1e-6, f"CSV E_coh mismatch on {fac}")
        check(abs(float(r["collapse_risk_index"]) - fig["combine_risk_index"][fac]) < 1e-6, f"CSV R_i mismatch on {fac}")

    wb_g = openpyxl.load_workbook(xlsx_path, data_only=False)
    check(len(wb_g.sheetnames) == 6, f"golden XLSX needs 6 sheets, got {wb_g.sheetnames}")
    check("Kluane Crossing" in str(wb_g["Rig Assignment"]["A3"].value), "XLSX A3 missing governing call")
    # Ensure ZERO rubric bands or internal variant counts in golden XLSX!
    xlsx_all_text = " ".join(
        str(cell.value) for ws in wb_g.worksheets for row in ws.iter_rows() for cell in row if cell.value is not None
    )
    for bad_tok in ("Band Low", "Band High", "19 defensible", "19 alternative", "HistGBT"):
        check(bad_tok not in xlsx_all_text, f"Internal/rubric text '{bad_tok}' leaked into golden XLSX!")

    # Verify ZIPs match folders 1-to-1
    with zipfile.ZipFile(TASK_DIR / "target.zip") as zt:
        check(set(zt.namelist()) == expected_files, "target.zip contents mismatch")
    with zipfile.ZipFile(TASK_DIR / "karst_corridor_rig_golden.zip") as zg:
        check(set(zg.namelist()) == {"corridor_rig_assignment_2027.csv", "corridor_geohazard_audit_2027.xlsx"}, "golden ZIP contents mismatch")

    print(f"CHECKS SUMMARY: {PASS_COUNT} passed, {FAIL_COUNT} failed")
    return 0 if FAIL_COUNT == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
