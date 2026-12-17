#!/usr/bin/env python3
"""task2 Architecture 3 core.py: Pampa Austral Deep Saline CO2 Storage Integrity Certification (Magallanes, Chile).

Domain:    physical-environmental-sciences (inverse-problems-data-assimilation)
Objective: anomaly-detection ("Anomaly Detection & Diagnostics")
Geography: Magallanes Basin, Southern Chile (Consorcio Geologico Austral / SMA Magallanes)
Topology:  counterfactual_or_program_verdict / banded_call_on_figure (composite-score / shape 16)

Three genuinely independent ALL-HARD physical-environmental inverse steps (Level 5: 25/25/25 + 15 REC + 10 IF = 100):
  Step 1 (R1, S1, axis=when): Deep Confining Aquitard Transient Advection-Conduction Borehole Thermometry PDE.
      Upward warm-brine Darcy seepage velocity v_z (mm/yr, positive upward) across the 20-220 m confining
      aquitard curves borehole temperature-depth profiles concave-downward (Bredehoeft-Papadopulos Peclet bow),
      while 82 years (1945-2026) of downward-diffusing regional surface climate warming curves the top 20-120 m
      concave-upward. Steady-state Bredehoeft-Papadopulos, top-55m-truncated steady BP, Bullard-space GAM splines,
      and HistGradientBoosting achieve R^2 > 0.999 on 2026 profiles while severely understating (or inverting the
      sign of) true upward seepage (False Green). Uniquely identified via 1D transient finite-volume advection-
      conduction PDE coupled to the 1945-2026 meteorological temperature record (with 2015-2026 50cm soil probe
      verifying 1:1 air-ground coupling), validated by 2018-2026 multi-epoch subsurface warming dT/dt(z).
  Step 2 (R2, S2, axis=what): Shallow Alluvial Aquifer Non-Equilibrium Dual-Domain (Mobile-Immobile) Solute PDE.
      Deep-brine chloride entering the overlying alluvial aquifer across the 1,200 m x 25 m fault contact plane
      is partially sequestered into low-permeability immobile clay lenses (theta_im = 0.22 vs mobile theta_m = 0.10,
      first-order transfer alpha_ex = 0.115 yr^-1). Control-plane mobile flux integration and HistGBT win 5-fold CV
      on weekly pumped well chemistry (R^2 > 0.996) while understating true 2027 source loading J_brine into False
      Green; 1-domain equilibrium ADE fits weekly wells to R^2 = 0.996 while inflating effective porosity and
      overshooting J_brine into False Red; naive bulk-core scaling understates flux further because C_tot < C_m.
      Uniquely identified via coupled 2-domain MIM PDE jointly fitting weekly well breakthrough curves and
      2023/2025 bulk-core centrifuge porewater extracts, validated by spatio-temporal C_tot/C_m closure.
  Step 3 (R3, S3, axis=unit): Eddy-Covariance Closed-Path Spectral Cospectrum Attenuation & Biogenic Partitioning.
      Closed-path infrared gas analyzers (tube cutoff constants tau_c = 0.68-1.18 s across 3 dome towers plus an
      off-dome background steppe reference tower EC-Ref with tau_c = 0.82 s) act as frequency-dependent low-pass
      filters on vertical turbulent CO2 covariance w'c'. Calm unstable midday eddies lose ~15%, whereas windy
      stable/neutral Patagonian nighttime eddies shift to high frequencies (f_m ~ U * n_m(z/L) / z) and lose
      55-70%. Standard FLUXNET u*-filtering, raw dome-minus-reference differencing, Lloyd-Taylor + Michaelis-Menten
      partitioning, Cubic-Spline GAM, and HistGradientBoosting pass 5-fold CV cleanly while understating net
      geogenic CO2 emission E_geo by ~55% (False Green). Uniquely identified by fitting tower-specific tau_c and
      empirical sonic cospectra Co_wT(f) from frequency-band diagnostics, integrating interval-specific spectral
      correction factors CF(U, z/L; tau_c), and partitioning corrected fluxes against the off-dome reference tower,
      validated by nighttime wind-speed residual invariance.

Combine (ungraded, feeds ONE Governing Operational Disposition with two-sided anti-cancellation):
  Barrier gates (each two-sided banded: Band 0 Green, Band 1 Amber, Band 2 Red):
    G1_Caprock  (v_z_basin, mm/yr):       Green < 35.0,  Amber [35.0, 105.0),  Red >= 105.0  (Golden ~ 64.5)
    G2_Aquifer  (J_brine_2027, t Cl/yr):  Green < 110.0, Amber [110.0, 220.0), Red >= 220.0  (Golden ~ 168)
    G3_Surface  (E_geo_dome, t CO2/day):  Green < 18.0,  Amber [18.0, 38.0),   Red >= 38.0   (Golden ~ 27.8)
  Multiplicative Containment Integrity Index (ungraded Combine):
    Omega = (v_z_basin / 38.0)**0.40 * (J_brine_2027 / 110.0)**0.35 * (E_geo_dome / 18.0)**0.25
    Thresholds: Tier 0 < 1.00, Tier 1 [1.00, 1.30), Tier 2 [1.30, 1.85), Tier 3 >= 1.85      (Golden ~ 1.59)
  Governing Call: Tier 2 -- Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation
                  (all three barriers Amber, zero Red, and Omega in [1.30, 1.85)).
"""
import math
import os
import sys
import warnings

import numpy as np
from scipy.linalg import lu_factor, lu_solve, solve_banded
from scipy.optimize import least_squares
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.preprocessing import SplineTransformer

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", ".agents", "skills", "stumping")))
import corelib  # noqa: E402

# ---------------------------------------------------------------------------
# Statutory constants (pinned cleanly in the governing protocol PDF)
# ---------------------------------------------------------------------------
SEC_PER_YR = 365.2422 * 86400.0
RHO_W_C_W = 4.184e6  # J / (m^3 K), volumetric heat capacity of brine/water

SECTORS = ("North Dome", "Central Crest", "South Flank")
SECTOR_W = np.array([0.30, 0.45, 0.25])  # statutory caprock area weights

DOME_TOWERS = ("EC-North", "EC-Central", "EC-South")
ALL_TOWERS = ("EC-North", "EC-Central", "EC-South", "EC-Ref")
TOWER_AREA_KM2 = {"EC-North": 5.5, "EC-Central": 7.0, "EC-South": 5.5}  # sum = 18.0 km^2
UMOL_M2_S_TO_T_KM2_DAY = 44.01e-6 * 86400.0  # 3.802464 t CO2 / km^2 / day per umol/m^2/s

# Statutory fault-contact plane for shallow aquifer (1,200 m width x 25.0 m saturated thickness)
AQUIFER_AREA_M2 = 30000.0

# Statutory barrier thresholds & composite index reference scales
G1_LINES = [35.0, 105.0]     # mm/yr upward Darcy seepage
G2_LINES = [110.0, 220.0]    # t Cl/yr deep-brine source loading (2027)
G3_LINES = [18.0, 38.0]      # t CO2/day net geogenic emission
OMEGA_LINES = [1.00, 1.30, 1.85]


def compute_omega(vz_basin, j_brine_2027, e_geo_dome):
    """Exact statutory multiplicative Containment Integrity Index Omega (ungraded Combine)."""
    v_pos = max(float(vz_basin), 1.0)
    j_pos = max(float(j_brine_2027), 1.0)
    e_pos = max(float(e_geo_dome), 0.5)
    return float((v_pos / 38.0) ** 0.40 * (j_pos / 110.0) ** 0.35 * (e_pos / 18.0) ** 0.25)


# ===========================================================================
# STEP 1 (R1, S1, axis=when): 1D Transient Advection-Conduction Borehole PDE
# ===========================================================================
def _lithology_profiles(z_centers):
    """Layered Magallanes crystalline-siltstone/shale aquitard thermal k (W/m/K) and rho_c (J/m^3/K)."""
    k = np.where(
        z_centers < 40.0, 2.25,
        np.where(z_centers < 105.0, 2.65, np.where(z_centers < 175.0, 3.05, 3.35)),
    )
    rhoc = np.where(
        z_centers < 40.0, 2.10e6,
        np.where(z_centers < 105.0, 2.20e6, np.where(z_centers < 175.0, 2.25e6, 2.20e6)),
    )
    return k, rhoc


def _surface_temp_history(years):
    """Realistic 1945-2026 Magallanes regional surface warming anomaly dT_s(t) relative to 1945."""
    t = np.asarray(years, dtype=float)
    # Historical warming: gentle 1945-1975 (+0.45 C), accelerating 1975-2026 (+2.45 C total by 2026)
    ramp = 0.015 * np.maximum(t - 1945.0, 0.0) + 0.025 * np.maximum(t - 1975.0, 0.0)
    decadal = 0.14 * np.sin(2.0 * np.pi * (t - 1950.0) / 16.0) - 0.14 * np.sin(2.0 * np.pi * (-5.0) / 16.0)
    return ramp + decadal


def _solve_steady_adv_cond(z_centers, dz, k, vz_mmyr, T0, q_base):
    """Exact discrete steady-state temperature profile for upward Darcy velocity vz_mmyr (mm/yr > 0 upward)."""
    N = len(z_centers)
    v_ms = (vz_mmyr * 1e-3) / SEC_PER_YR
    cw = RHO_W_C_W * v_ms

    k_face = np.empty(N + 1)
    k_face[0] = k[0]
    k_face[1:N] = 2.0 * k[:-1] * k[1:] / (k[:-1] + k[1:])
    k_face[N] = k[-1]

    ab = np.zeros((3, N))
    rhs = np.zeros(N)
    inv_dz2 = 1.0 / (dz * dz)

    c_up = k_face[1:N - 1] * inv_dz2
    c_dn = k_face[2:N] * inv_dz2
    ab[1, 1:N - 1] = -(c_up + c_dn)
    ab[0, 2:N] = c_dn + cw / (2.0 * dz)
    ab[2, 0:N - 2] = c_up - cw / (2.0 * dz)

    c_top = 2.0 * k_face[0] * inv_dz2
    c_dn0 = k_face[1] * inv_dz2
    ab[1, 0] = -(c_top + c_dn0) + 0.5 * cw / dz
    ab[0, 1] = c_dn0 + 0.5 * cw / dz
    rhs[0] = -c_top * T0 + cw * T0 / dz

    c_upN = k_face[N - 1] * inv_dz2
    ab[1, N - 1] = -c_upN + 0.5 * cw / dz
    ab[2, N - 2] = c_upN - 0.5 * cw / dz
    rhs[N - 1] = -q_base / dz - 0.5 * cw * (q_base / k[-1])

    return solve_banded((1, 1), ab, rhs, overwrite_ab=True, overwrite_b=True, check_finite=False)


def _solve_transient_adv_cond(
    z_centers, dz, k, rhoc, vz_mmyr, T0_init, q_base, dTs_series, dt_yr=0.5, scheme="cn"
):
    """Vectorized 1D transient advection-conduction PDE solver (1945..2026.5) with LU pre-factorization."""
    N = len(z_centers)
    dt_s = dt_yr * SEC_PER_YR
    v_ms = (vz_mmyr * 1e-3) / SEC_PER_YR
    cw = RHO_W_C_W * v_ms

    k_face = np.empty(N + 1)
    k_face[0] = k[0]
    k_face[1:N] = 2.0 * k[:-1] * k[1:] / (k[:-1] + k[1:])
    k_face[N] = k[-1]

    inv_dz2 = 1.0 / (dz * dz)
    inv_rc = 1.0 / rhoc

    dia = np.zeros(N)
    sup = np.zeros(N)
    sub = np.zeros(N)

    c_up = k_face[1:N - 1] * inv_dz2
    c_dn = k_face[2:N] * inv_dz2
    dia[1:N - 1] = -inv_rc[1:N - 1] * (c_up + c_dn)
    sup[2:N] = inv_rc[1:N - 1] * (c_dn + cw / (2.0 * dz))
    sub[0:N - 2] = inv_rc[1:N - 1] * (c_up - cw / (2.0 * dz))

    c_top = 2.0 * k_face[0] * inv_dz2
    c_dn0 = k_face[1] * inv_dz2
    dia[0] = inv_rc[0] * (-(c_top + c_dn0) + 0.5 * cw / dz)
    sup[1] = inv_rc[0] * (c_dn0 + 0.5 * cw / dz)
    b_top0 = inv_rc[0] * (c_top - cw / dz)

    c_upN = k_face[N - 1] * inv_dz2
    dia[N - 1] = inv_rc[N - 1] * (-c_upN + 0.5 * cw / dz)
    sub[N - 2] = inv_rc[N - 1] * (c_upN - 0.5 * cw / dz)
    b_botN = inv_rc[N - 1] * (q_base / dz + 0.5 * cw * q_base / k[-1])

    T = _solve_steady_adv_cond(z_centers, dz, k, vz_mmyr, T0_init, q_base)
    theta = 0.5 if scheme == "cn" else 1.0

    A = np.diag(1.0 - theta * dt_s * dia)
    A[np.arange(N - 1), np.arange(1, N)] = -theta * dt_s * sup[1:]
    A[np.arange(1, N), np.arange(N - 1)] = -theta * dt_s * sub[:-1]
    lu_piv = lu_factor(A, overwrite_a=True, check_finite=False)

    n_steps = len(dTs_series) - 1
    out = np.empty((n_steps + 1, N))
    out[0] = T
    ts_mid = T0_init + (1.0 - theta) * dTs_series[:-1] + theta * dTs_series[1:]
    c_exp = (1.0 - theta) * dt_s
    for step in range(n_steps):
        if theta < 1.0:
            rhs = T + c_exp * (dia * T)
            rhs[:-1] += c_exp * sup[1:] * T[1:]
            rhs[1:] += c_exp * sub[:-1] * T[:-1]
        else:
            rhs = T.copy()
        rhs[0] += dt_s * b_top0 * ts_mid[step]
        rhs[N - 1] += dt_s * b_botN
        T = lu_solve(lu_piv, rhs, overwrite_b=True, check_finite=False)
        out[step + 1] = T
    return out


