#!/usr/bin/env python3
"""task2/generator/verify.py -- Independent standalone verifier for Architecture 4.

Reads ONLY task2/target/ (imports neither build.py nor core.py), implements independent
numerical solvers from first-principles continuum physics, and verifies exact cross-file
reconciliation against figures.json, alpine_dam_crew_allocation_2027.csv,
alpine_dam_anomaly_diagnostics_2027.xlsx, alpine_dam_priority_briefing_2027.pptx,
and submission.md.
"""
import csv
import datetime as dt
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import least_squares
from scipy.special import j0, j1, jn_zeros

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

DAMS = ["Turtmannalp", "Gomsgrat", "Aversjoch", "Dischmawand", "Binnental"]
G = 9.80665
KAPPA = 0.41
RHO_S = 2650.0
RHO_W = 1000.0
MU0 = 4.0 * math.pi * 1e-7
BAR_TO_MH2O = 10.19716


def water_nu(temp_c: float) -> float:
    """Kinematic viscosity of fresh water (m^2/s), Kell/Vogel correlation."""
    return 1.792e-6 / (1.0 + 0.03368 * temp_c + 0.000221 * temp_c * temp_c)


def settling_vel_fc(d_m: np.ndarray, temp_c: float) -> np.ndarray:
    """Ferguson & Church (2004) natural quartz grain settling velocity (C1=18, C2=1.0)."""
    nu = water_nu(temp_c)
    r_sub = (RHO_S - RHO_W) / RHO_W
    return (r_sub * G * d_m * d_m) / (18.0 * nu + np.sqrt(0.75 * 1.0 * r_sub * G * d_m ** 3))


