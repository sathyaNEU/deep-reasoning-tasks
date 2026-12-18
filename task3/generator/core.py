#!/usr/bin/env python3
"""task3/generator/core.py -- Architecture 2 (v2) Level 5 mathematical-statistics core proof
(Alderbrook Statistical Computing Lab).

Domain: General Statistics & Data Science (regression-classification-model-diagnostics)
Objective: Forecasting & Predictive Modeling
Combination structure: policy_dial_or_rule_optimization (non-additive multiplicative product feeding
discrete SLA provisioning tier dial):
  E_m^Q3 (USD thousands) = P_m^surge (dimless prob) * L_m^excess (USD thousands / incident) * N_m^shift (incidents)

Three genuinely independent ALL-HARD mathematical-statistics steps (25 / 25 / 25 + 15 REC + 10 IF = 100):
  Step 1 (S1, axis=when):    Mixed causal-noncausal MAR(1,1) multi-step predictive density (Lanne-Saikkonen 2011;
                             Gourieroux-Jasiak 2016) vs causal AR(2), AR(2)-t, and AR(2)-GARCH(1,1)-t.
                             (Kept and hardened from Arch 1, where it held 0/25 undefeated against Platform Run 1.)
  Step 2 (S2, axis=against): Compound-Poisson characteristic-function / Panjer-FFT de-compounding of unobserved-count
                             shift recovery settlements for per-incident excess SLA cost E[max(X - d_m, 0)] vs
                             shift-average excess, Tweedie / 1-component CP-Gamma, CP-LogNormal, CP-InverseGaussian,
                             and unregularized empirical-CF Fourier inversion.
  Step 3 (S3, axis=what):    Invariant-subspace generalized label shift (MANOVA nullspace S_E v = lambda S_W v
                             projection + calibrated MLLS EM) on 8D orthogonally rotated multi-environment features
                             vs raw-8D source classifiers, Arch-1 R29 reflex (scratch LDA + Saerens EM on raw 8D X),
                             covariate-shift importance weighting, standard PCA + EM, and univariate column-drift drops.
"""
import itertools
import math
import os
import sys

import numpy as np
from scipy import linalg, optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".agents", "skills", "stumping"))
import corelib  # noqa: E402

PIPELINES = ("Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream")
TIER_LINES = [180.0, 420.0]  # USD thousands: Tier 1 <180, Tier 2 [180, 420), Tier 3 >=420
SEVERITY_WEIGHTS = np.array([0.0, 0.25, 1.0, 3.5], dtype=float)

# ---------------------------------------------------------------------------
# STEP 1: Mixed Causal-Noncausal MAR(1,1) World + Estimators (Kept & Hardened)
# ---------------------------------------------------------------------------

S1_PARAMS = {
    # Pulse-Nowcast: strong noncausal anticipatory ramp -> causal AR(2)/AR(2)-t/GARCH-t underestimate P_surge (-45%)
    "Pulse-Nowcast": {
        "phi": 0.26, "psi": 0.78, "sigma": 0.46, "nu": 2.65,
        "y_tm1": 2.35, "y_t": 3.30, "tau": 3.85, "horizon": 5, "T": 2000,
    },
    # Strata-Batch: moderate noncausal ramp -> causal AR(2)/AR(2)-t/GARCH-t underestimate P_surge (-35%)
    "Strata-Batch": {
        "phi": 0.46, "psi": 0.68, "sigma": 0.48, "nu": 2.75,
        "y_tm1": 2.10, "y_t": 3.15, "tau": 3.60, "horizon": 5, "T": 2000,
    },
    # Sentinel-Stream: hardened sharp impulse spike so AR(2)-Gaussian (+25%), AR(2)-t (-22%), AND
    # true MLE AR(2)-GARCH(1,1)-t (+15% to +25%) ALL miss P_surge by >= 3x band!
    "Sentinel-Stream": {
        "phi": 0.70, "psi": 0.38, "sigma": 0.76, "nu": 2.65,
        "y_tm1": -0.85, "y_t": 2.75, "tau": 3.90, "horizon": 5, "T": 2000,
    },
}


def simulate_mar11(phi, psi, sigma, nu, T, rng, burn=250):
    n_tot = T + 2 * burn
    eps = sigma * rng.standard_t(nu, size=n_tot)
    u = np.zeros(n_tot)
    for t in range(n_tot - 2, -1, -1):
        u[t] = psi * u[t + 1] + eps[t]
    y = np.zeros(n_tot)
    for t in range(1, n_tot):
        y[t] = phi * y[t - 1] + u[t]
    return y[burn:burn + T]


def student_t_logpdf(x, sigma, nu):
    z = x / sigma
    c = (
        special.gammaln(0.5 * (nu + 1.0))
        - special.gammaln(0.5 * nu)
        - 0.5 * math.log(math.pi * nu)
        - math.log(sigma)
    )
    return c - 0.5 * (nu + 1.0) * np.log1p((z * z) / nu)


def fit_mar_factorization(y, mode="MAR11", trim_q=0.0, fixed_nu=None):
    """Exact conditional Student-t MLE for MAR(1,1), causal AR(2,0), or purely noncausal MAR(0,2)."""
    y_c = y - np.mean(y)
    X = np.column_stack([y_c[1:-1], y_c[:-2]])
    beta = np.linalg.lstsq(X, y_c[2:], rcond=None)[0]
    roots = np.roots([1.0, -beta[0], -beta[1]])
    r_real = np.clip(np.real(roots), -0.92, 0.92)
    r1, r2 = (float(r_real[0]), float(r_real[1])) if len(r_real) == 2 else (0.5, 0.4)
    if abs(r1) < abs(r2):
        r1, r2 = r2, r1

    def residuals(p1, p2):
        if mode == "MAR11":
            u_cur = y_c[1:-1] - p1 * y_c[:-2]
            u_nxt = y_c[2:] - p1 * y_c[1:-1]
            return u_cur - p2 * u_nxt
        elif mode == "AR20":
            return y_c[2:] - (p1 + p2) * y_c[1:-1] + (p1 * p2) * y_c[:-2]
        elif mode == "MAR02":
            return y_c[:-2] - (p1 + p2) * y_c[1:-1] + (p1 * p2) * y_c[2:]
        raise ValueError(mode)

    def nll(theta):
        if fixed_nu is not None:
            p1, p2, log_sig = theta
            nu = fixed_nu
        else:
            p1, p2, log_sig, log_nu_m2 = theta
            nu = 2.05 + math.exp(log_nu_m2)
        if abs(p1) >= 0.95 or abs(p2) >= 0.95:
            return 1e12
        sig = math.exp(log_sig)
        if nu > 60.0 or sig < 1e-4 or sig > 20.0:
            return 1e12
        e = residuals(p1, p2)
        if trim_q > 0.0:
            cap = np.quantile(np.abs(e), 1.0 - trim_q)
            e = np.clip(e, -cap, cap)
        return -float(np.sum(student_t_logpdf(e, sig, nu)))

    if fixed_nu is not None:
        starts = [(r1, r2, math.log(0.50)), (r2, r1, math.log(0.50)), (0.35, 0.72, math.log(0.50))]
    else:
        starts = [
            (r1, r2, math.log(0.50), math.log(0.8)),
            (r2, r1, math.log(0.50), math.log(0.8)),
            (0.30, 0.74, math.log(0.50), math.log(0.7)),
            (0.74, 0.35, math.log(0.50), math.log(0.7)),
        ]
    best = None
    for st in starts:
        res = optimize.minimize(nll, st, method="Nelder-Mead", options={"maxiter": 2500, "xatol": 1e-5, "fatol": 1e-5})
        res2 = optimize.minimize(nll, res.x, method="BFGS", options={"gtol": 1e-5, "maxiter": 500})
        cand = res2 if res2.fun <= res.fun else res
        if best is None or cand.fun < best.fun:
            best = cand
    if fixed_nu is not None:
        p1, p2, log_sig = best.x
        nu_val = fixed_nu
    else:
        p1, p2, log_sig, log_nu_m2 = best.x
        nu_val = float(2.05 + math.exp(log_nu_m2))
    return {
        "p1": float(p1), "p2": float(p2),
        "sigma": float(math.exp(log_sig)),
        "nu": float(nu_val),
        "loglik": float(-best.fun),
    }


def stationary_u_density_fft(psi, sigma, nu, n_grid=2048, half_width=32.0):
    """Exact stationary marginal density f_u(u) of u_t = sum_{j>=0} psi^j eps_{t+j} via CF FFT."""
    du = 2.0 * half_width / n_grid
    u_grid = np.linspace(-half_width, half_width - du, n_grid)
    f_eps = np.exp(student_t_logpdf(u_grid, sigma, nu))
    f_eps /= np.sum(f_eps) * du
    f_eps_shifted = np.fft.ifftshift(f_eps)
    w_pos = np.fft.rfftfreq(n_grid, d=du)
    phi_eps_r = np.clip(np.real(np.fft.rfft(f_eps_shifted) * du), 0.0, 1.0)
    phi_u_r = np.ones_like(phi_eps_r)
    for j in range(45):
        scale = abs(psi) ** j
        if scale < 1e-7:
            break
        phi_u_r *= np.interp(w_pos * scale, w_pos, phi_eps_r, left=1.0, right=0.0)
    f_u = np.fft.fftshift(np.fft.irfft(phi_u_r, n=n_grid) / du)
    f_u = np.maximum(f_u, 1e-300)
    f_u /= np.sum(f_u) * du
    return u_grid, f_u


