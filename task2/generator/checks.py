#!/usr/bin/env python3
"""task2 Architecture 3 checks.py: comprehensive build, bar-block (R1-R7), semantic-fork (SF1-SF12),
pinning, realism, mess-neutrality, distractor-invariance, and anti-leak checks.
"""
import csv
import json
import math
import os
import re
import sqlite3
import sys
import zipfile

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)
import core  # noqa: E402


def _read_pdf_text(path):
    r = PdfReader(path)
    return "\n".join(p.extract_text() or "" for p in r.pages)


def main():
    checks = []

    def check(tag, cond, detail=""):
        checks.append((tag, bool(cond), detail))
        status = "PASS" if cond else "FAIL"
        print(f"  {status}  {tag:<34s} {detail}")

    # --- BAR BLOCK R1 to R7 ---
    files = sorted(f for f in os.listdir(TARGET) if os.path.isfile(os.path.join(TARGET, f)))
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("R1_file_count_and_categories", len(files) >= 10 and len(exts) >= 4, f"{len(files)} files, {len(exts)} formats: {sorted(exts)}")

    csv1_rows = sum(1 for _ in open(os.path.join(TARGET, "aquitard_borehole_thermometry_2018_2026.csv"), encoding="utf-8")) - 1
    csv2_rows = sum(1 for _ in open(os.path.join(TARGET, "shallow_aquifer_well_chemistry_2021_2026.csv"), encoding="utf-8")) - 1
    csv3_rows = sum(1 for _ in open(os.path.join(TARGET, "eddy_covariance_30min_fluxes_2022_2026.csv"), encoding="utf-8")) - 1
    check("R2_two_large_messy_csvs", csv1_rows >= 20000 and csv2_rows >= 20000 and csv3_rows >= 9000, f"rows={csv1_rows}, {csv2_rows}, {csv3_rows}")

    distractors = ["compressor_acoustic_telemetry_log.txt", "patagonian_grazing_permit_schedule.xlsx"]
    check("R3_two_unlabelled_distractors", all(os.path.exists(os.path.join(TARGET, d)) for d in distractors), ", ".join(distractors))

    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    check("R4_metadata_provenance", bool(meta.get("as_of")) and bool(meta.get("source")) and bool(meta.get("license")) and len(meta.get("files", [])) == len(files),
          f"as_of={meta.get('as_of')}, files={len(meta.get('files', []))}")

    check("R5_third_native_formats", all(ext in exts for ext in (".sqlite", ".ndjson", ".json", ".xlsx", ".pdf")), "sqlite+ndjson+json+xlsx+pdf present")

    # R6: Zero forbidden method hints or em dashes inside governing PDF
    pdf_txt = _read_pdf_text(os.path.join(TARGET, "pampa_austral_storage_integrity_protocol_2027.pdf"))
    low_pdf = pdf_txt.lower()
    banned_hints = [
        "bredehoeft", "papadopulos", "coats-smith", "mobile-immobile", "clay lens", "immobile",
        "horst", "massman", "tau_c", "climate warming", "low-pass", "cospectr", "u*",
        "u-star", "lloyd-taylor", "michaelis", "crank-nicolson", "\u2014",
    ]
    found_hints = [h for h in banned_hints if h in low_pdf]
    check("R6_protocol_pdf_silent_HOW", not found_hints, f"banned_hits={found_hints}")

    # R7: ZIP mirrors target/ and golden/ cleanly
    with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as zt:
        zt_files = sorted(os.path.basename(i.filename) for i in zt.infolist() if not i.is_dir())
    with zipfile.ZipFile(os.path.join(TASK_DIR, "pampa_austral_integrity_golden.zip")) as zg:
        zg_files = sorted(i.filename for i in zg.infolist() if not i.is_dir())
    expected_gold = sorted([
        "pampa_austral_integrity_filing_2027.csv",
        "pampa_austral_containment_audit_2027.xlsx",
        "pampa_austral_integrity_briefing_2027.pptx",
    ])
    check("R7_zips_complete", zt_files == files and zg_files == expected_gold, f"target={len(zt_files)}, golden={len(zg_files)}")

    # --- SEMANTIC FORKS SF1 to SF12 & PINNING CONSTANTS ---
    check("SF1_tvd_20_225_pinned", "20 m to 225 m" in pdf_txt and "cosine" in low_pdf, "SF1: 20-225 m TVD + cosine projection")
    check("SF2_upward_positive_pinned", "positive" in low_pdf and "upward" in low_pdf and "mm/yr" in pdf_txt, "SF2: upward positive mm/yr")
    check("SF3_sector_weights_pinned", all(tok in pdf_txt for tok in ("0.30", "0.45", "0.25", "4.184")), "SF3: weights 0.30/0.45/0.25 + 4.184 MJ/m3K")

    # SF4: Verify 2015-2026 50 cm soil probe 1:1 coupling in SQLite
    conn = sqlite3.connect(os.path.join(TARGET, "magallanes_meteorology_1945_2026.sqlite"))
    ann_rows = conn.execute("""
        SELECT substr(obs_date, 1, 4) AS yr, AVG(air_temperature_2m_c), AVG(soil_temperature_50cm_c), COUNT(*)
        FROM daily_weather_obs
        GROUP BY yr ORDER BY yr
    """).fetchall()
    conn.close()
    soil_pairs = [(a, s) for _, a, s, _ in ann_rows if s is not None]
    air_v = np.array([p[0] for p in soil_pairs])
    soil_v = np.array([p[1] for p in soil_pairs])
    slope_sa, intercept_sa = np.polyfit(air_v, soil_v, 1)
    mean_off = float(np.mean(soil_v - air_v))
    check("SF4_soil_probe_coupling_1to1", len(ann_rows) == 82 and len(soil_pairs) == 12 and abs(slope_sa - 1.0) < 0.05 and abs(mean_off - 1.35) < 0.05,
          f"SF4: yrs={len(ann_rows)}, overlap={len(soil_pairs)}, slope={slope_sa:.4f}, offset={mean_off:.3f} C")

    # SF5: Upgradient BG-01/BG-02 excess Cl background = 42.0 mg/L & 35.453 pinned
    bg_cls = []
    units_w = set()
    wch_ids = set()
    wch_rows = 0
    cl_clip42 = 0
    with open(os.path.join(TARGET, "shallow_aquifer_well_chemistry_2021_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            wch_rows += 1
            wch_ids.add(row["sample_id"])
            if row["analyte"] == "Cl":
                units_w.add(row["unit"])
                v = float(row["result_value"])
                if row["unit"] == "meq/L":
                    v *= 35.453
                if row["well_id"].startswith("BG-"):
                    bg_cls.append(v)
                elif abs(v - 42.0) < 1e-4:
                    cl_clip42 += 1
    check("SF5_excess_cl_background_pinned", "35.453" in pdf_txt and "upgradient" in low_pdf and units_w == {"mg/L", "meq/L"} and abs(np.mean(bg_cls) - 42.0) < 0.05,
          f"SF5: BG_mean={np.mean(bg_cls):.3f} mg/L, units={sorted(units_w)}")

    # SF6: Fault plane 30,000 m^2 and bulk core total porosity 0.32
    wb_aq = openpyxl.load_workbook(os.path.join(TARGET, "aquifer_hydrogeology_and_cores.xlsx"), data_only=True)
    ws_core = wb_aq["Bulk_Core_Porewater"]
    pors = [float(r[5]) for r in ws_core.iter_rows(min_row=2, values_only=True)]
    check("SF6_fault_plane_and_core_porosity", "30,000" in pdf_txt and len(pors) == 36 and abs(np.mean(pors) - 0.32) < 0.002,
          f"SF6: n_cores={len(pors)}, mean_por={np.mean(pors):.4f}")

    # SF7: Step 2 14-variant spread tight on Jbrine_2027
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    check("SF7_step2_14variant_tightness", figs["diagnostics"]["s2_spread"] < 6.0 and figs["graded_figures"]["Jbrine_2027"]["golden"] > 160.0,
          f"SF7: spread={figs['diagnostics']['s2_spread']:.3f} t/yr")

    # SF8: Surface dome footprint 5.5/7.0/5.5 = 18.0 km^2 and CO2 molar conversion 3.802464
    tmeta = json.load(open(os.path.join(TARGET, "surface_tower_metadata.json"), encoding="utf-8"))
    dome_area = sum(t["footprint_area_km2"] for t in tmeta["towers"])
    check("SF8_surface_footprint_and_co2_factor", "18.0" in pdf_txt and "3.802464" in pdf_txt and abs(dome_area - 18.0) < 1e-6,
          f"SF8: dome_area={dome_area} km^2")

    # SF9 & SF10: Step 3 14-variant spread tight across respiration forms & u* filters
    check("SF9_step3_respiration_robustness", figs["diagnostics"]["s3_spread"] < 2.0, f"SF9: spread={figs['diagnostics']['s3_spread']:.3f} t/day")
    nd_lines = [json.loads(l) for l in open(os.path.join(TARGET, "tower_cospectral_band_summaries.ndjson"), encoding="utf-8") if l.strip()]
    check("SF10_cospectral_ndjson_complete", len(nd_lines) == 192 and figs["diagnostics"]["s3_f_wind_gold"] < 2.0,
          f"SF10: ndjson_rows={len(nd_lines)}, F_wind={figs['diagnostics']['s3_f_wind_gold']:.3f}")

    # SF11: Threshold bands and Omega pinned with >= 2.0x full-spread margin (>= 4.0x half-spread)
    om = figs["combine"]["Omega"]
    om_sp = figs["combine"]["Omega_spread"]
    check("SF11_thresholds_and_margins", all(tok in pdf_txt for tok in ("35.0", "105.0", "110.0", "220.0", "18.0", "38.0", "1.30", "1.85"))
          and min(om - 1.30, 1.85 - om) / om_sp >= 2.0,
          f"SF11: Omega={om:.4f}, margin_ratio={min(om - 1.30, 1.85 - om) / om_sp:.2f}x")

    # SF12: UTC clock alignment, mixed CLST/UTC harmonization, zero duplicate slots, Austral summer T_soil, zero clip walls
    import datetime as _dt
    ec_units, ec_tzs = set(), set()
    ec_ids, ec_slots = set(), set()
    ec_rows = 0
    jan_t, jul_t = [], []
    day_hrs_clst = []
    wind_clips = 0
    with open(os.path.join(TARGET, "eddy_covariance_30min_fluxes_2022_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ec_rows += 1
            ec_units.add(row["flux_unit"])
            ec_tzs.add(row["clock_zone"])
            ec_ids.add(row["interval_id"])
            ts_loc = _dt.datetime.fromisoformat(row["timestamp_local"])
            ts_utc = ts_loc + _dt.timedelta(hours=3) if row["clock_zone"] == "CLST_UTC-3" else ts_loc
            ts_clst = ts_utc - _dt.timedelta(hours=3)
            ec_slots.add((ts_utc, row["tower_id"]))
            if ts_clst.month == 1:
                jan_t.append(float(row["soil_temperature_c"]))
            elif ts_clst.month == 7:
                jul_t.append(float(row["soil_temperature_c"]))
            if float(row["par_umol_m2_s"]) > 10.0:
                day_hrs_clst.append(ts_clst.hour + ts_clst.minute / 60.0)
            u_v = float(row["wind_speed_ms"])
            if u_v <= 1.2001 or u_v >= 19.9999:
                wind_clips += 1
    check("SF12_timezone_and_flux_units", "UTC" in pdf_txt and ec_units == {"umol_CO2_m2_s", "mg_CO2_m2_s"} and ec_tzs == {"UTC", "CLST_UTC-3"},
          f"SF12: units={sorted(ec_units)}, tzs={sorted(ec_tzs)}")

    # --- MESS NEUTRALITY & REALISM SWEEP ---
    # Borehole degF/degC + inclination TVD recovery + zero ID collisions
    wb_lith = openpyxl.load_workbook(os.path.join(TARGET, "core_lithology_thermal_properties.xlsx"), data_only=True)
    inc_map = {r[0]: float(r[5]) for r in wb_lith["Borehole_Survey"].iter_rows(min_row=2, values_only=True)}
    tvds = set()
    bh_units = set()
    bh_ids_all = set()
    bh_ids_sample = []
    bh_rows = 0
    with open(os.path.join(TARGET, "aquitard_borehole_thermometry_2018_2026.csv"), encoding="utf-8") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            bh_rows += 1
            bh_units.add(row["temperature_unit"])
            bh_ids_all.add(row["log_id"])
            tvd = round(float(row["measured_depth_m"]) * math.cos(math.radians(inc_map[row["borehole_id"]])), 1)
            tvds.add(tvd)
            if i < 20:
                bh_ids_sample.append(row["log_id"])
    check("MESS_step1_degF_and_tvd_recovery", bh_units == {"degC", "degF"} and len(tvds) == 51 and min(tvds) == 21.0 and max(tvds) == 221.0,
          f"units={sorted(bh_units)}, n_tvd={len(tvds)}, range=[{min(tvds)}, {max(tvds)}]")
    check("REALISM_zero_id_collisions", len(bh_ids_all) == bh_rows and len(wch_ids) == wch_rows and len(ec_ids) == ec_rows,
          f"bh={len(bh_ids_all)}/{bh_rows}, wch={len(wch_ids)}/{wch_rows}, ec={len(ec_ids)}/{ec_rows}")
    check("REALISM_ec_unique_clst_austral", len(ec_slots) == ec_rows and (np.mean(jan_t) - np.mean(jul_t)) > 8.0 and 11.0 <= np.mean(day_hrs_clst) <= 15.0,
          f"unique_slots={len(ec_slots)}/{ec_rows}, Jan-Jul={np.mean(jan_t) - np.mean(jul_t):.2f} C, mean_day_CLST={np.mean(day_hrs_clst):.2f} h")
    check("REALISM_no_hard_clip_walls", cl_clip42 == 0 and wind_clips == 0,
          f"cl_at_42={cl_clip42}, wind_at_wall={wind_clips}")
    check("REALISM_non_sequential_ids", len(set(bh_ids_sample)) == 20 and not any(re.search(r"0001$", x) for x in bh_ids_sample),
          f"sample={bh_ids_sample[:3]}")

    # No dates after as_of across text/CSV/JSON files in target/
    late_dates = []
    asof = meta["as_of"]
    for fn in files:
        if fn.endswith((".csv", ".json", ".ndjson", ".txt")):
            txt = open(os.path.join(TARGET, fn), encoding="utf-8", errors="ignore").read()
            for m in re.finditer(r"\b(20\d\d-\d\d-\d\d)\b", txt):
                if m.group(1) > asof:
                    late_dates.append((fn, m.group(1)))
                    break
    check("REALISM_no_dates_after_as_of", not late_dates, f"late={late_dates}")

    # Distractor deletion invariance: neither distractor contains any compliance ID or metric
    log_txt = open(os.path.join(TARGET, "compressor_acoustic_telemetry_log.txt"), encoding="utf-8").read()
    check("DISTRACTOR_isolation", "BH-N01" not in log_txt and "MW-01" not in log_txt and "EC-North" not in log_txt,
          "acoustic log isolated from barrier assets")

    # No tau_c leak in tower metadata JSON
    tmeta_txt = json.dumps(tmeta).lower()
    check("NO_LEAK_tower_metadata", "tau" not in tmeta_txt and "attenuat" not in tmeta_txt and "low-pass" not in tmeta_txt,
          "zero tau_c or attenuation vocabulary in surface_tower_metadata.json")

    # No em dashes in submission.md or prompt.txt
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prm_txt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()
    check("STYLE_no_em_dash_or_bad_prompt", "\u2014" not in sub_txt and "\u2014" not in prm_txt and "&" not in prm_txt and prm_txt.isascii(),
          f"prompt_len={len(prm_txt.strip())} chars")

    # No markdown tables in submission.md
    has_md_tbl = bool(re.search(r"^\s*\|.*\|\s*$", sub_txt, re.M))
    check("STYLE_no_md_tables_in_submission", not has_md_tbl, "prose & bullets only")

    # Multi-seed stability check (fast_only across 3 seeds)
    calls = []
    for sd in [(302711, 302722, 302733), (402711, 402722, 402733), (502711, 502722, 502733)]:
        a1 = core.simulate_and_solve_step1(sd[0], fast_only=True)
        a2 = core.simulate_and_solve_step2(sd[1], fast_only=True)
        a3 = core.simulate_and_solve_step3(sd[2], fast_only=True)
        v1, v2, v3 = a1["golden"]["Basin"], a2["golden"]["J_2027"], a3["golden"]["Dome"]
        om_s = core.compute_omega(v1, v2, v3)
        ok_s = (35.0 <= v1 < 105.0) and (110.0 <= v2 < 220.0) and (18.0 <= v3 < 38.0) and (1.30 <= om_s < 1.85)
        calls.append(ok_s)
    check("STABILITY_3_independent_seeds", all(calls), f"3/3 seeds hold Tier 2")

    n_fail = sum(1 for _, ok, _ in checks if not ok)
    print(f"\nCHECKS SUMMARY: {len(checks)} checks, {n_fail} FAIL")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
