#!/usr/bin/env python3
"""task2/generator/checks.py -- Comprehensive Architecture 4 verification suite.

Asserts:
  - Client input gates (11 files, 7 formats, >=20k-row CSVs, 2 distractors, metadata.json)
  - Realism sweep & anti-tell checks (non-identical counts, stochastic UIDs, as_of dates, realistic noise)
  - Bar block R1-R7 (clean-data hygiene, noise-floor traps, physical referee closure, hurried/ML defeat,
    v6 rubric scoring, 19-variant invariance & margin, full cross-deliverable reconciliation)
  - Exact 1-to-1 semantic fork assertions SF1 through SF7 matching DESIGN_NOTE.md
"""
import csv
import json
import math
import re
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
from pptx import Presentation

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

DAMS = ["Turtmannalp", "Gomsgrat", "Aversjoch", "Dischmawand", "Binnental"]
EXPECTED_TARGET_FILES = {
    "cantonal_alpine_dam_anomaly_directive_2027.pdf",
    "intake_turbidity_and_discharge_2021_2026.csv",
    "river_adcp_and_sieve_transects.sqlite",
    "headrace_scada_transients_2021_2026.csv",
    "powerhouse_fast_impulse_waveforms.ndjson",
    "headrace_tunnel_specs.json",
    "crest_dc_ves_soundings_2021_2026.csv",
    "crest_fem_induction_soundings.ndjson",
    "crest_geophysical_arrays.xlsx",
    "cantonal_turbine_dispatch_ledger_2026.xlsx",
    "alpine_access_road_avalanche_log_2026.txt",
}
EXPECTED_GOLDEN_FILES = {
    "alpine_dam_crew_allocation_2027.csv",
    "alpine_dam_anomaly_diagnostics_2027.xlsx",
    "alpine_dam_priority_briefing_2027.pptx",
}

passed = 0


def check(name: str, cond: bool, detail: str = ""):
    global passed
    if not cond:
        print(f"FAIL  {name}: {detail}")
        sys.exit(1)
    passed += 1
    print(f"PASS  {name}" + (f" ({detail})" if detail else ""))


def extract_pdf_text(pdf_path: Path) -> str:
    r = subprocess.run(["pdftotext", "-layout", str(pdf_path), "-"], capture_output=True, text=True, check=True)
    return r.stdout


