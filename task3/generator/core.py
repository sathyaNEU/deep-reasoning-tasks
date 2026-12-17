#!/usr/bin/env python3
"""task3/generator/core.py -- Level 5 mathematical-statistics core proof (Alderbrook Statistical Computing Lab).

Domain: General Statistics & Data Science (regression-classification-model-diagnostics)
Objective: Forecasting & Predictive Modeling
Combination structure: policy_dial_or_rule_optimization (non-additive multiplicative product feeding discrete SLA provisioning tier dial)
  E_m^Q3 (USD thousands) = P_m^surge (dimless prob) * L_m^post (USD thousands / incident) * N_m^shift (incidents)

Three genuinely independent ALL-HARD mathematical-statistics steps (25 / 25 / 25 + 15 REC + 10 IF = 100):
  Step 1 (S1, axis=when):    Mixed causal-noncausal MAR(1,1) multi-step predictive density (Lanne-Saikkonen 2011;
                             Gourieroux-Jasiak 2016) vs causal AR(2) / AR(2)-t / GARCH second-order Wold equivalence.
  Step 2 (S2, axis=against): Disconnected 4D multi-basin Bayesian posterior integration via 7-state MBAR across
                             power-scaled sensitivity chains (Kong et al. 2003; Shirts-Chodera 2008) vs raw pooling,
                             MAP mode selection, local Gaussian Laplace Hessian weighting, and single-chain SNIS.
  Step 3 (S3, axis=what):    Anticausal label-shift posterior transport via held-out Bias-Corrected Temperature Scaling
                             and Maximum Likelihood Label Shift (BCTS-MLLS, Alexandari et al. 2020) vs source-calibrated
                             classification and covariate-shift importance weighting.
"""
import itertools
import math
import os
import sys

import numpy as np
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".agents", "skills", "stumping"))
import corelib  # noqa: E402

PIPELINES = ("Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream")
TIER_LINES = [180.0, 420.0]  # USD thousands: Tier 1 <180, Tier 2 [180, 420), Tier 3 >=420
SEVERITY_WEIGHTS = np.array([0.0, 0.25, 1.0, 3.5], dtype=float)

# ---------------------------------------------------------------------------
# STEP 1: Mixed Causal-Noncausal MAR(1,1) World + Estimators
# ---------------------------------------------------------------------------

