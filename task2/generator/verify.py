#!/usr/bin/env python3
"""Independent standalone verifier for task2 (Arch 2).

Unzips task2/target.zip into a fresh temporary folder, imports NOTHING from generator/core.py or build.py,
solves all three independent physical inverse steps purely from the 12 shipped input files, and verifies
every graded figure, diagnostic, and decision against generator/figures.json and golden/.
"""
import csv
import datetime as dt
import json
import math
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from collections import defaultdict
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from scipy.linalg import expm
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "oxygenation_schedule_2027_2028.csv")

EPOCH_2023 = dt.datetime(2023, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
OSLO_TZ = ZoneInfo("Europe/Oslo")
YR_DAYS = 365.2422
QUARTERS = ("2027-Q2", "2027-Q3", "2027-Q4", "2028-Q1")
Q_MID_YR = {
    "2027-Q2": 4.0 + 134.5 / YR_DAYS,
    "2027-Q3": 4.0 + 226.5 / YR_DAYS,
    "2027-Q4": 4.0 + 318.5 / YR_DAYS,
    "2028-Q1": 5.0 + 45.5 / YR_DAYS,
}
TAU_RES = {"2027-Q2": 0.20, "2027-Q3": 0.45, "2027-Q4": 0.38, "2028-Q1": 0.16}
O_CRIT = 190.0
J_REF = 2.50
GAMMA = 0.65
O2_SAT_REF = 310.0
F_M2 = 24.0 / 12.4206012
F_S2 = 24.0 / 12.0000000
F_K1 = 24.0 / 23.9344696
F_O1 = 24.0 / 25.8193417
LAM_PB210 = math.log(2.0) / 22.23
LAM_CS137 = math.log(2.0) / 30.17


def eos80_rho(S, T):
    rho_w = (999.842594 + 6.793952e-2 * T - 9.095290e-3 * T**2 + 1.001685e-4 * T**3
             - 1.120083e-6 * T**4 + 6.536332e-9 * T**5)
    A = 8.24493e-1 - 4.0899e-3 * T + 7.6438e-5 * T**2 - 8.2467e-7 * T**3 + 5.3875e-9 * T**4
    B = -5.72466e-3 + 1.0227e-4 * T - 1.6546e-6 * T**2
    C = 4.8314e-4
    return (rho_w + A * S + B * (S**1.5) + C * (S**2)) / 1000.0


def solve_step1(work_dir):
    # 1. Read synoptic CTD CSV -> align CET/CEST to UTC, convert EOS-80 units, filter 85..160 m, cast means
    casts = defaultdict(list)
    cast_time = {}
    with open(os.path.join(work_dir, "synoptic_ctd_transects_2023_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            z = float(row["depth_m"])
            if z < 85.0 or z > 160.0:
                continue
            key = (row["campaign_id"], row["station_id"])
            if key not in cast_time:
                naive = dt.datetime.strptime(row["timestamp_local"], "%Y-%m-%d %H:%M:%S")
                off_h = 1 if row["local_tz"] == "CET" else 2
                utc_dt = naive - dt.timedelta(hours=off_h)
                cast_time[key] = (utc_dt.replace(tzinfo=dt.timezone.utc) - EPOCH_2023).total_seconds() / 86400.0
            sal = float(row["salinity_psu"])
            tmp = float(row["temperature_c"])
            val = float(row["oxygen_value"])
            unit = row["oxygen_unit"]
            rho = eos80_rho(sal, tmp)
            if unit == "umol/kg":
                o2 = val
            elif unit == "mL/L":
                o2 = val * 44.6596 / rho
            elif unit == "mg/L":
                o2 = val * 31.2512 / rho
            else:
                raise ValueError(unit)
            casts[key].append(O2_SAT_REF - o2)

    keys_sorted = sorted(casts.keys())
    t_syn = np.array([cast_time[k] for k in keys_sorted])
    y_syn = np.array([float(np.mean(casts[k])) for k in keys_sorted])

    # 2. Read irregular-hour ferrybox NDJSON
    t_ferry_l, y_ferry_l = [], []
    with open(os.path.join(work_dir, "opportunistic_ferrybox_profiles.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            u = dt.datetime.strptime(rec["timestamp_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            t_ferry_l.append((u - EPOCH_2023).total_seconds() / 86400.0)
            y_ferry_l.append(O2_SAT_REF - float(rec["o2_umol_kg"]))
    t_ferry = np.array(t_ferry_l)
    y_ferry = np.array(y_ferry_l)

    # 3. Check outer-pier tide gauge lag-0 correlation
    conn = sqlite3.connect(os.path.join(work_dir, "outer_pier_tide_gauge_hourly.sqlite"))
    tg_rows = conn.execute("SELECT hour_index, sea_level_cm FROM hourly_sea_level ORDER BY hour_index").fetchall()
    conn.close()
    tg_t = np.array([r[0] / 24.0 for r in tg_rows])
    tg_eta = np.array([r[1] for r in tg_rows])
    eta_syn = np.interp(t_syn, tg_t, tg_eta)

    def design_sec(td):
        ty = td / YR_DAYS
        return np.column_stack([
            np.ones_like(ty), ty,
            np.cos(2 * np.pi * ty), np.sin(2 * np.pi * ty),
            np.cos(4 * np.pi * ty), np.sin(4 * np.pi * ty),
        ])

    def design_tid(td):
        cols = []
        for f in (F_M2, F_S2, F_K1, F_O1):
            cols += [np.cos(2 * np.pi * f * td), np.sin(2 * np.pi * f * td)]
        return np.column_stack(cols)

    # Lag-0 corr of synoptic OLS residual vs outer-pier sea level
    c_ols = np.linalg.lstsq(design_sec(t_syn), y_syn, rcond=None)[0]
    lag0_corr = float(np.corrcoef(y_syn - design_sec(t_syn) @ c_ols, eta_syn)[0, 1])

    t_all = np.concatenate([t_syn, t_ferry])
    y_all = np.concatenate([y_syn, y_ferry])
    is_f = np.concatenate([np.zeros(len(t_syn)), np.ones(len(t_ferry))])
    X = np.column_stack([design_sec(t_all), is_f, design_tid(t_all)])
    coef = np.linalg.lstsq(X, y_all, rcond=None)[0]
    resid_f = (y_all - X @ coef)[len(t_syn):]

    # Lunar M2 phase invariance F-stat
    ph = (F_M2 * t_ferry) % 1.0
    bins = np.clip(np.floor(ph * 8.0).astype(int), 0, 7)
    gm = np.mean(resid_f)
    ss_b = sum(np.sum(bins == b) * (np.mean(resid_f[bins == b]) - gm) ** 2 for b in range(8))
    ss_w = sum(np.sum((resid_f[bins == b] - np.mean(resid_f[bins == b])) ** 2) for b in range(8))
    f_lunar = float((ss_b / 7.0) / (ss_w / (len(resid_f) - 8)))

    d_base = {q: float(design_sec(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ coef[:6]) for q in QUARTERS}
    return d_base, {"lag0_corr": lag0_corr, "f_lunar": f_lunar, "delta_ferry": float(coef[6])}


def solve_step2(work_dir):
    reg = json.load(open(os.path.join(work_dir, "observatory_station_registry.json"), encoding="utf-8"))
    base_dt = dt.datetime(2023, 1, 2, 0, 0, 0, tzinfo=dt.timezone.utc)
    serv_days = sorted((dt.datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc) - base_dt).days
                       for d in reg["moored_oxygen_array"]["servicing_dates_utc"])
    m_drift = {
        m["mooring_id"]: (float(m["drift_intercept_umol_kg"]), float(m["drift_slope_umol_kg_per_day"]))
        for m in reg["moored_oxygen_array"]["moorings"]
    }
    flush_wks = {int(e["week_index"]) for e in reg["sill_overflow_renewal_episodes"]}

    def d_since(day_i):
        last = 0
        for sd in serv_days:
            if sd <= day_i:
                last = sd
        return day_i - last

    # Read moored O2 profiles -> calibrate, average across moorings per (day_idx, depth_m)
    o2_day_z = defaultdict(list)
    with open(os.path.join(work_dir, "moored_basin_oxygen_profiles_2023_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ts = dt.datetime.strptime(row["timestamp_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            day_i = (ts - base_dt).days
            z = float(row["depth_m"])
            sal, tmp = float(row["salinity_psu"]), float(row["temperature_c"])
            val = float(row["o2_raw_value"])
            if row["o2_unit"] == "mg/L":
                val = val * 31.2512 / eos80_rho(sal, tmp)
            a0, a1 = m_drift[row["mooring_id"]]
            cal = val - (a0 + a1 * d_since(day_i))
            o2_day_z[(day_i, z)].append(cal)

    o2_mean = {k: float(np.mean(v)) for k, v in o2_day_z.items()}

    # Read S, T moorings TSV
    st_day_z = {}
    with open(os.path.join(work_dir, "sill_boundary_thermohaline_moorings.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            ts = dt.datetime.strptime(row["timestamp_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            day_i = (ts - base_dt).days
            z = float(row["depth_m"])
            st_day_z[(day_i, z)] = (float(row["salinity_psu"]), float(row["potential_temperature_c"]))

    n_weeks = 208
    dt_wk = 7.0 / YR_DAYS
    dz = 50.0
    q_idx = np.array([3 if (w % 52) < 13 else (0 if (w % 52) < 26 else (1 if (w % 52) < 39 else 2)) for w in range(n_weeks)])
    D_S, Del_S, dS_dt = np.zeros(n_weeks), np.zeros(n_weeks), np.zeros(n_weeks)
    D_T, Del_T, dT_dt = np.zeros(n_weeks), np.zeros(n_weeks), np.zeros(n_weeks)
    D_O2, Del_O2, dO2_dt = np.zeros(n_weeks), np.zeros(n_weeks), np.zeros(n_weeks)
    for w in range(n_weeks):
        d0, d1 = w * 7, (w + 1) * 7
        dS_dt[w] = (st_day_z[(d1, 122.5)][0] - st_day_z[(d0, 122.5)][0]) / dt_wk
        dT_dt[w] = (st_day_z[(d1, 122.5)][1] - st_day_z[(d0, 122.5)][1]) / dt_wk
        dO2_dt[w] = (o2_mean[(d1, 122.5)] - o2_mean[(d0, 122.5)]) / dt_wk
        D_S[w] = (st_day_z[(d0, 72.5)][0] - 2.0 * st_day_z[(d0, 122.5)][0] + st_day_z[(d0, 172.5)][0]) / (dz ** 2)
        D_T[w] = (st_day_z[(d0, 72.5)][1] - 2.0 * st_day_z[(d0, 122.5)][1] + st_day_z[(d0, 172.5)][1]) / (dz ** 2)
        D_O2[w] = (o2_mean[(d0, 72.5)] - 2.0 * o2_mean[(d0, 122.5)] + o2_mean[(d0, 172.5)]) / (dz ** 2)
        Del_S[w] = st_day_z[(d0, 65.0)][0] - st_day_z[(d0, 122.5)][0]
        Del_T[w] = st_day_z[(d0, 65.0)][1] - st_day_z[(d0, 122.5)][1]
        Del_O2[w] = o2_mean[(d0, 65.0)] - o2_mean[(d0, 122.5)]

    stag = np.array([w not in flush_wks for w in range(n_weeks)], dtype=bool)
    idx = np.where(stag)[0]
    Xs = np.zeros((len(idx), 5))
    Xt = np.zeros((len(idx), 5))
    for i_p, wi in enumerate(idx):
        qi = q_idx[wi]
        Xs[i_p, 0], Xs[i_p, 1 + qi] = D_S[wi], Del_S[wi]
        Xt[i_p, 0], Xt[i_p, 1 + qi] = D_T[wi], Del_T[wi]
    X_st = np.vstack([Xs / 0.042, Xt / 0.052])
    y_st = np.concatenate([dS_dt[idx] / 0.042, dT_dt[idx] / 0.052])
    par = np.linalg.lstsq(X_st, y_st, rcond=None)[0]
    kz_hat, qin_hat = par[0], par[1:]

    # Validate out-of-sample on Total Alkalinity bottle casts (de-pivoted raw bottle table)
    wb_ta = openpyxl.load_workbook(os.path.join(work_dir, "basin_alkalinity_tracer_surveys.xlsx"), data_only=True)
    ws_ta = wb_ta["Bottle Casts"]
    by_surv = defaultdict(list)
    for row in ws_ta.iter_rows(min_row=2, values_only=True):
        by_surv[row[1]].append((row[2], row[3], float(row[4]), float(row[5])))
    ta_res = []
    for sid, casts in sorted(by_surv.items()):
        # Opening and closing 122.5 m casts give dTA/dt; mid-survey profile casts give D_TA and Del_TA
        b122 = sorted([(d, v) for d, zone, z, v in casts if zone == "deep_basin" and abs(z - 122.5) < 0.1])
        d0_str, ta_start = b122[0]
        d1_str, ta_end = b122[-1]
        prof_date = [d for d, zone, z, v in casts if abs(z - 72.5) < 0.1][0]
        ta_mid_p = [v for d, zone, z, v in casts if d == prof_date and zone == "deep_basin" and abs(z - 122.5) < 0.1][0]
        ta_up = [v for d, zone, z, v in casts if d == prof_date and abs(z - 72.5) < 0.1][0]
        ta_lo = [v for d, zone, z, v in casts if d == prof_date and abs(z - 172.5) < 0.1][0]
        ta_ex = [v for d, zone, z, v in casts if d == prof_date and zone == "outer_sill"][0]
        d0_dt = dt.datetime.strptime(d0_str, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
        d1_dt = dt.datetime.strptime(d1_str, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
        mid_dt = d0_dt + dt.timedelta(days=3)
        qi_ta = 3 if mid_dt.month <= 3 else (0 if mid_dt.month <= 6 else (1 if mid_dt.month <= 9 else 2))
        dta_obs = (ta_end - ta_start) / ((d1_dt - d0_dt).days / YR_DAYS)
        d_ta = (ta_up - 2.0 * ta_mid_p + ta_lo) / (dz ** 2)
        del_ta = ta_ex - ta_mid_p
        dta_pred = kz_hat * d_ta + qin_hat[qi_ta] * del_ta
        ta_res.append(dta_obs - dta_pred)
    ta_rms = float(np.sqrt(np.mean(np.array(ta_res) ** 2)))

    resup = kz_hat * D_O2[idx] + qin_hat[q_idx[idx]] * Del_O2[idx]
    r_bio = {QUARTERS[s_i]: float(np.mean(resup[q_idx[idx] == s_i] - dO2_dt[idx][q_idx[idx] == s_i])) for s_i in range(4)}
    return r_bio, {"kz_m2_s": float(kz_hat / (YR_DAYS * 86400.0)), "ta_rms": ta_rms}


def _sed_fwd(z_centers, years_grid, w, Lb, Db, rho_d, lam):
    N, M = len(z_centers), len(years_grid)
    dz = float(z_centers[1] - z_centers[0])
    L = np.zeros((N, N))
    z_faces = np.arange(1, N) * dz
    D_face = np.where(z_faces <= Lb, Db, 0.0)
    for k in range(N):
        L[k, k] -= w / dz + lam
        if k > 0:
            L[k, k - 1] += w / dz
            d_u = D_face[k - 1] / (dz ** 2)
            L[k, k] -= d_u
            L[k, k - 1] += d_u
        if k < N - 1:
            d_d = D_face[k] / (dz ** 2)
            L[k, k] -= d_d
            L[k, k + 1] += d_d
    b = np.zeros(N)
    b[0] = 1.0 / dz
    P = expm(L)
    v = np.linalg.solve(L, (P - np.eye(N)) @ b) / rho_d
    g_st = np.linalg.solve(-L, b) / rho_d
    G = np.zeros((N, M))
    col = v.copy()
    for j in range(M - 1, -1, -1):
        G[:, j] = col
        col = P @ col
    p_pre = np.linalg.matrix_power(P, M) @ g_st
    return G, p_pre, g_st


def solve_step3(work_dir):
    # Read zone geochemistry (average 3 splits -> core profile -> zone mean)
    core_slice = defaultdict(list)
    zone_rho = {}
    with open(os.path.join(work_dir, "fjord_sediment_core_geochemistry.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            z = row["zone_name"]
            cid = row["core_id"]
            k = int(row["slice_idx"]) - 1
            zone_rho[z] = float(row["dry_bulk_density_g_cm3"])
            core_slice[(z, cid, k)].append(float(row["total_p_mg_per_g_dry"]))

    z_slice = defaultdict(list)
    for (z, cid, k), vals in core_slice.items():
        z_slice[(z, k)].append(float(np.mean(vals)))

    # Read radionuclide chronology & zone weights
    wb = openpyxl.load_workbook(os.path.join(work_dir, "radionuclide_core_chronology.xlsx"), data_only=True)
    ws_b = wb["Seabed Zone Bathymetry"]
    area_w = {row[0]: float(row[3]) for row in ws_b.iter_rows(min_row=2, values_only=True)}
    ws_r = wb["Zone Radiometry Profiles"]
    pb_by_z, cs_by_z = defaultdict(lambda: np.zeros(50)), defaultdict(lambda: np.zeros(50))
    for row in ws_r.iter_rows(min_row=2, values_only=True):
        z = row[0]
        k = int(row[1]) - 1
        pb_by_z[z][k] = float(row[6]) - float(row[7])
        cs_by_z[z][k] = float(row[8])

    z_centers = np.arange(0.25, 25.0, 0.5)
    years_grid = np.arange(1951, 2027, 1)
    q_cal = {q: 2023.0 + Q_MID_YR[q] for q in QUARTERS}
    j26_z, jq_z = {}, {}
    cs_rms_list = []

    for z in ("Inner Trough", "Central Sump", "Outer Slope"):
        pb_o, cs_o = pb_by_z[z], cs_by_z[z]
        cp_o = np.array([float(np.mean(z_slice[(z, k)])) for k in range(50)])

        def loss(th):
            w, Lb, Db, l_f = th
            if not (0.18 <= w <= 0.85 and 2.0 <= Lb <= 11.0 and 0.2 <= Db <= 12.0):
                return 1e12
            _, _, g210 = _sed_fwd(z_centers, years_grid, w, Lb, Db, 1.0, LAM_PB210)
            return float(np.sum(((np.log(pb_o) - np.log(np.maximum(np.exp(l_f) * g210, 1e-6))) / 0.03) ** 2))

        m_d = z_centers >= 8.0
        w_init = float(np.clip(-LAM_PB210 / np.polyfit(z_centers[m_d], np.log(pb_o[m_d]), 1)[0], 0.25, 0.70))
        res = minimize(loss, [w_init, 5.8, 3.0, math.log(130.0)], method="Powell",
                       options={"maxiter": 1200, "xtol": 1e-3, "ftol": 1e-3})
        w_h, Lb_h, Db_h, _ = res.x

        G137, _, _ = _sed_fwd(z_centers, years_grid, w_h, Lb_h, Db_h, 1.0, LAM_CS137)
        j137_u = np.zeros(len(years_grid))
        j137_u[years_grid == 1963] = 0.25
        j137_u[years_grid == 1986] = 1.0
        u_cs = G137 @ j137_u
        q86_h = float(np.dot(u_cs, cs_o) / max(np.dot(u_cs, u_cs), 1e-12))
        cs_rms_list.append(float(np.sqrt(np.mean((cs_o - q86_h * u_cs) ** 2))))

        Gp, p_pre, _ = _sed_fwd(z_centers, years_grid, w_h, Lb_h, Db_h, 10.0 * zone_rho[z], 0.0)
        M = len(years_grid)
        A = np.hstack([p_pre[:, None], Gp])
        D2 = np.zeros((M - 1, M + 1))
        for i in range(M - 1):
            D2[i, i], D2[i, i + 1], D2[i, i + 2] = 1.0, -2.0, 1.0
        D1p = np.zeros((1, M + 1))
        D1p[0, 0], D1p[0, 1] = 1.0, -1.0
        P_mat = 8.0 * (D2.T @ D2) + 50.0 * (D1p.T @ D1p)
        s_y = np.mean(cp_o)
        Aw, yw = A / (0.025 * s_y), cp_o / (0.025 * s_y)
        j_s = np.linalg.solve(Aw.T @ Aw + P_mat, Aw.T @ yw)[1:]
        c_lin = np.polyfit(years_grid[-8:].astype(float) - 0.5, j_s[-8:], 1)
        j26_z[z] = float(np.polyval(c_lin, 2026.5))
        jq_z[z] = {q: float(np.polyval(c_lin, q_cal[q])) for q in QUARTERS}

    j_p = {q: float(sum(area_w[z] * jq_z[z][q] for z in area_w)) for q in QUARTERS}
    return j_p, j26_z, {"cs_rms": float(np.mean(cs_rms_list))}


def main():
    assert os.path.exists(TARGET_ZIP), f"missing {TARGET_ZIP}"
    assert os.path.exists(FIGURES_JSON), f"missing {FIGURES_JSON}"
    figs = json.load(open(FIGURES_JSON, encoding="utf-8"))

    work = tempfile.mkdtemp(prefix="verify-task2-")
    try:
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(work)
        d_base, diag1 = solve_step1(work)
        r_bio, diag2 = solve_step2(work)
        j_p, j26_z, diag3 = solve_step3(work)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    # Assert exact reproduction of all 15 graded figures + 4 Psi values + diagnostics
    for q in QUARTERS:
        assert abs(d_base[q] - figs["D_base_umol_kg"][q]) < 0.05, (q, d_base[q], figs["D_base_umol_kg"][q])
        assert abs(r_bio[q] - figs["R_bio_umol_kg_yr"][q]) < 0.05, (q, r_bio[q], figs["R_bio_umol_kg_yr"][q])
        assert abs(j_p[q] - figs["J_P_g_m2_yr"][q]) < 0.015, (q, j_p[q], figs["J_P_g_m2_yr"][q])
        psi = (d_base[q] + TAU_RES[q] * r_bio[q] * (j_p[q] / J_REF) ** GAMMA) / O_CRIT
        assert abs(psi - figs["Psi_exceedance_ratio"][q]) < 0.004, (q, psi, figs["Psi_exceedance_ratio"][q])

    for z in ("Inner Trough", "Central Sump", "Outer Slope"):
        assert abs(j26_z[z] - figs["J_P_2026_zones_g_m2_yr"][z]) < 0.02, (z, j26_z[z], figs["J_P_2026_zones_g_m2_yr"][z])

    assert abs(diag1["lag0_corr"]) < 0.08, diag1
    assert diag1["f_lunar"] < 1.5, diag1
    assert diag2["ta_rms"] < 1.8, diag2
    assert diag3["cs_rms"] < 1.8, diag3

    # Verify golden CSV reconciles identically
    with open(GOLDEN_CSV, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 4
    statuses = [r["tier2_oxygenation_status"] for r in rows]
    assert statuses == ["Standby", "Activate", "Activate", "Standby"], statuses

    print("PASS verify.py: standalone unzip-and-solve matched all 15 graded figures, 4 Psi values, 3 physical diagnostics, and golden CSV.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
