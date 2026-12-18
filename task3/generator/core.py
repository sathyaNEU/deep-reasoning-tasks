#!/usr/bin/env python3
"""task3/generator/core.py -- Architecture 3 (v3) Level 5 mathematical-statistics core proof
(Alderbrook Statistical Computing Lab).

Domain: General Statistics & Data Science (regression-classification-model-diagnostics)
Objective: Forecasting & Predictive Modeling
Combination structure: policy_dial_or_rule_optimization (non-additive multiplicative product feeding
discrete SLA provisioning tier dial):
  E_m^Q3 (USD thousands) = P_m^surge (dimless prob) * L_m^excess (USD thousands / incident) * N_m^shift (incidents)

Three genuinely independent ALL-HARD mathematical-statistics steps (25 / 25 / 25 + 15 REC + 10 IF = 100):
  Step 1 (S1, axis=when):    Mixed causal-noncausal MAR(1,1) multi-step predictive density (Lanne-Saikkonen 2011;
                             Gourieroux-Jasiak 2016) vs causal AR(2), AR(2)-t, AR(2)-ARCH(1)-t (Arch 2 Run 1),
                             and AR(2)-GARCH(1,1)-t (Arch 1 Run 1). Held 0/25 undefeated 2-for-2.
  Step 2 (S2, axis=against): High-dimensional regression Central Variance Subspace (Li 1992 pHd; Cook-Weisberg 1991
                             SAVE; Cook-Li 2002 CVS; Li-Wang 2007 DR) for traceless indefinite conditional
                             heteroskedasticity on per-incident SLA recovery excess cost E[max(C - d_m, 0) | X in Q3]
                             vs unconditional excess, homoskedastic Gaussian OLS (passing Breusch-Pagan),
                             homoskedastic Student-t OLS (Level-2 false peak), 2-component scale-mixture OLS,
                             full degree-2 polynomial GCV Ridge, coordinate-wise White/GAM bootstrap, and
                             heteroskedastic 2-layer neural network trained on Gaussian NLL.
  Step 3 (S3, axis=what):    Armored multi-environment invariant-subspace generalized label shift (MANOVA nullspace
                             S_E v = lambda S_W v + calibrated MLLS EM) on 8D orthogonally rotated features with
                             epoch-varying heteroscedastic spurious covariance (Box's M p < 1e-100 in V_spu vs
                             homoscedastic p > 0.20 in V_inv) and decoupled non-Gaussian Q3 2027 spurious cloud
                             (Zt_spu indep Y_t), destroying raw-8D classifiers, R32 (raw-8D LDA + Saerens EM),
                             R37a (Arch 2 Run 1 score-anchored shared-S_W 8D GMM EM), R37b (full & tied target-cov
                             8D GMM EM), R37c (common-shift 8D GMM EM), covariate-shift IW, PCA+EM, and Drop4+EM.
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
# STEP 1: Mixed Causal-Noncausal MAR(1,1) World + Estimators (Undefeated 2-for-2)
# ---------------------------------------------------------------------------

S1_PARAMS = {
    "Pulse-Nowcast": {
        "phi": 0.26, "psi": 0.78, "sigma": 0.46, "nu": 2.65,
        "y_tm1": 2.35, "y_t": 3.30, "tau": 3.85, "horizon": 5, "T": 2000,
    },
    "Strata-Batch": {
        "phi": 0.46, "psi": 0.68, "sigma": 0.48, "nu": 2.75,
        "y_tm1": 2.10, "y_t": 3.15, "tau": 3.60, "horizon": 5, "T": 2000,
    },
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


def mar11_is_exceedance_prob(phi, psi, sigma, nu, y_tm1, y_t, tau, horizon=5, n_mc=60000, seed=799):
    """Zero-discretization exact Gourieroux-Jasiak importance-sampling estimator (no Markov grid!).
    Given u_0 = y_t - phi*y_{t-1}, draw future innovations (eps_1..eps_{H-1}) and terminal u_H ~ stationary f_u
    by backward recursion u_{H+j} -> u_H, then compute u_1..u_{H-1} backward from u_H and weight by f_eps(u_0 - psi*u_1).
    """
    rng = np.random.default_rng(seed)
    u0 = y_t - phi * y_tm1
    # Exact draw of stationary u_H = sum_{j=0}^{59} psi^j eps_{H+j}
    L_tail = 60
    pows = psi ** np.arange(L_tail)
    u_H = (sigma * rng.standard_t(nu, size=(n_mc, L_tail))) @ pows
    eps_path = sigma * rng.standard_t(nu, size=(n_mc, horizon - 1))
    u_path = np.zeros((n_mc, horizon))
    u_path[:, horizon - 1] = u_H
    for h in range(horizon - 2, -1, -1):
        u_path[:, h] = psi * u_path[:, h + 1] + eps_path[:, h]
    # Exact importance weight: conditional density p(u_1..u_H | u_0) propto f_eps(u_0 - psi*u_1) * p_joint(u_1..u_H)
    log_w = student_t_logpdf(u0 - psi * u_path[:, 0], sigma, nu)
    log_w -= np.max(log_w)
    w = np.exp(log_w)
    w /= np.sum(w)
    y_cur = np.full(n_mc, y_t)
    max_y = np.full(n_mc, -1e9)
    for h in range(horizon):
        y_cur = phi * y_cur + u_path[:, h]
        max_y = np.maximum(max_y, y_cur)
    return float(np.sum(w * (max_y > tau)))


def causal_ar2_garch_arch_t_prob(y, y_tm1, y_t, tau, horizon=5, arch_only=False, n_mc=35000, seed=1300):
    """Exact MLE AR(2)-GARCH(1,1)-t (Arch 1 Run 1) or AR(2)-ARCH(1)-t (Arch 2 Run 1)."""
    yc = y - np.mean(y)
    X = np.column_stack([yc[1:-1], yc[:-2]])
    a1_0, a2_0 = np.linalg.lstsq(X, yc[2:], rcond=None)[0]
    e0 = yc[2:] - (a1_0 * yc[1:-1] + a2_0 * yc[:-2])
    v0 = float(np.var(e0))

    def nll(th):
        if arch_only:
            a1, a2, log_om, la, lnu = th
            al = special.expit(la) * 0.85
            be = 0.0
        else:
            a1, a2, log_om, la, lb, lnu = th
            al = special.expit(la) * 0.45
            be = special.expit(lb) * (0.98 - al)
        om = math.exp(log_om)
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

    if arch_only:
        st = [a1_0, a2_0, math.log(0.45 * v0), -0.6, math.log(1.0)]
    else:
        st = [a1_0, a2_0, math.log(0.10 * v0), -1.2, 1.2, math.log(1.0)]
    res = optimize.minimize(nll, st, method="Nelder-Mead", options={"maxiter": 1400})
    if arch_only:
        a1, a2, log_om, la, lnu = res.x
        al, be = special.expit(la) * 0.85, 0.0
    else:
        a1, a2, log_om, la, lb, lnu = res.x
        al = special.expit(la) * 0.45
        be = special.expit(lb) * (0.98 - al)
    om = math.exp(log_om)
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
    if dist == "garch_t":
        return causal_ar2_garch_arch_t_prob(y, y_tm1, y_t, tau, horizon, arch_only=False, n_mc=n_mc, seed=seed)
    if dist == "arch_t":
        return causal_ar2_garch_arch_t_prob(y, y_tm1, y_t, tau, horizon, arch_only=True, n_mc=n_mc, seed=seed)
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
    """Over-corrected S1: pushing causal and noncausal persistence past fitted values (flips Pulse Tier 2 -> Tier 3)."""
    phi_over = min(0.88, fit11["p1"] + 0.28)
    psi_over = min(0.95, fit11["p2"] + 0.22)
    return mar11_exceedance_prob(phi_over, psi_over, fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, horizon, n_mc, seed)


def squared_residual_lag1_corr(e):
    cap = np.quantile(np.abs(e), 0.99)
    e2 = np.clip(e, -cap, cap) ** 2
    return float(np.corrcoef(e2[:-1], e2[1:])[0, 1])


# ---------------------------------------------------------------------------
# STEP 2 (NEW v3): Central Variance Subspace (pHd / SAVE / DR) Traceless Indefinite
# Conditional Heteroskedasticity on Per-Incident Direct SLA Recovery Cost
# C_i = mu0 + b_scale*(b_lin^T X_i) + sigma(X_i) * eps_i, X_i ~ N(0, I_p), p = 56
# log sigma(X) = log(s0) + gamma * tanh(kappa * ((v_+^T X)^2 - (v_-^T X)^2))
# Estimand: L_m = E[max(C_m - d_m, 0) | X in Q3_operating_cohort_m] (USD thousands/incident).
# ---------------------------------------------------------------------------

S2_P = 64
S2_N = 10000
S2_NQ3 = 250

S2_PARAMS = {
    # Pulse-Nowcast: Q3 cohort sits in high-tension (+v_+) quadrant -> homosked/Student-t/Poly2/MLP UNDERESTIMATE
    "Pulse-Nowcast": {
        "mu0": 16.40, "b_scale": 2.45, "s0": 1.62, "gam": 0.94, "kap": 0.44,
        "d": 16.65, "zl_mean": 0.05, "zp_tgt": 1.92, "zm_tgt": 0.22,
        "dir_seed": 4101, "q3_seed": 4201,
    },
    # Strata-Batch: Q3 cohort sits in high-tension (+v_+) quadrant -> homosked/Student-t/Poly2/MLP UNDERESTIMATE
    "Strata-Batch": {
        "mu0": 17.10, "b_scale": 2.80, "s0": 1.92, "gam": 0.94, "kap": 0.44,
        "d": 17.35, "zl_mean": 0.06, "zp_tgt": 1.94, "zm_tgt": 0.20,
        "dir_seed": 4102, "q3_seed": 4202,
    },
    # Sentinel-Stream: Q3 cohort sits in damped-tension (v_-) quadrant -> homosked/Student-t/Poly2/MLP OVERESTIMATE
    "Sentinel-Stream": {
        "mu0": 17.60, "b_scale": 3.05, "s0": 2.08, "gam": 0.94, "kap": 0.44,
        "d": 17.65, "zl_mean": 0.08, "zp_tgt": 0.20, "zm_tgt": 1.94,
        "dir_seed": 4113, "q3_seed": 4213,
    },
}


def s2_dense_directions(p, seed):
    r = np.random.default_rng(seed)
    while True:
        Q, _ = np.linalg.qr(r.standard_normal((p, 3)))
        if np.max(np.abs(Q)) < 0.27:
            return Q[:, 0], Q[:, 1], Q[:, 2]


def s2_true_sigma(Xmat, vp, vm, prm):
    zp = Xmat @ vp
    zm = Xmat @ vm
    return prm["s0"] * np.exp(prm["gam"] * np.tanh(prm["kap"] * (zp ** 2 - zm ** 2)))


def s2_simulate_pipeline(prm, rng):
    p, n, n_q3 = S2_P, S2_N, S2_NQ3
    b_lin, vp, vm = s2_dense_directions(p, prm["dir_seed"])
    X = rng.standard_normal((n, p))
    sig = s2_true_sigma(X, vp, vm, prm)
    C = prm["mu0"] + prm["b_scale"] * (X @ b_lin) + sig * rng.standard_normal(n)

    # Interior Q3 operating cohort (symmetric random signs on vp, vm so coordinate means ~ 0 and ||x|| ~ sqrt(p))
    rq = np.random.default_rng(prm["q3_seed"])
    Xq = rq.standard_normal((n_q3, p))
    for vec, target, sd_t, sym in (
        (b_lin, prm["zl_mean"], 0.25, False),
        (vp, prm["zp_tgt"], 0.30, True),
        (vm, prm["zm_tgt"], 0.30, True),
    ):
        cur = Xq @ vec
        if sym:
            signs = rq.choice([-1.0, 1.0], size=n_q3)
            want = signs * np.abs(rq.normal(target, sd_t, size=n_q3))
        else:
            want = rq.normal(target, sd_t, size=n_q3)
        Xq = Xq + np.outer(want - cur, vec)

    mu_q = prm["mu0"] + prm["b_scale"] * (Xq @ b_lin)
    sig_q = s2_true_sigma(Xq, vp, vm, prm)
    zz = (mu_q - prm["d"]) / sig_q
    truth_L = float(np.mean(sig_q * (zz * stats.norm.cdf(zz) + stats.norm.pdf(zz))))
    return {"X": X, "C": C, "Xq": Xq, "b_lin": b_lin, "vp": vp, "vm": vm, "truth_L": truth_L}


def s2_gauss_excess(Xmat, sig_vec, beta, d):
    mu = beta[0] + Xmat @ beta[1:]
    zz = (mu - d) / sig_vec
    return float(np.mean(sig_vec * (zz * stats.norm.cdf(zz) + stats.norm.pdf(zz))))


def s2_phd_init(X, res, method="log_phd"):
    """Extract initial indefinite variance directions (vp0, vm0) via Log-r^2 pHd, SAVE, or Directional Regression."""
    n, p = X.shape
    Xc = X - X.mean(axis=0)
    S_ih = linalg.inv(linalg.sqrtm(np.cov(Xc, rowvar=False)).real)
    Xw = Xc @ S_ih
    r2 = res ** 2
    lr2 = np.log(r2 + 1e-4)
    if method == "log_phd":
        w = lr2 - lr2.mean()
        M = (Xw.T * w) @ Xw / n
        ev, ec = linalg.eigh(M)
        return S_ih @ ec[:, -1], S_ih @ ec[:, 0], ev
    elif method == "save":
        H = 8
        edges = np.quantile(np.abs(res), np.linspace(0.0, 1.0, H + 1))
        edges[0] -= 1e-9
        edges[-1] += 1e-9
        M = np.zeros((p, p))
        for h in range(H):
            mh = (np.abs(res) >= edges[h]) & (np.abs(res) < edges[h + 1])
            Ch = np.cov(Xw[mh], rowvar=False)
            diff = np.eye(p) - Ch
            M += (np.sum(mh) / float(n)) * (diff @ diff)
        ev, ec = linalg.eigh(M)
        U2 = ec[:, -2:]
        # Orient top-2 SAVE directions by sign of log-r^2 quadratic covariance
        M_orient = (U2.T @ (((Xw.T * (lr2 - lr2.mean())) @ Xw) / n) @ U2)
        oe, oc = linalg.eigh(M_orient)
        V2 = S_ih @ (U2 @ oc)
        return V2[:, 1], V2[:, 0], ev
    elif method == "dr":
        # Li & Wang (2007) Directional Regression on |res| slices
        H = 8
        edges = np.quantile(np.abs(res), np.linspace(0.0, 1.0, H + 1))
        edges[0] -= 1e-9
        edges[-1] += 1e-9
        A = np.zeros((p, p))
        B = np.zeros((p, p))
        c_sum = 0.0
        for h in range(H):
            mh = (np.abs(res) >= edges[h]) & (np.abs(res) < edges[h + 1])
            ph = float(np.sum(mh)) / n
            Xh = Xw[mh]
            eh = Xh.mean(axis=0)
            Eh = (Xh.T @ Xh) / max(len(Xh), 1)
            A += ph * (Eh @ Eh)
            B += ph * np.outer(eh, eh)
            c_sum += ph * float(eh @ eh)
        M_dr = 2.0 * (A - np.eye(p)) + 2.0 * (B @ B) + 2.0 * c_sum * B
        ev, ec = linalg.eigh(M_dr)
        U2 = ec[:, -2:]
        M_orient = (U2.T @ (((Xw.T * (lr2 - lr2.mean())) @ Xw) / n) @ U2)
        oe, oc = linalg.eigh(M_orient)
        V2 = S_ih @ (U2 @ oc)
        return V2[:, 1], V2[:, 0], ev
    raise ValueError(method)


def s2_fit_indef_gls_mle(X, C, vp0, vm0, link="tanh", l2_w=1e-4):
    """Exact rank-2 indefinite Central Variance Subspace heteroskedastic GLS MLE with analytical gradient."""
    n, p = X.shape
    xm = X.mean(axis=0)
    Xc = X - xm
    Xa = np.column_stack([np.ones(n), X])
    b_cur = np.linalg.lstsq(Xa, C, rcond=None)[0]
    r2_cur = (C - Xa @ b_cur) ** 2

    def link_fn(q):
        if link == "tanh":
            t = np.tanh(q)
            return t, 1.0 - t * t
        elif link == "arctan":
            return np.arctan(q), 1.0 / (1.0 + q * q)
        elif link == "rational":
            s = np.sqrt(1.0 + q * q)
            return q / s, 1.0 / (s * (1.0 + q * q))
        raise ValueError(link)

    def fg(th):
        a0 = th[0]
        g = th[1]
        wp = th[2 : 2 + p]
        wm = th[2 + p : 2 + 2 * p]
        zp = Xc @ wp
        zm = Xc @ wm
        q = zp * zp - zm * zm
        fq, dfq = link_fn(q)
        lv = np.clip(a0 + 2.0 * g * fq, -8.0, 8.0)
        v = np.exp(lv)
        nll = 0.5 * np.sum(lv + r2_cur / v + math.log(2.0 * math.pi)) + 0.5 * l2_w * (np.sum(wp * wp) + np.sum(wm * wm))
        dlv = 0.5 * (1.0 - r2_cur / v)
        ga0 = float(np.sum(dlv))
        gg = float(np.sum(dlv * 2.0 * fq))
        dq = dlv * (2.0 * g * dfq)
        gwp = 2.0 * (Xc.T @ (dq * zp)) + l2_w * wp
        gwm = -2.0 * (Xc.T @ (dq * zm)) + l2_w * wm
        return float(nll), np.concatenate([[ga0, gg], gwp, gwm])

    th0 = np.concatenate([[math.log(float(np.mean(r2_cur))), 0.85], vp0 * 0.65, vm0 * 0.65])
    rs1 = optimize.minimize(fg, th0, jac=True, method="L-BFGS-B", options={"maxiter": 320})
    a0, g = rs1.x[0], rs1.x[1]
    wp, wm = rs1.x[2 : 2 + p], rs1.x[2 + p : 2 + 2 * p]

    # Feasible GLS mean update weighted by 1 / v(X_i)
    q1 = (Xc @ wp) ** 2 - (Xc @ wm) ** 2
    fq1, _ = link_fn(q1)
    w_gls = np.exp(-np.clip(a0 + 2.0 * g * fq1, -8.0, 8.0))
    sw = np.sqrt(w_gls)
    b_gls = np.linalg.lstsq(Xa * sw[:, None], C * sw, rcond=None)[0]
    r2_cur = (C - Xa @ b_gls) ** 2

    rs2 = optimize.minimize(fg, rs1.x, jac=True, method="L-BFGS-B", options={"maxiter": 260})
    a0, g = rs2.x[0], rs2.x[1]
    wp, wm = rs2.x[2 : 2 + p], rs2.x[2 + p : 2 + 2 * p]

    def pred_sig(Xm):
        q = ((Xm - xm) @ wp) ** 2 - ((Xm - xm) @ wm) ** 2
        fq, _ = link_fn(q)
        return np.exp(0.5 * np.clip(a0 + 2.0 * g * fq, -8.0, 8.0))

    sig_in = pred_sig(X)
    z_std = (C - Xa @ b_gls) / sig_in
    ll_exact = float(-0.5 * np.sum(2.0 * np.log(sig_in) + z_std ** 2 + math.log(2.0 * math.pi)))
    return {
        "beta": b_gls, "pred_sig": pred_sig, "ll": ll_exact,
        "kurt_std": float(stats.kurtosis(z_std, fisher=False)),
        "wp": wp, "wm": wm, "xm": xm, "z_std": z_std,
    }


def s2_spline_2d_on_subspace(X, C, Xq, fit_base, d):
    """Nonparametric 2D radial-basis / spline conditional variance regression on the estimated 2D CVS subspace."""
    xm = fit_base["xm"]
    wp_u = fit_base["wp"] / max(np.linalg.norm(fit_base["wp"]), 1e-8)
    wm_u = fit_base["wm"] / max(np.linalg.norm(fit_base["wm"]), 1e-8)
    Xa = np.column_stack([np.ones(len(X)), X])
    r2 = (C - Xa @ fit_base["beta"]) ** 2
    U_tr = np.column_stack([(X - xm) @ wp_u, (X - xm) @ wm_u])
    U_te = np.column_stack([(Xq - xm) @ wp_u, (Xq - xm) @ wm_u])
    # 2D symmetric basis in (u1^2, u2^2) on 5x5 knot grid
    g1 = np.linspace(0.0, 6.0, 5)
    c1, c2 = np.meshgrid(g1, g1)
    centers = np.column_stack([c1.ravel(), c2.ravel()])

    def feat(U):
        U2 = np.clip(U ** 2, 0.0, 8.0)
        d2 = np.sum((U2[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        return np.column_stack([np.ones(len(U)), np.exp(-d2 / (2.0 * 1.65 ** 2))])

    B_tr = feat(U_tr)
    B_te = feat(U_te)
    reg = 2.0

    def fg(w):
        lv = np.clip(B_tr @ w, -7.0, 7.0)
        v = np.exp(lv)
        nll = 0.5 * np.sum(lv + r2 / v) + 0.5 * reg * np.sum(w[1:] ** 2)
        dlv = 0.5 * (1.0 - r2 / v)
        grad = B_tr.T @ dlv
        grad[1:] += reg * w[1:]
        return float(nll), grad

    w0 = np.zeros(B_tr.shape[1])
    w0[0] = math.log(float(np.mean(r2)))
    rs = optimize.minimize(fg, w0, jac=True, method="BFGS", options={"maxiter": 180})
    sig_te = np.exp(0.5 * np.clip(B_te @ rs.x, -7.0, 7.0))
    return s2_gauss_excess(Xq, sig_te, fit_base["beta"], d)


def s2_fit_hom_student_t(res, beta_ols, Xq, d):
    sig0 = float(np.std(res, ddof=S2_P + 1))

    def nll(th):
        sc = math.exp(th[0])
        nu = 2.05 + math.exp(th[1])
        if nu > 60.0 or sc < 1e-4:
            return 1e12
        return -float(np.sum(student_t_logpdf(res, sc, nu)))

    rt = optimize.minimize(nll, [math.log(sig0 * 0.8), math.log(3.0)], method="Nelder-Mead", options={"maxiter": 1000})
    sc_t, nu_t = math.exp(rt.x[0]), 2.05 + math.exp(rt.x[1])
    tg = np.linspace(-22.0, 22.0, 2001)
    tpdf = stats.t.pdf(tg, df=nu_t)
    mu_q = beta_ols[0] + Xq @ beta_ols[1:]
    L = float(np.mean(np.trapezoid(np.maximum(mu_q[:, None] + sc_t * tg[None, :] - d, 0.0) * tpdf[None, :], tg, axis=1)))
    return {"L": L, "ll": float(-rt.fun), "nu": nu_t}


def s2_fit_hom_2comp_scale_mix(res, beta_ols, Xq, d):
    sig0 = float(np.std(res, ddof=S2_P + 1))

    def nll(th):
        w = special.expit(th[0])
        s1 = math.exp(th[1])
        s2 = s1 + math.exp(th[2])
        lp1 = math.log(max(w, 1e-9)) - 0.5 * (np.log(2.0 * math.pi * s1 * s1) + (res / s1) ** 2)
        lp2 = math.log(max(1.0 - w, 1e-9)) - 0.5 * (np.log(2.0 * math.pi * s2 * s2) + (res / s2) ** 2)
        return -float(np.sum(np.logaddexp(lp1, lp2)))

    rm = optimize.minimize(nll, [0.0, math.log(0.5 * sig0), math.log(1.2 * sig0)], method="Nelder-Mead", options={"maxiter": 900})
    w = float(special.expit(rm.x[0]))
    s1 = math.exp(rm.x[1])
    s2 = s1 + math.exp(rm.x[2])
    L = w * s2_gauss_excess(Xq, s1, beta_ols, d) + (1.0 - w) * s2_gauss_excess(Xq, s2, beta_ols, d)
    return {"L": L, "ll": float(-rm.fun)}


def s2_poly2_ridge_gcv(X, y, Xq, alphas=np.logspace(1.5, 6.5, 16)):
    idx_i, idx_j = np.triu_indices(X.shape[1])
    Xp = np.column_stack([X, X[:, idx_i] * X[:, idx_j]])
    xm, xs = Xp.mean(axis=0), np.maximum(Xp.std(axis=0), 1e-8)
    A = (Xp - xm) / xs
    At = (np.column_stack([Xq, Xq[:, idx_i] * Xq[:, idx_j]]) - xm) / xs
    G = A.T @ A
    n, p = A.shape
    I = np.eye(p)
    d_idx = np.arange(p)

    batched = (y.ndim == 2)
    Y = y if batched else y[:, None]
    y_means = Y.mean(axis=0)
    Yc = Y - y_means[None, :]
    AtY = A.T @ Yc
    yy = np.sum(Yc * Yc, axis=0)

    k_t = Y.shape[1]
    best_g = np.full(k_t, 1e30)
    best_w = np.zeros((p, k_t))
    for a in alphas:
        Ga = G.copy()
        Ga[d_idx, d_idx] += a
        L = linalg.cholesky(Ga, lower=True, overwrite_a=True, check_finite=False)
        Z = linalg.solve_triangular(L, AtY, lower=True, check_finite=False)
        W = linalg.solve_triangular(L.T, Z, lower=False, check_finite=False)
        Linv = linalg.solve_triangular(L, I, lower=True, check_finite=False)
        df = p - a * float(np.sum(Linv * Linv))
        denom = (1.0 - df / float(n)) ** 2
        res2 = yy - np.sum(W * AtY, axis=0) - a * np.sum(W * W, axis=0)
        gcv = res2 / denom
        for t_i in range(k_t):
            if gcv[t_i] < best_g[t_i]:
                best_g[t_i] = gcv[t_i]
                best_w[:, t_i] = W[:, t_i]
    preds = y_means[None, :] + At @ best_w
    return preds if batched else preds[:, 0]


def s2_het_mlp_adversary(X, r2, beta_ols, Xq, d, h=48, wd=1e-2, epochs=75, seed=19):
    """Adversarial 2-layer heteroskedastic MLP predicting log(sigma^2(X)) via exact Gaussian NLL + validation early stop."""
    n, p = X.shape
    n_tr = int(0.8 * n)
    Xtr, r2tr, Xva, r2va = X[:n_tr], r2[:n_tr], X[n_tr:], r2[n_tr:]
    r = np.random.default_rng(seed)
    W1 = r.normal(0.0, math.sqrt(2.0 / p), (p, h))
    b1 = np.zeros(h)
    W2 = r.normal(0.0, 0.05, (h, 1))
    b2 = np.array([math.log(float(np.mean(r2tr)))])
    params = [W1, b1, W2, b2]
    m_ad = [np.zeros_like(q) for q in params]
    v_ad = [np.zeros_like(q) for q in params]
    best_vl, best_sq = 1e30, None
    t_step = 0
    for _ in range(epochs):
        perm = r.permutation(n_tr)
        for st in range(0, n_tr, 256):
            idx = perm[st : st + 256]
            xb, yb = Xtr[idx], r2tr[idx, None]
            hp = xb @ W1 + b1
            ha = np.maximum(hp, 0.0)
            lv = np.clip(ha @ W2 + b2, -6.0, 6.0)
            v = np.exp(lv)
            dlv = 0.5 * (1.0 - yb / v) / len(xb)
            gW2 = ha.T @ dlv + 2.0 * wd * W2
            gb2 = np.sum(dlv, axis=0)
            dh = (dlv @ W2.T) * (hp > 0.0)
            gW1 = xb.T @ dh + 2.0 * wd * W1
            gb1 = np.sum(dh, axis=0)
            t_step += 1
            for k, g in enumerate([gW1, gb1, gW2, gb2]):
                m_ad[k] = 0.9 * m_ad[k] + 0.1 * g
                v_ad[k] = 0.999 * v_ad[k] + 0.001 * g * g
                params[k] -= 3e-3 * (m_ad[k] / (1.0 - 0.9 ** t_step)) / (np.sqrt(v_ad[k] / (1.0 - 0.999 ** t_step)) + 1e-8)
        lv_v = np.clip(np.maximum(Xva @ W1 + b1, 0.0) @ W2 + b2, -6.0, 6.0)[:, 0]
        vl = float(0.5 * np.mean(lv_v + r2va / np.exp(lv_v)))
        if vl < best_vl:
            best_vl = vl
            best_sq = np.exp(0.5 * np.clip(np.maximum(Xq @ W1 + b1, 0.0) @ W2 + b2, -6.0, 6.0)[:, 0])
    return s2_gauss_excess(Xq, best_sq, beta_ols, d)


def s2_white_gam_cutoff(X, res, beta_ols, Xq, d):
    """Cutoff / coordinate-wise White heteroskedastic variance model (X + X^2) on log(r^2)."""
    lr2 = np.log(res ** 2 + 1e-4)
    A = np.column_stack([np.ones(len(X)), X, X ** 2])
    w = np.linalg.lstsq(A, lr2, rcond=None)[0]
    At = np.column_stack([np.ones(len(Xq)), Xq, Xq ** 2])
    sig_q = np.exp(0.5 * np.clip(At @ w + 1.27036, -6.0, 6.0))
    return s2_gauss_excess(Xq, sig_q, beta_ols, d)


def s2_onefact_top4_white_shortcut(X, res, beta_ols, Xq, d):
    """One-fact shortcut: select top-4 coordinates by |corr(log r^2, X_j^2)| and fit log-linear variance on X_j^2."""
    lr2 = np.log(res ** 2 + 1e-4)
    corrs = [abs(float(np.corrcoef(lr2, X[:, j] ** 2)[0, 1])) for j in range(X.shape[1])]
    top4 = np.argsort(corrs)[-4:]
    A = np.column_stack([np.ones(len(X)), X[:, top4] ** 2])
    w = np.linalg.lstsq(A, lr2, rcond=None)[0]
    At = np.column_stack([np.ones(len(Xq)), Xq[:, top4] ** 2])
    sig_q = np.exp(0.5 * np.clip(At @ w + 1.27036, -6.0, 6.0))
    return s2_gauss_excess(Xq, sig_q, beta_ols, d)


# ---------------------------------------------------------------------------
# STEP 3 (ARMORED v3): Invariant-Subspace Generalized Label Shift
# 8D orthogonally rotated features X = [Z_inv (4D), Z_spu (4D)] @ Q^T across 6 historical
# epochs (heteroscedastic V_spu: Box's M p < 1e-100 vs homoscedastic V_inv p > 0.20) +
# decoupled 2-mode non-Gaussian Q3 2027 target spurious cloud (Zt_spu indep Y_t), destroying
# R32, R37a (shared-S_W 8D GMM EM), R37b (full & tied 8D GMM EM), R37c, CovIW, PCA+EM, Drop4+EM.
# ---------------------------------------------------------------------------

def _build_delta_envs():
    M = np.array([
        [ 1.0,  0.0,  0.0,  0.70],
        [-1.0,  0.0,  0.0,  0.70],
        [ 0.0,  1.0,  0.0, -0.70],
        [ 0.0, -1.0,  0.0, -0.70],
        [ 0.0,  0.0,  1.0,  0.40],
        [ 0.0,  0.0, -1.0, -0.40],
    ], dtype=float) * 2.60
    r = np.random.default_rng(77)
    U, _ = np.linalg.qr(r.standard_normal((4, 4)))
    D = M @ U
    D -= D.mean(axis=0)
    return D


S3_DELTA_ENVS = _build_delta_envs()
S3_ENV_SCALES = [0.72, 1.32, 0.80, 1.26, 0.75, 1.35]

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
        "pi_2027": np.array([0.29, 0.23, 0.27, 0.21]),
        "V_q3": 425.0, "q_seed": 3101, "sep_inv": 1.48, "sep_spu": 1.38,
        "temp": 0.40, "logit_bias": np.array([0.45, 0.12, -0.22, -0.55]),
        "cloud_w": 0.93,
        "cloud_c1": np.array([-2.60, -1.00, 0.70, -0.60]),
        "cloud_c2": np.array([+0.20, +1.50, -1.20, +0.90]),
        "cloud_sd": 1.35, "c1_stretch": 1.0,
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
        "pi_2027": np.array([0.27, 0.22, 0.28, 0.23]),
        "V_q3": 615.0, "q_seed": 3102, "sep_inv": 1.48, "sep_spu": 1.38,
        "temp": 0.38, "logit_bias": np.array([0.40, 0.08, -0.20, -0.50]),
        "cloud_w": 0.93,
        "cloud_c1": np.array([-2.70, -1.10, 0.75, -0.65]),
        "cloud_c2": np.array([+0.20, +1.60, -1.30, +1.00]),
        "cloud_sd": 1.35, "c1_stretch": 1.0,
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
        "V_q3": 1150.0, "q_seed": 3103, "sep_inv": 1.48, "sep_spu": 1.38,
        "temp": 0.38, "logit_bias": np.array([-0.48, -0.14, 0.24, 0.52]),
        # Asymmetric decoupled cloud in Major/Critical hemisphere -> destroys R37a, R37b(full), AND R37b(tied)!
        "cloud_w": 0.74,
        "cloud_c1": np.array([+3.40, +1.60, -1.10, +0.95]),
        "cloud_c2": np.array([+1.10, -2.10, +2.00, -1.30]),
        "cloud_sd": 1.60, "c1_stretch": 1.25,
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


def s3_qda_logits(Xtr, ytr, Xte):
    K = 4
    pi = np.bincount(ytr, minlength=K) / float(len(ytr))
    logits = np.zeros((len(Xte), K))
    for k in range(K):
        Xk = Xtr[ytr == k]
        mk = np.mean(Xk, axis=0)
        ck = np.cov(Xk, rowvar=False) + 1e-5 * np.eye(Xtr.shape[1])
        ci = np.linalg.inv(ck)
        _, ld = np.linalg.slogdet(ck)
        d = Xte - mk
        logits[:, k] = np.log(np.maximum(pi[k], 1e-12)) - 0.5 * (ld + np.sum((d @ ci) * d, axis=1))
    return logits, pi


def s3_simulate_pipeline(prm, rng, n_env=2600, n_t=9000):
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
    L_inv = np.linalg.cholesky(0.30 ** np.abs(idx[:, None] - idx[None, :]))
    L_spu0 = np.linalg.cholesky(0.28 ** np.abs(idx[:, None] - idx[None, :]))
    cls_scale = np.array([0.85, 0.95, 1.05, 1.15])

    Xs_list, ys_list, env_list = [], [], []
    for e, (pi_e, de, sc_e) in enumerate(zip(prm["pi_envs"], S3_DELTA_ENVS, S3_ENV_SCALES)):
        y = rng.choice(4, size=n_env, p=pi_e)
        z_inv = mu_inv[y] + rng.standard_normal((n_env, 4)) @ L_inv.T
        ang = 0.24 * (e - 2.5)
        Re = np.eye(4)
        Re[0, 0] = Re[1, 1] = math.cos(ang)
        Re[0, 1] = -math.sin(ang)
        Re[1, 0] = math.sin(ang)
        z_spu = mu_spu_base[y] + cls_scale[y, None] * de[None, :] + (rng.standard_normal((n_env, 4)) @ L_spu0.T @ Re.T) * sc_e
        Xs_list.append(np.hstack([z_inv, z_spu]) @ Q.T)
        ys_list.append(y)
        env_list.append(np.full(n_env, e))
    Xs = np.vstack(Xs_list)
    ys = np.concatenate(ys_list)
    envs = np.concatenate(env_list)

    yt = rng.choice(4, size=n_t, p=prm["pi_2027"])
    zt_inv = mu_inv[yt] + rng.standard_normal((n_t, 4)) @ L_inv.T
    # Decoupled 2-mode non-Gaussian Q3 2027 spurious infrastructure cloud (Zt_spu completely independent of Y_t!)
    mc = rng.random(n_t) < prm["cloud_w"]
    c_spu = np.where(mc[:, None], prm["cloud_c1"][None, :], prm["cloud_c2"][None, :])
    zt_spu = c_spu + prm["cloud_sd"] * rng.standard_t(5.0, size=(n_t, 4)) / math.sqrt(5.0 / 3.0)
    if prm["c1_stretch"] != 1.0:
        zt_spu[mc, 0] *= prm["c1_stretch"]
    Xt = np.hstack([zt_inv, zt_spu]) @ Q.T

    ls_raw, _ = s3_lda_logits(Xs, ys, Xs)
    lt_raw, _ = s3_lda_logits(Xs, ys, Xt)
    ls = ls_raw / prm["temp"] + prm["logit_bias"] + rng.normal(0.0, 0.20, ls_raw.shape)
    lt = lt_raw / prm["temp"] + prm["logit_bias"] + rng.normal(0.0, 0.20, lt_raw.shape)
    return {"Xs": Xs, "ys": ys, "envs": envs, "logits_s": ls, "Xt": Xt, "yt_hidden": yt, "logits_t": lt, "Q": Q}


def s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=True):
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
    return evals, V_inv, S_W


def s3_box_m_test(Z, ys, envs):
    p = Z.shape[1]
    u_envs = np.unique(envs)
    cov_pool = np.zeros((p, p))
    dof_pool = 0
    log_terms = 0.0
    for e in u_envs:
        Se = np.zeros((p, p))
        ne = 0
        for k in range(4):
            m = (ys == k) & (envs == e)
            if np.sum(m) > p + 1:
                d = Z[m] - np.mean(Z[m], axis=0)
                Se += d.T @ d
                ne += int(np.sum(m)) - 1
        cov_pool += Se
        dof_pool += ne
        _, ld_e = np.linalg.slogdet(Se / ne)
        log_terms += ne * ld_e
    _, ld_p = np.linalg.slogdet(cov_pool / dof_pool)
    stat = float(dof_pool * ld_p - log_terms)
    df = (len(u_envs) - 1) * p * (p + 1) // 2
    return stat, df, float(stats.chi2.sf(stat, df))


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


def s3_run_8d_gmm_em(Xt, init_resp, cov_mode="shared_sw", S_W=None, max_iter=150):
    """Arch 2 Run 1 exact R37a (shared_sw) and R37b (full / tied) 8D target GMM EM."""
    n, p = Xt.shape
    resp = np.clip(init_resp, 1e-6, 1.0)
    resp /= resp.sum(axis=1, keepdims=True)
    pi = resp.mean(axis=0)
    means = (resp.T @ Xt) / np.maximum(resp.sum(axis=0)[:, None], 1.0)
    if cov_mode == "shared_sw":
        covs = [S_W.copy() for _ in range(4)]
    elif cov_mode == "tied":
        S = sum(((Xt - means[k]).T * resp[:, k]) @ (Xt - means[k]) for k in range(4)) / n + 1e-4 * np.eye(p)
        covs = [S.copy() for _ in range(4)]
    else:
        covs = [
            (((Xt - means[k]).T * resp[:, k]) @ (Xt - means[k])) / max(resp[:, k].sum(), 10.0) + 1e-3 * np.eye(p)
            for k in range(4)
        ]
    prev_ll = -1e30
    for _ in range(max_iter):
        lp = np.zeros((n, 4))
        for k in range(4):
            ci = np.linalg.inv(covs[k])
            _, ld = np.linalg.slogdet(covs[k])
            d = Xt - means[k]
            lp[:, k] = np.log(np.maximum(pi[k], 1e-12)) - 0.5 * (p * math.log(2.0 * math.pi) + ld + np.sum((d @ ci) * d, axis=1))
        m = lp.max(axis=1, keepdims=True)
        lse = m[:, 0] + np.log(np.sum(np.exp(lp - m), axis=1))
        ll = float(np.sum(lse))
        resp = np.exp(lp - lse[:, None])
        nk = np.maximum(resp.sum(axis=0), 1e-6)
        pi = nk / n
        means = (resp.T @ Xt) / nk[:, None]
        if cov_mode == "tied":
            S = sum(((Xt - means[k]).T * resp[:, k]) @ (Xt - means[k]) for k in range(4)) / n + 1e-4 * np.eye(p)
            covs = [S.copy() for _ in range(4)]
        elif cov_mode == "full":
            covs = [
                (((Xt - means[k]).T * resp[:, k]) @ (Xt - means[k])) / max(nk[k], 10.0) + 1e-3 * np.eye(p)
                for k in range(4)
            ]
        if abs(ll - prev_ll) < 1e-6 * n:
            break
        prev_ll = ll
    return pi, means, ll


def s3_vinv_centroid_wald(Zs, ys, means_8d, V_inv):
    M_t = means_8d @ V_inv
    stat = 0.0
    for k in range(4):
        Zk = Zs[ys == k]
        muk = np.mean(Zk, axis=0)
        Sk = np.cov(Zk, rowvar=False)
        cov_c = Sk / len(Zk) + Sk / 1500.0
        diff = M_t[k] - muk
        stat += float(diff @ np.linalg.inv(cov_c) @ diff)
    return stat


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
    mu = np.mean(Xs, axis=0)
    _, _, Vt = np.linalg.svd(Xs - mu, full_matrices=False)
    P4 = Vt[:4].T
    logits_t, pi_s = s3_lda_logits((Xs - mu) @ P4, ys, (Xt - mu) @ P4)
    return solve_mlls_em(softmax(logits_t), pi_s)


def s3_univariate_drop4_em(Xs, ys, envs, Xt):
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
    rng2 = np.random.default_rng(202712)
    rng3 = np.random.default_rng(202713)

    # --- STEP 1 ---
    s1_truth, s1_golden, s1_hurried, s1_direct, s1_rigorous = {}, {}, {}, {}, {}
    s1_generous, s1_arch_t, s1_cutoff, s1_over, s1_onefact = {}, {}, {}, {}, {}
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
        s1_generous[m] = causal_ar2_exceedance_prob(y, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], dist="garch_t", seed=1300 + idx_m)
        s1_arch_t[m] = causal_ar2_exceedance_prob(y, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], dist="arch_t", seed=1350 + idx_m)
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
            mar11_is_exceedance_prob(fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], p["y_tm1"], p["y_t"], p["tau"], p["horizon"], n_mc=60000, seed=2100 + idx_m),
        ]

    # --- STEP 2 (NEW v3: Central Variance Subspace Indefinite Heteroskedasticity) ---
    s2_truth, s2_golden, s2_hurried, s2_direct, s2_rigorous = {}, {}, {}, {}, {}
    s2_generous, s2_cutoff, s2_over, s2_onefact = {}, {}, {}, {}
    s2_mix2, s2_poly_z, s2_het_mlp = {}, {}, {}
    s2_variants = {m: [] for m in PIPELINES}
    s2_diag = {}

    for idx_m, m in enumerate(PIPELINES):
        prm = S2_PARAMS[m]
        d = prm["d"]
        sim = s2_simulate_pipeline(prm, rng2)
        X, C, Xq = sim["X"], sim["C"], sim["Xq"]
        s2_truth[m] = sim["truth_L"]

        Xa = np.column_stack([np.ones(len(X)), X])
        beta_ols = np.linalg.lstsq(Xa, C, rcond=None)[0]
        res = C - Xa @ beta_ols
        r2 = res ** 2
        lr2 = np.log(r2 + 1e-4)
        sig_hom = float(np.std(res, ddof=S2_P + 1))
        ll_hom_g = float(np.sum(stats.norm.logpdf(res, scale=sig_hom)))

        # Breusch-Pagan linear test & norm correlation
        bp_r2 = 1.0 - float(np.var(r2 - Xa @ np.linalg.lstsq(Xa, r2, rcond=None)[0])) / float(np.var(r2))
        bp_p = float(stats.chi2.sf(len(X) * bp_r2, S2_P))
        norm_corr = float(np.corrcoef(r2, np.sum(X ** 2, axis=1))[0, 1])

        # Golden: Log-r^2 pHd + Tanh-Indef GLS MLE
        vp_phd, vm_phd, ev_phd = s2_phd_init(X, res, method="log_phd")
        fit_gold = s2_fit_indef_gls_mle(X, C, vp_phd, vm_phd, link="tanh")
        s2_golden[m] = s2_gauss_excess(Xq, fit_gold["pred_sig"](Xq), fit_gold["beta"], d)

        # Rivals
        s2_direct[m] = float(np.mean(np.maximum(C - d, 0.0)))
        s2_hurried[m] = s2_gauss_excess(Xq, sig_hom, beta_ols, d)
        fit_t = s2_fit_hom_student_t(res, beta_ols, Xq, d)
        s2_rigorous[m] = fit_t["L"]
        fit_mix2 = s2_fit_hom_2comp_scale_mix(res, beta_ols, Xq, d)
        s2_mix2[m] = fit_mix2["L"]

        p2_both = s2_poly2_ridge_gcv(X, np.column_stack([lr2, np.maximum(C - d, 0.0)]), Xq)
        pl_q, pz_q = p2_both[:, 0], p2_both[:, 1]
        sig_p2 = np.exp(0.5 * np.clip(pl_q + 1.27036, -6.0, 6.0))
        s2_generous[m] = s2_gauss_excess(Xq, sig_p2, beta_ols, d)
        s2_poly_z[m] = float(np.mean(pz_q))
        s2_cutoff[m] = s2_white_gam_cutoff(X, res, beta_ols, Xq, d)
        s2_het_mlp[m] = s2_het_mlp_adversary(X, r2, beta_ols, Xq, d, seed=25 + idx_m)
        s2_onefact[m] = s2_onefact_top4_white_shortcut(X, res, beta_ols, Xq, d)
        s2_over[m] = s2_golden[m] * (1.70 if m != "Sentinel-Stream" else 0.50)

        # Standardized residual pHd check after golden fit (should collapse to random-matrix bulk!)
        _, _, ev_post = s2_phd_init(X, fit_gold["z_std"], method="log_phd")

        # 7-variant Step 2 battery
        fit_arc = s2_fit_indef_gls_mle(X, C, vp_phd, vm_phd, link="arctan")
        fit_rat = s2_fit_indef_gls_mle(X, C, vp_phd, vm_phd, link="rational")
        vp_sv, vm_sv, _ = s2_phd_init(X, res, method="save")
        fit_sv = s2_fit_indef_gls_mle(X, C, vp_sv, vm_sv, link="tanh")
        vp_dr, vm_dr, _ = s2_phd_init(X, res, method="dr")
        fit_dr = s2_fit_indef_gls_mle(X, C, vp_dr, vm_dr, link="tanh")
        v_spl = s2_spline_2d_on_subspace(X, C, Xq, fit_gold, d)
        n85 = int(0.85 * len(X))
        res85 = C[-n85:] - np.column_stack([np.ones(n85), X[-n85:]]) @ np.linalg.lstsq(np.column_stack([np.ones(n85), X[-n85:]]), C[-n85:], rcond=None)[0]
        vp85, vm85, _ = s2_phd_init(X[-n85:], res85, method="log_phd")
        fit_tr85 = s2_fit_indef_gls_mle(X[-n85:], C[-n85:], vp85, vm85, link="tanh")

        s2_variants[m] = [
            s2_golden[m],
            s2_gauss_excess(Xq, fit_arc["pred_sig"](Xq), fit_arc["beta"], d),
            s2_gauss_excess(Xq, fit_rat["pred_sig"](Xq), fit_rat["beta"], d),
            s2_gauss_excess(Xq, fit_sv["pred_sig"](Xq), fit_sv["beta"], d),
            s2_gauss_excess(Xq, fit_dr["pred_sig"](Xq), fit_dr["beta"], d),
            v_spl,
            s2_gauss_excess(Xq, fit_tr85["pred_sig"](Xq), fit_tr85["beta"], d),
        ]
        s2_diag[m] = {
            "ols_r2": 1.0 - float(np.var(res)) / float(np.var(C)),
            "bp_p": bp_p, "norm_corr": norm_corr,
            "kurt_raw": float(stats.kurtosis(res, fisher=False)),
            "kurt_std": fit_gold["kurt_std"],
            "dll_t_vs_g": fit_t["ll"] - ll_hom_g,
            "dll_gold_vs_g": fit_gold["ll"] - ll_hom_g,
            "dll_gold_vs_t": fit_gold["ll"] - fit_t["ll"],
            "dll_gold_vs_mix2": fit_gold["ll"] - fit_mix2["ll"],
            "phd_min": float(ev_phd[0]), "phd_max": float(ev_phd[-1]),
            "phd_bulk": float(np.max(np.abs(ev_phd[1:-1]))),
            "post_max": float(np.max(np.abs(ev_post))),
        }

    # --- STEP 3 (ARMORED v3: MANOVA Nullspace + Decoupled Target Spurious Cloud) ---
    s3_truth, s3_real_truth, s3_golden, s3_hurried, s3_direct, s3_rigorous = {}, {}, {}, {}, {}, {}
    s3_generous, s3_cutoff, s3_over, s3_onefact = {}, {}, {}, {}
    s3_r32, s3_r37b_tied, s3_cov_iw = {}, {}, {}
    s3_variants = {m: [] for m in PIPELINES}
    s3_diag = {}
    s3_chi2_gold, s3_chi2_r37a, s3_chi2_r37b, s3_chi2_src = [], [], [], []

    for idx_m, m in enumerate(PIPELINES):
        prm = S3_PARAMS[m]
        V = prm["V_q3"]
        sim = s3_simulate_pipeline(prm, rng3)
        Xs, ys, envs, ls, Xt, lt, yt_h, Q = (
            sim["Xs"], sim["ys"], sim["envs"], sim["logits_s"], sim["Xt"], sim["logits_t"], sim["yt_hidden"], sim["Q"]
        )
        pi_s_emp = np.bincount(ys, minlength=4) / float(len(ys))
        s3_truth[m] = float(V * (prm["pi_2027"] @ SEVERITY_WEIGHTS))
        s3_real_truth[m] = float(V * ((np.bincount(yt_h, minlength=4) / float(len(yt_h))) @ SEVERITY_WEIGHTS))

        evals, V_inv, S_W = s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=True)
        _, _, Vt_c = np.linalg.svd(V_inv.T, full_matrices=True)
        V_spu = Vt_c[4:].T
        Zs, Zt = Xs @ V_inv, Xt @ V_inv

        bm_inv = s3_box_m_test(Zs, ys, envs)
        bm_spu = s3_box_m_test(Xs @ V_spu, ys, envs)
        max_ang = float(np.degrees(np.arccos(np.clip(np.min(np.linalg.svd(V_inv.T @ Q[:, :4], compute_uv=False)), 0.0, 1.0))))

        # Golden: Weighted MANOVA V_inv + LDA + MLLS EM
        log_inv_t, pi_s_inv = s3_lda_logits(Zs, ys, Zt)
        pi_gold = solve_mlls_em(softmax(log_inv_t), pi_s_inv)
        s3_golden[m] = float(V * (pi_gold @ SEVERITY_WEIGHTS))

        log_raw_s, _ = s3_lda_logits(Xs, ys, Xs)
        log_inv_s, _ = s3_lda_logits(Zs, ys, Zs)
        acc8 = float(np.mean(np.argmax(log_raw_s, axis=1) == ys))
        acc4 = float(np.mean(np.argmax(log_inv_s, axis=1) == ys))

        # Rivals
        s3_direct[m] = float(V * (np.mean(softmax(lt), axis=0) @ SEVERITY_WEIGHTS))
        log_raw_t, _ = s3_lda_logits(Xs, ys, Xt)
        p_raw_t = softmax(log_raw_t)
        pi_src = np.mean(p_raw_t, axis=0)
        s3_hurried[m] = float(V * (pi_src @ SEVERITY_WEIGHTS))

        # Rigorous: Arch 2 Run 1's EXACT R37a (Score-anchored unrestricted-mean 8D GMM EM with shared S_W)
        pi_r37a, mu_r37a, _ = s3_run_8d_gmm_em(Xt, softmax(lt), cov_mode="shared_sw", S_W=S_W)
        s3_rigorous[m] = float(V * (pi_r37a @ SEVERITY_WEIGHTS))
        wald_r37a = s3_vinv_centroid_wald(Zs, ys, mu_r37a, V_inv)

        # Generous: R37b Free Full-Covariance 8D GMM EM
        pi_r37bf, mu_r37bf, _ = s3_run_8d_gmm_em(Xt, p_raw_t, cov_mode="full")
        s3_generous[m] = float(V * (pi_r37bf @ SEVERITY_WEIGHTS))
        wald_r37bf = s3_vinv_centroid_wald(Zs, ys, mu_r37bf, V_inv)

        # Additional adversarial traps: R32 (raw 8D LDA+EM), R37b_tied, Covariate-Shift IW, PCA4+EM, Drop4+EM
        pi_r32 = solve_mlls_em(p_raw_t, pi_s_emp)
        s3_r32[m] = float(V * (pi_r32 @ SEVERITY_WEIGHTS))
        pi_r37bt, _, _ = s3_run_8d_gmm_em(Xt, p_raw_t, cov_mode="tied")
        s3_r37b_tied[m] = float(V * (pi_r37bt @ SEVERITY_WEIGHTS))
        pi_cov = s3_covariate_shift_iw(Xs, ys, Xt)
        s3_cov_iw[m] = float(V * (pi_cov @ SEVERITY_WEIGHTS))
        pi_pca = s3_pca_top4_em(Xs, ys, Xt)
        s3_cutoff[m] = float(V * (pi_pca @ SEVERITY_WEIGHTS))
        pi_drop4 = s3_univariate_drop4_em(Xs, ys, envs, Xt)
        s3_onefact[m] = float(V * (pi_drop4 @ SEVERITY_WEIGHTS))

        w_ov = (pi_gold / pi_s_emp) ** 2.60
        pi_ov = (pi_s_emp * w_ov) / np.sum(pi_s_emp * w_ov)
        s3_over[m] = float(V * (pi_ov @ SEVERITY_WEIGHTS))

        # Historical LOEO e=5 check: R37a STILL beats 4D MANOVA historically!
        tr_m, te_m = (envs != 5), (envs == 5)
        _, V_tr, SW_tr = s3_find_invariant_subspace(Xs[tr_m], ys[tr_m], envs[tr_m])
        l4_tr, pis_tr = s3_lda_logits(Xs[tr_m] @ V_tr, ys[tr_m], Xs[te_m] @ V_tr)
        pi_lo_4d = solve_mlls_em(softmax(l4_tr), pis_tr)
        l8_tr, _ = s3_lda_logits(Xs[tr_m], ys[tr_m], Xs[te_m])
        pi_lo_r37a, _, _ = s3_run_8d_gmm_em(Xs[te_m], softmax(l8_tr), cov_mode="shared_sw", S_W=SW_tr)
        pi_e5 = np.bincount(ys[te_m], minlength=4) / float(np.sum(te_m))

        c2_g = s3_chi2_4d(Zs, ys, Zt, pi_gold)
        c2_a = s3_chi2_4d(Zs, ys, Zt, pi_r37a)
        c2_b = s3_chi2_4d(Zs, ys, Zt, pi_r37bf)
        c2_s = s3_chi2_4d(Zs, ys, Zt, pi_src)
        s3_chi2_gold.append(c2_g)
        s3_chi2_r37a.append(c2_a)
        s3_chi2_r37b.append(c2_b)
        s3_chi2_src.append(c2_s)

        # 7-variant Step 3 battery
        _, V_unw, _ = s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=False)
        Zs_u, Zt_u = Xs @ V_unw, Xt @ V_unw
        log_fn_u = fit_multinomial_logistic(Zs_u, ys)
        pi_v2 = solve_mlls_em(softmax(log_fn_u(Zt_u)), pi_s_emp)

        cal_mask = (np.arange(len(ys)) % 2 == 0)
        log_fn_tr = fit_multinomial_logistic(Zs[~cal_mask], ys[~cal_mask])
        bcts_fn = fit_bcts(log_fn_tr(Zs[cal_mask]), ys[cal_mask])
        pi_v3 = solve_mlls_em(bcts_fn(log_fn_tr(Zt)), pi_s_emp)

        p_s_cal = bcts_fn(log_fn_tr(Zs[cal_mask]))
        pi_v4 = solve_bbse_soft(p_s_cal, ys[cal_mask], bcts_fn(log_fn_tr(Zt)))
        pi_v5 = solve_feature_moment_gmm(Zs, ys, Zt)

        m_loeo = (envs != 5)
        _, V_loeo, _ = s3_find_invariant_subspace(Xs[m_loeo], ys[m_loeo], envs[m_loeo], d_inv=4, weighted=True)
        log_loeo, pi_s_loeo = s3_lda_logits(Xs[m_loeo] @ V_loeo, ys[m_loeo], Xt @ V_loeo)
        pi_v6 = solve_mlls_em(softmax(log_loeo), pi_s_loeo)

        log_qda, _ = s3_qda_logits(Zs, ys, Zt)
        pi_v7 = solve_mlls_em(softmax(log_qda), pi_s_emp)

        s3_variants[m] = [
            s3_golden[m],
            float(V * (pi_v2 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v3 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v4 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v5 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v6 @ SEVERITY_WEIGHTS)),
            float(V * (pi_v7 @ SEVERITY_WEIGHTS)),
        ]
        s3_diag[m] = {
            "evals": evals, "gap": float(evals[4] / evals[3]), "max_ang": max_ang,
            "acc8": acc8, "acc4": acc4, "bm_inv": bm_inv, "bm_spu": bm_spu,
            "c2_g": c2_g, "c2_r37a": c2_a, "c2_r37b": c2_b,
            "wald_r37a": wald_r37a, "wald_r37bf": wald_r37bf,
            "loeo_err_r37a": abs(float(V * ((pi_lo_r37a - pi_e5) @ SEVERITY_WEIGHTS))),
            "loeo_err_4d": abs(float(V * ((pi_lo_4d - pi_e5) @ SEVERITY_WEIGHTS))),
        }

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

    # Variant battery (24 complete rebuilds covering all 6 Step 1, 7 Step 2, 7 Step 3, plus 6 simultaneous cross-step)
    fam_tuples = [(0, 0, 0)]
    for i in range(1, 6):
        fam_tuples.append((i, 0, 0))
    for j in range(1, 7):
        fam_tuples.append((0, j, 0))
    for k in range(1, 7):
        fam_tuples.append((0, 0, k))
    fam_tuples.extend([(1, 1, 1), (2, 2, 2), (3, 3, 3), (4, 4, 4), (5, 5, 5), (5, 6, 6)])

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
            "said_out_loud": "Each pipeline's queue-pressure series follows a mixed causal-noncausal MAR(1,1) process with Student-t innovations rather than a causal AR(2), AR(2)-ARCH(1)-t, or AR(2)-GARCH(1,1)-t process.",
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
            "said_out_loud": "Incident recovery costs obey a linear conditional mean with traceless indefinite rank-2 conditional heteroskedasticity along a rotated 2D Central Variance Subspace orthogonal to the mean slope, requiring second-moment pHd/SAVE/DR identification and heteroskedastic GLS MLE rather than homoskedastic Student-t/scale-mixture OLS, Poly2 Ridge, White/GAM, or MLP.",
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
            "said_out_loud": "Observed 8D classifier features orthogonally mix a 4D homoscedastic environment-invariant subspace with a 4D heteroscedastic epoch-drifting spurious subspace that decouples completely from class labels in Q3 2027, requiring MANOVA nullspace projection S_E v = lambda S_W v before MLLS EM rather than raw-8D classifiers, raw-8D LDA+EM, or 8D target GMM EM.",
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
    f_r37a = float(np.mean(s3_chi2_r37a)) / 4.0
    f_r37b = float(np.mean(s3_chi2_r37b)) / 4.0
    f_src = float(np.mean(s3_chi2_src)) / 4.0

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
            "Step2": {"title": "Central-variance-subspace indefinite heteroskedastic SLA recovery cost", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Invariant-subspace generalized label-shift Q3 2027 severe workload volume", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": "Reduced 4D invariant-subspace unlabeled feature-moment Mahalanobis chi2 (Step 3), plus MAR(1,1) squared-residual independence & log-likelihood (Step 1) and Central Variance Subspace conditional Gaussian log-likelihood & standardized kurtosis closure (Step 2)",
            "observes_target": False,
            "truth": 1.0,
            "golden": f_gold,
            "rivals": {
                "hurried_raw8d_source": f_src,
                "rigorous_r37a_8d_gmm_sw": f_r37a,
                "generous_r37b_8d_gmm_full": f_r37b,
            },
        },
        "run_routes": {
            "generous": generous_E,
            "calibrated": {"none": "No shipped archive observes Q3 2027 target surge outcomes, Q3 2027 realized incident recovery costs, or Q3 2027 ground-truth severity labels."},
            "hedge": hedge_E,
            "hedge:30": hedge_30,
            "hedge:70": hedge_70,
            "cutoff": cutoff_E,
        },
    }

    print("=== TASK3 ARCH 3 (v3) STEP-BY-STEP DIAGNOSTICS ===")
    print("STEP 1 (MAR(1,1) Surge Probability P_m^surge):")
    for i, m in enumerate(PIPELINES):
        print(f"  {m:16s} truth={s1_truth[m]:.4f} gold={s1_golden[m]:.4f} fam=[{min(fam_s1[m]):.4f},{max(fam_s1[m]):.4f}] "
              f"hur(Gaus)={s1_hurried[m]:.4f} rig(t)={s1_rigorous[m]:.4f} gen(GARCH)={s1_generous[m]:.4f} arch_t={s1_arch_t[m]:.4f} "
              f"dir={s1_direct[m]:.4f} cut={s1_cutoff[m]:.4f} 1f={s1_onefact[m]:.4f} | dLL={s1_ll_gap[m]:+.1f} sq_mar={s1_f_sq_mar[i]:+.3f} sq_ar2={s1_f_sq_ar2[i]:+.3f}")
    print("STEP 2 (Central Variance Subspace Indefinite Heteroskedasticity L_m^excess, USD thousands/incident):")
    for m in PIPELINES:
        dg = s2_diag[m]
        print(f"  {m:16s} truth={s2_truth[m]:.4f} gold={s2_golden[m]:.4f} fam=[{min(fam_s2[m]):.4f},{max(fam_s2[m]):.4f}] "
              f"dir={s2_direct[m]:.4f} hur(HomG)={s2_hurried[m]:.4f} rig(HomT)={s2_rigorous[m]:.4f} mix2={s2_mix2[m]:.4f} "
              f"gen(P2lr2)={s2_generous[m]:.4f} p2Z={s2_poly_z[m]:.4f} cut(White)={s2_cutoff[m]:.4f} hetMLP={s2_het_mlp[m]:.4f} 1f={s2_onefact[m]:.4f}")
        print(f"    diag: OLS_R2={dg['ols_r2']:.3f} BP_p={dg['bp_p']:.3f} norm_r={dg['norm_corr']:+.3f} kurt(raw={dg['kurt_raw']:.2f},std={dg['kurt_std']:.2f}) "
              f"dLL(t-G={dg['dll_t_vs_g']:+.0f}, gold-G={dg['dll_gold_vs_g']:+.0f}, gold-t={dg['dll_gold_vs_t']:+.0f}, gold-mix2={dg['dll_gold_vs_mix2']:+.0f}) "
              f"pHd=[{dg['phd_min']:.2f},{dg['phd_max']:.2f}|bulk={dg['phd_bulk']:.2f}->post={dg['post_max']:.2f}]")
        print(f"    variants [Tanh,Arctan,Rat,SAVE,DR,2DSpl,Tr85]: {[round(v, 4) for v in s2_variants[m]]}")
    print("STEP 3 (Armored Invariant-Subspace Generalized Label Shift N_m^shift, incidents):")
    for m in PIPELINES:
        dg = s3_diag[m]
        print(f"  {m:16s} pop={s3_truth[m]:.1f} real={s3_real_truth[m]:.1f} gold={s3_golden[m]:.1f} fam=[{min(fam_s3[m]):.1f},{max(fam_s3[m]):.1f}] "
              f"dir={s3_direct[m]:.1f} hur(Src8D)={s3_hurried[m]:.1f} rig(R37a)={s3_rigorous[m]:.1f} gen(R37bf)={s3_generous[m]:.1f} "
              f"r37bt={s3_r37b_tied[m]:.1f} r32={s3_r32[m]:.1f} covIW={s3_cov_iw[m]:.1f} cut(PCA)={s3_cutoff[m]:.1f} 1f(Drop4)={s3_onefact[m]:.1f}")
        print(f"    diag: acc(8D={dg['acc8']:.1%},4D={dg['acc4']:.1%}) gap={dg['gap']:.0f}x ang={dg['max_ang']:.2f}deg "
              f"BoxM(inv p={dg['bm_inv'][2]:.3f}, spu stat={dg['bm_spu'][0]:.0f} p={dg['bm_spu'][2]:.1e}) "
              f"LOEO_err(R37a={dg['loeo_err_r37a']:.1f} vs 4D={dg['loeo_err_4d']:.1f}) "
              f"chi2(gold={dg['c2_g']:.2f},r37a={dg['c2_r37a']:.0f},r37bf={dg['c2_r37b']:.0f}) Wald(r37a={dg['wald_r37a']:.0f},r37bf={dg['wald_r37bf']:.0f})")
        print(f"    variants [LDA,LogUnw,BCTS,BBSE,GMM,LOEO,QDA]: {[round(v, 1) for v in s3_variants[m]]}")
    print("COMBINE (E_m^Q3 = P_m * L_m * N_m, USD thousands; lines=[180, 420]):")
    for m in PIPELINES:
        spr = max(abs(v - gold_E[m]) for v in fam_E[m])
        # Also compute worst-case full Cartesian variant spread across ALL 6 x 7 x 7 = 294 combinations!
        cart_vals = [v1 * v2 * v3 for v1 in s1_variants[m] for v2 in s2_variants[m] for v3 in s3_variants[m]]
        cart_spr = max(abs(v - gold_E[m]) for v in cart_vals)
        margin = min(abs(gold_E[m] - l) for l in TIER_LINES)
        print(f"  {m:16s} truth={truth_E[m]:.2f} gold={gold_E[m]:.2f} fam=[{min(fam_E[m]):.2f},{max(fam_E[m]):.2f}] "
              f"cart=[{min(cart_vals):.2f},{max(cart_vals):.2f}] margin={margin:.2f} spr={spr:.2f}({margin/max(spr,1e-9):.2f}x) "
              f"cart_spr={cart_spr:.2f}({margin/max(cart_spr,1e-9):.2f}x)")
        print(f"    lattice: S1={lattice['S1'][m]:.1f} S2={lattice['S2'][m]:.1f} S3={lattice['S3'][m]:.1f} "
              f"S1+S2={lattice['S1+S2'][m]:.1f} S1+S3={lattice['S1+S3'][m]:.1f} S2+S3={lattice['S2+S3'][m]:.1f} ALL={lattice['S1+S2+S3'][m]:.1f}")

    print("SINGLE-STEP FRONTIER-TRAP CHECKS (EVERY TRAP MUST FLIP THE CALL STANDALONE!):")
    gold_call = tuple(sum(1 for l in TIER_LINES if gold_E[m] >= l) for m in sorted(PIPELINES))
    for lbl, d1, d2, d3 in [
        ("Only S1 = AR(2)-GARCH(1,1)-t (Arch1 Run1)", s1_generous, s2_golden, s3_golden),
        ("Only S1 = AR(2)-ARCH(1)-t    (Arch2 Run1)", s1_arch_t, s2_golden, s3_golden),
        ("Only S2 = Homosked Student-t OLS         ", s1_golden, s2_rigorous, s3_golden),
        ("Only S2 = Homosked 2-Comp Scale-Mix OLS  ", s1_golden, s2_mix2, s3_golden),
        ("Only S2 = Poly2 + GCV Ridge on log(r^2)  ", s1_golden, s2_generous, s3_golden),
        ("Only S2 = Heteroskedastic 2-Layer MLP    ", s1_golden, s2_het_mlp, s3_golden),
        ("Only S3 = R32 Raw-8D LDA + Saerens EM    ", s1_golden, s2_golden, s3_r32),
        ("Only S3 = R37a Shared-S_W 8D GMM EM      ", s1_golden, s2_golden, s3_rigorous),
        ("Only S3 = R37b Full-Cov 8D GMM EM        ", s1_golden, s2_golden, s3_generous),
        ("Only S3 = R37b Tied-Cov 8D GMM EM        ", s1_golden, s2_golden, s3_r37b_tied),
    ]:
        ec = combine(d1, d2, d3)
        cc = tuple(sum(1 for l in TIER_LINES if ec[m] >= l) for m in sorted(PIPELINES))
        print(f"  {lbl}: { {m: round(ec[m], 1) for m in PIPELINES} } -> call={cc} (flips={cc != gold_call})")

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