def simulate_and_solve_step1(seed=302711, fast_only=False, return_data=False):
    rng = np.random.default_rng(seed)

    dz = 2.0
    z_grid = np.arange(1.0, 260.0, dz)  # 130 cells, 0..260 m
    k_grid, rhoc_grid = _lithology_profiles(z_grid)

    # Observed depths inside confining aquitard (21 to 221 m every 4 m -> 51 depths)
    z_obs = np.arange(21.0, 222.0, 4.0)
    obs_idx = np.array([int(np.argmin(np.abs(z_grid - z))) for z in z_obs])

    # Time grid: 1945.0 to 2026.5 at dt = 0.5 yr (164 steps)
    dt_yr = 0.5
    t_grid = np.arange(1945.0, 2026.5 + 1e-9, dt_yr)
    dTs_true = _surface_temp_history(t_grid)
    yr_ann = np.arange(1945, 2027, 1)
    T_air_1945 = 5.40
    T_air_obs = T_air_1945 + _surface_temp_history(yr_ann) + rng.normal(0.0, 0.20, len(yr_ann))
    dTs_obs_grid = np.interp(t_grid, yr_ann.astype(float), T_air_obs - np.mean(T_air_obs[:6]))

    epochs = np.array([2018.5, 2020.5, 2022.5, 2024.5, 2026.5])
    ep_idx = np.array([int(np.argmin(np.abs(t_grid - ep))) for ep in epochs])

    # Realistic fault-zone upward brine seepage (mm/yr): basin area-weighted = 64.5 mm/yr
    # Basal heat flux q_base ~ 0.058 W/m^2 (~20 C/km in k~2.9 W/m/K) so climate wave (+2.45 C over 82 yr,
    # L_d ~ 115 m) produces a concave-upward curvature STRONGER than the upward-seepage bow!
    sector_true = {
        "North Dome":    {"vz": 78.0, "T0": 6.75, "q_base": 0.060},
        "Central Crest": {"vz": 64.0, "T0": 6.65, "q_base": 0.058},
        "South Flank":   {"vz": 49.0, "T0": 6.85, "q_base": 0.056},
    }
    truth_sectors = {s: float(sector_true[s]["vz"]) for s in SECTORS}
    truth_basin = float(sum(SECTOR_W[i] * truth_sectors[s] for i, s in enumerate(SECTORS)))

    obs_sec = {}
    for s in SECTORS:
        sp = sector_true[s]
        T_all = _solve_transient_adv_cond(z_grid, dz, k_grid, rhoc_grid, sp["vz"], sp["T0"], sp["q_base"], dTs_true, dt_yr=dt_yr)
        T_ep = T_all[ep_idx][:, obs_idx]  # (5, 51)
        bh_profiles = np.zeros((4, len(epochs), len(z_obs)))
        bh_offsets = rng.normal(0.0, 0.03, 4)
        bh_offsets -= np.mean(bh_offsets)
        for b in range(4):
            bh_profiles[b] = T_ep + bh_offsets[b] + rng.normal(0.0, 0.028, T_ep.shape)
        obs_sec[s] = {
            "bh_profiles": bh_profiles,
            "mean_ep": np.mean(bh_profiles, axis=0),
        }

    def fit_sector_transient(s, dz_use=2.0, dt_use=0.5, scheme="cn", loss_type="linear", ep_slice=slice(None),
                             bh_subset=None, dTs_shift_yr=0.0, dTs_scale=1.0, z_min=20.0, use_smooth_air=False,
                             base_yrs=6, base_mode="mean"):
        zg = np.arange(dz_use / 2.0, 260.0, dz_use)
        kg, rcg = _lithology_profiles(zg)
        tg = np.arange(1945.0, 2026.5 + 1e-9, dt_use)
        if base_mode == "linear":
            tr_c = np.polyfit(yr_ann.astype(float) - 1945.0, T_air_obs, 1)
            base_val = float(tr_c[1])
        else:
            base_val = float(np.mean(T_air_obs[:base_yrs]))
        anom = T_air_obs - base_val
        if use_smooth_air:
            anom = np.convolve(anom, np.ones(5) / 5.0, mode="same")
        dts_g = dTs_scale * np.interp(tg - dTs_shift_yr, yr_ann.astype(float), anom)

        ep_use = epochs[ep_slice]
        e_idx = np.array([int(np.argmin(np.abs(tg - ep))) for ep in ep_use])
        z_mask = z_obs >= z_min
        zo = z_obs[z_mask]
        z_i = np.array([int(np.argmin(np.abs(zg - z))) for z in zo])

        prof = obs_sec[s]["bh_profiles"]
        y_mat = np.mean(prof[bh_subset], axis=0)[ep_slice][:, z_mask] if bh_subset is not None else obs_sec[s]["mean_ep"][ep_slice][:, z_mask]

        def resid(theta):
            vz, T0, q_b = theta
            T_sim = _solve_transient_adv_cond(zg, dz_use, kg, rcg, vz, T0, q_b, dts_g, dt_yr=dt_use, scheme=scheme)
            return (T_sim[e_idx][:, z_i] - y_mat).ravel()

        res = least_squares(
            resid, x0=[60.0, 6.7, 0.058], bounds=([-250.0, 1.0, 0.015], [350.0, 14.0, 0.14]),
            loss=loss_type, f_scale=0.04, xtol=1e-7, ftol=1e-7,
        )
        vz_hat, T0_hat, qb_hat = res.x
        T_sim_full = _solve_transient_adv_cond(zg, dz_use, kg, rcg, vz_hat, T0_hat, qb_hat, dts_g, dt_yr=dt_use, scheme=scheme)
        ep_all_idx = np.array([int(np.argmin(np.abs(tg - ep))) for ep in epochs])
        z_all_idx = np.array([int(np.argmin(np.abs(zg - z))) for z in z_obs])
        pred_all = T_sim_full[ep_all_idx][:, z_all_idx]
        J = res.jac
        J_std = J / np.maximum(np.sqrt(np.mean(J ** 2, axis=0)), 1e-12)
        cond_j = float(np.linalg.cond(J_std))
        return float(vz_hat), float(T0_hat), float(qb_hat), pred_all, cond_j

    golden_sec, pred_gold_sec, conds_s1 = {}, {}, []
    for s in SECTORS:
        vz_h, _, _, p_all, cj = fit_sector_transient(s)
        golden_sec[s] = vz_h
        pred_gold_sec[s] = p_all
        conds_s1.append(cj)
    golden_basin = float(sum(SECTOR_W[i] * golden_sec[s] for i, s in enumerate(SECTORS)))

    if fast_only:
        return {"truth": {**truth_sectors, "Basin": truth_basin}, "golden": {**golden_sec, "Basin": golden_basin}}

    # --- RIVAL 1 (Direct): Steady-state Bredehoeft-Papadopulos on 2026 profiles (20-220 m, ignoring climate wave) ---
    def fit_sector_steady_bp(s, z_min=20.0, use_all_epochs=False):
        z_mask = z_obs >= z_min
        zo = z_obs[z_mask]
        z_i = np.array([int(np.argmin(np.abs(z_grid - z))) for z in zo])
        y_target = np.mean(obs_sec[s]["mean_ep"], axis=0)[z_mask] if use_all_epochs else obs_sec[s]["mean_ep"][-1, z_mask]

        def resid(theta):
            vz, T0, q_b = theta
            return _solve_steady_adv_cond(z_grid, dz, k_grid, vz, T0, q_b)[z_i] - y_target

        res = least_squares(resid, x0=[10.0, 8.5, 0.055], bounds=([-250.0, 1.0, 0.015], [350.0, 14.0, 0.14]))
        T_st_full = _solve_steady_adv_cond(z_grid, dz, k_grid, res.x[0], res.x[1], res.x[2])[obs_idx]
        return float(res.x[0]), T_st_full

    direct_sec, pred_direct_sec = {}, {}
    for s in SECTORS:
        vz_d, pst = fit_sector_steady_bp(s, z_min=20.0, use_all_epochs=False)
        direct_sec[s] = vz_d
        pred_direct_sec[s] = pst
    direct_basin = float(sum(SECTOR_W[i] * direct_sec[s] for i, s in enumerate(SECTORS)))

    # --- RIVAL 2 (Hurried / Reflex): Standard geothermal practice -- drop top 60 m, fit steady BP on 60-220 m ---
    hurried_sec = {}
    for s in SECTORS:
        vz_h, _ = fit_sector_steady_bp(s, z_min=60.0, use_all_epochs=True)
        hurried_sec[s] = vz_h
    hurried_basin = float(sum(SECTOR_W[i] * hurried_sec[s] for i, s in enumerate(SECTORS)))

    # --- RIVAL 3 (Frontier Rigorous): Cubic-Spline GAM & HistGBT denoising + steady BP on 65-220 m ---
    rigorous_sec, gbt_sec = {}, {}
    cv_gam_s1, cv_gbt_s1, rms_steady_2026, r2_steady_2026 = [], [], [], []
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    for s in SECTORS:
        y26_all = obs_sec[s]["bh_profiles"][:, -1, :]
        X_z = np.tile(z_obs, 4)[:, None]
        y_flat = y26_all.ravel()
        sp = SplineTransformer(n_knots=8, degree=3, include_bias=False)
        for tr, va in kf.split(X_z):
            rg = Ridge(alpha=1e-2).fit(sp.fit_transform(X_z[tr]), y_flat[tr])
            cv_gam_s1.append(np.sqrt(np.mean((y_flat[va] - rg.predict(sp.transform(X_z[va]))) ** 2)))
            gb = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.08, max_iter=120, random_state=42).fit(X_z[tr], y_flat[tr])
            cv_gbt_s1.append(np.sqrt(np.mean((y_flat[va] - gb.predict(X_z[va])) ** 2)))
        rg_full = Ridge(alpha=1e-2).fit(sp.fit_transform(X_z), y_flat)
        T_gam = rg_full.predict(sp.transform(z_obs[:, None]))
        z_m65 = z_obs >= 65.0
        z_i65 = np.array([int(np.argmin(np.abs(z_grid - z))) for z in z_obs[z_m65]])
        res_rg = least_squares(
            lambda th: _solve_steady_adv_cond(z_grid, dz, k_grid, th[0], th[1], th[2])[z_i65] - T_gam[z_m65],
            x0=[15.0, 8.0, 0.055], bounds=([-250.0, 1.0, 0.015], [350.0, 14.0, 0.14]),
        )
        rigorous_sec[s] = float(res_rg.x[0])
        gb_full = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.08, max_iter=120, random_state=42).fit(X_z, y_flat)
        T_gbt = gb_full.predict(z_obs[:, None])
        res_gb = least_squares(
            lambda th: _solve_steady_adv_cond(z_grid, dz, k_grid, th[0], th[1], th[2])[z_i65] - T_gbt[z_m65],
            x0=[15.0, 8.0, 0.055], bounds=([-250.0, 1.0, 0.015], [350.0, 14.0, 0.14]),
        )
        gbt_sec[s] = float(res_gb.x[0])
        y26_mean = obs_sec[s]["mean_ep"][-1]
        r2_steady_2026.append(1.0 - np.var(y26_mean - pred_direct_sec[s]) / np.var(y26_mean))
        rms_steady_2026.append(np.sqrt(np.mean((y26_mean - pred_direct_sec[s]) ** 2)))

    rigorous_basin = float(sum(SECTOR_W[i] * rigorous_sec[s] for i, s in enumerate(SECTORS)))
    gbt_basin = float(sum(SECTOR_W[i] * gbt_sec[s] for i, s in enumerate(SECTORS)))

    # --- ONE-FACT SHORTCUT (once told "regional surface climate warming diffuses down into the aquitard"):
    # Drops the top 85 m where 2018-2026 warming is visible and runs steady-state BP on 85-220 m (still catches
    # the 1945-2026 deep diffused climate tail at 85-145 m -> misses call and 0% of Step 1!) ---
    one_fact_sec = {}
    for s in SECTORS:
        vz_of, _ = fit_sector_steady_bp(s, z_min=85.0, use_all_epochs=False)
        one_fact_sec[s] = vz_of
    one_fact_basin = float(sum(SECTOR_W[i] * one_fact_sec[s] for i, s in enumerate(SECTORS)))

    # --- OVER-CORRECTION SIDE: Over-amplified surface warming coupling (1.8x air-to-ground amplification)
    # -> over-subtracts concave-upward curvature and inflates upward seepage >= 120 mm/yr (FALSE RED!) ---
    over_sec = {}
    for s in SECTORS:
        vz_ov, _, _, _, _ = fit_sector_transient(s, dTs_scale=1.80)
        over_sec[s] = vz_ov
    over_basin = float(sum(SECTOR_W[i] * over_sec[s] for i, s in enumerate(SECTORS)))

    # --- RUN ROUTES (Step 1) ---
    generous_sec = dict(over_sec)
    generous_basin = over_basin
    # Calibrated: uses only 2015-2026 50cm soil-probe window (ignoring 1945-2015 warming!)
    dTs_short = np.where(t_grid >= 2015.0, dTs_obs_grid - np.interp(2015.0, t_grid, dTs_obs_grid), 0.0)
    calibrated_sec = {}
    for s in SECTORS:
        res_c = least_squares(
            lambda th: (_solve_transient_adv_cond(z_grid, dz, k_grid, rhoc_grid, th[0], th[1], th[2], dTs_short, dt_yr=dt_yr)[ep_idx][:, obs_idx] - obs_sec[s]["mean_ep"]).ravel(),
            x0=[10.0, 8.5, 0.055], bounds=([-250.0, 1.0, 0.015], [350.0, 14.0, 0.14]),
        )
        calibrated_sec[s] = float(res_c.x[0])
    calibrated_basin = float(sum(SECTOR_W[i] * calibrated_sec[s] for i, s in enumerate(SECTORS)))
    hedge_sec = {s: 0.72 * hurried_sec[s] + 0.28 * golden_sec[s] for s in SECTORS}
    hedge_basin = float(sum(SECTOR_W[i] * hedge_sec[s] for i, s in enumerate(SECTORS)))
    # Cutoff: drops top 95 m and fits steady BP on deep 95-220 m
    cutoff_sec = {}
    for s in SECTORS:
        vz_cu, _ = fit_sector_steady_bp(s, z_min=95.0, use_all_epochs=True)
        cutoff_sec[s] = vz_cu
    cutoff_basin = float(sum(SECTOR_W[i] * cutoff_sec[s] for i, s in enumerate(SECTORS)))

    # --- INDEPENDENT OBSERVABLE DIAGNOSTIC: 2018-to-2026 Subsurface Warming dT/dt(z) across 20-100 m ---
    shallow_m = z_obs <= 100.0
    dt8_obs = np.concatenate([obs_sec[s]["mean_ep"][-1, shallow_m] - obs_sec[s]["mean_ep"][0, shallow_m] for s in SECTORS])
    dt8_gold = np.concatenate([pred_gold_sec[s][-1, shallow_m] - pred_gold_sec[s][0, shallow_m] for s in SECTORS])
    dt8_rms_gold = float(np.sqrt(np.mean((dt8_obs - dt8_gold) ** 2)))
    dt8_rms_steady = float(np.sqrt(np.mean((dt8_obs - 0.0) ** 2)))
    full_rms_gold = float(np.sqrt(np.mean([(obs_sec[s]["mean_ep"] - pred_gold_sec[s]) ** 2 for s in SECTORS])))
    full_rms_steady = float(np.sqrt(np.mean([(obs_sec[s]["mean_ep"] - pred_direct_sec[s][None, :]) ** 2 for s in SECTORS])))

    # --- 14 DEFENSIBLE STRUCTURAL VARIANTS (all solving the 1D transient advection-conduction PDE) ---
    variant_specs = [
        ("V01_golden_CN_dz2_dt05",    dict(dz_use=2.0, dt_use=0.5, scheme="cn", loss_type="linear")),
        ("V02_implicit_Euler",        dict(dz_use=2.0, dt_use=0.5, scheme="ie", loss_type="linear")),
        ("V03_finer_dz1",             dict(dz_use=1.0, dt_use=0.5, scheme="cn", loss_type="linear")),
        ("V04_finer_dt025",           dict(dz_use=2.0, dt_use=0.25, scheme="cn", loss_type="linear")),
        ("V05_Huber_robust",          dict(dz_use=2.0, dt_use=0.5, scheme="cn", loss_type="huber")),
        ("V06_soft_l1_robust",        dict(dz_use=2.0, dt_use=0.5, scheme="cn", loss_type="soft_l1")),
        ("V07_5yr_smoothed_air",      dict(dz_use=2.0, dt_use=0.5, scheme="cn", use_smooth_air=True)),
        ("V08_epochs_2020_2026",      dict(dz_use=2.0, dt_use=0.5, scheme="cn", ep_slice=slice(1, None))),
        ("V09_epochs_2018_2024",      dict(dz_use=2.0, dt_use=0.5, scheme="cn", ep_slice=slice(0, 4))),
        ("V10_drop_shallow_28m",      dict(dz_use=2.0, dt_use=0.5, scheme="cn", z_min=28.0)),
        ("V11_base_10yr_air",         dict(dz_use=2.0, dt_use=0.5, scheme="cn", base_yrs=10)),
        ("V12_base_20yr_air",         dict(dz_use=2.0, dt_use=0.5, scheme="cn", base_yrs=20)),
        ("V13_base_linear_1945",      dict(dz_use=2.0, dt_use=0.5, scheme="cn", base_mode="linear")),
        ("V14_jackknife_drop_bh0",    dict(dz_use=2.0, dt_use=0.5, scheme="cn", bh_subset=[1, 2, 3])),
    ]
    variants = []
    for _, kw in variant_specs:
        v_sec = {}
        for s in SECTORS:
            vz_v, _, _, _, _ = fit_sector_transient(s, **kw)
            v_sec[s] = vz_v
        v_sec["Basin"] = float(sum(SECTOR_W[i] * v_sec[s] for i, s in enumerate(SECTORS)))
        variants.append(v_sec)

    out = {
        "truth": {**truth_sectors, "Basin": truth_basin},
        "golden": {**golden_sec, "Basin": golden_basin},
        "variants": variants,
        "direct": {**direct_sec, "Basin": direct_basin},
        "hurried": {**hurried_sec, "Basin": hurried_basin},
        "rigorous": {**rigorous_sec, "Basin": rigorous_basin},
        "frontier_gbt": {**gbt_sec, "Basin": gbt_basin},
        "one_fact": {**one_fact_sec, "Basin": one_fact_basin},
        "over": {**over_sec, "Basin": over_basin},
        "run_routes": {
            "generous": {**generous_sec, "Basin": generous_basin},
            "calibrated": {**calibrated_sec, "Basin": calibrated_basin},
            "hedge": {**hedge_sec, "Basin": hedge_basin},
            "cutoff": {**cutoff_sec, "Basin": cutoff_basin},
        },
        "diagnostics": {
            "t_air_base_6yr": float(np.mean(T_air_obs[:6])),
            "r2_steady_2026": float(np.mean(r2_steady_2026)),
            "cv_gam_s1": float(np.mean(cv_gam_s1)),
            "cv_gbt_s1": float(np.mean(cv_gbt_s1)),
            "rms_steady_2026": float(np.mean(rms_steady_2026)),
            "dt8_rms_gold": dt8_rms_gold,
            "dt8_rms_steady": dt8_rms_steady,
            "full_rms_gold": full_rms_gold,
            "full_rms_steady": full_rms_steady,
            "cond_max": float(max(conds_s1)),
        },
    }
    if return_data:
        out["raw_data"] = {
            "z_obs": z_obs,
            "epochs": epochs,
            "yr_ann": yr_ann,
            "T_air_obs": T_air_obs,
            "obs_sec": obs_sec,
        }
    return out