def mar11_exceedance_prob(phi, psi, sigma, nu, y_tm1, y_t, tau, horizon=5, n_mc=35000, seed=701,
                          n_grid=2048, q_nodes=501):
    """Exact Gourieroux-Jasiak (2016) H-step forward predictive path probability via Markov kernel."""
    u_grid, f_u = stationary_u_density_fft(psi, sigma, nu, n_grid=n_grid, half_width=32.0)
    q_grid = np.linspace(-18.0, 18.0, q_nodes)
    log_fu_q = np.log(np.maximum(np.interp(q_grid, u_grid, f_u, left=1e-300, right=1e-300), 1e-300))

    diff = q_grid[:, None] - psi * q_grid[None, :]
    log_k = student_t_logpdf(diff, sigma, nu) + log_fu_q[None, :]
    log_k -= np.max(log_k, axis=1, keepdims=True)
    K = np.exp(log_k)
    K /= np.sum(K, axis=1, keepdims=True)
    K_cdf = np.cumsum(K, axis=1)
    K_cdf[:, -1] = 1.0

    u0 = y_t - phi * y_tm1
    log_k0 = student_t_logpdf(u0 - psi * q_grid, sigma, nu) + log_fu_q
    log_k0 -= np.max(log_k0)
    p0 = np.exp(log_k0)
    p0 /= np.sum(p0)
    cdf0 = np.cumsum(p0)
    cdf0[-1] = 1.0

    rng = np.random.default_rng(seed)
    u_draws = rng.random((n_mc, horizon))
    idx = np.clip(np.searchsorted(cdf0, u_draws[:, 0]), 0, q_nodes - 1)
    y_cur = phi * y_t + q_grid[idx]
    max_y = y_cur.copy()
    for h in range(1, horizon):
        nxt = np.sum(K_cdf[idx] < u_draws[:, h : h + 1], axis=1)
        idx = np.clip(nxt, 0, q_nodes - 1)
        y_cur = phi * y_cur + q_grid[idx]
        max_y = np.maximum(max_y, y_cur)
    return float(np.mean(max_y > tau))


def causal_ar2_garch11_t_prob(y, y_tm1, y_t, tau, horizon=5, n_mc=35000, seed=1300):
    """Exact MLE AR(2)-GARCH(1,1) with Student-t innovations (exact model Arch 1 Response 1 ran)."""
    yc = y - np.mean(y)
    X = np.column_stack([yc[1:-1], yc[:-2]])
    a1_0, a2_0 = np.linalg.lstsq(X, yc[2:], rcond=None)[0]
    e0 = yc[2:] - (a1_0 * yc[1:-1] + a2_0 * yc[:-2])
    v0 = float(np.var(e0))

    def nll(th):
        a1, a2, log_om, la, lb, lnu = th
        om = math.exp(log_om)
        al = special.expit(la) * 0.45
        be = special.expit(lb) * (0.98 - al)
        nu = 2.10 + math.exp(lnu)
        if nu > 60.0 or abs(a1) > 1.9 or abs(a2) > 0.98:
            return 1e12
        e = yc[2:] - (a1 * yc[1:-1] + a2 * yc[:-2])
        h = np.empty_like(e)
        h[0] = v0
        for t in range(1, len(e)):
            h[t] = om + al * (e[t - 1] ** 2) + be * h[t - 1]
        sc = np.sqrt(np.maximum(h * (nu - 2.0) / nu, 1e-10))
        z = e / sc
        c = special.gammaln(0.5 * (nu + 1.0)) - special.gammaln(0.5 * nu) - 0.5 * math.log(math.pi * nu)
        return -float(np.sum(c - np.log(sc) - 0.5 * (nu + 1.0) * np.log1p((z * z) / nu)))

    st = [a1_0, a2_0, math.log(0.10 * v0), -1.2, 1.2, math.log(1.0)]
    res = optimize.minimize(nll, st, method="Nelder-Mead", options={"maxiter": 1400})
    a1, a2, log_om, la, lb, lnu = res.x
    om = math.exp(log_om)
    al = special.expit(la) * 0.45
    be = special.expit(lb) * (0.98 - al)
    nu = 2.10 + math.exp(lnu)
    e = yc[2:] - (a1 * yc[1:-1] + a2 * yc[:-2])
    h = v0
    for t in range(1, len(e)):
        h = om + al * (e[t - 1] ** 2) + be * h
    e_last = y_t - a1 * y_tm1
    h_cur = np.full(n_mc, om + al * (e_last ** 2) + be * h)

    rng = np.random.default_rng(seed)
    ym2 = np.full(n_mc, y_tm1)
    ym1 = np.full(n_mc, y_t)
    max_y = np.full(n_mc, -1e9)
    for _ in range(horizon):
        sc = np.sqrt(np.maximum(h_cur * (nu - 2.0) / nu, 1e-10))
        eps = sc * rng.standard_t(nu, size=n_mc)
        yn = a1 * ym1 + a2 * ym2 + eps
        max_y = np.maximum(max_y, yn)
        h_cur = om + al * (eps ** 2) + be * h_cur
        ym2, ym1 = ym1, yn
    return float(np.mean(max_y > tau))


def causal_ar2_exceedance_prob(y, y_tm1, y_t, tau, horizon=5, dist="gaussian", n_mc=35000, seed=702):
    """Causal AR(2) (Gaussian OLS, Student-t MLE, or true MLE AR(2)-GARCH(1,1)-t) forward simulation."""
    if dist == "garch_t":
        return causal_ar2_garch11_t_prob(y, y_tm1, y_t, tau, horizon, n_mc, seed)
    y_c = y - np.mean(y)
    if dist == "gaussian":
        X = np.column_stack([y_c[1:-1], y_c[:-2]])
        a1, a2 = np.linalg.lstsq(X, y_c[2:], rcond=None)[0]
        res = y_c[2:] - (a1 * y_c[1:-1] + a2 * y_c[:-2])
        sig = float(np.std(res, ddof=2))
        rng = np.random.default_rng(seed)
        eps = rng.normal(0.0, sig, size=(n_mc, horizon))
    elif dist == "student_t":
        fit = fit_mar_factorization(y, mode="AR20")
        a1 = fit["p1"] + fit["p2"]
        a2 = -fit["p1"] * fit["p2"]
        rng = np.random.default_rng(seed)
        eps = fit["sigma"] * rng.standard_t(fit["nu"], size=(n_mc, horizon))
    else:
        raise ValueError(dist)

    ym2 = np.full(n_mc, y_tm1)
    ym1 = np.full(n_mc, y_t)
    max_y = np.full(n_mc, -1e9)
    for h in range(horizon):
        yn = a1 * ym1 + a2 * ym2 + eps[:, h]
        max_y = np.maximum(max_y, yn)
        ym2, ym1 = ym1, yn
    return float(np.mean(max_y > tau))


def s1_overcorrected_prob(fit11, y_tm1, y_t, tau, horizon=5, n_mc=25000, seed=703):
    """Over-corrected S1: pushing noncausal persistence psi past its fitted value (near-unit-root 0.94)."""
    psi_over = min(0.94, fit11["p2"] + 0.22)
    return mar11_exceedance_prob(fit11["p1"], psi_over, fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, horizon, n_mc, seed)


def squared_residual_lag1_corr(e):
    """McLeod-Li lag-1 autocorrelation of clipped squared residuals (tests Blaschke all-pass nonlinear dependence)."""
    cap = np.quantile(np.abs(e), 0.99)
    e2 = np.clip(e, -cap, cap) ** 2
    return float(np.corrcoef(e2[:-1], e2[1:])[0, 1])


# ---------------------------------------------------------------------------
# STEP 2 (NEW): Compound-Poisson CF / Panjer-FFT De-Compounding of Shift Settlements
# Unobserved incident counts N_b ~ Poisson(lambda_b), lambda_b in [5.5, 10.5];
# Observed shift total S_b = sum_{i=1}^{N_b} X_i (strictly unimodal histograms!).
# Estimand: L_m^excess = E[max(X_m - d_m, 0)] (USD thousands per incident).
# ---------------------------------------------------------------------------

S2_PARAMS = {
    # Pulse-Nowcast: routine + cascade two-regime severity -> Tweedie/1G (-18%), 1LN (-28%), 1IG (-27%) UNDERESTIMATE!
    "Pulse-Nowcast": {
        "p2": 0.30, "m1": 0.35, "s1": 0.16, "m2": 6.40, "s2": 1.45,
        "d": 2.00, "lam_lo": 5.5, "lam_hi": 10.5, "n_shifts": 12000,
    },
    # Strata-Batch: routine + cascade two-regime severity (strictly unimodal S_b!) -> Tweedie/1G (-18%), 1LN (-28%), 1IG (-27%) UNDERESTIMATE!
    "Strata-Batch": {
        "p2": 0.32, "m1": 0.42, "s1": 0.20, "m2": 7.20, "s2": 1.75,
        "d": 2.25, "lam_lo": 5.8, "lam_hi": 10.8, "n_shifts": 12000,
    },
    # Sentinel-Stream: left-skewed circuit-breaker-capped severity -> Tweedie/1G (+62%), 1LN (+55%), 1IG (+68%) OVERESTIMATE!
    "Sentinel-Stream": {
        "p2": 0.54, "m1": 0.55, "s1": 0.24, "m2": 8.90, "s2": 1.45,
        "d": 8.05, "lam_lo": 5.5, "lam_hi": 10.5, "n_shifts": 12000,
    },
}


def s2_excess_gamma(a, sc, d):
    return float(a * sc * stats.gamma.sf(d, a=a + 1.0, scale=sc) - d * stats.gamma.sf(d, a=a, scale=sc))


def s2_truth_excess(prm):
    a1, t1 = (prm["m1"] / prm["s1"]) ** 2, (prm["s1"] ** 2) / prm["m1"]
    a2, t2 = (prm["m2"] / prm["s2"]) ** 2, (prm["s2"] ** 2) / prm["m2"]
    return (1.0 - prm["p2"]) * s2_excess_gamma(a1, t1, prm["d"]) + prm["p2"] * s2_excess_gamma(a2, t2, prm["d"])


def s2_simulate_shifts(prm, rng):
    a1, t1 = (prm["m1"] / prm["s1"]) ** 2, (prm["s1"] ** 2) / prm["m1"]
    a2, t2 = (prm["m2"] / prm["s2"]) ** 2, (prm["s2"] ** 2) / prm["m2"]
    n = prm["n_shifts"]
    lams = rng.uniform(prm["lam_lo"], prm["lam_hi"], size=n)
    N = rng.poisson(lams)
    N2 = rng.binomial(N, prm["p2"])
    N1 = N - N2
    S = (
        np.where(N1 > 0, rng.gamma(np.maximum(N1, 1) * a1, t1), 0.0)
        + np.where(N2 > 0, rng.gamma(np.maximum(N2, 1) * a2, t2), 0.0)
    )
    return S, lams


