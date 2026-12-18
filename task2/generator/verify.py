#!/usr/bin/env python3
"""
task2 (Architecture 6, v6) - Standalone Independent Verifier
Imports NEITHER core.py NOR build.py. Reads ONLY task2/target/ raw files from disk,
executes Layer-1 standardization (including natural (facility_code, utc_timestamp) joins
across independent silica XLSX and NEM dispatch TSV) + Step 1 (hydrological baseline OLS) +
Step 2 (proximal 2SLS outcome bridge) + Step 3 (Bang-Robins linear ICE g-formula)
+ Section 5 compliance inequality, and asserts exact agreement with
task2/golden/corridor_curtailment_schedule_2027.csv and task2/generator/figures.json.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import openpyxl
from scipy import linalg

TASK_DIR = Path(__file__).resolve().parents[1]
TARGET_DIR = TASK_DIR / "target"
GOLDEN_CSV = TASK_DIR / "golden" / "corridor_curtailment_schedule_2027.csv"
FIGURES_JSON = TASK_DIR / "generator" / "figures.json"

LB_TO_KG = 0.45359237
SHIFTS_PER_YR = 730.0
NOTCHES = [(0.0, "0% Cap"), (10.0, "10% Cap"), (20.0, "20% Cap"), (30.0, "30% Cap"), (40.0, "40% Cap"), (50.0, "50% Cap")]


def parse_utc(ts_str: str, tz: str) -> dt.datetime:
    d = dt.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
    if tz == "AEDT":
        return d - dt.timedelta(hours=11)
    if tz == "AEST":
        return d - dt.timedelta(hours=10)
    return d


def pick_notch(d_amb: float, f0: float, r_res: float, l_cap: float) -> str:
    r = r_res / 100.0
    for pct, label in NOTCHES:
        l_net = r * (d_amb + (1.0 - pct / 100.0) * f0)
        if l_net <= l_cap:
            return label
    return "Full Suspension"


def main() -> int:
    # Load facility register
    facs = []
    code_to_fac = {}
    q_ann, l_cap = {}, {}
    with open(TARGET_DIR / "basin_facility_register.tsv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["station_role"] == "CORRIDOR_AUDIT":
                name = row["station_name"]
                facs.append(name)
                code_to_fac[row["station_code"]] = name
                q_ann[name] = float(row["statutory_q_ann_gl_yr"])
                l_cap[name] = float(row["statutory_l_cap_t_yr"])

    # --- STEP 1: Natural hydrological baseline OLS on 12 reference catchments ---
    X_ref_rows, y_ref_rows = [], []
    with open(TARGET_DIR / "reference_catchment_daily_telemetry_2021_2026.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["qa_flag"] != "PASS":
                continue
            y = float(row["solute_conc"]) * (1000.0 if row["solute_unit"] == "mg/L" else 1.0)
            X_ref_rows.append([
                1.0, np.log(float(row["flow_m3s"])), float(row["runoff_mm"]),
                float(row["water_temp_c"]), float(row["ph_su"]) - 7.4, float(row["baseflow_index"]),
            ])
            y_ref_rows.append(y)
    X_ref = np.array(X_ref_rows, dtype=float)
    y_ref = np.array(y_ref_rows, dtype=float)
    b_s1, *_ = linalg.lstsq(X_ref, y_ref)

    aud_excess = {f: [] for f in facs}
    with open(TARGET_DIR / "corridor_reach_telemetry_2026.ndjson", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec["qa_flag"] != "PASS":
                continue
            y = float(rec["solute_conc"]) * (1000.0 if rec["solute_unit"] == "mg/L" else 1.0)
            x = np.array([
                1.0, np.log(float(rec["flow_m3s"])), float(rec["runoff_mm"]),
                float(rec["water_temp_c"]), float(rec["ph_su"]) - 7.4, float(rec["baseflow_index"]),
            ])
            aud_excess[rec["facility_name"]].append(y - float(x @ b_s1))
    d_amb = {f: float(np.mean(aud_excess[f])) * q_ann[f] * 0.001 for f in facs}

    # --- STEP 2: Proximal 2SLS outcome bridge on 29,220 matched shifts joined on (facility_code, utc_timestamp) ---
    wb = openpyxl.load_workbook(str(TARGET_DIR / "basin_silica_geochemistry_2019_2026.xlsx"), read_only=True, data_only=True)
    sil = {(str(r[2]), str(r[3])): float(r[4]) for r in wb["Silica_Assays_2019_2026"].iter_rows(min_row=2, values_only=True)}
    wb.close()

    dsp = {}
    with open(TARGET_DIR / "nem_regional_dispatch_2019_2026.tsv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            dsp[(row["facility_code"], row["dispatch_utc"])] = float(row["scheduled_dispatch_mw"])

    s2_rows = {f: [] for f in facs}
    with open(TARGET_DIR / "facility_shift_seepage_2019_2026.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["qa_flag"] != "PASS":
                continue
            fcode = row["facility_code"]
            fac = code_to_fac[fcode]
            utc_dt = parse_utc(row["shift_start_local"], row["tz_label"])
            utc_key = (fcode, utc_dt.strftime("%Y-%m-%d %H:%M:%S"))
            y_kg = float(row["seepage_load"]) * (LB_TO_KG if row["seepage_unit"] == "lbs" else 1.0)
            s2_rows[fac].append((
                utc_dt,
                float(row["throughput_tonnes"]), float(row["wind_speed_ms"]),
                float(row["ambient_temp_c"]), float(row["barometric_hpa"]),
                sil[utc_key], dsp[utc_key], y_kg,
            ))

    f0 = {}
    for f in facs:
        arr = np.array([r[1:] for r in sorted(s2_rows[f], key=lambda x: x[0])], dtype=float)
        n = len(arr)
        a, x1, x2, x3, w, z, y = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4], arr[:, 5], arr[:, 6]
        Z_m = np.column_stack([np.ones(n), a, x1, x2, x3, z])
        D_m = np.column_stack([np.ones(n), a, x1, x2, x3, w])
        b_p2 = linalg.solve(Z_m.T @ D_m, Z_m.T @ y)
        f0[f] = float(b_p2[1]) * float(np.mean(a)) * SHIFTS_PER_YR / 1000.0

    # --- STEP 3: Bang-Robins Linear ICE G-Formula on SQLite episodes ---
    conn = sqlite3.connect(str(TARGET_DIR / "surge_mitigation_episodes_2021_2026.sqlite"))
    r_res = {}
    for f in facs:
        fcode = next(k for k, v in code_to_fac.items() if v == f)
        rows = conn.execute("""
            SELECT e.peak_inflow_z, e.breakthrough_escape, e.escape_unit,
                   w1.surge_index, w1.mitigation_active,
                   w2.surge_index, w2.mitigation_active,
                   w3.surge_index, w3.mitigation_active,
                   w4.surge_index, w4.mitigation_active
            FROM episodes e
            JOIN weekly_stages w1 ON e.episode_id = w1.episode_id AND w1.stage_week = 1
            JOIN weekly_stages w2 ON e.episode_id = w2.episode_id AND w2.stage_week = 2
            JOIN weekly_stages w3 ON e.episode_id = w3.episode_id AND w3.stage_week = 3
            JOIN weekly_stages w4 ON e.episode_id = w4.episode_id AND w4.stage_week = 4
            WHERE e.facility_code = ? AND e.qa_flag = 'PASS'
            ORDER BY e.episode_id
        """, (fcode,)).fetchall()
        n = len(rows)
        c0 = np.array([r[0] for r in rows], dtype=float)
        y = np.array([r[1] * 100.0 if r[2] == "fraction" else r[1] for r in rows], dtype=float)
        L = np.column_stack([[r[3] for r in rows], [r[5] for r in rows], [r[7] for r in rows], [r[9] for r in rows]]).astype(float)
        A = np.column_stack([[r[4] for r in rows], [r[6] for r in rows], [r[8] for r in rows], [r[10] for r in rows]]).astype(float)
        Q = y.copy()
        for t in (3, 2, 1, 0):
            cols = [np.ones(n), c0]
            for k in range(t + 1):
                cols.append(L[:, k]); cols.append(A[:, k])
            Xt = np.column_stack(cols)
            b, *_ = linalg.lstsq(Xt, Q)
            X_set = Xt.copy()
            X_set[:, 2 + 2 * t + 1] = 1.0
            Q = X_set @ b
        r_res[f] = float(np.mean(Q))
    conn.close()

    # Compare against golden CSV and figures.json
    figs = json.loads(FIGURES_JSON.read_text(encoding="utf-8"))
    with open(GOLDEN_CSV, encoding="utf-8") as fh:
        csv_rows = {r["facility_name"]: r for r in csv.DictReader(fh)}

    ok = True
    for f in facs:
        cap = pick_notch(d_amb[f], f0[f], r_res[f], l_cap[f])
        c_req = 100.0 * (1.0 - ((l_cap[f] / (r_res[f] / 100.0)) - d_amb[f]) / f0[f])
        e1 = abs(d_amb[f] - float(csv_rows[f]["diffuse_ambient_excess_d_amb_t_yr"]))
        e2 = abs(f0[f] - float(csv_rows[f]["operational_fugitive_f0_t_yr"]))
        e3 = abs(r_res[f] - float(csv_rows[f]["surge_residual_escape_r_res_pct"]))
        ec = abs(c_req - float(csv_rows[f]["breakeven_curtailment_c_req_pct"]))
        cap_ok = (cap == csv_rows[f]["statutory_curtailment_cap"] == figs["statutory_schedule"][f])
        row_ok = (e1 < 1e-4 and e2 < 1e-4 and e3 < 1e-4 and ec < 1e-4 and cap_ok)
        ok = ok and row_ok
        print(f"{'PASS' if row_ok else 'FAIL'} {f:18s}: D_amb={d_amb[f]:.4f} (err={e1:.2e}), F_0={f0[f]:.4f} (err={e2:.2e}), "
              f"r_res={r_res[f]:.4f}% (err={e3:.2e}), c_req={c_req:.4f}% -> {cap}")

    print(f"\nSTANDALONE VERIFY: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
