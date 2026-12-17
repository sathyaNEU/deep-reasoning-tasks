#!/usr/bin/env python3
"""task2/generator/core.py -- Analytical core proof for Waikato Geothermal Caprock Integrity Diagnostics.

Domain: physical-environmental-sciences | Subdomain: inverse-problems-data-assimilation
Analysis type: anomaly-detection | Combination structure: multiplicative_or_ratio_composition

Three genuinely independent ALL-HARD steps (Level 5: 25/25/25 + 15 REC + 10 IF = 100):
  Step 1 (S1, axis=unit): Geostatistical lognormal change-of-support regularization of 400m x 400m
      block-averaged surface conductive heat flux Q95_block (W/m^2) vs. Kriging/ML smoothing & point quantiles.
  Step 2 (S2, axis=what): Boiling-invariant hyperbolic compositional mixing inversion of pre-flash
      deep-brine intrusion fraction f_brine (dimensionless) vs. raw-concentration NNLS / linear ratios.
  Step 3 (S3, axis=when): 3D tensorial borehole deviatoric octahedral shear strain-rate inversion
      gamma_oct (microstrain/yr) vs. scalar gauge RMS / 2D horizontal tensor / monthly-increment norm bias.

Governing non-additive multiplicative physical anomaly index (flag compartment iff Phi_i > 1.00):
  Phi_i = (Q95_block_i / 12.0) * (f_brine_i / 0.15) * (gamma_oct_i / 45.0)

Pure arithmetic on seeded physical-process arrays; ends on sys.exit(corelib.run(spec)).
"""
import itertools
import os
import sys
import numpy as np
from scipy.optimize import minimize_scalar, least_squares, minimize
from scipy.spatial.distance import cdist, pdist, squareform
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".agents", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 20270209
COMPARTMENTS = ("Kauri Flats", "Miro Basin", "Rimu Terrace", "Tawa Ridge")
SHORT = {"Kauri Flats": "kauri", "Miro Basin": "miro", "Rimu Terrace": "rimu", "Tawa Ridge": "tawa"}

# Statutory reference norms pinned in governing PDF (Caprock Integrity Monitoring Protocol, 2027 Season)
Q_REF = 12.0       # W/m^2 reference 400m block 95th-percentile surface conductive heat flux
F_REF = 0.15       # dimensionless reference pre-flash deep-brine mass intrusion fraction
G_REF = 45.0       # microstrain/yr reference 3D octahedral deviatoric shear strain rate
PHI_CRIT = 1.00    # dimensionless anomaly exceedance threshold (flag if Phi_i > 1.00)
BLOCK_SIDE = 400.0 # meters (400m x 400m statutory compliance block)
DOMAIN_SIDE = 4000.0
T_TARGET = 4.5     # 2027 mid-season (years since 2023-01-01; history covers 0.0 to 4.0)


# =============================================================================
# STEP 1 (S1, axis=unit): Geostatistical Lognormal Change-of-Support (W/m^2)
# =============================================================================

STEP1_TRUTH_PARAMS = {
    # mu27, drift/yr, c0 (micro-scale spatial nugget), c1 (structured partial sill), range a (m), n_main
    "Kauri Flats":  {"mu27": 2.19, "drift": 0.024, "c0": 0.17, "c1": 0.28, "a": 145.0, "n_main": 360},
    "Miro Basin":   {"mu27": 2.00, "drift": 0.020, "c0": 0.12, "c1": 0.16, "a": 320.0, "n_main": 380},
    "Rimu Terrace": {"mu27": 2.18, "drift": 0.018, "c0": 0.15, "c1": 0.24, "a": 185.0, "n_main": 370},
    "Tawa Ridge":   {"mu27": 1.98, "drift": 0.022, "c0": 0.11, "c1": 0.15, "a": 350.0, "n_main": 390},
}


def _block_subgrid(side=BLOCK_SIDE, n_sub=8):
    step = side / n_sub
    coords_1d = np.linspace(step / 2.0, side - step / 2.0, n_sub)
    gx, gy = np.meshgrid(coords_1d, coords_1d)
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    return cdist(pts, pts)


BLOCK_DIST = _block_subgrid(BLOCK_SIDE, 8)
BLOCK_DIST_FINE = _block_subgrid(BLOCK_SIDE, 12)


def _corr_fn(h, a, model="exp"):
    if model == "exp":
        return np.exp(-h / a)
    if model == "matern15":
        r = np.sqrt(3.0) * h / a
        return (1.0 + r) * np.exp(-r)
    if model == "sph":
        u = np.minimum(h / (a * 3.0), 1.0)
        return 1.0 - 1.5 * u + 0.5 * u ** 3
    raise ValueError(model)


def _exact_block_q95(mu, c0, c1, a, model="exp", dist_mat=BLOCK_DIST):
    """Exact arithmetic block-support 95th percentile via Fubini covariance integral + permanence of lognormality."""
    m_b = np.exp(mu + 0.5 * (c0 + c1))
    k_bar = float(np.mean(np.exp(c1 * _corr_fn(dist_mat, a, model=model))))
    v_b = (m_b ** 2) * max(k_bar - 1.0, 1e-9)
    sig2_b = np.log(1.0 + v_b / (m_b ** 2))
    mu_b = np.log(m_b) - 0.5 * sig2_b
    return float(np.exp(mu_b + norm.ppf(0.95) * np.sqrt(sig2_b))), float(m_b), float(v_b)


def _simulate_step1(rng):
    """Generate 2023-2026 irregular borehole/surface probe heat-flux surveys + nested multi-scale clusters."""
    data, truth = {}, {}
    for comp in COMPARTMENTS:
        p = STEP1_TRUTH_PARAMS[comp]
        q95_true, mb_true, vb_true = _exact_block_q95(p["mu27"], p["c0"], p["c1"], p["a"], "exp", BLOCK_DIST_FINE)
        truth[comp] = {"q95": q95_true, "mb": mb_true, "vb": vb_true}

        n_main = p["n_main"]
        xy_main = rng.uniform(0.0, DOMAIN_SIDE, size=(n_main, 2))
        centers = rng.uniform(250.0, DOMAIN_SIDE - 250.0, size=(32, 2))
        cluster_pts, cluster_ids, cluster_scales = [], [], []
        for cid, ctr in enumerate(centers):
            scale = (25.0, 75.0, 200.0, 400.0)[cid % 4]
            offsets = rng.uniform(-scale / 2.0, scale / 2.0, size=(4, 2))
            for off in offsets:
                cluster_pts.append(ctr + off)
                cluster_ids.append(cid)
                cluster_scales.append(scale)
        xy = np.vstack([xy_main, np.array(cluster_pts)])
        n_tot = len(xy)
        t_yr = rng.uniform(0.0, 4.0, size=n_tot)

        D = squareform(pdist(xy))
        Cov = p["c1"] * np.exp(-D / p["a"]) + (p["c0"] + 1e-8) * np.eye(n_tot)
        L = np.linalg.cholesky(Cov)
        y_anom = L @ rng.standard_normal(n_tot)
        y = (p["mu27"] - p["drift"] * (T_TARGET - t_yr)) + y_anom
        data[comp] = {
            "xy": xy, "t_yr": t_yr, "y": y, "q_obs": np.exp(y),
            "n_main": n_main,
            "cl_ids": np.array(cluster_ids), "cl_scales": np.array(cluster_scales),
        }
    return data, truth