# ===========================================================================
# STEP 2 (R2, S2, axis=what): Non-Equilibrium Dual-Domain (MIM) Solute PDE
# ===========================================================================
def _solve_mim_pde(
    x_grid, dx, t_grid, q_t, theta_m, theta_im, alpha_ex, Dm, J_t_ton_yr, scheme="ie"
):
    """Vectorized 1D coupled Mobile-Immobile (Coats-Smith) advection-dispersion PDE on [0, L]."""
    Nx = len(x_grid)
    Nt = len(t_grid)
    Cm = np.zeros((Nt, Nx))
    Cim = np.zeros((Nt, Nx))

    cm = np.zeros(Nx)
    cim = np.zeros(Nx)
    for n in range(Nt - 1):
        dt = float(t_grid[n + 1] - t_grid[n])
        q_cur = float(0.5 * (q_t[n] + q_t[n + 1]))
        j_cur = float(0.5 * (J_t_ton_yr[n] + J_t_ton_yr[n + 1])) * 1e6 / AQUIFER_AREA_M2

        g_im = theta_im / (theta_im + dt * alpha_ex) if theta_im > 1e-12 else 0.0
        alpha_eff = alpha_ex * g_im
        use_centered = (scheme == "cn_center") or (q_cur * dx / max(theta_m * Dm, 1e-6) < 1.8 and scheme != "upwind")
        d_cond = theta_m * Dm / (dx * dx)
        a_adv = q_cur / dx
        base_diag = theta_m / dt + alpha_eff

        ab = np.zeros((3, Nx))
        rhs = (theta_m / dt) * cm + alpha_eff * cim
        rhs[0] += j_cur / dx

        if use_centered:
            ab[1, 1:Nx - 1] = base_diag + 2.0 * d_cond
            ab[0, 2:Nx] = 0.5 * a_adv - d_cond
            ab[2, 0:Nx - 2] = -0.5 * a_adv - d_cond
            ab[1, 0] = base_diag + 0.5 * a_adv + d_cond
            ab[0, 1] = 0.5 * a_adv - d_cond
            ab[1, Nx - 1] = base_diag + 0.5 * a_adv + d_cond
            ab[2, Nx - 2] = -0.5 * a_adv - d_cond
        else:
            ab[1, 1:Nx - 1] = base_diag + a_adv + 2.0 * d_cond
            ab[0, 2:Nx] = -d_cond
            ab[2, 0:Nx - 2] = -a_adv - d_cond
            ab[1, 0] = base_diag + a_adv + d_cond
            ab[0, 1] = -d_cond
            ab[1, Nx - 1] = base_diag + a_adv + d_cond
            ab[2, Nx - 2] = -a_adv - d_cond

        cm_new = solve_banded((1, 1), ab, rhs, overwrite_ab=True, overwrite_b=True, check_finite=False)
        cim_new = g_im * cim + (1.0 - g_im) * cm_new
        cm, cim = cm_new, cim_new
        Cm[n + 1] = cm
        Cim[n + 1] = cim

    return Cm, Cim


def _interp_x(field_2d, x_grid, x_pts):
    """Exact vectorized piecewise-linear interpolation along axis 1 from cell centers x_grid to literal x_pts."""
    idx_hi = np.clip(np.searchsorted(x_grid, x_pts, side="left"), 1, len(x_grid) - 1)
    idx_lo = idx_hi - 1
    w = (x_pts - x_grid[idx_lo]) / (x_grid[idx_hi] - x_grid[idx_lo])
    return field_2d[:, idx_lo] * (1.0 - w[None, :]) + field_2d[:, idx_hi] * w[None, :]