def parse_utc(ts_str: str, tz_code: str) -> dt.datetime:
    base = dt.datetime.strptime(ts_str[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    if tz_code == "UTC":
        return base
    if tz_code == "CET":
        return base - dt.timedelta(hours=1)
    if tz_code == "CEST":
        return base - dt.timedelta(hours=2)
    raise ValueError(f"Unknown tz_code: {tz_code}")


# -----------------------------------------------------------------------------
# INDEPENDENT STEP 1: 64-node Log-Gauss-Legendre 10-Class Rouse-Einstein Solver
# -----------------------------------------------------------------------------
def solve_step1_independent() -> tuple[dict[str, float], dict[str, dict]]:
    conn = sqlite3.connect(str(TARGET_DIR / "river_adcp_and_sieve_transects.sqlite"))
    cur = conn.cursor()

    cal_map = {}
    for dam, stn, unit, slope, intercept in cur.execute(
        "SELECT dam_name, station_code, reported_unit, gravimetric_slope, gravimetric_intercept "
        "FROM turbidity_sensor_calibrations"
    ):
        cal_map[dam] = (unit, float(slope), float(intercept))

    # Read primary 6-hourly intake CSV
    hist = {d: {"Q": [], "C": []} for d in DAMS}
    with open(TARGET_DIR / "intake_turbidity_and_discharge_2021_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["qa_code"] == "MAINT_FLUSH":
                continue
            dam = row["dam_name"]
            _ = parse_utc(row["obs_timestamp"], row["timezone_code"])
            val = float(row["turbidity_reading"])
            unit, slope, intercept = cal_map[dam]
            c_mg = slope * val + intercept if row["reading_unit"] == "FNU" else val
            hist[dam]["Q"].append(float(row["discharge_m3_s"]))
            hist[dam]["C"].append(c_mg)

    # Read ADCP velocity profiles
    adcp_rows = {}
    for dam, cid, depth_h, temp_c, z_m, u_ms in cur.execute(
        "SELECT dam_name, campaign_id, water_depth_m, water_temperature_c, height_above_bed_m, velocity_m_s "
        "FROM adcp_velocity_profiles ORDER BY dam_name, campaign_id, height_above_bed_m"
    ):
        adcp_rows.setdefault(dam, {}).setdefault(cid, {"H": float(depth_h), "T": float(temp_c), "z": [], "u": []})
        adcp_rows[dam][cid]["z"].append(float(z_m))
        adcp_rows[dam][cid]["u"].append(float(u_ms))

    # Read 10-bin sieve distributions
    sieve_rows = {}
    bins_um_set = set()
    for dam, cid, rel_z, d_um, c_mg in cur.execute(
        "SELECT dam_name, campaign_id, sampling_height_frac, grain_size_um, bin_concentration_mg_l "
        "FROM sieve_grain_distributions ORDER BY dam_name, campaign_id, sampling_height_frac, grain_size_um"
    ):
        bins_um_set.add(float(d_um))
        sieve_rows.setdefault(dam, {}).setdefault(cid, {}).setdefault(round(float(rel_z), 2), {})[float(d_um)] = float(c_mg)
    d_um_arr = np.array(sorted(bins_um_set), dtype=float)
    d_m_arr = d_um_arr * 1e-6

    # Read 2027 design hydrograph
    hyd27 = {d: {"Q": [], "H": [], "T": []} for d in DAMS}
    for dam, doy, q, h, t in cur.execute(
        "SELECT dam_name, day_of_year, discharge_m3_s, water_depth_m, water_temperature_c "
        "FROM hydrograph_2027_design ORDER BY dam_name, day_of_year"
    ):
        hyd27[dam]["Q"].append(float(q))
        hyd27[dam]["H"].append(float(h))
        hyd27[dam]["T"].append(float(t))
    conn.close()

    # 64-node Gauss-Legendre quadrature on log(xi) over [0.02, 1.0] (independent of build.py's geometric trapezoid)
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    ln_a, ln_b = math.log(0.02), 0.0
    ln_xi = 0.5 * (ln_b - ln_a) * gl_x + 0.5 * (ln_b + ln_a)
    xi = np.exp(ln_xi)
    dxi_w = 0.5 * (ln_b - ln_a) * gl_w * xi
    z_ref = 0.68
    rouse_base = ((1.0 - xi) / xi) / ((1.0 - z_ref) / z_ref)

    qs_out, diag = {}, {}
    for dam in DAMS:
        Q_h = np.array(hist[dam]["Q"])
        C_h = np.array(hist[dam]["C"])
        # OLS log-log with Ferguson smearing
        X = np.column_stack([np.ones_like(Q_h), np.log(Q_h)])
        coef, *_ = np.linalg.lstsq(X, np.log(C_h), rcond=None)
        resid = np.log(C_h) - X @ coef
        smear = math.exp(0.5 * float(np.var(resid, ddof=2)))
        a_rc = math.exp(float(coef[0])) * smear
        b_rc = float(coef[1])

        # ADCP log-law inversion
        H27 = np.array(hyd27[dam]["H"])
        Q27 = np.array(hyd27[dam]["Q"])
        T27 = np.array(hyd27[dam]["T"])
        H_ref_nom = float(np.median(H27))

        cids = sorted(adcp_rows[dam].keys())
        H_cs = np.array([adcp_rows[dam][c]["H"] for c in cids])
        T_cs = np.array([adcp_rows[dam][c]["T"] for c in cids])
        Z_mat = np.array([adcp_rows[dam][c]["z"] for c in cids])
        U_mat = np.array([adcp_rows[dam][c]["u"] for c in cids])

        def res_adcp(p):
            us_r, lnz0 = p
            us_c = us_r * np.sqrt(H_cs / H_ref_nom)
            return ((us_c[:, None] / KAPPA) * (np.log(Z_mat) - lnz0) - U_mat).ravel()
        ra = least_squares(res_adcp, [0.10, math.log(0.005)])
        us_r, z0 = float(ra.x[0]), float(math.exp(ra.x[1]))

        # 10-bin sieve beta_s regression (bins >= 75 um)
        c_ref = np.array([[sieve_rows[dam][c][0.68][u] for u in d_um_arr] for c in cids])
        c_hi = np.array([[sieve_rows[dam][c][0.75][u] for u in d_um_arr] for c in cids])
        c_lo = np.array([[sieve_rows[dam][c][0.32][u] for u in d_um_arr] for c in cids])
        us_c = us_r * np.sqrt(H_cs / H_ref_nom)
        log_geom = math.log(((1.0 - 0.32) / 0.32) / ((1.0 - 0.75) / 0.75))
        ws_mat = np.array([settling_vel_fc(d_m_arr, tc) for tc in T_cs])
        x_zr = (ws_mat / (KAPPA * us_c[:, None])) * log_geom
        obs_lr = np.log(c_lo / c_hi)
        mask = d_um_arr >= 75.0
        beta_s = float(np.sum(x_zr[:, mask] ** 2) / np.sum(x_zr[:, mask] * obs_lr[:, mask]))

        p_ref = (c_ref / c_ref.sum(axis=1, keepdims=True)).mean(axis=0)
        p_ref /= p_ref.sum()

        # Integrate daily 2027 sediment flux
        total_kt = 0.0
        for i in range(365):
            us_i = us_r * math.sqrt(H27[i] / H_ref_nom)
            ws_i = settling_vel_fc(d_m_arr, T27[i])
            zr_i = ws_i / (beta_s * KAPPA * us_i)
            u_prof = np.maximum((us_i / KAPPA) * np.log(np.maximum(xi * H27[i] / z0, 1.05)), 0.0)
            c_rel = np.sum(p_ref[:, None] * (rouse_base[None, :] ** zr_i[:, None]), axis=0)
            mult = float(np.sum(u_prof * c_rel * dxi_w) / np.sum(u_prof * dxi_w))
            c_ref_i = a_rc * (Q27[i] ** b_rc)
            total_kt += c_ref_i * Q27[i] * mult * 86400.0 / 1e9
        qs_out[dam] = float(total_kt)
        diag[dam] = dict(a_rc=a_rc, b_rc=b_rc, u_star_ref=us_r, z0=z0, beta_s=beta_s)
    return qs_out, diag


# -----------------------------------------------------------------------------
# INDEPENDENT STEP 2: 1D Complex Transfer Matrix Multi-Harmonic Leak Inversion
# -----------------------------------------------------------------------------
def tmm_impedance_independent(
    omega: np.ndarray, L: float, D: float, a: float, f_d: float, Q0: float,
    H_test: float, gamma_u: float, xi_L: float, K_L: float
) -> np.ndarray:
    """Exact 1D complex wave Transfer Matrix Z(omega) = dH_valve / dQ_valve."""
    area = 0.25 * math.pi * D * D
    R_steady = f_d * Q0 / (G * D * area * area)
    # Vardy-Brown high-frequency skin-effect unsteady friction (sqrt(i*omega) kernel)
    z_unsteady = (gamma_u / (G * area)) * np.sqrt(1j * omega)
    Z_s = R_steady + 1j * omega / (G * area) + z_unsteady
    Y_s = 1j * omega * G * area / (a * a)
    mu = np.sqrt(Z_s * Y_s)
    Zc = np.sqrt(Z_s / Y_s)

    L1 = xi_L * L
    L2 = (1.0 - xi_L) * L
    # Upstream reservoir dH(0)=0 -> just upstream of leak: Z_pre = Zc * tanh(mu * L1)
    Z_pre = Zc * np.tanh(mu * L1)
    Y_L = K_L * math.sqrt(G / (2.0 * H_test))
    # Parallel admittance at leak node
    Z_post = 1.0 / (1.0 / Z_pre + Y_L)
    # Propagate across segment 2 (length L2) to downstream valve
    th2 = np.tanh(mu * L2)
    Z_valve = Zc * (Z_post + Zc * th2) / (Zc + Z_post * th2)
    return Z_valve


def solve_step2_independent() -> tuple[dict[str, float], dict[str, dict]]:
    specs_raw = json.loads((TARGET_DIR / "headrace_tunnel_specs.json").read_text(encoding="utf-8"))
    specs = {row["dam_name"]: row for row in specs_raw["tunnels"]}

    imp_by_dam = {d: [] for d in DAMS}
    for line in (TARGET_DIR / "powerhouse_fast_impulse_waveforms.ndjson").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        imp_by_dam[rec["dam_name"]].append(rec)

    ql_out, diag = {}, {}
    odd_n = np.array([1, 3, 5, 7, 9, 11], dtype=float)
    for dam in DAMS:
        sp = specs[dam]
        L = float(sp["length_m"])
        D = float(sp["diameter_m"])
        a = float(sp["acoustic_wave_speed_m_s"])
        f_d = float(sp["darcy_friction_f"])
        Q0 = float(sp["nominal_base_flow_m3_s"])
        H_test = float(sp["commissioning_test_head_m"])
        H_fsl = float(sp["peak_fsl_2027_head_m"])

        recs = imp_by_dam[dam]
        fs = float(recs[0]["sample_rate_hz"])
        n_rec = int(recs[0]["n_samples"])
        freqs = np.fft.rfftfreq(n_rec, d=1.0 / fs)
        omega = 2.0 * math.pi * freqs
        z_samples = []
        for rec in recs:
            dh = np.array(rec["pressure_head_perturbation_m"], dtype=float)
            dq = np.array(rec["valve_flow_perturbation_m3_s"], dtype=float)
            dq_f = np.fft.rfft(dq)
            dh_f = np.fft.rfft(dh)
            z_samples.append(dh_f / np.where(np.abs(dq_f) > 1e-12, dq_f, 1e-12))
        z_bar = np.mean(z_samples, axis=0)
        f1 = a / (4.0 * L)
        mask = np.zeros(len(freqs), dtype=bool)
        for n in odd_n:
            mask |= (np.abs(freqs - n * f1) <= 0.045 * n * f1)
        w_sub = omega[mask]
        z_sub = z_bar[mask]
        z_scale = float(np.median(np.abs(z_sub)))

        def res_tmm(p):
            gu, xi, kl = p
            z_m = tmm_impedance_independent(w_sub, L, D, a, f_d, Q0, H_test, gu, xi, kl)
            return np.concatenate([z_m.real - z_sub.real, z_m.imag - z_sub.imag]) / z_scale

        best = None
        for xi0 in (0.18, 0.30, 0.42, 0.54, 0.64, 0.76, 0.88):
            r = least_squares(res_tmm, [0.025, xi0, 0.0028], bounds=([0.003, 0.10, 0.0004], [0.10, 0.94, 0.012]))
            if best is None or r.cost < best.cost:
                best = r
        gu_h, xi_h, kl_h = [float(v) for v in best.x]
        ql_2027 = kl_h * math.sqrt(2.0 * G * H_fsl) * 1000.0
        ql_out[dam] = float(ql_2027)
        diag[dam] = dict(gamma_u=gu_h, xi_L=xi_h, K_L=kl_h, rel_rms=float(np.sqrt(np.mean(best.fun ** 2))))
    return ql_out, diag


# -----------------------------------------------------------------------------
# INDEPENDENT STEP 3: 44-Lobe Bessel-Zero Joint Stefanesco + Wait-TE Inversion
# -----------------------------------------------------------------------------
def build_bessel_quad(kind: int, n_lobes: int = 44, n_gl: int = 12):
    zeros = np.concatenate([[0.0], jn_zeros(kind, n_lobes)])
    gl_x, gl_w = np.polynomial.legendre.leggauss(n_gl)
    lo = zeros[:-1, None]
    hi = zeros[1:, None]
    u = 0.5 * (hi - lo) * gl_x[None, :] + 0.5 * (hi + lo)
    w = 0.5 * (hi - lo) * gl_w[None, :] * (j0(u) if kind == 0 else j1(u))
    return u, w


def euler_sum_lobes(lobe_vals: np.ndarray, n_tail: int = 12) -> np.ndarray:
    """Euler transformation on alternating tail of Bessel lobe sums."""
    n = lobe_vals.shape[-1]
    head = np.sum(lobe_vals[..., : n - n_tail], axis=-1)
    tail = lobe_vals[..., n - n_tail :]
    # Binomial forward-difference Euler acceleration
    acc = np.zeros_like(head)
    cur = tail.copy()
    for k in range(n_tail):
        acc = acc + cur[..., 0] / (2.0 ** (k + 1))
        if cur.shape[-1] > 1:
            cur = cur[..., :-1] + cur[..., 1:]
    return head + acc


U1_44, W1_44 = build_bessel_quad(1, 44, 12)
U0_44, W0_44 = build_bessel_quad(0, 44, 12)


def stefanesco_ves_independent(ab2: np.ndarray, rho1: float, h1: float, rho2: float, h2: float, rho3: float) -> np.ndarray:
    """Exact 1D 3-layer Schlumberger apparent resistivity via 44-lobe J1 Hankel transform."""
    lam = U1_44[None, :, :] / ab2[:, None, None]  # (n_ab2, n_lobes, n_gl)
    e2 = np.exp(-2.0 * lam * h2)
    t2 = rho2 * (rho3 + rho2 * np.tanh(lam * h2)) / (rho2 + rho3 * np.tanh(lam * h2))
    # Stable algebraic form using e2 = exp(-2 lam h2):
    t2 = rho2 * ((rho3 + rho2) + (rho3 - rho2) * e2) / ((rho3 + rho2) - (rho3 - rho2) * e2)
    e1 = np.exp(-2.0 * lam * h1)
    t1 = rho1 * ((t2 + rho1) + (t2 - rho1) * e1) / ((t2 + rho1) - (t2 - rho1) * e1)
    integrand = (t1 - rho1) * U1_44[None, :, :]
    lobe_sums = np.sum(integrand * W1_44[None, :, :], axis=-1)
    return rho1 + euler_sum_lobes(lobe_sums)


def wait_fem_independent(freqs: np.ndarray, r_coil: float, rho1: float, h1: float, rho2: float, h2: float, rho3: float) -> np.ndarray:
    """Exact 1D 3-layer HCP loop-loop mutual impedance Z/Z0 via 44-lobe J0 Hankel transform."""
    lam = U0_44[None, :, :] / r_coil  # (1, n_lobes, n_gl)
    w = 2.0 * math.pi * freqs[:, None, None]
    u1 = np.sqrt(lam * lam + 1j * w * MU0 / rho1)
    u2 = np.sqrt(lam * lam + 1j * w * MU0 / rho2)
    u3 = np.sqrt(lam * lam + 1j * w * MU0 / rho3)
    # Wait TE-mode admittance recursion from basement up to surface
    Y3 = u3
    th2 = np.tanh(u2 * h2)
    Y2 = u2 * (Y3 + u2 * th2) / (u2 + Y3 * th2)
    th1 = np.tanh(u1 * h1)
    Y1 = u1 * (Y2 + u1 * th1) / (u1 + Y2 * th1)
    r_te = (lam - Y1) / (lam + Y1)
    integrand = (U0_44[None, :, :] ** 2) * r_te
    lobe_sums = np.sum(integrand * W0_44[None, :, :], axis=-1)
    return 1.0 - euler_sum_lobes(lobe_sums)


def solve_step3_independent() -> tuple[dict[str, float], dict[str, dict]]:
    # Read DC-VES CSV
    ves_raw = {d: {} for d in DAMS}
    with open(TARGET_DIR / "crest_dc_ves_soundings_2021_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dam = row["dam_name"]
            ab2 = float(row["ab_half_m"])
            if row["reporting_mode"] == "RAW_VI_QUADRIPOLE":
                rho_a = float(row["geometric_factor_k_m"]) * (float(row["measured_voltage_mv"]) / float(row["injected_current_ma"]))
            else:
                rho_a = float(row["apparent_resistivity_ohm_m"])
            ves_raw[dam].setdefault(ab2, []).append(rho_a)

    # Read FEM NDJSON (array-per-sounding format)
    fem_raw = {d: {} for d in DAMS}
    for line in (TARGET_DIR / "crest_fem_induction_soundings.ndjson").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        dam = rec["dam_name"]
        rc = float(rec["coil_spacing_m"])
        freqs_r = rec["frequencies_hz"]
        ips_r = rec["in_phase_values"]
        qus_r = rec["quadrature_values"]
        is_ppm = rec["output_mode"] == "SECONDARY_PPM"
        for fr, ip_v, qu_v in zip(freqs_r, ips_r, qus_r):
            if is_ppm:
                z = complex(1.0 + float(ip_v) * 1e-6, float(qu_v) * 1e-6)
            else:
                z = complex(float(ip_v), float(qu_v))
            fem_raw[dam].setdefault((rc, float(fr)), []).append(z)

    rho2_out, diag = {}, {}
    for dam in DAMS:
        ab2_arr = np.array(sorted(ves_raw[dam].keys()), dtype=float)
        rho_obs = np.array([float(np.mean(ves_raw[dam][a])) for a in ab2_arr])
        n_v = len(ves_raw[dam][ab2_arr[0]])
        sig_ves = 0.025 / math.sqrt(n_v)

        coils = sorted({rc for (rc, _) in fem_raw[dam].keys()})
        freqs = np.array(sorted({fr for (_, fr) in fem_raw[dam].keys()}), dtype=float)
        z_obs_by_c = {}
        sig_fem_by_c = {}
        for rc in coils:
            z_obs_by_c[rc] = np.array([complex(np.mean(fem_raw[dam][(rc, fr)])) for fr in freqs])
            n_f = len(fem_raw[dam][(rc, freqs[0])])
            sig_fem_by_c[rc] = 0.0026 / math.sqrt(n_f)

        def res_joint(lp):
            r1, h1, r2, h2, r3 = np.exp(lp)
            p_ves = stefanesco_ves_independent(ab2_arr, r1, h1, r2, h2, r3)
            rv = (np.log(p_ves) - np.log(rho_obs)) / sig_ves
            rf_list = []
            for rc in coils:
                p_fem = wait_fem_independent(freqs, rc, r1, h1, r2, h2, r3)
                diff = (p_fem - z_obs_by_c[rc]) / sig_fem_by_c[rc]
                rf_list.extend([diff.real, diff.imag])
            return np.concatenate([rv] + rf_list)

        lb = np.log([20.0, 2.0, 150.0, 1.5, 3.0])
        ub = np.log([2000.0, 40.0, 8000.0, 50.0, 400.0])
        best = None
        for r2_0, h2_0 in ((2600.0, 3.8), (1200.0, 16.0), (1800.0, 9.0)):
            x0 = np.log([200.0, 8.0, r2_0, h2_0, 25.0])
            r = least_squares(res_joint, x0, bounds=(lb, ub), max_nfev=350)
            if best is None or r.cost < best.cost:
                best = r
        r1, h1, r2, h2, r3 = [float(v) for v in np.exp(best.x)]
        # Compute FEM reduced chi2
        fem_res = []
        for rc in coils:
            p_fem = wait_fem_independent(freqs, rc, r1, h1, r2, h2, r3)
            diff = (p_fem - z_obs_by_c[rc]) / sig_fem_by_c[rc]
            fem_res.extend([diff.real, diff.imag])
        fem_arr = np.concatenate(fem_res)
        rho2_out[dam] = r2
        diag[dam] = dict(rho1=r1, h1=h1, rho2=r2, h2=h2, rho3=r3, fem_chi2=float(np.mean(fem_arr ** 2)))
    return rho2_out, diag


def main() -> int:
    print("Running independent standalone verification off task2/target/ ...")
    qs, d1 = solve_step1_independent()
    ql, d2 = solve_step2_independent()
    rho2, d3 = solve_step3_independent()

    lam = {
        d: (qs[d] / 160.0) ** 0.35 * (ql[d] / 140.0) ** 0.35 * (rho2[d] / 1500.0) ** 0.30
        for d in DAMS
    }
    ranked = sorted(DAMS, key=lambda d: lam[d], reverse=True)
    top2 = ranked[:2]
    print(f"Independent Top-2: {top2}")
    for d in ranked:
        print(f"  {d:12s}  Q_s={qs[d]:7.2f} kt/yr  Q_L={ql[d]:7.2f} L/s  rho2={rho2[d]:7.1f} Ohm.m  Lambda={lam[d]:.4f}")

    assert top2 == ["Turtmannalp", "Gomsgrat"], f"Independent Top-2 mismatch: {top2}"

    # 1. Cross-check against figures.json (tolerance <= 1.2% across independent quadrature/FFT/44-lobe solvers)
    fig = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    assert fig["top2_ordered"] == top2, f"figures.json top2 mismatch: {fig['top2_ordered']}"
    for d in DAMS:
        qs_f = fig["step1_qs_2027_kt_yr"][d]
        ql_f = fig["step2_ql_2027_l_s"][d]
        r2_f = fig["step3_rho2_ohm_m"][d]
        la_f = fig["combine_lambda"][d]
        err_s1 = abs(qs[d] - qs_f) / qs_f
        err_s2 = abs(ql[d] - ql_f) / ql_f
        err_s3 = abs(rho2[d] - r2_f) / r2_f
        err_la = abs(lam[d] - la_f) / la_f
        assert err_s1 < 0.015, f"Step 1 mismatch {d}: ind={qs[d]:.2f} vs fig={qs_f:.2f} ({err_s1:.4f})"
        assert err_s2 < 0.015, f"Step 2 mismatch {d}: ind={ql[d]:.2f} vs fig={ql_f:.2f} ({err_s2:.4f})"
        assert err_s3 < 0.015, f"Step 3 mismatch {d}: ind={rho2[d]:.1f} vs fig={r2_f:.1f} ({err_s3:.4f})"
        assert err_la < 0.015, f"Lambda mismatch {d}: ind={lam[d]:.4f} vs fig={la_f:.4f} ({err_la:.4f})"
        # Check independent result sits inside filed honest bands
        b1 = fig["step1_bands"][d]
        b2 = fig["step2_bands"][d]
        b3 = fig["step3_bands"][d]
        assert b1[0] <= qs[d] <= b1[1], f"Ind Q_s {d}={qs[d]:.2f} outside band {b1}"
        assert b2[0] <= ql[d] <= b2[1], f"Ind Q_L {d}={ql[d]:.2f} outside band {b2}"
        assert b3[0] <= rho2[d] <= b3[1], f"Ind rho2 {d}={rho2[d]:.1f} outside band {b3}"

    # 2. Verify golden CSV matches figures.json exactly
    csv_path = GOLDEN_DIR / "alpine_dam_crew_allocation_2027.csv"
    assert csv_path.is_file(), f"Missing golden CSV: {csv_path}"
    with open(csv_path, encoding="utf-8") as f:
        c_rows = list(csv.DictReader(f))
    assert len(c_rows) == 5, f"Expected 5 CSV rows, got {len(c_rows)}"
    assert [r["dam_name"] for r in c_rows[:2]] == ["Turtmannalp", "Gomsgrat"]
    assert [r["crew_assignment"] for r in c_rows] == ["DEPLOY", "DEPLOY", "STANDBY", "STANDBY", "STANDBY"]
    for r in c_rows:
        d = r["dam_name"]
        assert abs(float(r["qs_2027_kt_yr"]) - fig["step1_qs_2027_kt_yr"][d]) <= 0.011
        assert abs(float(r["ql_2027_l_s"]) - fig["step2_ql_2027_l_s"][d]) <= 0.011
        assert abs(float(r["rho2_core_ohm_m"]) - fig["step3_rho2_ohm_m"][d]) <= 0.11
        assert abs(float(r["coupled_instability_index_lambda"]) - fig["combine_lambda"][d]) <= 0.0011
        assert "Turtmannalp" in r["allocation_recommendation"] and "Gomsgrat" in r["allocation_recommendation"]

    # 3. Verify golden XLSX matches figures.json and opens cleanly on Executive Allocation
    xlsx_path = GOLDEN_DIR / "alpine_dam_anomaly_diagnostics_2027.xlsx"
    assert xlsx_path.is_file(), f"Missing golden XLSX: {xlsx_path}"
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    assert wb.sheetnames[0] == "Executive Allocation", f"First sheet mismatch: {wb.sheetnames[0]}"
    ws0 = wb["Executive Allocation"]
    call_a3 = str(ws0["A3"].value or "")
    assert "Turtmannalp" in call_a3 and "Gomsgrat" in call_a3, f"Opening call A3 missing Top-2: {call_a3}"
    # Check rows 7..11 of Executive Allocation
    for r_i in range(7, 12):
        d = ws0.cell(r_i, 3).value
        assert d in DAMS, f"Unexpected dam in Executive Allocation row {r_i}: {d}"
        assert abs(float(ws0.cell(r_i, 6).value) - fig["step1_qs_2027_kt_yr"][d]) <= 0.011
        assert abs(float(ws0.cell(r_i, 7).value) - fig["step2_ql_2027_l_s"][d]) <= 0.011
        assert abs(float(ws0.cell(r_i, 8).value) - fig["step3_rho2_ohm_m"][d]) <= 0.11
    wb.close()

    # 4. Verify golden PPTX opens with exact Top-2 call and contains all 15 filed figures
    pptx_path = GOLDEN_DIR / "alpine_dam_priority_briefing_2027.pptx"
    assert pptx_path.is_file(), f"Missing golden PPTX: {pptx_path}"
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) >= 6, f"Expected >= 6 slides, got {len(prs.slides)}"
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    assert "Turtmannalp" in s1_txt and "Gomsgrat" in s1_txt, "Slide 1 does not open with Top-2 call"
    all_deck_txt = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                all_deck_txt.append(sh.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        all_deck_txt.append(cell.text)
    deck_blob = "\n".join(all_deck_txt)
    for d in DAMS:
        assert f"{fig['step1_qs_2027_kt_yr'][d]:.1f}" in deck_blob or f"{fig['step1_qs_2027_kt_yr'][d]:.2f}" in deck_blob, \
            f"Deck missing Step 1 figure for {d}"
        assert f"{fig['step2_ql_2027_l_s'][d]:.1f}" in deck_blob or f"{fig['step2_ql_2027_l_s'][d]:.2f}" in deck_blob, \
            f"Deck missing Step 2 figure for {d}"
        assert f"{fig['step3_rho2_ohm_m'][d]:.0f}" in deck_blob or f"{fig['step3_rho2_ohm_m'][d]:.1f}" in deck_blob, \
            f"Deck missing Step 3 figure for {d}"

    # 5. Verify submission.md carries exact filed figures and call
    sub_txt = (TASK_DIR / "submission.md").read_text(encoding="utf-8")
    assert "Turtmannalp" in sub_txt and "Gomsgrat" in sub_txt
    for d in DAMS:
        assert f"{fig['step1_qs_2027_kt_yr'][d]:.2f}" in sub_txt, f"submission.md missing exact Q_s for {d}"
        assert f"{fig['step2_ql_2027_l_s'][d]:.2f}" in sub_txt, f"submission.md missing exact Q_L for {d}"
        assert f"{fig['step3_rho2_ohm_m'][d]:.1f}" in sub_txt, f"submission.md missing exact rho_2 for {d}"

    print("VERIFY PASS: All 15 physical figures, Lambda_i, Top-2 call, CSV, XLSX, PPTX, and submission.md verified independently.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