def _detrend_step1(d, min_t=0.0):
    mask = d["t_yr"] >= min_t
    t, y, xy = d["t_yr"][mask], d["y"][mask], d["xy"][mask]
    X = np.column_stack([np.ones_like(t), t - T_TARGET])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return xy, y - X @ beta, float(beta[0]), float(beta[1]), mask


def _fit_variogram_wls(xy, resid, model="exp", max_lag=1200.0, n_bins=18):
    D = pdist(xy)
    diff2 = 0.5 * (pdist(resid[:, None]) ** 2)
    edges = np.unique(np.concatenate([[0.0, 20.0, 45.0, 80.0, 125.0, 180.0], np.linspace(240.0, max_lag, n_bins - 4)]))
    h_bin, g_bin, n_bin = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        mask = (D > lo) & (D <= hi)
        cnt = int(np.sum(mask))
        if cnt >= 20:
            h_bin.append(float(np.mean(D[mask])))
            g_bin.append(float(np.mean(diff2[mask])))
            n_bin.append(cnt)
    h_bin, g_bin, n_bin = np.array(h_bin), np.array(g_bin), np.array(n_bin, dtype=float)
    sill_init = float(np.var(resid, ddof=1))

    def res_fn(theta):
        c0, c1, a = theta
        g_hat = c0 + c1 * (1.0 - _corr_fn(h_bin, a, model=model))
        return (np.sqrt(n_bin) / np.maximum(g_hat, 1e-4)) * (g_bin - g_hat)

    opt = least_squares(
        res_fn,
        x0=[0.42 * sill_init, 0.58 * sill_init, 220.0],
        bounds=([0.02, 0.03, 50.0], [0.75 * sill_init + 0.12, 1.4 * sill_init + 0.12, 750.0]),
    )
    return float(opt.x[0]), float(opt.x[1]), float(opt.x[2])


def _fit_variogram_reml(xy, resid, model="exp"):
    D = squareform(pdist(xy))
    n = len(resid)
    s2 = float(np.var(resid, ddof=1))

    def neg_ll(theta):
        c0, c1, a = np.exp(theta)
        if a < 40.0 or a > 900.0 or c0 < 0.01 or c1 < 0.01:
            return 1e12
        C = c1 * _corr_fn(D, a, model=model) + c0 * np.eye(n)
        try:
            L = np.linalg.cholesky(C)
        except np.linalg.LinAlgError:
            return 1e12
        alpha = np.linalg.solve(L.T, np.linalg.solve(L, resid))
        return 0.5 * (2.0 * np.sum(np.log(np.diag(L))) + float(resid @ alpha))

    res = minimize(neg_ll, x0=np.log([0.42 * s2, 0.58 * s2, 220.0]), method="Nelder-Mead",
                   options={"maxiter": 260, "xatol": 2e-3, "fatol": 2e-3})
    c0, c1, a = np.exp(res.x)
    return float(c0), float(c1), float(a)


def _step1_golden(data, model="exp", method="reml", min_t=0.0, mc_sim=False, n_bins=18, max_lag=1200.0, fine=False):
    out, params_fit = {}, {}
    rng_mc = np.random.default_rng(SEED + 101)
    dmat = BLOCK_DIST_FINE if fine else BLOCK_DIST
    for comp in COMPARTMENTS:
        xy, resid, mu27, drift, _ = _detrend_step1(data[comp], min_t=min_t)
        if method == "reml":
            c0, c1, a = _fit_variogram_reml(xy, resid, model=model)
        else:
            c0, c1, a = _fit_variogram_wls(xy, resid, model=model, max_lag=max_lag, n_bins=n_bins)
        params_fit[comp] = (mu27, drift, c0, c1, a)
        if not mc_sim:
            q95, _, _ = _exact_block_q95(mu27, c0, c1, a, model=model, dist_mat=dmat)
            out[comp] = q95
        else:
            C_sub = c1 * _corr_fn(dmat, a, model=model) + 1e-9 * np.eye(len(dmat))
            L_sub = np.linalg.cholesky(C_sub)
            Z_draw = L_sub @ rng_mc.standard_normal((len(dmat), 5000))
            block_means = np.exp(mu27 + 0.5 * c0) * np.mean(np.exp(Z_draw), axis=0)
            out[comp] = float(np.quantile(block_means, 0.95))
    return out, params_fit


def _step1_kriging_smoother(data, params_fit):
    """Standard spatial Ordinary Kriging / ML prediction map (passes 5-fold CV, suffers smoothing bias on block tails)."""
    out = {}
    grid_1d = np.linspace(200.0, DOMAIN_SIDE - 200.0, 10)
    gx, gy = np.meshgrid(grid_1d, grid_1d)
    block_centers = np.column_stack([gx.ravel(), gy.ravel()])
    sub_off = np.linspace(-150.0, 150.0, 4)
    sx, sy = np.meshgrid(sub_off, sub_off)
    sub_pts_rel = np.column_stack([sx.ravel(), sy.ravel()])
    for comp in COMPARTMENTS:
        d = data[comp]
        # Typical sparse main-survey prediction (100 blocks over 420 pts -> ~4 pts/block; kriging shrinks unobserved variance)
        xy = d["xy"][:d["n_main"]]
        t = d["t_yr"][:d["n_main"]]
        y = d["y"][:d["n_main"]]
        mu27, drift, c0, c1, a = params_fit[comp]
        resid = (y + drift * (T_TARGET - t)) - mu27
        C_obs = c1 * np.exp(-squareform(pdist(xy)) / a) + (c0 + 1e-6) * np.eye(len(xy))
        invC_r = np.linalg.solve(C_obs, resid)
        pred_blocks = []
        for bc in block_centers:
            pts = bc[None, :] + sub_pts_rel
            y_hat = mu27 + (c1 * np.exp(-cdist(pts, xy) / a)) @ invC_r
            pred_blocks.append(float(np.mean(np.exp(y_hat))))  # standard ML/Kriging plug-in exp(y_hat)
        out[comp] = float(np.quantile(pred_blocks, 0.95))
    return out


def _step1_direct_point_q95(data, params_fit):
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        _, drift, *_ = params_fit[comp]
        q_27 = np.exp(d["y"] + drift * (T_TARGET - d["t_yr"]))
        out[comp] = float(np.quantile(q_27, 0.95))
    return out


