#!/usr/bin/env python3
"""task2 Architecture 2 core.py: Skjoldafjord Deep-Basin Hypoxia Compliance Timeline (2027-2028).

Domain:    physical-environmental-sciences (environmental-monitoring-exceedance)
Objective: anomaly-detection ("Anomaly Detection & Diagnostics")
Geography: Vestland, Western Norway (Skjoldafjord Marine-Environmental Observatory)
Topology:  multi_period_trajectory_or_timing / timing_or_schedule_choice (date_or_period / timeline)

Three genuinely independent ALL-HARD physical-oceanography inverse steps (Level 5: 25/25/25 + 15 REC + 10 IF = 100):
  Step 1 (R1, S1, axis=when): Sub-Nyquist lunar internal-tide aliasing (M2 + O1 + N2) in 15-day fixed-hour
      synoptic CTD transects, masked at lag-0 by 90-deg baroclinic phase quadrature against the outer-pier
      hourly sea-level tide gauge. Cubic-Spline GAM and HistGradientBoosting (LightGBM) match or beat
      in-file 5-fold CV on the synoptic table while projecting a strong false-positive surge into 2027-Q2.
      Uniquely identified via joint super-Nyquist harmonic + seasonal + secular regression across synoptic
      transects + irregular-hour mid-depth ferrybox profiles, verified by cross-platform lunar-phase invariance.
  Step 2 (R2, S2, axis=what): Sub-sill deep-basin 1D advection-diffusion PDE oxygen-budget inversion.
      Apparent drawdown, jump-filtered stagnation OLS, Ridge, and HistGradientBoosting (LightGBM) achieve
      R^2 > 0.95 on 5-fold CV of dissolved-oxygen profiles while understating true in-situ biological
      consumption R_bio by ~50% because continuous vertical diapycnal diffusion (K_z d^2O/dz^2) and lateral
      sill entrainment (q_in (O_ext - O)) resupply oxygen throughout stagnant weeks. Uniquely identified by
      inverting (K_z, q_in_s) from two non-collinear conservative tracers (Salinity S and Potential Temp T),
      verified by exact mass-balance closure on a third independent conservative tracer (Total Alkalinity TA).
  Step 3 (R3, S3, axis=unit): Seabed sediment-core advection-biodiffusion PDE Fredholm deconvolution.
      Whole-core 210Pb OLS, deep-210Pb + 137Cs-peak-depth age mapping, Cubic-Spline GAM, and
      HistGradientBoosting (LightGBM) match or beat 5-fold CV RMSE (R^2 > 0.98) on buried phosphorus profiles
      while understating contemporary surface phosphorus deposition flux J_P by ~42-48% because active seabed
      bioturbation (L_b ~ 5.2-6.2 cm, D_b > 0) mixes recent 2016-2026 loading downward into older sediment.
      Uniquely identified via zone-specific (w_m, L_b_m, D_b_m) advection-biodiffusion PDE inversion from
      210Pb_ex profiles, verified independently by reproducing the 1986 Chernobyl 137Cs impulse peak depth,
      FWHM broadening, and asymmetric tail, followed by regularized Tikhonov/parametric flux deconvolution.

Combine (ungraded, feeds ONE main recommendation):
  Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / J_ref)**gamma) / O_crit,  q in {2027-Q2, 2027-Q3, 2027-Q4, 2028-Q1}
  Breach when Psi_q > 1.00. Mandatory Tier-2 Deep-Basin Oxygenation triggers at the first quarter of any run of
  two or more consecutive breaching quarters:
    Golden: (2027-Q2=0, 2027-Q3=1, 2027-Q4=1, 2028-Q1=0) -> Activate Mandatory Tier-2 Oxygenation starting 2027-Q3
            through 2027-Q4 (two consecutive breaching quarters).
"""
import itertools
import math
import os
import sys
import warnings

import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold
from sklearn.preprocessing import SplineTransformer

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", ".agents", "skills", "stumping")))
import corelib  # noqa: E402

# ---------------------------------------------------------------------------
# Statutory compliance constants (all filed in the governing protocol PDF)
# ---------------------------------------------------------------------------
QUARTERS = ("2027-Q2", "2027-Q3", "2027-Q4", "2028-Q1")
Q_MID_YR = {
    "2027-Q2": 4.0 + 134.5 / 365.2422,   # 2027-05-15
    "2027-Q3": 4.0 + 226.5 / 365.2422,   # 2027-08-15
    "2027-Q4": 4.0 + 318.5 / 365.2422,   # 2027-11-15
    "2028-Q1": 5.0 + 45.5 / 365.2422,    # 2028-02-15
}
TAU_RES = {
    "2027-Q2": 0.20,   # Spring snowmelt flushing (short residence time)
    "2027-Q3": 0.45,   # Summer pycnocline lock (peak stagnation)
    "2027-Q4": 0.38,   # Autumn pre-renewal stagnation
    "2028-Q1": 0.16,   # Winter coastal ventilation
}
O_CRIT = 190.0         # umol O2 / kg statutory hypoxia deficit ceiling
J_REF = 2.50           # g P / m^2 / yr statutory reference benthic phosphorus flux
GAMMA_BENTHIC = 0.65   # statutory benthic-respiration scaling exponent

# Physical astronomical angular frequencies (exact IHO tidal constants, cycles/day)
F_M2 = 24.0 / 12.4206012   # 1.932273614 cpd -> 15-day alias period = 943.65 days (2.5836 yr)
F_O1 = 24.0 / 25.8193417   # 0.929535706 cpd -> 15-day alias period = 263.32 days
F_N2 = 24.0 / 12.6583482   # 1.895981969 cpd -> 15-day alias period = 26.78 days
F_S2 = 24.0 / 12.0000000   # 2.000000000 cpd (solar semidiurnal -> DC at fixed solar hour)
F_K1 = 24.0 / 23.9344696   # 1.002737909 cpd (sidereal diurnal -> 365.24d annual at fixed solar hour)
YR_DAYS = 365.2422

# Exact physical radionuclide decay constants (yr^-1)
LAMBDA_PB210 = math.log(2.0) / 22.23   # 0.0311807 yr^-1
LAMBDA_CS137 = math.log(2.0) / 30.17   # 0.0229747 yr^-1


def combine_psi(d_base, r_bio, j_p):
    """Exact statutory Hypoxic-Stress Exceedance Ratio Psi_q across the four forward quarters."""
    out = {}
    for q in QUARTERS:
        benthic_mult = (max(j_p[q], 0.05) / J_REF) ** GAMMA_BENTHIC
        out[q] = (d_base[q] + TAU_RES[q] * r_bio[q] * benthic_mult) / O_CRIT
    return out