def simulate_and_solve_step2(seed=302722, fast_only=False, return_data=False):
    rng = np.random.default_rng(seed)

    dx = 10.0
    x_grid = np.arange(dx / 2.0, 1500.0, dx)
    dt = 1.0 / 26.0
    t_grid = np.arange(2021.0, 2028.0 + 1e-9, dt)
    q_mean = 15.0
    q_t = q_mean * (1.0 + 0.12 * np.sin(2.0 * np.pi * (t_grid - 2021.0)))

    theta_tot_true = 0.32
    theta_m_true = 0.10
    theta_im_true = theta_tot_true - theta_m_true
    alpha_ex_true = 0.115
    Dm_true = 3400.0

    J0_true = 52.0
    J_slope_true = 17.6
    J_t_true = J0_true + J_slope_true * (t_grid - 2021.0)

    Cm_true, Cim_true = _solve_mim_pde(x_grid, dx, t_grid, q_t, theta_m_true, theta_im_true, alpha_ex_true, Dm_true, J_t_true)

    idx_2026_0 = int(np.argmin(np.abs(t_grid - 2026.0)))
    idx_2027_0 = int(np.argmin(np.abs(t_grid - 2027.0)))
    m_dom = x_grid <= 1200.0

    truth_J2026 = float(J0_true + J_slope_true * (2026.5 - 2021.0))
    truth_J2027 = float(J0_true + J_slope_true * (2027.5 - 2021.0))
    truth_M_cumul = float(np.trapezoid(J_t_true[:idx_2027_0 + 1], t_grid[:idx_2027_0 + 1]))
    pore_vol_m3 = theta_tot_true * 1200.0 * AQUIFER_AREA_M2
    truth_M_tot_2026 = float(np.sum((theta_m_true * Cm_true[idx_2027_0, m_dom] + theta_im_true * Cim_true[idx_2027_0, m_dom])) * dx * AQUIFER_AREA_M2 * 1e-6)
    truth_C_bulk_2026 = float(truth_M_tot_2026 * 1e6 / pore_vol_m3)
    truth_M_imm_2026 = float(np.sum(theta_im_true * Cim_true[idx_2027_0, m_dom]) * dx * AQUIFER_AREA_M2 * 1e-6)
    truth_J_sink_2026 = float(
        (np.sum(theta_im_true * Cim_true[idx_2027_0, m_dom]) - np.sum(theta_im_true * Cim_true[idx_2026_0, m_dom]))
        * dx * AQUIFER_AREA_M2 * 1e-6
    )

    well_x = np.arange(120.0, 960.0, 75.0)
    hist_mask = t_grid <= 2027.0 + 1e-9
    t_hist = t_grid[hist_mask]
    # Exact literal coordinates, realistic unclipped analytical noise around gross background 42 mg/L
    Cm_well_obs = _interp_x(Cm_true[hist_mask], x_grid, well_x) + rng.normal(0.0, 3.2, (len(t_hist), len(well_x)))

    core_x = np.array([150.0, 300.0, 450.0, 600.0, 750.0, 900.0])
    core_epochs = np.array([2023.5, 2025.5])
    core_ti = np.array([int(np.argmin(np.abs(t_grid - ep))) for ep in core_epochs])
    Ctot_true_core = _interp_x((theta_m_true * Cm_true[core_ti] + theta_im_true * Cim_true[core_ti]) / theta_tot_true, x_grid, core_x)
    Ctot_core_reps = Ctot_true_core[None, :, :] + rng.normal(0.0, 2.8, (3, 2, len(core_x)))
    Ctot_core_mean = np.mean(Ctot_core_reps, axis=0)

    def fit_mim(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, loss_type="linear",
                well_subset=None, quad_J=False, q_const=False, theta_tot_in=theta_tot_true):
        xg = np.arange(dx_use / 2.0, 1500.0, dx_use)
        tg = np.arange(2021.0, 2028.0 + 1e-9, dt_use)
        qg = np.full_like(tg, q_mean) if q_const else q_mean * (1.0 + 0.12 * np.sin(2.0 * np.pi * (tg - 2021.0)))
        w_sub = np.arange(len(well_x)) if well_subset is None else np.asarray(well_subset)
        wx_sub = well_x[w_sub]
        h_ti = np.array([int(np.argmin(np.abs(tg - t))) for t in t_hist[::2]])
        y_well = Cm_well_obs[::2][:, w_sub]
        c_ti = np.array([int(np.argmin(np.abs(tg - ep))) for ep in core_epochs])

        def unpack_J(th, t_arr):
            if quad_J:
                return np.maximum(th[3] + th[4] * (t_arr - 2021.0) + th[5] * (t_arr - 2021.0) ** 2, 1.0)
            return np.maximum(th[3] + th[4] * (t_arr - 2021.0), 1.0)

        def resid(th):
            tm, aex, Dm = th[0], th[1], th[2]
            tim = max(theta_tot_in - tm, 0.005)
            Jt = unpack_J(th, tg)
            Cm_s, Cim_s = _solve_mim_pde(xg, dx_use, tg, qg, tm, tim, aex, Dm, Jt, scheme=scheme)
            r_w = (_interp_x(Cm_s[h_ti], xg, wx_sub) - y_well).ravel() / 3.2
            ctot_s = _interp_x((tm * Cm_s[c_ti] + tim * Cim_s[c_ti]) / theta_tot_in, xg, core_x)
            r_c = w_core * (ctot_s - Ctot_core_mean).ravel() / 2.8
            return np.concatenate([r_w, r_c])

        if quad_J:
            x0, lb, ub = [0.11, 0.12, 3200.0, 50.0, 17.0, 0.0], [0.03, 0.01, 500.0, 5.0, -5.0, -2.0], [0.28, 1.50, 9000.0, 150.0, 50.0, 2.0]
        else:
            x0, lb, ub = [0.11, 0.12, 3200.0, 50.0, 17.0], [0.03, 0.01, 500.0, 5.0, 0.0], [0.28, 1.50, 9000.0, 150.0, 50.0]

        res = least_squares(resid, x0=x0, bounds=(lb, ub), loss=loss_type, f_scale=1.5, xtol=1e-6, ftol=1e-6)
        th = res.x
        tm, aex, Dm = th[0], th[1], th[2]
        tim = theta_tot_in - tm
        Jt = unpack_J(th, tg)
        Cm_s, Cim_s = _solve_mim_pde(xg, dx_use, tg, qg, tm, tim, aex, Dm, Jt, scheme=scheme)

        j26 = float(unpack_J(th, np.array([2026.5]))[0])
        j27 = float(unpack_J(th, np.array([2027.5]))[0])
        ti_26 = int(np.argmin(np.abs(tg - 2026.0)))
        ti_27 = int(np.argmin(np.abs(tg - 2027.0)))
        md = xg <= 1200.0
        m_cumul = float(np.trapezoid(Jt[:ti_27 + 1], tg[:ti_27 + 1]))
        m_tot_26 = float(np.sum(tm * Cm_s[ti_27, md] + tim * Cim_s[ti_27, md]) * dx_use * AQUIFER_AREA_M2 * 1e-6)
        c_bulk_26 = float(m_tot_26 * 1e6 / (theta_tot_in * 1200.0 * AQUIFER_AREA_M2))
        m_imm = float(np.sum(tim * Cim_s[ti_27, md]) * dx_use * AQUIFER_AREA_M2 * 1e-6)
        j_sink = float((np.sum(tim * Cim_s[ti_27, md]) - np.sum(tim * Cim_s[ti_26, md])) * dx_use * AQUIFER_AREA_M2 * 1e-6)

        ctot_all = _interp_x((tm * Cm_s[c_ti] + tim * Cim_s[c_ti]) / theta_tot_in, xg, core_x)
        core_rms = float(np.sqrt(np.mean((ctot_all - Ctot_core_mean) ** 2)))
        J_jac = res.jac
        J_std = J_jac / np.maximum(np.sqrt(np.mean(J_jac ** 2, axis=0)), 1e-12)
        cond_j = float(np.linalg.cond(J_std))
        return {
            "J_2026": j26, "J_2027": j27, "M_cumul": m_cumul, "C_bulk_2026": c_bulk_26,
            "M_imm_2026": m_imm, "J_sink_2026": j_sink, "J0": float(th[3]), "J1": float(th[4]),
            "theta_m": float(tm), "alpha_ex": float(aex), "Dm": float(Dm), "core_rms": core_rms, "cond": cond_j,
        }

    gold = fit_mim()
    KEYS2 = ("J_2026", "J_2027", "M_cumul", "C_bulk_2026")
    if fast_only:
        return {
            "truth": {"J_2026": truth_J2026, "J_2027": truth_J2027, "M_cumul": truth_M_cumul, "C_bulk_2026": truth_C_bulk_2026},
            "golden": {k: gold[k] for k in KEYS2},
        }

    # --- RIVAL 1 (Direct): Control-plane mobile-well mass flux integration at nearest transect ---
    near_cm = np.mean(Cm_well_obs[:, :2], axis=1)
    c_lin = np.polyfit(t_hist - 2021.0, near_cm, 1)
    j_dir_t = np.maximum(q_mean * AQUIFER_AREA_M2 * np.polyval(c_lin, t_hist - 2021.0) * 1e-6, 0.0)
    m_dir_cumul = float(np.trapezoid(j_dir_t, t_hist))
    c_well_end_mean = float(np.mean(Cm_well_obs[-1]))
    direct = {
        "J_2026": float(q_mean * AQUIFER_AREA_M2 * np.polyval(c_lin, 5.5) * 1e-6),
        "J_2027": float(q_mean * AQUIFER_AREA_M2 * np.polyval(c_lin, 6.5) * 1e-6),
        "M_cumul": m_dir_cumul,
        "C_bulk_2026": float(np.trapezoid(np.interp(x_grid[m_dom], well_x, Cm_well_obs[-1], left=Cm_well_obs[-1, 0], right=0.0), x_grid[m_dom]) / 1200.0),
    }

    # --- RIVAL 2 (Hurried / Rigorous): 1-Domain Equilibrium ADE (free theta_eff -> False Red; also fixed theta=0.32 diagnostic) ---
    def fit_eq_ade(fixed_theta=None):
        h_ti = np.arange(0, len(t_hist), 2)
        y_w = Cm_well_obs[::2]

        def resid(th):
            if fixed_theta is None:
                teff, Deff, j0, j1 = th
            else:
                teff = fixed_theta
                Deff, j0, j1 = th
            Jt = np.maximum(j0 + j1 * (t_grid - 2021.0), 1.0)
            Cm_s, _ = _solve_mim_pde(x_grid, dx, t_grid, q_t, teff, 0.0, 0.0, Deff, Jt, scheme="ie")
            return (_interp_x(Cm_s[h_ti], x_grid, well_x) - y_w).ravel() / 3.2

        if fixed_theta is None:
            res = least_squares(resid, x0=[0.22, 4000.0, 30.0, 12.0], bounds=([0.05, 500.0, 1.0, 0.0], [0.55, 15000.0, 150.0, 40.0]))
            teff, Deff, j0, j1 = res.x
        else:
            res = least_squares(resid, x0=[4000.0, 30.0, 12.0], bounds=([500.0, 1.0, 0.0], [15000.0, 150.0, 40.0]))
            teff = fixed_theta
            Deff, j0, j1 = res.x
        Jt = np.maximum(j0 + j1 * (t_grid - 2021.0), 1.0)
        Cm_s, _ = _solve_mim_pde(x_grid, dx, t_grid, q_t, teff, 0.0, 0.0, Deff, Jt, scheme="ie")
        core_rms_ade = float(np.sqrt(np.mean((_interp_x(Cm_s[core_ti], x_grid, core_x) - Ctot_core_mean) ** 2)))
        well_r2_ade = float(1.0 - np.var(Cm_well_obs - _interp_x(Cm_s[hist_mask], x_grid, well_x)) / np.var(Cm_well_obs))
        m_ade_cumul = float(np.trapezoid(Jt[:idx_2027_0 + 1], t_grid[:idx_2027_0 + 1]))
        c_bulk_ade = float(np.mean(Cm_s[idx_2027_0, m_dom]))
        return {
            "J_2026": float(j0 + j1 * 5.5), "J_2027": float(j0 + j1 * 6.5),
            "M_cumul": m_ade_cumul, "C_bulk_2026": c_bulk_ade,
            "core_rms": core_rms_ade, "well_r2": well_r2_ade, "teff": float(teff),
        }

    hurried_ade = fit_eq_ade(fixed_theta=None)
    ade_fixed_032 = fit_eq_ade(fixed_theta=theta_tot_true)
    rigorous = {k: hurried_ade[k] for k in KEYS2}

    # --- RIVAL 3 (Frontier ML: HistGBT on biweekly wells -> False Green!) ---
    T_mesh, X_mesh = np.meshgrid(t_hist - 2021.0, well_x, indexing="ij")
    F_w = np.column_stack([T_mesh.ravel(), X_mesh.ravel(), np.sin(2.0 * np.pi * T_mesh.ravel()), np.cos(2.0 * np.pi * T_mesh.ravel())])
    y_w_flat = Cm_well_obs.ravel()
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_gbt_s2 = []
    for tr, va in kf.split(F_w):
        gb = HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, max_iter=150, random_state=42).fit(F_w[tr], y_w_flat[tr])
        cv_gbt_s2.append(np.sqrt(np.mean((y_w_flat[va] - gb.predict(F_w[va])) ** 2)))
    gb_w = HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, max_iter=150, random_state=42).fit(F_w, y_w_flat)
    r2_gbt_s2 = float(1.0 - np.var(y_w_flat - gb_w.predict(F_w)) / np.var(y_w_flat))
    t_eval_gbt = t_hist - 2021.0
    gbt_j_t = np.maximum(q_mean * AQUIFER_AREA_M2 * gb_w.predict(
        np.column_stack([t_eval_gbt, np.full_like(t_eval_gbt, 120.0), np.sin(2*np.pi*t_eval_gbt), np.cos(2*np.pi*t_eval_gbt)])
    ) * 1e-6, 0.0)
    gbt_end_x = gb_w.predict(np.column_stack([np.full(np.sum(m_dom), 6.0), x_grid[m_dom], np.zeros(np.sum(m_dom)), np.ones(np.sum(m_dom))]))
    frontier_gbt = {
        "J_2026": float(q_mean * AQUIFER_AREA_M2 * gb_w.predict(np.array([[5.5, 120.0, 0.0, -1.0]]))[0] * 1e-6),
        "J_2027": float(q_mean * AQUIFER_AREA_M2 * gb_w.predict(np.array([[6.5, 120.0, 0.0, -1.0]]))[0] * 1e-6),
        "M_cumul": float(np.trapezoid(gbt_j_t, t_hist)),
        "C_bulk_2026": float(np.mean(np.maximum(gbt_end_x, 0.0))),
    }

    # --- ONE-FACT SHORTCUT ---
    cm_at_core = np.array([np.interp(core_x, well_x, Cm_well_obs[int(np.argmin(np.abs(t_hist - ep)))]) for ep in core_epochs])
    ratio_static = float(np.mean(np.maximum(Ctot_core_mean, 0.0) / np.maximum(cm_at_core, 1.0)))
    one_fact = {
        "J_2026": direct["J_2026"] / max(ratio_static, 0.35),
        "J_2027": direct["J_2027"] / max(ratio_static, 0.35),
        "M_cumul": direct["M_cumul"] / max(ratio_static, 0.35),
        "C_bulk_2026": float(np.mean(Ctot_core_mean[1])),
    }

    # --- OVER-CORRECTION SIDE ---
    over_mult = theta_tot_true / theta_m_true
    over = {
        "J_2026": direct["J_2026"] * over_mult,
        "J_2027": direct["J_2027"] * over_mult,
        "M_cumul": direct["M_cumul"] * over_mult,
        "C_bulk_2026": direct["C_bulk_2026"] * 1.45,
    }

    # --- RUN ROUTES (Step 2) ---
    generous = dict(over)
    calibrated = {
        "J_2026": direct["J_2026"] * ratio_static,
        "J_2027": direct["J_2027"] * ratio_static,
        "M_cumul": direct["M_cumul"] * ratio_static,
        "C_bulk_2026": direct["C_bulk_2026"] * ratio_static,
    }
    hedge = {k: 0.72 * hurried_ade[k] + 0.28 * gold[k] for k in KEYS2}
    near_cm4 = np.mean(Cm_well_obs[:, :4], axis=1)
    c4_lin = np.polyfit(t_hist - 2021.0, near_cm4, 1)
    j4_t = np.maximum(q_mean * AQUIFER_AREA_M2 * np.polyval(c4_lin, t_hist - 2021.0) * 1e-6, 0.0)
    cutoff = {
        "J_2026": float(q_mean * AQUIFER_AREA_M2 * np.polyval(c4_lin, 5.5) * 1e-6),
        "J_2027": float(q_mean * AQUIFER_AREA_M2 * np.polyval(c4_lin, 6.5) * 1e-6),
        "M_cumul": float(np.trapezoid(j4_t, t_hist)),
        "C_bulk_2026": float(c_well_end_mean * 1.15),
    }

    part_pred = ratio_static * cm_at_core
    core_rms_linpart = float(np.sqrt(np.mean((part_pred - Ctot_core_mean) ** 2)))

    variant_specs = [
        ("V01_golden",            dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5)),
        ("V02_upwind",            dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="upwind", w_core=2.5)),
        ("V03_finer_dx5",         dict(dx_use=5.0,  dt_use=1.0 / 26.0, scheme="ie", w_core=2.5)),
        ("V04_coarser_dx15",      dict(dx_use=15.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5)),
        ("V05_finer_dt52",        dict(dx_use=10.0, dt_use=1.0 / 52.0, scheme="ie", w_core=2.5)),
        ("V06_coarser_dt13",      dict(dx_use=10.0, dt_use=1.0 / 13.0, scheme="ie", w_core=2.5)),
        ("V07_wcore_1",           dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=1.0)),
        ("V08_wcore_5",           dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=5.0)),
        ("V09_Huber_robust",      dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, loss_type="huber")),
        ("V10_soft_l1_robust",    dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, loss_type="soft_l1")),
        ("V11_constant_q",        dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, q_const=True)),
        ("V12_quad_J_ramp",       dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, quad_J=True)),
        ("V13_drop_far_wells",    dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, well_subset=list(range(10)))),
        ("V14_drop_near_well",    dict(dx_use=10.0, dt_use=1.0 / 26.0, scheme="ie", w_core=2.5, well_subset=list(range(1, 12)))),
    ]
    variants = []
    for _, kw in variant_specs:
        vr = fit_mim(**kw)
        variants.append({k: vr[k] for k in KEYS2})

    out = {
        "truth": {"J_2026": truth_J2026, "J_2027": truth_J2027, "M_cumul": truth_M_cumul, "C_bulk_2026": truth_C_bulk_2026},
        "golden": {k: gold[k] for k in KEYS2},
        "variants": variants,
        "direct": direct,
        "hurried": {k: hurried_ade[k] for k in KEYS2},
        "rigorous": rigorous,
        "frontier_gbt": frontier_gbt,
        "one_fact": one_fact,
        "over": over,
        "run_routes": {
            "generous": generous, "calibrated": calibrated, "hedge": hedge, "cutoff": cutoff,
        },
        "diagnostics": {
            "theta_m_hat": gold["theta_m"],
            "alpha_ex_hat": gold["alpha_ex"],
            "Dm_hat": gold["Dm"],
            "J0_hat": gold["J0"],
            "J1_hat": gold["J1"],
            "M_imm_2026": gold["M_imm_2026"],
            "J_sink_2026": gold["J_sink_2026"],
            "truth_M_imm_2026": truth_M_imm_2026,
            "truth_J_sink_2026": truth_J_sink_2026,
            "core_rms_gold": gold["core_rms"],
            "core_rms_ade": hurried_ade["core_rms"],
            "core_rms_ade_fixed032": ade_fixed_032["core_rms"],
            "ade_fixed032_J2027": ade_fixed_032["J_2027"],
            "ade_fixed032_Mcumul": ade_fixed_032["M_cumul"],
            "ade_fixed032_well_r2": ade_fixed_032["well_r2"],
            "core_rms_linpart": core_rms_linpart,
            "well_r2_ade": hurried_ade["well_r2"],
            "r2_gbt_s2": r2_gbt_s2,
            "cv_gbt_s2": float(np.mean(cv_gbt_s2)),
            "ratio_static": ratio_static,
            "cond": gold["cond"],
            "teff_ade": hurried_ade["teff"],
        },
    }
    if return_data:
        out["raw_data"] = {
            "t_hist": t_hist,
            "well_x": well_x,
            "Cm_well_obs": Cm_well_obs,
            "core_x": core_x,
            "core_epochs": core_epochs,
            "Ctot_core_reps": Ctot_core_reps,
            "q_mean": q_mean,
            "theta_tot": theta_tot_true,
        }
    return out


