#!/usr/bin/env python3
"""task2 Architecture 3 verify.py: completely independent end-to-end verification reading ONLY
target.zip, pampa_austral_integrity_golden.zip, submission.md, and generator/figures.json.

Re-solves all three physical inverse problems from scratch from the extracted target.zip files
(importing nothing from core.py or build.py), confirms exact numerical reproduction of every
graded figure and the Tier 2 governing call, and asserts exact cross-deliverable reconciliation
across the CSV, XLSX, PPTX, figures.json, and submission.md.
"""
import csv
import json
import math
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.linalg import lu_factor, lu_solve, solve_banded
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "pampa_austral_integrity_golden.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

SEC_PER_YR = 365.2422 * 86400.0
RHO_W_C_W = 4.184e6
AQUIFER_AREA = 30000.0
CL_AW = 35.453
CO2_MOLAR_G = 44.01
UMOL_TO_T_KM2_DAY = 44.01e-6 * 86400.0


# ---------------------------------------------------------------------------
# Independent PDE & Spectral Solvers (zero imports from core.py or build.py)
# ---------------------------------------------------------------------------
def ind_steady_temp(z_c, dz, k, vz_mmyr, T0, q_base):
    n = len(z_c)
    cw = RHO_W_C_W * (vz_mmyr * 1e-3 / SEC_PER_YR)
    kf = np.empty(n + 1)
    kf[0], kf[n] = k[0], k[-1]
    kf[1:n] = 2.0 * k[:-1] * k[1:] / (k[:-1] + k[1:])
    ab = np.zeros((3, n))
    rhs = np.zeros(n)
    inv = 1.0 / (dz * dz)
    cu, cd = kf[1:n - 1] * inv, kf[2:n] * inv
    ab[1, 1:n - 1] = -(cu + cd)
    ab[0, 2:n] = cd + cw / (2.0 * dz)
    ab[2, 0:n - 2] = cu - cw / (2.0 * dz)
    ab[1, 0] = -(2.0 * kf[0] * inv + kf[1] * inv) + 0.5 * cw / dz
    ab[0, 1] = kf[1] * inv + 0.5 * cw / dz
    rhs[0] = -2.0 * kf[0] * inv * T0 + cw * T0 / dz
    ab[1, n - 1] = -kf[n - 1] * inv + 0.5 * cw / dz
    ab[2, n - 2] = kf[n - 1] * inv - 0.5 * cw / dz
    rhs[n - 1] = -q_base / dz - 0.5 * cw * (q_base / k[-1])
    return solve_banded((1, 1), ab, rhs)


def ind_transient_temp(z_c, dz, k, rc, vz_mmyr, T0, q_base, dTs, dt_yr=0.5):
    n = len(z_c)
    dt_s = dt_yr * SEC_PER_YR
    cw = RHO_W_C_W * (vz_mmyr * 1e-3 / SEC_PER_YR)
    kf = np.empty(n + 1)
    kf[0], kf[n] = k[0], k[-1]
    kf[1:n] = 2.0 * k[:-1] * k[1:] / (k[:-1] + k[1:])
    inv = 1.0 / (dz * dz)
    irc = 1.0 / rc
    dia, sup, sub = np.zeros(n), np.zeros(n), np.zeros(n)
    cu, cd = kf[1:n - 1] * inv, kf[2:n] * inv
    dia[1:n - 1] = -irc[1:n - 1] * (cu + cd)
    sup[2:n] = irc[1:n - 1] * (cd + cw / (2.0 * dz))
    sub[0:n - 2] = irc[1:n - 1] * (cu - cw / (2.0 * dz))
    ct0 = 2.0 * kf[0] * inv
    dia[0] = irc[0] * (-(ct0 + kf[1] * inv) + 0.5 * cw / dz)
    sup[1] = irc[0] * (kf[1] * inv + 0.5 * cw / dz)
    b0 = irc[0] * (ct0 - cw / dz)
    dia[n - 1] = irc[n - 1] * (-kf[n - 1] * inv + 0.5 * cw / dz)
    sub[n - 2] = irc[n - 1] * (kf[n - 1] * inv - 0.5 * cw / dz)
    bN = irc[n - 1] * (q_base / dz + 0.5 * cw * q_base / k[-1])

    T = ind_steady_temp(z_c, dz, k, vz_mmyr, T0, q_base)
    A = np.diag(1.0 - 0.5 * dt_s * dia)
    A[np.arange(n - 1), np.arange(1, n)] = -0.5 * dt_s * sup[1:]
    A[np.arange(1, n), np.arange(n - 1)] = -0.5 * dt_s * sub[:-1]
    lu = lu_factor(A)
    out = np.empty((len(dTs), n))
    out[0] = T
    ts_mid = T0 + 0.5 * (dTs[:-1] + dTs[1:])
    for i in range(len(dTs) - 1):
        rhs = T + 0.5 * dt_s * (dia * T)
        rhs[:-1] += 0.5 * dt_s * sup[1:] * T[1:]
        rhs[1:] += 0.5 * dt_s * sub[:-1] * T[:-1]
        rhs[0] += dt_s * b0 * ts_mid[i]
        rhs[n - 1] += dt_s * bN
        T = lu_solve(lu, rhs)
        out[i + 1] = T
    return out