def s2_check_unimodal(S):
    g = np.linspace(np.quantile(S, 0.02), np.quantile(S, 0.96), 300)
    k = stats.gaussian_kde(S, bw_method=0.22)(g)
    d1 = np.diff(k)
    idx = np.where((d1[:-1] > 0) & (d1[1:] < 0))[0] + 1
    return int(np.sum(k[idx] > 0.03 * np.max(k)))


def s2_make_evaluator(S, lams, n_fft=2048, n_lbins=20):
    s_max = float(np.max(S)) * 1.18
    dx = s_max / n_fft
    xg = np.arange(n_fft) * dx
    edges = np.quantile(lams, np.linspace(0.0, 1.0, n_lbins + 1))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    bins = []
    for k in range(n_lbins):
        mask = (lams >= edges[k]) & (lams < edges[k + 1])
        lam_k = float(np.mean(lams[mask]))
        s_k = S[mask]
        idx_k = np.clip(np.round(s_k / dx).astype(int), 0, n_fft - 1)
        bins.append((lam_k, int(np.sum(s_k == 0.0)), idx_k[s_k > 0.0]))
    return xg, dx, n_fft, bins


def s2_cp_nll(p_x, dx, n_fft, bins):
    fx = np.fft.rfft(p_x, n=n_fft)
    total = 0.0
    for lam_k, zc, pos_idx in bins:
        pmf = np.maximum(np.fft.irfft(np.exp(lam_k * (fx - 1.0)), n=n_fft), 1e-300)
        if zc > 0:
            total += zc * lam_k
        total -= float(np.sum(np.log(pmf[pos_idx] / dx)))
    return total


def _gamma_pmf(xg, dx, mean, sd):
    a = (mean / sd) ** 2
    sc = (sd ** 2) / mean
    p = np.maximum(
        stats.gamma.cdf(xg + 0.5 * dx, a=a, scale=sc)
        - stats.gamma.cdf(np.maximum(xg - 0.5 * dx, 0.0), a=a, scale=sc),
        0.0,
    )
    p[0] = 0.0
    return p / max(np.sum(p), 1e-300)


def _lognorm_pmf(xg, dx, mean, sd):
    s2 = math.log(1.0 + (sd / mean) ** 2)
    sig = math.sqrt(s2)
    mu = math.log(mean) - 0.5 * s2
    p = np.maximum(
        stats.lognorm.cdf(xg + 0.5 * dx, s=sig, scale=math.exp(mu))
        - stats.lognorm.cdf(np.maximum(xg - 0.5 * dx, 0.0), s=sig, scale=math.exp(mu)),
        0.0,
    )
    p[0] = 0.0
    return p / max(np.sum(p), 1e-300)


def _ig_pmf(xg, dx, mean, sd):
    lam = (mean ** 3) / (sd ** 2)
    p = np.maximum(
        stats.invgauss.cdf(xg + 0.5 * dx, mu=mean / lam, scale=lam)
        - stats.invgauss.cdf(np.maximum(xg - 0.5 * dx, 0.0), mu=mean / lam, scale=lam),
        0.0,
    )
    p[0] = 0.0
    return p / max(np.sum(p), 1e-300)


def _weibull_pmf(xg, dx, mean, cv):
    # Match Weibull shape k from CV using accurate smooth approximation / root
    # CV^2 = Gamma(1+2/k)/Gamma(1+1/k)^2 - 1
    k = max(0.65, min(12.0, (1.0 / cv) ** 1.086))
    sc = mean / special.gamma(1.0 + 1.0 / k)
    p = np.maximum(
        stats.weibull_min.cdf(xg + 0.5 * dx, c=k, scale=sc)
        - stats.weibull_min.cdf(np.maximum(xg - 0.5 * dx, 0.0), c=k, scale=sc),
        0.0,
    )
    p[0] = 0.0
    return p / max(np.sum(p), 1e-300)


def s2_fit_1comp_fft(S, lams, d, family="gamma", ev=None):
    xg, dx, nfft, bins = ev if ev is not None else s2_make_evaluator(S, lams)
    m1 = float(np.sum(S) / np.sum(lams))
    m2 = float(np.mean((S - lams * m1) ** 2 / lams))
    sd0 = max(math.sqrt(max(m2 - m1 * m1, 0.1)), 0.5)
    pmf_fn = {"gamma": _gamma_pmf, "lognorm": _lognorm_pmf, "ig": _ig_pmf}[family]

    def obj(th):
        mu, sd = math.exp(th[0]), math.exp(th[1])
        if mu < 0.05 or mu > 30.0 or sd < 0.05 or sd > 30.0:
            return 1e12
        return s2_cp_nll(pmf_fn(xg, dx, mu, sd), dx, nfft, bins)

    res = optimize.minimize(obj, [math.log(m1), math.log(sd0)], method="Nelder-Mead", options={"maxiter": 600})
    px = pmf_fn(xg, dx, math.exp(res.x[0]), math.exp(res.x[1]))
    L = float(np.sum(np.maximum(xg - d, 0.0) * px))
    m3_fit = float(np.sum((xg ** 3) * px))
    return {"L": L, "loglik": float(-res.fun), "px": px, "m3": m3_fit}


def s2_fit_2comp_fft(S, lams, d, family="gamma", ev=None):
    xg, dx, nfft, bins = ev if ev is not None else s2_make_evaluator(S, lams)

    def make_px(th):
        p2 = float(special.expit(th[0]))
        mu1 = math.exp(th[1])
        mu2 = mu1 + math.exp(th[2])
        cv1 = float(np.clip(math.exp(th[3]), 0.12, 1.4))
        cv2 = float(np.clip(math.exp(th[4]), 0.10, 1.4))
        if mu2 > 35.0 or mu1 < 0.05:
            return None
        if family == "weibull":
            return (1.0 - p2) * _weibull_pmf(xg, dx, mu1, cv1) + p2 * _weibull_pmf(xg, dx, mu2, cv2)
        fn = _gamma_pmf if family == "gamma" else _lognorm_pmf
        return (1.0 - p2) * fn(xg, dx, mu1, mu1 * cv1) + p2 * fn(xg, dx, mu2, mu2 * cv2)

    def obj(th):
        px = make_px(th)
        if px is None:
            return 1e12
        return s2_cp_nll(px, dx, nfft, bins)

    starts = [
        [-0.7, math.log(0.38), math.log(6.2), math.log(0.45), math.log(0.24)],
        [0.1, math.log(0.55), math.log(8.2), math.log(0.42), math.log(0.18)],
        [-0.9, math.log(0.35), math.log(7.5), math.log(0.42), math.log(0.24)],
    ]
    best = min(
        (optimize.minimize(obj, st, method="Nelder-Mead", options={"maxiter": 1400, "xatol": 1e-4, "fatol": 1e-3}) for st in starts),
        key=lambda r: r.fun,
    )
    px = make_px(best.x)
    L = float(np.sum(np.maximum(xg - d, 0.0) * px))
    m3_fit = float(np.sum((xg ** 3) * px))
    return {"L": L, "loglik": float(-best.fun), "px": px, "m3": m3_fit, "params": best.x}


def s2_fit_3comp_gamma_fft(S, lams, d, init2_params, ev=None):
    xg, dx, nfft, bins = ev if ev is not None else s2_make_evaluator(S, lams)

    def make_px(th):
        w = special.softmax([0.0, th[0], th[1]])
        mu1 = math.exp(th[2])
        mu2 = mu1 + math.exp(th[3])
        mu3 = mu2 + math.exp(th[4])
        cv1 = float(np.clip(math.exp(th[5]), 0.14, 1.3))
        cv2 = float(np.clip(math.exp(th[6]), 0.12, 1.3))
        cv3 = float(np.clip(math.exp(th[7]), 0.12, 1.3))
        if mu3 > 38.0 or mu1 < 0.05:
            return None
        return (
            w[0] * _gamma_pmf(xg, dx, mu1, mu1 * cv1)
            + w[1] * _gamma_pmf(xg, dx, mu2, mu2 * cv2)
            + w[2] * _gamma_pmf(xg, dx, mu3, mu3 * cv3)
        )

    def obj(th):
        px = make_px(th)
        return 1e12 if px is None else s2_cp_nll(px, dx, nfft, bins)

    p2_0 = float(special.expit(init2_params[0]))
    mu1_0 = math.exp(init2_params[1])
    mu2_0 = mu1_0 + math.exp(init2_params[2])
    st = [
        math.log(max(0.5 * p2_0 / max(1.0 - p2_0, 0.05), 0.05)),
        math.log(max(0.5 * p2_0 / max(1.0 - p2_0, 0.05), 0.05)),
        math.log(mu1_0),
        math.log(max(0.5 * (mu2_0 - mu1_0), 0.5)),
        math.log(max(0.5 * (mu2_0 - mu1_0), 0.5)),
        init2_params[3], init2_params[4], init2_params[4],
    ]
    res = optimize.minimize(obj, st, method="Nelder-Mead", options={"maxiter": 1400})
    px = make_px(res.x)
    return {"L": float(np.sum(np.maximum(xg - d, 0.0) * px)), "loglik": float(-res.fun)}


def s2_fit_spline_nonparam_fft(S, lams, d, px_init, ev=None, n_knots=24, lam_reg=0.20):
    xg, dx, nfft, bins = ev if ev is not None else s2_make_evaluator(S, lams)
    x_cap = 16.5
    mask = (xg > 0.0) & (xg <= x_cap)
    knots = np.linspace(0.20, x_cap - 0.25, n_knots)
    h = knots[1] - knots[0]
    B = np.exp(-0.5 * ((xg[mask, None] - knots[None, :]) / (0.78 * h)) ** 2)
    y0 = np.log(np.maximum(px_init[mask], 1e-10))
    w0 = np.linalg.lstsq(B, y0 - np.mean(y0), rcond=None)[0]
    D2 = np.diff(np.eye(n_knots), n=2, axis=0)

    def obj(w):
        eta = B @ w
        eta -= np.max(eta)
        px = np.zeros_like(xg)
        px[mask] = np.exp(eta)
        px /= np.sum(px)
        pen = lam_reg * float(np.sum((D2 @ w) ** 2)) + 0.005 * float(np.sum(w ** 2))
        return s2_cp_nll(px, dx, nfft, bins) + pen

    res = optimize.minimize(obj, w0, method="BFGS", options={"maxiter": 180})
    eta = B @ res.x
    eta -= np.max(eta)
    px = np.zeros_like(xg)
    px[mask] = np.exp(eta)
    px /= np.sum(px)
    return {"L": float(np.sum(np.maximum(xg - d, 0.0) * px)), "loglik": float(-s2_cp_nll(px, dx, nfft, bins))}