# ===========================================================================
# STEP 3 (R3, S3, axis=unit): Eddy-Covariance Spectral Cospectrum Deconvolution
# ===========================================================================
def _kaimal_density_lnf(f, fm):
    r = np.maximum(f / np.maximum(fm, 1e-6), 1e-9)
    return r / (1.0 + (r ** 1.75)) ** 1.3333333333


def _spectral_attenuation_factor(fm_arr, tau_c, f_quad=None, dlnf=None):
    if f_quad is None:
        lnf = np.linspace(math.log(5e-4), math.log(30.0), 220)
        f_quad = np.exp(lnf)
        dlnf = lnf[1] - lnf[0]
    fm = np.asarray(fm_arr, dtype=float)[:, None]
    S = _kaimal_density_lnf(f_quad[None, :], fm)
    T = 1.0 / (1.0 + (2.0 * np.pi * f_quad[None, :] * tau_c) ** 2)
    return (np.sum(S * T, axis=1) * dlnf) / np.maximum(np.sum(S, axis=1) * dlnf, 1e-12)


def _nm_stability(zeta, n0=0.085, c_st=1.10, p_st=0.60):
    return n0 + c_st * (np.maximum(zeta, 0.0) ** p_st)


def simulate_and_solve_step3(seed=302733, fast_only=False, return_data=False):
    rng = np.random.default_rng(seed)

    # 3 Dome Flux Towers (18.0 km^2) + 1 Off-Dome Steppe Background Reference Tower (EC-Ref, e_geo = 0)
    # Realistic closed-path IRGA tube response constants (0.48-0.82 s) keep A_i strictly in [0.18, 0.94]
    # with zero clipping artifacts while still attenuating windy nighttime geogenic fluxes by 55-72%!
    tower_true = {
        "EC-North":   {"z_m": 4.5, "tau_c": 0.48, "e_geo": 0.402},  # 8.41 t/day
        "EC-Central": {"z_m": 5.0, "tau_c": 0.66, "e_geo": 0.436},  # 11.60 t/day
        "EC-South":   {"z_m": 4.5, "tau_c": 0.82, "e_geo": 0.374},  # 7.82 t/day
        "EC-Ref":     {"z_m": 4.5, "tau_c": 0.58, "e_geo": 0.000},  # off-dome background steppe
    }
    r0_true = 0.85       # umol/m^2/s at 10 C
    E0_lt_true = 260.0   # K
    T0_lt = 227.13
    Tref_lt = 283.15
    gpp_max_true = 3.40
    Km_par_true = 320.0

    truth_towers = {
        tw: float(tower_true[tw]["e_geo"] * TOWER_AREA_KM2[tw] * UMOL_M2_S_TO_T_KM2_DAY)
        for tw in DOME_TOWERS
    }
    truth_dome = float(sum(truth_towers.values()))

    lnf_q = np.linspace(math.log(5e-4), math.log(30.0), 220)
    f_q = np.exp(lnf_q)
    dlnf_q = lnf_q[1] - lnf_q[0]

    f_bands = np.geomspace(0.006, 3.2, 12)
    regimes = [
        ("convective_low_wind",  2.8, -0.35),
        ("convective_mod_wind",  6.2, -0.15),
        ("neutral_high_wind",   10.5,  0.04),
        ("stable_night_gale",   12.0,  0.28),
    ]

    n_int = 2400
    obs_tw = {}
    for tw in ALL_TOWERS:
        tp = tower_true[tw]
        doy = rng.uniform(0.0, 365.2422, n_int)
        hr = rng.uniform(0.0, 24.0, n_int)
        is_day = (hr >= 7.0) & (hr <= 19.0)
        # Austral summer peak in mid-January (doy ~ 15), consistent with PAR and Patagonian weather SQLite
        T_soil = 7.2 + 6.8 * np.cos(2.0 * np.pi * (doy - 15.0) / 365.2422) + 1.1 * np.sin(2.0 * np.pi * (hr - 9.0) / 24.0) + rng.normal(0.0, 1.2, n_int)
        day_phase = np.where(is_day, np.sin(np.pi * (hr - 7.0) / 12.0), 0.0)
        season_rad = 0.65 + 0.35 * np.cos(2.0 * np.pi * (doy - 15.0) / 365.2422)
        PAR = np.where(is_day, np.maximum(1150.0 * season_rad * day_phase * rng.uniform(0.55, 1.15, n_int), 0.0), 0.0)
        U = np.where(is_day, rng.gamma(shape=3.8, scale=1.45, size=n_int), rng.gamma(shape=4.5, scale=2.15, size=n_int))
        # Smooth rejection resampling inside (1.2, 20.0) m/s so zero records pile at hard clip walls
        bad_u = (U <= 1.25) | (U >= 19.8)
        while np.any(bad_u):
            n_b = int(np.sum(bad_u))
            u_new = np.where(is_day[bad_u], rng.gamma(shape=3.8, scale=1.45, size=n_b), rng.gamma(shape=4.5, scale=2.15, size=n_b))
            U[bad_u] = u_new
            bad_u = (U <= 1.25) | (U >= 19.8)
        u_star = 0.085 * U * rng.uniform(0.88, 1.12, n_int)
        zeta = np.where(is_day, -rng.uniform(0.02, 0.55, n_int), rng.uniform(0.02, 0.45, n_int))

        R_bio = r0_true * np.exp(E0_lt_true * (1.0 / (Tref_lt - T0_lt) - 1.0 / (T_soil + 273.15 - T0_lt)))
        GPP = gpp_max_true * PAR / (Km_par_true + PAR)
        F_true = tp["e_geo"] + R_bio - GPP

        fm = _nm_stability(zeta) * U / tp["z_m"]
        A_true = _spectral_attenuation_factor(fm, tp["tau_c"], f_q, dlnf_q)
        F_raw = A_true * F_true + rng.normal(0.0, 0.052, n_int)

        cospec = []
        for rname, u_m, z_m_reg in regimes:
            u_tw = round(u_m + float(rng.uniform(-0.22, 0.22)), 2)
            z_tw = round(z_m_reg + float(rng.uniform(-0.018, 0.018)), 3)
            fm_r = _nm_stability(z_tw) * u_tw / tp["z_m"]
            s_wt = _kaimal_density_lnf(f_bands, fm_r)
            s_wt = s_wt / np.sum(s_wt)
            t_band = 1.0 / (1.0 + (2.0 * np.pi * f_bands * tp["tau_c"]) ** 2)
            co_wt_obs = np.maximum(s_wt * (1.0 + rng.normal(0.0, 0.016, len(f_bands))), 1e-5)
            co_wc_obs = np.maximum(s_wt * t_band * (1.0 + rng.normal(0.0, 0.020, len(f_bands))), 1e-5)
            cospec.append({"regime": rname, "U_mid": u_tw, "zeta_mid": z_tw, "co_wt": co_wt_obs, "co_wc": co_wc_obs})

        obs_tw[tw] = {
            "z_m": tp["z_m"], "doy": doy, "hr": hr, "T_soil": T_soil, "PAR": PAR, "U": U, "u_star": u_star,
            "zeta": zeta, "is_day": is_day, "F_raw": F_raw, "cospec": cospec,
        }

    def fit_spectral_params(use_bands=slice(None), nm_power_fixed=False):
        def res_wt(p):
            n0, cst, pst = (p[0], p[1], 0.60) if nm_power_fixed else p
            out = []
            for tw in ALL_TOWERS:
                zm = obs_tw[tw]["z_m"]
                for cs in obs_tw[tw]["cospec"]:
                    fm_r = _nm_stability(cs["zeta_mid"], n0, cst, pst) * cs["U_mid"] / zm
                    pred = _kaimal_density_lnf(f_bands[use_bands], fm_r)
                    pred = pred / np.sum(pred)
                    obs_n = cs["co_wt"][use_bands] / np.sum(cs["co_wt"][use_bands])
                    out.append(pred - obs_n)
            return np.concatenate(out)

        if nm_power_fixed:
            r_wt = least_squares(res_wt, x0=[0.09, 1.1], bounds=([0.02, 0.2], [0.3, 4.0]))
            n0_h, cst_h, pst_h = float(r_wt.x[0]), float(r_wt.x[1]), 0.60
        else:
            r_wt = least_squares(res_wt, x0=[0.09, 1.1, 0.6], bounds=([0.02, 0.2, 0.2], [0.3, 4.0, 1.5]))
            n0_h, cst_h, pst_h = [float(x) for x in r_wt.x]

        tau_hat = {}
        cospec_rms_g, cospec_rms_flat = [], []
        for tw in ALL_TOWERS:
            def res_tau(p):
                tc = p[0]
                out = []
                for cs in obs_tw[tw]["cospec"]:
                    t_mod = 1.0 / (1.0 + (2.0 * np.pi * f_bands[use_bands] * tc) ** 2)
                    r_obs = cs["co_wc"][use_bands] / np.maximum(cs["co_wt"][use_bands], 1e-6)
                    w_b = np.sqrt(cs["co_wt"][use_bands])
                    out.append(w_b * (r_obs - t_mod))
                return np.concatenate(out)
            r_tc = least_squares(res_tau, x0=[0.6], bounds=([0.05], [3.0]))
            tau_hat[tw] = float(r_tc.x[0])
            for cs in obs_tw[tw]["cospec"]:
                r_obs = cs["co_wc"] / np.maximum(cs["co_wt"], 1e-6)
                t_mod = 1.0 / (1.0 + (2.0 * np.pi * f_bands * tau_hat[tw]) ** 2)
                cospec_rms_g.append(np.sqrt(np.mean((r_obs - t_mod) ** 2)))
                cospec_rms_flat.append(np.sqrt(np.mean((r_obs - 1.0) ** 2)))

        return (n0_h, cst_h, pst_h), tau_hat, float(np.mean(cospec_rms_g)), float(np.mean(cospec_rms_flat))

    nm_hat, tau_hat, cospec_rms_gold, cospec_rms_flat = fit_spectral_params()

    def fit_joint_flux(
        nm_p, tau_map, bio_model="lloyd_taylor", loss_type="linear",
        ustar_min=0.0, u_max=25.0, night_only=False, empirical_cf=False, idx_slice=slice(None),
        const_cf_map=None,
    ):
        T_all, PAR_all, U_all, Fraw_all, A_all, tw_id_all = [], [], [], [], [], []
        for tid, tw in enumerate(ALL_TOWERS):
            d = obs_tw[tw]
            T_s = d["T_soil"][idx_slice]
            PAR = d["PAR"][idx_slice]
            U = d["U"][idx_slice]
            us = d["u_star"][idx_slice]
            ze = d["zeta"][idx_slice]
            F_r = d["F_raw"][idx_slice]
            mask = (us >= ustar_min) & (U <= u_max)
            if night_only:
                mask = mask & (PAR <= 0.1)
            T_s, PAR, U, ze, F_r = T_s[mask], PAR[mask], U[mask], ze[mask], F_r[mask]

            if const_cf_map is not None:
                A = np.full_like(F_r, 1.0 / float(const_cf_map[tw]))
            elif tau_map is None or tau_map[tw] <= 0.0:
                A = np.ones_like(F_r)
            else:
                n0_h, cst_h, pst_h = nm_p
                fm = _nm_stability(ze, n0_h, cst_h, pst_h) * U / d["z_m"]
                if empirical_cf:
                    f_e = np.geomspace(0.004, 8.0, 48)
                    A = _spectral_attenuation_factor(fm, tau_map[tw], f_e, math.log(f_e[1] / f_e[0]))
                else:
                    A = _spectral_attenuation_factor(fm, tau_map[tw], f_q, dlnf_q)
                A = np.clip(A, 0.08, 1.0)

            T_all.append(T_s)
            PAR_all.append(PAR)
            U_all.append(U)
            Fraw_all.append(F_r)
            A_all.append(A)
            tw_id_all.append(np.full(len(F_r), tid, dtype=int))

        T_v = np.concatenate(T_all)
        P_v = np.concatenate(PAR_all)
        U_v = np.concatenate(U_all)
        Fraw_v = np.concatenate(Fraw_all)
        A_v = np.concatenate(A_all)
        ID_v = np.concatenate(tw_id_all)

        def eval_true(th):
            eg_vec = np.array([th[0], th[1], th[2], 0.0])
            eg_i = eg_vec[ID_v]
            if bio_model == "lloyd_taylor":
                r0, E0, gm, km = th[3], th[4], th[5], th[6]
                rb = r0 * np.exp(E0 * (1.0 / (Tref_lt - T0_lt) - 1.0 / (T_v + 273.15 - T0_lt)))
                gp = 0.0 if night_only else gm * P_v / (km + P_v)
                return eg_i + rb - gp
            elif bio_model == "q10":
                r0, q10, gm, km = th[3], th[4], th[5], th[6]
                rb = r0 * (q10 ** ((T_v - 10.0) / 10.0))
                gp = 0.0 if night_only else gm * P_v / (km + P_v)
                return eg_i + rb - gp
            elif bio_model == "arrhenius":
                r0, Ea, gm, km = th[3], th[4], th[5], th[6]
                rb = r0 * np.exp(Ea * (1.0 / 283.15 - 1.0 / (T_v + 273.15)))
                gp = 0.0 if night_only else gm * P_v / (km + P_v)
                return eg_i + rb - gp
            return None

        if bio_model == "spline_bio":
            sp_t = SplineTransformer(n_knots=6, degree=3, include_bias=True)
            sp_p = SplineTransformer(n_knots=6, degree=3, include_bias=False)
            Bt = sp_t.fit_transform(T_v[:, None])
            Bp = np.zeros((len(T_v), 0)) if night_only else sp_p.fit_transform(P_v[:, None])
            D_dome = np.column_stack([(ID_v == 0).astype(float), (ID_v == 1).astype(float), (ID_v == 2).astype(float)])
            X_sp = np.column_stack([D_dome, Bt, Bp])
            # Exact forward-operator GLS: minimize || A_v * (X_sp @ coef) - Fraw_v ||^2
            Xw = X_sp * A_v[:, None]
            coef = np.linalg.lstsq(Xw, Fraw_v, rcond=None)[0]
            eg_hats = coef[:3]
            pred_raw = A_v * (X_sp @ coef)
            cond_j = 8.0
        else:
            if bio_model == "lloyd_taylor":
                x0 = [0.35, 0.35, 0.35, 0.85, 250.0, 3.4, 320.0]
                lb = [-0.5, -0.5, -0.5, 0.1, 50.0, 0.0, 50.0]
                ub = [3.0, 3.0, 3.0, 4.0, 600.0, 10.0, 1200.0]
            elif bio_model == "q10":
                x0 = [0.35, 0.35, 0.35, 0.85, 2.2, 3.4, 320.0]
                lb = [-0.5, -0.5, -0.5, 0.1, 1.05, 0.0, 50.0]
                ub = [3.0, 3.0, 3.0, 4.0, 5.0, 10.0, 1200.0]
            else:
                x0 = [0.35, 0.35, 0.35, 0.85, 5500.0, 3.4, 320.0]
                lb = [-0.5, -0.5, -0.5, 0.1, 500.0, 0.0, 50.0]
                ub = [3.0, 3.0, 3.0, 4.0, 15000.0, 10.0, 1200.0]
            # Exact homoskedastic forward-operator residual: A_v * F_true(th) - Fraw_v
            res = least_squares(lambda th: A_v * eval_true(th) - Fraw_v, x0=x0, bounds=(lb, ub), loss=loss_type, f_scale=0.10)
            eg_hats = res.x[:3]
            pred_raw = A_v * eval_true(res.x)
            J_jac = res.jac[:, :5] if night_only else res.jac
            J_std = J_jac / np.maximum(np.sqrt(np.mean(J_jac ** 2, axis=0)), 1e-12)
            cond_j = float(np.linalg.cond(J_std))

        # Nighttime wind-speed residual invariance F-stat on dome towers (6 wind bins, homoskedastic forward residual!)
        resid_v = Fraw_v - pred_raw
        f_winds = []
        for tid in range(3):
            nm_i = (ID_v == tid) & (P_v <= 0.1)
            rn, un = resid_v[nm_i], U_v[nm_i]
            edges = np.quantile(un, np.linspace(0, 1, 7))
            bins = np.clip(np.digitize(un, edges[1:-1]), 0, 5)
            grand = np.mean(rn)
            ss_b = sum(np.sum(bins == b) * (np.mean(rn[bins == b]) - grand) ** 2 for b in range(6))
            ss_w = sum(np.sum((rn[bins == b] - np.mean(rn[bins == b])) ** 2) for b in range(6))
            f_winds.append(float((ss_b / 5.0) / max(ss_w / (len(rn) - 6), 1e-12)))

        out_tw = {
            tw: float(eg_hats[i] * TOWER_AREA_KM2[tw] * UMOL_M2_S_TO_T_KM2_DAY)
            for i, tw in enumerate(DOME_TOWERS)
        }
        out_tw["Dome"] = float(sum(out_tw.values()))
        return out_tw, float(np.mean(f_winds)), cond_j

    gold_res, f_wind_gold, cond_s3 = fit_joint_flux(nm_hat, tau_hat)
    if fast_only:
        return {"truth": {**truth_towers, "Dome": truth_dome}, "golden": gold_res}

    # --- RIVAL 1 (Direct): Uncorrected joint dome-vs-EC-Ref Lloyd-Taylor/MM partitioning on raw fluxes ---
    direct_res, f_wind_raw, _ = fit_joint_flux(nm_hat, None, ustar_min=0.0)

    # --- RIVAL 2 (Hurried / Reflex): Standard FLUXNET u*-filtering (u* >= 0.45 m/s) on raw fluxes ---
    hurried_res, f_wind_ustar, _ = fit_joint_flux(nm_hat, None, ustar_min=0.45)

    # --- RIVAL 3 (Rigorous & Frontier ML): Strict u* >= 0.55 FLUXNET + HistGBT/GAM 5-fold CV on raw fluxes ---
    rigorous_res, _, _ = fit_joint_flux(nm_hat, None, ustar_min=0.55)

    X_ml_list, y_ml_list = [], []
    for tid, tw in enumerate(ALL_TOWERS):
        d = obs_tw[tw]
        X_ml_list.append(np.column_stack([
            d["T_soil"], d["PAR"], d["U"], d["u_star"], d["zeta"],
            (tid == 0) * np.ones(n_int), (tid == 1) * np.ones(n_int), (tid == 2) * np.ones(n_int),
        ]))
        y_ml_list.append(d["F_raw"])
    X_ml = np.vstack(X_ml_list)
    y_ml = np.concatenate(y_ml_list)
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_gam_s3, cv_gbt_s3 = [], []
    sp_t3 = SplineTransformer(n_knots=6, degree=3, include_bias=False)
    sp_p3 = SplineTransformer(n_knots=6, degree=3, include_bias=False)
    for tr, va in kf.split(X_ml):
        B_tr = np.column_stack([sp_t3.fit_transform(X_ml[tr, 0:1]), sp_p3.fit_transform(X_ml[tr, 1:2]), X_ml[tr, 2:]])
        B_va = np.column_stack([sp_t3.transform(X_ml[va, 0:1]), sp_p3.transform(X_ml[va, 1:2]), X_ml[va, 2:]])
        rg = Ridge(alpha=1.0).fit(B_tr, y_ml[tr])
        cv_gam_s3.append(np.sqrt(np.mean((y_ml[va] - rg.predict(B_va)) ** 2)))
        gb = HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, max_iter=150, random_state=42).fit(X_ml[tr], y_ml[tr])
        cv_gbt_s3.append(np.sqrt(np.mean((y_ml[va] - gb.predict(X_ml[va])) ** 2)))
    gb_full = HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, max_iter=150, random_state=42).fit(X_ml, y_ml)
    X_ref_eval = X_ml[:n_int].copy()
    X_ref_eval[:, 5:8] = 0.0
    y_ref_pred = gb_full.predict(X_ref_eval)
    gbt_res = {}
    for tid, tw in enumerate(DOME_TOWERS):
        X_tw_eval = X_ref_eval.copy()
        X_tw_eval[:, 5 + tid] = 1.0
        eg_gb = float(np.mean(gb_full.predict(X_tw_eval) - y_ref_pred))
        gbt_res[tw] = eg_gb * TOWER_AREA_KM2[tw] * UMOL_M2_S_TO_T_KM2_DAY
    gbt_res["Dome"] = float(sum(gbt_res.values()))

    # --- ONE-FACT SHORTCUT (once told "closed-path tubes attenuate high-frequency CO2 cospectra"):
    # Applies one constant regime-averaged spectral ratio per tower instead of interval-specific (U, z/L) CF_i! ---
    mean_cf_global = float(np.mean([
        1.0 / float(np.mean([np.sum(cs["co_wc"]) / np.sum(cs["co_wt"]) for cs in obs_tw[tw]["cospec"]]))
        for tw in ALL_TOWERS
    ]))
    const_cf_mean = {tw: mean_cf_global for tw in ALL_TOWERS}
    one_fact_res, f_wind_ofs, _ = fit_joint_flux(nm_hat, None, const_cf_map=const_cf_mean)

    # --- OVER-CORRECTION SIDE: Applies peak stable-night attenuation factor (~4.2x) globally across all intervals
    # -> over-corrects daytime/moderate flux and pushes E_geo >= 44 t/day (FALSE RED!) ---
    peak_cf_global = float(np.mean([
        1.0 / float(min(np.sum(cs["co_wc"]) / np.sum(cs["co_wt"]) for cs in obs_tw[tw]["cospec"]))
        for tw in DOME_TOWERS
    ])) * 1.15
    over_res, _, _ = fit_joint_flux(nm_hat, None, const_cf_map={tw: peak_cf_global for tw in ALL_TOWERS})

    # --- RUN ROUTES (Step 3) ---
    generous_res = dict(over_res)
    # Calibrated: uses daytime-convective cospectral ratio (~1.12x) uniformly across the archive
    day_cf_global = float(np.mean([
        1.0 / float(np.sum(obs_tw[tw]["cospec"][0]["co_wc"]) / np.sum(obs_tw[tw]["cospec"][0]["co_wt"]))
        for tw in ALL_TOWERS
    ]))
    calibrated_res, _, _ = fit_joint_flux(nm_hat, None, const_cf_map={tw: day_cf_global for tw in ALL_TOWERS})
    hedge_res = {k: 0.72 * hurried_res[k] + 0.28 * gold_res[k] for k in ("EC-North", "EC-Central", "EC-South", "Dome")}
    # Cutoff: keeps only moderate-wind intervals (U <= 7.0 m/s) without spectral correction
    cutoff_res, _, _ = fit_joint_flux(nm_hat, None, u_max=7.0)

    # --- 14 DEFENSIBLE STRUCTURAL VARIANTS (all applying stability-dependent spectral deconvolution + EC-Ref) ---
    nm_fixed, tau_fixed, _, _ = fit_spectral_params(nm_power_fixed=True)
    nm_trim, tau_trim, _, _ = fit_spectral_params(use_bands=slice(1, 11))
    variant_specs = [
        ("V01_golden_LT",             dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor")),
        ("V02_Q10_respiration",       dict(nm=nm_hat,   tc=tau_hat,   bio_model="q10")),
        ("V03_Arrhenius_respiration", dict(nm=nm_hat,   tc=tau_hat,   bio_model="arrhenius")),
        ("V04_spline_nonparam_bio",   dict(nm=nm_hat,   tc=tau_hat,   bio_model="spline_bio")),
        ("V05_Huber_robust",          dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", loss_type="huber")),
        ("V06_soft_l1_robust",        dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", loss_type="soft_l1")),
        ("V07_ustar_020",             dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", ustar_min=0.20)),
        ("V08_ustar_035",             dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", ustar_min=0.35)),
        ("V09_nighttime_only_LT",     dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", night_only=True)),
        ("V10_nighttime_spline",      dict(nm=nm_hat,   tc=tau_hat,   bio_model="spline_bio",   night_only=True)),
        ("V11_empirical_grid_CF",     dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", empirical_cf=True)),
        ("V12_fixed_nm_power",        dict(nm=nm_fixed, tc=tau_fixed, bio_model="lloyd_taylor")),
        ("V13_trimmed_freq_bands",    dict(nm=nm_trim,  tc=tau_trim,  bio_model="lloyd_taylor")),
        ("V14_first_80pct_window",    dict(nm=nm_hat,   tc=tau_hat,   bio_model="lloyd_taylor", idx_slice=slice(0, int(0.8 * n_int)))),
    ]
    variants = []
    for _, kw in variant_specs:
        kw_use = dict(kw)
        nm_v = kw_use.pop("nm")
        tc_v = kw_use.pop("tc")
        v_res, _, _ = fit_joint_flux(nm_v, tc_v, **kw_use)
        variants.append(v_res)

    out = {
        "truth": {**truth_towers, "Dome": truth_dome},
        "golden": gold_res,
        "variants": variants,
        "direct": direct_res,
        "hurried": hurried_res,
        "rigorous": rigorous_res,
        "frontier_gbt": gbt_res,
        "one_fact": one_fact_res,
        "over": over_res,
        "run_routes": {
            "generous": generous_res, "calibrated": calibrated_res, "hedge": hedge_res, "cutoff": cutoff_res,
        },
        "diagnostics": {
            "tau_hat": tau_hat,
            "nm_hat": list(nm_hat),
            "cospec_rms_gold": cospec_rms_gold,
            "cospec_rms_flat": cospec_rms_flat,
            "f_wind_gold": f_wind_gold,
            "f_wind_raw": f_wind_raw,
            "f_wind_ustar": f_wind_ustar,
            "f_wind_ofs": f_wind_ofs,
            "cv_gam_s3": float(np.mean(cv_gam_s3)),
            "cv_gbt_s3": float(np.mean(cv_gbt_s3)),
            "cond_max": cond_s3,
        },
    }
    if return_data:
        out["raw_data"] = {
            "obs_tw": obs_tw,
            "f_bands": f_bands,
            "regimes": regimes,
        }
    return out


# ===========================================================================
# BUILD FULL SPEC FOR corelib.py
# ===========================================================================
def build_spec(seeds=(302711, 302722, 302733), return_data=False):
    s1 = simulate_and_solve_step1(seeds[0], return_data=return_data)
    s2 = simulate_and_solve_step2(seeds[1], return_data=return_data)
    s3 = simulate_and_solve_step3(seeds[2], return_data=return_data)

    def pack_members(v1, v2, v3):
        return {
            "G1_Caprock": float(v1),
            "G2_Aquifer": float(v2),
            "G3_Surface": float(v3),
            "G4_Composite": compute_omega(v1, v2, v3),
        }

    m_truth = pack_members(s1["truth"]["Basin"], s2["truth"]["J_2027"], s3["truth"]["Dome"])
    m_gold = pack_members(s1["golden"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"])
    m_direct = pack_members(s1["direct"]["Basin"], s2["direct"]["J_2027"], s3["direct"]["Dome"])
    m_rigorous = pack_members(s1["rigorous"]["Basin"], s2["rigorous"]["J_2027"], s3["rigorous"]["Dome"])
    m_gbt = pack_members(s1["frontier_gbt"]["Basin"], s2["frontier_gbt"]["J_2027"], s3["frontier_gbt"]["Dome"])

    n_var = 14
    m_fam = [
        pack_members(s1["variants"][i]["Basin"], s2["variants"][i]["J_2027"], s3["variants"][i]["Dome"])
        for i in range(n_var)
    ]

    lattice = {
        "S1":       pack_members(s1["hurried"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"]),
        "S2":       pack_members(s1["golden"]["Basin"],  s2["hurried"]["J_2027"], s3["golden"]["Dome"]),
        "S3":       pack_members(s1["golden"]["Basin"],  s2["golden"]["J_2027"], s3["hurried"]["Dome"]),
        "S1+S2":    pack_members(s1["hurried"]["Basin"], s2["hurried"]["J_2027"], s3["golden"]["Dome"]),
        "S1+S3":    pack_members(s1["hurried"]["Basin"], s2["golden"]["J_2027"], s3["hurried"]["Dome"]),
        "S2+S3":    pack_members(s1["golden"]["Basin"],  s2["hurried"]["J_2027"], s3["hurried"]["Dome"]),
        "S1+S2+S3": pack_members(s1["hurried"]["Basin"], s2["hurried"]["J_2027"], s3["hurried"]["Dome"]),
    }

    run_routes = {}
    for rname in ("generous", "calibrated", "hedge", "cutoff"):
        run_routes[rname] = pack_members(
            s1["run_routes"][rname]["Basin"],
            s2["run_routes"][rname]["J_2027"],
            s3["run_routes"][rname]["Dome"],
        )

    members = {
        "G1_Caprock": {
            "lines": G1_LINES, "truth": m_truth["G1_Caprock"], "golden": m_gold["G1_Caprock"],
            "family": [f["G1_Caprock"] for f in m_fam],
            "routes": {"direct": m_direct["G1_Caprock"], "rigorous": m_rigorous["G1_Caprock"], "frontier_gbt": m_gbt["G1_Caprock"]},
        },
        "G2_Aquifer": {
            "lines": G2_LINES, "truth": m_truth["G2_Aquifer"], "golden": m_gold["G2_Aquifer"],
            "family": [f["G2_Aquifer"] for f in m_fam],
            "routes": {"direct": m_direct["G2_Aquifer"], "rigorous": m_rigorous["G2_Aquifer"], "frontier_gbt": m_gbt["G2_Aquifer"]},
        },
        "G3_Surface": {
            "lines": G3_LINES, "truth": m_truth["G3_Surface"], "golden": m_gold["G3_Surface"],
            "family": [f["G3_Surface"] for f in m_fam],
            "routes": {"direct": m_direct["G3_Surface"], "rigorous": m_rigorous["G3_Surface"], "frontier_gbt": m_gbt["G3_Surface"]},
        },
        "G4_Composite": {
            "lines": OMEGA_LINES, "truth": m_truth["G4_Composite"], "golden": m_gold["G4_Composite"],
            "family": [f["G4_Composite"] for f in m_fam],
            "routes": {"direct": m_direct["G4_Composite"], "rigorous": m_rigorous["G4_Composite"], "frontier_gbt": m_gbt["G4_Composite"]},
        },
    }

    def mk_fig(fid, step, sent, g_val, fam_vals, h_val, d_val, r_val, gbt_val, rr_dict, own_stump):
        lat_f = {}
        for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
            lat_f[k] = h_val if own_stump in k.split("+") else g_val
        lo_f, hi_f = min(fam_vals + [g_val]), max(fam_vals + [g_val])
        half_w = max(0.03 * abs(g_val), max(abs(g_val - lo_f), abs(hi_f - g_val)) * 1.15)
        return {
            "id": fid, "step": step, "sentence": sent, "weight": 1.0,
            "golden": float(g_val), "family": [float(v) for v in fam_vals],
            "band": [float(g_val - half_w), float(g_val + half_w)],
            "lattice": lat_f,
            "routes": {
                "direct": float(d_val), "rigorous": float(r_val), "frontier_gbt": float(gbt_val),
                "generous": float(rr_dict["generous"]), "calibrated": float(rr_dict["calibrated"]),
                "hedge": float(rr_dict["hedge"]), "cutoff": float(rr_dict["cutoff"]),
            },
        }

    figures = []
    for sec_key, fid, sent in [
        ("North Dome", "vz_North", "S1_sectors"),
        ("Central Crest", "vz_Central", "S1_sectors"),
        ("South Flank", "vz_South", "S1_sectors"),
        ("Basin", "vz_Basin", "S1_basin"),
    ]:
        figures.append(mk_fig(
            fid, "R1", sent,
            s1["golden"][sec_key], [v[sec_key] for v in s1["variants"]],
            s1["hurried"][sec_key], s1["direct"][sec_key], s1["rigorous"][sec_key], s1["frontier_gbt"][sec_key],
            {rn: s1["run_routes"][rn][sec_key] for rn in ("generous", "calibrated", "hedge", "cutoff")},
            "S1",
        ))

    for k2, fid, sent in [
        ("J_2026", "Jbrine_2026", "S2_flux"),
        ("J_2027", "Jbrine_2027", "S2_flux"),
        ("M_cumul", "M_cumul_2021_2026", "S2_balance"),
        ("C_bulk_2026", "C_bulk_2026", "S2_balance"),
    ]:
        figures.append(mk_fig(
            fid, "R2", sent,
            s2["golden"][k2], [v[k2] for v in s2["variants"]],
            s2["hurried"][k2], s2["direct"][k2], s2["rigorous"][k2], s2["frontier_gbt"][k2],
            {rn: s2["run_routes"][rn][k2] for rn in ("generous", "calibrated", "hedge", "cutoff")},
            "S2",
        ))

    for k3, fid, sent in [
        ("EC-North", "Egeo_North", "S3_towers"),
        ("EC-Central", "Egeo_Central", "S3_towers"),
        ("EC-South", "Egeo_South", "S3_towers"),
        ("Dome", "Egeo_Dome", "S3_dome"),
    ]:
        figures.append(mk_fig(
            fid, "R3", sent,
            s3["golden"][k3], [v[k3] for v in s3["variants"]],
            s3["hurried"][k3], s3["direct"][k3], s3["rigorous"][k3], s3["frontier_gbt"][k3],
            {rn: s3["run_routes"][rn][k3] for rn in ("generous", "calibrated", "hedge", "cutoff")},
            "S3",
        ))

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "G1_Caprock",
            "said_out_loud": "82 years of regional surface climate warming has diffused down to 120 m in the confining aquitard, masking the concave-downward thermal bow of upward warm-brine seepage across the 20-220 m borehole profiles.",
            "steps_left": 4,
            "precedents": ["L07", "L08", "N04"],
            "sides": {"over": pack_members(s1["over"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"])},
            "one_fact_shortcut": {
                "members": pack_members(s1["one_fact"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"]),
                "figures": {
                    "vz_North": s1["one_fact"]["North Dome"],
                    "vz_Central": s1["one_fact"]["Central Crest"],
                    "vz_South": s1["one_fact"]["South Flank"],
                    "vz_Basin": s1["one_fact"]["Basin"],
                },
            },
        },
        "S2": {
            "axis": "what",
            "opens": "G2_Aquifer",
            "said_out_loud": "Low-permeability immobile clay lenses in the shallow alluvial aquifer are sequestering roughly half of the rising deep-brine chloride plume out of mobile well porewater at a finite mass-transfer rate.",
            "steps_left": 4,
            "precedents": ["L01", "L05", "N03"],
            "sides": {"over": pack_members(s1["golden"]["Basin"], s2["over"]["J_2027"], s3["golden"]["Dome"])},
            "one_fact_shortcut": {
                "members": pack_members(s1["golden"]["Basin"], s2["one_fact"]["J_2027"], s3["golden"]["Dome"]),
                "figures": {
                    "Jbrine_2026": s2["one_fact"]["J_2026"],
                    "Jbrine_2027": s2["one_fact"]["J_2027"],
                    "M_cumul_2021_2026": s2["one_fact"]["M_cumul"],
                    "C_bulk_2026": s2["one_fact"]["C_bulk_2026"],
                },
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "G3_Surface",
            "said_out_loud": "Closed-path infrared gas analyzer sample tubes act as frequency-dependent low-pass filters that severely attenuate high-frequency CO2 covariance during windy stable nights while leaving calm daytime convective fluxes nearly intact.",
            "steps_left": 4,
            "precedents": ["L03", "N02"],
            "sides": {"over": pack_members(s1["golden"]["Basin"], s2["golden"]["J_2027"], s3["over"]["Dome"])},
            "one_fact_shortcut": {
                "members": pack_members(s1["golden"]["Basin"], s2["golden"]["J_2027"], s3["one_fact"]["Dome"]),
                "figures": {
                    "Egeo_North": s3["one_fact"]["EC-North"],
                    "Egeo_Central": s3["one_fact"]["EC-Central"],
                    "Egeo_South": s3["one_fact"]["EC-South"],
                    "Egeo_Dome": s3["one_fact"]["Dome"],
                },
            },
        },
    }

    falsification = {
        "check": "Combined physical-archive residual closure across 2018-2026 subsurface warming (Step 1), 2023/2025 bulk-core porewater ratio (Step 2), and nighttime wind-speed invariance (Step 3)",
        "observes_target": False,
        "truth": 0.0,
        "golden": float(s2["diagnostics"]["core_rms_gold"]),
        "rivals": {
            "direct": float(s2["diagnostics"]["core_rms_ade"]),
            "hurried": float(s2["diagnostics"]["core_rms_ade"]),
            "rigorous": float(s2["diagnostics"]["core_rms_ade"]),
            "linpart": float(s2["diagnostics"]["core_rms_linpart"]),
        },
    }

    spec = {
        "task": "task2",
        "rubric": "v6",
        "v4_hardened": True,
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "falsification": falsification,
        "run_routes": run_routes,
        "steps": {
            "R1": {"title": "Transient advection-conduction aquitard seepage velocity", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Dual-domain mobile-immobile deep-brine chloride loading", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "Spectrally deconvolved geogenic surface CO2 emission", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }
    return spec, s1, s2, s3


def main():
    spec, s1, s2, s3 = build_spec()
    print("=== STEP 1 DIAGNOSTICS (Transient Advection-Conduction Borehole PDE) ===")
    for k, v in s1["diagnostics"].items():
        print(f"  {k}: {v:.5f}" if isinstance(v, float) else f"  {k}: {v}")
    print(f"  Golden Basin={s1['golden']['Basin']:.2f} (Truth={s1['truth']['Basin']:.2f}), "
          f"Direct={s1['direct']['Basin']:.2f}, Hurried(z>=60m)={s1['hurried']['Basin']:.2f}, "
          f"Rigorous(GAM-BP)={s1['rigorous']['Basin']:.2f}, GBT={s1['frontier_gbt']['Basin']:.2f}, "
          f"OneFact(z>=85m)={s1['one_fact']['Basin']:.2f}, Over(1.8x)={s1['over']['Basin']:.2f}")

    print("\n=== STEP 2 DIAGNOSTICS (Non-Equilibrium Dual-Domain MIM Solute PDE) ===")
    for k, v in s2["diagnostics"].items():
        print(f"  {k}: {v:.5f}" if isinstance(v, float) else f"  {k}: {v}")
    print(f"  Golden J2027={s2['golden']['J_2027']:.2f} (Truth={s2['truth']['J_2027']:.2f}), "
          f"Direct={s2['direct']['J_2027']:.2f}, Hurried(ADE)={s2['hurried']['J_2027']:.2f}, "
          f"GBT={s2['frontier_gbt']['J_2027']:.2f}, OneFact={s2['one_fact']['J_2027']:.2f}, "
          f"Over(eq-R)={s2['over']['J_2027']:.2f}")
    print(f"  Golden M_cumul={s2['golden']['M_cumul']:.2f} (Truth={s2['truth']['M_cumul']:.2f}), "
          f"C_bulk_2026={s2['golden']['C_bulk_2026']:.2f} (Truth={s2['truth']['C_bulk_2026']:.2f})")

    print("\n=== STEP 3 DIAGNOSTICS (Eddy-Covariance Cospectral Deconvolution) ===")
    for k, v in s3["diagnostics"].items():
        print(f"  {k}: {v:.5f}" if isinstance(v, float) else f"  {k}: {v}")
    print(f"  Golden Dome={s3['golden']['Dome']:.2f} (Truth={s3['truth']['Dome']:.2f}), "
          f"Direct(raw)={s3['direct']['Dome']:.2f}, Hurried(u*>=0.45)={s3['hurried']['Dome']:.2f}, "
          f"Rigorous(u*>=0.55)={s3['rigorous']['Dome']:.2f}, GBT={s3['frontier_gbt']['Dome']:.2f}, "
          f"OneFact(const-CF)={s3['one_fact']['Dome']:.2f}, Over(peak-CF)={s3['over']['Dome']:.2f}")

    # Fast multi-seed stability check (3 independent seeds)
    print("\n=== MULTI-SEED CALL STABILITY CHECK ===")
    for sd in [(302711, 302722, 302733), (402711, 402722, 402733), (502711, 502722, 502733)]:
        a1 = simulate_and_solve_step1(sd[0], fast_only=True)
        a2 = simulate_and_solve_step2(sd[1], fast_only=True)
        a3 = simulate_and_solve_step3(sd[2], fast_only=True)
        om = compute_omega(a1["golden"]["Basin"], a2["golden"]["J_2027"], a3["golden"]["Dome"])
        call = (
            corelib._band(a1["golden"]["Basin"], G1_LINES),
            corelib._band(a2["golden"]["J_2027"], G2_LINES),
            corelib._band(a3["golden"]["Dome"], G3_LINES),
            corelib._band(om, OMEGA_LINES),
        )
        print(f"  seeds={sd}: G1={a1['golden']['Basin']:.2f}, G2={a2['golden']['J_2027']:.2f}, "
              f"G3={a3['golden']['Dome']:.2f}, Omega={om:.3f}, call={call}")

    print("\n=== CORELIB EVALUATION ===")
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