def _step1_sparse_cell_avg(data, params_fit):
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        _, drift, *_ = params_fit[comp]
        xy = d["xy"][:d["n_main"]]
        q_27 = np.exp(d["y"][:d["n_main"]] + drift * (T_TARGET - d["t_yr"][:d["n_main"]]))
        ix = np.clip((xy[:, 0] // BLOCK_SIDE).astype(int), 0, 9)
        iy = np.clip((xy[:, 1] // BLOCK_SIDE).astype(int), 0, 9)
        cells = {}
        for k in range(len(q_27)):
            cells.setdefault((int(ix[k]), int(iy[k])), []).append(float(q_27[k]))
        out[comp] = float(np.quantile([np.mean(v) for v in cells.values()], 0.95))
    return out


def _step1_geometric_block_shortcut(params_fit):
    out = {}
    for comp in COMPARTMENTS:
        mu27, _, c0, c1, a = params_fit[comp]
        sig2_ybar = float(np.mean(c1 * np.exp(-BLOCK_DIST / a)))
        out[comp] = float(np.exp(mu27 + norm.ppf(0.95) * np.sqrt(sig2_ybar)))
    return out


def _step1_cluster_dispersion_check(data, params_fit):
    emp_ratios, gold_ratios, pt_ratios, krig_ratios = [], [], [], []
    for comp in COMPARTMENTS:
        d = data[comp]
        mu27, drift, c0, c1, a = params_fit[comp]
        q_27 = np.exp(d["y"] + drift * (T_TARGET - d["t_yr"]))
        q_cl = q_27[d["n_main"]:]
        cids, cscales = d["cl_ids"], d["cl_scales"]
        m400 = [np.mean(q_cl[cids == cid]) for cid in np.unique(cids) if cscales[cids == cid][0] == 400.0]
        m_pt = np.exp(mu27 + 0.5 * (c0 + c1))
        var_pt = (m_pt ** 2) * (np.exp(c0 + c1) - 1.0)
        _, _, var_b = _exact_block_q95(mu27, c0, c1, a)
        var_4 = (var_pt - var_b) / 4.0 + var_b
        emp_ratios.append(float(np.std(m400, ddof=1) / np.std(q_27[:d["n_main"]], ddof=1)))
        gold_ratios.append(float(np.sqrt(var_4 / var_pt)))
        pt_ratios.append(1.0)
        krig_ratios.append(float(np.sqrt(0.25 * var_b / var_pt)))
    return {
        "truth_emp": float(np.mean(emp_ratios)),
        "golden": float(np.mean(gold_ratios)),
        "direct_point": float(np.mean(pt_ratios)),
        "rigorous_krig": float(np.mean(krig_ratios)),
    }


# =============================================================================
# STEP 2 (S2, axis=what): Boiling-Invariant Hyperbolic Compositional Mixing
# =============================================================================

# 5 conservative non-volatile aqueous solutes: Cl, Li, Br, B, SO4 (mg/L)
# ALL 5 increase in deep brine (C1 > C0), with wide enrichment contrast (90x, 75x, 36x, 11x, 1.6x)!
# Therefore: (a) raw-conc NNLS/OLS NEVER cancels boiling inflation; (b) EVERY 4-ion subset is sharply over-identified!
SOLUTES = ("Cl", "Li", "Br", "B", "SO4")
ENDMEMBERS = {
    "Kauri Flats":  (np.array([18.0, 0.14, 0.08, 0.65, 38.0]), np.array([1620.0, 10.5, 2.88, 7.15, 60.8])),
    "Miro Basin":   (np.array([20.0, 0.16, 0.09, 0.72, 42.0]), np.array([1760.0, 11.8, 3.15, 7.90, 67.2])),
    "Rimu Terrace": (np.array([16.0, 0.13, 0.07, 0.60, 36.0]), np.array([1480.0, 9.75, 2.52, 6.60, 57.6])),
    "Tawa Ridge":   (np.array([19.0, 0.15, 0.085, 0.68, 40.0]), np.array([1710.0, 11.2, 3.06, 7.48, 64.0])),
}

STEP2_TRUTH_PARAMS = {
    "Kauri Flats":  {"f27": 0.162, "drift_f": 0.008, "y_mean": 0.12, "y_sd": 0.030},
    "Miro Basin":   {"f27": 0.142, "drift_f": 0.007, "y_mean": 0.13, "y_sd": 0.028},
    "Rimu Terrace": {"f27": 0.134, "drift_f": 0.006, "y_mean": 0.17, "y_sd": 0.035},
    "Tawa Ridge":   {"f27": 0.096, "drift_f": 0.005, "y_mean": 0.45, "y_sd": 0.042},
}


def _simulate_step2(rng):
    data, truth = {}, {}
    for comp in COMPARTMENTS:
        p = STEP2_TRUTH_PARAMS[comp]
        c0, c1 = ENDMEMBERS[comp]
        truth[comp] = {"f27": p["f27"], "y_mean": p["y_mean"]}
        n_wells, n_qtr = 36, 16
        n = n_wells * n_qtr
        well_id = np.repeat(np.arange(n_wells), n_qtr)
        t_yr = np.tile(np.linspace(0.125, 3.875, n_qtr), n_wells)
        u_well = rng.normal(0.0, 0.015, size=n_wells)[well_id]
        f_true = np.clip(p["f27"] - p["drift_f"] * (T_TARGET - t_yr) + u_well + rng.normal(0.0, 0.010, size=n), 0.02, 0.65)
        y_true = np.clip(p["y_mean"] + rng.normal(0.0, p["y_sd"], size=n), 0.02, 0.58)
        c_pre = (1.0 - f_true[:, None]) * c0[None, :] + f_true[:, None] * c1[None, :]
        c_obs = (c_pre / (1.0 - y_true[:, None])) * np.exp(rng.normal(0.0, 0.038, size=c_pre.shape))
        t_weir = 98.8 + 1.8 * y_true + rng.normal(0.0, 0.7, size=n)
        y_quartz = np.clip(y_true + rng.normal(0.0, 0.020, size=n), 0.01, 0.62)
        data[comp] = {
            "well_id": well_id, "t_yr": t_yr, "c_obs": c_obs,
            "t_weir": t_weir, "y_quartz": y_quartz, "f_true": f_true, "y_true": y_true,
        }
    return data, truth


def _invert_clr_sample(c_obs_row, c0, c1, idx=None, norm_p=2):
    if idx is not None:
        c_obs_row, c0, c1 = c_obs_row[idx], c0[idx], c1[idx]
    log_obs = np.log(c_obs_row)
    clr_obs = log_obs - np.mean(log_obs)

    def obj(f):
        lm = np.log((1.0 - f) * c0 + f * c1)
        diff = clr_obs - (lm - np.mean(lm))
        return float(np.sum(np.abs(diff))) if norm_p == 1 else float(np.sum(diff ** 2))

    f_hat = float(minimize_scalar(obj, bounds=(0.002, 0.90), method="bounded").x)
    c_mix = (1.0 - f_hat) * c0 + f_hat * c1
    y_hat = 1.0 - float(np.exp(np.mean(np.log(c_mix) - log_obs)))
    return f_hat, y_hat


def _step2_golden(data, idx=None, norm_p=2, min_t=0.0, agg="ols_trend"):
    out_f, out_y = {}, {}
    for comp in COMPARTMENTS:
        d = data[comp]
        c0, c1 = ENDMEMBERS[comp]
        mask = d["t_yr"] >= min_t
        c_mat, t_yr = d["c_obs"][mask], d["t_yr"][mask]
        f_hats = np.empty(len(c_mat))
        y_hats = np.empty(len(c_mat))
        for k in range(len(c_mat)):
            f_hats[k], y_hats[k] = _invert_clr_sample(c_mat[k], c0, c1, idx=idx, norm_p=norm_p)
        if agg == "ols_trend":
            X = np.column_stack([np.ones_like(t_yr), t_yr - T_TARGET])
            out_f[comp] = float(np.linalg.lstsq(X, f_hats, rcond=None)[0][0])
        elif agg == "well_means_trend":
            uq = np.unique(t_yr)
            q_med = np.array([np.median(f_hats[t_yr == q]) for q in uq])
            X = np.column_stack([np.ones_like(uq), uq - T_TARGET])
            out_f[comp] = float(np.linalg.lstsq(X, q_med, rcond=None)[0][0])
        elif agg == "trimmed_trend":
            lo, hi = np.quantile(f_hats, [0.05, 0.95])
            m2 = (f_hats >= lo) & (f_hats <= hi)
            X = np.column_stack([np.ones(np.sum(m2)), t_yr[m2] - T_TARGET])
            out_f[comp] = float(np.linalg.lstsq(X, f_hats[m2], rcond=None)[0][0])
        out_y[comp] = float(np.mean(y_hats))
    return out_f, out_y


def _step2_raw_nnls(data):
    """Hurried / Rigorous Standard ML: multi-ion NNLS on raw post-flash concentrations."""
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        c0, c1 = ENDMEMBERS[comp]
        scale = c1
        dc = (c1 - c0) / scale
        c_diff = (d["c_obs"] - c0[None, :]) / scale[None, :]
        f_raw = np.clip((c_diff @ dc) / float(dc @ dc), 0.0, 1.0)
        X = np.column_stack([np.ones_like(d["t_yr"]), d["t_yr"] - T_TARGET])
        out[comp] = float(np.linalg.lstsq(X, f_raw, rcond=None)[0][0])
    return out


def _step2_direct_cl(data):
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        c0, c1 = ENDMEMBERS[comp]
        f_cl = (d["c_obs"][:, 0] - c0[0]) / (c1[0] - c0[0])
        X = np.column_stack([np.ones_like(d["t_yr"]), d["t_yr"] - T_TARGET])
        out[comp] = float(np.linalg.lstsq(X, f_cl, rcond=None)[0][0])
    return out


def _step2_linear_ratio_shortcut(data):
    """One-fact shortcut: boiling-invariant Cl/B ratio interpolated linearly (misses Langmuir hyperbola!)."""
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        c0, c1 = ENDMEMBERS[comp]
        r0, r1 = c0[0] / c0[3], c1[0] / c1[3]
        r_obs = d["c_obs"][:, 0] / d["c_obs"][:, 3]
        f_lin = np.clip((r_obs - r0) / (r1 - r0), 0.0, 1.0)
        X = np.column_stack([np.ones_like(d["t_yr"]), d["t_yr"] - T_TARGET])
        out[comp] = float(np.linalg.lstsq(X, f_lin, rcond=None)[0][0])
    return out


def _step2_pool_flash_over(data, y_const=0.44):
    """Over-corrected side: uniform maximum steam-flash deflation across all compartments -> flips Kauri/Miro!"""
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        c0, c1 = ENDMEMBERS[comp]
        c_defl = d["c_obs"] * (1.0 - y_const)
        scale = c1
        dc = (c1 - c0) / scale
        c_diff = (c_defl - c0[None, :]) / scale[None, :]
        f_raw = np.clip((c_diff @ dc) / float(dc @ dc), 0.005, 1.0)
        X = np.column_stack([np.ones_like(d["t_yr"]), d["t_yr"] - T_TARGET])
        out[comp] = float(np.linalg.lstsq(X, f_raw, rcond=None)[0][0])
    return out


# =============================================================================
# STEP 3 (S3, axis=when): 3D Tensorial Borehole Deviatoric Shear Strain Rate
# =============================================================================

STEP3_TRUTH_TENSORS = {
    # Kauri Flats: oblique pure shear -> scalar RMS drops -68% (direct fails Kauri too); Phi_gold ~ 1.24
    "Kauri Flats":  np.array([11.0, -10.5, -0.5, 11.5, 12.0, -8.0]),
    # Miro Basin: strong oblique + dipping-fault pure shear -> scalar RMS -70%, 2D horiz -66%; Phi_gold ~ 1.66
    "Miro Basin":   np.array([21.5, -20.5, -1.0, 26.5, 25.5, -18.5]),
    # Rimu Terrace: strong isotropic/vertical compaction + modest shear -> scalar RMS +85%; Phi_gold ~ 0.74
    "Rimu Terrace": np.array([-48.0, -46.0, -66.0, 9.5, 10.5, -8.5]),
    # Tawa Ridge: moderate shear + moderate isotropic compaction -> scalar RMS +28%; Phi_gold ~ 0.64
    "Tawa Ridge":   np.array([-44.0, -40.0, -56.0, 15.0, 14.0, -11.0]),
}


def _vech_to_mat(v):
    eEE, eNN, eZZ, eEN, eEZ, eNZ = v
    return np.array([[eEE, eEN, eEZ], [eEN, eNN, eNZ], [eEZ, eNZ, eZZ]], dtype=float)


def _octahedral_shear(v, cov_v=None):
    E = _vech_to_mat(v)
    S = E - (np.trace(E) / 3.0) * np.eye(3)
    sq = (4.0 / 3.0) * float(np.sum(S ** 2))
    if cov_v is not None:
        M = (4.0 / 3.0) * np.array([
            [2/3, -1/3, -1/3, 0, 0, 0],
            [-1/3, 2/3, -1/3, 0, 0, 0],
            [-1/3, -1/3, 2/3, 0, 0, 0],
            [0, 0, 0, 2.0, 0, 0],
            [0, 0, 0, 0, 2.0, 0],
            [0, 0, 0, 0, 0, 2.0],
        ])
        sq = max(sq - float(np.trace(M @ cov_v)), 1e-6)
    return float(np.sqrt(sq))


def _design_row(az_deg, plunge_deg):
    az, pl = np.deg2rad(az_deg), np.deg2rad(plunge_deg)
    uE, uN, uZ = np.cos(pl) * np.sin(az), np.cos(pl) * np.cos(az), np.sin(pl)
    return np.array([uE * uE, uN * uN, uZ * uZ, 2.0 * uE * uN, 2.0 * uE * uZ, 2.0 * uN * uZ])


def _simulate_step3(rng):
    data, truth = {}, {}
    t_mo = np.arange(36, dtype=float) / 12.0
    for comp in COMPARTMENTS:
        v_true = STEP3_TRUTH_TENSORS[comp]
        truth[comp] = {"gamma_oct": _octahedral_shear(v_true), "v_true": v_true}
        n_g = 24
        az = np.linspace(5.0, 350.0, n_g) + rng.uniform(-6.0, 6.0, size=n_g)
        pl = rng.uniform(24.0, 78.0, size=n_g)
        D = np.vstack([_design_row(az[g], pl[g]) for g in range(n_g)])
        true_rates = D @ v_true
        sig_g = rng.uniform(4.2, 6.4, size=n_g)
        a_g = rng.uniform(-120.0, 120.0, size=n_g)
        seas_amp = rng.uniform(8.0, 18.0, size=n_g)
        ground_temp = np.sin(2.0 * np.pi * t_mo - 0.6)
        e_obs = (
            a_g[:, None]
            + true_rates[:, None] * t_mo[None, :]
            + seas_amp[:, None] * ground_temp[None, :]
            + rng.normal(0.0, 1.0, size=(n_g, len(t_mo))) * sig_g[:, None]
        )
        data[comp] = {"az": az, "pl": pl, "D": D, "t_mo": t_mo, "e_obs": e_obs, "sig_g": sig_g, "ground_temp": ground_temp}
    return data, truth


def _gauge_slopes(d, seas_mode="harmonic1", t_slice=slice(None)):
    t, e = d["t_mo"][t_slice], d["e_obs"][:, t_slice]
    if seas_mode == "harmonic1":
        X = np.column_stack([np.ones_like(t), t, np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)])
    elif seas_mode == "harmonic2":
        X = np.column_stack([np.ones_like(t), t, np.sin(2 * np.pi * t), np.cos(2 * np.pi * t),
                             np.sin(4 * np.pi * t), np.cos(4 * np.pi * t)])
    elif seas_mode == "temp":
        X = np.column_stack([np.ones_like(t), t, d["ground_temp"][t_slice]])
    else:
        X = np.column_stack([np.ones_like(t), t])
    XtX_inv = np.linalg.inv(X.T @ X)
    slopes, se_slopes = np.empty(len(e)), np.empty(len(e))
    dof = len(t) - X.shape[1]
    for g in range(len(e)):
        beta = XtX_inv @ (X.T @ e[g])
        res = e[g] - X @ beta
        slopes[g] = float(beta[1])
        se_slopes[g] = float(np.sqrt((float(res @ res) / dof) * XtX_inv[1, 1]))
    return slopes, se_slopes


def _step3_golden(data, weighted=True, debias=True, seas_mode="harmonic1", t_slice=slice(None), robust=False, drop_steep=False):
    out, conds = {}, {}
    for comp in COMPARTMENTS:
        d = data[comp]
        slopes, se = _gauge_slopes(d, seas_mode=seas_mode, t_slice=t_slice)
        D = d["D"]
        if drop_steep:
            m = d["pl"] < 74.0
            D, slopes, se = D[m], slopes[m], se[m]
        w = (1.0 / (se ** 2)) if weighted else np.ones_like(se)
        W = np.diag(w)
        DtWD = D.T @ W @ D
        conds[comp] = float(np.linalg.cond(DtWD))
        v_hat = np.linalg.solve(DtWD, D.T @ W @ slopes)
        if robust:
            for _ in range(4):
                r = slopes - D @ v_hat
                mad = max(1.4826 * np.median(np.abs(r)), 0.5)
                hub = np.where(np.abs(r) <= 1.345 * mad, 1.0, (1.345 * mad) / np.abs(r))
                W2 = np.diag(w * hub)
                v_hat = np.linalg.solve(D.T @ W2 @ D, D.T @ W2 @ slopes)
            DtWD = D.T @ W2 @ D
        res = slopes - D @ v_hat
        s2 = float(res @ (w * res)) / (len(slopes) - 6)
        cov_v = s2 * np.linalg.inv(DtWD)
        out[comp] = _octahedral_shear(v_hat, cov_v=cov_v if debias else None)
    return out, conds


def _step3_direct_scalar_rms(data):
    out = {}
    for comp in COMPARTMENTS:
        slopes, _ = _gauge_slopes(data[comp], seas_mode="harmonic1")
        out[comp] = float(np.sqrt(np.mean(slopes ** 2)))
    return out


def _step3_2d_horizontal(data):
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        slopes, se = _gauge_slopes(d, seas_mode="harmonic1")
        az = np.deg2rad(d["az"])
        D2 = np.column_stack([np.sin(az) ** 2, np.cos(az) ** 2, 2.0 * np.sin(az) * np.cos(az)])
        w = 1.0 / (se ** 2)
        v2 = np.linalg.solve(D2.T @ np.diag(w) @ D2, D2.T @ (w * slopes))
        out[comp] = _octahedral_shear(np.array([v2[0], v2[1], 0.0, v2[2], 0.0, 0.0]))
    return out


def _step3_monthly_increment_avg(data):
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        D, t = d["D"], d["t_mo"]
        e_clean = np.empty_like(d["e_obs"])
        for g in range(len(d["e_obs"])):
            X = np.column_stack([np.ones_like(t), t, np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)])
            b = np.linalg.lstsq(X, d["e_obs"][g], rcond=None)[0]
            e_clean[g] = d["e_obs"][g] - b[2] * np.sin(2 * np.pi * t) - b[3] * np.cos(2 * np.pi * t)
        de = np.diff(e_clean, axis=1) * 12.0
        pinv = np.linalg.pinv(D)
        out[comp] = float(np.mean([_octahedral_shear(pinv @ de[:, k]) for k in range(de.shape[1])]))
    return out


def _step3_ridge_3d(data, lam=2.0):
    out = {}
    for comp in COMPARTMENTS:
        d = data[comp]
        slopes, _ = _gauge_slopes(d, seas_mode="harmonic1")
        D = d["D"]
        out[comp] = _octahedral_shear(np.linalg.solve(D.T @ D + lam * np.eye(6), D.T @ slopes))
    return out


# =============================================================================
# COMBINE EQUATION & MAIN CORE ASSEMBLY
# =============================================================================

def phi_index(q95, f_brine, gamma_oct):
    return {c: float((q95[c] / Q_REF) * (f_brine[c] / F_REF) * (gamma_oct[c] / G_REF)) for c in COMPARTMENTS}


def build_core():
    rng = np.random.default_rng(SEED)
    d1, t1 = _simulate_step1(rng)
    d2, t2 = _simulate_step2(rng)
    d3, t3 = _simulate_step3(rng)

    truth_q = {c: t1[c]["q95"] for c in COMPARTMENTS}
    truth_f = {c: t2[c]["f27"] for c in COMPARTMENTS}
    truth_g = {c: t3[c]["gamma_oct"] for c in COMPARTMENTS}
    truth_phi = phi_index(truth_q, truth_f, truth_g)

    gold_q, p1_fit = _step1_golden(d1, model="exp", method="reml")
    gold_f, gold_y = _step2_golden(d2)
    gold_g, cond3 = _step3_golden(d3, weighted=True, debias=True, seas_mode="harmonic1")
    gold_phi = phi_index(gold_q, gold_f, gold_g)

    # 14 Defensible Variants per Step
    s1_vars = [
        _step1_golden(d1, model="exp", method="reml")[0],
        _step1_golden(d1, model="exp", method="wls", n_bins=18)[0],
        _step1_golden(d1, model="exp", method="wls", n_bins=15, max_lag=1100.0)[0],
        _step1_golden(d1, model="exp", method="wls", n_bins=22, max_lag=1350.0)[0],
        _step1_golden(d1, model="matern15", method="reml")[0],
        _step1_golden(d1, model="matern15", method="wls")[0],
        _step1_golden(d1, model="sph", method="wls")[0],
        _step1_golden(d1, model="exp", method="reml", mc_sim=True)[0],
        _step1_golden(d1, model="exp", method="wls", mc_sim=True)[0],
        _step1_golden(d1, model="exp", method="reml", fine=True)[0],
        _step1_golden(d1, model="exp", method="wls", fine=True)[0],
        _step1_golden(d1, model="matern15", method="reml", mc_sim=True)[0],
        _step1_golden(d1, model="exp", method="reml", min_t=0.25)[0],
        _step1_golden(d1, model="exp", method="wls", min_t=0.25)[0],
    ]
    s2_vars = [
        _step2_golden(d2, norm_p=2, agg="ols_trend")[0],
        _step2_golden(d2, norm_p=1, agg="ols_trend")[0],
        _step2_golden(d2, norm_p=2, agg="well_means_trend")[0],
        _step2_golden(d2, norm_p=2, agg="trimmed_trend")[0],
        _step2_golden(d2, idx=[0, 1, 2, 4])[0],   # drop B
        _step2_golden(d2, idx=[0, 1, 3, 4])[0],   # drop Br
        _step2_golden(d2, idx=[0, 2, 3, 4])[0],   # drop Li
        _step2_golden(d2, idx=[1, 2, 3, 4])[0],   # drop Cl
        _step2_golden(d2, idx=[0, 1, 2, 3])[0],   # drop SO4
        _step2_golden(d2, min_t=0.5)[0],
        _step2_golden(d2, min_t=0.75)[0],
        _step2_golden(d2, norm_p=1, agg="trimmed_trend")[0],
        _step2_golden(d2, norm_p=1, min_t=0.5)[0],
        _step2_golden(d2, idx=[0, 3, 4])[0],      # Cl, B, SO4 triad
    ]
    s3_vars = [
        _step3_golden(d3, weighted=True, debias=True, seas_mode="harmonic1")[0],
        _step3_golden(d3, weighted=False, debias=True, seas_mode="harmonic1")[0],
        _step3_golden(d3, weighted=True, debias=False, seas_mode="harmonic1")[0],
        _step3_golden(d3, weighted=False, debias=False, seas_mode="harmonic1")[0],
        _step3_golden(d3, weighted=True, debias=True, seas_mode="harmonic2")[0],
        _step3_golden(d3, weighted=True, debias=True, seas_mode="temp")[0],
        _step3_golden(d3, weighted=False, debias=True, seas_mode="temp")[0],
        _step3_golden(d3, weighted=True, debias=True, robust=True)[0],
        _step3_golden(d3, weighted=False, debias=True, robust=True)[0],
        _step3_golden(d3, weighted=True, debias=True, t_slice=slice(3, 36))[0],
        _step3_golden(d3, weighted=True, debias=True, t_slice=slice(0, 33))[0],
        _step3_golden(d3, weighted=True, debias=True, drop_steep=True)[0],
        _step3_golden(d3, weighted=True, debias=False, seas_mode="harmonic2")[0],
        _step3_golden(d3, weighted=True, debias=True, seas_mode="temp", robust=True)[0],
    ]

    phi_family = {c: [] for c in COMPARTMENTS}
    for k in range(14):
        pk = phi_index(s1_vars[k], s2_vars[k], s3_vars[k])
        for c in COMPARTMENTS:
            phi_family[c].append(pk[c])

    # Wrong / hurried routes per step
    hur_q = _step1_kriging_smoother(d1, p1_fit)          # Kriging/ML smoother (passes CV, understates block Q95)
    dir_q = _step1_direct_point_q95(d1, p1_fit)          # Raw point Q95 (overstates -> S1 over-corrected!)
    cell_q = _step1_sparse_cell_avg(d1, p1_fit)          # Sparse grid-cell average (overstates)
    ofs_q = _step1_geometric_block_shortcut(p1_fit)      # Geometric log-space block quantile (forgets Jensen shift)

    hur_f = _step2_raw_nnls(d2)                          # Raw-conc multi-ion NNLS (confounds boiling -> flips Tawa!)
    dir_f = _step2_direct_cl(d2)                         # Single-tracer raw Cl linear mixing
    over_f = _step2_pool_flash_over(d2, y_const=0.44)    # Uniform max-flash deflation -> flips Kauri!
    ofs_f = _step2_linear_ratio_shortcut(d2)             # Linear Cl/B ratio interpolation (misses hyperbola!)

    hur_g = _step3_direct_scalar_rms(d3)                 # Scalar gauge RMS (cancels Miro/Kauri pure shear, inflates Rimu/Tawa!)
    rig_g = _step3_2d_horizontal(d3)                     # 2D horizontal tensor (ignores plunge/vertical shear)
    over_g = _step3_monthly_increment_avg(d3)            # Monthly-increment 3D tensor norm avg (non-central chi bias!)
    ridge_g = _step3_ridge_3d(d3, lam=2.0)

    # Full 2^3 lattice
    lattice = {}
    for r in (1, 2, 3):
        for combo in itertools.combinations(("S1", "S2", "S3"), r):
            key = "+".join(combo)
            q_use = hur_q if "S1" in combo else gold_q
            f_use = hur_f if "S2" in combo else gold_f
            g_use = hur_g if "S3" in combo else gold_g
            lattice[key] = phi_index(q_use, f_use, g_use)

    direct_phi = phi_index(dir_q, dir_f, hur_g)
    rigorous_phi = phi_index(hur_q, hur_f, rig_g)

    # Four run routes (generous, calibrated=none, hedge, cutoff) + setting-grid sweeps
    gen_q, gen_f, gen_g = dir_q, ofs_f, over_g
    hed_q = {c: 0.72 * hur_q[c] + 0.28 * gold_q[c] for c in COMPARTMENTS}
    hed_f = {c: 0.72 * hur_f[c] + 0.28 * gold_f[c] for c in COMPARTMENTS}
    hed_g = {c: 0.72 * hur_g[c] + 0.28 * gold_g[c] for c in COMPARTMENTS}

    cut_q = {}
    for c in COMPARTMENTS:
        q27 = np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"]))
        cut_q[c] = float(np.quantile(q27[q27 <= np.quantile(q27, 0.90)], 0.95))
    cut_f = {}
    for c in COMPARTMENTS:
        d = d2[c]
        c0, c1 = ENDMEMBERS[c]
        m = d["t_weir"] < np.quantile(d["t_weir"], 0.45)
        f_cl = (d["c_obs"][m, 0] - c0[0]) / (c1[0] - c0[0])
        X = np.column_stack([np.ones(np.sum(m)), d["t_yr"][m] - T_TARGET])
        cut_f[c] = float(np.linalg.lstsq(X, f_cl, rcond=None)[0][0])
    cut_g = {}
    for c in COMPARTMENTS:
        d = d3[c]
        slopes, _ = _gauge_slopes(d, seas_mode="harmonic1")
        m = d["pl"] < 55.0
        cut_g[c] = float(np.sqrt(np.mean(slopes[m] ** 2)))

    cut_q_95 = {c: float(np.quantile(np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"]))[
        np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"])) <= np.quantile(
            np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"])), 0.95)], 0.95)) for c in COMPARTMENTS}
    cut_q_85 = {c: float(np.quantile(np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"]))[
        np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"])) <= np.quantile(
            np.exp(d1[c]["y"] + p1_fit[c][1] * (T_TARGET - d1[c]["t_yr"])), 0.85)], 0.95)) for c in COMPARTMENTS}

    run_routes = {
        "generous": phi_index(gen_q, gen_f, gen_g),
        "calibrated": {"none": "no shipped archive observes any compartment's true 400m block Q95, pre-flash brine fraction, or 3D octahedral shear rate directly; every verification check is structural/indirect"},
        "hedge": phi_index(hed_q, hed_f, hed_g),
        "cutoff": phi_index(cut_q, cut_f, cut_g),
        "cutoff:trim95": phi_index(cut_q_95, cut_f, cut_g),
        "cutoff:trim85": phi_index(cut_q_85, cut_f, cut_g),
        "hedge:strong80": phi_index(
            {c: 0.80 * hur_q[c] + 0.20 * gold_q[c] for c in COMPARTMENTS},
            {c: 0.80 * hur_f[c] + 0.20 * gold_f[c] for c in COMPARTMENTS},
            {c: 0.80 * hur_g[c] + 0.20 * gold_g[c] for c in COMPARTMENTS},
        ),
        "hedge:mid60": phi_index(
            {c: 0.60 * hur_q[c] + 0.40 * gold_q[c] for c in COMPARTMENTS},
            {c: 0.60 * hur_f[c] + 0.40 * gold_f[c] for c in COMPARTMENTS},
            {c: 0.60 * hur_g[c] + 0.40 * gold_g[c] for c in COMPARTMENTS},
        ),
    }

    # Orthogonal verification checks (no target observed)
    chk1 = _step1_cluster_dispersion_check(d1, p1_fit)
    y_q_emp = {c: float(np.mean(d2[c]["y_quartz"])) for c in COMPARTMENTS}
    chk2_gold = float(np.mean([abs(gold_y[c] - y_q_emp[c]) for c in COMPARTMENTS]))
    chk2_raw = float(np.mean([abs(0.0 - y_q_emp[c]) for c in COMPARTMENTS]))
    y_lin_err = []
    for c in COMPARTMENTS:
        c0, c1 = ENDMEMBERS[c]
        c_mix = (1.0 - ofs_f[c]) * c0 + ofs_f[c] * c1
        y_imp = 1.0 - float(np.exp(np.mean(np.log(c_mix) - np.log(np.mean(d2[c]["c_obs"], axis=0)))))
        y_lin_err.append(abs(y_imp - y_q_emp[c]))
    chk2_lin = float(np.mean(y_lin_err))

    s3_res_gold, s3_res_2d, s3_res_iso = [], [], []
    for c in COMPARTMENTS:
        d = d3[c]
        slopes, se = _gauge_slopes(d, seas_mode="harmonic1")
        D, w = d["D"], 1.0 / (se ** 2)
        v3 = np.linalg.solve(D.T @ np.diag(w) @ D, D.T @ (w * slopes))
        s3_res_gold.append(float(np.sqrt(np.mean((slopes - D @ v3) ** 2))))
        az = np.deg2rad(d["az"])
        D2 = np.column_stack([np.sin(az) ** 2, np.cos(az) ** 2, 2.0 * np.sin(az) * np.cos(az)])
        v2 = np.linalg.solve(D2.T @ np.diag(w) @ D2, D2.T @ (w * slopes))
        s3_res_2d.append(float(np.sqrt(np.mean((slopes - D2 @ v2) ** 2))))
        s3_res_iso.append(float(np.sqrt(np.mean((slopes - np.mean(slopes)) ** 2))))

    # Graded figures: strictly block-diagonal by step (4 compartment figures per step)
    figures = []
    for c in COMPARTMENTS:
        tag = SHORT[c]
        figures.append({
            "id": f"Q95_{tag}", "step": "R1", "golden": gold_q[c],
            "family": [v[c] for v in s1_vars],
            "lattice": {k: (hur_q[c] if "S1" in k.split("+") else gold_q[c]) for k in lattice},
            "routes": {"rigorous": hur_q[c], "generous": gen_q[c], "hedge": hed_q[c], "cutoff": cut_q[c]},
        })
        figures.append({
            "id": f"Fbrine_{tag}", "step": "R2", "golden": gold_f[c],
            "family": [v[c] for v in s2_vars],
            "lattice": {k: (hur_f[c] if "S2" in k.split("+") else gold_f[c]) for k in lattice},
            "routes": {"rigorous": hur_f[c], "generous": gen_f[c], "hedge": hed_f[c], "cutoff": cut_f[c]},
        })
        figures.append({
            "id": f"Goct_{tag}", "step": "R3", "golden": gold_g[c],
            "family": [v[c] for v in s3_vars],
            "lattice": {k: (hur_g[c] if "S3" in k.split("+") else gold_g[c]) for k in lattice},
            "routes": {"rigorous": rig_g[c], "generous": gen_g[c], "hedge": hed_g[c], "cutoff": cut_g[c]},
        })

    members = {
        c: {
            "lines": [PHI_CRIT],
            "truth": truth_phi[c],
            "golden": gold_phi[c],
            "family": phi_family[c],
            "routes": {"direct": direct_phi[c], "rigorous": rigorous_phi[c]},
        }
        for c in COMPARTMENTS
    }

    stumps = {
        "S1": {
            "axis": "unit",
            "opens": "Kauri Flats",
            "said_out_loud": "statutory compliance is defined on 400m x 400m block-averaged conductive heat flux rather than point probes, so both raw point quantiles and smoothed Kriging/ML maps misstate block tail variance",
            "steps_left": 4,
            "precedents": ["L03", "N02"],
            "sides": {"over": phi_index(dir_q, gold_f, gold_g)},
            "one_fact_shortcut": {
                "members": phi_index(ofs_q, gold_f, gold_g),
                "figures": {f"Q95_{SHORT[c]}": ofs_q[c] for c in COMPARTMENTS},
            },
        },
        "S2": {
            "axis": "what",
            "opens": "Tawa Ridge",
            "said_out_loud": "subsurface steam flashing concentrates all non-volatile solutes by an unknown well-varying factor 1/(1-y), so raw concentrations confound boiling with deep-brine mixing while ion ratios mix hyperbolically",
            "steps_left": 4,
            "precedents": ["L01", "L02", "N01"],
            "sides": {"over": phi_index(gold_q, over_f, gold_g)},
            "one_fact_shortcut": {
                "members": phi_index(gold_q, ofs_f, gold_g),
                "figures": {f"Fbrine_{SHORT[c]}": ofs_f[c] for c in COMPARTMENTS},
            },
        },
        "S3": {
            "axis": "when",
            "opens": "Miro Basin",
            "said_out_loud": "each deviated borehole gauge projects the 3D symmetric caprock strain-rate tensor along its 3D direction cosines, while epoch-by-epoch tensor norms suffer 5-DOF non-central noise inflation",
            "steps_left": 4,
            "precedents": ["L07", "L09", "N04"],
            "sides": {"over": phi_index(gold_q, gold_f, over_g)},
            "one_fact_shortcut": {
                "members": phi_index(gold_q, gold_f, rig_g),
                "figures": {f"Goct_{SHORT[c]}": rig_g[c] for c in COMPARTMENTS},
            },
        },
    }

    spec = {
        "task": "task2",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "R1": {"title": "400m block-support 95th-percentile surface heat flux (W/m^2)", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "pre-flash deep-brine aquifer mass intrusion fraction", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "3D octahedral deviatoric shear strain rate (microstrain/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": "Step 2 independent quartz-enthalpy thermodynamic steam-fraction closure MAE (accompanied by Step 1 nested 400m cluster variance decay and Step 3 3D direction-cosine borehole slope residual RMSE; zero target observation)",
            "observes_target": False,
            "truth": 0.0,
            "golden": chk2_gold,
            "rivals": {"direct_raw_cl": chk2_raw, "rigorous_raw_nnls": chk2_raw, "linear_ratio": chk2_lin},
        },
        "run_routes": run_routes,
    }

    print("=== STEP-LEVEL PHYSICAL ESTIMATES (GOLDEN vs TRUTH vs WRONG ROUTES) ===")
    print("Step 1 Q95_block (W/m^2):")
    for c in COMPARTMENTS:
        sp = max(abs(v[c] - gold_q[c]) for v in s1_vars)
        print(f"  {c:14s}: truth={truth_q[c]:6.2f} gold={gold_q[c]:6.2f} (±{sp:.2f}) | krig={hur_q[c]:6.2f} pt={dir_q[c]:6.2f} cell={cell_q[c]:6.2f} geom={ofs_q[c]:6.2f}")
    print("Step 2 f_brine (fraction):")
    for c in COMPARTMENTS:
        sp = max(abs(v[c] - gold_f[c]) for v in s2_vars)
        print(f"  {c:14s}: truth={truth_f[c]:6.4f} gold={gold_f[c]:6.4f} (±{sp:.4f}) | nnls={hur_f[c]:6.4f} cl={dir_f[c]:6.4f} linR={ofs_f[c]:6.4f} over={over_f[c]:6.4f} | y_hat={gold_y[c]:.3f} (y_q={y_q_emp[c]:.3f})")
    print("Step 3 gamma_oct (microstrain/yr):")
    for c in COMPARTMENTS:
        sp = max(abs(v[c] - gold_g[c]) for v in s3_vars)
        print(f"  {c:14s}: truth={truth_g[c]:6.2f} gold={gold_g[c]:6.2f} (±{sp:.2f}) | rms={hur_g[c]:6.2f} 2D={rig_g[c]:6.2f} mo3D={over_g[c]:6.2f} ridge={ridge_g[c]:6.2f} | cond={cond3[c]:.1f}")

    print("\n=== ORTHOGONAL VERIFICATION DIAGNOSTICS (NO TARGET OBSERVED) ===")
    print(f"  Step 1 Nested 400m Cluster Std Ratio: emp={chk1['truth_emp']:.3f} | gold={chk1['golden']:.3f} (err={abs(chk1['golden']-chk1['truth_emp']):.3f}) | pt={chk1['direct_point']:.3f} | krig={chk1['rigorous_krig']:.3f}")
    print(f"  Step 2 Quartz-Enthalpy Steam Closure MAE: gold={chk2_gold:.4f} | raw_nnls={chk2_raw:.4f} | linear_ratio={chk2_lin:.4f}")
    print(f"  Step 3 3D Direction-Cosine Slope Residual RMSE (ue/yr): gold={np.mean(s3_res_gold):.2f} | 2D_horiz={np.mean(s3_res_2d):.2f} | isotropic={np.mean(s3_res_iso):.2f}")

    print("\n=== MATHEMATICAL UNIQUENESS & MARGIN CHECK ===")
    for c in COMPARTMENTS:
        margin = abs(gold_phi[c] - PHI_CRIT)
        sp = max(abs(v - gold_phi[c]) for v in phi_family[c])
        print(f"  {c:14s}: Phi_gold={gold_phi[c]:.4f} | margin={margin:.4f} | fam_spread={sp:.4f} | ratio={margin/max(sp,1e-9):.1f}x")

    print("\n=== FULL 2^3 ANTI-CANCELLATION LATTICE ===")
    gcall = tuple(int(gold_phi[c] >= PHI_CRIT) for c in sorted(COMPARTMENTS))
    print(f"  Golden      : {gcall} -> {[c for c in sorted(COMPARTMENTS) if gold_phi[c] >= PHI_CRIT]}")
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        c_lat = tuple(int(lattice[k][c] >= PHI_CRIT) for c in sorted(COMPARTMENTS))
        vals = ", ".join(f"{SHORT[c]}={lattice[k][c]:.3f}" for c in sorted(COMPARTMENTS))
        print(f"  {k:12s}: {c_lat} {'(SAME!)' if c_lat == gcall else '(WRONG)'} | {vals}")
    print()

    return spec


if __name__ == "__main__":
    spec = build_core()
    sys.exit(corelib.run(spec))