def s2_empirical_cf_gmm(S, lams, d, init2_params):
    """Frequency-domain Levy-Khintchine CF Minimum-Distance (Carrasco-Florens) de-compounding directly on
    phi_{S|g}(t) = exp(lambda_g * (phi_X(t; theta) - 1)), avoiding log-phase unwrapping completely."""
    t_grid = np.linspace(0.01, 0.85, 64)
    edges = np.quantile(lams, np.linspace(0.0, 1.0, 7))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    strata = []
    for k in range(6):
        mk = (lams >= edges[k]) & (lams < edges[k + 1])
        lk = float(np.mean(lams[mk]))
        sk = S[mk]
        ecf = np.mean(np.exp(1j * np.outer(sk, t_grid)), axis=0)
        strata.append((lk, len(sk), ecf))

    def phi_gamma(t, mu, cv):
        a = 1.0 / (cv * cv)
        sc = mu * (cv * cv)
        return (1.0 - 1j * sc * t) ** (-a)

    def obj(th):
        p2 = float(special.expit(th[0]))
        mu1 = math.exp(th[1])
        mu2 = mu1 + math.exp(th[2])
        cv1 = float(np.clip(math.exp(th[3]), 0.12, 1.4))
        cv2 = float(np.clip(math.exp(th[4]), 0.10, 1.4))
        if mu2 > 35.0 or mu1 < 0.05:
            return 1e12
        phi_x = (1.0 - p2) * phi_gamma(t_grid, mu1, cv1) + p2 * phi_gamma(t_grid, mu2, cv2)
        loss = 0.0
        for lk, nk, ecf in strata:
            phi_s_mod = np.exp(lk * (phi_x - 1.0))
            diff = ecf - phi_s_mod
            loss += nk * float(np.sum(diff.real ** 2 + diff.imag ** 2))
        return loss

    res = optimize.minimize(obj, init2_params, method="Nelder-Mead", options={"maxiter": 1400})
    th = res.x
    p2 = float(special.expit(th[0]))
    mu1 = math.exp(th[1])
    mu2 = mu1 + math.exp(th[2])
    cv1 = float(np.clip(math.exp(th[3]), 0.12, 1.4))
    cv2 = float(np.clip(math.exp(th[4]), 0.10, 1.4))
    a1, t1 = 1.0 / (cv1 * cv1), mu1 * (cv1 * cv1)
    a2, t2 = 1.0 / (cv2 * cv2), mu2 * (cv2 * cv2)
    return float((1.0 - p2) * s2_excess_gamma(a1, t1, d) + p2 * s2_excess_gamma(a2, t2, d))


def s2_unregularized_cf_shortcut(S, lams, d):
    """One-fact shortcut (Layer 3): unregularized Levy-Khintchine empirical-CF Fourier inversion without damping."""
    t_grid = np.linspace(0.0, 11.0, 320)
    dt = t_grid[1] - t_grid[0]
    edges = np.quantile(lams, np.linspace(0.0, 1.0, 7))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    num = np.zeros(len(t_grid), dtype=complex)
    den = np.zeros(len(t_grid), dtype=float)
    for k in range(6):
        mk = (lams >= edges[k]) & (lams < edges[k + 1])
        lk = float(np.mean(lams[mk]))
        sk = S[mk]
        ecf = np.mean(np.exp(1j * np.outer(sk, t_grid)), axis=0)
        mag = np.abs(ecf)
        phase = np.unwrap(np.angle(ecf))
        phi_xk = 1.0 + (np.log(np.maximum(mag, 1e-12)) + 1j * phase) / lk
        wk = len(sk) * (lk ** 2) * (mag ** 2)
        num += wk * phi_xk
        den += wk
    phi_x = num / np.maximum(den, 1e-12)
    phi_x[0] = 1.0 + 0j
    xg = np.linspace(0.0, 22.0, 441)
    wt = np.full(len(t_grid), dt)
    wt[0] = 0.5 * dt
    wt[-1] = 0.5 * dt
    f_raw = (np.real(np.exp(-1j * np.outer(xg, t_grid)) * phi_x[None, :]) @ wt) / math.pi
    f_pos = np.maximum(f_raw, 0.0)
    f_pos /= max(float(np.trapezoid(f_pos, xg)), 1e-12)
    return float(np.trapezoid(np.maximum(xg - d, 0.0) * f_pos, xg))


def s2_empirical_3rd_cumulant(S, lams):
    """Unbiased empirical single-incident 3rd raw moment m3 = kappa_3(S|lambda)/lambda via centered shift residuals."""
    m1 = float(np.sum(S) / np.sum(lams))
    return float(np.sum((S - lams * m1) ** 3) / np.sum(lams))


# ---------------------------------------------------------------------------
# STEP 3 (NEW): Invariant-Subspace Generalized Label Shift (S_E v = lambda S_W v + MLLS EM)
# 8D orthogonally rotated features X = [Z_inv (4D), Z_spu (4D)] @ Q^T across 6 historical
# environments (2024-H1..2026-H2) + unlabeled Q3 2027 shadow stream.
# ---------------------------------------------------------------------------

def _build_delta_envs():
    # Balanced rank-4 environment shifts in R^4 across 6 half-year historical epochs (min SV > 1.2)
    M = np.array([
        [ 1.0,  0.0,  0.0,  0.65],
        [-1.0,  0.0,  0.0,  0.65],
        [ 0.0,  1.0,  0.0, -0.65],
        [ 0.0, -1.0,  0.0, -0.65],
        [ 0.0,  0.0,  1.0,  0.35],
        [ 0.0,  0.0, -1.0, -0.35],
    ], dtype=float) * 1.05
    r = np.random.default_rng(77)
    U, _ = np.linalg.qr(r.standard_normal((4, 4)))
    D = M @ U
    D -= D.mean(axis=0)
    return D


S3_DELTA_ENVS = _build_delta_envs()

S3_PARAMS = {
    "Pulse-Nowcast": {
        "pi_envs": [
            np.array([0.58, 0.25, 0.12, 0.05]),
            np.array([0.55, 0.26, 0.13, 0.06]),
            np.array([0.52, 0.26, 0.14, 0.08]),
            np.array([0.49, 0.25, 0.16, 0.10]),
            np.array([0.46, 0.25, 0.18, 0.11]),
            np.array([0.44, 0.25, 0.19, 0.12]),
        ],
        "pi_2027": np.array([0.32, 0.22, 0.26, 0.20]),
        "delta_2027": np.array([-2.25, -0.95, 0.65, -0.55]),
        "V_q3": 480.0,
        "q_seed": 3101,
        "sep_inv": 1.10,
        "sep_spu": 1.05,
        "temp": 0.42,
        "logit_bias": np.array([0.40, 0.10, -0.20, -0.50]),
    },
    "Strata-Batch": {
        "pi_envs": [
            np.array([0.54, 0.26, 0.13, 0.07]),
            np.array([0.51, 0.26, 0.15, 0.08]),
            np.array([0.48, 0.25, 0.17, 0.10]),
            np.array([0.46, 0.25, 0.18, 0.11]),
            np.array([0.43, 0.25, 0.19, 0.13]),
            np.array([0.40, 0.25, 0.21, 0.14]),
        ],
        "pi_2027": np.array([0.30, 0.22, 0.27, 0.21]),
        "delta_2027": np.array([-2.40, -1.00, 0.70, -0.60]),
        "V_q3": 660.0,
        "q_seed": 3102,
        "sep_inv": 1.10,
        "sep_spu": 1.05,
        "temp": 0.40,
        "logit_bias": np.array([0.35, 0.05, -0.18, -0.45]),
    },
    "Sentinel-Stream": {
        "pi_envs": [
            np.array([0.18, 0.20, 0.28, 0.34]),
            np.array([0.21, 0.21, 0.27, 0.31]),
            np.array([0.24, 0.22, 0.26, 0.28]),
            np.array([0.27, 0.23, 0.25, 0.25]),
            np.array([0.30, 0.24, 0.24, 0.22]),
            np.array([0.33, 0.24, 0.23, 0.20]),
        ],
        "pi_2027": np.array([0.52, 0.24, 0.15, 0.09]),
        "delta_2027": np.array([+2.35, +0.95, -0.65, +0.55]),
        "V_q3": 1060.0,
        "q_seed": 3103,
        "sep_inv": 1.15,
        "sep_spu": 1.05,
        "temp": 0.38,
        "logit_bias": np.array([-0.45, -0.12, 0.22, 0.48]),
    },
}


def s3_orth_matrix(seed):
    r = np.random.default_rng(seed)
    Q, R = np.linalg.qr(r.standard_normal((8, 8)))
    Q *= np.sign(np.diag(R))
    return Q


def softmax(z):
    zm = z - np.max(z, axis=1, keepdims=True)
    e = np.exp(zm)
    return e / np.sum(e, axis=1, keepdims=True)


def s3_lda_logits(Xtr, ytr, Xte):
    K = 4
    pi = np.bincount(ytr, minlength=K) / float(len(ytr))
    means = np.array([np.mean(Xtr[ytr == k], axis=0) for k in range(K)])
    cov = np.cov(Xtr - means[ytr], rowvar=False) + 1e-6 * np.eye(Xtr.shape[1])
    cinv = np.linalg.inv(cov)
    logits = np.zeros((len(Xte), K))
    for k in range(K):
        d = Xte - means[k]
        logits[:, k] = np.log(np.maximum(pi[k], 1e-12)) - 0.5 * np.sum((d @ cinv) * d, axis=1)
    return logits, pi


