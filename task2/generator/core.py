#!/usr/bin/env python3
"""
task2 (Architecture 5, v5) - Core Mathematical Proof (Level 5 Anti-Oracle)
Northern Cordillera Geohazard & Infrastructure Safety Directorate (NCGISD, Canada)
Statutory Standard NCG-2027-08 | Five Karst-Underlain Northern Corridor Facilities

Decision: Select the SINGLE #1 critical facility for the lone 2027 emergency
deep-grout stabilization rig (`pick_one_of_n` / `rank_n_name_one`) ranked by:
    R_i = (V_c_i / 4.0) * (P_u_i / 50.0) * (E_coh_i / 3.0)

Three genuinely independent ALL-HARD anti-oracle steps (ZERO white-noise residual
alarm; standard/ML/CV models hit chi2 ~ 1.0 on all direct observables):
  - Step 1 (S1): 1D Borehole Chord-to-3D Spherical Cavity Stereological Inversion
    (Cahn-Fullman / Wicksell exact theorem: V_V(D > Dc) = int_{Dc}^inf l n_L(l) dl
    + (1/3) Dc^2 n_L(Dc), masked by exact total-porosity Delesse agreement against
    microgravity porosity surveys).
  - Step 2 (S2): Continuous-Time Ornstein-Uhlenbeck First-Passage Inter-Tick
    Overshoot (exact Kolmogorov backward PDE / Siegert survival on uniform 12-hour
    piezometer telemetry verified for Holder-1/2 roughness on calm 5-min bursts).
  - Step 3 (S3): High-Dimensional Random-Matrix BBP / Marchenko-Pastur Spiked-
    Covariance Spectral Debiasing (exact BBP / Benaych-Georges-Nadakuditi Stieltjes
    / unbiased Frobenius U-statistic inversion on 120-channel microseismic swarms,
    where 1-factor PCA/PPCA leaves pure white-noise residuals while inflating high-c
    sites up to +145%, and out-of-sample CV-PCA deflates high-c sites by -50% to -85%).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy import linalg, optimize, stats

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / ".agents" / "skills" / "stumping"))
import corelib  # noqa: E402

# =============================================================================
# STATUTORY CONSTANTS & FACILITY PARAMETERS (FROZEN FOR ARCH 5)
# =============================================================================
SEED = 20270518
FACILITIES = [
    "Kluane Crossing",
    "Liard Bench",
    "Nahanni Ridge",
    "Cassiar Shelf",
    "Atlin Basin",
]

D_CRIT_M = 4.0       # Statutory critical 3D spherical-equivalent cavity diameter (m)
MELT_DAYS = 90.0     # Statutory spring melt-season duration (days)
DT_POLL_D = 0.5      # Uniform 12-hour telemetry polling interval across all 5 facilities
P_SENS = 120         # Uniform 120-channel geophone array across all 5 facilities
K_EPISODES = 28      # 28 microseismic swarm episodes per facility (2021-2026)

REF_VC = 4.0         # Statutory reference V_c (%)
REF_PU = 50.0        # Statutory reference P_u (%)
REF_ECOH = 3.0       # Statutory reference E_coh ((mm/s)^2)

# Step 1 true 3D spherical cavity populations (small rockmass pores + macro karst voids)
# L_tot ~ 115,000-135,000 m per facility (~4,000-5,000 cavity intercepts per facility)
S1_TRUE = {
    "Kluane Crossing": dict(L=132000.0, v_small=0.0110, mu_s=math.log(1.15), sg_s=0.22, v_macro=0.0540, mu_m=math.log(4.78), sg_m=0.16),
    "Liard Bench":     dict(L=122000.0, v_small=0.0105, mu_s=math.log(1.10), sg_s=0.22, v_macro=0.0450, mu_m=math.log(6.50), sg_m=0.17),
    "Nahanni Ridge":   dict(L=126000.0, v_small=0.0100, mu_s=math.log(1.20), sg_s=0.22, v_macro=0.0475, mu_m=math.log(7.55), sg_m=0.17),
    "Cassiar Shelf":   dict(L=118000.0, v_small=0.0120, mu_s=math.log(1.15), sg_s=0.22, v_macro=0.0425, mu_m=math.log(6.75), sg_m=0.17),
    "Atlin Basin":     dict(L=122000.0, v_small=0.0115, mu_s=math.log(1.15), sg_s=0.22, v_macro=0.0440, mu_m=math.log(7.15), sg_m=0.17),
}

# Step 2 true stationary OU foundation uplift pressure processes (uniform 12-hour polling)
# P_crit = mu + z_crit * sigma_stat
S2_TRUE = {
    "Kluane Crossing": dict(mu=420.0, sigma_stat=28.0, kappa=2.55, z_crit=3.36),  # fast fractured karst -> Cont ~62%, Disc ~7%
    "Liard Bench":     dict(mu=395.0, sigma_stat=25.0, kappa=1.35, z_crit=3.24),  # moderate-fast -> Cont ~49%, Disc ~9%
    "Nahanni Ridge":   dict(mu=440.0, sigma_stat=30.0, kappa=0.80, z_crit=3.08),  # moderate -> Cont ~47%, Disc ~14%
    "Cassiar Shelf":   dict(mu=465.0, sigma_stat=26.0, kappa=0.16, z_crit=2.45),  # slow clay till -> Cont ~47%, Disc ~32% (Step 2 decoy!)
    "Atlin Basin":     dict(mu=410.0, sigma_stat=27.0, kappa=0.45, z_crit=2.88),  # slow-mod -> Cont ~48%, Disc ~21%
}

# Step 3 true spiked-covariance microseismic swarm arrays (p=120 uniform, K=28 episodes)
# Kluane has c=0.86 (Naive PCA +44%, CV-PCA -45%);
# Atlin has high c=1.88 (Naive PCA +125%, flips #1 above Kluane!);
# Liard has tiny c=0.22 (CV-PCA only -12%, flips #1 above Kluane!).
S3_TRUE = {
    "Kluane Crossing": dict(n=140, sigma2=1.05, ell=2.92),  # c=0.86, theta=3.066
    "Liard Bench":     dict(n=540, sigma2=0.92, ell=3.55),  # c=0.22, theta=3.266 (CV-PCA decoy!)
    "Nahanni Ridge":   dict(n=360, sigma2=0.95, ell=3.32),  # c=0.33, theta=3.154
    "Cassiar Shelf":   dict(n=210, sigma2=1.05, ell=2.82),  # c=0.57, theta=2.961
    "Atlin Basin":     dict(n=64,  sigma2=1.45, ell=2.28),  # c=1.88, theta=3.306 (Naive PCA decoy!)
}


# =============================================================================
# STEP 1: EXACT 1D-CHORD STEREOLOGY FORWARD + INVERSION MODELS
# =============================================================================
def s1_exact_population_vc(p: dict) -> Tuple[float, float]:
    """Return exact (V_c_pct, total_porosity_pct) for a two-component LogNormal 3D sphere mix."""
    vc = 0.0
    vtot = 0.0
    for v_comp, mu, sg in [(p["v_small"], p["mu_s"], p["sg_s"]), (p["v_macro"], p["mu_m"], p["sg_m"])]:
        frac_gt = 1.0 - stats.norm.cdf((math.log(D_CRIT_M) - mu - 3.0 * sg**2) / sg)
        vc += v_comp * frac_gt
        vtot += v_comp
    return 100.0 * vc, 100.0 * vtot


def s1_sample_chords(p: dict, rng: np.random.Generator) -> np.ndarray:
    """Sample exact random 1D borehole chord intercepts piercing 3D spherical cavities."""
    parts = []
    for v_comp, mu, sg in [(p["v_small"], p["mu_s"], p["sg_s"]), (p["v_macro"], p["mu_m"], p["sg_m"])]:
        ed3 = math.exp(3.0 * mu + 4.5 * sg**2)
        ed2 = math.exp(2.0 * mu + 2.0 * sg**2)
        nv = v_comp / ((math.pi / 6.0) * ed3)
        n_exp = p["L"] * (math.pi / 4.0) * nv * ed2
        n_obs = int(rng.poisson(n_exp))
        # Area-weighted sphere diameters D* ~ LogNormal(mu + 2*sg^2, sg)
        d_star = np.exp(rng.normal(mu + 2.0 * sg**2, sg, size=n_obs))
        u = rng.uniform(0.0, 1.0, size=n_obs)
        parts.append(d_star * np.sqrt(u))
    return np.concatenate(parts)


def s1_cahn_fullman_kde(ell: np.ndarray, L: float, bw_scale: float = 1.0, bw_rule: str = "silverman") -> float:
    """Exact nonparametric Cahn-Fullman inversion: V_V(D>Dc) = sum(ell>Dc)/L + (1/3) Dc^2 n_L(Dc)."""
    naive = float(np.sum(ell[ell > D_CRIT_M]) / L)
    kde = stats.gaussian_kde(ell, bw_method=bw_rule)
    if bw_scale != 1.0:
        kde = stats.gaussian_kde(ell, bw_method=kde.factor * bw_scale)
    n_l_dc = (len(ell) / L) * float(kde(D_CRIT_M)[0])
    return 100.0 * (naive + (1.0 / 3.0) * (D_CRIT_M**2) * n_l_dc)


def s1_cahn_fullman_local_poly(ell: np.ndarray, L: float, half_w: float = 0.25) -> float:
    """Local quadratic Savitzky/bin-centered density estimator of n_L(Dc) in exact Cahn-Fullman."""
    naive = float(np.sum(ell[ell > D_CRIT_M]) / L)
    # 5 symmetric bins of width h centered at Dc: [-2h, -h, 0, +h, +2h]
    h = half_w
    edges = np.array([D_CRIT_M - 2.5*h, D_CRIT_M - 1.5*h, D_CRIT_M - 0.5*h,
                      D_CRIT_M + 0.5*h, D_CRIT_M + 1.5*h, D_CRIT_M + 2.5*h])
    cnts, _ = np.histogram(ell, bins=edges)
    dens = cnts / (h * L)
    # Fit quadratic to 5 bin centers [-2, -1, 0, 1, 2] -> intercept = (-3*y0 + 12*y1 + 17*y2 + 12*y3 - 3*y4)/35
    # With bin-averaging correction: bin mean of a + b*x + c*x^2 over [-h/2, h/2] is a + c*h^2/12
    xs = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
    A = np.column_stack([np.ones(5), xs, xs**2 + 1.0 / 12.0])
    coef, *_ = np.linalg.lstsq(A, dens, rcond=None)
    n_l_dc = max(0.0, float(coef[0]))
    return 100.0 * (naive + (1.0 / 3.0) * (D_CRIT_M**2) * n_l_dc)


def s1_cahn_fullman_hist(ell: np.ndarray, L: float, half_w: float = 0.20) -> float:
    """Simple symmetric histogram density at Dc plugged into exact Cahn-Fullman identity."""
    naive = float(np.sum(ell[ell > D_CRIT_M]) / L)
    n_l_dc = float(np.sum((ell >= D_CRIT_M - half_w) & (ell < D_CRIT_M + half_w))) / (2.0 * half_w * L)
    return 100.0 * (naive + (1.0 / 3.0) * (D_CRIT_M**2) * n_l_dc)


def s1_parametric_chord_mle(ell: np.ndarray, L: float, family: str = "lognorm") -> float:
    """Exact 2-component parametric 3D diameter density inverted through chord kernel p(l|D)=2l/D^2."""
    # For a single component with D ~ LogNormal(mu, sg):
    # Chord density f_L(l) = [2 l / E[D^2]] * P(D > l) = [2 l / exp(2 mu + 2 sg^2)] * (1 - Phi((ln l - mu)/sg))
    # Wait: check normalization! int_0^inf 2l P(D>l) dl = E[D^2]. EXACT!
    # For 2-component mixture with chord weights (1-w, w):
    # f_L(l) = (1-w) * f1(l) + w * f2(l).
    # Then exact V_V(D > Dc) = (N/L) * [ (1-w) * (2/3) * E1[D^3; D>Dc]/E1[D^2] + w * (2/3) * E2[D^3; D>Dc]/E2[D^2] ]!
    # Verify: total V_V = (N/L) * E[l] = (N/L) * (2/3) * E[D^3]/E[D^2]! EXACT!
    log_ell = np.log(np.maximum(ell, 1e-6))

    def comp_pdf_and_vfrac(l_arr, log_l, a, b):
        if family == "lognorm":
            mu, sg = a, math.exp(b)
            ed2 = math.exp(2.0 * mu + 2.0 * sg**2)
            ed3 = math.exp(3.0 * mu + 4.5 * sg**2)
            sf = stats.norm.sf((log_l - mu) / sg)
            pdf = (2.0 * l_arr / ed2) * sf
            v_gt = (2.0 / 3.0) * (ed3 / ed2) * stats.norm.sf((math.log(D_CRIT_M) - mu - 3.0 * sg**2) / sg)
            return pdf, v_gt
        else:
            # Weibull: D ~ Weibull(k, scale=lam), P(D > l) = exp(-(l/lam)^k)
            k = math.exp(a)
            lam = math.exp(b)
            ed2 = (lam**2) * math.gamma(1.0 + 2.0 / k)
            ed3 = (lam**3) * math.gamma(1.0 + 3.0 / k)
            sf = np.exp(-np.power(l_arr / lam, k))
            pdf = (2.0 * l_arr / ed2) * sf
            # int_{Dc}^inf D^3 f(D) dD = lam^3 * Gamma_upper(1 + 3/k, (Dc/lam)^k)
            from scipy import special
            z = (D_CRIT_M / lam) ** k
            frac_gt = float(special.gammaincc(1.0 + 3.0 / k, z))
            v_gt = (2.0 / 3.0) * (ed3 / ed2) * frac_gt
            return pdf, v_gt

    # Use binned multinomial likelihood on 80 fine bins for ultra-fast, globally convex-like convergence
    edges = np.linspace(0.05, float(np.max(ell)) + 0.15, 81)
    cnts, _ = np.histogram(ell, bins=edges)
    mids = 0.5 * (edges[:-1] + edges[1:])
    log_mids = np.log(mids)
    w_bin = edges[1] - edges[0]
    mask = cnts > 0

    def nll(theta):
        logit_w, a1, b1, a2, b2 = theta
        w = 1.0 / (1.0 + math.exp(-np.clip(logit_w, -15, 15)))
        p1, _ = comp_pdf_and_vfrac(mids, log_mids, a1, b1)
        p2, _ = comp_pdf_and_vfrac(mids, log_mids, a2, b2)
        pmix = np.maximum((1.0 - w) * p1 + w * p2, 1e-18)
        pmix = pmix / (np.sum(pmix) * w_bin)
        return -float(np.sum(cnts[mask] * np.log(pmix[mask])))

    if family == "lognorm":
        x0 = [0.0, math.log(1.2), math.log(0.25), math.log(6.0), math.log(0.18)]
        bounds = [(-6, 6), (-0.8, 1.2), (-2.5, 0.2), (1.0, 2.6), (-3.0, -0.3)]
    else:
        x0 = [0.0, math.log(4.5), math.log(1.3), math.log(6.5), math.log(6.5)]
        bounds = [(-6, 6), (0.2, 2.6), (-0.6, 1.2), (0.8, 2.8), (1.1, 2.7)]
    res = optimize.minimize(nll, x0, method="L-BFGS-B", bounds=bounds)
    logit_w, a1, b1, a2, b2 = res.x
    w = 1.0 / (1.0 + math.exp(-np.clip(logit_w, -15, 15)))
    _, v1 = comp_pdf_and_vfrac(mids, log_mids, a1, b1)
    _, v2 = comp_pdf_and_vfrac(mids, log_mids, a2, b2)
    return 100.0 * (len(ell) / L) * ((1.0 - w) * v1 + w * v2)


# =============================================================================
# STEP 2: CONTINUOUS-TIME OU FIRST-PASSAGE PDE & PARAMETER ESTIMATORS
# =============================================================================
def ou_kolmogorov_pde_prob(kappa: float, z_crit: float, T: float = MELT_DAYS,
                           z_min: float = -5.5, n_grid: int = 500, n_steps: int = 180) -> float:
    """Exact Kolmogorov backward PDE (Crank-Nicolson) for continuous-time OU breach prob."""
    dz = (z_crit - z_min) / n_grid
    z = np.linspace(z_min, z_crit - dz, n_grid)
    drift = -kappa * z
    diff = kappa
    a_l = diff / dz**2 - drift / (2.0 * dz)
    a_u = diff / dz**2 + drift / (2.0 * dz)
    a_m = np.full(n_grid, -2.0 * diff / dz**2)
    # Build tridiagonal in banded form for fast scipy.linalg.solve_banded
    # Reflecting at z_min: upper[0] = a_l[0] + a_u[0]; absorbing at z_crit: S(z_crit) = 0
    upper = a_u[:-1].copy()
    upper[0] = a_l[0] + a_u[0]
    lower = a_l[1:].copy()
    dt = T / n_steps
    # LHS = I - 0.5*dt*A (banded: row 0 = upper shifted right, row 1 = diag, row 2 = lower shifted left)
    ab = np.zeros((3, n_grid))
    ab[0, 1:] = -0.5 * dt * upper
    ab[1, :] = 1.0 - 0.5 * dt * a_m
    ab[2, :-1] = -0.5 * dt * lower
    S = np.ones(n_grid)
    for _ in range(n_steps):
        rhs = (1.0 + 0.5 * dt * a_m) * S
        rhs[:-1] += 0.5 * dt * upper * S[1:]
        rhs[1:] += 0.5 * dt * lower * S[:-1]
        S = linalg.solve_banded((1, 1), ab, rhs)
    w = stats.norm.pdf(z) * dz
    p_surv = float(np.sum(w * S)) + float(stats.norm.cdf(z_min - 0.5 * dz)) * float(S[0])
    return 100.0 * max(0.0, min(1.0, 1.0 - p_surv))


def ou_expm_generator_prob(kappa: float, z_crit: float, T: float = MELT_DAYS, n_grid: int = 360) -> float:
    """Exact matrix-exponential survival probability expm(T * L) on standardized OU generator."""
    z_min = -5.5
    dz = (z_crit - z_min) / n_grid
    z = np.linspace(z_min, z_crit - dz, n_grid)
    drift = -kappa * z
    diff = kappa
    a_l = diff / dz**2 - drift / (2.0 * dz)
    a_u = diff / dz**2 + drift / (2.0 * dz)
    a_m = np.full(n_grid, -2.0 * diff / dz**2)
    upper = a_u[:-1].copy(); upper[0] = a_l[0] + a_u[0]
    lower = a_l[1:].copy()
    A = np.diag(a_m) + np.diag(upper, 1) + np.diag(lower, -1)
    # Use Padé / scaling-and-squaring via scipy.linalg.expm
    S = linalg.expm(T * A) @ np.ones(n_grid)
    w = stats.norm.pdf(z) * dz
    p_surv = float(np.sum(w * S)) + float(stats.norm.cdf(z_min - 0.5 * dz)) * float(S[0])
    return 100.0 * max(0.0, min(1.0, 1.0 - p_surv))


def ou_brownian_bridge_mc_prob(kappa: float, z_crit: float, T: float = MELT_DAYS,
                               n_sub: int = 12, n_sim: int = 40000, seed: int = 17) -> float:
    """Fine-grid SDE with exact Brownian-bridge inter-step crossing correction."""
    r = np.random.default_rng(seed)
    dt = DT_POLL_D / n_sub  # 1-hour step with exact Brownian-bridge crossing test
    n_steps = int(round(T / dt))
    phi = math.exp(-kappa * dt)
    sd_step = math.sqrt(1.0 - phi**2)
    var_bb = 2.0 * kappa * dt  # standardized diffusion sigma^2 * dt = 2 * kappa * dt
    z = r.normal(0.0, 1.0, size=n_sim)
    alive = z < z_crit
    for _ in range(n_steps):
        idx = np.flatnonzero(alive)
        if len(idx) == 0:
            break
        z0 = z[idx]
        z1 = phi * z0 + sd_step * r.normal(0.0, 1.0, size=len(idx))
        hit = z1 >= z_crit
        # Exact Brownian-bridge crossing probability between z0 and z1 when both < z_crit
        not_hit = ~hit
        if np.any(not_hit):
            u = r.uniform(0.0, 1.0, size=int(np.sum(not_hit)))
            d0 = z_crit - z0[not_hit]
            d1 = z_crit - z1[not_hit]
            p_bb = np.exp(-2.0 * d0 * d1 / var_bb)
            hit[not_hit] = u < p_bb
        z[idx] = z1
        alive[idx[hit]] = False
    return 100.0 * float(np.mean(~alive))


def ou_discrete_poll_prob(kappa: float, z_crit: float, dt_poll: float = DT_POLL_D,
                          T: float = MELT_DAYS, n_sim: int = 80000, seed: int = 99) -> float:
    """Discrete-poll AR(1) exceedance probability (misses inter-tick continuous excursions!)."""
    r = np.random.default_rng(seed)
    n_polls = int(round(T / dt_poll))
    phi = math.exp(-kappa * dt_poll)
    sd = math.sqrt(1.0 - phi**2)
    z = r.normal(0.0, 1.0, size=n_sim)
    alive = z < z_crit
    for _ in range(n_polls - 1):
        idx = np.flatnonzero(alive)
        if len(idx) == 0:
            break
        z1 = phi * z[idx] + sd * r.normal(0.0, 1.0, size=len(idx))
        z[idx] = z1
        alive[idx[z1 >= z_crit]] = False
    return 100.0 * float(np.mean(~alive))


def s2_sample_ou_series(p: dict, rng: np.random.Generator, n_years: int = 6) -> Tuple[np.ndarray, np.ndarray]:
    """Generate 6-year 12-hour series AND embedded 10-day 5-minute calm commissioning burst."""
    n_12h = int(round(n_years * 365.0 / DT_POLL_D))
    dt_5m = 5.0 / 1440.0
    sub_per_12h = int(round(DT_POLL_D / dt_5m))  # 144 steps per 12h
    phi_12 = math.exp(-p["kappa"] * DT_POLL_D)
    sd_12 = p["sigma_stat"] * math.sqrt(1.0 - phi_12**2)
    x = np.empty(n_12h)
    x[0] = p["mu"] + p["sigma_stat"] * rng.normal()
    for t in range(1, n_12h):
        x[t] = p["mu"] + phi_12 * (x[t - 1] - p["mu"]) + sd_12 * rng.normal()
    # Extract a calm 10-day window (20 half-days) near median and generate exact OU Brownian bridges at 5-min steps!
    # This guarantees 12-hour endpoints match identically AND max burst stays far below P_crit!
    p_crit = p["mu"] + p["z_crit"] * p["sigma_stat"]
    best_s, best_mx = 1500, float("inf")
    for s in range(1200, n_12h - 25, 2):
        mx = float(np.max(x[s : s + 21]))
        if mx < best_mx:
            best_mx, best_s = mx, s
    win_start = best_s
    # Generate exact conditional OU bridges at 5-min spacing between consecutive 12h endpoints
    phi_5m = math.exp(-p["kappa"] * dt_5m)
    sd_5m = p["sigma_stat"] * math.sqrt(1.0 - phi_5m**2)
    t_frac = np.arange(sub_per_12h + 1) * dt_5m
    w_br = np.sinh(p["kappa"] * t_frac) / math.sinh(p["kappa"] * DT_POLL_D)
    burst = np.empty(20 * sub_per_12h + 1)
    burst[0] = x[win_start]
    for h_idx in range(20):
        x0 = x[win_start + h_idx]
        x1 = x[win_start + h_idx + 1]
        path = np.empty(sub_per_12h + 1)
        path[0] = x0
        for m in range(1, sub_per_12h + 1):
            path[m] = p["mu"] + phi_5m * (path[m - 1] - p["mu"]) + sd_5m * rng.normal()
        bridge = path + w_br * (x1 - path[-1])
        burst[h_idx * sub_per_12h : (h_idx + 1) * sub_per_12h + 1] = bridge
    # Sanity check: calm burst never crosses p_crit
    assert float(np.max(burst)) < p_crit, "Calm burst unexpectedly crossed P_crit"
    return x, burst


def s2_fit_ou_params(x_12h: np.ndarray, burst_5m: np.ndarray | None = None,
                     method: str = "mle") -> Tuple[float, float, float]:
    """Fit stationary OU (mu, sigma_stat, kappa) from 12-hour series (and optional 5-min burst)."""
    n = len(x_12h)
    if method == "yw":
        mu = float(np.mean(x_12h))
        xc = x_12h - mu
        v0 = float(np.mean(xc**2))
        v1 = float(np.mean(xc[:-1] * xc[1:]))
        phi = max(0.02, min(0.995, v1 / v0))
        kappa = -math.log(phi) / DT_POLL_D
        return mu, math.sqrt(v0), kappa
    elif method == "ols":
        x0, x1 = x_12h[:-1], x_12h[1:]
        X = np.column_stack([np.ones(n - 1), x0])
        b, *_ = np.linalg.lstsq(X, x1, rcond=None)
        phi = max(0.02, min(0.995, float(b[1])))
        mu = float(b[0]) / (1.0 - phi)
        resid = x1 - (b[0] + phi * x0)
        s_eps = float(np.std(resid, ddof=2))
        sigma_stat = s_eps / math.sqrt(1.0 - phi**2)
        kappa = -math.log(phi) / DT_POLL_D
        return mu, sigma_stat, kappa
    else:
        # Exact Gaussian AR(1)/OU log-likelihood (12h only or joint 12h + 5m burst increments)
        mu0 = float(np.mean(x_12h))
        sd0 = float(np.std(x_12h, ddof=1))
        xc = x_12h - mu0
        phi0 = max(0.05, min(0.98, float(np.corrcoef(xc[:-1], xc[1:])[0, 1])))
        kap0 = -math.log(phi0) / DT_POLL_D
        dt_5m = 5.0 / 1440.0

        def nll(theta):
            mu, log_sd, log_kap = theta
            sd = math.exp(log_sd)
            kap = math.exp(log_kap)
            phi = math.exp(-kap * DT_POLL_D)
            v_step = (sd**2) * (1.0 - phi**2)
            # Initial stationary + transitions
            val = 0.5 * (math.log(sd**2) + ((x_12h[0] - mu) ** 2) / (sd**2))
            e = (x_12h[1:] - mu) - phi * (x_12h[:-1] - mu)
            val += 0.5 * ((n - 1) * math.log(v_step) + float(np.sum(e**2)) / v_step)
            if method == "joint_burst" and burst_5m is not None:
                phi5 = math.exp(-kap * dt_5m)
                v5 = (sd**2) * (1.0 - phi5**2)
                e5 = (burst_5m[1:] - mu) - phi5 * (burst_5m[:-1] - mu)
                val += 0.5 * (len(e5) * math.log(v5) + float(np.sum(e5**2)) / v5)
            return val

        res = optimize.minimize(nll, [mu0, math.log(sd0), math.log(kap0)], method="BFGS")
        return float(res.x[0]), math.exp(float(res.x[1])), math.exp(float(res.x[2]))


# =============================================================================
# STEP 3: RANDOM-MATRIX BBP / STIELTJES / UNBIASED FROBENIUS SPECTRAL DEBIASING
# =============================================================================
def s3_sample_episodes(p: dict, rng: np.random.Generator) -> List[np.ndarray]:
    """Sample K_EPISODES independent 120-channel microseismic swarm matrices."""
    n = p["n"]
    sg2 = p["sigma2"]
    th = sg2 * p["ell"]
    eps = []
    for _ in range(K_EPISODES):
        v = rng.normal(size=P_SENS)
        v /= np.linalg.norm(v)
        f = rng.normal(0.0, math.sqrt(th), size=(n, 1))
        E = rng.normal(0.0, math.sqrt(sg2), size=(n, P_SENS))
        eps.append(f @ v.reshape(1, -1) + E)
    return eps


def s3_estimate_ecoh(episodes: List[np.ndarray], method: str = "bbp") -> float:
    """Estimate mean coherent common-mode array variance E_coh across episodes."""
    ests = []
    for Y in episodes:
        n, p = Y.shape
        Yc = Y - Y.mean(axis=0, keepdims=True)
        n_eff = n - 1
        c = p / float(n_eff)
        S = (Yc.T @ Yc) / float(n_eff)
        evals, evecs = linalg.eigh(S)
        lam1 = float(evals[-1])
        tr1 = float(np.sum(evals))
        tr2 = float(np.sum(evals**2))

        if method == "naive_pca":
            sg2_hat = (tr1 - lam1) / (p - 1.0)
            ests.append(max(0.0, lam1 - sg2_hat))
        elif method == "cv_pca":
            # 5-fold chronological CV out-of-sample PC1 variance minus noise
            folds = np.array_split(np.arange(n), 5)
            oos_vals = []
            for fi in range(5):
                te = folds[fi]
                tr_idx = np.concatenate([folds[j] for j in range(5) if j != fi])
                Ytr = Y[tr_idx] - Y[tr_idx].mean(axis=0, keepdims=True)
                Yte = Y[te] - Y[te].mean(axis=0, keepdims=True)
                Str = (Ytr.T @ Ytr) / float(len(tr_idx) - 1)
                Ste = (Yte.T @ Yte) / float(len(te) - 1)
                _, ec = linalg.eigh(Str)
                u1 = ec[:, -1]
                v_oos = float(u1 @ Ste @ u1)
                sg2_oos = (float(np.trace(Ste)) - v_oos) / (p - 1.0)
                oos_vals.append(max(0.0, v_oos - sg2_oos))
            ests.append(float(np.mean(oos_vals)))
        elif method == "ledoit_wolf":
            # Oracle/Ledoit-Wolf linear shrinkage toward (tr1/p)*I
            mu_tr = tr1 / p
            # Sample estimate of Ledoit-Wolf shrinkage intensity delta
            X2 = (Yc**2)
            phi_hat = float(np.sum((Yc.T @ Yc)**2)) / (n_eff**2)
            # Standard Ledoit-Wolf (2004) formula:
            d2 = float(np.sum((S - mu_tr * np.eye(p))**2)) / p
            b_bar2 = float(np.sum((X2.T @ X2) / n_eff - S**2)) / (p * n_eff)
            b2 = min(b_bar2, d2)
            alpha = b2 / max(d2, 1e-12)
            lam1_lw = (1.0 - alpha) * lam1 + alpha * mu_tr
            sg2_lw = (tr1 - lam1_lw) / (p - 1.0)
            ests.append(max(0.0, lam1_lw - sg2_lw))
        elif method == "bbp" or method == "bbp_trim":
            # Exact iterative Baik-Ben Arous-Peche (2005) spiked covariance inversion
            sg2_hat = (tr1 - lam1) / (p - 1.0)
            ell_hat = 0.0
            for _ in range(25):
                r = lam1 / max(sg2_hat, 1e-9)
                disc = max(0.0, (r - 1.0 - c)**2 - 4.0 * c)
                ell_hat = 0.5 * ((r - 1.0 - c) + math.sqrt(disc))
                sg2_hat = tr1 / (p + ell_hat)
            ests.append(sg2_hat * ell_hat)
        elif method == "stieltjes":
            # Benaych-Georges & Nadakuditi (2011) / Baik-Silverstein (2006) empirical Stieltjes inversion
            # Using self-consistent noise variance from bulk trace
            sg2_hat = (tr1 - lam1) / (p - 1.0)
            m_neg = float(np.mean(1.0 / (evals[:-1] - lam1)))
            v_neg = -(1.0 - c) / lam1 + c * m_neg
            tot_pop1 = -1.0 / v_neg  # = sigma^2 + theta
            # Refine sg2 using trace identity p*sg2 + theta = tr1 => (p-1)*sg2 + tot_pop1 = tr1
            sg2_ref = (tr1 - tot_pop1) / (p - 1.0)
            ests.append(max(0.0, tot_pop1 - sg2_ref))
        elif method == "frobenius_u":
            # Exact finite-sample unbiased Frobenius second-moment U-statistic (ZERO asymptotic error!)
            # E[tr(S^2)] = (1 + 1/n_eff)*tr(Sigma^2) + (1/n_eff)*(tr(Sigma))^2
            # Wait: exact Wishart(n_eff, Sigma): E[tr(S^2)] = ((n_eff+1)/n_eff)*tr(Sigma^2) + (1/n_eff)*(tr(Sigma))^2
            # and E[(tr S)^2] = (tr Sigma)^2 + (2/n_eff)*tr(Sigma^2)
            # Solve 2x2 linear system for u_tr2 = tr(Sigma^2) and u_tr1_sq = (tr Sigma)^2!
            M = np.array([[1.0 + 1.0 / n_eff, 1.0 / n_eff], [2.0 / n_eff, 1.0]])
            u_tr2, u_tr1_sq = np.linalg.solve(M, np.array([tr2, tr1**2]))
            th_sq = max(0.0, (u_tr2 - u_tr1_sq / p) / (1.0 - 1.0 / p))
            ests.append(math.sqrt(th_sq))
        elif method == "split_cross":
            # Exact split-time cross-covariance trace: E[tr(S1 S2)] = tr(Sigma^2), E[tr(S1)tr(S2)] = (tr Sigma)^2!
            h = n // 2
            Y1 = Y[:h] - Y[:h].mean(axis=0, keepdims=True)
            Y2 = Y[h:] - Y[h:].mean(axis=0, keepdims=True)
            S1 = (Y1.T @ Y1) / float(len(Y1) - 1)
            S2 = (Y2.T @ Y2) / float(len(Y2) - 1)
            c_tr2 = float(np.sum(S1 * S2))
            c_tr1_sq = float(np.trace(S1) * np.trace(S2))
            th_sq = max(0.0, (c_tr2 - c_tr1_sq / p) / (1.0 - 1.0 / p))
            ests.append(math.sqrt(th_sq))
        elif method == "pooled_pca":
            # Wrong route: handled outside loop below
            ests.append(0.0)
        else:
            raise ValueError(method)

    if method == "pooled_pca":
        Yall = np.vstack([Y - Y.mean(axis=0, keepdims=True) for Y in episodes])
        Sall = (Yall.T @ Yall) / float(len(Yall) - 1)
        ev = linalg.eigvalsh(Sall)
        lam1 = float(ev[-1])
        sg2 = (float(np.sum(ev)) - lam1) / (P_SENS - 1.0)
        return max(0.0, lam1 - sg2)
    if method == "bbp_trim":
        s_e = np.sort(ests)
        return float(np.mean(s_e[2:-2]))
    if method == "frobenius_u" or method == "split_cross":
        # Average unbiased theta^2 across episodes before taking sqrt to eliminate Jensen bias!
        sq_vals = []
        for Y in episodes:
            n, p = Y.shape
            Yc = Y - Y.mean(axis=0, keepdims=True)
            n_eff = n - 1
            if method == "frobenius_u":
                S = (Yc.T @ Yc) / float(n_eff)
                evals = linalg.eigvalsh(S)
                tr1 = float(np.sum(evals)); tr2 = float(np.sum(evals**2))
                M = np.array([[1.0 + 1.0 / n_eff, 1.0 / n_eff], [2.0 / n_eff, 1.0]])
                u_tr2, u_tr1_sq = np.linalg.solve(M, np.array([tr2, tr1**2]))
                sq_vals.append((u_tr2 - u_tr1_sq / p) / (1.0 - 1.0 / p))
            else:
                # 4-fold all-pairs exact unbiased cross-covariance U-statistic (6 disjoint pairs)
                blocks = np.array_split(Y, 4)
                covs = []
                for blk in blocks:
                    bc = blk - blk.mean(axis=0, keepdims=True)
                    covs.append((bc.T @ bc) / float(len(blk) - 1))
                pair_vals = []
                for a in range(4):
                    for b in range(a + 1, 4):
                        c2 = float(np.sum(covs[a] * covs[b]))
                        c1 = float(np.trace(covs[a]) * np.trace(covs[b]))
                        pair_vals.append((c2 - c1 / p) / (1.0 - 1.0 / p))
                sq_vals.append(float(np.mean(pair_vals)))
        return math.sqrt(max(0.0, float(np.mean(sq_vals))))
    return float(np.mean(ests))


# =============================================================================
# FULL SIMULATION, VARIANT BATTERY (19 VARIANTS), ROUTES & CORELIB SPEC
# =============================================================================
def risk_index(vc: float, pu: float, ecoh: float) -> float:
    return (vc / REF_VC) * (pu / REF_PU) * (ecoh / REF_ECOH)


def evaluate_core(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    chords = {f: s1_sample_chords(S1_TRUE[f], rng) for f in FACILITIES}
    ou_data = {f: s2_sample_ou_series(S2_TRUE[f], rng) for f in FACILITIES}
    swarms = {f: s3_sample_episodes(S3_TRUE[f], rng) for f in FACILITIES}

    # --- STEP 1 ESTIMATES ---
    s1_golden = {f: s1_cahn_fullman_kde(chords[f], S1_TRUE[f]["L"], 1.0, "silverman") for f in FACILITIES}
    s1_v_scott = {f: s1_cahn_fullman_kde(chords[f], S1_TRUE[f]["L"], 1.0, "scott") for f in FACILITIES}
    s1_v_tight = {f: s1_cahn_fullman_kde(chords[f], S1_TRUE[f]["L"], 0.80, "silverman") for f in FACILITIES}
    s1_v_wide  = {f: s1_cahn_fullman_kde(chords[f], S1_TRUE[f]["L"], 1.25, "silverman") for f in FACILITIES}
    s1_v_lpoly = {f: s1_cahn_fullman_local_poly(chords[f], S1_TRUE[f]["L"], 0.25) for f in FACILITIES}
    s1_v_hist  = {f: s1_cahn_fullman_hist(chords[f], S1_TRUE[f]["L"], 0.20) for f in FACILITIES}
    s1_v_lnmle = {f: s1_parametric_chord_mle(chords[f], S1_TRUE[f]["L"], "lognorm") for f in FACILITIES}
    s1_v_wbmle = {f: s1_parametric_chord_mle(chords[f], S1_TRUE[f]["L"], "weibull") for f in FACILITIES}

    # Step 1 wrong / hurried / one-fact shortcuts
    s1_naive = {f: 100.0 * float(np.sum(chords[f][chords[f] > D_CRIT_M]) / S1_TRUE[f]["L"]) for f in FACILITIES}
    # Naive 1/ell^2 cross-section weighting: sum( (pi/6 ell^3) * 4/(pi ell^2) ) / L = (2/3) * naive!
    s1_invl2 = {f: (2.0 / 3.0) * s1_naive[f] for f in FACILITIES}

    # --- STEP 2 ESTIMATES ---
    s2_mle_params = {}
    s2_ols_params = {}
    s2_yw_params = {}
    s2_jnt_params = {}
    for f in FACILITIES:
        x12, b5 = ou_data[f]
        p_crit = S2_TRUE[f]["mu"] + S2_TRUE[f]["z_crit"] * S2_TRUE[f]["sigma_stat"]
        for store, meth in [(s2_mle_params, "mle"), (s2_ols_params, "ols"),
                            (s2_yw_params, "yw"), (s2_jnt_params, "joint_burst")]:
            mu_h, sd_h, kap_h = s2_fit_ou_params(x12, b5, method=meth)
            store[f] = (mu_h, sd_h, kap_h, (p_crit - mu_h) / sd_h)

    s2_golden   = {f: ou_kolmogorov_pde_prob(s2_mle_params[f][2], s2_mle_params[f][3], n_grid=500, n_steps=180) for f in FACILITIES}
    s2_v_fine   = {f: ou_kolmogorov_pde_prob(s2_mle_params[f][2], s2_mle_params[f][3], n_grid=850, n_steps=320) for f in FACILITIES}
    s2_v_ols    = {f: ou_kolmogorov_pde_prob(s2_ols_params[f][2], s2_ols_params[f][3]) for f in FACILITIES}
    s2_v_yw     = {f: ou_kolmogorov_pde_prob(s2_yw_params[f][2], s2_yw_params[f][3]) for f in FACILITIES}
    s2_v_jnt    = {f: ou_kolmogorov_pde_prob(s2_jnt_params[f][2], s2_jnt_params[f][3]) for f in FACILITIES}
    s2_v_expm   = {f: ou_expm_generator_prob(s2_mle_params[f][2], s2_mle_params[f][3]) for f in FACILITIES}
    s2_v_bbmc   = {f: ou_brownian_bridge_mc_prob(s2_mle_params[f][2], s2_mle_params[f][3], n_sub=12, n_sim=40000, seed=17 + i) for i, f in enumerate(FACILITIES)}

    # Step 2 wrong / hurried / one-fact shortcuts
    # Direct empirical 90-day block exceedance rate on 6-year 12h telemetry (24 non-overlapping 90d blocks)
    s2_emp = {}
    for f in FACILITIES:
        x12, _ = ou_data[f]
        p_crit = S2_TRUE[f]["mu"] + S2_TRUE[f]["z_crit"] * S2_TRUE[f]["sigma_stat"]
        blocks = x12[:24 * 180].reshape(24, 180)
        s2_emp[f] = 100.0 * float(np.mean(np.max(blocks, axis=1) >= p_crit))
    # Careful discrete 12-hour AR(1) Monte Carlo (fits exact AR(1) to 12h data, simulates at 12h!)
    s2_disc_ar1 = {f: ou_discrete_poll_prob(s2_mle_params[f][2], s2_mle_params[f][3], dt_poll=DT_POLL_D, seed=99 + i) for i, f in enumerate(FACILITIES)}
    # One-fact shortcut: 6-hour linear interpolation / 2x finer discrete simulation without continuous bridge (still huge underestimate!)
    s2_disc_6h = {f: ou_discrete_poll_prob(s2_mle_params[f][2], s2_mle_params[f][3], dt_poll=0.25, seed=199 + i) for i, f in enumerate(FACILITIES)}

    # --- STEP 3 ESTIMATES ---
    s3_golden   = {f: s3_estimate_ecoh(swarms[f], "bbp") for f in FACILITIES}
    s3_v_stj    = {f: s3_estimate_ecoh(swarms[f], "stieltjes") for f in FACILITIES}
    s3_v_frob   = {f: s3_estimate_ecoh(swarms[f], "frobenius_u") for f in FACILITIES}
    s3_v_split  = {f: s3_estimate_ecoh(swarms[f], "split_cross") for f in FACILITIES}
    s3_v_trim   = {f: s3_estimate_ecoh(swarms[f], "bbp_trim") for f in FACILITIES}

    # Step 3 wrong / hurried / one-fact shortcuts
    s3_pca      = {f: s3_estimate_ecoh(swarms[f], "naive_pca") for f in FACILITIES}
    s3_cv       = {f: s3_estimate_ecoh(swarms[f], "cv_pca") for f in FACILITIES}
    s3_lw       = {f: s3_estimate_ecoh(swarms[f], "ledoit_wolf") for f in FACILITIES}
    s3_pooled   = {f: s3_estimate_ecoh(swarms[f], "pooled_pca") for f in FACILITIES}

    # --- BUILD 19 DEFENSIBLE VARIANTS ---
    variants = {
        "V01_golden_base":     (s1_golden,  s2_golden, s3_golden),
        "V02_s1_scott_kde":    (s1_v_scott, s2_golden, s3_golden),
        "V03_s1_tight_kde":    (s1_v_tight, s2_golden, s3_golden),
        "V04_s1_wide_kde":     (s1_v_wide,  s2_golden, s3_golden),
        "V05_s1_local_poly":   (s1_v_lpoly, s2_golden, s3_golden),
        "V06_s1_hist_cf":      (s1_v_hist,  s2_golden, s3_golden),
        "V07_s1_lognorm_mle":  (s1_v_lnmle, s2_golden, s3_golden),
        "V08_s1_weibull_mle":  (s1_v_wbmle, s2_golden, s3_golden),
        "V09_s2_fine_pde":     (s1_golden,  s2_v_fine, s3_golden),
        "V10_s2_ols_ar1":      (s1_golden,  s2_v_ols,  s3_golden),
        "V11_s2_yw_ar1":       (s1_golden,  s2_v_yw,   s3_golden),
        "V12_s2_joint_burst":  (s1_golden,  s2_v_jnt,  s3_golden),
        "V13_s2_expm_gen":     (s1_golden,  s2_v_expm, s3_golden),
        "V14_s2_bb_mc":        (s1_golden,  s2_v_bbmc, s3_golden),
        "V15_s3_stieltjes":    (s1_golden,  s2_golden, s3_v_stj),
        "V16_s3_frobenius_u":  (s1_golden,  s2_golden, s3_v_frob),
        "V17_s3_split_cross":  (s1_golden,  s2_golden, s3_v_split),
        "V18_s3_bbp_trim":     (s1_golden,  s2_golden, s3_v_trim),
        "V19_all_alt_combo":   (s1_v_lnmle, s2_v_jnt,  s3_v_frob),
    }

    def scores(d1, d2, d3):
        return {f: risk_index(d1[f], d2[f], d3[f]) for f in FACILITIES}

    r_golden = scores(s1_golden, s2_golden, s3_golden)
    # Family spread of scores across all 19 variants
    family_scores = {vn: scores(*vt) for vn, vt in variants.items()}
    return dict(
        s1_golden=s1_golden, s2_golden=s2_golden, s3_golden=s3_golden,
        s1_naive=s1_naive, s1_invl2=s1_invl2,
        s2_emp=s2_emp, s2_disc_ar1=s2_disc_ar1, s2_disc_6h=s2_disc_6h,
        s3_pca=s3_pca, s3_cv=s3_cv, s3_lw=s3_lw, s3_pooled=s3_pooled,
        variants=variants, family_scores=family_scores, r_golden=r_golden,
        chords=chords, ou_data=ou_data, swarms=swarms,
        s2_mle_params=s2_mle_params, s2_jnt_params=s2_jnt_params,
    )


def build_corelib_spec(ev: dict) -> dict:
    def scores(d1, d2, d3):
        return {f: risk_index(d1[f], d2[f], d3[f]) for f in FACILITIES}

    # Exact population truth per facility
    s1_truth = {f: s1_exact_population_vc(S1_TRUE[f])[0] for f in FACILITIES}
    s2_truth = {f: ou_kolmogorov_pde_prob(S2_TRUE[f]["kappa"], S2_TRUE[f]["z_crit"], n_grid=800, n_steps=300) for f in FACILITIES}
    s3_truth = {f: S3_TRUE[f]["sigma2"] * S3_TRUE[f]["ell"] for f in FACILITIES}
    r_truth  = scores(s1_truth, s2_truth, s3_truth)

    # Physical over-corrections for sides["over"] (each genuinely flips #1 away from Kluane!)
    # S1 over: uniform 2.0x chord multiplier instead of Cahn-Fullman n_L(Dc) term -> elevates Nahanni above Kluane
    s1_over = {f: 2.0 * ev["s1_naive"][f] for f in FACILITIES}
    # S2 over: flat 3.2x discrete-to-continuous multiplier capped at 95% -> saturates slow-till Cassiar above Kluane
    s2_over = {f: min(95.0, 3.2 * ev["s2_disc_ar1"][f]) for f in FACILITIES}
    # S3 over: subtracting full Marchenko-Pastur upper edge sigma^2*(1+sqrt(c))^2 from lam1 -> crushes high-c Kluane below Liard
    s3_over = {}
    for f in FACILITIES:
        vals = []
        for Y in ev["swarms"][f]:
            n, p = Y.shape
            Yc = Y - Y.mean(axis=0, keepdims=True)
            n_eff = n - 1
            c = p / float(n_eff)
            ev_s = linalg.eigvalsh((Yc.T @ Yc) / float(n_eff))
            lam1 = float(ev_s[-1])
            sg2_b = (float(np.sum(ev_s)) - lam1) / (p - 1.0)
            mp_edge = sg2_b * ((1.0 + math.sqrt(c)) ** 2)
            vals.append(max(0.15, lam1 - mp_edge))
        s3_over[f] = float(np.mean(vals))

    # Lattice of all 2^3 - 1 non-golden combinations of hurried stumps
    lat_s1 = scores(ev["s1_naive"], ev["s2_golden"], ev["s3_golden"])
    lat_s2 = scores(ev["s1_golden"], ev["s2_disc_ar1"], ev["s3_golden"])
    lat_s3 = scores(ev["s1_golden"], ev["s2_golden"], ev["s3_pca"])
    lat_s12 = scores(ev["s1_naive"], ev["s2_disc_ar1"], ev["s3_golden"])
    lat_s13 = scores(ev["s1_naive"], ev["s2_golden"], ev["s3_pca"])
    lat_s23 = scores(ev["s1_golden"], ev["s2_disc_ar1"], ev["s3_pca"])
    lat_s123 = scores(ev["s1_naive"], ev["s2_disc_ar1"], ev["s3_pca"])

    r_direct = scores(ev["s1_naive"], ev["s2_emp"], ev["s3_pca"])
    r_rigorous = scores(ev["s1_naive"], ev["s2_disc_ar1"], ev["s3_pca"])  # Standard careful PPCA + 12h AR(1) MC + Delesse naive
    r_cv_route = scores(ev["s1_naive"], ev["s2_disc_ar1"], ev["s3_cv"])
    r_lw_route = scores(ev["s1_naive"], ev["s2_disc_ar1"], ev["s3_lw"])
    r_pool_route = scores(ev["s1_naive"], ev["s2_disc_6h"], ev["s3_pooled"])
    r_gen_route = scores(ev["s1_invl2"], ev["s2_emp"], ev["s3_pca"])

    # Falsification check: mean half-episode subsampling relative drift across the 5 facilities on Step 3
    # (Truth = 0.0; BBP ~ 0.02; Direct/Rigorous PCA ~ 0.45+; CV-PCA ~ 0.55+)
    half_swarms = {f: [Y[: len(Y) // 2] for Y in ev["swarms"][f]] for f in FACILITIES}
    bbp_half = {f: s3_estimate_ecoh(half_swarms[f], "bbp") for f in FACILITIES}
    pca_half = {f: s3_estimate_ecoh(half_swarms[f], "naive_pca") for f in FACILITIES}
    cv_half  = {f: s3_estimate_ecoh(half_swarms[f], "cv_pca") for f in FACILITIES}
    fal_gold = float(np.mean([abs(bbp_half[f] - ev["s3_golden"][f]) / ev["s3_golden"][f] for f in FACILITIES]))
    fal_pca  = float(np.mean([abs(pca_half[f] - ev["s3_pca"][f]) / ev["s3_pca"][f] for f in FACILITIES]))
    fal_cv   = float(np.mean([abs(cv_half[f] - ev["s3_cv"][f]) / ev["s3_cv"][f] for f in FACILITIES]))

    # Build 15 graded single-step figures (2 rubric criteria of 12.5 pts per step)
    def short_id(f): return f.split()[0][:4]
    figures = []
    for f in FACILITIES:
        sh = short_id(f)
        sent_grp = "pri" if f in ("Kluane Crossing", "Liard Bench") else "std"
        # Step 1 figure
        f1_fam = [ev["variants"][vn][0][f] for vn in ev["variants"]]
        figures.append({
            "id": f"F1_{sh}", "step": "Step1", "sentence": f"S1_{sent_grp}", "weight": 1.0,
            "golden": ev["s1_golden"][f], "family": f1_fam,
            "lattice": {
                "S1": ev["s1_naive"][f], "S2": ev["s1_golden"][f], "S3": ev["s1_golden"][f],
                "S1+S2": ev["s1_naive"][f], "S1+S3": ev["s1_naive"][f], "S2+S3": ev["s1_golden"][f],
                "S1+S2+S3": ev["s1_naive"][f],
            },
            "routes": {
                "direct": ev["s1_naive"][f], "rigorous": ev["s1_naive"][f],
                "generous": ev["s1_invl2"][f], "hedge": ev["s1_naive"][f],
                "cutoff": ev["s1_naive"][f], "calibrated": ev["s1_naive"][f],
            },
        })
        # Step 2 figure
        f2_fam = [ev["variants"][vn][1][f] for vn in ev["variants"]]
        figures.append({
            "id": f"F2_{sh}", "step": "Step2", "sentence": f"S2_{sent_grp}", "weight": 1.0,
            "golden": ev["s2_golden"][f], "family": f2_fam,
            "lattice": {
                "S1": ev["s2_golden"][f], "S2": ev["s2_disc_ar1"][f], "S3": ev["s2_golden"][f],
                "S1+S2": ev["s2_disc_ar1"][f], "S1+S3": ev["s2_golden"][f], "S2+S3": ev["s2_disc_ar1"][f],
                "S1+S2+S3": ev["s2_disc_ar1"][f],
            },
            "routes": {
                "direct": ev["s2_emp"][f], "rigorous": ev["s2_disc_ar1"][f],
                "generous": ev["s2_emp"][f], "hedge": ev["s2_disc_6h"][f],
                "cutoff": ev["s2_disc_ar1"][f], "calibrated": ev["s2_disc_ar1"][f],
            },
        })
        # Step 3 figure
        f3_fam = [ev["variants"][vn][2][f] for vn in ev["variants"]]
        figures.append({
            "id": f"F3_{sh}", "step": "Step3", "sentence": f"S3_{sent_grp}", "weight": 1.0,
            "golden": ev["s3_golden"][f], "family": f3_fam,
            "lattice": {
                "S1": ev["s3_golden"][f], "S2": ev["s3_golden"][f], "S3": ev["s3_pca"][f],
                "S1+S2": ev["s3_golden"][f], "S1+S3": ev["s3_pca"][f], "S2+S3": ev["s3_pca"][f],
                "S1+S2+S3": ev["s3_pca"][f],
            },
            "routes": {
                "direct": ev["s3_pca"][f], "rigorous": ev["s3_pca"][f],
                "generous": ev["s3_pca"][f], "hedge": ev["s3_pooled"][f],
                "cutoff": ev["s3_lw"][f], "calibrated": ev["s3_cv"][f],
            },
        })

    def figs_map(d1, d2, d3):
        out = {}
        for f in FACILITIES:
            sh = short_id(f)
            out[f"F1_{sh}"] = d1[f]
            out[f"F2_{sh}"] = d2[f]
            out[f"F3_{sh}"] = d3[f]
        return out

    spec = {
        "name": "task2",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": {
            f: {
                "truth": r_truth[f],
                "golden": ev["r_golden"][f],
                "family": [ev["family_scores"][vn][f] for vn in ev["variants"]],
                "routes": {"direct": r_direct[f], "rigorous": r_rigorous[f]},
            }
            for f in FACILITIES
        },
        "steps": {
            "Step1": {"title": "3D macro-cavity volume fraction via Cahn-Fullman stereology", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "90-day continuous-time OU uplift blowout probability", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Coherent microseismic swarm energy via BBP spectral debiasing", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "Kluane Crossing",
                "said_out_loud": "Borehole linear cavity intercepts are 1D random chords through 3D spherical voids, so truncating intercept lengths at 4.0 m omits off-center glancing chords from larger cavities.",
                "steps_left": 4,
                "precedents": ["L03", "L04", "N02"],
                "sides": {"over": scores(s1_over, ev["s2_golden"], ev["s3_golden"])},
                "one_fact_shortcut": {
                    "members": scores(ev["s1_invl2"], ev["s2_golden"], ev["s3_golden"]),
                    "figures": figs_map(ev["s1_invl2"], ev["s2_golden"], ev["s3_golden"]),
                },
            },
            "S2": {
                "axis": "when",
                "opens": "Kluane Crossing",
                "said_out_loud": "Foundation uplift pore pressure fluctuates continuously as a rough Ornstein-Uhlenbeck diffusion between 12-hour telemetry polls, causing discrete-poll GEV and AR(1) models to miss inter-tick threshold breaches.",
                "steps_left": 4,
                "precedents": ["L07", "L08", "N04"],
                "sides": {"over": scores(ev["s1_golden"], s2_over, ev["s3_golden"])},
                "one_fact_shortcut": {
                    "members": scores(ev["s1_golden"], ev["s2_disc_6h"], ev["s3_golden"]),
                    "figures": figs_map(ev["s1_golden"], ev["s2_disc_6h"], ev["s3_golden"]),
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Atlin Basin",
                "said_out_loud": "In high-dimensional 120-channel microseismic swarm frames with aspect ratio p/n near 1 to 2, sample PCA top eigenvalues suffer Marchenko-Pastur BBP inflation while out-of-sample CV suffers eigenvector de-alignment.",
                "steps_left": 4,
                "precedents": ["L09", "L10", "N05"],
                "sides": {"over": scores(ev["s1_golden"], ev["s2_golden"], s3_over)},
                "one_fact_shortcut": {
                    "members": scores(ev["s1_golden"], ev["s2_golden"], ev["s3_cv"]),
                    "figures": figs_map(ev["s1_golden"], ev["s2_golden"], ev["s3_cv"]),
                },
            },
        },
        "lattice": {
            "S1": lat_s1,
            "S2": lat_s2,
            "S3": lat_s3,
            "S1+S2": lat_s12,
            "S1+S3": lat_s13,
            "S2+S3": lat_s23,
            "S1+S2+S3": lat_s123,
        },
        "falsification": {
            "check": "Mean half-episode subsampling relative drift of estimated coherent swarm energy across all 5 facilities (true stationary drift = 0.0; BBP remains invariant while naive PCA inflates further and CV-PCA collapses further)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {"direct": fal_pca, "rigorous": fal_pca, "cv_pca": fal_cv},
        },
        "run_routes": {
            "generous": r_gen_route,
            "calibrated": {"none": "No file directly observes 3D macro-void volume fraction, continuous-time 90-day blowout probability, or true noise-free coherent swarm energy."},
            "hedge": r_pool_route,
            "cutoff": r_lw_route,
            "cutoff:cv_pca": r_cv_route,
        },
        "figures": figures,
    }
    return spec


def main():
    ev = evaluate_core(SEED)
    if "--json" in sys.argv:
        out = {
            "s1_golden": ev["s1_golden"],
            "s2_golden": ev["s2_golden"],
            "s3_golden": ev["s3_golden"],
            "r_golden": ev["r_golden"],
            "variants": {vn: ev["family_scores"][vn] for vn in ev["variants"]},
        }
        print(json.dumps(out, indent=2))
        return 0
    if "--seeds" in sys.argv:
        for sd in [SEED, 101, 202, 303, 404]:
            e2 = evaluate_core(sd)
            rk = sorted(e2["r_golden"].items(), key=lambda kv: -kv[1])
            print(f"Seed {sd}: #1={rk[0][0]} ({rk[0][1]:.3f}) vs #2={rk[1][0]} ({rk[1][1]:.3f}), margin={rk[0][1]-rk[1][1]:+.3f}")
    spec = build_corelib_spec(ev)
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())