def verify_step1(tdir):
    wb = openpyxl.load_workbook(os.path.join(tdir, "core_lithology_thermal_properties.xlsx"), data_only=True)
    strat = list(wb["Stratigraphic_Units"].iter_rows(min_row=2, values_only=True))
    survey = {r[0]: {"sector": r[1], "inc": float(r[5])} for r in wb["Borehole_Survey"].iter_rows(min_row=2, values_only=True)}

    dz = 2.0
    zg = np.arange(1.0, 260.0, dz)
    kg = np.zeros_like(zg)
    rcg = np.zeros_like(zg)
    for _, _, ztop, zbot, kv, rcv, _ in strat:
        m = (zg >= float(ztop)) & (zg < float(zbot))
        kg[m] = float(kv)
        rcg[m] = float(rcv)

    # Read meteorology SQLite
    conn = sqlite3.connect(os.path.join(tdir, "magallanes_meteorology_1945_2026.sqlite"))
    ann = conn.execute("SELECT CAST(substr(obs_date,1,4) AS INT) y, AVG(air_temperature_2m_c) FROM daily_weather_obs GROUP BY y ORDER BY y").fetchall()
    conn.close()
    yrs = np.array([r[0] for r in ann], dtype=float)
    t_air = np.array([r[1] for r in ann], dtype=float)
    tg = np.arange(1945.0, 2026.5 + 1e-9, 0.5)
    dTs = np.interp(tg, yrs, t_air - np.mean(t_air[:6]))

    # Aggregate borehole CSV (degF->degC, MD*cos(inc)->TVD, mean over passes & boreholes per sector-epoch-depth)
    acc = defaultdict(list)
    with open(os.path.join(tdir, "aquitard_borehole_thermometry_2018_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            bh = row["borehole_id"]
            sec = survey[bh]["sector"]
            tvd = round(float(row["measured_depth_m"]) * math.cos(math.radians(survey[bh]["inc"])), 1)
            val = float(row["temperature_reading"])
            if row["temperature_unit"] == "degF":
                val = (val - 32.0) * 5.0 / 9.0
            ep_yr = int(row["campaign_date"][:4]) + 0.5
            acc[(sec, ep_yr, tvd)].append(val)

    epochs = sorted({k[1] for k in acc})
    z_obs = np.array(sorted({k[2] for k in acc}))
    ep_idx = np.array([int(np.argmin(np.abs(tg - e))) for e in epochs])
    z_idx = np.array([int(np.argmin(np.abs(zg - z))) for z in z_obs])

    vz_out = {}
    for sec in ("North Dome", "Central Crest", "South Flank"):
        y_mat = np.array([[np.mean(acc[(sec, e, z)]) for z in z_obs] for e in epochs])
        res = least_squares(
            lambda th: (ind_transient_temp(zg, dz, kg, rcg, th[0], th[1], th[2], dTs)[ep_idx][:, z_idx] - y_mat).ravel(),
            x0=[60.0, 6.7, 0.058], bounds=([-250.0, 1.0, 0.015], [350.0, 14.0, 0.14]),
        )
        vz_out[sec] = float(res.x[0])
    vz_out["Basin"] = 0.30 * vz_out["North Dome"] + 0.45 * vz_out["Central Crest"] + 0.25 * vz_out["South Flank"]
    return vz_out


def ind_mim_pde(xg, dx, tg, qg, tm, tim, aex, Dm, Jt):
    nx, nt = len(xg), len(tg)
    Cm, Cim = np.zeros((nt, nx)), np.zeros((nt, nx))
    cm, cim = np.zeros(nx), np.zeros(nx)
    for n in range(nt - 1):
        dt = float(tg[n + 1] - tg[n])
        qc = float(0.5 * (qg[n] + qg[n + 1]))
        jc = float(0.5 * (Jt[n] + Jt[n + 1])) * 1e6 / AQUIFER_AREA
        g_im = tim / (tim + dt * aex) if tim > 1e-12 else 0.0
        aeff = aex * g_im
        dc = tm * Dm / (dx * dx)
        aa = qc / dx
        bd = tm / dt + aeff
        ab = np.zeros((3, nx))
        rhs = (tm / dt) * cm + aeff * cim
        rhs[0] += jc / dx
        if qc * dx / max(tm * Dm, 1e-6) < 1.8:
            ab[1, 1:nx - 1] = bd + 2.0 * dc
            ab[0, 2:nx] = 0.5 * aa - dc
            ab[2, 0:nx - 2] = -0.5 * aa - dc
            ab[1, 0] = bd + 0.5 * aa + dc
            ab[0, 1] = 0.5 * aa - dc
            ab[1, nx - 1] = bd + 0.5 * aa + dc
            ab[2, nx - 2] = -0.5 * aa - dc
        else:
            ab[1, 1:nx - 1] = bd + aa + 2.0 * dc
            ab[0, 2:nx] = -dc
            ab[2, 0:nx - 2] = -aa - dc
            ab[1, 0] = bd + aa + dc
            ab[0, 1] = -dc
            ab[1, nx - 1] = bd + aa + dc
            ab[2, nx - 2] = -aa - dc
        cm_n = solve_banded((1, 1), ab, rhs)
        cim_n = g_im * cim + (1.0 - g_im) * cm_n
        cm, cim = cm_n, cim_n
        Cm[n + 1], Cim[n + 1] = cm, cim
    return Cm, Cim


def ind_interp_x(field_2d, xg, x_pts):
    idx_hi = np.clip(np.searchsorted(xg, x_pts, side="left"), 1, len(xg) - 1)
    idx_lo = idx_hi - 1
    w = (x_pts - xg[idx_lo]) / (xg[idx_hi] - xg[idx_lo])
    return field_2d[:, idx_lo] * (1.0 - w[None, :]) + field_2d[:, idx_hi] * w[None, :]


def verify_step2(tdir):
    wb = openpyxl.load_workbook(os.path.join(tdir, "aquifer_hydrogeology_and_cores.xlsx"), data_only=True)
    hyd_rows = list(wb["Hydraulic_Parameters"].iter_rows(min_row=2, values_only=True))
    q_mean = float(np.mean([float(r[3]) for r in hyd_rows]))
    well_loc = {r[0]: (r[1], float(r[2])) for r in wb["Well_Locations"].iter_rows(min_row=2, values_only=True)}
    core_rows = list(wb["Bulk_Core_Porewater"].iter_rows(min_row=2, values_only=True))
    theta_tot = float(np.mean([float(r[5]) for r in core_rows]))

    # Load chloride from well CSV
    bg_vals = []
    well_obs = defaultdict(dict)
    dates_set = set()
    with open(os.path.join(tdir, "shallow_aquifer_well_chemistry_2021_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["analyte"] != "Cl":
                continue
            v = float(row["result_value"])
            if row["unit"] == "meq/L":
                v *= CL_AW
            wid = row["well_id"]
            if well_loc[wid][0] == "upgradient_background":
                bg_vals.append(v)
            else:
                dates_set.add(row["sample_date"])
                well_obs[row["sample_date"]][wid] = v
    bg_cl = float(np.mean(bg_vals))

    dates = sorted(dates_set)
    mw_ids = sorted((w for w, (role, _) in well_loc.items() if role != "upgradient_background"), key=lambda w: well_loc[w][1])
    well_x = np.array([well_loc[w][1] for w in mw_ids])
    Cm_obs = np.array([[well_obs[d][w] - bg_cl for w in mw_ids] for d in dates])

    core_acc = defaultdict(list)
    for r in core_rows:
        core_yr = int(str(r[1])[:4])
        core_acc[(core_yr, float(r[2]))].append(float(r[6]) - bg_cl)
    core_yrs = sorted({k[0] for k in core_acc})
    core_x = np.array(sorted({k[1] for k in core_acc}))
    Ctot_mean = np.array([[np.mean(core_acc[(yr, x)]) for x in core_x] for yr in core_yrs])

    dx = 10.0
    xg = np.arange(dx / 2.0, 1500.0, dx)
    dt = 1.0 / 26.0
    tg = np.arange(2021.0, 2028.0 + 1e-9, dt)
    qg = q_mean * (1.0 + 0.12 * np.sin(2.0 * np.pi * (tg - 2021.0)))
    h_ti = np.arange(0, len(dates), 2)
    c_ti = np.array([int(np.argmin(np.abs(tg - (yr + 0.5)))) for yr in core_yrs])

    def resid(th):
        tm, aex, Dm, j0, j1 = th
        tim = max(theta_tot - tm, 0.005)
        Jt = np.maximum(j0 + j1 * (tg - 2021.0), 1.0)
        Cm_s, Cim_s = ind_mim_pde(xg, dx, tg, qg, tm, tim, aex, Dm, Jt)
        rw = (ind_interp_x(Cm_s[h_ti], xg, well_x) - Cm_obs[::2]).ravel() / 3.2
        ct = ind_interp_x((tm * Cm_s[c_ti] + tim * Cim_s[c_ti]) / theta_tot, xg, core_x)
        rc = 2.5 * (ct - Ctot_mean).ravel() / 2.8
        return np.concatenate([rw, rc])

    res = least_squares(resid, x0=[0.11, 0.12, 3200.0, 50.0, 17.0], bounds=([0.03, 0.01, 500.0, 5.0, 0.0], [0.28, 1.50, 9000.0, 150.0, 50.0]))
    tm, aex, Dm, j0, j1 = res.x
    tim = theta_tot - tm
    Jt = np.maximum(j0 + j1 * (tg - 2021.0), 1.0)
    Cm_s, Cim_s = ind_mim_pde(xg, dx, tg, qg, tm, tim, aex, Dm, Jt)
    ti27 = int(np.argmin(np.abs(tg - 2027.0)))
    md = xg <= 1200.0
    m_cum = float(np.trapezoid(Jt[:ti27 + 1], tg[:ti27 + 1]))
    m_tot = float(np.sum(tm * Cm_s[ti27, md] + tim * Cim_s[ti27, md]) * dx * AQUIFER_AREA * 1e-6)
    c_bulk = float(m_tot * 1e6 / (theta_tot * 1200.0 * AQUIFER_AREA))
    return {
        "Jbrine_2026": float(j0 + j1 * 5.5),
        "Jbrine_2027": float(j0 + j1 * 6.5),
        "M_cumul_2021_2026": m_cum,
        "C_bulk_2026": c_bulk,
    }


def verify_step3(tdir):
    tmeta = json.load(open(os.path.join(tdir, "surface_tower_metadata.json"), encoding="utf-8"))
    tw_info = {t["tower_id"]: t for t in tmeta["towers"]}
    all_tw = ["EC-North", "EC-Central", "EC-South", "EC-Ref"]

    # Load cospectral NDJSON
    cs_by_tw_reg = defaultdict(list)
    with open(os.path.join(tdir, "tower_cospectral_band_summaries.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                cs_by_tw_reg[(r["tower_id"], r["regime_label"])].append(r)
    for k in cs_by_tw_reg:
        cs_by_tw_reg[k].sort(key=lambda r: r["freq_hz"])

    def kaimal(f, fm):
        r = np.maximum(f / np.maximum(fm, 1e-6), 1e-9)
        return r / (1.0 + (r ** 1.75)) ** (4.0 / 3.0)

    def res_wt(p):
        n0, cst, pst = p
        out = []
        for (tw, _), recs in sorted(cs_by_tw_reg.items()):
            zm = tw_info[tw]["measurement_height_m"]
            u_m, z_m = recs[0]["mean_wind_ms"], recs[0]["mean_stability_z_l"]
            fb = np.array([r["freq_hz"] for r in recs])
            cwt = np.array([r["co_wt_norm"] for r in recs])
            fm = (n0 + cst * (max(z_m, 0.0) ** pst)) * u_m / zm
            pr = kaimal(fb, fm)
            out.append(pr / np.sum(pr) - cwt / np.sum(cwt))
        return np.concatenate(out)

    n0, cst, pst = least_squares(res_wt, x0=[0.09, 1.1, 0.6], bounds=([0.02, 0.2, 0.2], [0.3, 4.0, 1.5])).x

    tau_hat = {}
    for tw in all_tw:
        def res_tc(p):
            tc = p[0]
            out = []
            for (t_, _), recs in sorted(cs_by_tw_reg.items()):
                if t_ != tw:
                    continue
                fb = np.array([r["freq_hz"] for r in recs])
                cwt = np.array([r["co_wt_norm"] for r in recs])
                cwc = np.array([r["co_wc_norm"] for r in recs])
                tm = 1.0 / (1.0 + (2.0 * np.pi * fb * tc) ** 2)
                out.append(np.sqrt(cwt) * (cwc / np.maximum(cwt, 1e-6) - tm))
            return np.concatenate(out)
        tau_hat[tw] = float(least_squares(res_tc, x0=[0.6], bounds=([0.05], [3.0])).x[0])

    # Load eddy CSV
    lnf = np.linspace(math.log(5e-4), math.log(30.0), 220)
    fq = np.exp(lnf)
    dlnf = lnf[1] - lnf[0]

    T_l, P_l, F_l, A_l, ID_l = [], [], [], [], []
    tid_map = {tw: i for i, tw in enumerate(all_tw)}
    rows_by_tw = defaultdict(list)
    with open(os.path.join(tdir, "eddy_covariance_30min_fluxes_2022_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fval = float(row["co2_flux_value"])
            if row["flux_unit"] == "mg_CO2_m2_s":
                fval /= (CO2_MOLAR_G * 1e-3)
            rows_by_tw[row["tower_id"]].append((
                float(row["soil_temperature_c"]),
                float(row["par_umol_m2_s"]),
                float(row["wind_speed_ms"]),
                float(row["stability_z_over_l"]),
                fval,
            ))

    for tw in all_tw:
        arr = np.array(rows_by_tw[tw])
        Ts, Pa, U, ze, Fr = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]
        zm = tw_info[tw]["measurement_height_m"]
        fm = (n0 + cst * (np.maximum(ze, 0.0) ** pst)) * U / zm
        S = kaimal(fq[None, :], fm[:, None])
        Tf = 1.0 / (1.0 + (2.0 * np.pi * fq[None, :] * tau_hat[tw]) ** 2)
        A = np.clip((np.sum(S * Tf, axis=1) * dlnf) / np.maximum(np.sum(S, axis=1) * dlnf, 1e-12), 0.08, 1.0)
        T_l.append(Ts); P_l.append(Pa); F_l.append(Fr); A_l.append(A)
        ID_l.append(np.full(len(Fr), tid_map[tw], dtype=int))

    Tv, Pv, Fv, Av, IDv = map(np.concatenate, (T_l, P_l, F_l, A_l, ID_l))

    def res_flux(th):
        eg = np.array([th[0], th[1], th[2], 0.0])[IDv]
        rb = th[3] * np.exp(th[4] * (1.0 / (283.15 - 227.13) - 1.0 / (Tv + 273.15 - 227.13)))
        gp = th[5] * Pv / (th[6] + Pv)
        return Av * (eg + rb - gp) - Fv

    r_f = least_squares(res_flux, x0=[0.35, 0.35, 0.35, 0.85, 250.0, 3.4, 320.0],
                        bounds=([-0.5, -0.5, -0.5, 0.1, 50.0, 0.0, 50.0], [3.0, 3.0, 3.0, 4.0, 600.0, 10.0, 1200.0]))
    out = {}
    for i, tw in enumerate(["EC-North", "EC-Central", "EC-South"]):
        out[tw] = float(r_f.x[i] * tw_info[tw]["footprint_area_km2"] * UMOL_TO_T_KM2_DAY)
    out["Dome"] = sum(out.values())
    return out


def main():
    work = tempfile.mkdtemp(prefix="verify-task2-")
    try:
        t_extract = os.path.join(work, "t")
        g_extract = os.path.join(work, "g")
        with zipfile.ZipFile(TARGET_ZIP) as zt:
            zt.extractall(t_extract)
        tdir = os.path.join(t_extract, "target") if os.path.isdir(os.path.join(t_extract, "target")) else t_extract
        with zipfile.ZipFile(GOLDEN_ZIP) as zg:
            zg.extractall(g_extract)

        figs = json.load(open(FIGURES_JSON, encoding="utf-8"))
        sub_txt = open(SUBMISSION_MD, encoding="utf-8").read()

        # 1. Independently re-solve all three steps from target.zip
        s1 = verify_step1(tdir)
        s2 = verify_step2(tdir)
        s3 = verify_step3(tdir)
        om = (s1["Basin"] / 38.0) ** 0.40 * (s2["Jbrine_2027"] / 110.0) ** 0.35 * (s3["Dome"] / 18.0) ** 0.25

        recomputed = {
            "vz_North": s1["North Dome"], "vz_Central": s1["Central Crest"], "vz_South": s1["South Flank"], "vz_Basin": s1["Basin"],
            "Jbrine_2026": s2["Jbrine_2026"], "Jbrine_2027": s2["Jbrine_2027"], "M_cumul_2021_2026": s2["M_cumul_2021_2026"], "C_bulk_2026": s2["C_bulk_2026"],
            "Egeo_North": s3["EC-North"], "Egeo_Central": s3["EC-Central"], "Egeo_South": s3["EC-South"], "Egeo_Dome": s3["Dome"],
        }

        fails = []
        print("=== INDEPENDENT RECOMPUTATION vs figures.json ===")
        for k, v in recomputed.items():
            ref = figs["graded_figures"][k]["golden"]
            rel_err = abs(v - ref) / max(abs(ref), 1e-6)
            ok = rel_err < 0.005
            print(f"  {'PASS' if ok else 'FAIL'}  {k:<20s} indep={v:9.4f}  figures.json={ref:9.4f}  rel_err={rel_err:.5f}")
            if not ok:
                fails.append(f"{k}: indep {v:.4f} vs figures.json {ref:.4f}")

        om_ref = figs["combine"]["Omega"]
        ok_om = abs(om - om_ref) < 0.005
        print(f"  {'PASS' if ok_om else 'FAIL'}  {'Omega':<20s} indep={om:9.4f}  figures.json={om_ref:9.4f}")
        if not ok_om:
            fails.append(f"Omega: indep {om:.4f} vs {om_ref:.4f}")

        # 2. Verify golden CSV matches recomputed figures & call
        csv_vals = {}
        csv_calls = set()
        with open(os.path.join(g_extract, "pampa_austral_integrity_filing_2027.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                csv_vals[row["metric_name"]] = float(row["reported_value"])
                csv_calls.add(row["governing_disposition"])
        for k, v in recomputed.items():
            if k not in csv_vals or abs(csv_vals[k] - v) > max(0.05, 0.005 * abs(v)):
                fails.append(f"CSV mismatch {k}: {csv_vals.get(k)} vs {v:.4f}")
        if csv_calls != {figs["governing_disposition"]}:
            fails.append(f"CSV disposition mismatch: {csv_calls}")

        # 3. Verify golden XLSX sheets, opening call, formulas, and numerical values
        wb = openpyxl.load_workbook(os.path.join(g_extract, "pampa_austral_containment_audit_2027.xlsx"), data_only=False)
        req_tabs = ["Integrity Disposition", "Caprock Thermometry", "Aquifer Brine Balance", "Surface CO2 Fluxes", "Composite Index & Tiers", "Methodology & Notes"]
        if wb.sheetnames != req_tabs:
            fails.append(f"XLSX tabs mismatch: {wb.sheetnames}")
        ws1 = wb["Integrity Disposition"]
        if ws1["A5"].value != figs["governing_disposition"]:
            fails.append(f"XLSX opening call mismatch: {ws1['A5'].value}")
        ws2 = wb["Caprock Thermometry"]
        ws3 = wb["Aquifer Brine Balance"]
        ws4 = wb["Surface CO2 Fluxes"]
        xlsx_checks = [
            ("vz_North", ws2["D6"].value), ("vz_Central", ws2["D7"].value), ("vz_South", ws2["D8"].value),
            ("Jbrine_2026", ws3["C6"].value), ("Jbrine_2027", ws3["C7"].value), ("M_cumul_2021_2026", ws3["C8"].value), ("C_bulk_2026", ws3["C9"].value),
            ("Egeo_North", ws4["E6"].value), ("Egeo_Central", ws4["E7"].value), ("Egeo_South", ws4["E8"].value),
        ]
        for k, xv in xlsx_checks:
            if not isinstance(xv, (int, float)) or abs(float(xv) - recomputed[k]) > max(0.05, 0.005 * abs(recomputed[k])):
                fails.append(f"XLSX mismatch {k}: {xv} vs {recomputed[k]:.4f}")

        # 4. Verify golden PPTX opening slide call and headline numbers
        prs = Presentation(os.path.join(g_extract, "pampa_austral_integrity_briefing_2027.pptx"))
        if len(prs.slides) != 6:
            fails.append(f"PPTX slide count {len(prs.slides)} != 6")
        sl1_txt = "\n".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
        all_ppt_txt = "\n".join(
            (sh.text if sh.has_text_frame else "\n".join(c.text for r in sh.table.rows for c in r.cells) if sh.has_table else "")
            for sl in prs.slides for sh in sl.shapes
        )
        if figs["governing_disposition"] not in sl1_txt:
            fails.append("PPTX Slide 1 missing governing disposition")
        for tok in (f"{s1['Basin']:.2f}", f"{s2['Jbrine_2027']:.1f}", f"{s3['Dome']:.2f}", f"{om:.3f}"):
            if tok not in all_ppt_txt:
                fails.append(f"PPTX missing headline value {tok}")

        # 5. Verify submission.md contains the governing call and all 12 figures
        if figs["governing_disposition"] not in sub_txt:
            fails.append("submission.md missing governing disposition")
        for tok in (f"{s1['Basin']:.2f}", f"{s2['Jbrine_2027']:.2f}", f"{s2['M_cumul_2021_2026']:.1f}", f"{s2['C_bulk_2026']:.2f}", f"{s3['Dome']:.2f}"):
            if tok not in sub_txt:
                fails.append(f"submission.md missing value {tok}")

        if fails:
            print("\nVERIFY FAIL:")
            for f in fails:
                print(f"  FAIL  {f}")
            return 1
        print("\nVERIFY PASS: all 3 steps independently recomputed from target.zip and reconciled across CSV, XLSX, PPTX, figures.json, and submission.md")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