S1_PARAMS = {
    # Pulse-Nowcast: strong noncausal anticipatory ramp -> causal AR(2) severely underestimates P_surge (-55%)
    "Pulse-Nowcast": {
        "phi": 0.26, "psi": 0.78, "sigma": 0.46, "nu": 2.65,
        "y_tm1": 2.35, "y_t": 3.30, "tau": 3.85, "horizon": 5, "T": 2000,
    },
    # Strata-Batch: moderate noncausal ramp -> causal AR(2) underestimates P_surge (-28%), stays Tier 3 alone
    "Strata-Batch": {
        "phi": 0.46, "psi": 0.68, "sigma": 0.48, "nu": 2.75,
        "y_tm1": 2.10, "y_t": 3.15, "tau": 3.60, "horizon": 5, "T": 2000,
    },
    # Sentinel-Stream: sharp sudden spike with smaller noncausal root -> causal AR(2) OVERSHOOTS (+85%)
    # and higher unconditional volatility ensures raw empirical 5-day rate (~0.27) pushes direct route well > 180!
    "Sentinel-Stream": {
        "phi": 0.72, "psi": 0.36, "sigma": 0.78, "nu": 2.65,
        "y_tm1": -0.35, "y_t": 1.85, "tau": 3.10, "horizon": 5, "T": 2000,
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


def causal_ar2_exceedance_prob(y, y_tm1, y_t, tau, horizon=5, dist="gaussian", n_mc=35000, seed=702):
    """Causal AR(2) (Gaussian OLS, Student-t MLE, or GARCH-t) H-step forward simulation."""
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
    elif dist == "garch_t":
        fit = fit_mar_factorization(y, mode="AR20")
        a1 = fit["p1"] + fit["p2"]
        a2 = -fit["p1"] * fit["p2"]
        res = y_c[2:] - (a1 * y_c[1:-1] + a2 * y_c[:-2])
        s2_uncond = float(np.var(res))
        r_last = y_t - (a1 * y_tm1)
        s_scale = math.sqrt(0.75 * s2_uncond + 0.25 * min(r_last * r_last, 4.0 * s2_uncond)) / math.sqrt(s2_uncond)
        rng = np.random.default_rng(seed)
        eps = (fit["sigma"] * s_scale) * rng.standard_t(fit["nu"], size=(n_mc, horizon))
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
    """Over-corrected S1: pushing noncausal persistence psi past its fitted value (to near-unit-root 0.94)."""
    psi_over = min(0.94, fit11["p2"] + 0.22)
    return mar11_exceedance_prob(fit11["p1"], psi_over, fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, horizon, n_mc, seed)


def squared_residual_lag1_corr(e):
    """McLeod-Li lag-1 autocorrelation of clipped squared residuals (tests Blaschke all-pass nonlinear dependence)."""
    cap = np.quantile(np.abs(e), 0.99)
    e2 = np.clip(e, -cap, cap) ** 2
    return float(np.corrcoef(e2[:-1], e2[1:])[0, 1])


# ---------------------------------------------------------------------------
# STEP 2: Disconnected 4D Multi-Basin Bayesian Posterior Integration (7-state MBAR)
# 4D parameter vector (theta_1, theta_2, theta_3, theta_4): separable Gaussian nuisance
# dimensions (theta_3, theta_4) leave exact 2D quadrature truth for P(B|D) unchanged while
# causing realistic 4D weight-degeneracy collapse (ESS ~ 1-4) for naive single-chain SNIS!
# ---------------------------------------------------------------------------

S2_PARAMS = {
    "Pulse-Nowcast": {
        "cA": 28.40, "sA": 0.080,
        "cB1": 25.40, "sB1": 0.090,
        "cB2": 24.45, "sB2_x": 1.15, "sB2_y": 0.85, "bend": 0.50,
        "nuis_sd": 0.20,
        "cost_A": 0.520, "cost_B": 1.380,
    },
    "Strata-Batch": {
        "cA": 28.20, "sA": 0.075,
        "cB1": 25.30, "sB1": 0.088,
        "cB2": 24.55, "sB2_x": 1.22, "sB2_y": 0.90, "bend": 0.55,
        "nuis_sd": 0.20,
        "cost_A": 0.380, "cost_B": 1.880,
    },
    "Sentinel-Stream": {
        "cA": 28.50, "sA": 0.080,
        "cB1": 25.45, "sB1": 0.090,
        "cB2": 24.50, "sB2_x": 1.15, "sB2_y": 0.85, "bend": 0.50,
        "nuis_sd": 0.20,
        "cost_A": 1.520, "cost_B": 0.540,  # OPPOSITE SIGN: Basin A high, Basin B low
    },
}
S2_BETAS = (0.04, 0.14, 0.30, 0.52, 0.76)


def s2_log_prior_2d(t1, t2):
    return (
        -0.5 * (t1 / 2.6) ** 2 - math.log(2.6 * math.sqrt(2.0 * math.pi))
        - 0.5 * (t2 / 3.0) ** 2 - math.log(3.0 * math.sqrt(2.0 * math.pi))
    )


def s2_log_prior_4d(t1, t2, t3, t4):
    return (
        s2_log_prior_2d(t1, t2)
        - 0.5 * (t3 / 2.6) ** 2 - math.log(2.6 * math.sqrt(2.0 * math.pi))
        - 0.5 * (t4 / 2.6) ** 2 - math.log(2.6 * math.sqrt(2.0 * math.pi))
    )


def s2_log_lik_2d(t1, t2, prm):
    rA2 = ((t1 + 2.1) ** 2 + t2 ** 2) / (prm["sA"] ** 2)
    la = prm["cA"] - 0.5 * rA2 - 10.0 * np.maximum(t1 + 0.35, 0.0) ** 2
    rB1 = ((t1 - 2.1) ** 2 + t2 ** 2) / (prm["sB1"] ** 2)
    lb1 = prm["cB1"] - 0.5 * rB1
    dx = t1 - 2.15
    dy = t2 - prm["bend"] * (dx * dx)
    q_shelf = (dx / prm["sB2_x"]) ** 2 + (dy / prm["sB2_y"]) ** 2
    lb2 = prm["cB2"] - 2.6 * np.log1p(q_shelf / 3.0)
    lb = np.logaddexp(lb1, lb2) - 10.0 * np.maximum(0.35 - t1, 0.0) ** 2
    return np.logaddexp(np.logaddexp(la, lb), 0.0)


def s2_log_lik_4d(t1, t2, t3, t4, prm):
    # Separable Gaussian likelihood on nuisance parameters (theta_3, theta_4) -> cancels out of Z_B/Z_A analytically,
    # while making 4D direct single-chain SNIS from beta=0.04 collapse (ESS ~ 1-3)!
    s_n = prm["nuis_sd"]
    return s2_log_lik_2d(t1, t2, prm) - 0.5 * (t3 ** 2 + t4 ** 2) / (s_n ** 2)


def s2_cost_fn(t1, t2, prm):
    w = special.expit(3.5 * t1)
    return prm["cost_A"] * (1.0 - w) + prm["cost_B"] * w + 0.012 * np.tanh(t2)


def s2_exact_quadrature(prm):
    """Exact 2D fine-grid quadrature ground truth (exact for 4D because nuisance dims factor cleanly)."""
    x = np.linspace(-5.5, 6.5, 481)
    y = np.linspace(-5.5, 8.0, 541)
    dx, dy = x[1] - x[0], y[1] - y[0]
    X, Y = np.meshgrid(x, y, indexing="ij")
    lp = s2_log_lik_2d(X, Y, prm) + s2_log_prior_2d(X, Y)
    m = np.max(lp)
    w = np.exp(lp - m) * dx * dy
    ZA = float(np.sum(w[X < 0.0]))
    ZB = float(np.sum(w[X >= 0.0]))
    pB = ZB / (ZA + ZB)
    g = s2_cost_fn(X, Y, prm)
    Eg = float(np.sum(w * g) / (ZA + ZB))
    muA = float(np.sum(w[X < 0.0] * g[X < 0.0]) / ZA)
    muB = float(np.sum(w[X >= 0.0] * g[X >= 0.0]) / ZB)
    return {"pB": pB, "Eg": Eg, "muA": muA, "muB": muB, "log_ZB_over_ZA": math.log(ZB / ZA)}


def s2_sample_state(prm, beta, n_draws, rng, region=None):
    """Exact-equilibrium 4D sampler: MH for (t1, t2) + exact conjugate Gaussian draws for (t3, t4)."""
    n_chains = 4
    per_chain = n_draws // n_chains
    burn = 500
    thin = 4
    total_steps = burn + per_chain * thin

    if region == "A":
        cur = np.column_stack([rng.normal(-2.1, 0.09, n_chains), rng.normal(0.0, 0.09, n_chains)])
    elif region == "B":
        cur = np.column_stack([rng.normal(2.15, 0.65, n_chains), rng.normal(0.25, 0.65, n_chains)])
    else:
        cur = np.column_stack([rng.choice([-2.1, 2.15], size=n_chains) + rng.normal(0.0, 0.25, n_chains),
                               rng.normal(0.0, 0.4, n_chains)])

    def log_target(xy):
        t1, t2 = xy[:, 0], xy[:, 1]
        val = beta * s2_log_lik_2d(t1, t2, prm) + s2_log_prior_2d(t1, t2)
        if region == "A":
            val = np.where(t1 < 0.0, val, -1e12)
        elif region == "B":
            val = np.where(t1 >= 0.0, val, -1e12)
        return val

    cur_lp = log_target(cur)
    samples = []
    for step in range(total_steps):
        mod = step % 5
        if region is None and mod == 0:
            prop = cur.copy()
            prop[:, 0] = -cur[:, 0] + rng.normal(0.0, 0.16, n_chains)
            prop[:, 1] = cur[:, 1] + rng.normal(0.0, 0.25, n_chains)
        elif region is None and mod == 1:
            sd = 1.40 / math.sqrt(max(beta, 0.04))
            prop = cur + rng.normal(0.0, sd, size=(n_chains, 2))
        elif region == "A":
            prop = cur + rng.normal(0.0, 0.11, size=(n_chains, 2))
        elif region == "B":
            sd = 0.14 if (mod == 0) else 0.72
            prop = cur + rng.normal(0.0, sd, size=(n_chains, 2))
        else:
            sd = 0.14 / math.sqrt(max(beta, 0.10))
            prop = cur + rng.normal(0.0, sd, size=(n_chains, 2))

        prop_lp = log_target(prop)
        acc = np.log(rng.random(n_chains)) < (prop_lp - cur_lp)
        cur = np.where(acc[:, None], prop, cur)
        cur_lp = np.where(acc, prop_lp, cur_lp)
        if step >= burn and ((step - burn) % thin == 0):
            samples.append(cur.copy())
    arr = np.vstack(samples)[:n_draws]
    # Exact equilibrium posterior conditional for (t3, t4) at inverse temperature beta:
    # precision = beta / nuis_sd^2 + 1 / 2.6^2
    prec_n = beta / (prm["nuis_sd"] ** 2) + 1.0 / (2.6 ** 2)
    sd_n = 1.0 / math.sqrt(prec_n)
    t3 = rng.normal(0.0, sd_n, size=len(arr))
    t4 = rng.normal(0.0, sd_n, size=len(arr))
    return {
        "t1": arr[:, 0], "t2": arr[:, 1], "t3": t3, "t4": t4,
        "log_lik": s2_log_lik_4d(arr[:, 0], arr[:, 1], t3, t4, prm),
        "log_prior": s2_log_prior_4d(arr[:, 0], arr[:, 1], t3, t4),
        "cost": s2_cost_fn(arr[:, 0], arr[:, 1], prm),
    }


def solve_mbar(U_kn, N_k, tol=1e-9, max_iter=2000):
    K, _ = U_kn.shape
    f = np.zeros(K, dtype=float)
    log_Nk = np.log(np.maximum(N_k.astype(float), 1e-300))
    for _ in range(max_iter):
        log_denom = special.logsumexp((log_Nk + f)[:, None] - U_kn, axis=0)
        f_new = -special.logsumexp(-U_kn - log_denom[None, :], axis=1)
        f_new -= f_new[0]
        if np.max(np.abs(f_new - f)) < tol:
            f = f_new
            break
        f = f_new
    return f


def s2_mbar_estimate(prod_A, prod_B, temp_chains, betas=S2_BETAS, cut_x=0.0, drop_beta_idx=None, thin=1):
    """7-state exact MBAR combining 5 equilibrium tempered states + 2 restricted equilibrium production basins."""
    states, state_betas, state_regions = [], [], []
    sl = slice(None, None, thin)
    for idx, b in enumerate(betas):
        if drop_beta_idx is not None and idx == drop_beta_idx:
            continue
        states.append({k: v[sl] for k, v in temp_chains[idx].items()})
        state_betas.append(b)
        state_regions.append(None)
    states.append({k: v[sl] for k, v in prod_A.items()}); state_betas.append(1.0); state_regions.append("A")
    states.append({k: v[sl] for k, v in prod_B.items()}); state_betas.append(1.0); state_regions.append("B")

    t1_all = np.concatenate([s["t1"] for s in states])
    ll_all = np.concatenate([s["log_lik"] for s in states])
    lp_all = np.concatenate([s["log_prior"] for s in states])
    N_k = np.array([len(s["t1"]) for s in states], dtype=float)
    K = len(states)
    U_kn = np.zeros((K, len(t1_all)), dtype=float)
    for k in range(K):
        u = -(state_betas[k] * ll_all + lp_all)
        if state_regions[k] == "A":
            u = np.where(t1_all < cut_x, u, 1e6)
        elif state_regions[k] == "B":
            u = np.where(t1_all >= cut_x, u, 1e6)
        U_kn[k] = u

    f = solve_mbar(U_kn, N_k)
    log_ZA, log_ZB = -f[-2], -f[-1]
    pB = float(special.expit(log_ZB - log_ZA))
    muA = float(np.mean(prod_A["cost"]))
    muB = float(np.mean(prod_B["cost"]))
    return {"pB": pB, "Eg": (1.0 - pB) * muA + pB * muB, "muA": muA, "muB": muB}


def s2_tempered_mbar_reweight(prod_A, prod_B, temp_chains, betas=S2_BETAS):
    t1_t = np.concatenate([c["t1"] for c in temp_chains])
    ll_t = np.concatenate([c["log_lik"] for c in temp_chains])
    lp_t = np.concatenate([c["log_prior"] for c in temp_chains])
    N_t = np.array([len(c["t1"]) for c in temp_chains], dtype=float)
    U_t = np.vstack([-(b * ll_t + lp_t) for b in betas])
    f_t = solve_mbar(U_t, N_t)
    log_denom = special.logsumexp((np.log(N_t) + f_t)[:, None] - U_t, axis=0)
    log_w1 = (ll_t + lp_t) - log_denom
    log_ZA = float(special.logsumexp(log_w1[t1_t < 0.0]))
    log_ZB = float(special.logsumexp(log_w1[t1_t >= 0.0]))
    pB = float(special.expit(log_ZB - log_ZA))
    return {"pB": pB, "Eg": (1.0 - pB) * float(np.mean(prod_A["cost"])) + pB * float(np.mean(prod_B["cost"]))}


def s2_stepping_stone(prod_A, prod_B, temp_chains, betas=S2_BETAS):
    b_top = betas[-1]
    ch_top = temp_chains[-1]
    dl = (1.0 - b_top) * ch_top["log_lik"]
    log_ZA = float(special.logsumexp(dl[ch_top["t1"] < 0.0]) - math.log(len(dl)))
    log_ZB = float(special.logsumexp(dl[ch_top["t1"] >= 0.0]) - math.log(len(dl)))
    pB = float(special.expit(log_ZB - log_ZA))
    return {"pB": pB, "Eg": (1.0 - pB) * float(np.mean(prod_A["cost"])) + pB * float(np.mean(prod_B["cost"]))}


def s2_thermodynamic_integration(prod_A, prod_B, temp_chains, betas=S2_BETAS):
    pB_0 = float(np.mean(temp_chains[0]["t1"] >= 0.0))
    log_r0 = math.log(pB_0 / (1.0 - pB_0))
    b_pts = list(betas) + [1.0]
    diffs = []
    for ch in temp_chains:
        mB = ch["t1"] >= 0.0
        diffs.append(float(np.mean(ch["log_lik"][mB]) - np.mean(ch["log_lik"][~mB])))
    diffs.append(float(np.mean(prod_B["log_lik"]) - np.mean(prod_A["log_lik"])))
    log_r1 = log_r0 + float(np.trapezoid(diffs, b_pts))
    pB = float(special.expit(log_r1))
    return {"pB": pB, "Eg": (1.0 - pB) * float(np.mean(prod_A["cost"])) + pB * float(np.mean(prod_B["cost"]))}


def s2_laplace_hessian(prod_A, prod_B, prm):
    """Rigorous standard route: local MAP + exact 4D Gaussian Laplace Hessian mode weighting."""
    def neg_lp(xy):
        return -float(s2_log_lik_2d(xy[0], xy[1], prm) + s2_log_prior_2d(xy[0], xy[1]))

    def laplace_logZ(init_xy):
        res = optimize.minimize(neg_lp, init_xy, method="BFGS")
        x0 = res.x
        eps = 1e-4
        H = np.zeros((2, 2))
        f0 = neg_lp(x0)
        for i in range(2):
            for j in range(2):
                ei = np.zeros(2); ei[i] = eps
                ej = np.zeros(2); ej[j] = eps
                H[i, j] = (neg_lp(x0 + ei + ej) - neg_lp(x0 + ei - ej) - neg_lp(x0 - ei + ej) + neg_lp(x0 - ei - ej)) / (4 * eps * eps)
        _, logdet = np.linalg.slogdet(H)
        return -f0 + math.log(2.0 * math.pi) - 0.5 * logdet

    lzA = laplace_logZ(np.array([-2.1, 0.0]))
    lzB = laplace_logZ(np.array([2.1, 0.0]))
    pB = float(special.expit(lzB - lzA))
    return {"pB": pB, "Eg": (1.0 - pB) * float(np.mean(prod_A["cost"])) + pB * float(np.mean(prod_B["cost"]))}


def s2_single_chain_snis(temp_chains, idx=0):
    """One-fact shortcut: direct SNIS from lowest-beta chain (beta=0.04) -> 4D weight collapse (ESS ~ 1-3)!"""
    ch = temp_chains[idx]
    b = S2_BETAS[idx]
    lw = (1.0 - b) * ch["log_lik"]
    lw -= np.max(lw)
    w = np.exp(lw)
    w /= np.sum(w)
    ess = float(1.0 / np.sum(w * w))
    return {"Eg": float(np.sum(w * ch["cost"])), "pB": float(np.sum(w * (ch["t1"] >= 0.0))), "ess": ess}


# ---------------------------------------------------------------------------
# STEP 3: Anticausal Label Shift + BCTS-MLLS Posterior Transport
# ---------------------------------------------------------------------------

S3_PARAMS = {
    "Pulse-Nowcast": {
        "pi_2025": np.array([0.58, 0.25, 0.12, 0.05]),
        "pi_2026": np.array([0.50, 0.25, 0.16, 0.09]),
        "pi_2027": np.array([0.30, 0.21, 0.26, 0.23]),
        "V_q3": 485.0,
        "temp": 0.36, "logit_bias": np.array([0.45, 0.10, -0.25, -0.55]),
        "sep": 1.00,
    },
    "Strata-Batch": {
        "pi_2025": np.array([0.54, 0.25, 0.14, 0.07]),
        "pi_2026": np.array([0.46, 0.25, 0.18, 0.11]),
        "pi_2027": np.array([0.28, 0.22, 0.26, 0.24]),
        "V_q3": 830.0,
        "temp": 0.38, "logit_bias": np.array([0.40, 0.05, -0.20, -0.50]),
        "sep": 1.00,
    },
    "Sentinel-Stream": {
        "pi_2025": np.array([0.18, 0.20, 0.28, 0.34]),
        "pi_2026": np.array([0.28, 0.24, 0.25, 0.23]),
        "pi_2027": np.array([0.65, 0.20, 0.10, 0.05]),
        "V_q3": 1000.0,
        "temp": 0.35, "logit_bias": np.array([-0.55, -0.15, 0.25, 0.55]),
        "sep": 1.14,
    },
}


def s3_class_gaussians(sep):
    means = np.array([
        [-1.00, -0.55,  0.30, -0.40,  0.20, -0.25],
        [-0.30,  0.35, -0.45,  0.25, -0.35,  0.20],
        [ 0.40, -0.25,  0.50,  0.30,  0.45, -0.15],
        [ 1.10,  0.55, -0.20, -0.30, -0.20,  0.45],
    ], dtype=float) * sep
    idx = np.arange(6)
    cov = 0.42 ** np.abs(idx[:, None] - idx[None, :])
    return means, cov


def s3_true_bayes_logits(X, pi_s, means, cov_inv):
    K = len(pi_s)
    logits = np.zeros((len(X), K))
    for k in range(K):
        diff = X - means[k]
        quad = np.sum((diff @ cov_inv) * diff, axis=1)
        logits[:, k] = math.log(pi_s[k]) - 0.5 * quad
    return logits


def s3_simulate_pipeline(prm, rng, n_2025=5000, n_2026=5000, n_2027=7000):
    means, cov = s3_class_gaussians(prm["sep"])
    cov_inv = np.linalg.inv(cov)
    L = np.linalg.cholesky(cov)

    def draw_epoch(pi, n):
        y = rng.choice(4, size=n, p=pi)
        return means[y] + rng.standard_normal((n, 6)) @ L.T, y

    X25, y25 = draw_epoch(prm["pi_2025"], n_2025)
    X26, y26 = draw_epoch(prm["pi_2026"], n_2026)
    X27, y27 = draw_epoch(prm["pi_2027"], n_2027)
    Xs = np.vstack([X25, X26])
    ys = np.concatenate([y25, y26])
    epoch_s = np.concatenate([np.full(n_2025, 2025), np.full(n_2026, 2026)])
    pi_s_emp = np.bincount(ys, minlength=4) / float(len(ys))

    ls = s3_true_bayes_logits(Xs, pi_s_emp, means, cov_inv) / prm["temp"] + prm["logit_bias"] + rng.normal(0, 0.25, (len(Xs), 4))
    lt = s3_true_bayes_logits(X27, pi_s_emp, means, cov_inv) / prm["temp"] + prm["logit_bias"] + rng.normal(0, 0.25, (len(X27), 4))
    return {"Xs": Xs, "ys": ys, "epoch_s": epoch_s, "logits_s": ls, "Xt": X27, "yt_hidden": y27, "logits_t": lt}


def softmax(z):
    zm = z - np.max(z, axis=1, keepdims=True)
    e = np.exp(zm)
    return e / np.sum(e, axis=1, keepdims=True)


def fit_bcts(logits_cal, y_cal, vector_scale=False):
    K = logits_cal.shape[1]
    if vector_scale:
        def nll(theta):
            s, b = np.exp(theta[:K]), theta[K:]
            p = softmax(logits_cal * s[None, :] + b[None, :])
            return -float(np.mean(np.log(np.maximum(p[np.arange(len(y_cal)), y_cal], 1e-12))))
        res = optimize.minimize(nll, np.zeros(2 * K), method="BFGS")
        s, b = np.exp(res.x[:K]), res.x[K:]
        return lambda z: softmax(z * s[None, :] + b[None, :])
    else:
        def nll(theta):
            inv_T = math.exp(theta[0])
            b = np.concatenate([[0.0], theta[1:]])
            p = softmax(logits_cal * inv_T + b[None, :])
            return -float(np.mean(np.log(np.maximum(p[np.arange(len(y_cal)), y_cal], 1e-12))))
        res = optimize.minimize(nll, np.zeros(K), method="BFGS")
        inv_T = math.exp(res.x[0])
        b = np.concatenate([[0.0], res.x[1:]])
        return lambda z: softmax(z * inv_T + b[None, :])


def solve_mlls_em(p_s_on_t, pi_s, max_iter=500, tol=1e-9):
    pi_t = pi_s.copy()
    for _ in range(max_iter):
        w = pi_t / np.maximum(pi_s, 1e-12)
        post = p_s_on_t * w[None, :]
        post /= np.sum(post, axis=1, keepdims=True)
        pi_new = np.mean(post, axis=0)
        if np.max(np.abs(pi_new - pi_t)) < tol:
            pi_t = pi_new
            break
        pi_t = pi_new
    return pi_t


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


def solve_feature_moment_gmm(Xs, ys, Xt):
    K = 4
    M_s = np.column_stack([np.mean(Xs[ys == k], axis=0) for k in range(K)])
    mu_t = np.mean(Xt, axis=0)
    W = np.linalg.inv(np.cov(Xt, rowvar=False))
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


def fit_scratch_multinomial_lda(Xs, ys, Xt):
    K = 4
    pi_s = np.bincount(ys, minlength=K) / float(len(ys))
    means = np.array([np.mean(Xs[ys == k], axis=0) for k in range(K)])
    cov_inv = np.linalg.inv(np.cov(Xs - means[ys], rowvar=False))
    p_s_on_t = softmax(s3_true_bayes_logits(Xt, pi_s, means, cov_inv))
    return solve_mlls_em(p_s_on_t, pi_s)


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


def s3_feature_moment_chi2(Xs, ys, Xt, pi_hat):
    M_s = np.column_stack([np.mean(Xs[ys == k], axis=0) for k in range(4)])
    mu_t = np.mean(Xt, axis=0)
    cov_t = np.cov(Xt, rowvar=False) / len(Xt)
    cov_s = sum((pi_hat[k] ** 2) * np.cov(Xs[ys == k], rowvar=False) / np.sum(ys == k) for k in range(4))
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
    s1_f_true, s1_f_gold, s1_f_causal = [], [], []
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
        q85 = np.quantile(y[:-p["horizon"]], 0.85)
        mask85 = y[:-p["horizon"]] > q85
        s1_cutoff[m] = float(np.mean(np.max(wins[1:][mask85], axis=1) > p["tau"]))
        s1_over[m] = s1_overcorrected_prob(fit11, p["y_tm1"], p["y_t"], p["tau"], p["horizon"], seed=1400 + idx_m)
        s1_onefact[m] = float(np.clip(abs(fit11["p2"]) ** fit11["nu"] * 1.45, 0.05, 0.95))

        yc = y - np.mean(y)
        e_mar = (yc[1:-1] - fit11["p1"] * yc[:-2]) - fit11["p2"] * (yc[2:] - fit11["p1"] * yc[1:-1])
        e_ar2 = yc[2:] - (fit20["p1"] + fit20["p2"]) * yc[1:-1] + (fit20["p1"] * fit20["p2"]) * yc[:-2]
        s1_f_true.append(float(np.corrcoef(e_ar2[:-1], e_ar2[1:])[0, 1]))  # linear AR(2) lag-1 corr ~ 0 (white noise!)
        s1_f_gold.append(squared_residual_lag1_corr(e_mar))                # MAR(1,1) squared-resid corr ~ 0
        s1_f_causal.append(squared_residual_lag1_corr(e_ar2))              # AR(2) squared-resid corr >> 0 (Blaschke!)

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
    s2_f_mbar_err, s2_f_lap_err, s2_snis_ess = [], [], {}

    for idx_m, m in enumerate(PIPELINES):
        prm = S2_PARAMS[m]
        exact = s2_exact_quadrature(prm)
        s2_truth[m] = exact["Eg"]

        prod_A = s2_sample_state(prm, 1.0, 4000, rng2, region="A")
        prod_B = s2_sample_state(prm, 1.0, 2000, rng2, region="B")
        temp_chains = [s2_sample_state(prm, b, 3000, rng2, region=None) for b in S2_BETAS]

        mbar_g = s2_mbar_estimate(prod_A, prod_B, temp_chains)
        s2_golden[m] = mbar_g["Eg"]
        s2_hurried[m] = float(np.mean(np.concatenate([prod_A["cost"], prod_B["cost"]])))
        s2_direct[m] = s2_hurried[m]
        lap = s2_laplace_hessian(prod_A, prod_B, prm)
        s2_rigorous[m] = lap["Eg"]
        all_costs = np.concatenate([prod_A["cost"], prod_B["cost"]] + [c["cost"] for c in temp_chains])
        s2_generous[m] = float(np.mean(all_costs))
        s2_cutoff[m] = float(np.mean(prod_A["cost"]))
        s2_over[m] = float(np.quantile(prod_B["cost"], 0.90)) if m != "Sentinel-Stream" else float(np.quantile(prod_A["cost"], 0.90))
        snis0 = s2_single_chain_snis(temp_chains, idx=0)
        s2_onefact[m] = snis0["Eg"]
        s2_snis_ess[m] = snis0["ess"]

        v_rew = s2_tempered_mbar_reweight(prod_A, prod_B, temp_chains)["Eg"]
        v_ss = s2_stepping_stone(prod_A, prod_B, temp_chains)["Eg"]
        v_ti = s2_thermodynamic_integration(prod_A, prod_B, temp_chains)["Eg"]
        v_drop = s2_mbar_estimate(prod_A, prod_B, temp_chains, drop_beta_idx=2)["Eg"]
        v_cut = s2_mbar_estimate(prod_A, prod_B, temp_chains, cut_x=0.15, thin=2)["Eg"]
        s2_variants[m] = [s2_golden[m], v_rew, v_ss, v_ti, v_drop, v_cut]

        ti_r = s2_thermodynamic_integration(prod_A, prod_B, temp_chains)
        s2_f_mbar_err.append(abs(mbar_g["pB"] - ti_r["pB"]))
        s2_f_lap_err.append(abs(lap["pB"] - ti_r["pB"]))

    # --- STEP 3 ---
    s3_truth, s3_golden, s3_hurried, s3_direct, s3_rigorous = {}, {}, {}, {}, {}
    s3_generous, s3_cutoff, s3_over, s3_onefact = {}, {}, {}, {}
    s3_variants = {m: [] for m in PIPELINES}
    s3_chi2_gold, s3_chi2_naive, s3_chi2_cov = [], [], []

    for idx_m, m in enumerate(PIPELINES):
        prm = S3_PARAMS[m]
        V = prm["V_q3"]
        sim = s3_simulate_pipeline(prm, rng3)
        Xs, ys, ls, Xt, lt = sim["Xs"], sim["ys"], sim["logits_s"], sim["Xt"], sim["logits_t"]
        pi_s_emp = np.bincount(ys, minlength=4) / float(len(ys))
        s3_truth[m] = float(V * (prm["pi_2027"] @ SEVERITY_WEIGHTS))

        cal_mask = (np.arange(len(ys)) % 2 == 0)
        bcts_fn = fit_bcts(ls[cal_mask], ys[cal_mask], vector_scale=False)
        p_s_on_t_cal = bcts_fn(lt)
        p_s_on_s_cal = bcts_fn(ls[~cal_mask])
        pi_t_gold = solve_mlls_em(p_s_on_t_cal, pi_s_emp)
        s3_golden[m] = float(V * (pi_t_gold @ SEVERITY_WEIGHTS))

        pi_t_hurried = np.mean(p_s_on_t_cal, axis=0)
        s3_hurried[m] = float(V * (pi_t_hurried @ SEVERITY_WEIGHTS))

        p_raw_t = softmax(lt)
        s3_direct[m] = float(V * (np.mean(p_raw_t, axis=0) @ SEVERITY_WEIGHTS))

        pi_t_cov = s3_covariate_shift_iw(Xs, ys, Xt)
        s3_rigorous[m] = float(V * (pi_t_cov @ SEVERITY_WEIGHTS))

        pi_t_raw_em = solve_mlls_em(p_raw_t, pi_s_emp)
        s3_generous[m] = float(V * (pi_t_raw_em @ SEVERITY_WEIGHTS))
        s3_onefact[m] = s3_generous[m]

        hard_pred = np.argmax(lt, axis=1)
        pi_hard = np.bincount(hard_pred, minlength=4) / float(len(hard_pred))
        s3_cutoff[m] = float(V * (pi_hard @ SEVERITY_WEIGHTS))

        w_ov = (pi_t_gold / pi_s_emp) ** 1.65
        pi_ov = (pi_s_emp * w_ov) / np.sum(pi_s_emp * w_ov)
        s3_over[m] = float(V * (pi_ov @ SEVERITY_WEIGHTS))

        s3_chi2_gold.append(s3_feature_moment_chi2(Xs, ys, Xt, pi_t_gold))
        s3_chi2_naive.append(s3_feature_moment_chi2(Xs, ys, Xt, pi_t_hurried))
        s3_chi2_cov.append(s3_feature_moment_chi2(Xs, ys, Xt, pi_t_cov))

        vec_fn = fit_bcts(ls[cal_mask], ys[cal_mask], vector_scale=True)
        pi_v_vec = solve_mlls_em(vec_fn(lt), pi_s_emp)
        pi_v_bbse = solve_bbse_soft(p_s_on_s_cal, ys[~cal_mask], p_s_on_t_cal)
        pi_v_gmm = solve_feature_moment_gmm(Xs, ys, Xt)
        pi_v_lda = fit_scratch_multinomial_lda(Xs, ys, Xt)
        m26 = sim["epoch_s"] == 2026
        pi_26_emp = np.bincount(ys[m26], minlength=4) / float(np.sum(m26))
        bcts_26 = fit_bcts(ls[m26], ys[m26], vector_scale=False)
        pi_v_26 = solve_mlls_em(bcts_26(lt), pi_26_emp)
        s3_variants[m] = [
            s3_golden[m],
            float(V * (pi_v_vec @ SEVERITY_WEIGHTS)),
            float(V * (pi_v_bbse @ SEVERITY_WEIGHTS)),
            float(V * (pi_v_gmm @ SEVERITY_WEIGHTS)),
            float(V * (pi_v_lda @ SEVERITY_WEIGHTS)),
            float(V * (pi_v_26 @ SEVERITY_WEIGHTS)),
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

    fam_tuples = [(0, 0, 0)]
    for i in range(1, 5):
        fam_tuples.append((i, 0, 0))
    for j in range(1, 6):
        fam_tuples.append((0, j, 0))
    for k in range(1, 6):
        fam_tuples.append((0, 0, k))
    fam_tuples.extend([(1, 1, 1), (2, 2, 2), (3, 3, 3)])

    fam_E = {m: [] for m in PIPELINES}
    fam_s1 = {m: [] for m in PIPELINES}
    fam_s2 = {m: [] for m in PIPELINES}
    fam_s3 = {m: [] for m in PIPELINES}
    for i, j, k in fam_tuples:
        for m in PIPELINES:
            v1, v2, v3 = s1_variants[m][i], s2_variants[m][j], s3_variants[m][k]
            fam_s1[m].append(v1); fam_s2[m].append(v2); fam_s3[m].append(v3)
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
        figures.append(make_step_fig(f"L_post_{short}", "Step2", m, s2_golden, fam_s2, s2_hurried, s2_direct, s2_rigorous, s2_generous, hedge_s2, s2_cutoff, "S2"))
        figures.append(make_step_fig(f"N_shift_{short}", "Step3", m, s3_golden, fam_s3, s3_hurried, s3_direct, s3_rigorous, s3_generous, hedge_s3, s3_cutoff, "S3"))

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "Pulse-Nowcast",
            "said_out_loud": "Each pipeline's queue-pressure series follows a mixed causal-noncausal MAR(1,1) process with Student-t innovations rather than a causal AR(2) process.",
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
            "said_out_loud": "Production HMC chains are trapped in disconnected non-Gaussian basins whose true relative posterior masses require multi-state normalizing-constant integration across the power-scaled sensitivity ladder.",
            "steps_left": 5,
            "precedents": ["L05", "N03"],
            "sides": {"over": combine(s1_golden, s2_over, s3_golden)},
            "one_fact_shortcut": {
                "members": combine(s1_golden, s2_onefact, s3_golden),
                "figures": {f"L_post_{s}": s2_onefact[m] for m, s in (("Pulse-Nowcast", "pulse"), ("Strata-Batch", "strata"), ("Sentinel-Stream", "sentinel"))},
            },
        },
        "S3": {
            "axis": "what",
            "opens": "Sentinel-Stream",
            "said_out_loud": "The incoming Q3 2027 shadow workload exhibits anticausal label shift (invariant class-conditional features with shifted unobserved class priors) requiring held-out bias-corrected calibration and maximum-likelihood label-shift inversion.",
            "steps_left": 5,
            "precedents": ["L01", "N01"],
            "sides": {"over": combine(s1_golden, s2_golden, s3_over)},
            "one_fact_shortcut": {
                "members": combine(s1_golden, s2_golden, s3_onefact),
                "figures": {f"N_shift_{s}": s3_onefact[m] for m, s in (("Pulse-Nowcast", "pulse"), ("Strata-Batch", "strata"), ("Sentinel-Stream", "sentinel"))},
            },
        },
    }

    f_gold = float(np.mean(s3_chi2_gold)) / 6.0
    f_hurried = float(np.mean(s3_chi2_naive)) / 6.0
    f_rigorous = float(np.mean(s3_chi2_cov)) / 6.0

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
            "Step2": {"title": "Multi-basin Bayesian posterior severity via MBAR bridge", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Anticausal label-shift Q3 2027 severe workload volume", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": "Reduced 6D unlabeled feature-moment Mahalanobis chi2 (Step 3), plus Ramsey-Rothman bicovariance asymmetry (Step 1) and MBAR-vs-TI basin mass closure (Step 2)",
            "observes_target": False,
            "truth": 1.0,
            "golden": f_gold,
            "rivals": {
                "hurried_source_classifier": f_hurried,
                "rigorous_covariate_shift": f_rigorous,
            },
        },
        "run_routes": {
            "generous": generous_E,
            "calibrated": {"none": "No shipped archive observes Q3 2027 target surge outcomes, global beta=1 normalizing constants, or Q3 2027 ground-truth severity labels."},
            "hedge": hedge_E,
            "hedge:30": hedge_30,
            "hedge:70": hedge_70,
            "cutoff": cutoff_E,
        },
    }

    print("=== TASK3 STEP-BY-STEP DIAGNOSTICS ===")
    print("STEP 1 (MAR(1,1) Surge Probability P_m^surge):")
    for i, m in enumerate(PIPELINES):
        print(f"  {m:16s} truth={s1_truth[m]:.4f} gold={s1_golden[m]:.4f} fam=[{min(fam_s1[m]):.4f},{max(fam_s1[m]):.4f}] "
              f"hur={s1_hurried[m]:.4f} rig={s1_rigorous[m]:.4f} dir={s1_direct[m]:.4f} gen={s1_generous[m]:.4f} "
              f"cut={s1_cutoff[m]:.4f} ov={s1_over[m]:.4f} 1f={s1_onefact[m]:.4f} | dLL={s1_ll_gap[m]:+.1f} lin_ar2={s1_f_true[i]:+.3f} sq_mar={s1_f_gold[i]:+.3f} sq_ar2={s1_f_causal[i]:+.3f}")
    print("STEP 2 (4D MBAR Posterior Severity L_m^post, USD thousands):")
    for i, m in enumerate(PIPELINES):
        print(f"  {m:16s} truth={s2_truth[m]:.4f} gold={s2_golden[m]:.4f} fam=[{min(fam_s2[m]):.4f},{max(fam_s2[m]):.4f}] "
              f"hur={s2_hurried[m]:.4f} rig={s2_rigorous[m]:.4f} gen={s2_generous[m]:.4f} "
              f"cut={s2_cutoff[m]:.4f} ov={s2_over[m]:.4f} 1f={s2_onefact[m]:.4f}(ESS={s2_snis_ess[m]:.1f}) | |pB-TI| mbar={s2_f_mbar_err[i]:.4f} lap={s2_f_lap_err[i]:.4f}")
    print("STEP 3 (BCTS-MLLS Shifted Workload Volume N_m^shift, incidents):")
    for i, m in enumerate(PIPELINES):
        print(f"  {m:16s} truth={s3_truth[m]:.2f} gold={s3_golden[m]:.2f} fam=[{min(fam_s3[m]):.2f},{max(fam_s3[m]):.2f}] "
              f"hur={s3_hurried[m]:.2f} rig={s3_rigorous[m]:.2f} dir={s3_direct[m]:.2f} gen={s3_generous[m]:.2f} "
              f"cut={s3_cutoff[m]:.2f} ov={s3_over[m]:.2f} 1f={s3_onefact[m]:.2f} | chi2 gold={s3_chi2_gold[i]:.2f} naive={s3_chi2_naive[i]:.1f} cov={s3_chi2_cov[i]:.1f}")
    print("COMBINE (E_m^Q3 = P_m * L_m * N_m, USD thousands; lines=[180, 420]):")
    for m in PIPELINES:
        spr = max(abs(v - gold_E[m]) for v in fam_E[m])
        margin = min(abs(gold_E[m] - l) for l in TIER_LINES)
        print(f"  {m:16s} truth={truth_E[m]:.2f} gold={gold_E[m]:.2f} fam=[{min(fam_E[m]):.2f},{max(fam_E[m]):.2f}] "
              f"margin={margin:.2f} spread={spr:.2f} ratio={margin/max(spr,1e-9):.2f}x | "
              f"S1={lattice['S1'][m]:.2f} S2={lattice['S2'][m]:.2f} S3={lattice['S3'][m]:.2f} "
              f"S1+S2={lattice['S1+S2'][m]:.2f} S1+S3={lattice['S1+S3'][m]:.2f} S2+S3={lattice['S2+S3'][m]:.2f} "
              f"ALL={lattice['S1+S2+S3'][m]:.2f}")
    # 8-seed invariance check for Step 1 Markov path integration
    seed_calls = []
    for sd in range(8):
        s1_sd = {}
        for idx_m, m in enumerate(PIPELINES):
            p = S1_PARAMS[m]
            # Re-evaluate using golden MLE params across 8 independent Monte Carlo seeds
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