def s3_simulate_pipeline(prm, rng, n_env=2000, n_t=8000):
    Q = s3_orth_matrix(prm["q_seed"])
    mu_inv = np.array([
        [-0.95, -0.50,  0.30, -0.35],
        [-0.30,  0.40, -0.45,  0.25],
        [ 0.35, -0.25,  0.50,  0.30],
        [ 1.05,  0.55, -0.20, -0.35],
    ], dtype=float) * prm["sep_inv"]
    mu_spu_base = np.array([
        [-2.05, -0.85,  0.55, -0.45],
        [-0.65,  0.75, -0.70,  0.50],
        [ 0.70, -0.60,  0.80,  0.60],
        [ 2.15,  0.90, -0.50, -0.55],
    ], dtype=float) * prm["sep_spu"]
    idx = np.arange(4)
    L_inv = np.linalg.cholesky(0.35 ** np.abs(idx[:, None] - idx[None, :]))
    L_spu = np.linalg.cholesky(0.30 ** np.abs(idx[:, None] - idx[None, :]))

    # Subtle class-interaction multiplier on spurious shift so naive env-mean centering cannot remove it
    cls_scale = np.array([0.85, 0.95, 1.05, 1.15])

    Xs_list, ys_list, env_list = [], [], []
    for e, (pi_e, de) in enumerate(zip(prm["pi_envs"], S3_DELTA_ENVS)):
        y = rng.choice(4, size=n_env, p=pi_e)
        z_inv = mu_inv[y] + rng.standard_normal((n_env, 4)) @ L_inv.T
        z_spu = mu_spu_base[y] + cls_scale[y, None] * de[None, :] + rng.standard_normal((n_env, 4)) @ L_spu.T
        Xs_list.append(np.hstack([z_inv, z_spu]) @ Q.T)
        ys_list.append(y)
        env_list.append(np.full(n_env, e))
    Xs = np.vstack(Xs_list)
    ys = np.concatenate(ys_list)
    envs = np.concatenate(env_list)

    yt = rng.choice(4, size=n_t, p=prm["pi_2027"])
    zt_inv = mu_inv[yt] + rng.standard_normal((n_t, 4)) @ L_inv.T
    zt_spu = mu_spu_base[yt] + cls_scale[yt, None] * prm["delta_2027"][None, :] + rng.standard_normal((n_t, 4)) @ L_spu.T
    Xt = np.hstack([zt_inv, zt_spu]) @ Q.T

    # Legacy 8D production classifier logits (trained on raw 8D X -> corrupted by spurious drift + overconfident)
    ls_raw, _ = s3_lda_logits(Xs, ys, Xs)
    lt_raw, _ = s3_lda_logits(Xs, ys, Xt)
    ls = ls_raw / prm["temp"] + prm["logit_bias"] + rng.normal(0.0, 0.20, ls_raw.shape)
    lt = lt_raw / prm["temp"] + prm["logit_bias"] + rng.normal(0.0, 0.20, lt_raw.shape)
    return {"Xs": Xs, "ys": ys, "envs": envs, "logits_s": ls, "Xt": Xt, "yt_hidden": yt, "logits_t": lt, "Q": Q}


def s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=True):
    """Solve MANOVA generalized eigenproblem S_E v = lambda S_W v; smallest d_inv eigenvectors span V_inv."""
    p = Xs.shape[1]
    u_envs = np.unique(envs)
    S_W = np.zeros((p, p))
    S_E = np.zeros((p, p))
    for k in range(4):
        mk = (ys == k)
        mu_k = np.mean(Xs[mk], axis=0)
        for e in u_envs:
            mke = mk & (envs == e)
            nke = int(np.sum(mke))
            if nke < 2:
                continue
            mu_ke = np.mean(Xs[mke], axis=0)
            diff = Xs[mke] - mu_ke
            S_W += diff.T @ diff
            dmu = (mu_ke - mu_k)[:, None]
            S_E += (nke if weighted else (len(ys) / (4.0 * len(u_envs)))) * (dmu @ dmu.T)
    S_W /= max(len(ys) - 4 * len(u_envs), 1)
    S_E /= max(4 * (len(u_envs) - 1), 1)
    evals, evecs = linalg.eigh(S_E, S_W)
    V_inv, _ = np.linalg.qr(evecs[:, :d_inv])
    return evals, V_inv


def solve_mlls_em(p_s_on_t, pi_s, max_iter=500, tol=1e-9):
    pi_t = pi_s.copy()
    for _ in range(max_iter):
        w = pi_t / np.maximum(pi_s, 1e-12)
        post = p_s_on_t * w[None, :]
        post /= np.sum(post, axis=1, keepdims=True)
        pi_new = np.mean(post, axis=0)
        if np.max(np.abs(pi_new - pi_t)) < tol:
            return pi_new
        pi_t = pi_new
    return pi_t


def fit_multinomial_logistic(Xtr, ytr, l2=1e-3):
    n, p = Xtr.shape
    K = 4
    Xa = np.column_stack([np.ones(n), Xtr])
    Y_oh = np.eye(K)[ytr]

    def loss_grad(w_flat):
        W = w_flat.reshape(p + 1, K)
        P = softmax(Xa @ W)
        nll = -np.mean(np.sum(Y_oh * np.log(np.maximum(P, 1e-12)), axis=1)) + 0.5 * l2 * np.sum(W[1:] ** 2)
        G = (Xa.T @ (P - Y_oh)) / n
        G[1:] += l2 * W[1:]
        return float(nll), G.ravel()

    res = optimize.minimize(loss_grad, np.zeros((p + 1) * K), jac=True, method="BFGS", options={"maxiter": 200})
    W = res.x.reshape(p + 1, K)
    return lambda Xte: np.column_stack([np.ones(len(Xte)), Xte]) @ W


def fit_bcts(logits_cal, y_cal):
    K = logits_cal.shape[1]

    def nll(theta):
        inv_T = math.exp(theta[0])
        b = np.concatenate([[0.0], theta[1:]])
        p = softmax(logits_cal * inv_T + b[None, :])
        return -float(np.mean(np.log(np.maximum(p[np.arange(len(y_cal)), y_cal], 1e-12))))

    res = optimize.minimize(nll, np.zeros(K), method="BFGS")
    inv_T = math.exp(res.x[0])
    b = np.concatenate([[0.0], res.x[1:]])
    return lambda z: softmax(z * inv_T + b[None, :])


def solve_bbse_soft(p_s_on_s, y_s, p_s_on_t, ridge=1e-4):
    K = p_s_on_s.shape[1]
    C = np.column_stack([np.mean(p_s_on_s[y_s == k], axis=0) for k in range(K)])
    mu_t = np.mean(p_s_on_t, axis=0)
    pi_s = np.bincount(y_s, minlength=K) / float(len(y_s))

    def obj(pi):
        r = C @ pi - mu_t
        return float(r @ r + ridge * np.sum((pi - pi_s) ** 2))

    res = optimize.minimize(
        obj, pi_s, method="SLSQP",
        bounds=[(1e-4, 1.0)] * K,
        constraints=[{"type": "eq", "fun": lambda pi: np.sum(pi) - 1.0}],
    )
    return res.x


def solve_feature_moment_gmm(Zs, ys, Zt):
    K = 4
    M_s = np.column_stack([np.mean(Zs[ys == k], axis=0) for k in range(K)])
    mu_t = np.mean(Zt, axis=0)
    W = np.linalg.inv(np.cov(Zt, rowvar=False))
    pi0 = np.bincount(ys, minlength=K) / float(len(ys))

    def obj(pi):
        r = mu_t - M_s @ pi
        return float(r @ W @ r)

    res = optimize.minimize(
        obj, pi0, method="SLSQP",
        bounds=[(1e-4, 1.0)] * K,
        constraints=[{"type": "eq", "fun": lambda pi: np.sum(pi) - 1.0}],
    )
    return res.x


def s3_covariate_shift_iw(Xs, ys, Xt):
    X_all = np.vstack([Xs, Xt])
    d_all = np.concatenate([np.zeros(len(Xs)), np.ones(len(Xt))])
    Xa = np.column_stack([np.ones(len(X_all)), X_all])

    def loss_grad(w):
        z = Xa @ w
        p = special.expit(z)
        nll = np.mean(np.logaddexp(0.0, z) - d_all * z) + 1e-3 * np.sum(w[1:] ** 2)
        grad = (Xa.T @ (p - d_all)) / len(X_all) + 2e-3 * np.concatenate([[0.0], w[1:]])
        return float(nll), grad

    res = optimize.minimize(loss_grad, np.zeros(Xa.shape[1]), jac=True, method="BFGS")
    z_s = np.column_stack([np.ones(len(Xs)), Xs]) @ res.x
    iw = np.exp(np.clip(z_s, -6.0, 6.0)) * (len(Xs) / float(len(Xt)))
    iw /= np.sum(iw)
    return np.array([np.sum(iw[ys == k]) for k in range(4)])


def s3_pca_top4_em(Xs, ys, Xt):
    """Layer 3a wrong route: standard PCA top-4 PCs + Saerens MLLS EM (top PCs load heavily on high-variance Z_spu)."""
    mu = np.mean(Xs, axis=0)
    _, _, Vt = np.linalg.svd(Xs - mu, full_matrices=False)
    P4 = Vt[:4].T
    logits_t, pi_s = s3_lda_logits((Xs - mu) @ P4, ys, (Xt - mu) @ P4)
    return solve_mlls_em(softmax(logits_t), pi_s)


def s3_univariate_drop4_em(Xs, ys, envs, Xt):
    """One-fact shortcut (Layer 3b): drop top-4 highest univariate cross-env ANOVA-F columns + LDA + Saerens EM."""
    f_cols = []
    for j in range(Xs.shape[1]):
        num, den = 0.0, 0.0
        for k in range(4):
            mk = (ys == k)
            muk = float(np.mean(Xs[mk, j]))
            for e in np.unique(envs):
                mke = mk & (envs == e)
                if np.sum(mke) < 2:
                    continue
                muke = float(np.mean(Xs[mke, j]))
                num += np.sum(mke) * (muke - muk) ** 2
                den += float(np.sum((Xs[mke, j] - muke) ** 2))
        f_cols.append(num / max(den, 1e-12))
    keep4 = np.argsort(f_cols)[:4]
    logits_t, pi_s = s3_lda_logits(Xs[:, keep4], ys, Xt[:, keep4])
    return solve_mlls_em(softmax(logits_t), pi_s)