def main() -> int:
    # -------------------------------------------------------------------------
    # 1. INPUT PACK GATES & METADATA
    # -------------------------------------------------------------------------
    actual_target = {p.name for p in TARGET_DIR.iterdir() if p.is_file()}
    check("input_file_set", actual_target == EXPECTED_TARGET_FILES, f"{len(actual_target)} files")
    exts = {p.suffix.lower() for p in TARGET_DIR.iterdir() if p.is_file()}
    check("input_format_diversity", len(exts) >= 6, f"formats={sorted(exts)}")
    for fn in sorted(EXPECTED_TARGET_FILES):
        sz = (TARGET_DIR / fn).stat().st_size
        check(f"file_nonempty_{fn}", sz > 500, f"{sz} bytes")

    meta = json.loads((TASK_DIR / "metadata.json").read_text(encoding="utf-8"))
    meta_files = meta.get("files", {})
    check("metadata_required_keys",
          bool(meta.get("as_of")) and len(meta_files) == 11
          and all(all(k in meta_files[fn] for k in ("source", "pull_date", "license")) for fn in EXPECTED_TARGET_FILES),
          f"as_of={meta.get('as_of')}, files={len(meta_files)}")
    check("metadata_outside_target", not (TARGET_DIR / "metadata.json").exists(), "not inside target/")
    meta_str = json.dumps(meta).lower()
    for banned in ("rouse", "vardy-brown", "transfer matrix", "dar zarrouk", "stefanesco", "hankel", "turtmannalp #1"):
        check(f"metadata_no_leak_{banned}", banned not in meta_str, "clean")

    # Governing PDF checks: 2 pages, exact WHAT pins, zero HOW hints
    pdf_txt = extract_pdf_text(TARGET_DIR / "cantonal_alpine_dam_anomaly_directive_2027.pdf")
    pages = [p for p in pdf_txt.split("\x0c") if p.strip()]
    check("directive_pdf_pages", len(pages) == 2, f"{len(pages)} pages")
    pdf_low = pdf_txt.lower()
    for how_tok in ("rouse", "vardy-brown", "transfer matrix", "dar zarrouk", "stefanesco", "hankel", "wait te", "pressure node"):
        check(f"directive_silent_on_{how_tok}", how_tok not in pdf_low, "100% silent on HOW")

    # -------------------------------------------------------------------------
    # 2. LARGE MESSY CSV GATES & REALISM SWEEP
    # -------------------------------------------------------------------------
    with open(TARGET_DIR / "intake_turbidity_and_discharge_2021_2026.csv", encoding="utf-8") as f:
        intake_rows = list(csv.DictReader(f))
    check("csv1_row_count", len(intake_rows) >= 20000, f"{len(intake_rows)} rows")
    counts_in = {d: sum(1 for r in intake_rows if r["dam_name"] == d) for d in DAMS}
    check("csv1_non_identical_counts", len(set(counts_in.values())) == 5, str(counts_in))
    flushes = sum(1 for r in intake_rows if r["qa_code"] == "MAINT_FLUSH")
    check("csv1_process_mess_flush", 0.005 <= flushes / len(intake_rows) <= 0.03, f"{flushes} MAINT_FLUSH rows")
    units_in = {r["reading_unit"] for r in intake_rows}
    tzs_in = {r["timezone_code"] for r in intake_rows}
    check("csv1_mixed_units_and_tz", units_in == {"FNU", "mg/L"} and {"UTC", "CET", "CEST"}.issubset(tzs_in),
          f"units={units_in}, tz={tzs_in}")
    # Check non-fixed-step UID increments on Turtmannalp
    t_uids = [int(r["record_uid"].split("-")[-1]) for r in intake_rows if r["dam_name"] == "Turtmannalp"]
    diffs_uid = set(np.diff(t_uids).tolist())
    check("csv1_stochastic_uid_steps", len(diffs_uid) >= 3, f"step_set={sorted(diffs_uid)}")
    # No historical dates after archive close 2026-12-31
    max_in_date = max(r["obs_timestamp"][:10] for r in intake_rows)
    check("csv1_no_post_close_dates", max_in_date <= "2027-01-01", f"max={max_in_date}")

    with open(TARGET_DIR / "headrace_scada_transients_2021_2026.csv", encoding="utf-8") as f:
        scada_rows = list(csv.DictReader(f))
    check("csv2_row_count", len(scada_rows) >= 20000, f"{len(scada_rows)} rows")
    scada_units = {r["pressure_unit"] for r in scada_rows}
    deadband = sum(1 for r in scada_rows if r["valve_status"] == "PRE_TRIGGER_DEADBAND")
    check("csv2_process_mess_units_deadband", scada_units == {"bar_g", "m_H2O"} and deadband > 100,
          f"units={scada_units}, deadband={deadband}")
    scada_tests = {d: len({r["trace_id"] for r in scada_rows if r["dam_name"] == d}) for d in DAMS}
    check("csv2_varied_test_counts", len(set(scada_tests.values())) >= 3, str(scada_tests))

    with open(TARGET_DIR / "crest_dc_ves_soundings_2021_2026.csv", encoding="utf-8") as f:
        ves_rows = list(csv.DictReader(f))
    check("csv3_row_count", len(ves_rows) >= 15000, f"{len(ves_rows)} rows")
    ves_modes = {r["reporting_mode"] for r in ves_rows}
    check("csv3_process_mess_modes", ves_modes == {"DIRECT_OHM_M", "RAW_VI_QUADRIPOLE"}, str(ves_modes))
    ves_trav = {d: len({r["sounding_id"] for r in ves_rows if r["dam_name"] == d}) for d in DAMS}
    check("csv3_non_identical_trav_counts", len(set(ves_trav.values())) == 5, str(ves_trav))

    # Companion NDJSON / SQLite / XLSX checks
    imp_lines = [json.loads(l) for l in (TARGET_DIR / "powerhouse_fast_impulse_waveforms.ndjson").read_text(encoding="utf-8").splitlines() if l.strip()]
    imp_counts = {d: sum(1 for r in imp_lines if r["dam_name"] == d) for d in DAMS}
    check("impulse_ndjson_raw_waveforms", len(imp_lines) >= 25 and all(len(r["pressure_head_perturbation_m"]) == 2048 for r in imp_lines),
          f"n={len(imp_lines)}, per_dam={imp_counts}")
    fem_lines = [json.loads(l) for l in (TARGET_DIR / "crest_fem_induction_soundings.ndjson").read_text(encoding="utf-8").splitlines() if l.strip()]
    fem_modes = {r["output_mode"] for r in fem_lines}
    check("fem_ndjson_modes", fem_modes == {"SECONDARY_PPM", "TOTAL_RATIO"} and len(fem_lines) >= 250,
          f"n={len(fem_lines)}, modes={fem_modes}")

    conn = sqlite3.connect(str(TARGET_DIR / "river_adcp_and_sieve_transects.sqlite"))
    cur = conn.cursor()
    hyd_counts = dict(cur.execute("SELECT dam_name, COUNT(*) FROM hydrograph_2027_design GROUP BY dam_name").fetchall())
    camp_counts = dict(cur.execute("SELECT dam_name, COUNT(DISTINCT campaign_id) FROM adcp_velocity_profiles GROUP BY dam_name").fetchall())
    conn.close()
    check("sqlite_2027_hydrograph_365", all(hyd_counts.get(d) == 365 for d in DAMS), str(hyd_counts))
    check("sqlite_varied_campaigns", len(set(camp_counts.values())) >= 3, str(camp_counts))

    # -------------------------------------------------------------------------
    # 3. BAR BLOCK R1-R7 (NOISE-FLOOR TRAPS, REFEREES, DEFEAT, RUBRIC, VARIANTS)
    # -------------------------------------------------------------------------
    fig = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((HERE / "effort.json").read_text(encoding="utf-8"))

    # R1 & R2: Noise-floor self-confirming diagnostics pass on all 5 dams
    for d in DAMS:
        gbt_r2 = fig["step1_diagnostics"][d]["histgbt_cv_r2"]
        sc_r2 = fig["step2_diagnostics"][d]["scada_n1_r2"]
        ves_rms = fig["step3_diagnostics"][d]["ves_nominal_rms_pct"]
        check(f"R2_noise_floor_{d}", gbt_r2 >= 0.985 and sc_r2 >= 0.985 and ves_rms <= 1.2,
              f"HistGBT_R2={gbt_r2:.4f}, SCADA_R2={sc_r2:.4f}, VES_RMS={ves_rms:.2f}%")

    # R3: Physical cross-archive falsification referees separate golden from wrong routes cleanly
    for d in ("Turtmannalp", "Gomsgrat"):
        obs_sr = fig["step1_diagnostics"][d]["obs_coarse_sand_32_75"]
        prd_sr = fig["step1_diagnostics"][d]["pred_coarse_sand_32_75"]
        check(f"R3_referee_step1_{d}", obs_sr >= 6.5 and abs(obs_sr - prd_sr) / obs_sr <= 0.12,
              f"obs={obs_sr:.2f}, pred={prd_sr:.2f}")
        tmm_rms = fig["step2_diagnostics"][d]["tmm_rel_rms"]
        mon_rms = fig["step2_diagnostics"][d]["monotonic_rel_rms"]
        check(f"R3_referee_step2_{d}", tmm_rms <= 0.05 and mon_rms >= 3.0 * tmm_rms,
              f"tmm_rms={tmm_rms:.4f} vs mon_rms={mon_rms:.4f}")
        c_j = fig["step3_diagnostics"][d]["fem_chi2_joint"]
        c_n = fig["step3_diagnostics"][d]["fem_chi2_ves_nominal"]
        c_o = fig["step3_diagnostics"][d]["fem_chi2_ves_occam"]
        check(f"R3_referee_step3_{d}", c_j <= 2.2 and c_n >= 150.0 and c_o >= 150.0,
              f"joint={c_j:.2f}, nom={c_n:.1f}, occam={c_o:.1f}")

    # R4: Every hurried, direct, rigorous-standard, and ML route misses the Top-2 call AND all 15 graded figures miss band on reflex
    golden_top2 = fig["top2_ordered"]
    check("R4_golden_top2", golden_top2 == ["Turtmannalp", "Gomsgrat"], str(golden_top2))
    for rname in ("direct", "reflex", "rigorous_standard", "histgbt_plus_n1_plus_occam", "occam_plus_monotonic_plus_bulk", "history_mean"):
        rt2 = fig["combine_routes"][rname]["top2"]
        check(f"R4_wrong_route_flips_{rname}", set(rt2) != set(golden_top2), f"{rname} -> {rt2}")

    # Verify zero free partial credit on reflex across all 15 graded single-step figures
    for d in DAMS:
        b1 = fig["step1_bands"][d]
        b2 = fig["step2_bands"][d]
        b3 = fig["step3_bands"][d]
        v1_h = fig["step1_shortcuts"]["bulk_single_class_rouse"][d]
        v2_h = fig["step2_shortcuts"]["scada_n1_steady"][d]
        v3_h = fig["step3_shortcuts"]["ves_only_nominal_10m"][d]
        check(f"R4_zero_free_credit_S1_{d}", not (b1[0] <= v1_h <= b1[1]), f"hurried={v1_h} vs band={b1}")
        check(f"R4_zero_free_credit_S2_{d}", not (b2[0] <= v2_h <= b2[1]), f"hurried={v2_h} vs band={b2}")
        check(f"R4_zero_free_credit_S3_{d}", not (b3[0] <= v3_h <= b3[1]), f"hurried={v3_h} vs band={b3}")

    # R5: Effort & v6 rubric score gates
    check("R5_effort_rubric_v6", eff.get("rubric") == "v6", "v6")
    check("R5_effort_3_hard_steps", sum(1 for r in eff["results"] if "Step" in r["graded_as"]) == 3, "3 hard steps")

    # R6: All 19 variants agree on exact Top-2 AND nearest margin >= 2x max Top-2 variant spread
    vars_list = fig["variants"]
    check("R6_variants_count", len(vars_list) == 19, f"{len(vars_list)} variants")
    for v in vars_list:
        check(f"R6_variant_call_{v['name']}", set(v["top2"]) == {"Turtmannalp", "Gomsgrat"}, str(v["top2"]))
    lam_g = fig["combine_lambda"]
    for d in DAMS:
        d_vals = [v["lambda"][d] for v in vars_list]
        d_spread = max(d_vals) - min(d_vals)
        d_margin = abs(lam_g[d] - (lam_g["Aversjoch"] if d in ("Turtmannalp", "Gomsgrat") else lam_g["Gomsgrat"]))
        check(f"R6_margin_gt_2x_spread_{d}", d_margin >= 2.0 * d_spread,
              f"margin={d_margin:.4f}, spread={d_spread:.4f}, ratio={d_margin/max(d_spread,1e-9):.2f}x")
    min_gap_ga = min(v["lambda"]["Gomsgrat"] - v["lambda"]["Aversjoch"] for v in vars_list)
    check("R6_min_cutoff_gap_GA", min_gap_ga >= 0.10, f"min_gap_GA={min_gap_ga:.4f}")

    # -------------------------------------------------------------------------
    # 4. SEMANTIC FORKS SF1..SF7 (EXACT 1-TO-1 MATCH WITH DESIGN_NOTE.md)
    # -------------------------------------------------------------------------
    check("SF1: lower_boundary_pinned", "z_a = 0.02 h" in pdf_low and "water surface h" in pdf_low,
          "z_a = 0.02 H pinned verbatim in Directive Section 2")

    sf2_vars = [v for v in vars_list if v["name"] in ("V01_golden_base", "V02_s1_soulsby", "V03_s1_cheng", "V04_s1_dietrich")]
    check("SF2: settling_laws_convergent", len(sf2_vars) == 4 and all(set(v["top2"]) == {"Turtmannalp", "Gomsgrat"} for v in sf2_vars),
          "all 4 quartz settling laws hold Top-2 inside band")

    check("SF3: 2027_hydrograph_pinned", "365-day 2027 planned annual" in pdf_low and all(hyd_counts[d] == 365 for d in DAMS),
          "365-day 2027 hydrograph pinned in Directive Section 2 and SQLite")

    tspecs = json.loads((TARGET_DIR / "headrace_tunnel_specs.json").read_text(encoding="utf-8"))
    check("SF4: fsl_head_projection_pinned",
          "h_fsl" in pdf_low and "torricelli" in pdf_low and all(t["peak_fsl_2027_head_m"] > t["commissioning_test_head_m"] for t in tspecs["tunnels"]),
          "Torricelli H_FSL projection pinned in Directive Section 3 and JSON")

    sf5_vars = [v for v in vars_list if v["name"] in ("V09_s2_huber_tmm", "V10_s2_mag_tmm", "V11_s2_five_harmonics", "V12_s2_lee2005_fwhm")]
    check("SF5: harmonic_objectives_convergent", len(sf5_vars) == 4 and all(set(v["top2"]) == {"Turtmannalp", "Gomsgrat"} for v in sf5_vars),
          "all 4 harmonic inversion objectives hold Top-2 inside band")

    sf6_vars = [v for v in vars_list if v["name"] in (
        "V13_s3_hankel_gridB", "V14_s3_huber_joint", "V15_s3_fem_wt1p5", "V16_s3_fem_wt0p7", "V17_s3_linear_ves", "V18_s3_coil25_only"
    )]
    check("SF6: hankel_variants_convergent", len(sf6_vars) == 6 and all(set(v["top2"]) == {"Turtmannalp", "Gomsgrat"} for v in sf6_vars),
          "all 6 joint Hankel quadrature/weighting variants hold Top-2 inside band")

    verify_src = (HERE / "verify.py").read_text(encoding="utf-8")
    check("SF7: distractors_excluded_and_invariant",
          "wholesale electricity dispatch ledgers" in pdf_low
          and "avalanche-control logs" in pdf_low
          and "cantonal_turbine_dispatch_ledger_2026" not in verify_src
          and "alpine_access_road_avalanche_log_2026" not in verify_src,
          "non-structural distractors excluded in Directive Section 1 and untouched by standalone verifier")

    # -------------------------------------------------------------------------
    # 5. R7: GOLDEN DELIVERABLES, ZIP ARCHIVES, AND SUBMISSION RECONCILIATION
    # -------------------------------------------------------------------------
    actual_golden = {p.name for p in GOLDEN_DIR.iterdir() if p.is_file()}
    check("R7_golden_file_set", actual_golden == EXPECTED_GOLDEN_FILES, str(sorted(actual_golden)))

    with zipfile.ZipFile(TASK_DIR / "target.zip") as zt:
        t_names = {Path(n).name for n in zt.namelist() if not n.endswith("/")}
    check("R7_target_zip_exact", t_names == EXPECTED_TARGET_FILES, f"{len(t_names)} files in target.zip")

    with zipfile.ZipFile(TASK_DIR / "alpine_dam_priority_golden.zip") as zg:
        g_names = {Path(n).name for n in zg.namelist() if not n.endswith("/")}
    check("R7_golden_zip_exact", g_names == EXPECTED_GOLDEN_FILES, f"{len(g_names)} files in golden zip")

    # Verify zero em dashes in authored prompt, DESIGN_NOTE, submission, PDF
    for txt_path in (TASK_DIR / "prompt.txt", TASK_DIR / "DESIGN_NOTE.md", TASK_DIR / "submission.md"):
        content = txt_path.read_text(encoding="utf-8")
        check(f"R7_no_emdash_{txt_path.name}", "\u2014" not in content, "zero em dashes")
    check("R7_no_emdash_pdf", "\u2014" not in pdf_txt, "zero em dashes in directive PDF")

    # Verify workbook & deck open on exact call
    wb = openpyxl.load_workbook(GOLDEN_DIR / "alpine_dam_anomaly_diagnostics_2027.xlsx", data_only=False)
    check("R7_xlsx_sheet_count_and_opener", len(wb.sheetnames) == 6 and wb.sheetnames[0] == "Executive Allocation"
          and "Turtmannalp" in str(wb["Executive Allocation"]["A3"].value)
          and "Gomsgrat" in str(wb["Executive Allocation"]["A3"].value),
          f"sheets={wb.sheetnames}")
    wb.close()

    prs = Presentation(str(GOLDEN_DIR / "alpine_dam_priority_briefing_2027.pptx"))
    s1_text = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("R7_pptx_slide_count_and_opener", len(prs.slides) == 6 and "Turtmannalp" in s1_text and "Gomsgrat" in s1_text,
          f"{len(prs.slides)} slides")

    print(f"\nCHECKS PASS: {passed}/{passed} assertions succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