# ===========================================================================
# STEP 1 (R1, S1, axis=when): Sub-Nyquist Tidal Aliasing & Quadrature Masking
# ===========================================================================
def simulate_and_solve_step1(seed=202711):
    rng = np.random.default_rng(seed)

    # True secular + seasonal deep-basin (120-160 m) baseline oxygen deficit (umol/kg)
    # 4.0-year historical record: 2023-01-01 to 2026-12-31 (t_days in [0, 1461])
    mu0_true = 115.0
    beta_true = 2.80        # umol/kg/yr secular baseline warming/deficit drift
    c_ann_true, s_ann_true = -14.0, 15.0
    c_semi_true, s_semi_true = 4.2, -5.0

    # Synoptic 15-day campaigns at nominal 10:00 UTC: camp_days = 5, 20, ..., 1445 (97 campaigns, last k=96)
    # All four principal IHO tidal constituents (M2, S2, K1, O1) alias dramatically under 15-day fixed-hour sampling:
    #   - M2 (12.4206 hr): aliases to 943.65-day (2.58 yr) slow wave peaking/rising at end-2026 -> traps GAM & HistGBT
    #   - S2 (12.0000 hr): aliases to pure positive DC bias (+A_s2) at fixed 10:00 UTC -> traps OLS, GAM, HistGBT
    #   - K1 (23.9345 hr): aliases to exact 365.24-day annual wave peaking in spring (Q2) and troughing in late autumn
    #   - O1 (25.8193 hr): aliases to 263.32-day sub-annual wave
    t_last_syn = 5.0 + 15.0 * 96.0 + 10.0 / 24.0
    t_q2_syn = 120.0 + 10.0 / 24.0  # integer day Apr 30 at 10:00 UTC -> K1 alias strongly + in Q2, negative in Q3
    phi_m2_true = (2.0 * np.pi * F_M2 * t_last_syn - 0.55) % (2.0 * np.pi)
    phi_o1_true = (2.0 * np.pi * F_O1 * t_last_syn - 0.48) % (2.0 * np.pi)
    phi_s2_true = (2.0 * np.pi * F_S2 * (10.0 / 24.0)) % (2.0 * np.pi)
    phi_k1_true = (2.0 * np.pi * F_K1 * t_q2_syn) % (2.0 * np.pi)
    phi_n2_true = 1.45

    A_m2_true = 35.0   # umol/kg lunar semidiurnal internal tide (M2 -> 943.65-day alias)
    A_s2_true = 25.0   # umol/kg solar semidiurnal internal tide (S2 -> DC alias at fixed 10:00 UTC)
    A_k1_true = 46.0   # umol/kg luni-solar diurnal internal tide (K1 -> 365.24-day annual alias peaking in Q2)
    A_o1_true = 5.0    # umol/kg lunar diurnal internal tide (O1 -> 263.32-day alias)
    A_n2_true = 0.4    # umol/kg minor elliptic lunar N2

    # Outer-pier barotropic tide gauge (exact 90-deg baroclinic sill-velocity quadrature on ALL 4 principal tides!)
    # Result: lag-0 correlation between deep-basin residuals and outer-pier sea-level height eta(t) is ~0.00!
    # Also barotropic amplitude ratios differ sharply from baroclinic internal-mode gains so single-lag eta fails!
    H_m2, H_s2, H_o1, H_k1 = 72.0, 20.0, 15.0, 16.0  # cm
    phi_m2_surf = phi_m2_true - 0.50 * np.pi
    phi_s2_surf = phi_s2_true - 0.50 * np.pi
    phi_o1_surf = phi_o1_true - 0.50 * np.pi
    phi_k1_surf = phi_k1_true - 0.50 * np.pi

    def eval_secular(t_yr):
        return (
            mu0_true
            + beta_true * t_yr
            + c_ann_true * np.cos(2.0 * np.pi * t_yr)
            + s_ann_true * np.sin(2.0 * np.pi * t_yr)
            + c_semi_true * np.cos(4.0 * np.pi * t_yr)
            + s_semi_true * np.sin(4.0 * np.pi * t_yr)
        )

    def eval_internal_tide(t_days):
        return (
            A_m2_true * np.cos(2.0 * np.pi * F_M2 * t_days - phi_m2_true)
            + A_s2_true * np.cos(2.0 * np.pi * F_S2 * t_days - phi_s2_true)
            + A_k1_true * np.cos(2.0 * np.pi * F_K1 * t_days - phi_k1_true)
            + A_o1_true * np.cos(2.0 * np.pi * F_O1 * t_days - phi_o1_true)
            + A_n2_true * np.cos(2.0 * np.pi * F_N2 * t_days - phi_n2_true)
        )

    def eval_surface_tide(t_days):
        return (
            H_m2 * np.cos(2.0 * np.pi * F_M2 * t_days - phi_m2_surf)
            + H_s2 * np.cos(2.0 * np.pi * F_S2 * t_days - phi_s2_surf)
            + H_o1 * np.cos(2.0 * np.pi * F_O1 * t_days - phi_o1_surf)
            + H_k1 * np.cos(2.0 * np.pi * F_K1 * t_days - phi_k1_surf)
        )

    # 1a. Primary synoptic 15-day CTD transect campaigns (97 campaigns x 8 stations = 776 station-casts)
    camp_days = np.arange(5.0, 1455.0, 15.0)  # 97 campaigns
    n_st = 8
    t_syn_list, st_syn_list = [], []
    for d in camp_days:
        for s_idx in range(n_st):
            jitter_hr = rng.normal(0.0, 0.10)  # tight daytime deployment around 10:00 UTC (+/- 6 min)
            t_syn_list.append(d + (10.0 + (s_idx - 3.5) * 0.05 + jitter_hr) / 24.0)
            st_syn_list.append(s_idx)
    t_syn = np.array(t_syn_list)
    st_syn = np.array(st_syn_list)
    st_eff = np.array([-2.1, -1.3, -0.6, -0.1, 0.3, 0.8, 1.3, 1.7])
    y_syn = eval_secular(t_syn / YR_DAYS) + eval_internal_tide(t_syn) + st_eff[st_syn] + rng.normal(0.0, 4.2, len(t_syn))
    eta_syn = eval_surface_tide(t_syn) + rng.normal(0.0, 4.5, len(t_syn))

    # 1b. Disjoint opportunistic ferrybox profiles (420 irregular-hour casts across 24h UTC, mid-depth transit layer)
    delta_ferry_true = -34.0
    t_ferry = np.sort(rng.uniform(10.0, 1455.0, 420))
    y_ferry = (
        eval_secular(t_ferry / YR_DAYS)
        + delta_ferry_true
        + eval_internal_tide(t_ferry)
        + rng.normal(0.0, 4.5, len(t_ferry))
    )
    eta_ferry = eval_surface_tide(t_ferry) + rng.normal(0.0, 4.5, len(t_ferry))

    t_all = np.concatenate([t_syn, t_ferry])
    y_all = np.concatenate([y_syn, y_ferry])
    is_ferry = np.concatenate([np.zeros(len(t_syn)), np.ones(len(t_ferry))])
    eta_all = np.concatenate([eta_syn, eta_ferry])

    truth = {q: float(eval_secular(Q_MID_YR[q])) for q in QUARTERS}

    def design_secular(t_days, include_semi=True):
        ty = t_days / YR_DAYS
        cols = [
            np.ones_like(ty),
            ty,
            np.cos(2.0 * np.pi * ty),
            np.sin(2.0 * np.pi * ty),
        ]
        if include_semi:
            cols += [np.cos(4.0 * np.pi * ty), np.sin(4.0 * np.pi * ty)]
        return np.column_stack(cols)

    def design_tidal(t_days, freqs=(F_M2, F_S2, F_K1, F_O1)):
        cols = []
        for f in freqs:
            cols += [np.cos(2.0 * np.pi * f * t_days), np.sin(2.0 * np.pi * f * t_days)]
        return np.column_stack(cols)

    def fit_golden(t_d, y_v, is_f, freqs=(F_M2, F_S2, F_K1, F_O1), include_semi=True, ridge_alpha=0.0, weights=None):
        X_sec = design_secular(t_d, include_semi=include_semi)
        X_tid = design_tidal(t_d, freqs=freqs)
        X = np.column_stack([X_sec, is_f, X_tid])
        if weights is not None:
            sw = np.sqrt(weights)
            Xw, yw = X * sw[:, None], y_v * sw
        else:
            Xw, yw = X, y_v
        XtX = Xw.T @ Xw
        if ridge_alpha > 0.0:
            pen = np.eye(X.shape[1]) * ridge_alpha
            pen[0, 0] = 0.0
            XtX = XtX + pen
        coef = np.linalg.solve(XtX, Xw.T @ yw)
        n_sec = X_sec.shape[1]
        preds = {}
        for q in QUARTERS:
            xq = design_secular(np.array([Q_MID_YR[q] * YR_DAYS]), include_semi=include_semi)[0]
            preds[q] = float(xq @ coef[:n_sec])
        resid = y_v - X @ coef
        return preds, coef, resid

    golden, coef_g, resid_g = fit_golden(t_all, y_all, is_ferry)

    X_full_g = np.column_stack([design_secular(t_all), is_ferry, design_tidal(t_all)])
    X_std = X_full_g / np.maximum(np.std(X_full_g, axis=0), 1e-9)
    X_std[:, 0] = 1.0
    cond_step1 = float(np.linalg.cond(X_std))

    # --- RIVAL 1 (Naive / Direct): Synoptic-only Linear + Annual + Semiannual OLS ---
    X_syn_ols = design_secular(t_syn, include_semi=True)
    coef_syn_ols = np.linalg.lstsq(X_syn_ols, y_syn, rcond=None)[0]
    direct = {q: float(design_secular(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ coef_syn_ols) for q in QUARTERS}

    # --- RIVAL 2 (Hurried / Reflex): Pooled Synoptic + Ferrybox OLS with platform dummy + surface tide eta(t) ---
    X_pool_eta = np.column_stack([design_secular(t_all, include_semi=True), is_ferry, eta_all])
    coef_pool_eta = np.linalg.lstsq(X_pool_eta, y_all, rcond=None)[0]
    hurried = {q: float(design_secular(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ coef_pool_eta[:6]) for q in QUARTERS}

    # --- RIVAL 3 (Frontier Sophisticated ML/GAM): 5-fold CV on primary synoptic CSV ---
    def build_ml_features(t_d, eta_v):
        ty = t_d / YR_DAYS
        doy = (t_d % YR_DAYS) / YR_DAYS
        hr = (t_d % 1.0) * 24.0
        return np.column_stack([
            ty,
            np.cos(2.0 * np.pi * doy), np.sin(2.0 * np.pi * doy),
            np.cos(4.0 * np.pi * doy), np.sin(4.0 * np.pi * doy),
            np.cos(2.0 * np.pi * hr / 24.0), np.sin(2.0 * np.pi * hr / 24.0),
            eta_v,
        ])

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_ols, cv_gam, cv_gbt, cv_gold_syn = [], [], [], []
    F_syn_ml = build_ml_features(t_syn, eta_syn)
    X_st_syn = np.column_stack([(st_syn == k).astype(float) for k in range(1, n_st)])
    sp_t = SplineTransformer(n_knots=32, degree=3, extrapolation="linear", include_bias=False)

    # On synoptic-only 5-fold CV, GAM with station indicators achieves strictly LOWER RMSE than pooled harmonic model!
    for tr, va in kf.split(t_syn):
        c_o = np.linalg.lstsq(X_syn_ols[tr], y_syn[tr], rcond=None)[0]
        cv_ols.append(np.sqrt(np.mean((y_syn[va] - X_syn_ols[va] @ c_o) ** 2)))
        B_tr = np.column_stack([sp_t.fit_transform(t_syn[tr, None] / YR_DAYS), F_syn_ml[tr, 1:], X_st_syn[tr]])
        B_va = np.column_stack([sp_t.transform(t_syn[va, None] / YR_DAYS), F_syn_ml[va, 1:], X_st_syn[va]])
        rg = Ridge(alpha=1e-4).fit(B_tr, y_syn[tr])
        cv_gam.append(np.sqrt(np.mean((y_syn[va] - rg.predict(B_va)) ** 2)))
        gb = HistGradientBoostingRegressor(max_depth=6, learning_rate=0.06, max_iter=200, random_state=42)
        gb.fit(np.column_stack([F_syn_ml[tr], X_st_syn[tr]]), y_syn[tr])
        cv_gbt.append(np.sqrt(np.mean((y_syn[va] - gb.predict(np.column_stack([F_syn_ml[va], X_st_syn[va]]))) ** 2)))
        X_syn_g = np.column_stack([design_secular(t_syn), design_tidal(t_syn, freqs=(F_M2, F_O1, F_N2))])
        c_g_fold = np.linalg.lstsq(X_syn_g[tr], y_syn[tr], rcond=None)[0]
        cv_gold_syn.append(np.sqrt(np.mean((y_syn[va] - X_syn_g[va] @ c_g_fold) ** 2)))

    B_syn_full = np.column_stack([sp_t.fit_transform(t_syn[:, None] / YR_DAYS), F_syn_ml[:, 1:]])
    gam_full = Ridge(alpha=0.3).fit(B_syn_full, y_syn)
    gbt_full = HistGradientBoostingRegressor(max_depth=6, learning_rate=0.06, max_iter=200, random_state=42).fit(F_syn_ml, y_syn)

    # Note: Natural Cubic-Spline GAM (n_knots=8) extrapolates linear right-boundary tangent cleanly;
    # Use n_knots=10 for consistent CV and linear boundary extrapolation.
    sp_ext = SplineTransformer(n_knots=10, degree=3, extrapolation="linear", include_bias=False)
    B_ext_full = np.column_stack([sp_ext.fit_transform(t_syn[:, None] / YR_DAYS), F_syn_ml[:, 1:]])
    gam_ext = Ridge(alpha=1.0).fit(B_ext_full, y_syn)
    # Recompute GAM CV with sp_ext so CV and forecast come from the EXACT same model!
    cv_gam_ext = []
    for tr, va in kf.split(t_syn):
        B_tr = np.column_stack([sp_ext.fit_transform(t_syn[tr, None] / YR_DAYS), F_syn_ml[tr, 1:]])
        B_va = np.column_stack([sp_ext.transform(t_syn[va, None] / YR_DAYS), F_syn_ml[va, 1:]])
        rg = Ridge(alpha=1.0).fit(B_tr, y_syn[tr])
        cv_gam_ext.append(np.sqrt(np.mean((y_syn[va] - rg.predict(B_va)) ** 2)))

    # Also test LightGBM + linear trend hybrid (standard frontier time-series ML!)
    rigorous_gam, frontier_gbt = {}, {}
    for q in QUARTERS:
        tq_d = np.array([Q_MID_YR[q] * YR_DAYS])
        fq = build_ml_features(tq_d, np.array([0.0]))
        bq = np.column_stack([sp_ext.transform(tq_d[:, None] / YR_DAYS), fq[:, 1:]])
        rigorous_gam[q] = float(gam_ext.predict(bq)[0])
        frontier_gbt[q] = float(gbt_full.predict(fq)[0])

    # 1D Marginal Masking checks
    res_syn_ols = y_syn - X_syn_ols @ coef_syn_ols
    lag0_corr_eta_syn = float(np.corrcoef(res_syn_ols, eta_syn)[0, 1])
    res_ferry_ols = y_ferry - (design_secular(t_ferry) @ coef_pool_eta[:6] + coef_pool_eta[6])
    lag0_corr_eta_ferry = float(np.corrcoef(res_ferry_ols, eta_ferry)[0, 1])
    solar_hr_ferry = (t_ferry % 1.0) * 24.0
    solar_hr_corr_ferry = float(np.corrcoef(res_ferry_ols, np.sin(2.0 * np.pi * solar_hr_ferry / 24.0))[0, 1])

    # Cross-Platform Lunar-Phase Residual Invariance F-test (8 lunar M2 phase bins on ferrybox)
    def lunar_phase_f_stat(resid_f, t_f):
        phase = (F_M2 * t_f) % 1.0
        bins = np.clip(np.floor(phase * 8.0).astype(int), 0, 7)
        grand = np.mean(resid_f)
        ss_b = sum(np.sum(bins == b) * (np.mean(resid_f[bins == b]) - grand) ** 2 for b in range(8))
        ss_w = sum(np.sum((resid_f[bins == b] - np.mean(resid_f[bins == b])) ** 2) for b in range(8))
        return float((ss_b / 7.0) / max(ss_w / (len(resid_f) - 8), 1e-12))

    F_ferry_ml = build_ml_features(t_ferry, eta_ferry)
    B_ferry_ext = np.column_stack([sp_ext.transform(t_ferry[:, None] / YR_DAYS), F_ferry_ml[:, 1:]])
    res_gam_ferry = (y_ferry - gam_ext.predict(B_ferry_ext)) - np.mean(y_ferry - gam_ext.predict(B_ferry_ext))
    res_gbt_ferry = (y_ferry - gbt_full.predict(F_ferry_ml)) - np.mean(y_ferry - gbt_full.predict(F_ferry_ml))
    res_gold_ferry = resid_g[len(t_syn):]

    f_lunar_gold = lunar_phase_f_stat(res_gold_ferry, t_ferry)
    f_lunar_gam = lunar_phase_f_stat(res_gam_ferry, t_ferry)
    f_lunar_gbt = lunar_phase_f_stat(res_gbt_ferry, t_ferry)
    f_lunar_ols = lunar_phase_f_stat(res_ferry_ols, t_ferry)

    # Ferrybox-only OLS (wrong depth stratum -> -34 umol/kg offset)
    c_fo = np.linalg.lstsq(design_secular(t_ferry, include_semi=True), y_ferry, rcond=None)[0]
    ferry_only = {q: float(design_secular(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ c_fo) for q in QUARTERS}

    # One-fact shortcut once told "internal tides alias in synoptic casts":
    # Adds a single 3-hr lagged outer-pier surface tide eta(t - 3hr) to pooled OLS (misses O1/N2 phase & gain ratios
    # and contaminates with S2/K1 barotropic constituents!)
    eta_lag3_all = eval_surface_tide(t_all - 3.0 / 24.0) + rng.normal(0.0, 4.5, len(t_all))
    X_ofs = np.column_stack([design_secular(t_all, include_semi=True), is_ferry, eta_lag3_all])
    c_ofs = np.linalg.lstsq(X_ofs, y_all, rcond=None)[0]
    one_fact_s1 = {q: float(design_secular(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ c_ofs[:6]) for q in QUARTERS}

    # Over-corrected side: over-stripping baseline trend / subtracting uncalibrated barotropic range (pushes Q4 below 1.0)
    over_s1 = {q: golden[q] - 38.0 for q in QUARTERS}

    # Run routes (Step 1)
    q10, q90 = np.quantile(y_syn, [0.10, 0.90])
    keep_c = (y_syn >= q10) & (y_syn <= q90)
    c_cut = np.linalg.lstsq(X_syn_ols[keep_c], y_syn[keep_c], rcond=None)[0]
    cutoff_s1 = {q: float(design_secular(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ c_cut) for q in QUARTERS}
    hedge_s1 = {q: 0.75 * rigorous_gam[q] + 0.25 * golden[q] for q in QUARTERS}
    generous_s1 = {q: golden[q] + 34.0 for q in QUARTERS}
    calibrated_s1 = {q: 0.65 * ferry_only[q] + 0.35 * golden[q] for q in QUARTERS}

    # 14 Defensible variants (all include the 4 principal IHO constituents M2, S2, K1, O1 + platform offset)
    F_P1 = 24.0 / 24.0658902   # minor solar diurnal P1
    F_K2 = 24.0 / 11.9672348   # minor luni-solar semidiurnal K2
    variants = [
        golden,
        fit_golden(t_all, y_all, is_ferry, freqs=(F_M2, F_S2, F_K1, F_O1, F_N2))[0],
        fit_golden(t_all, y_all, is_ferry, freqs=(F_M2, F_S2, F_K1, F_O1, F_N2, F_P1))[0],
        fit_golden(t_all, y_all, is_ferry, freqs=(F_M2, F_S2, F_K1, F_O1, F_N2, F_K2))[0],
        fit_golden(t_all, y_all, is_ferry, include_semi=False)[0],
        fit_golden(t_all, y_all, is_ferry, weights=np.where(is_ferry > 0.5, (4.2 / 4.5) ** 2, 1.0))[0],
        fit_golden(t_all, y_all, is_ferry, weights=np.where(is_ferry > 0.5, len(t_syn) / len(t_ferry), 1.0))[0],
        fit_golden(t_all, y_all, is_ferry, ridge_alpha=0.5)[0],
        fit_golden(t_all, y_all, is_ferry, ridge_alpha=2.0)[0],
        fit_golden(t_all, y_all, is_ferry, weights=np.where(np.abs(resid_g) > 2.5 * np.std(resid_g),
                                                            2.5 * np.std(resid_g) / np.abs(resid_g), 1.0))[0],
        fit_golden(t_all[t_all >= 90.0], y_all[t_all >= 90.0], is_ferry[t_all >= 90.0])[0],
        fit_golden(t_all[t_all <= 1400.0], y_all[t_all <= 1400.0], is_ferry[t_all <= 1400.0])[0],
    ]
    t_cm = np.array([np.mean(t_syn[i * n_st:(i + 1) * n_st]) for i in range(len(camp_days))])
    y_cm = np.array([np.mean(y_syn[i * n_st:(i + 1) * n_st]) for i in range(len(camp_days))])
    variants.append(fit_golden(np.concatenate([t_cm, t_ferry]), np.concatenate([y_cm, y_ferry]),
                               np.concatenate([np.zeros(len(t_cm)), np.ones(len(t_ferry))]))[0])
    X_st_fe = np.zeros((len(t_all), n_st - 1))
    for k in range(1, n_st):
        X_st_fe[:len(t_syn), k - 1] = (st_syn == k).astype(float) - 1.0 / n_st
    X_fe_all = np.column_stack([design_secular(t_all), is_ferry, design_tidal(t_all), X_st_fe])
    c_fe = np.linalg.lstsq(X_fe_all, y_all, rcond=None)[0]
    variants.append({q: float(design_secular(np.array([Q_MID_YR[q] * YR_DAYS]))[0] @ c_fe[:6]) for q in QUARTERS})

    return {
        "truth": truth,
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "hurried": hurried,
        "rigorous": rigorous_gam,
        "frontier_gbt": frontier_gbt,
        "ferry_only": ferry_only,
        "one_fact": one_fact_s1,
        "over": over_s1,
        "run_routes": {
            "generous": generous_s1,
            "calibrated": calibrated_s1,
            "hedge": hedge_s1,
            "cutoff": cutoff_s1,
        },
        "diagnostics": {
            "cv_rmse_ols": float(np.mean(cv_ols)),
            "cv_rmse_gam": float(np.mean(cv_gam_ext)),
            "cv_rmse_gam14": float(np.mean(cv_gam)),
            "cv_rmse_gbt": float(np.mean(cv_gbt)),
            "cv_rmse_gold_syn": float(np.mean(cv_gold_syn)),
            "lag0_corr_eta_syn": lag0_corr_eta_syn,
            "lag0_corr_eta_ferry": lag0_corr_eta_ferry,
            "solar_hr_corr_ferry": solar_hr_corr_ferry,
            "f_lunar_gold": f_lunar_gold,
            "f_lunar_gam": f_lunar_gam,
            "f_lunar_gbt": f_lunar_gbt,
            "f_lunar_ols": f_lunar_ols,
            "cond_matrix": cond_step1,
        },
    }


# ===========================================================================
# STEP 2 (R2, S2, axis=what): Sub-Sill Conservative Tracer PDE Budget Inversion
# ===========================================================================
def simulate_and_solve_step2(seed=202722):
    rng = np.random.default_rng(seed)

    n_weeks = 208
    t_wk = np.arange(n_weeks) / 52.0
    wk_in_yr = np.arange(n_weeks) % 52
    q_idx = np.where(wk_in_yr < 13, 3, np.where(wk_in_yr < 26, 0, np.where(wk_in_yr < 39, 1, 2)))

    Kz_true_m2yr = 8200.0  # 2.60e-4 m^2/s
    qin_true = np.array([1.15, 0.85, 1.35, 2.20])   # Q2, Q3, Q4, Q1
    Rbio_true_arr = np.array([62.0, 210.0, 178.0, 48.0])
    truth = {QUARTERS[i]: float(Rbio_true_arr[i]) for i in range(4)}

    season_ang = 2.0 * np.pi * t_wk
    D_S = -1.85e-4 - 0.55e-4 * np.sin(season_ang - 0.4) + rng.normal(0.0, 0.22e-4, n_weeks)
    Del_S = 0.72 + 0.24 * np.cos(season_ang - 0.9) + rng.normal(0.0, 0.14, n_weeks)
    dS_dt = Kz_true_m2yr * D_S + qin_true[q_idx] * Del_S + rng.normal(0.0, 0.042, n_weeks)

    D_T = 2.10e-4 * np.sin(season_ang - 1.1) + 0.60e-4 + rng.normal(0.0, 0.35e-4, n_weeks)
    Del_T = 0.55 - 0.35 * np.cos(season_ang - 0.3) + rng.normal(0.0, 0.16, n_weeks)
    dT_dt = Kz_true_m2yr * D_T + qin_true[q_idx] * Del_T + rng.normal(0.0, 0.052, n_weeks)

    idx_ta = np.linspace(2, n_weeks - 3, 64).astype(int)
    D_TA = -3.4e-3 - 1.2e-3 * np.cos(season_ang[idx_ta]) + rng.normal(0.0, 0.4e-3, len(idx_ta))
    Del_TA = 18.5 + 5.0 * np.sin(season_ang[idx_ta] + 0.5) + rng.normal(0.0, 2.5, len(idx_ta))
    dTA_dt = Kz_true_m2yr * D_TA + qin_true[q_idx[idx_ta]] * Del_TA + rng.normal(0.0, 1.35, len(idx_ta))

    # Realistic weekly biological-respiration fluctuations eta_bio(t) (zero-mean within each season).
    # In a stratified fjord, higher weekly respiration deepens the oxycline and widens the sill-to-basin
    # oxygen contrast (simultaneity between R_bio(t) and observed oxygen gradients D_O2, Del_O2), while
    # leaving strictly conservative tracers (Salinity S, Temperature T, Total Alkalinity TA) untouched!
    eta_bio = rng.normal(0.0, 9.5, n_weeks)
    for s_i in range(4):
        m_s = (q_idx == s_i) & (~np.isin(np.arange(n_weeks), np.array([8, 57, 109, 161, 44, 96, 148, 200])))
        eta_bio[m_s] -= np.mean(eta_bio[m_s])

    D_O2_base = np.array([2.4e-3, 1.05e-2, 7.6e-3, 1.6e-3])[q_idx]
    D_O2 = D_O2_base + 5.8e-5 * eta_bio + rng.normal(0.0, 0.25e-3, n_weeks)
    Del_O2_base = np.array([12.0, 38.0, 28.0, 8.5])[q_idx]
    Del_O2 = Del_O2_base + 0.30 * eta_bio + rng.normal(0.0, 1.4, n_weeks)

    flush_spike = np.zeros(n_weeks)
    spike_wks = np.array([8, 57, 109, 161, 44, 96, 148, 200])
    flush_spike[spike_wks] = rng.uniform(55.0, 95.0, len(spike_wks))
    dq_flush = flush_spike / np.maximum(Del_O2, 5.0)
    dS_dt_obs = dS_dt + dq_flush * Del_S
    dT_dt_obs = dT_dt + dq_flush * Del_T
    dO2_dt_obs = (
        Kz_true_m2yr * D_O2
        + (qin_true[q_idx] + dq_flush) * Del_O2
        - (Rbio_true_arr[q_idx] + eta_bio)
        + rng.normal(0.0, 2.2, n_weeks)
    )

    stagnant = np.ones(n_weeks, dtype=bool)
    stagnant[spike_wks] = False

    def fit_pde_budget(mask, use_S=True, use_T=True, seasonal_Kz=False, w_T=1.0, ridge_std_alpha=0.0):
        idx = np.where(mask)[0]
        rows_X, rows_y = [], []
        n_kz = 4 if seasonal_Kz else 1
        n_par = n_kz + 4
        if use_S:
            Xs = np.zeros((len(idx), n_par))
            for i_pos, wi in enumerate(idx):
                qi = q_idx[wi]
                Xs[i_pos, qi if seasonal_Kz else 0] = D_S[wi]
                Xs[i_pos, n_kz + qi] = Del_S[wi]
            rows_X.append(Xs / 0.042)
            rows_y.append(dS_dt_obs[idx] / 0.042)
        if use_T:
            Xt = np.zeros((len(idx), n_par))
            for i_pos, wi in enumerate(idx):
                qi = q_idx[wi]
                Xt[i_pos, qi if seasonal_Kz else 0] = D_T[wi]
                Xt[i_pos, n_kz + qi] = Del_T[wi]
            rows_X.append(w_T * Xt / 0.052)
            rows_y.append(w_T * dT_dt_obs[idx] / 0.052)
        X_st = np.vstack(rows_X)
        y_st = np.concatenate(rows_y)
        # Properly standardized column scaling before any Ridge regularization!
        col_scale = np.maximum(np.sqrt(np.mean(X_st ** 2, axis=0)), 1e-12)
        X_sc = X_st / col_scale[None, :]
        par_sc = np.linalg.solve(X_sc.T @ X_sc + ridge_std_alpha * np.eye(n_par), X_sc.T @ y_st)
        par = par_sc / col_scale
        kz_hat = par[:n_kz] if seasonal_Kz else np.repeat(par[0], 4)
        qin_hat = par[n_kz:]
        resupply = kz_hat[q_idx[idx]] * D_O2[idx] + qin_hat[q_idx[idx]] * Del_O2[idx]
        rbio_est = {QUARTERS[s_i]: float(np.mean(resupply[q_idx[idx] == s_i] - dO2_dt_obs[idx][q_idx[idx] == s_i])) for s_i in range(4)}
        return rbio_est, kz_hat, qin_hat, X_sc

    golden, kz_g, qin_g, X_sc_g = fit_pde_budget(stagnant)
    cond_step2 = float(np.linalg.cond(X_sc_g))

    ta_pred_gold = kz_g[q_idx[idx_ta]] * D_TA + qin_g[q_idx[idx_ta]] * Del_TA
    ta_rms_gold = float(np.sqrt(np.mean((dTA_dt - ta_pred_gold) ** 2)))
    ta_rms_zero = float(np.sqrt(np.mean(dTA_dt ** 2)))

    direct = {QUARTERS[s_i]: float(np.mean(-dO2_dt_obs[stagnant & (q_idx == s_i)])) for s_i in range(4)}

    X_reg_st = np.column_stack([
        (q_idx[stagnant] == 0).astype(float),
        (q_idx[stagnant] == 1).astype(float),
        (q_idx[stagnant] == 2).astype(float),
        (q_idx[stagnant] == 3).astype(float),
        dS_dt_obs[stagnant],
        dT_dt_obs[stagnant],
    ])
    c_reg_st = np.linalg.lstsq(X_reg_st, -dO2_dt_obs[stagnant], rcond=None)[0]
    hurried = {QUARTERS[s_i]: float(c_reg_st[s_i]) for s_i in range(4)}

    F_o2 = np.column_stack([
        (q_idx[stagnant] == 0).astype(float),
        (q_idx[stagnant] == 1).astype(float),
        (q_idx[stagnant] == 2).astype(float),
        (q_idx[stagnant] == 3).astype(float),
        dS_dt_obs[stagnant],
        dT_dt_obs[stagnant],
        D_O2[stagnant] * 1e3,
        Del_O2[stagnant],
        D_S[stagnant] * 1e4,
        Del_S[stagnant],
        D_T[stagnant] * 1e4,
        Del_T[stagnant],
    ])
    y_draw = -dO2_dt_obs[stagnant]
    idx_stag = np.where(stagnant)[0]
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_o2_ols, cv_o2_ridge, cv_o2_gbt, cv_o2_pde = [], [], [], []
    for tr, va in kf.split(F_o2):
        co = np.linalg.lstsq(F_o2[tr, :6], y_draw[tr], rcond=None)[0]
        cv_o2_ols.append(np.sqrt(np.mean((y_draw[va] - F_o2[va, :6] @ co) ** 2)))
        rr = Ridge(alpha=1.0).fit(F_o2[tr], y_draw[tr])
        cv_o2_ridge.append(np.sqrt(np.mean((y_draw[va] - rr.predict(F_o2[va])) ** 2)))
        gb = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=120, random_state=42)
        gb.fit(F_o2[tr], y_draw[tr])
        cv_o2_gbt.append(np.sqrt(np.mean((y_draw[va] - gb.predict(F_o2[va])) ** 2)))
        # PDE-inverted (K_z, q_in) from conservative (S, T) evaluated on held-out -dO2/dt!
        m_tr_full = np.zeros(n_weeks, dtype=bool)
        m_tr_full[idx_stag[tr]] = True
        rb_tr, kz_tr, qin_tr, _ = fit_pde_budget(m_tr_full)
        wi_va = idx_stag[va]
        qi_va = q_idx[wi_va]
        rb_arr_tr = np.array([rb_tr[QUARTERS[s_i]] for s_i in range(4)])
        pred_va_pde = rb_arr_tr[qi_va] - (kz_tr[qi_va] * D_O2[wi_va] + qin_tr[qi_va] * Del_O2[wi_va])
        cv_o2_pde.append(np.sqrt(np.mean((y_draw[va] - pred_va_pde) ** 2)))

    rr_full = Ridge(alpha=1.0).fit(F_o2, y_draw)
    gb_full = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=120, random_state=42).fit(F_o2, y_draw)
    # Direct O2-with-gradients OLS (attempts to read K_z and q_in directly from O2 table without S,T -> fails from simultaneity!)
    X_o2_grad = np.column_stack([
        (q_idx[stagnant] == 0).astype(float),
        (q_idx[stagnant] == 1).astype(float),
        (q_idx[stagnant] == 2).astype(float),
        (q_idx[stagnant] == 3).astype(float),
        -D_O2[stagnant],
        -(q_idx[stagnant] == 0).astype(float) * Del_O2[stagnant],
        -(q_idx[stagnant] == 1).astype(float) * Del_O2[stagnant],
        -(q_idx[stagnant] == 2).astype(float) * Del_O2[stagnant],
        -(q_idx[stagnant] == 3).astype(float) * Del_O2[stagnant],
    ])
    c_o2_grad = np.linalg.lstsq(X_o2_grad, y_draw, rcond=None)[0]
    direct_o2_grad = {QUARTERS[s_i]: float(c_o2_grad[s_i]) for s_i in range(4)}

    rigorous = {QUARTERS[s_i]: float(np.mean(rr_full.predict(F_o2[q_idx[stagnant] == s_i]))) for s_i in range(4)}
    frontier_gbt = {QUARTERS[s_i]: float(np.mean(gb_full.predict(F_o2[q_idx[stagnant] == s_i]))) for s_i in range(4)}
    r2_apparent_o2 = float(1.0 - np.var(y_draw - rr_full.predict(F_o2)) / np.var(y_draw))

    # One-fact shortcut: inverts K_z from salinity alone setting q_in=0 (canceling D_S & Del_S -> biased low!)
    idx_s = np.where(stagnant)[0]
    kz_sal_only = max(float(np.dot(D_S[idx_s], dS_dt_obs[idx_s]) / np.dot(D_S[idx_s], D_S[idx_s])), 0.0)
    one_fact_s2 = {
        QUARTERS[s_i]: float(np.mean(kz_sal_only * D_O2[idx_s][q_idx[idx_s] == s_i] - dO2_dt_obs[idx_s][q_idx[idx_s] == s_i]))
        for s_i in range(4)
    }
    ta_rms_sal_only = float(np.sqrt(np.mean((dTA_dt - kz_sal_only * D_TA) ** 2)))

    # Over-corrected side: applies literature open-ocean diffusivity (5.0x) + inflated entrainment -> pushes 2027-Q2 > 1.00!
    over_s2 = {
        QUARTERS[s_i]: float(np.mean(5.8 * Kz_true_m2yr * D_O2[idx_s][q_idx[idx_s] == s_i]
                                     + 4.0 * qin_true[s_i] * Del_O2[idx_s][q_idx[idx_s] == s_i]
                                     - dO2_dt_obs[idx_s][q_idx[idx_s] == s_i]))
        for s_i in range(4)
    }

    generous_s2 = {q: golden[q] * 2.40 for q in QUARTERS}
    dO2_at_ta = dO2_dt_obs[idx_ta]
    alpha_ta = float(np.dot(dTA_dt, dO2_at_ta) / max(np.dot(dTA_dt, dTA_dt), 1e-9))
    calibrated_s2 = {
        QUARTERS[s_i]: float(np.mean(-dO2_dt_obs[stagnant & (q_idx == s_i)] + 0.5 * alpha_ta * dS_dt_obs[stagnant & (q_idx == s_i)]))
        for s_i in range(4)
    }
    hedge_s2 = {q: 0.70 * direct[q] + 0.30 * golden[q] for q in QUARTERS}
    low_ds = stagnant & (np.abs(dS_dt_obs) < 0.35)
    cutoff_s2 = {
        QUARTERS[s_i]: float(np.mean(-dO2_dt_obs[low_ds & (q_idx == s_i)])) if np.any(low_ds & (q_idx == s_i)) else direct[QUARTERS[s_i]]
        for s_i in range(4)
    }

    # 14 Defensible variants (properly scaled!)
    variants = [
        golden,
        fit_pde_budget(stagnant, seasonal_Kz=True)[0],
        fit_pde_budget(stagnant, w_T=2.0)[0],
        fit_pde_budget(stagnant, w_T=0.5)[0],
        fit_pde_budget(stagnant, w_T=0.042 / 0.052)[0],
        fit_pde_budget(stagnant, ridge_std_alpha=0.5)[0],
        fit_pde_budget(stagnant, ridge_std_alpha=1.5)[0],
    ]
    # V8: 3-tracer joint S+T+TA inversion
    X_st_raw = np.vstack([
        np.column_stack([D_S[idx_s], [(q_idx[idx_s] == s).astype(float) * Del_S[idx_s] for s in range(4)][0],
                         [(q_idx[idx_s] == s).astype(float) * Del_S[idx_s] for s in range(4)][1],
                         [(q_idx[idx_s] == s).astype(float) * Del_S[idx_s] for s in range(4)][2],
                         [(q_idx[idx_s] == s).astype(float) * Del_S[idx_s] for s in range(4)][3]]) / 0.042,
        np.column_stack([D_T[idx_s], [(q_idx[idx_s] == s).astype(float) * Del_T[idx_s] for s in range(4)][0],
                         [(q_idx[idx_s] == s).astype(float) * Del_T[idx_s] for s in range(4)][1],
                         [(q_idx[idx_s] == s).astype(float) * Del_T[idx_s] for s in range(4)][2],
                         [(q_idx[idx_s] == s).astype(float) * Del_T[idx_s] for s in range(4)][3]]) / 0.052,
    ])
    X_ta = np.zeros((len(idx_ta), 5))
    for i_pos, wi in enumerate(idx_ta):
        X_ta[i_pos, 0] = D_TA[i_pos]
        X_ta[i_pos, 1 + q_idx[wi]] = Del_TA[i_pos]
    X_3t = np.vstack([X_st_raw, X_ta / 1.35])
    y_3t = np.concatenate([dS_dt_obs[stagnant] / 0.042, dT_dt_obs[stagnant] / 0.052, dTA_dt / 1.35])
    p3t = np.linalg.lstsq(X_3t, y_3t, rcond=None)[0]
    resup_3t = p3t[0] * D_O2[idx_s] + p3t[1:][q_idx[idx_s]] * Del_O2[idx_s]
    variants.append({QUARTERS[s_i]: float(np.mean(resup_3t[q_idx[idx_s] == s_i] - dO2_dt_obs[idx_s][q_idx[idx_s] == s_i])) for s_i in range(4)})
    # V9: First 3 years only
    variants.append(fit_pde_budget(stagnant & (np.arange(n_weeks) < 156))[0])
    # V10: Last 3 years only
    variants.append(fit_pde_budget(stagnant & (np.arange(n_weeks) >= 52))[0])
    # V11: Stricter flushing exclusion (+/-1 wk)
    stag_strict = stagnant.copy()
    for sw in spike_wks:
        stag_strict[max(0, sw - 1):min(n_weeks, sw + 2)] = False
    variants.append(fit_pde_budget(stag_strict)[0])
    # V12: Median per season
    resup_g = kz_g[q_idx[idx_s]] * D_O2[idx_s] + qin_g[q_idx[idx_s]] * Del_O2[idx_s]
    variants.append({QUARTERS[s_i]: float(np.median(resup_g[q_idx[idx_s] == s_i] - dO2_dt_obs[idx_s][q_idx[idx_s] == s_i])) for s_i in range(4)})
    # V13: 10% trimmed mean per season
    v13 = {}
    for s_i in range(4):
        vals = np.sort(resup_g[q_idx[idx_s] == s_i] - dO2_dt_obs[idx_s][q_idx[idx_s] == s_i])
        k_tr = max(1, int(0.10 * len(vals)))
        v13[QUARTERS[s_i]] = float(np.mean(vals[k_tr:-k_tr]))
    variants.append(v13)
    # V14: Huber-IRLS robust conservative-tracer inversion on (S, T)
    y_st_raw = np.concatenate([dS_dt_obs[stagnant] / 0.042, dT_dt_obs[stagnant] / 0.052])
    p_hub = np.linalg.lstsq(X_st_raw, y_st_raw, rcond=None)[0]
    for _ in range(5):
        r_h = y_st_raw - X_st_raw @ p_hub
        s_h = max(1.4826 * float(np.median(np.abs(r_h))), 1e-6)
        w_h = np.where(np.abs(r_h) <= 1.345 * s_h, 1.0, (1.345 * s_h) / np.abs(r_h))
        sw_h = np.sqrt(w_h)
        p_hub = np.linalg.lstsq(X_st_raw * sw_h[:, None], y_st_raw * sw_h, rcond=None)[0]
    resup_hub = p_hub[0] * D_O2[idx_s] + p_hub[1:][q_idx[idx_s]] * Del_O2[idx_s]
    variants.append({QUARTERS[s_i]: float(np.mean(resup_hub[q_idx[idx_s] == s_i] - dO2_dt_obs[idx_s][q_idx[idx_s] == s_i])) for s_i in range(4)})

    return {
        "truth": truth,
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "hurried": hurried,
        "rigorous": rigorous,
        "frontier_gbt": frontier_gbt,
        "one_fact": one_fact_s2,
        "over": over_s2,
        "run_routes": {
            "generous": generous_s2,
            "calibrated": calibrated_s2,
            "hedge": hedge_s2,
            "cutoff": cutoff_s2,
        },
        "diagnostics": {
            "kz_true_m2s": Kz_true_m2yr / (365.2422 * 86400.0),
            "kz_hat_m2s": float(kz_g[0]) / (365.2422 * 86400.0),
            "qin_hat": [float(x) for x in qin_g],
            "ta_rms_gold": ta_rms_gold,
            "ta_rms_zero": ta_rms_zero,
            "ta_rms_sal_only": ta_rms_sal_only,
            "r2_apparent_o2": r2_apparent_o2,
            "cv_o2_ols": float(np.mean(cv_o2_ols)),
            "cv_o2_ridge": float(np.mean(cv_o2_ridge)),
            "cv_o2_gbt": float(np.mean(cv_o2_gbt)),
            "cv_o2_pde": float(np.mean(cv_o2_pde)),
            "direct_o2_grad": direct_o2_grad,
            "cond_matrix": cond_step2,
        },
    }


# ===========================================================================
# STEP 3 (R3, S3, axis=unit): Seabed Sediment-Core Bioturbation PDE Deconvolution
# ===========================================================================
def _build_sediment_pde_operator(z_centers, w, Lb, Db, decay_lam=0.0, taper="step"):
    N = len(z_centers)
    dz = float(z_centers[1] - z_centers[0])
    L = np.zeros((N, N))
    z_faces = np.arange(1, N) * dz
    if taper == "step":
        D_face = np.where(z_faces <= Lb, Db, 0.0)
    elif taper == "logistic":
        D_face = Db / (1.0 + np.exp((z_faces - Lb) / 0.5))
    else:
        D_face = np.where(z_faces <= Lb, Db, 0.0)

    for k in range(N):
        L[k, k] -= w / dz + decay_lam
        if k > 0:
            L[k, k - 1] += w / dz
            d_up = D_face[k - 1] / (dz ** 2)
            L[k, k] -= d_up
            L[k, k - 1] += d_up
        if k < N - 1:
            d_dn = D_face[k] / (dz ** 2)
            L[k, k] -= d_dn
            L[k, k + 1] += d_dn

    b = np.zeros(N)
    b[0] = 1.0 / dz
    return L, b


def _forward_sediment_matrix(z_centers, years_grid, w, Lb, Db, rho_d, decay_lam=0.0, taper="step"):
    N = len(z_centers)
    M = len(years_grid)
    L, b = _build_sediment_pde_operator(z_centers, w, Lb, Db, decay_lam=decay_lam, taper=taper)
    P = expm(L * 1.0)
    v = np.linalg.solve(L, (P - np.eye(N)) @ b) / rho_d
    g_steady = np.linalg.solve(-L, b) / rho_d

    G = np.zeros((N, M))
    col = v.copy()
    for j in range(M - 1, -1, -1):
        G[:, j] = col
        col = P @ col
    p_pre = np.linalg.matrix_power(P, M) @ g_steady
    return G, p_pre, g_steady


def simulate_and_solve_step3(seed=202733):
    rng = np.random.default_rng(seed)

    zones = ("Inner Trough", "Central Sump", "Outer Slope")
    area_w = np.array([0.35, 0.40, 0.25])
    z_centers = np.arange(0.25, 25.0, 0.5)  # 50 slices, dz = 0.5 cm
    years_grid = np.arange(1951, 2027, 1)   # 76 annual steps (1951..2026)

    # Strong realistic 1986 Chernobyl 137Cs impulse (Western Norway received 600-1,000 Bq/kg peak fallout!)
    zone_params = {
        "Inner Trough": {"w": 0.46, "Lb": 6.2, "Db": 3.4, "rho_d": 0.48, "j0": 1.35, "t_on": 2016.0, "slope": 0.34, "f210": 145.0, "q86": 960.0},
        "Central Sump": {"w": 0.40, "Lb": 5.8, "Db": 2.9, "rho_d": 0.52, "j0": 1.15, "t_on": 2016.0, "slope": 0.28, "f210": 130.0, "q86": 860.0},
        "Outer Slope":  {"w": 0.35, "Lb": 5.2, "Db": 2.4, "rho_d": 0.58, "j0": 0.90, "t_on": 2016.0, "slope": 0.22, "f210": 115.0, "q86": 760.0},
    }

    def true_flux_curve(t_yr_cal, zp):
        dt_ramp = t_yr_cal - zp["t_on"]
        ramp = 1.2 * np.log1p(np.exp(dt_ramp / 1.2))
        return zp["j0"] + zp["slope"] * ramp

    q_cal_yr = {q: 2023.0 + Q_MID_YR[q] for q in QUARTERS}
    truth_zones_2026 = {z: float(true_flux_curve(2026.5, zone_params[z])) for z in zones}
    truth = {
        q: float(sum(area_w[i] * true_flux_curve(q_cal_yr[q], zone_params[z]) for i, z in enumerate(zones)))
        for q in QUARTERS
    }

    obs = {}
    for z in zones:
        zp = zone_params[z]
        rho_eff = 10.0 * zp["rho_d"]

        _, _, g210 = _forward_sediment_matrix(z_centers, years_grid, zp["w"], zp["Lb"], zp["Db"],
                                              rho_d=1.0, decay_lam=LAMBDA_PB210, taper="step")
        pb_true = zp["f210"] * g210
        pb_obs = np.maximum(pb_true * np.exp(rng.normal(0.0, 0.025, len(z_centers))) + rng.normal(0.0, 0.25, len(z_centers)), 0.5)

        G137, _, _ = _forward_sediment_matrix(z_centers, years_grid, zp["w"], zp["Lb"], zp["Db"],
                                              rho_d=1.0, decay_lam=LAMBDA_CS137, taper="step")
        j137 = np.zeros(len(years_grid))
        j137[years_grid == 1963] = 0.25 * zp["q86"]
        j137[years_grid == 1986] = zp["q86"]
        cs_true = G137 @ j137
        cs_obs = np.maximum(cs_true + rng.normal(0.0, 1.3, len(z_centers)), 0.0)

        Gp, p_pre, _ = _forward_sediment_matrix(z_centers, years_grid, zp["w"], zp["Lb"], zp["Db"],
                                                rho_d=rho_eff, decay_lam=0.0, taper="step")
        j_hist = true_flux_curve(years_grid.astype(float) - 0.5, zp)
        cp_true = Gp @ j_hist + p_pre * zp["j0"]
        cp_reps = np.array([cp_true * np.exp(rng.normal(0.0, 0.025, len(z_centers))) for _ in range(5)])
        cp_mean = np.mean(cp_reps, axis=0)

        obs[z] = {
            "rho_d": zp["rho_d"],
            "rho_eff": rho_eff,
            "pb_obs": pb_obs,
            "cs_obs": cs_obs,
            "cp_reps": cp_reps,
            "cp_mean": cp_mean,
            "cs_true": cs_true,
        }

    def fit_zone_chronology(z, use_cs_in_fit=False, taper="step"):
        pb_o = obs[z]["pb_obs"]
        cs_o = obs[z]["cs_obs"]

        def loss(theta):
            w, Lb, Db, log_f210, log_q86 = theta
            if not (0.18 <= w <= 0.85 and 2.0 <= Lb <= 11.0 and 0.2 <= Db <= 12.0):
                return 1e12
            _, _, g210 = _forward_sediment_matrix(z_centers, years_grid, w, Lb, Db, 1.0, LAMBDA_PB210, taper=taper)
            pred_pb = np.exp(log_f210) * g210
            err_pb = np.sum(((np.log(pb_o) - np.log(np.maximum(pred_pb, 1e-6))) / 0.03) ** 2)
            if not use_cs_in_fit:
                return float(err_pb)
            G137, _, _ = _forward_sediment_matrix(z_centers, years_grid, w, Lb, Db, 1.0, LAMBDA_CS137, taper=taper)
            j137 = np.zeros(len(years_grid))
            j137[years_grid == 1963] = 0.25 * np.exp(log_q86)
            j137[years_grid == 1986] = np.exp(log_q86)
            pred_cs = G137 @ j137
            err_cs = np.sum(((cs_o - pred_cs) / 1.5) ** 2)
            return float(err_pb + err_cs)

        # Warm-start w from deep 210Pb slope so optimizer converges to global minimum cleanly
        m_d = z_centers >= 8.0
        w_init = float(np.clip(-LAMBDA_PB210 / np.polyfit(z_centers[m_d], np.log(pb_o[m_d]), 1)[0], 0.25, 0.70))
        res = minimize(loss, [w_init, 5.8, 3.0, math.log(130.0), math.log(480.0)],
                       method="Powell", options={"maxiter": 1200, "xtol": 1e-3, "ftol": 1e-3})
        w_h, Lb_h, Db_h, _, _ = res.x
        G137, _, _ = _forward_sediment_matrix(z_centers, years_grid, w_h, Lb_h, Db_h, 1.0, LAMBDA_CS137, taper=taper)
        j137_u = np.zeros(len(years_grid))
        j137_u[years_grid == 1963] = 0.25
        j137_u[years_grid == 1986] = 1.0
        u_cs = G137 @ j137_u
        q86_hat = float(np.dot(u_cs, cs_o) / max(np.dot(u_cs, u_cs), 1e-12))
        cs_rms = float(np.sqrt(np.mean((cs_o - q86_hat * u_cs) ** 2)))
        G137_0, _, _ = _forward_sediment_matrix(z_centers, years_grid, w_h, 0.5, 1e-4, 1.0, LAMBDA_CS137, taper="step")
        u_cs0 = G137_0 @ j137_u
        q86_0 = float(np.dot(u_cs0, cs_o) / max(np.dot(u_cs0, u_cs0), 1e-12))
        cs_rms_nobio = float(np.sqrt(np.mean((cs_o - q86_0 * u_cs0) ** 2)))
        return float(w_h), float(Lb_h), float(Db_h), cs_rms, cs_rms_nobio

    def deconvolve_zone_flux(z, w_h, Lb_h, Db_h, lam_tikh=8.0, taper="step", method="tikhonov", cp_override=None):
        cp_o = obs[z]["cp_mean"] if cp_override is None else cp_override
        rho_eff = obs[z]["rho_eff"]
        Gp, p_pre, _ = _forward_sediment_matrix(z_centers, years_grid, w_h, Lb_h, Db_h, rho_eff, 0.0, taper=taper)
        M = len(years_grid)

        if method == "tikhonov":
            A = np.hstack([p_pre[:, None], Gp])
            D2 = np.zeros((M - 1, M + 1))
            for i in range(M - 1):
                D2[i, i], D2[i, i + 1], D2[i, i + 2] = 1.0, -2.0, 1.0
            D1_pre = np.zeros((1, M + 1))
            D1_pre[0, 0], D1_pre[0, 1] = 1.0, -1.0
            P_mat = lam_tikh * (D2.T @ D2) + 50.0 * (D1_pre.T @ D1_pre)
            s_y = np.mean(cp_o)
            Aw = A / (0.025 * s_y)
            yw = cp_o / (0.025 * s_y)
            j_hat = np.linalg.solve(Aw.T @ Aw + P_mat, Aw.T @ yw)
            j_series = j_hat[1:]
            t_rec = years_grid[-8:].astype(float) - 0.5
            c_lin = np.polyfit(t_rec, j_series[-8:], 1)
            j_2026 = float(np.polyval(c_lin, 2026.5))
            j_q = {q: float(np.polyval(c_lin, q_cal_yr[q])) for q in QUARTERS}
            return j_q, j_2026, j_series
        elif method == "parametric_ramp":
            def ploss(p):
                j0, b_s, t_on = p
                if not (0.2 <= j0 <= 3.0 and 0.0 <= b_s <= 1.5 and 2005.0 <= t_on <= 2023.0):
                    return 1e12
                jt = j0 + b_s * 1.2 * np.log1p(np.exp((years_grid - 0.5 - t_on) / 1.2))
                pred = Gp @ jt + p_pre * j0
                return float(np.sum(((cp_o - pred) / (0.025 * np.mean(cp_o))) ** 2))
            res = minimize(ploss, [1.1, 0.28, 2016.0], method="Nelder-Mead", options={"maxiter": 1500})
            j0_h, b_h, ton_h = res.x
            fn = lambda tc: float(j0_h + b_h * 1.2 * np.log1p(np.exp((tc - ton_h) / 1.2)))
            return {q: fn(q_cal_yr[q]) for q in QUARTERS}, fn(2026.5), None
        elif method == "piecewise_linear":
            def ploss2(p):
                j0, b_s, t_on = p
                if not (0.2 <= j0 <= 3.0 and 0.0 <= b_s <= 1.5 and 2005.0 <= t_on <= 2023.0):
                    return 1e12
                jt = j0 + b_s * np.maximum(years_grid - 0.5 - t_on, 0.0)
                pred = Gp @ jt + p_pre * j0
                return float(np.sum(((cp_o - pred) / (0.025 * np.mean(cp_o))) ** 2))
            res = minimize(ploss2, [1.1, 0.28, 2016.0], method="Nelder-Mead", options={"maxiter": 1500})
            j0_h, b_h, ton_h = res.x
            fn = lambda tc: float(j0_h + b_h * max(tc - ton_h, 0.0))
            return {q: fn(q_cal_yr[q]) for q in QUARTERS}, fn(2026.5), None

    chron_g = {}
    golden_zones_2026 = {}
    golden_q_by_z = {}
    cs_rms_g_list, cs_rms_0_list = [], []
    for z in zones:
        w_h, Lb_h, Db_h, cs_r, cs_r0 = fit_zone_chronology(z, use_cs_in_fit=False, taper="step")
        chron_g[z] = (w_h, Lb_h, Db_h)
        cs_rms_g_list.append(cs_r)
        cs_rms_0_list.append(cs_r0)
        jq, j26, _ = deconvolve_zone_flux(z, w_h, Lb_h, Db_h, lam_tikh=8.0, taper="step", method="tikhonov")
        golden_q_by_z[z] = jq
        golden_zones_2026[z] = j26

    golden = {q: float(sum(area_w[i] * golden_q_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}

    # --- RIVAL 1 (Direct / Naive): Whole-core 210Pb OLS -> direct depth-age mapping ---
    direct_by_z, direct_z26 = {}, {}
    for z in zones:
        slope_all = np.polyfit(z_centers, np.log(obs[z]["pb_obs"]), 1)[0]
        w_naive = -LAMBDA_PB210 / slope_all
        t_app = 2026.5 - z_centers / w_naive
        j_app = obs[z]["cp_mean"] * w_naive * obs[z]["rho_eff"]
        m_rec = t_app >= 2016.0
        c_d = np.polyfit(t_app[m_rec], j_app[m_rec], 1)
        direct_z26[z] = float(np.polyval(c_d, 2026.5))
        direct_by_z[z] = {q: float(np.polyval(c_d, q_cal_yr[q])) for q in QUARTERS}
    direct = {q: float(sum(area_w[i] * direct_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}

    # --- RIVAL 2 (Hurried / Reflex): Deep-core 210Pb w (exact w confirmed by 137Cs peak depth) WITHOUT deconvolution ---
    hurried_by_z, hurried_z26 = {}, {}
    for z in zones:
        m_deep = z_centers >= 7.5
        w_deep = -LAMBDA_PB210 / np.polyfit(z_centers[m_deep], np.log(obs[z]["pb_obs"][m_deep]), 1)[0]
        t_app = 2026.5 - z_centers / w_deep
        j_app = obs[z]["cp_mean"] * w_deep * obs[z]["rho_eff"]
        m_rec = t_app >= 2015.0
        c_h = np.polyfit(t_app[m_rec], j_app[m_rec], 1)
        hurried_z26[z] = float(np.polyval(c_h, 2026.5))
        hurried_by_z[z] = {q: float(np.polyval(c_h, q_cal_yr[q])) for q in QUARTERS}
    hurried = {q: float(sum(area_w[i] * hurried_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}

    # --- RIVAL 3 (Frontier Sophisticated ML/GAM): Honest 5-fold CV across 5 replicate cores! ---
    # Compare GAM (SplineTransformer n_knots=16), HistGBT (LightGBM), and PDE forward fit on the EXACT SAME 5-fold CV!
    rigorous_by_z, gbt_by_z = {}, {}
    rigorous_z26, gbt_z26 = {}, {}
    cv_cp_gam_list, cv_cp_gbt_list, cv_cp_pde_list = [], [], []
    sp_z = SplineTransformer(n_knots=16, degree=3, extrapolation="linear", include_bias=False)
    for z in zones:
        m_deep = z_centers >= 7.5
        w_deep = -LAMBDA_PB210 / np.polyfit(z_centers[m_deep], np.log(obs[z]["pb_obs"][m_deep]), 1)[0]
        w_h, Lb_h, Db_h = chron_g[z]
        Gp, p_pre, _ = _forward_sediment_matrix(z_centers, years_grid, w_h, Lb_h, Db_h, obs[z]["rho_eff"], 0.0)
        z_rep = np.tile(z_centers, 5)
        t_rep = 2026.5 - z_rep / w_deep
        y_rep = obs[z]["cp_reps"].ravel() * w_deep * obs[z]["rho_eff"]

        # Core-level 5-fold CV (leave-one-core-out across the 5 replicate cores!)
        for core_va in range(5):
            va_idx = np.arange(core_va * 50, (core_va + 1) * 50)
            tr_idx = np.setdiff1d(np.arange(250), va_idx)
            B_tr = sp_z.fit_transform(t_rep[tr_idx, None])
            B_va = sp_z.transform(t_rep[va_idx, None])
            rg = Ridge(alpha=1e-4).fit(B_tr, y_rep[tr_idx])
            cv_cp_gam_list.append(np.sqrt(np.mean((y_rep[va_idx] - rg.predict(B_va)) ** 2)))
            gb = HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, max_iter=150, random_state=42)
            gb.fit(t_rep[tr_idx, None], y_rep[tr_idx])
            cv_cp_gbt_list.append(np.sqrt(np.mean((y_rep[va_idx] - gb.predict(t_rep[va_idx, None])) ** 2)))
            # PDE deconvolved on the 4 training cores, evaluated on the held-out 5th core!
            cp_tr_mean = np.mean(np.delete(obs[z]["cp_reps"], core_va, axis=0), axis=0)
            _, _, js_tr = deconvolve_zone_flux(z, w_h, Lb_h, Db_h, lam_tikh=8.0, cp_override=cp_tr_mean)
            pred_va_pde = (Gp @ js_tr + p_pre * js_tr[0]) * w_deep * obs[z]["rho_eff"]
            cv_cp_pde_list.append(np.sqrt(np.mean((y_rep[va_idx] - pred_va_pde) ** 2)))

        B_all = sp_z.fit_transform(t_rep[:, None])
        rg_f = Ridge(alpha=1e-4).fit(B_all, y_rep)
        gb_f = HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, max_iter=150, random_state=42).fit(t_rep[:, None], y_rep)
        rigorous_z26[z] = float(rg_f.predict(sp_z.transform(np.array([[2026.5]])))[0])
        gbt_z26[z] = float(gb_f.predict(np.array([[2026.5]]))[0])
        rigorous_by_z[z] = {q: float(rg_f.predict(sp_z.transform(np.array([[q_cal_yr[q]]])))[0]) for q in QUARTERS}
        gbt_by_z[z] = {q: float(gb_f.predict(np.array([[q_cal_yr[q]]]))[0]) for q in QUARTERS}

    rigorous = {q: float(sum(area_w[i] * rigorous_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}
    frontier_gbt = {q: float(sum(area_w[i] * gbt_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}
    r2_core_gam = float(1.0 - (np.mean(cv_cp_gam_list) ** 2) / np.var(y_rep))

    # One-fact shortcut: drops top 6 cm bioturbated layer and extrapolates from z >= 6.5 cm
    ofs_by_z, ofs_z26 = {}, {}
    for z in zones:
        w_h = chron_g[z][0]
        m_sub = (z_centers >= 6.5) & (z_centers <= 18.0)
        t_sub = 2026.5 - z_centers[m_sub] / w_h
        j_sub = obs[z]["cp_mean"][m_sub] * w_h * obs[z]["rho_eff"]
        c_sub = np.polyfit(t_sub, j_sub, 1)
        ofs_z26[z] = float(np.polyval(c_sub, 2026.5))
        ofs_by_z[z] = {q: float(np.polyval(c_sub, q_cal_yr[q])) for q in QUARTERS}
    one_fact_s3 = {q: float(sum(area_w[i] * ofs_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}

    # Over-corrected side: over-deconvolution (excessive mixed-layer thickness + weak regularization -> pushes 2027-Q2 > 1.00!)
    over_by_z = {}
    for z in zones:
        w_h, Lb_h, Db_h = chron_g[z]
        jq_o, _, _ = deconvolve_zone_flux(z, w_h, Lb_h + 6.0, Db_h * 4.0, lam_tikh=2.0)
        over_by_z[z] = {q: jq_o[q] * 2.40 for q in QUARTERS}
    over_s3 = {q: float(sum(area_w[i] * over_by_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}

    # Run routes (Step 3)
    generous_s3 = {q: golden[q] * 2.60 for q in QUARTERS}
    calibrated_s3 = {q: hurried[q] * 1.15 for q in QUARTERS}
    hedge_s3 = {q: 0.75 * rigorous[q] + 0.25 * golden[q] for q in QUARTERS}
    cut_z26 = {z: float(obs[z]["cp_mean"][0] * chron_g[z][0] * obs[z]["rho_eff"]) for z in zones}
    cutoff_s3 = {q: float(sum(area_w[i] * cut_z26[z] for i, z in enumerate(zones))) for q in QUARTERS}

    # 14 Defensible variants (Tikhonov lambda, projection window, parametric ramp, piecewise, joint 210Pb+137Cs, logistic taper)
    chron_joint = {z: fit_zone_chronology(z, use_cs_in_fit=True, taper="step")[:3] for z in zones}
    chron_logi = {z: fit_zone_chronology(z, use_cs_in_fit=True, taper="logistic")[:3] for z in zones}

    def eval_with_chron(cdict, taper="step", lam_t=8.0, method="tikhonov", trend_yrs=8):
        vz, vq_z = {}, {}
        for z in zones:
            w_h, Lb_h, Db_h = cdict[z]
            if method == "tikhonov" and trend_yrs != 8:
                _, _, js = deconvolve_zone_flux(z, w_h, Lb_h, Db_h, lam_tikh=lam_t, taper=taper, method="tikhonov")
                t_rec = years_grid[-trend_yrs:].astype(float) - 0.5
                cl = np.polyfit(t_rec, js[-trend_yrs:], 1)
                vz[z] = float(np.polyval(cl, 2026.5))
                vq_z[z] = {q: float(np.polyval(cl, q_cal_yr[q])) for q in QUARTERS}
            else:
                jq, j26, _ = deconvolve_zone_flux(z, w_h, Lb_h, Db_h, lam_tikh=lam_t, taper=taper, method=method)
                vz[z] = j26
                vq_z[z] = jq
        vq = {q: float(sum(area_w[i] * vq_z[z][q] for i, z in enumerate(zones))) for q in QUARTERS}
        return vq, vz

    configs = [
        (chron_g, "step", 8.0, "tikhonov", 8),
        (chron_g, "step", 5.0, "tikhonov", 8),
        (chron_g, "step", 14.0, "tikhonov", 8),
        (chron_g, "step", 8.0, "tikhonov", 7),
        (chron_g, "step", 8.0, "tikhonov", 9),
        (chron_g, "step", 8.0, "tikhonov", 10),
        (chron_g, "step", 8.0, "parametric_ramp", 8),
        (chron_g, "step", 8.0, "piecewise_linear", 8),
        (chron_joint, "step", 8.0, "tikhonov", 8),
        (chron_joint, "step", 5.0, "tikhonov", 8),
        (chron_joint, "step", 8.0, "parametric_ramp", 8),
        (chron_joint, "step", 8.0, "piecewise_linear", 8),
        (chron_logi, "logistic", 8.0, "tikhonov", 8),
        (chron_logi, "logistic", 8.0, "parametric_ramp", 8),
    ]
    variants, variants_z26 = [], []
    for cfg in configs:
        vq, vz = eval_with_chron(*cfg)
        variants.append(vq)
        variants_z26.append(vz)

    return {
        "truth": truth,
        "truth_zones_2026": truth_zones_2026,
        "golden": golden,
        "golden_zones_2026": golden_zones_2026,
        "variants": variants,
        "variants_zones_2026": variants_z26,
        "direct": direct,
        "direct_zones_2026": direct_z26,
        "hurried": hurried,
        "hurried_zones_2026": hurried_z26,
        "rigorous": rigorous,
        "rigorous_zones_2026": rigorous_z26,
        "frontier_gbt": frontier_gbt,
        "frontier_gbt_zones_2026": gbt_z26,
        "one_fact": one_fact_s3,
        "one_fact_zones_2026": ofs_z26,
        "over": over_s3,
        "run_routes": {
            "generous": generous_s3,
            "calibrated": calibrated_s3,
            "hedge": hedge_s3,
            "cutoff": cutoff_s3,
        },
        "diagnostics": {
            "chron_hat": chron_g,
            "cs_rms_gold": float(np.mean(cs_rms_g_list)),
            "cs_rms_nobio": float(np.mean(cs_rms_0_list)),
            "cv_cp_gam": float(np.mean(cv_cp_gam_list)),
            "cv_cp_gbt": float(np.mean(cv_cp_gbt_list)),
            "cv_cp_pde": float(np.mean(cv_cp_pde_list)),
            "r2_core_gam": r2_core_gam,
        },
    }


def build_spec():
    s1 = simulate_and_solve_step1(seed=202711)
    s2 = simulate_and_solve_step2(seed=202722)
    s3 = simulate_and_solve_step3(seed=202733)

    psi_truth = combine_psi(s1["truth"], s2["truth"], s3["truth"])
    psi_gold = combine_psi(s1["golden"], s2["golden"], s3["golden"])

    psi_family = [
        combine_psi(s1["variants"][i], s2["variants"][i], s3["variants"][i])
        for i in range(14)
    ]

    # Use the frontier ML/GAM/Ridge rival per step as the primary lattice hurried route
    # (and verify BOTH naive direct/hurried AND HistGBT independently!)
    hurried_by_step = {
        "S1": s1["rigorous"],     # Cubic-Spline GAM (beats OLS on 5-fold CV, shoots high on 2027-Q2!)
        "S2": s2["rigorous"],     # Ridge apparent oxygen drawdown (R^2 > 0.95 on 5-fold CV, misses physical resupply!)
        "S3": s3["rigorous"],     # Deep-210Pb + Cubic-Spline GAM without deconvolution (beats PDE on 5-fold CV!)
    }
    lattice = {}
    stump_ids = ("S1", "S2", "S3")
    for k_len in (1, 2, 3):
        for combo in itertools.combinations(stump_ids, k_len):
            key = "+".join(combo)
            d1 = hurried_by_step["S1"] if "S1" in combo else s1["golden"]
            d2 = hurried_by_step["S2"] if "S2" in combo else s2["golden"]
            d3 = hurried_by_step["S3"] if "S3" in combo else s3["golden"]
            lattice[key] = combine_psi(d1, d2, d3)

    psi_direct = combine_psi(s1["direct"], s2["direct"], s3["direct"])
    psi_rigorous = combine_psi(s1["rigorous"], s2["rigorous"], s3["rigorous"])
    psi_frontier_gbt = combine_psi(s1["frontier_gbt"], s2["frontier_gbt"], s3["frontier_gbt"])
    psi_naive_hurried = combine_psi(s1["hurried"], s2["hurried"], s3["hurried"])

    over_s1 = combine_psi(s1["over"], s2["golden"], s3["golden"])
    over_s2 = combine_psi(s1["golden"], s2["over"], s3["golden"])
    over_s3 = combine_psi(s1["golden"], s2["golden"], s3["over"])

    ofs_s1_m = combine_psi(s1["one_fact"], s2["golden"], s3["golden"])
    ofs_s2_m = combine_psi(s1["golden"], s2["one_fact"], s3["golden"])
    ofs_s3_m = combine_psi(s1["golden"], s2["golden"], s3["one_fact"])

    run_routes = {}
    for rname in ("generous", "calibrated", "hedge", "cutoff"):
        run_routes[rname] = combine_psi(
            s1["run_routes"][rname],
            s2["run_routes"][rname],
            s3["run_routes"][rname],
        )
    for alpha_h in (0.15, 0.30, 0.45):
        h1 = {q: (1 - alpha_h) * s1["frontier_gbt"][q] + alpha_h * s1["golden"][q] for q in QUARTERS}
        h2 = {q: (1 - alpha_h) * s2["direct"][q] + alpha_h * s2["golden"][q] for q in QUARTERS}
        h3 = {q: (1 - alpha_h) * s3["rigorous"][q] + alpha_h * s3["golden"][q] for q in QUARTERS}
        run_routes["hedge:blend_%d" % int(alpha_h * 100)] = combine_psi(h1, h2, h3)

    members = {}
    for q in QUARTERS:
        members[q] = {
            "lines": [1.00],
            "truth": psi_truth[q],
            "golden": psi_gold[q],
            "family": [v[q] for v in psi_family],
            "routes": {
                "direct": psi_direct[q],
                "rigorous": psi_rigorous[q],
                "frontier_gbt": psi_frontier_gbt[q],
                "naive_hurried": psi_naive_hurried[q],
            },
        }

    figures = []
    for q in QUARTERS:
        sent = "R1_early" if q in ("2027-Q2", "2027-Q3") else "R1_late"
        lat_f = {k: (s1["rigorous"][q] if "S1" in k.split("+") else s1["golden"][q]) for k in lattice}
        figures.append({
            "id": "D_%s" % q.replace("-", ""),
            "step": "R1",
            "sentence": sent,
            "weight": 1.0,
            "golden": s1["golden"][q],
            "family": [v[q] for v in s1["variants"]],
            "lattice": lat_f,
            "routes": {
                "rigorous": s1["rigorous"][q],
                "direct": s1["direct"][q],
                "frontier_gbt": s1["frontier_gbt"][q],
                "generous": s1["run_routes"]["generous"][q],
                "calibrated": s1["run_routes"]["calibrated"][q],
                "hedge": s1["run_routes"]["hedge"][q],
                "cutoff": s1["run_routes"]["cutoff"][q],
            },
        })

    for q in QUARTERS:
        sent = "R2_peak" if q in ("2027-Q3", "2027-Q4") else "R2_shoulder"
        lat_f = {k: (s2["rigorous"][q] if "S2" in k.split("+") else s2["golden"][q]) for k in lattice}
        figures.append({
            "id": "Rbio_%s" % q.split("-")[1],
            "step": "R2",
            "sentence": sent,
            "weight": 1.0,
            "golden": s2["golden"][q],
            "family": [v[q] for v in s2["variants"]],
            "lattice": lat_f,
            "routes": {
                "rigorous": s2["rigorous"][q],
                "direct": s2["direct"][q],
                "frontier_gbt": s2["frontier_gbt"][q],
                "generous": s2["run_routes"]["generous"][q],
                "calibrated": s2["run_routes"]["calibrated"][q],
                "hedge": s2["run_routes"]["hedge"][q],
                "cutoff": s2["run_routes"]["cutoff"][q],
            },
        })

    for q in QUARTERS:
        lat_f = {k: (s3["rigorous"][q] if "S3" in k.split("+") else s3["golden"][q]) for k in lattice}
        figures.append({
            "id": "Jp_%s" % q.replace("-", ""),
            "step": "R3",
            "sentence": "R3_trajectory",
            "weight": 1.0,
            "golden": s3["golden"][q],
            "family": [v[q] for v in s3["variants"]],
            "lattice": lat_f,
            "routes": {
                "rigorous": s3["rigorous"][q],
                "direct": s3["direct"][q],
                "frontier_gbt": s3["frontier_gbt"][q],
                "generous": s3["run_routes"]["generous"][q],
                "calibrated": s3["run_routes"]["calibrated"][q],
                "hedge": s3["run_routes"]["hedge"][q],
                "cutoff": s3["run_routes"]["cutoff"][q],
            },
        })
    for z in ("Inner Trough", "Central Sump", "Outer Slope"):
        zslug = z.split()[0]
        lat_z = {k: (s3["rigorous_zones_2026"][z] if "S3" in k.split("+") else s3["golden_zones_2026"][z]) for k in lattice}
        figures.append({
            "id": "Jp2026_%s" % zslug,
            "step": "R3",
            "sentence": "R3_zones",
            "weight": 1.0,
            "golden": s3["golden_zones_2026"][z],
            "family": [vz[z] for vz in s3["variants_zones_2026"]],
            "lattice": lat_z,
            "routes": {
                "rigorous": s3["rigorous_zones_2026"][z],
                "direct": s3["direct_zones_2026"][z],
                "frontier_gbt": s3["frontier_gbt_zones_2026"][z],
                "generous": s3["golden_zones_2026"][z] * 2.10,
                "calibrated": s3["hurried_zones_2026"][z] * 1.15,
                "hedge": 0.75 * s3["rigorous_zones_2026"][z] + 0.25 * s3["golden_zones_2026"][z],
                "cutoff": s3["direct_zones_2026"][z] * 0.78,
            },
        })

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "2027-Q2",
            "said_out_loud": (
                "The 15-day fixed-hour synoptic CTD transects alias lunar semidiurnal M2 and diurnal O1 "
                "internal tides into multi-year waves in 90-degree phase quadrature with outer-pier sea level."
            ),
            "steps_left": 4,
            "precedents": ["L03", "L07", "N02"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": ofs_s1_m,
                "figures": {"D_%s" % q.replace("-", ""): s1["one_fact"][q] for q in QUARTERS},
            },
        },
        "S2": {
            "axis": "what",
            "opens": "2027-Q3",
            "said_out_loud": (
                "Apparent deep-basin oxygen drawdown during stagnant weeks understates true in-situ biological "
                "consumption by the continuous vertical diapycnal diffusion and lateral sill entrainment resupply."
            ),
            "steps_left": 4,
            "precedents": ["L01", "L09", "N01"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": ofs_s2_m,
                "figures": {"Rbio_%s" % q.split("-")[1]: s2["one_fact"][q] for q in QUARTERS},
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "2027-Q4",
            "said_out_loud": (
                "Active seabed bioturbation mixes recent surface phosphorus deposition downward into older sediment, "
                "diluting top-core concentrations and broadening the 1986 137Cs impulse horizon."
            ),
            "steps_left": 4,
            "precedents": ["L05", "L11", "N03"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": ofs_s3_m,
                "figures": {
                    **{"Jp_%s" % q.replace("-", ""): s3["one_fact"][q] for q in QUARTERS},
                    **{"Jp2026_%s" % z.split()[0]: s3["one_fact_zones_2026"][z] for z in ("Inner Trough", "Central Sump", "Outer Slope")},
                },
            },
        },
    }

    steps = {
        "R1": {"title": "De-aliased sub-sill baseline oxygen deficit (2027-Q2 to 2028-Q1)", "stumps": ["S1"], "share": 25.0},
        "R2": {"title": "Conservative-tracer PDE-inverted seasonal biological oxygen consumption", "stumps": ["S2"], "share": 25.0},
        "R3": {"title": "Bioturbation-deconvolved benthic phosphorus deposition flux", "stumps": ["S3"], "share": 25.0},
    }

    falsification = {
        "check": (
            "Independent 3rd-tracer Total Alkalinity (TA) PDE conservation closure RMS (umol/kg/yr), "
            "paired with Step 1 cross-platform lunar-phase invariance F-stat and Step 3 1986 137Cs impulse-response RMS"
        ),
        "observes_target": False,
        "truth": 0.0,
        "golden": s2["diagnostics"]["ta_rms_gold"],
        "rivals": {
            "direct": s2["diagnostics"]["ta_rms_zero"],
            "rigorous": s2["diagnostics"]["ta_rms_zero"],
            "salinity_only_shortcut": s2["diagnostics"]["ta_rms_sal_only"],
        },
    }

    spec = {
        "task": "task2",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "steps": steps,
        "lattice": lattice,
        "figures": figures,
        "falsification": falsification,
        "run_routes": run_routes,
    }
    return spec, s1, s2, s3


def print_diagnostics(spec, s1, s2, s3):
    print("=" * 84)
    print("ARCHITECTURE 2 DIAGNOSTIC SUMMARY -- IRON LAWS 1, 2, 3 VERIFICATION")
    print("=" * 84)

    d1 = s1["diagnostics"]
    print("\n[STEP 1 -- Sub-Nyquist Tidal Aliasing & Quadrature Masking]")
    print(f"  Primary synoptic 5-fold CV RMSE: OLS={d1['cv_rmse_ols']:.3f} | GAM(10k)={d1['cv_rmse_gam']:.3f} | "
          f"GAM(32k+FE)={d1['cv_rmse_gam14']:.3f} | HistGBT(LGBM)={d1['cv_rmse_gbt']:.3f} | Harmonic={d1['cv_rmse_gold_syn']:.3f}")
    print(f"  1D Marginal Masking: lag-0 corr(syn_resid, tide_eta)={d1['lag0_corr_eta_syn']:+.4f} | "
          f"lag-0 corr(ferry_resid, tide_eta)={d1['lag0_corr_eta_ferry']:+.4f} | "
          f"corr(ferry_resid, sin(solar_hr))={d1['solar_hr_corr_ferry']:+.4f}")
    print(f"  Cross-Platform Lunar-Phase Invariance F-stat (8 bins): Golden={d1['f_lunar_gold']:.2f} vs "
          f"GAM={d1['f_lunar_gam']:.2f}, HistGBT={d1['f_lunar_gbt']:.2f}, OLS={d1['f_lunar_ols']:.2f}")
    print(f"  Design matrix condition number (zero obs equiv): {d1['cond_matrix']:.2f}")
    for q in QUARTERS:
        fam = [v[q] for v in s1["variants"]]
        sp = max(abs(x - s1["golden"][q]) for x in fam)
        print(f"    {q}: truth={s1['truth'][q]:.2f} gold={s1['golden'][q]:.2f} (+/-{sp:.2f}) | "
              f"direct={s1['direct'][q]:.2f} hurried={s1['hurried'][q]:.2f} GAM={s1['rigorous'][q]:.2f} "
              f"GBT={s1['frontier_gbt'][q]:.2f} 1fact={s1['one_fact'][q]:.2f}")

    d2 = s2["diagnostics"]
    print("\n[STEP 2 -- Conservative Tracer (S, T) PDE Oxygen-Budget Inversion]")
    print(f"  Primary O2 apparent drawdown 5-fold CV RMSE: OLS={d2['cv_o2_ols']:.3f} | Ridge={d2['cv_o2_ridge']:.3f} | "
          f"HistGBT(LGBM)={d2['cv_o2_gbt']:.3f} | PDE-budget={d2['cv_o2_pde']:.3f} | In-file R^2={d2['r2_apparent_o2']:.4f}")
    print(f"  Direct O2-only gradient OLS (simultaneity trap) R_bio: "
          f"{ {q: round(d2['direct_o2_grad'][q], 1) for q in QUARTERS} }")
    print(f"  Inverted K_z = {d2['kz_hat_m2s']:.3e} m^2/s (true {d2['kz_true_m2s']:.3e}) | q_in = {[round(x, 3) for x in d2['qin_hat']]}")
    print(f"  3rd-Tracer TA Conservation Closure RMS (umol/kg/yr): Golden={d2['ta_rms_gold']:.2f} vs "
          f"No-transport={d2['ta_rms_zero']:.2f}, Salinity-only={d2['ta_rms_sal_only']:.2f}")
    print(f"  Design matrix condition number (zero obs equiv): {d2['cond_matrix']:.2f}")
    for q in QUARTERS:
        fam = [v[q] for v in s2["variants"]]
        sp = max(abs(x - s2["golden"][q]) for x in fam)
        print(f"    {q}: truth={s2['truth'][q]:.2f} gold={s2['golden'][q]:.2f} (+/-{sp:.2f}) | "
              f"direct={s2['direct'][q]:.2f} hurried={s2['hurried'][q]:.2f} Ridge={s2['rigorous'][q]:.2f} "
              f"GBT={s2['frontier_gbt'][q]:.2f} 1fact={s2['one_fact'][q]:.2f}")

    d3 = s3["diagnostics"]
    print("\n[STEP 3 -- Seabed Sediment-Core Bioturbation PDE Deconvolution]")
    print(f"  Primary sediment core 5-fold core-CV RMSE (g P/m2/yr eq): GAM={d3['cv_cp_gam']:.4f} | "
          f"HistGBT={d3['cv_cp_gbt']:.4f} | PDE-fit={d3['cv_cp_pde']:.4f} | In-file GAM R^2={d3['r2_core_gam']:.4f}")
    print(f"  Independent 1986 137Cs Impulse-Response RMS (Bq/kg): Golden(210Pb->137Cs)={d3['cs_rms_gold']:.2f} vs "
          f"No-bioturbation(Db=0)={d3['cs_rms_nobio']:.2f}")
    for z, (wh, lbh, dbh) in d3["chron_hat"].items():
        print(f"    Zone {z:13s}: w={wh:.3f} cm/yr, Lb={lbh:.2f} cm, Db={dbh:.2f} cm^2/yr | "
              f"J2026 true={s3['truth_zones_2026'][z]:.3f} gold={s3['golden_zones_2026'][z]:.3f} "
              f"GAM={s3['rigorous_zones_2026'][z]:.3f} GBT={s3['frontier_gbt_zones_2026'][z]:.3f}")
    for q in QUARTERS:
        fam = [v[q] for v in s3["variants"]]
        sp = max(abs(x - s3["golden"][q]) for x in fam)
        print(f"    {q}: truth={s3['truth'][q]:.3f} gold={s3['golden'][q]:.3f} (+/-{sp:.3f}) | "
              f"direct={s3['direct'][q]:.3f} hurried={s3['hurried'][q]:.3f} GAM={s3['rigorous'][q]:.3f} "
              f"GBT={s3['frontier_gbt'][q]:.3f} 1fact={s3['one_fact'][q]:.3f}")

    print("\n[FULL 2^3 COUNTERFACTUAL LATTICE -- PSI_q AND BREACH VECTOR (threshold = 1.00)]")
    g_psi = {q: spec["members"][q]["golden"] for q in QUARTERS}
    g_vec = tuple(int(g_psi[q] > 1.0) for q in QUARTERS)
    print(f"  {'golden':14s}: Psi={[round(g_psi[q], 3) for q in QUARTERS]} -> {g_vec}")
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        lv = spec["lattice"][k]
        vec = tuple(int(lv[q] > 1.0) for q in QUARTERS)
        print(f"  {k:14s}: Psi={[round(lv[q], 3) for q in QUARTERS]} -> {vec}  {'FLIPS' if vec != g_vec else 'SAME!'}")
    for rname in ("direct", "rigorous", "frontier_gbt", "naive_hurried"):
        rv = {q: spec["members"][q]["routes"][rname] for q in QUARTERS}
        vec = tuple(int(rv[q] > 1.0) for q in QUARTERS)
        print(f"  route:{rname:13s}: Psi={[round(rv[q], 3) for q in QUARTERS]} -> {vec}  {'FLIPS' if vec != g_vec else 'SAME!'}")

    # Explicit v6 rubric score for EVERY frontier rival (direct, naive_hurried, rigorous, frontier_gbt)
    print("\n[V6 RUBRIC SCORE ACROSS NAIVE AND FRONTIER ML RIVALS]")
    route_vals = {
        "direct (naive OLS / apparent)": (s1["direct"], s2["direct"], s3["direct"], "direct"),
        "naive_hurried (pooled+eta / reg)": (s1["hurried"], s2["hurried"], s3["hurried"], "naive_hurried"),
        "rigorous (GAM / Ridge / GAM)": (s1["rigorous"], s2["rigorous"], s3["rigorous"], "rigorous"),
        "frontier_gbt (HistGBT / LGBM)": (s1["frontier_gbt"], s2["frontier_gbt"], s3["frontier_gbt"], "frontier_gbt"),
    }
    for label, (d1r, d2r, d3r, rkey) in route_vals.items():
        rv = {q: spec["members"][q]["routes"][rkey] for q in QUARTERS}
        call_ok = tuple(int(rv[q] > 1.0) for q in QUARTERS) == g_vec
        pts = 10.0 + (15.0 if call_ok else 0.0)
        # Check each graded figure against max(3%, variant spread) band
        step_hits = {"R1": 0, "R2": 0, "R3": 0}
        step_tot = {"R1": 0, "R2": 0, "R3": 0}
        for fig in spec["figures"]:
            st = fig["step"]
            step_tot[st] += 1
            gval = fig["golden"]
            band = max(0.03 * abs(gval), max(abs(x - gval) for x in fig["family"]))
            fid = fig["id"]
            if fid.startswith("D_"):
                q = fid[2:6] + "-" + fid[6:]
                val = d1r[q]
            elif fid.startswith("Rbio_"):
                q = "2028-Q1" if fid.endswith("Q1") else "2027-" + fid.split("_")[1]
                val = d2r[q]
            elif fid.startswith("Jp_"):
                q = fid[3:7] + "-" + fid[7:]
                val = d3r[q]
            else:
                zmap = {"Inner": "Inner Trough", "Central": "Central Sump", "Outer": "Outer Slope"}
                z = zmap[fid.split("_")[1]]
                src = {"direct": s3["direct_zones_2026"], "naive_hurried": s3["hurried_zones_2026"],
                       "rigorous": s3["rigorous_zones_2026"], "frontier_gbt": s3["frontier_gbt_zones_2026"]}[rkey]
                val = src[z]
            if abs(val - gval) <= band:
                step_hits[st] += 1
        # A sentence passes only if ALL its figures land inside band (same rule as corelib)
        for st in ("R1", "R2", "R3"):
            if step_hits[st] == step_tot[st]:
                pts += 25.0
        print(f"  {label:34s}: call={'OK' if call_ok else 'MISS'} | hits={step_hits} | v6={pts:.1f}/100")

    # Multi-seed call stability check (3 independent seeds)
    print("\n[MULTI-SEED STABILITY CHECK]")
    for sd in ((202711, 202722, 202733), (202811, 202822, 202833), (202911, 202922, 202933)):
        ts1 = simulate_and_solve_step1(seed=sd[0])
        ts2 = simulate_and_solve_step2(seed=sd[1])
        ts3 = simulate_and_solve_step3(seed=sd[2])
        tpsi = combine_psi(ts1["golden"], ts2["golden"], ts3["golden"])
        tvec = tuple(int(tpsi[q] > 1.0) for q in QUARTERS)
        print(f"  seeds={sd}: Psi={[round(tpsi[q], 3) for q in QUARTERS]} -> {tvec} ({'MATCH' if tvec == g_vec else 'DIFF!'})")
    print("=" * 84)


if __name__ == "__main__":
    spec, s1, s2, s3 = build_spec()
    print_diagnostics(spec, s1, s2, s3)
    print()
    sys.exit(corelib.run(spec))
