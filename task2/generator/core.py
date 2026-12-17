#!/usr/bin/env python3
"""task2/generator/core.py -- Architecture 4 Level 5 core proof.

Swiss Alpine Hydropower Dam-Safety Anomaly Allocation (Valais & Graubuenden, Switzerland):
Select the exact Top-2 priority embankment dams under a hard 2-crew 2027 summer-melt stabilization cap
across 5 named dams (Turtmannalp, Gomsgrat, Aversjoch, Dischmawand, Binnental) via the non-additive
multiplicative Coupled Instability Index:

    Lambda_i = (Q_{s,2027,i} / 160.0)^0.35 * (Q_{L,2027,i} / 140.0)^0.35 * (rho_{2,i} / 1500.0)^0.30

Three genuinely independent, ALL-HARD (25/25/25 + 15 REC + 10 IF = 100) physical-environmental
inverse problems on completely disjoint measurement systems, each exhibiting a Dual-Confirmation
Noise-Floor Illusion (chi2_red ~ 1.0 on primary data AND misleading 1st-order companion checks).
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import least_squares
from scipy.special import j0, j1, jn_zeros

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.join(HERE, "..", "..", ".agents", "skills", "stumping")
sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

DAMS = ["Turtmannalp", "Gomsgrat", "Aversjoch", "Dischmawand", "Binnental"]

# Statutory reference scales & exponents for the Coupled Instability Index Lambda_i
REF_QS = 160.0      # kt/yr
REF_QL = 140.0      # L/s
REF_RHO2 = 1500.0   # Ohm.m
W_QS, W_QL, W_RHO2 = 0.35, 0.35, 0.30

# Physical constants (exact SI)
G_ACC = 9.80665
KAPPA = 0.41
MU0 = 4.0 * np.pi * 1e-7
RHO_W = 1000.0
RHO_S = 2650.0      # quartz grain density kg/m^3
SUB_SPEC = (RHO_S - RHO_W) / RHO_W  # 1.65

# =============================================================================
# STEP 1 PHYSICS: MULTI-CLASS ROUSE-EINSTEIN TURBULENT SEDIMENT FLUX
# =============================================================================
D_UM = np.array([12.0, 24.0, 42.0, 75.0, 130.0, 210.0, 320.0, 460.0, 620.0, 820.0])
D_M = D_UM * 1e-6
Z_REF_FRAC = 0.68   # fixed intake sensor elevation z_ref / H
Z_A_FRAC = 0.02     # statutory suspended-load bedload reference elevation z_a / H


def water_kinematic_viscosity(temp_c):
    return 1.787e-6 / (1.0 + 0.03368 * temp_c + 0.000221 * (temp_c ** 2))


def settling_velocity(d_m, temp_c, law="ferguson_church"):
    nu = water_kinematic_viscosity(temp_c)
    if law == "ferguson_church":
        return (SUB_SPEC * G_ACC * d_m**2) / (18.0 * nu + np.sqrt(0.75 * 1.0 * SUB_SPEC * G_ACC * d_m**3))
    if law == "soulsby":
        d_star = d_m * ((G_ACC * SUB_SPEC) / (nu**2)) ** (1.0 / 3.0)
        return (nu / d_m) * (np.sqrt(10.36**2 + 1.049 * (d_star**3)) - 10.36)
    if law == "cheng":
        d_star = d_m * ((G_ACC * SUB_SPEC) / (nu**2)) ** (1.0 / 3.0)
        return (nu / d_m) * ((np.sqrt(25.0 + 1.2 * (d_star**2)) - 5.0) ** 1.5)
    if law == "dietrich":
        # Dietrich (1982) Water Resources Research natural quartz grains (CSF=0.7, Powers roundness P=3.5)
        csf, powers_p = 0.7, 3.5
        d_star3 = (SUB_SPEC * G_ACC * (d_m ** 3)) / (nu ** 2)
        lD = np.log10(d_star3)
        R1 = -3.76715 + 1.92944 * lD - 0.09815 * (lD ** 2) - 0.00575 * (lD ** 3) + 0.00056 * (lD ** 4)
        R2 = (np.log10(1.0 - (1.0 - csf) / 0.85)
              - ((1.0 - csf) ** 2.3) * np.tanh(lD - 4.6)
              + 0.3 * (0.5 - csf) * ((1.0 - csf) ** 2) * (lD - 4.6))
        R3 = (0.65 - (csf / 2.83) * np.tanh(lD - 4.6)) ** (1.0 + (3.5 - powers_p) / 2.5)
        w_star = R3 * (10.0 ** (R1 + R2))
        return (w_star * SUB_SPEC * G_ACC * nu) ** (1.0 / 3.0)
    raise ValueError(law)


def rouse_flux_multiplier(p_ref, u_star, H, z0, temp_c, beta_s, law="ferguson_church", n_quad=240, quad_mode="geom"):
    """Exact depth-integrated suspended-load flux multiplier relative to U_bar * (H - z_a) * C(z_ref)."""
    ws = settling_velocity(D_M, temp_c, law=law)
    zr = ws / (beta_s * KAPPA * u_star)
    z_a = Z_A_FRAC * H
    z_ref = Z_REF_FRAC * H
    if quad_mode == "geom":
        z = np.geomspace(z_a, H * 0.9995, n_quad)
        u_z = (u_star / KAPPA) * np.log(z / z0)
        u_bar = np.trapezoid(u_z, z) / (H - z_a)
        fac = ((H - z[:, None]) / z[:, None]) * (z_ref / (H - z_ref))
        c_rel = np.sum(p_ref[None, :] * (fac ** zr[None, :]), axis=1)
        return float(np.trapezoid(u_z * c_rel, z) / (u_bar * (H - z_a)))
    elif quad_mode == "gauss":
        xs, ws_q = np.polynomial.legendre.leggauss(64)
        lu_a, lu_b = np.log(z_a), np.log(H * 0.9995)
        lu = 0.5 * (lu_b - lu_a) * xs + 0.5 * (lu_b + lu_a)
        w_lu = 0.5 * (lu_b - lu_a) * ws_q
        z = np.exp(lu)
        u_z = (u_star / KAPPA) * np.log(z / z0)
        u_bar = np.sum(w_lu * z * u_z) / (H - z_a)
        fac = ((H - z[:, None]) / z[:, None]) * (z_ref / (H - z_ref))
        c_rel = np.sum(p_ref[None, :] * (fac ** zr[None, :]), axis=1)
        return float(np.sum(w_lu * z * u_z * c_rel) / (u_bar * (H - z_a)))
    raise ValueError(quad_mode)


def rouse_single_zr_multiplier(zr_scalar, u_star, H, z0):
    z_a = Z_A_FRAC * H
    z_ref = Z_REF_FRAC * H
    z = np.geomspace(z_a, H * 0.9995, 240)
    u_z = (u_star / KAPPA) * np.log(z / z0)
    u_bar = np.trapezoid(u_z, z) / (H - z_a)
    fac = ((H - z) / z) * (z_ref / (H - z_ref))
    return float(np.trapezoid(u_z * (fac ** zr_scalar), z) / (u_bar * (H - z_a)))


# True Step 1 dam-river physical parameters
STEP1_TRUE = {
    "Turtmannalp": {
        "a_rc": 1.02, "b_rc": 1.48, "H_ref": 2.45, "z0": 0.0052, "u_star_ref": 0.098, "beta_s": 1.04,
        "Q_hist_mean": 18.0, "Q_2027_scale": 1.14, "T_w": 6.2,
        "p_ref": np.array([0.218, 0.258, 0.212, 0.125, 0.072, 0.047, 0.034, 0.023, 0.0086, 0.0024]),
    },
    "Gomsgrat": {
        "a_rc": 1.42, "b_rc": 1.45, "H_ref": 2.52, "z0": 0.0055, "u_star_ref": 0.102, "beta_s": 1.05,
        "Q_hist_mean": 17.8, "Q_2027_scale": 1.13, "T_w": 6.4,
        "p_ref": np.array([0.245, 0.280, 0.218, 0.116, 0.060, 0.035, 0.024, 0.015, 0.0052, 0.0018]),
    },
    "Aversjoch": {
        "a_rc": 4.25, "b_rc": 1.44, "H_ref": 2.65, "z0": 0.0048, "u_star_ref": 0.108, "beta_s": 1.05,
        "Q_hist_mean": 19.8, "Q_2027_scale": 1.11, "T_w": 6.8,
        "p_ref": np.array([0.305, 0.305, 0.205, 0.095, 0.048, 0.022, 0.012, 0.0062, 0.0015, 0.0003]),
    },
    "Dischmawand": {
        "a_rc": 1.82, "b_rc": 1.43, "H_ref": 2.40, "z0": 0.0050, "u_star_ref": 0.104, "beta_s": 1.04,
        "Q_hist_mean": 17.5, "Q_2027_scale": 1.11, "T_w": 6.5,
        "p_ref": np.array([0.270, 0.292, 0.215, 0.106, 0.054, 0.030, 0.018, 0.0105, 0.0034, 0.0011]),
    },
    "Binnental": {
        "a_rc": 2.15, "b_rc": 1.44, "H_ref": 2.48, "z0": 0.0053, "u_star_ref": 0.102, "beta_s": 1.05,
        "Q_hist_mean": 18.4, "Q_2027_scale": 1.12, "T_w": 6.3,
        "p_ref": np.array([0.262, 0.286, 0.214, 0.110, 0.056, 0.032, 0.021, 0.0130, 0.0045, 0.0015]),
    },
}
for _p in STEP1_TRUE.values():
    _p["p_ref"] = _p["p_ref"] / _p["p_ref"].sum()


# =============================================================================
# STEP 2 PHYSICS: EXACT 1D HYDRAULIC TRANSIENT TRANSFER MATRIX (TMM)
# =============================================================================
def tmm_impedance(omega_arr, L, a, D, f_darcy, Q0, H_test, gamma_u, xi_L, K_L):
    """Exact 1D frequency-domain hydraulic impedance Z(omega) = -h(L)/q(L) at powerhouse valve."""
    A = np.pi * (D / 2.0) ** 2
    R_st = f_darcy * Q0 / (G_ACC * D * A**2)
    L_h = 1.0 / (G_ACC * A)
    C_h = G_ACC * A / (a**2)
    iw = 1j * omega_arr
    Z_s = iw * L_h + R_st + gamma_u * L_h * np.sqrt(2.0 * iw)
    Y_p = iw * C_h
    mu = np.sqrt(Z_s * Y_p)
    Zc = np.sqrt(Z_s / Y_p)
    x1, x2 = xi_L * L, (1.0 - xi_L) * L
    Q_L_test = K_L * np.sqrt(2.0 * G_ACC * H_test)
    Y_L = Q_L_test / (2.0 * H_test)
    h1 = -Zc * np.sinh(mu * x1)
    q1 = np.cosh(mu * x1)
    q1p = q1 - Y_L * h1
    hL = np.cosh(mu * x2) * h1 - Zc * np.sinh(mu * x2) * q1p
    qL = -(1.0 / Zc) * np.sinh(mu * x2) * h1 + np.cosh(mu * x2) * q1p
    return -hL / qL


def tmm_modal_alphas(L, a, D, f_darcy, Q0, H_test, gamma_u, xi_L, K_L, ns=(1, 3, 5, 7, 9, 11)):
    f1 = a / (4.0 * L)
    out = []
    for n in ns:
        w0 = 2.0 * np.pi * n * f1
        wg = np.linspace(w0 * 0.93, w0 * 1.07, 901)
        Zm = np.abs(tmm_impedance(wg, L, a, D, f_darcy, Q0, H_test, gamma_u, xi_L, K_L))
        pk = np.max(Zm)
        ab = np.where(Zm >= pk / np.sqrt(2.0))[0]
        out.append(float((wg[ab[-1]] - wg[ab[0]]) / 2.0))
    return np.array(out)


def lee2005_modal_alphas(L, a, D, f_darcy, Q0, H_test, gamma_u, xi_L, K_L, ns=(1, 3, 5, 7, 9, 11)):
    A = np.pi * (D / 2.0) ** 2
    f1 = a / (4.0 * L)
    a_st = f_darcy * Q0 / (2.0 * D * A)
    Zc0 = a / (G_ACC * A)
    Q_L_test = K_L * np.sqrt(2.0 * G_ACC * H_test)
    Y_L = Q_L_test / (2.0 * H_test)
    ns_a = np.asarray(ns, dtype=float)
    w_n = 2.0 * np.pi * ns_a * f1
    return a_st + 0.5 * gamma_u * np.sqrt(w_n) + (a / L) * Zc0 * Y_L * (np.sin(0.5 * ns_a * np.pi * xi_L) ** 2)


STEP2_TRUE = {
    "Turtmannalp": {"L": 1520.0, "a": 1125.0, "D": 2.20, "f_d": 0.0165, "Q0": 11.4, "H_test": 146.0, "H_FSL": 182.0,
                    "gamma_u": 0.0145, "xi_L": 0.270, "Q_L_FSL_Ls": 196.0},
    "Gomsgrat":    {"L": 1480.0, "a": 1135.0, "D": 2.15, "f_d": 0.0160, "Q0": 11.0, "H_test": 148.0, "H_FSL": 185.0,
                    "gamma_u": 0.0125, "xi_L": 0.215, "Q_L_FSL_Ls": 248.0},
    "Aversjoch":   {"L": 1560.0, "a": 1105.0, "D": 2.25, "f_d": 0.0180, "Q0": 11.8, "H_test": 142.0, "H_FSL": 176.0,
                    "gamma_u": 0.0365, "xi_L": 0.690, "Q_L_FSL_Ls": 168.0},
    "Dischmawand": {"L": 1450.0, "a": 1095.0, "D": 2.20, "f_d": 0.0195, "Q0": 11.6, "H_test": 144.0, "H_FSL": 178.0,
                    "gamma_u": 0.0560, "xi_L": 0.870, "Q_L_FSL_Ls": 106.0},
    "Binnental":   {"L": 1510.0, "a": 1110.0, "D": 2.22, "f_d": 0.0175, "Q0": 11.2, "H_test": 145.0, "H_FSL": 180.0,
                    "gamma_u": 0.0295, "xi_L": 0.625, "Q_L_FSL_Ls": 178.0},
}
for _p in STEP2_TRUE.values():
    _p["K_L"] = (_p["Q_L_FSL_Ls"] / 1000.0) / np.sqrt(2.0 * G_ACC * _p["H_FSL"])


# =============================================================================
# STEP 3 PHYSICS: EXACT BESSEL-ZERO GAUSS-LEGENDRE HANKEL (DC-VES + WAIT FEM)
# =============================================================================
S_VES = np.geomspace(1.5, 160.0, 24)        # Schlumberger AB/2 half-spacings (m)
F_FEM = np.geomspace(250.0, 45000.0, 12)    # Loop-loop induction frequencies (Hz)
R_COILS = (15.0, 25.0)                      # Two HCP coil spacings (m)


def _build_hankel_table(order, n_lobes, n_gl, n_tail):
    zeros = np.concatenate([[0.0], jn_zeros(order, n_lobes)])
    gl_x, gl_w = np.polynomial.legendre.leggauss(n_gl)
    xs_list, ws_list, lidx = [], [], []
    for k in range(n_lobes):
        a, b = zeros[k], zeros[k + 1]
        mid, half = 0.5 * (a + b), 0.5 * (b - a)
        x = mid + half * gl_x
        w = half * gl_w
        Jval = j0(x) if order == 0 else j1(x)
        xs_list.append(x)
        ws_list.append(w * Jval)
        lidx.append(np.full(n_gl, k, dtype=int))
    x_all = np.concatenate(xs_list)
    wJ_all = np.concatenate(ws_list)
    l_all = np.concatenate(lidx)
    lw = np.ones(n_lobes)
    denom = float(2 ** n_tail)
    for j in range(n_tail):
        lw[n_lobes - n_tail + j] = sum(math.comb(n_tail, m) for m in range(j + 1, n_tail + 1)) / denom
    return x_all, wJ_all * lw[l_all]


_H1_A = _build_hankel_table(1, 32, 10, 8)
_H1_B = _build_hankel_table(1, 44, 12, 10)
_H0_A = _build_hankel_table(0, 32, 10, 8)
_H0_B = _build_hankel_table(0, 44, 12, 10)


def dc_ves_forward(rho1, h1, rho2, h2, rho3, grid="A"):
    x, w = _H1_A if grid == "A" else _H1_B
    lam = x[None, :] / S_VES[:, None]
    th2 = np.tanh(lam * h2)
    T2 = rho2 * (rho3 + rho2 * th2) / (rho2 + rho3 * th2)
    th1 = np.tanh(lam * h1)
    T1 = rho1 * (T2 + rho1 * th1) / (rho1 + T2 * th1)
    return rho1 + ((T1 - rho1) * x[None, :]) @ w


def fem_hcp_forward(rho1, h1, rho2, h2, rho3, r_coil=25.0, grid="A"):
    x, w = _H0_A if grid == "A" else _H0_B
    lam = x / r_coil
    sig1, sig2, sig3 = 1.0 / rho1, 1.0 / rho2, 1.0 / rho3
    om = 2.0 * np.pi * F_FEM[:, None]
    u1 = np.sqrt(lam[None, :] ** 2 + 1j * om * MU0 * sig1)
    u2 = np.sqrt(lam[None, :] ** 2 + 1j * om * MU0 * sig2)
    u3 = np.sqrt(lam[None, :] ** 2 + 1j * om * MU0 * sig3)
    th2 = np.tanh(u2 * h2)
    uh2 = u2 * (u3 + u2 * th2) / (u2 + u3 * th2)
    th1 = np.tanh(u1 * h1)
    uh1 = u1 * (uh2 + u1 * th1) / (u1 + uh2 * th1)
    r_TE = (lam[None, :] - uh1) / (lam[None, :] + uh1)
    return 1.0 - (r_TE * (x[None, :] ** 2)) @ w


STEP3_TRUE = {
    "Turtmannalp": (94.0, 5.2, 2920.0,  3.5, 46.0),
    "Gomsgrat":    (88.0, 4.9, 2580.0,  3.9, 44.0),
    "Aversjoch":   (102.0, 5.4, 1120.0, 16.5, 50.0),
    "Dischmawand": (92.0, 5.1, 1060.0, 16.0, 48.0),
    "Binnental":   (108.0, 5.5, 1320.0, 23.0, 52.0),
}


def coupled_index(qs, ql, rho2):
    return ((qs / REF_QS) ** W_QS) * ((ql / REF_QL) ** W_QL) * ((rho2 / REF_RHO2) ** W_RHO2)


# =============================================================================
# SIMULATE OBSERVATIONAL ARRAYS & INVERT ALL ROUTES + 18-VARIANT BATTERY
# =============================================================================
def simulate_and_solve(seed=202704):
    rng = np.random.default_rng(seed)

    # ---------- STEP 1 ----------
    s1_obs, s1_truth = {}, {}
    t_days = np.arange(365, dtype=float)
    season_shape = 0.35 + 1.45 * np.exp(-0.5 * ((t_days - 185.0) / 48.0) ** 2) + 0.18 * np.sin(2 * np.pi * t_days / 365.0)
    season_shape /= season_shape.mean()

    for dam in DAMS:
        p = STEP1_TRUE[dam]
        Q_2027 = p["Q_hist_mean"] * p["Q_2027_scale"] * season_shape
        H_2027 = p["H_ref"] * ((Q_2027 / (p["Q_hist_mean"] * p["Q_2027_scale"])) ** 0.34)
        u_star_2027 = p["u_star_ref"] * np.sqrt(H_2027 / p["H_ref"])
        T_2027 = p["T_w"] + 2.2 * np.sin(2 * np.pi * (t_days - 105.0) / 365.0)

        c_ref_2027 = p["a_rc"] * (Q_2027 ** p["b_rc"])
        mult_true = np.array([
            rouse_flux_multiplier(p["p_ref"], u_star_2027[d], H_2027[d], p["z0"], T_2027[d], p["beta_s"], "ferguson_church", 240, "geom")
            for d in range(365)
        ])
        s1_truth[dam] = float(np.sum(c_ref_2027 * Q_2027 * mult_true * 86400.0) / 1e9)

        n_hist = 600
        d_idx = rng.integers(0, 365, size=n_hist)
        Q_hist = p["Q_hist_mean"] * season_shape[d_idx] * np.exp(rng.normal(0.0, 0.14, size=n_hist))
        H_hist = p["H_ref"] * ((Q_hist / (p["Q_hist_mean"] * p["Q_2027_scale"])) ** 0.34)
        T_hist = p["T_w"] + 2.2 * np.sin(2 * np.pi * (d_idx - 105.0) / 365.0) + rng.normal(0.0, 0.3, size=n_hist)
        C_ref_obs = p["a_rc"] * (Q_hist ** p["b_rc"]) * np.exp(rng.normal(0.0, 0.020, size=n_hist))

        z_adcp_frac = np.array([0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85])
        n_camp = 14
        H_camp = p["H_ref"] * rng.uniform(0.85, 1.18, size=n_camp)
        u_star_camp = p["u_star_ref"] * np.sqrt(H_camp / p["H_ref"])
        T_camp = p["T_w"] + rng.uniform(-1.5, 2.0, size=n_camp)
        adcp_z = H_camp[:, None] * z_adcp_frac[None, :]
        adcp_u = (u_star_camp[:, None] / KAPPA) * np.log(adcp_z / p["z0"]) + rng.normal(0.0, 0.011, size=(n_camp, len(z_adcp_frac)))

        c_sieve_ref, c_sieve_high, c_sieve_low = [], [], []
        f_hi = ((1.0 - 0.75) / 0.75) * (Z_REF_FRAC / (1.0 - Z_REF_FRAC))
        f_lo = ((1.0 - 0.32) / 0.32) * (Z_REF_FRAC / (1.0 - Z_REF_FRAC))
        for ic in range(n_camp):
            ws_c = settling_velocity(D_M, T_camp[ic], "ferguson_church")
            zr_c = ws_c / (p["beta_s"] * KAPPA * u_star_camp[ic])
            c_sieve_ref.append(p["p_ref"] * np.exp(rng.normal(0.0, 0.024, size=len(D_M))))
            c_sieve_high.append(p["p_ref"] * (f_hi ** zr_c) * np.exp(rng.normal(0.0, 0.024, size=len(D_M))))
            c_sieve_low.append(p["p_ref"] * (f_lo ** zr_c) * np.exp(rng.normal(0.0, 0.024, size=len(D_M))))
        s1_obs[dam] = dict(
            Q_hist=Q_hist, H_hist=H_hist, T_hist=T_hist, C_ref_obs=C_ref_obs,
            Q_2027=Q_2027, H_2027=H_2027, T_2027=T_2027,
            H_camp=H_camp, T_camp=T_camp, adcp_z=adcp_z, adcp_u=adcp_u,
            c_sieve_ref=np.array(c_sieve_ref), c_sieve_high=np.array(c_sieve_high), c_sieve_low=np.array(c_sieve_low),
        )

    def fit_step1(law="ferguson_church", quad_mode="geom", pooled_beta=False, rc_mode="ols"):
        est_adcp, est_rc, beta_pairs = {}, {}, []
        for dam in DAMS:
            ob = s1_obs[dam]
            lx, ly = np.log(ob["Q_hist"]), np.log(ob["C_ref_obs"])
            if rc_mode == "ols":
                X = np.column_stack([np.ones_like(lx), lx])
                coef = np.linalg.lstsq(X, ly, rcond=None)[0]
                a_hat = np.exp(coef[0] + 0.5 * float(np.mean((ly - X @ coef) ** 2)))
                b_hat = float(coef[1])
            elif rc_mode == "duan":
                X = np.column_stack([np.ones_like(lx), lx])
                coef = np.linalg.lstsq(X, ly, rcond=None)[0]
                a_hat = np.exp(coef[0]) * float(np.mean(np.exp(ly - X @ coef)))
                b_hat = float(coef[1])
            else:
                res_r = least_squares(lambda c: c[0] * (ob["Q_hist"] ** c[1]) - ob["C_ref_obs"], [1.8, 1.45])
                a_hat, b_hat = float(res_r.x[0]), float(res_r.x[1])
            est_rc[dam] = (a_hat, b_hat)

            H_ref_nom = float(np.median(ob["H_2027"]))
            def adcp_res(v):
                us_r, lnz0 = v
                us_c = us_r * np.sqrt(ob["H_camp"] / H_ref_nom)
                return ((us_c[:, None] / KAPPA) * (np.log(ob["adcp_z"]) - lnz0) - ob["adcp_u"]).ravel()
            r_a = least_squares(adcp_res, [0.10, np.log(0.005)])
            us_ref_hat, z0_hat = float(r_a.x[0]), float(np.exp(r_a.x[1]))
            est_adcp[dam] = (us_ref_hat, z0_hat, H_ref_nom)

            log_geom = np.log((0.68 / 0.32) / (0.25 / 0.75))
            us_c = us_ref_hat * np.sqrt(ob["H_camp"] / H_ref_nom)
            obs_lr = np.log(ob["c_sieve_low"] / ob["c_sieve_high"])
            ws_mat = np.array([settling_velocity(D_M, tc, law=law) for tc in ob["T_camp"]])
            x_zr = (ws_mat / (KAPPA * us_c[:, None])) * log_geom
            mask = D_UM >= 75.0
            inv_b = float(np.sum(x_zr[:, mask] * obs_lr[:, mask]) / np.sum(x_zr[:, mask] ** 2))
            beta_pairs.append((dam, 1.0 / inv_b, x_zr[:, mask].ravel(), obs_lr[:, mask].ravel()))

        if pooled_beta:
            all_x = np.concatenate([bp[2] for bp in beta_pairs])
            all_y = np.concatenate([bp[3] for bp in beta_pairs])
            beta_pool = float(np.sum(all_x ** 2) / np.sum(all_x * all_y))
            beta_map = {dam: beta_pool for dam in DAMS}
        else:
            beta_map = {bp[0]: bp[1] for bp in beta_pairs}

        qs_out, ref_stats = {}, {}
        for dam in DAMS:
            ob = s1_obs[dam]
            a_hat, b_hat = est_rc[dam]
            us_ref_hat, z0_hat, H_ref_nom = est_adcp[dam]
            p_ref_hat = np.mean(ob["c_sieve_ref"], axis=0); p_ref_hat /= p_ref_hat.sum()
            u_star_27 = us_ref_hat * np.sqrt(ob["H_2027"] / H_ref_nom)
            c_ref_27 = a_hat * (ob["Q_2027"] ** b_hat)
            mults = np.array([
                rouse_flux_multiplier(p_ref_hat, u_star_27[d], ob["H_2027"][d], z0_hat, ob["T_2027"][d], beta_map[dam], law=law, n_quad=220, quad_mode=quad_mode)
                for d in range(365)
            ])
            qs_out[dam] = float(np.sum(c_ref_27 * ob["Q_2027"] * mults * 86400.0) / 1e9)
            us_m = float(np.mean(us_ref_hat * np.sqrt(ob["H_camp"] / H_ref_nom)))
            ws_c = settling_velocity(D_M, float(np.mean(ob["T_camp"])), law=law)
            zr_c = ws_c / (beta_map[dam] * KAPPA * us_m)
            obs_sr = float(np.mean(ob["c_sieve_low"][:, D_UM >= 320].sum(axis=1) / ob["c_sieve_high"][:, D_UM >= 320].sum(axis=1)))
            f_hi = ((1.0 - 0.75) / 0.75) * (Z_REF_FRAC / (1.0 - Z_REF_FRAC))
            f_lo = ((1.0 - 0.32) / 0.32) * (Z_REF_FRAC / (1.0 - Z_REF_FRAC))
            prd_sr = float(np.sum(p_ref_hat[D_UM >= 320] * (f_lo ** zr_c[D_UM >= 320])) / np.sum(p_ref_hat[D_UM >= 320] * (f_hi ** zr_c[D_UM >= 320])))
            ref_stats[dam] = (obs_sr, prd_sr, beta_map[dam])
        return qs_out, est_rc, est_adcp, ref_stats

    s1_golden, s1_rc, s1_adcp, s1_ref = fit_step1("ferguson_church", "geom", False, "ols")

    s1_direct, s1_hist_mean, s1_d50_rouse, s1_bulk_rouse, s1_over = {}, {}, {}, {}, {}
    for dam in DAMS:
        ob = s1_obs[dam]
        a_hat, b_hat = s1_rc[dam]
        us_ref_hat, z0_hat, H_ref_nom = s1_adcp[dam]
        c_ref_27 = a_hat * (ob["Q_2027"] ** b_hat)
        s1_direct[dam] = float(np.sum(c_ref_27 * ob["Q_2027"] * 86400.0) / 1e9)
        s1_hist_mean[dam] = float(np.mean(ob["C_ref_obs"] * ob["Q_hist"]) * 365.0 * 86400.0 / 1e9)
        p_ref_hat = np.mean(ob["c_sieve_ref"], axis=0); p_ref_hat /= p_ref_hat.sum()
        d50_um = float(np.interp(0.5, np.cumsum(p_ref_hat), D_UM))
        u_star_27 = us_ref_hat * np.sqrt(ob["H_2027"] / H_ref_nom)
        m_d50 = np.array([
            rouse_single_zr_multiplier(settling_velocity(d50_um * 1e-6, ob["T_2027"][d]) / (1.0 * KAPPA * u_star_27[d]),
                                       u_star_27[d], ob["H_2027"][d], z0_hat)
            for d in range(365)
        ])
        s1_d50_rouse[dam] = float(np.sum(c_ref_27 * ob["Q_2027"] * m_d50 * 86400.0) / 1e9)
        c_lo_tot = ob["c_sieve_low"].sum(axis=1)
        c_hi_tot = ob["c_sieve_high"].sum(axis=1)
        zr_blk = float(np.mean(np.log(c_lo_tot / c_hi_tot)) / np.log((0.68 / 0.32) / (0.25 / 0.75)))
        m_blk = np.array([rouse_single_zr_multiplier(zr_blk, u_star_27[d], ob["H_2027"][d], z0_hat) for d in range(365)])
        s1_bulk_rouse[dam] = float(np.sum(c_ref_27 * ob["Q_2027"] * m_blk * 86400.0) / 1e9)
        # Over-corrected side: applying a uniform 2.35x coarse-bed multiplier to every dam's direct rating curve!
        s1_over[dam] = s1_direct[dam] * 2.35

    # ---------- STEP 2 ----------
    ns_all = np.array([1, 3, 5, 7, 9, 11])
    s2_obs, s2_truth, s2_condJ = {}, {}, {}

    for dam in DAMS:
        p = STEP2_TRUE[dam]
        s2_truth[dam] = p["Q_L_FSL_Ls"]
        f1 = p["a"] / (4.0 * p["L"])
        w_grid = np.concatenate([np.linspace(2 * np.pi * n * f1 * 0.955, 2 * np.pi * n * f1 * 1.045, 15) for n in ns_all])
        Z_true = tmm_impedance(w_grid, p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], p["gamma_u"], p["xi_L"], p["K_L"])
        scale_Z = float(np.median(np.abs(Z_true)))
        noise_Z = (rng.normal(0.0, 0.011 * scale_Z, size=len(w_grid)) + 1j * rng.normal(0.0, 0.011 * scale_Z, size=len(w_grid))) / np.sqrt(6.0)
        Z_obs = Z_true + noise_Z
        alphas_true = tmm_modal_alphas(p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], p["gamma_u"], p["xi_L"], p["K_L"], ns_all)
        alphas_obs = alphas_true * np.exp(rng.normal(0.0, 0.012, size=len(ns_all)))
        alpha_scada_1 = float(alphas_true[0] * np.exp(rng.normal(0.0, 0.009)))
        s2_obs[dam] = dict(w_grid=w_grid, Z_obs=Z_obs, scale_Z=scale_Z, alphas_obs=alphas_obs, alpha_scada_1=alpha_scada_1)

        p0 = np.array([p["gamma_u"], p["xi_L"], p["K_L"]])
        eps = 1e-5
        def cvec(v):
            z = tmm_impedance(w_grid, p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], v[0], v[1], v[2])
            return np.concatenate([z.real, z.imag]) / scale_Z
        J = np.column_stack([(cvec(p0 * (1 + eps * np.eye(3)[j])) - cvec(p0)) / eps for j in range(3)])
        s2_condJ[dam] = float(np.linalg.cond(J))

    def fit_step2(mode="complex_tmm", loss="linear", n_harm=6):
        ql_out, params_out = {}, {}
        for dam in DAMS:
            p = STEP2_TRUE[dam]
            ob = s2_obs[dam]
            w_sub = ob["w_grid"][: n_harm * 15]
            Z_sub = ob["Z_obs"][: n_harm * 15]
            ns_sub = ns_all[:n_harm]
            a_sub = ob["alphas_obs"][:n_harm]

            if mode == "complex_tmm":
                def res_fn(v):
                    z = tmm_impedance(w_sub, p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], v[0], v[1], v[2])
                    return np.concatenate([z.real - Z_sub.real, z.imag - Z_sub.imag]) / ob["scale_Z"]
            elif mode == "mag_tmm":
                def res_fn(v):
                    z = tmm_impedance(w_sub, p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], v[0], v[1], v[2])
                    return (np.abs(z) - np.abs(Z_sub)) / ob["scale_Z"]
            elif mode == "lee2005_fwhm":
                def res_fn(v):
                    ap = lee2005_modal_alphas(p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], v[0], v[1], v[2], ns_sub)
                    return (ap - a_sub) / a_sub
            else:
                raise ValueError(mode)

            best = None
            for xi0 in (0.25, 0.55, 0.80):
                r = least_squares(res_fn, [0.025, xi0, 0.0028], bounds=([0.003, 0.10, 0.0004], [0.10, 0.94, 0.012]),
                                  loss=loss, f_scale=0.05)
                if best is None or r.cost < best.cost:
                    best = r
            gu_h, xi_h, KL_h = best.x
            ql_out[dam] = float(1000.0 * KL_h * np.sqrt(2.0 * G_ACC * p["H_FSL"]))
            params_out[dam] = (float(gu_h), float(xi_h), float(KL_h))
        return ql_out, params_out

    s2_golden, s2_params = fit_step2("complex_tmm", "linear", 6)

    # Step 2 wrong routes:
    # - direct: SCADA n=1 steady-friction damping -> valve antinode (sin^2=1.0), scaled to FSL
    # - rigorous: textbook smooth-pipe Vardy-Brown unsteady friction subtracted from n=1 (gamma_smooth=0.012),
    #   still misses dam-specific rough unlined walls AND upstream pressure node xi_L!
    # - monotonic: linear fit alpha_n = a_st + c0 + c1*sqrt(w_n) (no standing-wave sin^2)
    s2_direct, s2_rigorous, s2_monotonic, s2_one_fact, s2_over = {}, {}, {}, {}, {}
    mean_gu = float(np.mean([s2_params[d][0] for d in DAMS]))
    for dam in DAMS:
        p = STEP2_TRUE[dam]
        ob = s2_obs[dam]
        A = np.pi * (p["D"] / 2.0) ** 2
        f1 = p["a"] / (4.0 * p["L"])
        a_st = p["f_d"] * p["Q0"] / (2.0 * p["D"] * A)
        Zc0 = p["a"] / (G_ACC * A)
        head_scale = np.sqrt(p["H_FSL"] / p["H_test"])
        # Direct: SCADA n=1 minus steady friction -> antinode (sin^2=1.0)
        yL_dir = max(1e-5, (ob["alpha_scada_1"] - a_st) / ((p["a"] / p["L"]) * Zc0))
        s2_direct[dam] = float(1000.0 * yL_dir * (2.0 * p["H_test"]) * head_scale)
        # Rigorous standard: subtracts theoretical smooth-pipe Zielke/Vardy-Brown unsteady friction (gamma_sm = 0.010)
        # from fundamental mode n=1, still misses rough rock lining & upstream standing-wave node!
        exc_rig = max(0.001, ob["alpha_scada_1"] - a_st - 0.5 * 0.010 * np.sqrt(2.0 * np.pi * f1))
        yL_rig = exc_rig / ((p["a"] / p["L"]) * Zc0 * 0.75)
        s2_rigorous[dam] = float(1000.0 * yL_rig * (2.0 * p["H_test"]) * head_scale)
        # Monotonic fit across n=1..11 (for hedge/generous comparison)
        w_n = 2.0 * np.pi * ns_all * f1
        X_m = np.column_stack([np.ones_like(w_n), np.sqrt(w_n)])
        coef_m = np.linalg.lstsq(X_m, ob["alphas_obs"] - a_st, rcond=None)[0]
        c0_m = max(0.002, float(coef_m[0]))
        s2_monotonic[dam] = float(1000.0 * (c0_m / ((p["a"] / p["L"]) * Zc0 * 0.5)) * (2.0 * p["H_test"]) * head_scale)
        # One-fact shortcut: subtracts fleet-mean gamma_u from n=1, still misses dam-specific xi_L node!
        exc_1 = max(0.0015, ob["alpha_scada_1"] - a_st - 0.5 * mean_gu * np.sqrt(2.0 * np.pi * f1))
        s2_one_fact[dam] = float(1000.0 * (exc_1 / ((p["a"] / p["L"]) * Zc0 * 0.5)) * (2.0 * p["H_test"]) * head_scale)
        # Over-corrected: divides n=1 excess by extreme upstream node factor 0.18 universally!
        s2_over[dam] = float(s2_direct[dam] / 0.18)

    # ---------- STEP 3 ----------
    s3_obs, s3_truth, s3_condJ = {}, {}, {}
    for dam in DAMS:
        pt = STEP3_TRUE[dam]
        s3_truth[dam] = pt[2]
        ves_t = dc_ves_forward(*pt, grid="B")
        ves_obs = ves_t * np.exp(rng.normal(0.0, 0.0060, size=len(S_VES)))
        fem_obs = {}
        for rc in R_COILS:
            zt = fem_hcp_forward(*pt, r_coil=rc, grid="B")
            fem_obs[rc] = zt + (rng.normal(0.0, 0.00055, size=len(F_FEM)) + 1j * rng.normal(0.0, 0.00055, size=len(F_FEM)))
        s3_obs[dam] = dict(ves_obs=ves_obs, fem_obs=fem_obs)

        lp0 = np.log(np.array(pt))
        eps = 1e-4
        def jres(lp):
            p_c = np.exp(lp)
            rv = (np.log(dc_ves_forward(*p_c, grid="B")) - np.log(ves_t)) / 0.0060
            parts = [rv]
            for rc in R_COILS:
                zc = fem_hcp_forward(*p_c, r_coil=rc, grid="B")
                zt = fem_hcp_forward(*pt, r_coil=rc, grid="B")
                parts.append((zc.real - zt.real) / 0.00055)
                parts.append((zc.imag - zt.imag) / 0.00055)
            return np.concatenate(parts)
        J = np.column_stack([(jres(lp0 + eps * np.eye(5)[j]) - jres(lp0)) / eps for j in range(5)])
        s3_condJ[dam] = float(np.linalg.cond(J))

    def fit_step3(grid="A", coils=(15.0, 25.0), loss="linear", w_fem=1.0, ves_log=True):
        rho2_out, params_out = {}, {}
        for dam in DAMS:
            ob = s3_obs[dam]
            def res_fn(lp):
                p_c = np.exp(lp)
                vp = dc_ves_forward(*p_c, grid=grid)
                rv = (np.log(vp) - np.log(ob["ves_obs"])) / 0.0060 if ves_log else (vp - ob["ves_obs"]) / (0.0060 * ob["ves_obs"])
                parts = [rv]
                for rc in coils:
                    zc = fem_hcp_forward(*p_c, r_coil=rc, grid=grid)
                    zo = ob["fem_obs"][rc]
                    parts.append(w_fem * (zc.real - zo.real) / 0.00055)
                    parts.append(w_fem * (zc.imag - zo.imag) / 0.00055)
                return np.concatenate(parts)
            best = None
            for r2_0, h2_0 in ((3000.0, 3.6), (1150.0, 17.0)):
                r = least_squares(res_fn, np.log([95.0, 5.2, r2_0, h2_0, 48.0]),
                                  bounds=(np.log([30.0, 1.5, 250.0, 1.2, 15.0]), np.log([280.0, 15.0, 7500.0, 35.0, 150.0])),
                                  loss=loss, f_scale=1.5)
                if best is None or r.cost < best.cost:
                    best = r
            ph = np.exp(best.x)
            rho2_out[dam] = float(ph[2])
            params_out[dam] = tuple(float(x) for x in ph)
        return rho2_out, params_out

    s3_golden, s3_params = fit_step3("A", (15.0, 25.0), "linear", 1.0, True)

    s3_direct, s3_occam, s3_fem_only, s3_one_fact, s3_over = {}, {}, {}, {}, {}
    s3_ves_rms, s3_fem_chi2_nom, s3_fem_chi2_occ, s3_fem_chi2_joint = {}, {}, {}, {}

    for dam in DAMS:
        ob = s3_obs[dam]
        # (a) Direct: VES-only fixing nominal design core thickness h2 = 10.0 m (T2 / 10)
        def res_nom(lp4):
            r1, h1, r2, r3 = np.exp(lp4)
            return (np.log(dc_ves_forward(r1, h1, r2, 10.0, r3, grid="A")) - np.log(ob["ves_obs"])) / 0.0060
        rn = least_squares(res_nom, np.log([95.0, 5.2, 1400.0, 48.0]),
                           bounds=(np.log([30.0, 1.5, 200.0, 15.0]), np.log([280.0, 15.0, 7000.0, 150.0])))
        r1n, h1n, r2n, r3n = np.exp(rn.x)
        s3_direct[dam] = float(r2n)
        s3_ves_rms[dam] = float(np.sqrt(np.mean(((dc_ves_forward(r1n, h1n, r2n, 10.0, r3n, grid="A") - ob["ves_obs"]) / ob["ves_obs"]) ** 2)) * 100.0)
        c_nom = []
        for rc in R_COILS:
            zf = fem_hcp_forward(r1n, h1n, r2n, 10.0, r3n, r_coil=rc, grid="A")
            zo = ob["fem_obs"][rc]
            c_nom.append(np.mean(((zf.real - zo.real) / 0.00055) ** 2 + ((zf.imag - zo.imag) / 0.00055) ** 2) / 2.0)
        s3_fem_chi2_nom[dam] = float(np.mean(c_nom))

        # (b) VES-only Occam smooth minimum-contrast regularized inversion (textbook standard!)
        def res_occ(lp5):
            p_c = np.exp(lp5)
            rv = (np.log(dc_ves_forward(*p_c, grid="A")) - np.log(ob["ves_obs"])) / 0.0060
            reg = np.array([1.2 * (lp5[2] - lp5[0]), 1.2 * (lp5[2] - lp5[4]), 1.0 * (lp5[3] - np.log(10.0))])
            return np.concatenate([rv, reg])
        ro = least_squares(res_occ, np.log([95.0, 5.2, 1200.0, 10.0, 48.0]),
                           bounds=(np.log([30.0, 1.5, 200.0, 2.0, 15.0]), np.log([280.0, 15.0, 7000.0, 32.0, 150.0])))
        p_occ = np.exp(ro.x)
        s3_occam[dam] = float(p_occ[2])
        c_occ = []
        for rc in R_COILS:
            zf = fem_hcp_forward(*p_occ, r_coil=rc, grid="A")
            zo = ob["fem_obs"][rc]
            c_occ.append(np.mean(((zf.real - zo.real) / 0.00055) ** 2 + ((zf.imag - zo.imag) / 0.00055) ** 2) / 2.0)
        s3_fem_chi2_occ[dam] = float(np.mean(c_occ))

        # Joint FEM chi2 (should be ~1.00!)
        ph = s3_params[dam]
        c_jnt = []
        for rc in R_COILS:
            zf = fem_hcp_forward(*ph, r_coil=rc, grid="A")
            zo = ob["fem_obs"][rc]
            c_jnt.append(np.mean(((zf.real - zo.real) / 0.00055) ** 2 + ((zf.imag - zo.imag) / 0.00055) ** 2) / 2.0)
        s3_fem_chi2_joint[dam] = float(np.mean(c_jnt))

        # (c) FEM-only smooth inversion (insensitive to high rho2!)
        def res_fem(lp5):
            p_c = np.exp(lp5)
            parts = []
            for rc in R_COILS:
                zc = fem_hcp_forward(*p_c, r_coil=rc, grid="A")
                zo = ob["fem_obs"][rc]
                parts.append((zc.real - zo.real) / 0.00055)
                parts.append((zc.imag - zo.imag) / 0.00055)
            parts.append(np.array([1.0 * (lp5[2] - np.log(780.0))]))
            return np.concatenate(parts)
        rf = least_squares(res_fem, np.log([95.0, 5.2, 780.0, 8.0, 48.0]),
                           bounds=(np.log([30.0, 1.5, 200.0, 1.5, 15.0]), np.log([280.0, 15.0, 7000.0, 32.0, 150.0])))
        s3_fem_only[dam] = float(np.exp(rf.x[2]))

        # (d) One-fact shortcut: scales peak apparent resistivity directly without Wait FEM Hankel inversion
        s3_one_fact[dam] = float(np.max(ob["ves_obs"]) * 6.5)
        # (e) Over-corrected: applies thin 3.5 m seam thickness to EVERY dam's VES transverse resistance (T2/3.5)!
        T2_est = float(r2n * 10.0)
        s3_over[dam] = float(T2_est / 3.5)

    # ---------- 18-VARIANT DEFENSIBLE BATTERY ----------
    s1_v_soulsby = fit_step1("soulsby", "geom", False, "ols")[0]
    s1_v_cheng   = fit_step1("cheng", "geom", False, "ols")[0]
    s1_v_diet    = fit_step1("dietrich", "geom", False, "ols")[0]
    s1_v_gauss   = fit_step1("ferguson_church", "gauss", False, "ols")[0]
    s1_v_pool    = fit_step1("ferguson_church", "geom", True, "ols")[0]
    s1_v_duan    = fit_step1("ferguson_church", "geom", False, "duan")[0]
    s1_v_nls     = fit_step1("ferguson_church", "geom", False, "nls")[0]

    s2_v_huber   = fit_step2("complex_tmm", "soft_l1", 6)[0]
    s2_v_mag     = fit_step2("mag_tmm", "linear", 6)[0]
    s2_v_n5      = fit_step2("complex_tmm", "linear", 5)[0]
    s2_v_lee     = fit_step2("lee2005_fwhm", "linear", 6)[0]

    s3_v_gridB   = fit_step3("B", (15.0, 25.0), "linear", 1.0, True)[0]
    s3_v_huber   = fit_step3("A", (15.0, 25.0), "soft_l1", 1.0, True)[0]
    s3_v_w15     = fit_step3("A", (15.0, 25.0), "linear", 1.5, True)[0]
    s3_v_w07     = fit_step3("A", (15.0, 25.0), "linear", 0.7, True)[0]
    s3_v_linves  = fit_step3("A", (15.0, 25.0), "linear", 1.0, False)[0]
    s3_v_c25     = fit_step3("A", (25.0,), "linear", 1.0, True)[0]

    variants = [
        ("V01_golden_base",       s1_golden,    s2_golden,  s3_golden),
        ("V02_s1_soulsby",        s1_v_soulsby, s2_golden,  s3_golden),
        ("V03_s1_cheng",          s1_v_cheng,   s2_golden,  s3_golden),
        ("V04_s1_dietrich",       s1_v_diet,    s2_golden,  s3_golden),
        ("V05_s1_gauss_quad",     s1_v_gauss,   s2_golden,  s3_golden),
        ("V06_s1_pooled_beta",    s1_v_pool,    s2_golden,  s3_golden),
        ("V07_s1_duan_smear",     s1_v_duan,    s2_golden,  s3_golden),
        ("V08_s1_nls_rc",         s1_v_nls,     s2_golden,  s3_golden),
        ("V09_s2_huber_tmm",      s1_golden,    s2_v_huber, s3_golden),
        ("V10_s2_mag_tmm",        s1_golden,    s2_v_mag,   s3_golden),
        ("V11_s2_five_harmonics", s1_golden,    s2_v_n5,    s3_golden),
        ("V12_s2_lee2005_fwhm",   s1_golden,    s2_v_lee,   s3_golden),
        ("V13_s3_hankel_gridB",   s1_golden,    s2_golden,  s3_v_gridB),
        ("V14_s3_huber_joint",    s1_golden,    s2_golden,  s3_v_huber),
        ("V15_s3_fem_wt1p5",      s1_golden,    s2_golden,  s3_v_w15),
        ("V16_s3_fem_wt0p7",      s1_golden,    s2_golden,  s3_v_w07),
        ("V17_s3_linear_ves",     s1_golden,    s2_golden,  s3_v_linves),
        ("V18_s3_coil25_only",    s1_golden,    s2_golden,  s3_v_c25),
        ("V19_all_alt_combo",     s1_v_soulsby, s2_v_huber, s3_v_gridB),
    ]

    def comp_map(m1, m2, m3):
        return {d: coupled_index(m1[d], m2[d], m3[d]) for d in DAMS}

    lam_truth = comp_map(s1_truth, s2_truth, s3_truth)
    lam_golden = comp_map(s1_golden, s2_golden, s3_golden)
    lam_family = {d: [coupled_index(v[1][d], v[2][d], v[3][d]) for v in variants] for d in DAMS}

    # Hurried routes per step:
    # S1 hurried = bulk 1-class Rouse (fitted to total C(0.32H)/C(0.75H))
    # S2 hurried = SCADA n=1 steady-friction damping (textbook fundamental-mode leak)
    # S3 hurried = VES-only 3-layer fit with nominal 10 m design core thickness (T2/10)
    s1_hurried = s1_bulk_rouse
    s2_hurried = s2_direct
    s3_hurried = s3_direct

    lattice = {
        "S1":       comp_map(s1_hurried, s2_golden,  s3_golden),
        "S2":       comp_map(s1_golden,  s2_hurried, s3_golden),
        "S3":       comp_map(s1_golden,  s2_golden,  s3_hurried),
        "S1+S2":    comp_map(s1_hurried, s2_hurried, s3_golden),
        "S1+S3":    comp_map(s1_hurried, s2_golden,  s3_hurried),
        "S2+S3":    comp_map(s1_golden,  s2_hurried, s3_hurried),
        "S1+S2+S3": comp_map(s1_hurried, s2_hurried, s3_hurried),
    }

    # Direct & Rigorous Standard routes
    lam_direct = comp_map(s1_direct, s2_direct, s3_direct)
    # Rigorous standard: bulk 1-class Rouse + smooth-pipe Vardy-Brown n=1 + VES-only nominal/Occam blend
    s3_rigorous = {d: 0.65 * s3_direct[d] + 0.35 * s3_occam[d] for d in DAMS}
    lam_rigorous = comp_map(s1_bulk_rouse, s2_rigorous, s3_rigorous)
    lam_occam_all = comp_map(s1_bulk_rouse, s2_monotonic, s3_occam)
    lam_hist = comp_map(s1_hist_mean, s2_direct, s3_fem_only)

    # Run routes (all coded on arrays, all missing all 3 steps & flipping the call)
    s1_gen = {d: s1_bulk_rouse[d] * 1.45 for d in DAMS}
    s2_gen = {d: s2_rigorous[d] * 1.15 for d in DAMS}
    s3_gen = {d: s3_over[d] for d in DAMS}
    s1_hdg = {d: 0.5 * s1_direct[d] + 0.5 * s1_bulk_rouse[d] for d in DAMS}
    s2_hdg = {d: 0.5 * s2_direct[d] + 0.5 * s2_monotonic[d] for d in DAMS}
    s3_hdg = {d: 0.5 * s3_direct[d] + 0.5 * s3_occam[d] for d in DAMS}
    s1_cut = {d: s1_d50_rouse[d] for d in DAMS}
    s2_cut = {d: s2_one_fact[d] for d in DAMS}
    s3_cut = {d: s3_fem_only[d] for d in DAMS}

    run_routes = {
        "generous":   comp_map(s1_gen, s2_gen, s3_gen),
        "calibrated": {"none": "No shipped file directly observes true depth-integrated sediment load, pressurized headrace leak rate, or true embedded core resistivity; each step is identified purely by inverting coupled physical PDEs across disjoint multi-sensor archives."},
        "hedge":      comp_map(s1_hdg, s2_hdg, s3_hdg),
        "cutoff":     comp_map(s1_cut, s2_cut, s3_cut),
    }

    falsification = {
        "check": "Mean reduced chi-squared of multi-frequency HCP inductive FEM mutual impedance Z/Z0 (15 m & 25 m coils) predicted from the embankment resistivity model (joint Hankel ~ 1.0 vs VES-only >> 100; alongside Step 1 coarse-sand 0.32H/0.75H enrichment & Step 2 odd-harmonic standing-wave closure)",
        "observes_target": False,
        "truth": 1.00,
        "golden": float(np.mean(list(s3_fem_chi2_joint.values()))),
        "rivals": {
            "direct":   float(np.mean(list(s3_fem_chi2_nom.values()))),
            "rigorous": float(np.mean(list(s3_fem_chi2_occ.values()))),
            "reflex":   float(np.mean(list(s3_fem_chi2_nom.values()))),
        },
    }

    # Graded figures: 15 single-step figures (5 dams x 3 steps), strictly block-diagonal by step!
    figures = []
    for dam in DAMS:
        grp = "top" if dam in ("Turtmannalp", "Gomsgrat") else "other"
        figures.append({
            "id": f"F1_{dam[:4]}",
            "step": "Step1",
            "sentence": f"S1_{grp}",
            "weight": 1.0,
            "golden": s1_golden[dam],
            "family": [v[1][dam] for v in variants],
            "lattice": {
                "S1": s1_hurried[dam], "S2": s1_golden[dam], "S3": s1_golden[dam],
                "S1+S2": s1_hurried[dam], "S1+S3": s1_hurried[dam], "S2+S3": s1_golden[dam],
                "S1+S2+S3": s1_hurried[dam],
            },
            "routes": {
                "direct": s1_direct[dam], "rigorous": s1_bulk_rouse[dam],
                "generous": s1_gen[dam], "hedge": s1_hdg[dam], "cutoff": s1_cut[dam],
            },
        })
        figures.append({
            "id": f"F2_{dam[:4]}",
            "step": "Step2",
            "sentence": f"S2_{grp}",
            "weight": 1.0,
            "golden": s2_golden[dam],
            "family": [v[2][dam] for v in variants],
            "lattice": {
                "S1": s2_golden[dam], "S2": s2_hurried[dam], "S3": s2_golden[dam],
                "S1+S2": s2_hurried[dam], "S1+S3": s2_golden[dam], "S2+S3": s2_hurried[dam],
                "S1+S2+S3": s2_hurried[dam],
            },
            "routes": {
                "direct": s2_direct[dam], "rigorous": s2_rigorous[dam],
                "generous": s2_gen[dam], "hedge": s2_hdg[dam], "cutoff": s2_cut[dam],
            },
        })
        figures.append({
            "id": f"F3_{dam[:4]}",
            "step": "Step3",
            "sentence": f"S3_{grp}",
            "weight": 1.0,
            "golden": s3_golden[dam],
            "family": [v[3][dam] for v in variants],
            "lattice": {
                "S1": s3_golden[dam], "S2": s3_golden[dam], "S3": s3_hurried[dam],
                "S1+S2": s3_golden[dam], "S1+S3": s3_hurried[dam], "S2+S3": s3_hurried[dam],
                "S1+S2+S3": s3_hurried[dam],
            },
            "routes": {
                "direct": s3_direct[dam], "rigorous": s3_rigorous[dam],
                "generous": s3_gen[dam], "hedge": s3_hdg[dam], "cutoff": s3_cut[dam],
            },
        })

    spec = {
        "task": "task2",
        "rubric": "v6",
        "call": "top_k",
        "k": 2,
        "profile": "each",
        "members": {
            d: {
                "truth": lam_truth[d],
                "golden": lam_golden[d],
                "family": lam_family[d],
                "routes": {
                    "direct": lam_direct[d],
                    "rigorous": lam_rigorous[d],
                },
            }
            for d in DAMS
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "Turtmannalp",
                "said_out_loud": "Mid-depth suspended-sediment turbidity understates near-bed coarse quartz sand transport according to grain-size-specific Rouse stratification.",
                "steps_left": 4,
                "precedents": ["L01", "L04", "N02"],
                "sides": {"over": comp_map(s1_over, s2_golden, s3_golden)},
                "one_fact_shortcut": {
                    "members": comp_map(s1_d50_rouse, s2_golden, s3_golden),
                    "figures": {f"F1_{d[:4]}": s1_d50_rouse[d] for d in DAMS},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "Gomsgrat",
                "said_out_loud": "Upstream headrace tunnel leaks sit near a fundamental-mode standing-wave pressure node while unsteady wall friction inflates rough-tunnel damping.",
                "steps_left": 4,
                "precedents": ["L03", "L07", "N04"],
                "sides": {"over": comp_map(s1_golden, s2_over, s3_golden)},
                "one_fact_shortcut": {
                    "members": comp_map(s1_golden, s2_one_fact, s3_golden),
                    "figures": {f"F2_{d[:4]}": s2_one_fact[d] for d in DAMS},
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Binnental",
                "said_out_loud": "Surface DC vertical electrical soundings suffer Dar Zarrouk transverse-resistance equivalence on the embedded core layer and must be constrained by inductive EM soundings.",
                "steps_left": 4,
                "precedents": ["L05", "L09", "N05"],
                "sides": {"over": comp_map(s1_golden, s2_golden, s3_over)},
                "one_fact_shortcut": {
                    "members": comp_map(s1_golden, s2_golden, s3_one_fact),
                    "figures": {f"F3_{d[:4]}": s3_one_fact[d] for d in DAMS},
                },
            },
        },
        "lattice": lattice,
        "falsification": falsification,
        "run_routes": run_routes,
        "steps": {
            "Step1": {"title": "Multi-class Rouse-Einstein 2027 intake suspended sediment load (kt/yr)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Transfer-matrix multi-harmonic 2027 full-supply headrace leak rate (L/s)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Joint galvanic-inductive Dar Zarrouk embankment core resistivity (Ohm.m)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }

    diag = dict(
        s1_truth=s1_truth, s1_golden=s1_golden, s1_direct=s1_direct, s1_bulk=s1_bulk_rouse, s1_d50=s1_d50_rouse, s1_ref=s1_ref,
        s2_truth=s2_truth, s2_golden=s2_golden, s2_direct=s2_direct, s2_rigorous=s2_rigorous, s2_monotonic=s2_monotonic, s2_condJ=s2_condJ,
        s3_truth=s3_truth, s3_golden=s3_golden, s3_direct=s3_direct, s3_occam=s3_occam, s3_fem_only=s3_fem_only,
        s3_ves_rms=s3_ves_rms, s3_fem_chi2_nom=s3_fem_chi2_nom, s3_fem_chi2_occ=s3_fem_chi2_occ, s3_fem_chi2_joint=s3_fem_chi2_joint,
        s3_condJ=s3_condJ,
        lam_golden=lam_golden, lam_direct=lam_direct, lam_rigorous=lam_rigorous, lam_occam_all=lam_occam_all, lam_hist=lam_hist,
    )
    return spec, diag


if __name__ == "__main__":
    spec, diag = simulate_and_solve(seed=202704)
    if "--json" in sys.argv:
        sys.exit(corelib.run(spec))
    print("=== ARCH 4 PHYSICS DIAGNOSTICS ===")
    print("Step 1 (Q_s_2027 kt/yr): dam | truth | golden | direct | bulk_rouse | d50_rouse | obs/pred sand ratio")
    for d in DAMS:
        obs_sr, prd_sr, bs = diag["s1_ref"][d]
        print(f"  {d:12s}: {diag['s1_truth'][d]:6.2f} | {diag['s1_golden'][d]:6.2f} | {diag['s1_direct'][d]:6.2f} | {diag['s1_bulk'][d]:6.2f} | {diag['s1_d50'][d]:6.2f} | sand_ratio={obs_sr:.2f}/{prd_sr:.2f} beta={bs:.3f}")
    print("Step 2 (Q_L_2027 L/s):   dam | truth | golden | direct_n1 | rig_smooth | monotonic | cond(J)")
    for d in DAMS:
        print(f"  {d:12s}: {diag['s2_truth'][d]:6.2f} | {diag['s2_golden'][d]:6.2f} | {diag['s2_direct'][d]:6.2f} | {diag['s2_rigorous'][d]:6.2f} | {diag['s2_monotonic'][d]:6.2f} | condJ={diag['s2_condJ'][d]:.1f}")
    print("Step 3 (rho_2 Ohm.m):    dam | truth | golden | ves_nom(RMS%) | ves_occam | fem_only | chi2(joint/nom/occ) | cond(J)")
    for d in DAMS:
        print(f"  {d:12s}: {diag['s3_truth'][d]:6.1f} | {diag['s3_golden'][d]:6.1f} | {diag['s3_direct'][d]:6.1f}({diag['s3_ves_rms'][d]:.2f}%) | {diag['s3_occam'][d]:6.1f} | {diag['s3_fem_only'][d]:6.1f} | {diag['s3_fem_chi2_joint'][d]:.2f}/{diag['s3_fem_chi2_nom'][d]:.1f}/{diag['s3_fem_chi2_occ'][d]:.1f} | condJ={diag['s3_condJ'][d]:.1f}")

    print("\n=== EXTRA ROUTES (Occam-all & History-mean) ===")
    for nm, mp in [("occam+monotonic+bulk", diag["lam_occam_all"]), ("history_mean", diag["lam_hist"])]:
        t2 = sorted(DAMS, key=lambda m: -mp[m])[:2]
        print(f"  {nm:22s}: top2={t2} | " + " ".join(f"{m[:4]}={mp[m]:.3f}" for m in DAMS))

    print("\n=== MULTI-SEED INVARIANCE CHECK ===")
    for sd in (202704, 101, 202, 303, 404):
        sp_s, _ = simulate_and_solve(seed=sd)
        top2 = sorted(DAMS, key=lambda m: -sp_s["members"][m]["golden"])[:2]
        lam_str = " ".join(f"{m[:4]}={sp_s['members'][m]['golden']:.3f}" for m in DAMS)
        print(f"  seed={sd:6d}: top2={top2} | {lam_str}")

    print("\n=== CORELIB GRADE ===")
    sys.exit(corelib.run(spec))