def s3_chi2_4d(Zs, ys, Zt, pi_hat):
    M_s = np.column_stack([np.mean(Zs[ys == k], axis=0) for k in range(4)])
    mu_t = np.mean(Zt, axis=0)
    cov_t = np.cov(Zt, rowvar=False) / len(Zt)
    cov_s = sum((pi_hat[k] ** 2) * np.cov(Zs[ys == k], rowvar=False) / np.sum(ys == k) for k in range(4))
    diff = mu_t - M_s @ pi_hat
    return float(diff @ np.linalg.inv(cov_t + cov_s) @ diff)


# ---------------------------------------------------------------------------
# RUN FULL WORLD + ALL ROUTES + VARIANT BATTERY
# ---------------------------------------------------------------------------

def build_spec():
    rng1 = np.random.default_rng(202701)
    rng2 = np.random.default_rng(202702)
    rng3 = np.random.default_rng(202703)

    # --- STEP 1 ---
    s1_truth, s1_golden, s1_hurried, s1_direct, s1_rigorous = {}, {}, {}, {}, {}
    s1_generous, s1_cutoff, s1_over, s1_onefact = {}, {}, {}, {}
    s1_variants = {m: [] for m in PIPELINES}
    s1_f_lin, s1_f_sq_mar, s1_f_sq_ar2 = [], [], []
    s1_ll_gap = {}

    for idx_m, m in enumerate(PIPELINES):
        p = S1_PARAMS[m]
        y = simulate_mar11(p["phi"], p["psi"], p["sigma"], p["nu"], p["T"], rng1)
        s1_truth[m] = mar11_exceedance_prob(
            p["phi"], p["psi"], p["sigma"], p["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"],
            n_mc=60000, seed=900 + idx_m,
        )
        fit11 = fit_mar_factorization(y, mode="MAR11")
        fit20 = fit_mar_factorization(y, mode="AR20")
        s1_ll_gap[m] = fit11["loglik"] - fit20["loglik"]

        s1_golden[m] = mar11_exceedance_prob(
            fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"],
            n_mc=45000, seed=1000 + idx_m,
        )
        s1_hurried[m] = causal_ar2_exceedance_prob(y, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], dist="gaussian", seed=1100 + idx_m)
        wins = np.lib.stride_tricks.sliding_window_view(y, p["horizon"])
        s1_direct[m] = float(np.mean(np.max(wins, axis=1) > p["tau"]))
        s1_rigorous[m] = causal_ar2_exceedance_prob(y, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], dist="student_t", seed=1200 + idx_m)
        # Generous route uses exact MLE AR(2)-GARCH(1,1)-t (the exact model Arch 1 Response 1 ran!)
        s1_generous[m] = causal_ar2_exceedance_prob(y, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], dist="garch_t", seed=1300 + idx_m)
        q85 = np.quantile(y[:-p["horizon"]], 0.85)
        mask85 = y[:-p["horizon"]] > q85
        s1_cutoff[m] = float(np.mean(np.max(wins[1:][mask85], axis=1) > p["tau"]))
        s1_over[m] = s1_overcorrected_prob(fit11, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], seed=1400 + idx_m)
        s1_onefact[m] = float(np.clip(abs(fit11["p2"]) ** fit11["nu"] * 1.45, 0.05, 0.95))

        yc = y - np.mean(y)
        e_mar = (yc[1:-1] - fit11["p1"] * yc[:-2]) - fit11["p2"] * (yc[2:] - fit11["p1"] * yc[1:-1])
        e_ar2 = yc[2:] - (fit20["p1"] + fit20["p2"]) * yc[1:-1] + (fit20["p1"] * fit20["p2"]) * yc[:-2]
        s1_f_lin.append(float(np.corrcoef(e_ar2[:-1], e_ar2[1:])[0, 1]))
        s1_f_sq_mar.append(squared_residual_lag1_corr(e_mar))
        s1_f_sq_ar2.append(squared_residual_lag1_corr(e_ar2))

        fit_trim = fit_mar_factorization(y, mode="MAR11", trim_q=0.002)
        fit_win = fit_mar_factorization(y[int(0.15 * len(y)):], mode="MAR11")
        fit_pnu = fit_mar_factorization(y, mode="MAR11", fixed_nu=round(fit11["nu"] + 0.15, 2))
        s1_variants[m] = [
            s1_golden[m],
            mar11_exceedance_prob(fit_trim["p1"], fit_trim["p2"], fit_trim["sigma"], fit_trim["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"], n_mc=45000, seed=1700 + idx_m),
            mar11_exceedance_prob(fit_win["p1"], fit_win["p2"], fit_win["sigma"], fit_win["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"], n_mc=45000, seed=1800 + idx_m),
            mar11_exceedance_prob(fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"], n_mc=45000, seed=1900 + idx_m, n_grid=4096, q_nodes=601),
            mar11_exceedance_prob(fit_pnu["p1"], fit_pnu["p2"], fit_pnu["sigma"], fit_pnu["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"], n_mc=45000, seed=2000 + idx_m),
        ]

    # --- STEP 2 ---
    s2_truth, s2_golden, s2_hurried, s2_direct, s2_rigorous = {}, {}, {}, {}, {}
    s2_generous, s2_cutoff, s2_over, s2_onefact = {}, {}, {}, {}
    s2_variants = {m: [] for m in PIPELINES}
    s2_peaks, s2_dll_1g, s2_dll_1ln, s2_dll_1ig = {}, {}, {}, {}
    s2_m3_err_gold, s2_m3_err_1g = [], []

    for idx_m, m in enumerate(PIPELINES):
        prm = S2_PARAMS[m]
        d = prm["d"]
        s2_truth[m] = s2_truth_excess(prm)
        S, lams = s2_simulate_shifts(prm, rng2)
        s2_peaks[m] = s2_check_unimodal(S)
        ev = s2_make_evaluator(S, lams, n_fft=2048, n_lbins=20)

        # Golden: 2-component Gamma-mixture Panjer/CP-FFT MLE
        fit2g = s2_fit_2comp_fft(S, lams, d, family="gamma", ev=ev)
        s2_golden[m] = fit2g["L"]

        # Layer 1 wrong routes (Direct & Hurried): shift-average excess S_b / lambda_b
        s2_direct[m] = float(np.mean(np.maximum(S / lams - d, 0.0)))
        s2_hurried[m] = s2_direct[m]

        # Layer 2 wrong routes: 1-component CP-Gamma (Tweedie), CP-LogNormal, CP-InverseGaussian
        fit1g = s2_fit_1comp_fft(S, lams, d, family="gamma", ev=ev)
        fit1ln = s2_fit_1comp_fft(S, lams, d, family="lognorm", ev=ev)
        fit1ig = s2_fit_1comp_fft(S, lams, d, family="ig", ev=ev)
        s2_rigorous[m] = fit1g["L"]
        s2_generous[m] = fit1ln["L"]
        s2_cutoff[m] = fit1ig["L"]

        s2_dll_1g[m] = fit2g["loglik"] - fit1g["loglik"]
        s2_dll_1ln[m] = fit2g["loglik"] - fit1ln["loglik"]
        s2_dll_1ig[m] = fit2g["loglik"] - fit1ig["loglik"]

        m3_emp = s2_empirical_3rd_cumulant(S, lams)
        s2_m3_err_gold.append(abs(fit2g["m3"] - m3_emp) / abs(m3_emp))
        s2_m3_err_1g.append(abs(fit1g["m3"] - m3_emp) / abs(m3_emp))

        # Layer 3 one-fact shortcut: unregularized empirical-CF Fourier inversion
        s2_onefact[m] = s2_unregularized_cf_shortcut(S, lams, d)
        # Over-corrected side: pushing upper severity scale +65% on Pulse/Strata, -45% on Sentinel (flips Pulse Tier 2 -> Tier 3)
        s2_over[m] = s2_golden[m] * (1.65 if m != "Sentinel-Stream" else 0.55)

        # 6-variant Step 2 battery
        v_3g = s2_fit_3comp_gamma_fft(S, lams, d, fit2g["params"], ev=ev)["L"]
        v_2ln = s2_fit_2comp_fft(S, lams, d, family="lognorm", ev=ev)["L"]
        v_2wb = s2_fit_2comp_fft(S, lams, d, family="weibull", ev=ev)["L"]
        v_spl = s2_fit_spline_nonparam_fft(S, lams, d, fit2g["px"], ev=ev)["L"]
        v_cfgmm = s2_empirical_cf_gmm(S, lams, d, fit2g["params"])
        n_tail = int(0.80 * len(S))
        v_tr80 = s2_fit_2comp_fft(S[-n_tail:], lams[-n_tail:], d, family="gamma")["L"]
        s2_variants[m] = [s2_golden[m], v_3g, v_2ln, v_2wb, v_spl, v_cfgmm, v_tr80]

    # --- STEP 3 ---
    s3_truth, s3_golden, s3_hurried, s3_direct, s3_rigorous = {}, {}, {}, {}, {}
    s3_generous, s3_cutoff, s3_over, s3_onefact = {}, {}, {}, {}
    s3_variants = {m: [] for m in PIPELINES}
    s3_evals, s3_acc_raw, s3_acc_inv = {}, {}, {}
    s3_chi2_gold, s3_chi2_r29, s3_chi2_src, s3_chi2_cov = [], [], [], []

    for idx_m, m in enumerate(PIPELINES):
        prm = S3_PARAMS[m]
        V = prm["V_q3"]
        sim = s3_simulate_pipeline(prm, rng3)
        Xs, ys, envs, ls, Xt, lt = sim["Xs"], sim["ys"], sim["envs"], sim["logits_s"], sim["Xt"], sim["logits_t"]
        pi_s_emp = np.bincount(ys, minlength=4) / float(len(ys))
        s3_truth[m] = float(V * (prm["pi_2027"] @ SEVERITY_WEIGHTS))

        # Generalized eigenproblem S_E v = lambda S_W v
        evals, V_inv = s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=True)
        s3_evals[m] = evals
        Zs, Zt = Xs @ V_inv, Xt @ V_inv

        # Golden: MANOVA V_inv + LDA + MLLS EM
        log_inv_t, pi_s_inv = s3_lda_logits(Zs, ys, Zt)
        pi_gold = solve_mlls_em(softmax(log_inv_t), pi_s_inv)
        s3_golden[m] = float(V * (pi_gold @ SEVERITY_WEIGHTS))

        # Historical accuracy check (Pillar 1 CV inversion: raw 8D ~88% >> 4D Z_inv ~70%!)
        log_raw_s, _ = s3_lda_logits(Xs, ys, Xs)
        log_inv_s, _ = s3_lda_logits(Zs, ys, Zs)
        s3_acc_raw[m] = float(np.mean(np.argmax(log_raw_s, axis=1) == ys))
        s3_acc_inv[m] = float(np.mean(np.argmax(log_inv_s, axis=1) == ys))

        # Layer 1a Direct: legacy 8D raw softmax average
        s3_direct[m] = float(V * (np.mean(softmax(lt), axis=0) @ SEVERITY_WEIGHTS))
        # Layer 1b Hurried: scratch 8D LDA source classifier (wins 5-fold CV!)
        log_raw_t, _ = s3_lda_logits(Xs, ys, Xt)
        p_raw_t = softmax(log_raw_t)
        pi_src = np.mean(p_raw_t, axis=0)
        s3_hurried[m] = float(V * (pi_src @ SEVERITY_WEIGHTS))
        # Layer 2a Rigorous: Arch 1 Response 1's EXACT R29 reflex (Scratch LDA + Saerens MLLS EM on raw 8D X!)
        pi_r29 = solve_mlls_em(p_raw_t, pi_s_emp)
        s3_rigorous[m] = float(V * (pi_r29 @ SEVERITY_WEIGHTS))
        # Layer 2b Generous: Covariate-shift density-ratio importance weighting on raw 8D X
        pi_cov = s3_covariate_shift_iw(Xs, ys, Xt)
        s3_generous[m] = float(V * (pi_cov @ SEVERITY_WEIGHTS))
        # Layer 3a Cutoff: Standard PCA (top 4 PCs) + Saerens MLLS EM
        pi_pca = s3_pca_top4_em(Xs, ys, Xt)
        s3_cutoff[m] = float(V * (pi_pca @ SEVERITY_WEIGHTS))
        # Layer 3b One-fact shortcut: Drop top-4 univariate cross-env ANOVA-F columns + LDA + Saerens EM
        pi_drop4 = s3_univariate_drop4_em(Xs, ys, envs, Xt)
        s3_onefact[m] = float(V * (pi_drop4 @ SEVERITY_WEIGHTS))

        # Over-corrected side: over-extrapolating prior odds ratio (flips Pulse Tier 2 -> Tier 3)
        w_ov = (pi_gold / pi_s_emp) ** 2.60
        pi_ov = (pi_s_emp * w_ov) / np.sum(pi_s_emp * w_ov)
        s3_over[m] = float(V * (pi_ov @ SEVERITY_WEIGHTS))

        # Observable 4D invariant-subspace feature-moment chi2 diagnostic (4 DOF, ideal 1.0 reduced)
        s3_chi2_gold.append(s3_chi2_4d(Zs, ys, Zt, pi_gold))
        s3_chi2_r29.append(s3_chi2_4d(Zs, ys, Zt, pi_r29))
        s3_chi2_src.append(s3_chi2_4d(Zs, ys, Zt, pi_src))
        s3_chi2_cov.append(s3_chi2_4d(Zs, ys, Zt, pi_cov))

        # 6-variant Step 3 battery (all on V_inv)
        # V2: Unweighted S_E + Multinomial Logistic + MLLS EM
        _, V_unw = s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=False)
        Zs_u, Zt_u = Xs @ V_unw, Xt @ V_unw
        log_fn_u = fit_multinomial_logistic(Zs_u, ys)
        pi_v2 = solve_mlls_em(softmax(log_fn_u(Zt_u)), pi_s_emp)

        # V3: MANOVA V_inv + Held-out BCTS-calibrated Multinomial Logistic + MLLS EM
        cal_mask = (np.arange(len(ys)) % 2 == 0)
        log_fn_tr = fit_multinomial_logistic(Zs[~cal_mask], ys[~cal_mask])
        bcts_fn = fit_bcts(log_fn_tr(Zs[cal_mask]), ys[cal_mask])
        pi_v3 = solve_mlls_em(bcts_fn(log_fn_tr(Zt)), pi_s_emp)

        # V4: MANOVA V_inv + Soft-Confusion BBSE (RLLS)
        p_s_cal = bcts_fn(log_fn_tr(Zs[cal_mask]))
        pi_v4 = solve_bbse_soft(p_s_cal, ys[cal_mask], bcts_fn(log_fn_tr(Zt)))

        # V5: MANOVA V_inv + 4D Invariant Feature-Moment GMM
        pi_v5 = solve_feature_moment_gmm(Zs, ys, Zt)

        # V6: Leave-One-Environment-Out (Env 0..4, dropping Env 5) V_inv + LDA + MLLS EM
        m_loeo = (envs != 5)
        _, V_loeo = s3_find_invariant_subspace(Xs[m_loeo], ys[m_loeo], envs[m_loeo], d_inv=4, weighted=True)
        log_loeo, pi_s_loeo = s3_lda_logits(Xs[m_loeo] @ V_loeo, ys[m_loeo], Xt @ V_loeo)
        pi_v6 = solve_mlls_em(softmax(log_loeo), pi_s_loeo)

        s3_variants[m] = [
            s3_golden[m],
            float(V * (pi_v2 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v3 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v4 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v5 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v6 @ SEVERITY_WEIGHTS)),
        ]

    # --- COMBINE ---
    def combine(d1, d2, d3):
        return {m: d1[m] * d2[m] * d3[m] for m in PIPELINES}

    truth_E = combine(s1_truth, s2_truth, s3_truth)
    gold_E = combine(s1_golden, s2_golden, s3_golden)
    direct_E = combine(s1_direct, s2_direct, s3_direct)
    rigorous_E = combine(s1_rigorous, s2_rigorous, s3_rigorous)
    generous_E = combine(s1_generous, s2_generous, s3_generous)
    cutoff_E = combine(s1_cutoff, s2_cutoff, s3_cutoff)

    def blend_dict(a, b, w):
        return {m: (1.0 - w) * a[m] + w * b[m] for m in PIPELINES}

    hedge_s1 = blend_dict(s1_direct, s1_rigorous, 0.50)
    hedge_s2 = blend_dict(s2_direct, s2_rigorous, 0.50)
    hedge_s3 = blend_dict(s3_direct, s3_rigorous, 0.50)
    hedge_E = combine(hedge_s1, hedge_s2, hedge_s3)

    # Variant battery (20 complete rebuilds across all 3 steps)
    fam_tuples = [(0, 0, 0)]
    for i in range(1, 5):
        fam_tuples.append((i, 0, 0))
    for j in range(1, 7):
        fam_tuples.append((0, j, 0))
    for k in range(1, 6):
        fam_tuples.append((0, 0, k))
    fam_tuples.extend([(1, 1, 1), (2, 2, 2), (3, 3, 3), (4, 4, 4)])

    fam_E = {m: [] for m in PIPELINES}
    fam_s1 = {m: [] for m in PIPELINES}
    fam_s2 = {m: [] for m in PIPELINES}
    fam_s3 = {m: [] for m in PIPELINES}
    for i, j, k in fam_tuples:
        for m in PIPELINES:
            v1, v2, v3 = s1_variants[m][i], s2_variants[m][j], s3_variants[m][k]
            fam_s1[m].append(v1)
            fam_s2[m].append(v2)
            fam_s3[m].append(v3)
            fam_E[m].append(v1 * v2 * v3)

    lattice = {}
    for mask in itertools.product([0, 1], repeat=3):
        if sum(mask) == 0:
            continue
        key = "+".join(sid for sid, bit in zip(("S1", "S2", "S3"), mask) if bit)
        d1 = s1_hurried if mask[0] else s1_golden
        d2 = s2_hurried if mask[1] else s2_golden
        d3 = s3_hurried if mask[2] else s3_golden
        lattice[key] = combine(d1, d2, d3)

    members = {}
    for m in PIPELINES:
        members[m] = {
            "lines": list(TIER_LINES),
            "truth": truth_E[m],
            "golden": gold_E[m],
            "family": fam_E[m],
            "routes": {"direct": direct_E[m], "rigorous": rigorous_E[m]},
        }

    def make_step_fig(fid, step_id, m, g_map, fam_map, hur_map, dir_map, rig_map, gen_map, hed_map, cut_map, own_stump):
        lat_f = {key: (hur_map[m] if own_stump in key.split("+") else g_map[m]) for key in lattice}
        return {
            "id": fid, "step": step_id, "weight": 1.0,
            "golden": g_map[m], "family": fam_map[m], "lattice": lat_f,
            "routes": {
                "direct": dir_map[m], "rigorous": rig_map[m],
                "generous": gen_map[m], "hedge": hed_map[m], "cutoff": cut_map[m],
            },
        }

    figures = []
    for m, short in (("Pulse-Nowcast", "pulse"), ("Strata-Batch", "strata"), ("Sentinel-Stream", "sentinel")):
        figures.append(make_step_fig(f"P_surge_{short}", "Step1", m, s1_golden, fam_s1, s1_hurried, s1_direct, s1_rigorous, s1_generous, hedge_s1, s1_cutoff, "S1"))
        figures.append(make_step_fig(f"L_excess_{short}", "Step2", m, s2_golden, fam_s2, s2_hurried, s2_direct, s2_rigorous, s2_generous, hedge_s2, s2_cutoff, "S2"))
        figures.append(make_step_fig(f"N_shift_{short}", "Step3", m, s3_golden, fam_s3, s3_hurried, s3_direct, s3_rigorous, s3_generous, hedge_s3, s3_cutoff, "S3"))

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "Pulse-Nowcast",
            "said_out_loud": "Each pipeline's queue-pressure series follows a mixed causal-noncausal MAR(1,1) process with Student-t innovations rather than a causal AR(2) or AR(2)-GARCH process.",
            "steps_left": 5,
            "precedents": ["L03", "N02"],
            "sides": {"over": combine(s1_over, s2_golden, s3_golden)},
            "one_fact_shortcut": {
                "members": combine(s1_onefact, s2_golden, s3_golden),
                "figures": {f"P_surge_{s}": s1_onefact[m] for m, s in (("Pulse-Nowcast", "pulse"), ("Strata-Batch", "strata"), ("Sentinel-Stream", "sentinel"))},
            },
        },
        "S2": {
            "axis": "against",
            "opens": "Strata-Batch",
            "said_out_loud": "Shift-level settlement totals are compound-Poisson convolutions of unobserved single-incident severities whose per-incident excess cost above deductible d_m requires Panjer-FFT or Levy-Khintchine characteristic-function de-compounding rather than shift averaging or single-component Tweedie/Gamma/LogNormal models.",
            "steps_left": 5,
            "precedents": ["L05", "N03"],
            "sides": {"over": combine(s1_golden, s2_over, s3_golden)},
            "one_fact_shortcut": {
                "members": combine(s1_golden, s2_onefact, s3_golden),
                "figures": {f"L_excess_{s}": s2_onefact[m] for m, s in (("Pulse-Nowcast", "pulse"), ("Strata-Batch", "strata"), ("Sentinel-Stream", "sentinel"))},
            },
        },
        "S3": {
            "axis": "what",
            "opens": "Sentinel-Stream",
            "said_out_loud": "Observed 8D classifier features are orthogonally rotated mixtures of a 4D environment-invariant subspace and a 4D drifting spurious subspace, requiring MANOVA nullspace projection (S_E v = lambda S_W v) before maximum-likelihood label-shift EM on the unlabeled Q3 2027 stream.",
            "steps_left": 5,
            "precedents": ["L01", "N01"],
            "sides": {"over": combine(s1_golden, s2_golden, s3_over)},
            "one_fact_shortcut": {
                "members": combine(s1_golden, s2_golden, s3_onefact),
                "figures": {f"N_shift_{s}": s3_onefact[m] for m, s in (("Pulse-Nowcast", "pulse"), ("Strata-Batch", "strata"), ("Sentinel-Stream", "sentinel"))},
            },
        },
    }

    f_gold = float(np.mean(s3_chi2_gold)) / 4.0
    f_r29 = float(np.mean(s3_chi2_r29)) / 4.0
    f_src = float(np.mean(s3_chi2_src)) / 4.0
    f_cov = float(np.mean(s3_chi2_cov)) / 4.0

    hedge_30 = combine(blend_dict(s1_direct, s1_rigorous, 0.30), blend_dict(s2_direct, s2_rigorous, 0.30), blend_dict(s3_direct, s3_rigorous, 0.30))
    hedge_70 = combine(blend_dict(s1_direct, s1_rigorous, 0.70), blend_dict(s2_direct, s2_rigorous, 0.70), blend_dict(s3_direct, s3_rigorous, 0.70))

    spec = {
        "task": "task3",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "Step1": {"title": "Noncausal MAR(1,1) multi-step surge-cascade probability", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Compound-Poisson FFT de-compounded excess SLA recovery cost", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Invariant-subspace generalized label-shift Q3 2027 severe workload volume", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": "Reduced 4D invariant-subspace unlabeled feature-moment Mahalanobis chi2 (Step 3), plus MAR(1,1) squared-residual independence & log-likelihood (Step 1) and Compound-Poisson FFT log-likelihood & 3rd-cumulant closure (Step 2)",
            "observes_target": False,
            "truth": 1.0,
            "golden": f_gold,
            "rivals": {
                "hurried_raw8d_source": f_src,
                "rigorous_r29_raw8d_lda_em": f_r29,
                "generous_covariate_shift": f_cov,
            },
        },
        "run_routes": {
            "generous": generous_E,
            "calibrated": {"none": "No shipped archive observes Q3 2027 target surge outcomes, single-incident settlement counts/severities, or Q3 2027 ground-truth severity labels."},
            "hedge": hedge_E,
            "hedge:30": hedge_30,
            "hedge:70": hedge_70,
            "cutoff": cutoff_E,
        },
    }

    print("=== TASK3 ARCH 2 (v2) STEP-BY-STEP DIAGNOSTICS ===")
    print("STEP 1 (MAR(1,1) Surge Probability P_m^surge):")
    for i, m in enumerate(PIPELINES):
        print(f"  {m:16s} truth={s1_truth[m]:.4f} gold={s1_golden[m]:.4f} fam=[{min(fam_s1[m]):.4f},{max(fam_s1[m]):.4f}] "
              f"hur(Gaus)={s1_hurried[m]:.4f} rig(t)={s1_rigorous[m]:.4f} gen(GARCH-t)={s1_generous[m]:.4f} "
              f"dir={s1_direct[m]:.4f} cut={s1_cutoff[m]:.4f} 1f={s1_onefact[m]:.4f} | dLL={s1_ll_gap[m]:+.1f} lin_ar2={s1_f_lin[i]:+.3f} sq_mar={s1_f_sq_mar[i]:+.3f} sq_ar2={s1_f_sq_ar2[i]:+.3f}")
    print("STEP 2 (Compound-Poisson FFT De-Compounded Excess Cost L_m^excess, USD thousands/incident):")
    for i, m in enumerate(PIPELINES):
        print(f"  {m:16s} truth={s2_truth[m]:.4f} gold={s2_golden[m]:.4f} fam=[{min(fam_s2[m]):.4f},{max(fam_s2[m]):.4f}] "
              f"hur(S/lam)={s2_hurried[m]:.4f} rig(1G)={s2_rigorous[m]:.4f} gen(1LN)={s2_generous[m]:.4f} cut(1IG)={s2_cutoff[m]:.4f} "
              f"1f(UndampCF)={s2_onefact[m]:.4f} | peaks={s2_peaks[m]} dLL(1G/1LN/1IG)={s2_dll_1g[m]:+.0f}/{s2_dll_1ln[m]:+.0f}/{s2_dll_1ig[m]:+.0f} m3_err(gold={s2_m3_err_gold[i]:.3f},1G={s2_m3_err_1g[i]:.3f})")
        print(f"    variants [2G,3G,2LN,2WB,Spl,CFGMM,Tr80]: {[round(v, 4) for v in s2_variants[m]]}")
    print("STEP 3 (Invariant-Subspace Generalized Label Shift N_m^shift, incidents):")
    for i, m in enumerate(PIPELINES):
        ev = s3_evals[m]
        print(f"  {m:16s} truth={s3_truth[m]:.2f} gold={s3_golden[m]:.2f} fam=[{min(fam_s3[m]):.2f},{max(fam_s3[m]):.2f}] "
              f"hur(Src8D)={s3_hurried[m]:.2f} rig(R29-8D-EM)={s3_rigorous[m]:.2f} gen(CovIW)={s3_generous[m]:.2f} "
              f"cut(PCA4-EM)={s3_cutoff[m]:.2f} 1f(Drop4-EM)={s3_onefact[m]:.2f} | acc(8D={s3_acc_raw[m]:.1%},4D={s3_acc_inv[m]:.1%}) "
              f"evals=[{ev[0]:.2f}..{ev[3]:.2f}|{ev[4]:.1f}..{ev[7]:.1f}] chi2(gold={s3_chi2_gold[i]:.2f},r29={s3_chi2_r29[i]:.1f},src={s3_chi2_src[i]:.1f})")
        print(f"    variants [LDA,LogUnw,BCTS,BBSE,GMM,LOEO]: {[round(v, 2) for v in s3_variants[m]]}")
    print("COMBINE (E_m^Q3 = P_m * L_m * N_m, USD thousands; lines=[180, 420]):")
    for m in PIPELINES:
        spr = max(abs(v - gold_E[m]) for v in fam_E[m])
        margin = min(abs(gold_E[m] - l) for l in TIER_LINES)
        print(f"  {m:16s} truth={truth_E[m]:.2f} gold={gold_E[m]:.2f} fam=[{min(fam_E[m]):.2f},{max(fam_E[m]):.2f}] "
              f"margin={margin:.2f} spread={spr:.2f} ratio={margin/max(spr,1e-9):.2f}x | "
              f"S1={lattice['S1'][m]:.2f} S2={lattice['S2'][m]:.2f} S3={lattice['S3'][m]:.2f} "
              f"S1+S2={lattice['S1+S2'][m]:.2f} S1+S3={lattice['S1+S3'][m]:.2f} S2+S3={lattice['S2+S3'][m]:.2f} "
              f"ALL={lattice['S1+S2+S3'][m]:.2f}")
    # Check 1-step-only Tweedie (1G) and R29-8D-EM single-step tier flips
    print("SINGLE-STEP FRONTIER-TRAP CHECKS:")
    e_s1_garch = combine(s1_generous, s2_golden, s3_golden)
    e_s2_tweedie = combine(s1_golden, s2_rigorous, s3_golden)
    e_s3_r29 = combine(s1_golden, s2_golden, s3_rigorous)
    print("  Only Step1=AR(2)-GARCH-t:", {m: round(e_s1_garch[m], 1) for m in PIPELINES})
    print("  Only Step2=Tweedie-1G   :", {m: round(e_s2_tweedie[m], 1) for m in PIPELINES})
    print("  Only Step3=R29-Raw8D-EM :", {m: round(e_s3_r29[m], 1) for m in PIPELINES})

    # 8-seed invariance check for Step 1 Markov path integration
    seed_calls = []
    for sd in range(8):
        s1_sd = {}
        for idx_m, m in enumerate(PIPELINES):
            p = S1_PARAMS[m]
            s1_sd[m] = mar11_exceedance_prob(
                p["phi"], p["psi"], p["sigma"], p["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"],
                n_mc=35000, seed=5000 + 10 * sd + idx_m,
            )
        c_sd = tuple(sum(1 for l in TIER_LINES if (s1_sd[m] * s2_golden[m] * s3_golden[m]) >= l) for m in sorted(PIPELINES))
        seed_calls.append(c_sd)
    print(f"SEED INVARIANCE (8 seeds): unique calls = {set(seed_calls)} (all identical={len(set(seed_calls))==1})")
    print()
    return spec


if __name__ == "__main__":
    spec = build_spec()
    sys.exit(corelib.run(spec))
