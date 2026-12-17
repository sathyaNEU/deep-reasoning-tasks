#!/usr/bin/env python3
"""task1 Architecture 3 (v3) analytical stump core: Caledonian Sterling Assurance plc
2027 Balance-Sheet Risk-Capital Sleeve Allocation.

Three genuinely independent Level 5 all-hard quantitative-finance steps (25/25/25 + 15 REC + 10 IF = 100):
  S1 (R1): Cross-sectional asset pricing under omitted moderate-variance high-Sharpe latent factors
           and factor measurement error (Giglio-Xiu 2021 three-pass / RP-PCA vs Fama-MacBeth, RidgeCV, PLS-CV, K=4 PCA).
  S2 (R2): Label-free, instrument-free simultaneous daily credit-spread / portfolio feedback identified via
           non-Gaussian higher moments & independent volatility (Lanne-Meitz-Saikkonen 2017 Skew-t/Student-t PML,
           Cumulant GMM, ICA, Sentana-Fiorentini Structural GARCH vs OLS, VAR+Cholesky, Student-t Reg, LAD, DCC-GARCH).
  S3 (R3): Long-horizon (5-year / 60-month) multi-asset liability hedging under multivariate rank-2 cointegration
           (Johansen VECM / Canonical VECM / DOLS+ECM / FMOLS+ECM vs 1M MVO, VAR-in-differences, DCC-GARCH, Static OLS).

Non-additive constrained capital allocation across five proposed 2027 UK bulk-annuity balance-sheet sleeves
under efficiency hurdle H_min = 58.0 bps/yr per 1.0% solvency capital and binding solvency risk-capital cap
B_cap = GBP 195.0 million (ranked_list_under_cap / constrained_allocation_or_schedule).
"""
import itertools
import os
import sys
import numpy as np
from scipy import linalg, optimize, stats
from scipy.special import gammaln

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".agents", "skills", "stumping"))
import corelib  # noqa: E402

# ==============================================================================
# FROZEN SEEDS, DIMENSIONS, AND BUSINESS MANDATE SCHEDULE (GBP)
# ==============================================================================
SEED_S1 = 202711
SEED_S2 = 202709
SEED_S3 = 202811

N1, T1, K1 = 240, 228, 6     # Step 1: 240 portfolios x 228 months (2008-01..2026-12, N > T => 54,720 rows)
T2, N_SLV2 = 2500, 10        # Step 2: 2,500 trading days (2017-01..2026-12) x 10 sleeves = 25,000 rows
T3, H_HOR = 204, 60          # Step 3: 204 monthly returns (2010-01..2026-12), 5-year (60-month) horizon
Z_99 = 2.3263478740408408    # Exact 99% one-sided standard normal quantile

H_MIN = 58.0                 # Minimum Capital Efficiency Hurdle (bps/yr per 1.0% solvency risk capital)
B_CAP = 195.0                # Binding 2027 Solvency Risk-Capital Budget Cap (GBP millions)

# Five proposed 2027 UK bulk-annuity balance-sheet sleeves (GBP m notional, bps/yr spreads/fees, % base capital)
SLEEVES = {
    "Macro_Funding_Premia": {
        "name": "Macro-Funding Premia Sleeve",
        "N": 920.0, "y0": 175.0, "beta_g": 0.65, "fee": 28.0,
        "base": 6.10, "m_c": 0.12, "u_L": 0.20,
    },
    "Sterling_Corporate_Carry": {
        "name": "Sterling Corporate Carry Sleeve",
        "N": 860.0, "y0": 545.0, "beta_g": 0.00, "fee": 26.0,
        "base": 4.80, "m_c": 0.72, "u_L": 0.15,
    },
    "Real_Asset_Overlay": {
        "name": "Real-Asset Liability Overlay",
        "N": 820.0, "y0": 525.0, "beta_g": 0.00, "fee": 24.0,
        "base": 4.65, "m_c": 0.12, "u_L": 1.65,
    },
    "Core_Gilt_Plus": {
        "name": "Core Gilt-Plus Anchor Sleeve",
        "N": 860.0, "y0": 405.0, "beta_g": 0.00, "fee": 18.0,
        "base": 6.05, "m_c": 0.10, "u_L": 0.18,
    },
    "Tactical_Credit_Overlay": {
        "name": "Tactical Credit-Macro Sleeve",
        "N": 780.0, "y0": 625.0, "beta_g": 0.11, "fee": 30.0,
        "base": 2.20, "m_c": 1.50, "u_L": 2.80,
    },
}


def eval_sleeves(lam_g, cc_cred, te_5y):
    """Non-additive balance-sheet capital efficiency and solvency risk capital per sleeve."""
    eff, sc, net = {}, {}, {}
    for k, p in SLEEVES.items():
        nr = p["y0"] + p["beta_g"] * lam_g - p["fee"]
        c_pct = float(np.sqrt(p["base"] ** 2 + (p["m_c"] * cc_cred) ** 2 + (p["u_L"] * te_5y) ** 2))
        sc[k] = p["N"] * c_pct / 100.0
        eff[k] = nr / c_pct
        net[k] = nr
    return eff, sc, net


def approved_slate(lam_g, cc_cred, te_5y):
    """Exact Charter Section 2 constrained approval rule:
    1) Exclude sleeves with Eff_j < H_MIN;
    2) Rank eligible sleeves descending by Eff_j (tie-break: lower SC_j);
    3) Approve sequentially while cumulative solvency risk capital <= B_CAP (skip any sleeve exceeding remaining cap).
    Also computes exact knapsack-maximizing-GBP-net-return subset to verify 100% agreement."""
    eff, sc, net = eval_sleeves(lam_g, cc_cred, te_5y)
    elig = [k for k in SLEEVES if eff[k] >= H_MIN]
    elig_ranked = sorted(elig, key=lambda k: (-eff[k], sc[k], k))
    chosen, cum_sc = [], 0.0
    for k in elig_ranked:
        if cum_sc + sc[k] <= B_CAP + 1e-12:
            chosen.append(k)
            cum_sc += sc[k]
    best_val, best_knap = -1e18, ()
    for r in range(len(elig) + 1):
        for comb in itertools.combinations(elig, r):
            tot_sc = sum(sc[k] for k in comb)
            if tot_sc <= B_CAP + 1e-12:
                val = sum(SLEEVES[k]["N"] * net[k] / 10000.0 for k in comb)
                if val > best_val:
                    best_val = val
                    best_knap = tuple(sorted(comb))
    return tuple(sorted(chosen)), cum_sc, best_knap, eff, sc


# ==============================================================================
# STEP 1: GIGLIO-XIU THREE-PASS LATENT FACTOR RISK PREMIA (N = 240, T = 228, K = 6)
# ==============================================================================
def gen_step1(seed=SEED_S1):
    rng = np.random.default_rng(seed)
    sig_v = np.array([4.80, 3.40, 2.90, 2.55, 0.82, 0.78])
    gamma_v = np.array([0.48, 0.25, 0.28, 0.36, 0.65, 0.60])
    eta = np.array([-0.30, -0.26, -0.24, -0.26, 0.90, 0.84])
    sig_z = 3.90

    B = rng.normal(0.0, 1.0, size=(N1, K1))
    B[:, 0] = np.abs(B[:, 0]) * 0.45 + 0.85
    for k in range(1, K1):
        B[:, k] -= B[:, :k] @ np.linalg.lstsq(B[:, :k], B[:, k], rcond=None)[0]
        B[:, k] = B[:, k] / np.std(B[:, k])

    V_tilde = rng.normal(0.0, 1.0, size=(T1, K1)) * sig_v
    V = V_tilde + gamma_v
    sig_u = rng.uniform(1.8, 2.6, size=N1)
    U = rng.normal(0.0, 1.0, size=(T1, N1)) * sig_u
    R = V @ B.T + U

    Q_rot = np.array([
        [1.00, 0.05, -0.04, 0.02],
        [-0.08, 0.98, 0.10, -0.05],
        [0.05, -0.10, 0.96, 0.08],
        [-0.03, 0.06, -0.07, 0.99],
    ])
    F_pub = V[:, :4] @ Q_rot.T + rng.normal(0.0, 0.10, size=(T1, 4))
    z = rng.normal(0.0, sig_z, size=T1)
    g = 0.02 + V_tilde @ eta + z

    lam_pop = float(eta @ gamma_v) * 1200.0
    sr_pop = (lam_pop / 100.0) / np.sqrt(12.0 * float(eta @ np.diag(sig_v ** 2) @ eta))
    return {"R": R, "F_pub": F_pub, "g": g, "sig_u": sig_u, "lam_pop": lam_pop, "sr_pop": sr_pop}


def s1_three_pass(R, g, K, free_intercept=False, rp_gamma=0.0, gls=False, sub_idx=None):
    R_use = R[:, sub_idx] if sub_idx is not None else R
    T_l, N_l = R_use.shape
    Rb = R_use.mean(axis=0)
    Rc = R_use - Rb
    gc = g - g.mean()
    M = (Rc.T @ Rc) / T_l + rp_gamma * np.outer(Rb, Rb)
    vals, vecs = linalg.eigh(M)
    Bh = vecs[:, np.argsort(vals)[::-1][:K]]
    Vh = R_use @ Bh
    Vc = Vh - Vh.mean(axis=0)
    X2 = np.column_stack([np.ones(N_l), Bh]) if free_intercept else Bh
    if gls:
        Eh = Rc - Vc @ Bh.T
        sw = 1.0 / np.sqrt(np.maximum(np.var(Eh, axis=0, ddof=K), 1e-6))
        gh = np.linalg.lstsq(X2 * sw[:, None], Rb * sw, rcond=None)[0]
    else:
        gh = np.linalg.lstsq(X2, Rb, rcond=None)[0]
    gh = gh[1:] if free_intercept else gh
    eh = np.linalg.lstsq(Vc, gc, rcond=None)[0]
    lam = float(eh @ gh) * 1200.0
    grep = Vc @ eh
    sr = (lam / 100.0) / (np.sqrt(12.0) * np.std(grep, ddof=1))
    return lam, sr


def s1_bai_ng_k(R, kmax=12):
    T_l, N_l = R.shape
    Rc = R - R.mean(axis=0)
    evals = np.sort(linalg.eigvalsh((Rc @ Rc.T) / T_l))[::-1]
    tot = np.sum(evals)
    c_nt = min(N_l, T_l)
    best_k, best_ic = 1, 1e30
    for k in range(1, kmax + 1):
        vk = max((tot - np.sum(evals[:k])) / N_l, 1e-12)
        ic = np.log(vk) + k * ((N_l + T_l) / (N_l * T_l)) * np.log(c_nt)
        if ic < best_ic:
            best_ic, best_k = ic, k
    return best_k


def s1_ridge_cv(R, g, alphas=np.logspace(1, 7, 45)):
    T_l = R.shape[0]
    Rb = R.mean(0); Rc = R - Rb; gc = g - g.mean()
    folds = np.array_split(np.arange(T_l), 5)
    # Precompute fold Gram matrices for fast CV sweep
    grams = []
    for va in folds:
        tr = np.setdiff1d(np.arange(T_l), va)
        grams.append((tr, va, Rc[tr] @ Rc[tr].T, Rc[va] @ Rc[tr].T))
    best_a, best_mse = alphas[0], 1e30
    for a in alphas:
        mse = 0.0
        for tr, va, Gtr, Gva in grams:
            coef = linalg.solve(Gtr + a * np.eye(len(tr)), gc[tr], assume_a="pos")
            mse += np.mean((gc[va] - Gva @ coef) ** 2)
        if mse < best_mse:
            best_mse, best_a = mse, a
    w = Rc.T @ linalg.solve(Rc @ Rc.T + best_a * np.eye(T_l), gc, assume_a="pos")
    lam = float(w @ Rb) * 1200.0
    sr = (lam / 100.0) / (np.sqrt(12.0) * np.std(Rc @ w, ddof=1))
    return lam, sr, best_a, best_mse / 5.0


def s1_pls_cv(R, g, max_c=6):
    def pls_fit(X, y, nc):
        Xk, yk = X.copy(), y.copy()
        Pm, Wm, qv = [], [], []
        for _ in range(nc):
            w = Xk.T @ yk
            w /= (linalg.norm(w) + 1e-15)
            t = Xk @ w
            d = float(t @ t) + 1e-15
            p = (Xk.T @ t) / d
            q = float(yk @ t) / d
            Xk -= np.outer(t, p)
            yk -= q * t
            Pm.append(p); Wm.append(w); qv.append(q)
        W = np.column_stack(Wm); P = np.column_stack(Pm)
        return W @ linalg.solve(P.T @ W, np.array(qv))

    T_l = R.shape[0]
    Rb = R.mean(0); Rc = R - Rb; gc = g - g.mean()
    folds = np.array_split(np.arange(T_l), 5)
    best_c, best_mse = 1, 1e30
    for nc in range(1, max_c + 1):
        mse = 0.0
        for va in folds:
            tr = np.setdiff1d(np.arange(T_l), va)
            mse += np.mean((gc[va] - Rc[va] @ pls_fit(Rc[tr], gc[tr], nc)) ** 2)
        if mse < best_mse:
            best_mse, best_c = mse, nc
    w = pls_fit(Rc, gc, best_c)
    lam = float(w @ Rb) * 1200.0
    sr = (lam / 100.0) / (np.sqrt(12.0) * np.std(Rc @ w, ddof=1))
    return lam, sr, best_c, best_mse / 5.0


def s1_analyze(d1, full_variants=True):
    R, F_pub, g = d1["R"], d1["F_pub"], d1["g"]
    T_l, N_l = R.shape
    Rb = R.mean(0); Rc = R - Rb; gc = g - g.mean()
    k_bn = s1_bai_ng_k(R)
    gold = s1_three_pass(R, g, K=k_bn)
    if not full_variants:
        return {"k_bn": k_bn, "golden": gold}

    # 14 defensible full-spectrum structural variants
    corrs = np.abs(Rc.T @ gc) / (np.std(Rc, 0) * np.std(gc) * T_l)
    top180 = np.argsort(corrs)[::-1][:180]
    top200 = np.argsort(corrs)[::-1][:200]
    variants = {
        "GX_K6": gold,
        "GX_K7": s1_three_pass(R, g, 7),
        "GX_K8": s1_three_pass(R, g, 8),
        "GX_K9": s1_three_pass(R, g, 9),
        "GX_K10": s1_three_pass(R, g, 10),
        "GX_K12": s1_three_pass(R, g, 12),
        "GX_K6_free_int": s1_three_pass(R, g, 6, free_intercept=True),
        "GX_K6_GLS": s1_three_pass(R, g, 6, gls=True),
        "GX_K7_GLS": s1_three_pass(R, g, 7, gls=True),
        "RP_PCA_g5": s1_three_pass(R, g, 6, rp_gamma=5.0),
        "RP_PCA_g10": s1_three_pass(R, g, 6, rp_gamma=10.0),
        "RP_PCA_g20": s1_three_pass(R, g, 6, rp_gamma=20.0),
        "Supervised_PCA_180": s1_three_pass(R, g, 6, sub_idx=top180),
        "Supervised_PCA_200": s1_three_pass(R, g, 6, sub_idx=top200),
    }

    # Rivals
    b1 = (Rc.T @ gc) / (gc @ gc)
    lam_fm1 = float(np.linalg.lstsq(np.column_stack([np.ones(N_l), b1]), Rb, rcond=None)[0][1]) * 1200.0
    sr_fm1 = (lam_fm1 / 100.0) / (np.sqrt(12.0) * np.std(gc, ddof=1))

    F5 = np.column_stack([F_pub, g])
    F5c = F5 - F5.mean(0)
    B5 = np.linalg.lstsq(F5c, Rc, rcond=None)[0].T
    Xcs = np.column_stack([np.ones(N_l), B5])
    c5 = np.linalg.lstsq(Xcs, Rb, rcond=None)[0]
    lam_fm5 = float(c5[5]) * 1200.0
    r2_cs_fm5 = 1.0 - np.var(Rb - Xcs @ c5) / np.var(Rb)
    E5 = Rc - F5c @ B5.T
    sw5 = 1.0 / np.sqrt(np.var(E5, 0, ddof=6))
    lam_fm5_gls = float(np.linalg.lstsq(Xcs * sw5[:, None], Rb * sw5, rcond=None)[0][5]) * 1200.0
    sr_fm5 = (lam_fm5 / 100.0) / (np.sqrt(12.0) * np.std(gc, ddof=1))
    sr_fm5_gls = (lam_fm5_gls / 100.0) / (np.sqrt(12.0) * np.std(gc, ddof=1))

    lam_ridge, sr_ridge, a_ridge, mse_ridge = s1_ridge_cv(R, g)
    lam_pls, sr_pls, nc_pls, mse_pls = s1_pls_cv(R, g)
    gx4 = s1_three_pass(R, g, 4)
    gx3 = s1_three_pass(R, g, 3)

    # Diagnostics
    evals_R = np.sort(linalg.eigvalsh((Rc @ Rc.T) / T_l))[::-1]
    vals_m, vecs_m = linalg.eigh((Rc.T @ Rc) / T_l)
    Bh6 = vecs_m[:, np.argsort(vals_m)[::-1][:6]]
    E6 = Rc - (Rc @ Bh6) @ Bh6.T
    mp_edge = float(np.mean(np.var(E6, axis=0, ddof=6))) * (1.0 + np.sqrt(N_l / T_l)) ** 2
    evals_E5 = np.sort(linalg.eigvalsh((E5 @ E5.T) / T_l))[::-1]
    evals_E6 = np.sort(linalg.eigvalsh((E6 @ E6.T) / T_l))[::-1]

    folds = np.array_split(np.arange(T_l), 5)
    mse_pcr6 = 0.0
    for va in folds:
        tr = np.setdiff1d(np.arange(T_l), va)
        _, vtr = linalg.eigh((Rc[tr].T @ Rc[tr]) / len(tr))
        Btr = vtr[:, -6:]
        et = np.linalg.lstsq(Rc[tr] @ Btr, gc[tr], rcond=None)[0]
        mse_pcr6 += np.mean((gc[va] - (Rc[va] @ Btr) @ et) ** 2)
    mse_pcr6 /= 5.0

    r_hat6 = Bh6 @ np.linalg.lstsq(Bh6, Rb, rcond=None)[0]
    rms_alpha_6 = float(np.sqrt(np.mean((Rb - r_hat6) ** 2))) * 1200.0
    rms_alpha_5 = float(np.sqrt(np.mean((Rb - Xcs @ c5) ** 2))) * 1200.0
    Bh4 = vecs_m[:, np.argsort(vals_m)[::-1][:4]]
    r_hat4 = Bh4 @ np.linalg.lstsq(Bh4, Rb, rcond=None)[0]
    rms_alpha_4 = float(np.sqrt(np.mean((Rb - r_hat4) ** 2))) * 1200.0

    return {
        "k_bn": k_bn, "golden": gold, "variants": variants,
        "rivals": {
            "univ_fm": (lam_fm1, sr_fm1),
            "fm5_ols": (lam_fm5, sr_fm5),
            "fm5_gls": (lam_fm5_gls, sr_fm5_gls),
            "ridge_cv": (lam_ridge, sr_ridge),
            "pls_cv": (lam_pls, sr_pls),
            "gx_k4": gx4,
            "gx_k3": gx3,
        },
        "diag": {
            "mp_edge": mp_edge,
            "e5_over_mp": float(evals_R[4] / mp_edge),
            "e6_over_mp": float(evals_R[5] / mp_edge),
            "e7_over_mp": float(evals_R[6] / mp_edge),
            "res_e5_over_mp": float(evals_E5[0] / mp_edge),
            "res_e6_over_mp": float(evals_E6[0] / mp_edge),
            "var_share_pc4": float(evals_R[:4].sum() / evals_R.sum()),
            "var_share_pc6": float(evals_R[:6].sum() / evals_R.sum()),
            "r2_cs_fm5": float(r2_cs_fm5),
            "mse_ridge": float(mse_ridge),
            "mse_pcr6": float(mse_pcr6),
            "mse_pls": float(mse_pls),
            "a_ridge": float(a_ridge),
            "nc_pls": int(nc_pls),
            "rms_alpha_6": rms_alpha_6,
            "rms_alpha_5": rms_alpha_5,
            "rms_alpha_4": rms_alpha_4,
        },
    }


# ==============================================================================
# STEP 2: LABEL-FREE NON-GAUSSIAN CUMULANT SVAR + STRUCTURAL GARCH (T = 2,500)
# ==============================================================================
def _gen_skew_heavy_garch(rng, T, target_std, skew_sign, omega=0.10, a_g=0.10, b_g=0.80):
    xi = 1.65 if skew_sign > 0 else (1.0 / 1.65)
    df = 5.0
    p_pos = xi ** 2 / (1.0 + xi ** 2)
    u = rng.uniform(size=T)
    z_half = np.abs(rng.standard_t(df, size=T))
    raw = np.where(u < p_pos, z_half * xi, -z_half / xi)
    eps = (raw - raw.mean()) / raw.std()
    h = np.empty(T)
    h[0] = 1.0
    for t in range(1, T):
        h[t] = omega + a_g * (eps[t - 1] ** 2 * h[t - 1]) + b_g * h[t - 1]
    e = np.sqrt(h) * eps
    return (e - e.mean()) / e.std() * target_std


def gen_step2(seed=SEED_S2):
    rng = np.random.default_rng(seed)
    alpha_true = -0.12
    beta_true = -3.80
    kappa_true = 1.0 - alpha_true * beta_true
    sig1_true, sig2_true = 0.14, 1.50
    e1 = _gen_skew_heavy_garch(rng, T2, sig1_true, +1)
    e2 = _gen_skew_heavy_garch(rng, T2, sig2_true, -1)

    # Efficient daily markets (zero lag autocorrelation => Lagged-Return 2SLS First-Stage F ~ 1.0, completely dead!)
    A_inv = linalg.inv(np.array([[1.0, -alpha_true], [-beta_true, 1.0]]))
    Y = (A_inv @ np.vstack([e1, e2])).T

    cc_pop = Z_99 * np.sqrt(10.0) * abs(beta_true / kappa_true) * sig1_true
    return {"Y": Y, "e1": e1, "e2": e2, "beta_pop": beta_true, "alpha_pop": alpha_true, "cc_pop": cc_pop}


def _fs_skewt_logpdf(x, df, xi):
    m1 = 2.0 * np.sqrt(df / np.pi) * np.exp(gammaln((df + 1.0) / 2.0) - gammaln(df / 2.0)) / (df - 1.0)
    mu = m1 * (xi - 1.0 / xi)
    var = (df / (df - 2.0)) * (xi ** 2 + 1.0 / xi ** 2 - 1.0) - mu ** 2
    sd = np.sqrt(max(var, 1e-8))
    y = x * sd + mu
    sc = np.where(y >= 0.0, xi, 1.0 / xi)
    return np.log(2.0 / (xi + 1.0 / xi)) + stats.t.logpdf(y / sc, df=df) + np.log(sd)


def _s2_whiten(Y, var_lags=1):
    if var_lags == 0:
        U = Y - Y.mean(0)
    else:
        n = len(Y) - var_lags
        X = np.column_stack([np.ones(n)] + [Y[var_lags - l : len(Y) - l] for l in range(1, var_lags + 1)])
        B = np.linalg.lstsq(X, Y[var_lags:], rcond=None)[0]
        U = Y[var_lags:] - X @ B
    Su = np.cov(U.T)
    ev, ec = linalg.eigh(Su)
    W_wh = ec @ np.diag(1.0 / np.sqrt(ev)) @ ec.T
    S_half = ec @ np.diag(np.sqrt(ev)) @ ec.T
    Z = U @ W_wh
    return U, Z, S_half


def _theta_decode(theta, S_half, Z):
    c, s = np.cos(theta), np.sin(theta)
    R_th = np.array([[c, -s], [s, c]])
    B0 = S_half @ R_th.T
    aA, bA = B0[0, 1] / B0[1, 1], B0[1, 0] / B0[0, 0]
    aB, bB = B0[0, 0] / B0[1, 0], B0[1, 1] / B0[0, 1]
    s1_raw = c * Z[:, 0] - s * Z[:, 1]
    s2_raw = s * Z[:, 0] + c * Z[:, 1]
    if abs(aA * bA) < 1.0:
        a, b = aA, bA
        sig1 = abs(1.0 - a * b) * abs(B0[0, 0])
        sh1, sh2 = s1_raw * np.sign(B0[0, 0]), s2_raw * np.sign(B0[1, 1])
    else:
        a, b = aB, bB
        sig1 = abs(1.0 - a * b) * abs(B0[0, 1])
        sh1, sh2 = s2_raw * np.sign(B0[0, 1]), s1_raw * np.sign(B0[1, 0])
    cc = Z_99 * np.sqrt(10.0) * abs(b / (1.0 - a * b)) * sig1
    return float(b), float(cc), float(a), float(sig1), sh1, sh2


def _s2_fit_skewt(Z, S_half):
    # Fast coarse 1D profile search for theta, then exact L-BFGS-B joint polish
    grid = np.linspace(0.0, np.pi / 2.0, 24, endpoint=False)
    th0 = min(grid, key=lambda th: np.mean(np.abs(np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]))
              + np.mean(np.abs(np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])))

    def obj(p):
        th, ldf1, ldf2, lxi1, lxi2 = p
        df1, df2 = 2.1 + np.exp(np.clip(ldf1, -4, 4)), 2.1 + np.exp(np.clip(ldf2, -4, 4))
        xi1, xi2 = np.exp(np.clip(lxi1, -1.5, 1.5)), np.exp(np.clip(lxi2, -1.5, 1.5))
        c, s = np.cos(th), np.sin(th)
        s1 = c * Z[:, 0] - s * Z[:, 1]
        s2 = s * Z[:, 0] + c * Z[:, 1]
        return -(np.sum(_fs_skewt_logpdf(s1, df1, xi1)) + np.sum(_fs_skewt_logpdf(s2, df2, xi2)))

    best = min(
        (optimize.minimize(obj, [th_init, np.log(2.5), np.log(2.5), sgn * 0.35, -sgn * 0.35], method="BFGS")
         for th_init in (th0, (th0 + np.pi / 4.0) % (np.pi / 2.0)) for sgn in (1.0, -1.0)),
        key=lambda r: r.fun,
    )
    return best.x[0], -best.fun, _theta_decode(best.x[0], S_half, Z)


def _s2_fit_t(Z, S_half):
    grid = np.linspace(0.0, np.pi / 2.0, 24, endpoint=False)
    th0 = min(grid, key=lambda th: np.mean(np.abs(np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]))
              + np.mean(np.abs(np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])))

    def obj(p):
        th, ldf1, ldf2 = p
        df1, df2 = 2.05 + np.exp(np.clip(ldf1, -4, 4)), 2.05 + np.exp(np.clip(ldf2, -4, 4))
        c, s = np.cos(th), np.sin(th)
        s1 = c * Z[:, 0] - s * Z[:, 1]
        s2 = s * Z[:, 0] + c * Z[:, 1]
        sc1, sc2 = np.sqrt((df1 - 2.0) / df1), np.sqrt((df2 - 2.0) / df2)
        return -(np.sum(stats.t.logpdf(s1, df=df1, scale=sc1)) + np.sum(stats.t.logpdf(s2, df=df2, scale=sc2)))

    best = min(
        (optimize.minimize(obj, [th_init, np.log(2.5), np.log(2.5)], method="BFGS")
         for th_init in (th0, (th0 + np.pi / 4.0) % (np.pi / 2.0))),
        key=lambda r: r.fun,
    )
    return best.x[0], -best.fun, _theta_decode(best.x[0], S_half, Z)


def _s2_fit_ged(Z, S_half, th0):
    def ged_logpdf(x, nu):
        lam = np.sqrt(np.exp(gammaln(1.0 / nu) - gammaln(3.0 / nu)))
        return np.log(nu) - np.log(2.0 * lam) - gammaln(1.0 / nu) - (np.abs(x) / lam) ** nu

    def obj(p):
        th, lnu1, lnu2 = p
        nu1 = 0.5 + 1.5 / (1.0 + np.exp(-np.clip(lnu1, -6, 6)))
        nu2 = 0.5 + 1.5 / (1.0 + np.exp(-np.clip(lnu2, -6, 6)))
        c, s = np.cos(th), np.sin(th)
        s1 = c * Z[:, 0] - s * Z[:, 1]
        s2 = s * Z[:, 0] + c * Z[:, 1]
        return -(np.sum(ged_logpdf(s1, nu1)) + np.sum(ged_logpdf(s2, nu2)))

    res = optimize.minimize(obj, [th0, -0.5, -0.5], method="BFGS")
    return _theta_decode(res.x[0], S_half, Z)[:2]


def _s2_fit_struct_garch(Z, S_half, th0):
    """Sentana-Fiorentini (2001) / Lanne-Saikkonen (2007) Structural Student-t GARCH(1,1)-MLE."""
    def obj(p):
        th, la1, lb1, la2, lb2, ldf = p
        a1 = 0.25 / (1.0 + np.exp(-np.clip(la1, -6, 6)))
        b1 = (0.98 - a1) / (1.0 + np.exp(-np.clip(lb1, -6, 6)))
        a2 = 0.25 / (1.0 + np.exp(-np.clip(la2, -6, 6)))
        b2 = (0.98 - a2) / (1.0 + np.exp(-np.clip(lb2, -6, 6)))
        df = 2.2 + np.exp(np.clip(ldf, -4, 4))
        w1, w2 = 1.0 - a1 - b1, 1.0 - a2 - b2
        c, s = np.cos(th), np.sin(th)
        s1 = c * Z[:, 0] - s * Z[:, 1]
        s2 = s * Z[:, 0] + c * Z[:, 1]
        s1sq, s2sq = s1 ** 2, s2 ** 2
        h1 = np.empty(len(s1sq)); h2 = np.empty(len(s2sq))
        h1[0] = 1.0; h2[0] = 1.0
        for t in range(1, len(s1sq)):
            h1[t] = w1 + a1 * s1sq[t - 1] + b1 * h1[t - 1]
            h2[t] = w2 + a2 * s2sq[t - 1] + b2 * h2[t - 1]
        sc = np.sqrt((df - 2.0) / df)
        ll1 = stats.t.logpdf(s1 / np.sqrt(h1), df=df, scale=sc) - 0.5 * np.log(h1)
        ll2 = stats.t.logpdf(s2 / np.sqrt(h2), df=df, scale=sc) - 0.5 * np.log(h2)
        return -(np.sum(ll1) + np.sum(ll2))

    res = optimize.minimize(obj, [th0, -0.4, 2.0, -0.4, 2.0, np.log(3.0)], method="BFGS")
    return _theta_decode(res.x[0], S_half, Z)[:2]


def _s2_fit_dcc_garch_chol(U):
    def fit_garch11(x):
        s2 = np.var(x)
        x2 = x ** 2 / s2
        def nll(p):
            a = 0.25 / (1.0 + np.exp(-np.clip(p[0], -6, 6)))
            b = (0.98 - a) / (1.0 + np.exp(-np.clip(p[1], -6, 6)))
            w = 1.0 - a - b
            h = np.empty(len(x2)); h[0] = 1.0
            for t in range(1, len(x2)):
                h[t] = w + a * x2[t - 1] + b * h[t - 1]
            return 0.5 * np.sum(np.log(h) + x2 / h)
        r = optimize.minimize(nll, [-0.5, 1.5], method="Nelder-Mead", options={"maxiter": 400})
        a = 0.25 / (1.0 + np.exp(-r.x[0])); b = (0.98 - a) / (1.0 + np.exp(-r.x[1])); w = 1.0 - a - b
        h = np.empty(len(x2)); h[0] = 1.0
        for t in range(1, len(x2)):
            h[t] = w + a * x2[t - 1] + b * h[t - 1]
        return h * s2, x / np.sqrt(h * s2)

    h1, z1 = fit_garch11(U[:, 0])
    h2, z2 = fit_garch11(U[:, 1])
    rho_bar = float(np.corrcoef(z1, z2)[0, 1])
    beta_dcc = float(np.mean(rho_bar * np.sqrt(h2 / h1)))
    cc_dcc = Z_99 * np.sqrt(10.0) * abs(rho_bar) * float(np.sqrt(np.mean(h2)))
    e2_dcc = z2 - rho_bar * z1
    corr_sq_dcc = float(np.corrcoef(z1 ** 2, e2_dcc ** 2)[0, 1])
    return beta_dcc, cc_dcc, corr_sq_dcc


def s2_analyze(d2, full_variants=True):
    Y = d2["Y"]
    U, Z, S_half = _s2_whiten(Y, var_lags=1)
    u1, u2 = U[:, 0], U[:, 1]

    th_gold, ll_skewt, dec_gold = _s2_fit_skewt(Z, S_half)
    b_gold, cc_gold, a_gold, s1_gold, sh1_g, sh2_g = dec_gold
    if not full_variants:
        return {"golden": (b_gold, cc_gold)}

    ll_gauss = float(np.sum(stats.norm.logpdf(Z[:, 0])) + np.sum(stats.norm.logpdf(Z[:, 1])))
    _, ll_t, dec_t = _s2_fit_t(Z, S_half)
    v_ged = _s2_fit_ged(Z, S_half, th_gold)

    def _1d_best(fn):
        return min((optimize.minimize_scalar(fn, bounds=(lo, hi), method="bounded")
                    for lo, hi in [(0.0, np.pi / 4.0), (np.pi / 4.0, np.pi / 2.0)]), key=lambda r: r.fun).x

    th_lap = _1d_best(lambda th: np.mean(np.abs(np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]))
                      + np.mean(np.abs(np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])))
    th_hsec = _1d_best(lambda th: np.mean(np.log(np.cosh(0.5 * np.pi * (np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]))))
                       + np.mean(np.log(np.cosh(0.5 * np.pi * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])))))
    th_c4 = _1d_best(lambda th: (np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 3 * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])) ** 2
                                 + np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 3) ** 2
                                 + (np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 2 * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 2) - 1.0) ** 2))
    th_c34 = _1d_best(lambda th: (np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 2 * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])) ** 2
                                  + np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 2) ** 2
                                  + 0.25 * (np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 3 * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])) ** 2
                                            + np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 3) ** 2
                                            + (np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 2 * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 2) - 1.0) ** 2)))
    th_jade = _1d_best(lambda th: -((np.mean((np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 4) - 3.0) ** 2
                                    + (np.mean((np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 4) - 3.0) ** 2))
    th_ica_lc = _1d_best(lambda th: -((np.mean(np.log(np.cosh(np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]))) - 0.374567) ** 2
                                      + (np.mean(np.log(np.cosh(np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]))) - 0.374567) ** 2))
    th_ica_exp = _1d_best(lambda th: -((np.mean(-np.exp(-0.5 * (np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]) ** 2)) + 1.0 / np.sqrt(2.0)) ** 2
                                       + (np.mean(-np.exp(-0.5 * (np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1]) ** 2)) + 1.0 / np.sqrt(2.0)) ** 2))
    v_sg = _s2_fit_struct_garch(Z, S_half, th_gold)
    _, Z0, Sh0 = _s2_whiten(Y, var_lags=0)
    v_var0 = _s2_fit_skewt(Z0, Sh0)[2][:2]
    _, Z2, Sh2 = _s2_whiten(Y, var_lags=2)
    v_var2 = _s2_fit_skewt(Z2, Sh2)[2][:2]
    _, Za, Sha = _s2_whiten(Y[:2250], var_lags=1)
    v_sub1 = _s2_fit_skewt(Za, Sha)[2][:2]
    _, Zb, Shb = _s2_whiten(Y[250:], var_lags=1)
    v_sub2 = _s2_fit_skewt(Zb, Shb)[2][:2]

    variants = {
        "Skew_t_PML": (b_gold, cc_gold),
        "Student_t_PML": dec_t[:2],
        "GED_PML": v_ged,
        "Laplace_PML": _theta_decode(th_lap, S_half, Z)[:2],
        "Hyperbolic_Secant_PML": _theta_decode(th_hsec, S_half, Z)[:2],
        "Cumulant4_GMM": _theta_decode(th_c4, S_half, Z)[:2],
        "Cumulant34_GMM": _theta_decode(th_c34, S_half, Z)[:2],
        "JADE_ICA": _theta_decode(th_jade, S_half, Z)[:2],
        "FastICA_logcosh": _theta_decode(th_ica_lc, S_half, Z)[:2],
        "FastICA_gauss": _theta_decode(th_ica_exp, S_half, Z)[:2],
        "Sentana_Fiorentini_GARCH": v_sg,
        "VAR0_Skew_t_PML": v_var0,
        "VAR2_Skew_t_PML": v_var2,
        "Subwin_2017_2025": v_sub1,
        "Subwin_2018_2026": v_sub2,
    }

    # Rivals
    b_ols = float(np.cov(u1, u2)[0, 1] / np.var(u1))
    e2_chol = u2 - b_ols * u1
    cc_ols = Z_99 * np.sqrt(10.0) * abs(b_ols) * float(np.std(u1, ddof=1))
    corr_sq_ols = float(np.corrcoef(u1 ** 2, e2_chol ** 2)[0, 1])

    res_treg = optimize.minimize(
        lambda p: -np.sum(stats.t.logpdf(u2 - p[0] - p[1] * u1, df=2.1 + np.exp(p[3]), scale=np.exp(p[2]))),
        [0.0, b_ols, np.log(np.std(e2_chol)), np.log(3.0)], method="BFGS"
    )
    b_treg = float(res_treg.x[1])
    cc_treg = Z_99 * np.sqrt(10.0) * abs(b_treg) * float(np.std(u1, ddof=1))

    res_lad = optimize.minimize(lambda p: np.sum(np.abs(u2 - p[0] - p[1] * u1)), [0.0, b_ols], method="Nelder-Mead")
    b_lad = float(res_lad.x[1])
    cc_lad = Z_99 * np.sqrt(10.0) * abs(b_lad) * float(np.std(u1, ddof=1))

    b_dcc, cc_dcc, corr_sq_dcc = _s2_fit_dcc_garch_chol(U)

    X_iv = np.column_stack([np.ones(len(Y) - 2), Y[1:-1], Y[:-2]])
    y_iv = Y[2:, 0]
    yhat_iv = X_iv @ np.linalg.lstsq(X_iv, y_iv, rcond=None)[0]
    F_iv = float((np.sum((yhat_iv - y_iv.mean()) ** 2) / 4.0) / (np.sum((y_iv - yhat_iv) ** 2) / (len(y_iv) - 5)))

    folds = np.array_split(np.arange(len(U)), 5)
    rmse_ols_cv = np.sqrt(np.mean([
        np.mean((u2[va] - (np.cov(u1[np.setdiff1d(np.arange(len(U)), va)], u2[np.setdiff1d(np.arange(len(U)), va)])[0, 1]
                           / np.var(u1[np.setdiff1d(np.arange(len(U)), va)])) * u1[va]) ** 2)
        for va in folds
    ]))
    rmse_struct_cv = np.sqrt(np.mean((u2 - b_gold * u1) ** 2))

    corr_sq_gold = float(np.corrcoef(sh1_g ** 2, sh2_g ** 2)[0, 1])
    skew_sh1, skew_sh2 = float(stats.skew(sh1_g)), float(stats.skew(sh2_g))

    return {
        "golden": (b_gold, cc_gold), "alpha_gold": a_gold, "sig1_gold": s1_gold,
        "variants": variants,
        "rivals": {
            "ols_chol_ce": (b_ols, cc_ols),
            "chol_ec": (0.0, 0.0),
            "student_t_reg": (b_treg, cc_treg),
            "lad_quantile": (b_lad, cc_lad),
            "dcc_garch_chol": (b_dcc, cc_dcc),
        },
        "diag": {
            "corr_sq_gold": corr_sq_gold,
            "corr_sq_ols": corr_sq_ols,
            "corr_sq_dcc": corr_sq_dcc,
            "dLL_skewt_vs_gauss": float(ll_skewt - ll_gauss),
            "dLL_t_vs_gauss": float(ll_t - ll_gauss),
            "F_lag_iv": F_iv,
            "rmse_ols_cv": float(rmse_ols_cv),
            "rmse_struct_cv": float(rmse_struct_cv),
            "ab_loop": float(a_gold * b_gold),
            "ab_swapped": float(1.0 / (a_gold * b_gold)),
            "skew_credit_shock": skew_sh1,
            "skew_equity_shock": skew_sh2,
        },
    }


# ==============================================================================
# STEP 3: MULTIVARIATE COINTEGRATED VECM (r = 2, 5 SERIES, T = 204, H = 60 MONTHS)
# ==============================================================================
def _horizon_cov(Pi, G1, Su, H_hor=H_HOR, G2=None):
    k = Pi.shape[0]
    A1 = np.eye(k) + Pi + (G1 if G1 is not None else 0.0)
    A2 = -(G1 if G1 is not None else np.zeros((k, k))) + (G2 if G2 is not None else 0.0)
    A3 = -(G2 if G2 is not None else np.zeros((k, k)))
    Psi = [np.eye(k)]
    for h in range(1, H_hor):
        term = A1 @ Psi[h - 1]
        if h >= 2:
            term = term + A2 @ Psi[h - 2]
        if h >= 3 and G2 is not None:
            term = term + A3 @ Psi[h - 3]
        Psi.append(term)
    return sum(Psi[h] @ Su @ Psi[h].T for h in range(H_hor))


def _opt_hedge(Om, H_hor=H_HOR, long_only=False):
    ones = np.ones(4)
    KKT = np.block([[Om[:4, :4], ones[:, None]], [ones[None, :], np.zeros((1, 1))]])
    w = linalg.solve(KKT, np.concatenate([Om[:4, 4], [1.0]]))[:4]
    if long_only and np.any(w < 0.0):
        res = optimize.minimize(
            lambda x: float(np.concatenate([x, [-1.0]]) @ Om @ np.concatenate([x, [-1.0]])),
            np.clip(w, 0.01, 0.97) / np.clip(w, 0.01, 0.97).sum(),
            bounds=[(0.0, 1.0)] * 4,
            constraints={"type": "eq", "fun": lambda x: np.sum(x) - 1.0},
        )
        w = res.x
    wt = np.concatenate([w, [-1.0]])
    te = 100.0 * np.sqrt(max(float(wt @ Om @ wt), 0.0) / (H_hor / 12.0))
    hr = 100.0 * float(w[2] + w[3])
    return w, te, hr


def gen_step3(seed=SEED_S3):
    rng = np.random.default_rng(seed)
    beta_true = np.array([
        [0.10,  0.50],
        [0.18, -0.50],
        [0.46, -0.50],
        [0.26,  0.50],
        [-1.00, 0.00],
    ])
    alpha_true = np.array([
        [-0.025, -0.085],
        [-0.025,  0.085],
        [-0.055,  0.085],
        [-0.045, -0.085],
        [ 0.145,  0.000],
    ])
    L_u = np.array([
        [0.056, 0.004,  0.004, 0.000, 0.014, 0.000, 0.000, 0.000, 0.000],
        [0.050, 0.005,  0.036, 0.000, 0.000, 0.015, 0.000, 0.000, 0.000],
        [0.016, 0.058, -0.022, 0.000, 0.000, 0.000, 0.014, 0.000, 0.000],
        [0.014, 0.048,  0.038, 0.028, 0.000, 0.000, 0.000, 0.014, 0.000],
        [0.048, 0.012,  0.008, 0.004, 0.000, 0.000, 0.000, 0.000, 0.016],
    ])
    Su_true = L_u @ L_u.T
    mu_raw = np.array([0.0036, 0.0044, 0.0041, 0.0049, 0.0042])
    P_perp = np.eye(5) - beta_true @ linalg.solve(beta_true.T @ beta_true, beta_true.T)
    mu_true = P_perp @ mu_raw
    Pi_true = alpha_true @ beta_true.T

    burn = 150
    P_all = np.zeros((burn + T3 + 1, 5))
    U_all = rng.multivariate_normal(np.zeros(5), Su_true, size=burn + T3)
    for t in range(burn + T3):
        P_all[t + 1] = P_all[t] + mu_true + Pi_true @ P_all[t] + U_all[t]
    P = P_all[burn:] - P_all[burn]

    Om_pop = _horizon_cov(Pi_true, None, Su_true, H_HOR)
    w_pop, te_pop, hr_pop = _opt_hedge(Om_pop, H_HOR)
    return {"P": P, "w_pop": w_pop, "te_pop": te_pop, "hr_pop": hr_pop, "Om_pop": Om_pop}


def s3_johansen(P_mat, r_rank=2, p_lags=1, restr_const=False, shrink=0.0, long_only=False):
    dP = np.diff(P_mat, axis=0)
    T_eff = len(dP) - (p_lags - 1)
    Y0 = dP[p_lags - 1:]
    Y1 = P_mat[p_lags - 1 : -1]
    if restr_const:
        Y1_ext = np.column_stack([Y1, np.ones(T_eff)])
        if p_lags > 1:
            Z = np.column_stack([dP[p_lags - 1 - i : len(dP) - i] for i in range(1, p_lags)])
            R0 = Y0 - Z @ np.linalg.lstsq(Z, Y0, rcond=None)[0]
            R1 = Y1_ext - Z @ np.linalg.lstsq(Z, Y1_ext, rcond=None)[0]
        else:
            Z = None; R0 = Y0; R1 = Y1_ext
        S00 = (R0.T @ R0) / T_eff; S11 = (R1.T @ R1) / T_eff; S01 = (R0.T @ R1) / T_eff
        ev, ec = linalg.eig(linalg.solve(S11, S01.T @ linalg.solve(S00, S01)))
        ev = np.real(ev); ec = np.real(ec)
        idx = np.argsort(ev)[::-1]
        bh = ec[:, idx[:r_rank]]
        for j in range(r_rank):
            bh[:, j] /= np.sqrt(float(bh[:, j] @ S11 @ bh[:, j]))
        Pi_ext = (S01 @ bh) @ bh.T
        Pi_h = Pi_ext[:, :5]
        Y_adj = Y0 - Y1_ext @ Pi_ext.T
        if Z is not None:
            BZ = np.linalg.lstsq(Z, Y_adj, rcond=None)[0]
            U_h = Y_adj - Z @ BZ
            G1 = BZ[:5].T
            G2 = BZ[5:10].T if p_lags >= 3 else None
        else:
            U_h = Y_adj; G1 = None; G2 = None
        Su = (U_h.T @ U_h) / (T_eff - r_rank - 5 * (p_lags - 1))
        tr = me = None
    else:
        Z = np.column_stack([np.ones(T_eff)] + [dP[p_lags - 1 - i : len(dP) - i] for i in range(1, p_lags)])
        R0 = Y0 - Z @ np.linalg.lstsq(Z, Y0, rcond=None)[0]
        R1 = Y1 - Z @ np.linalg.lstsq(Z, Y1, rcond=None)[0]
        S00 = (R0.T @ R0) / T_eff; S11 = (R1.T @ R1) / T_eff; S01 = (R0.T @ R1) / T_eff
        ev, ec = linalg.eig(linalg.solve(S11, S01.T @ linalg.solve(S00, S01)))
        ev = np.real(ev); ec = np.real(ec)
        idx = np.argsort(ev)[::-1]
        ev = np.clip(ev[idx], 1e-12, 1.0 - 1e-12); ec = ec[:, idx]
        tr = [-T_eff * float(np.sum(np.log(1.0 - ev[r:]))) for r in range(5)]
        me = [-T_eff * float(np.log(1.0 - ev[r])) for r in range(5)]
        bh = ec[:, :r_rank]
        for j in range(r_rank):
            bh[:, j] /= np.sqrt(float(bh[:, j] @ S11 @ bh[:, j]))
        Pi_h = (S01 @ bh) @ bh.T
        Y_adj = Y0 - Y1 @ Pi_h.T
        BZ = np.linalg.lstsq(Z, Y_adj, rcond=None)[0]
        U_h = Y_adj - Z @ BZ
        Su = (U_h.T @ U_h) / (T_eff - Z.shape[1] - r_rank)
        G1 = BZ[1:6].T if p_lags >= 2 else None
        G2 = BZ[6:11].T if p_lags >= 3 else None
    if shrink > 0.0:
        Su = (1.0 - shrink) * Su + shrink * np.diag(np.diag(Su))
    Om = _horizon_cov(Pi_h, G1, Su, H_HOR, G2=G2)
    w, te, hr = _opt_hedge(Om, H_HOR, long_only=long_only)
    return (te, hr), w, tr, me, Pi_h, Su


def s3_dols_ecm(P_mat, q=2):
    dP = np.diff(P_mat, axis=0)
    T_l = len(dP)
    idx = np.arange(q, T_l - q)
    X_reg = P_mat[idx, :3]
    leads_lags = [dP[idx + k, :3] for k in range(-q, q + 1)]
    X = np.column_stack([np.ones(len(idx)), X_reg] + leads_lags)
    b3 = np.linalg.lstsq(X, P_mat[idx, 3], rcond=None)[0][1:4]
    b4 = np.linalg.lstsq(X, P_mat[idx, 4], rcond=None)[0][1:4]
    beta_dols = np.array([[b3[0], b4[0]], [b3[1], b4[1]], [b3[2], b4[2]], [-1.0, 0.0], [0.0, -1.0]])
    Z_ec = P_mat[:-1] @ beta_dols
    X_ecm = np.column_stack([np.ones(T_l), Z_ec])
    B_ecm = np.linalg.lstsq(X_ecm, dP, rcond=None)[0]
    alpha_h = B_ecm[1:].T
    Su = ((dP - X_ecm @ B_ecm).T @ (dP - X_ecm @ B_ecm)) / (T_l - 3)
    _, te, hr = _opt_hedge(_horizon_cov(alpha_h @ beta_dols.T, None, Su, H_HOR), H_HOR)
    return te, hr


def s3_fmols_ecm(P_mat, bw=4):
    dP = np.diff(P_mat, axis=0)
    T_l = len(dP)
    X_c = P_mat[1:, :3] - P_mat[1:, :3].mean(0)
    Y_c = P_mat[1:, 3:5] - P_mat[1:, 3:5].mean(0)
    B_ols = np.linalg.lstsq(X_c, Y_c, rcond=None)[0]
    u_hat = Y_c - X_c @ B_ols
    v_hat = dP[:, :3] - dP[:, :3].mean(0)
    W = np.column_stack([u_hat, v_hat])
    Gam0 = (W.T @ W) / T_l
    Om_lr = Gam0.copy(); Del_lr = Gam0.copy()
    for l in range(1, bw + 1):
        wt = 1.0 - l / (bw + 1.0)
        G_l = (W[l:].T @ W[:-l]) / T_l
        Om_lr += wt * (G_l + G_l.T)
        Del_lr += wt * G_l
    Om_uv, Om_vv = Om_lr[:2, 2:], Om_lr[2:, 2:]
    Del_vu, Del_vv = Del_lr[2:, :2], Del_lr[2:, 2:]
    Y_plus = Y_c - v_hat @ linalg.solve(Om_vv, Om_uv.T)
    Del_plus = Del_vu - Del_vv @ linalg.solve(Om_vv, Om_uv.T)
    B_fm = linalg.solve(X_c.T @ X_c, X_c.T @ Y_plus - T_l * Del_plus)
    beta_fm = np.array([[B_fm[0, 0], B_fm[0, 1]], [B_fm[1, 0], B_fm[1, 1]], [B_fm[2, 0], B_fm[2, 1]], [-1.0, 0.0], [0.0, -1.0]])
    Z_ec = P_mat[:-1] @ beta_fm
    X_ecm = np.column_stack([np.ones(T_l), Z_ec])
    B_ecm = np.linalg.lstsq(X_ecm, dP, rcond=None)[0]
    alpha_h = B_ecm[1:].T
    Su = ((dP - X_ecm @ B_ecm).T @ (dP - X_ecm @ B_ecm)) / (T_l - 3)
    _, te, hr = _opt_hedge(_horizon_cov(alpha_h @ beta_fm.T, None, Su, H_HOR), H_HOR)
    return te, hr


def s3_adf_t(series, lags=1):
    y = np.asarray(series, float)
    dy = np.diff(y)
    n = len(dy) - lags
    X = np.column_stack([np.ones(n), y[lags:-1]] + [dy[lags - l : len(dy) - l] for l in range(1, lags + 1)])
    Y = dy[lags:]
    b = np.linalg.lstsq(X, Y, rcond=None)[0]
    s2 = np.sum((Y - X @ b) ** 2) / (n - X.shape[1])
    return float(b[1] / np.sqrt(np.diag(s2 * linalg.inv(X.T @ X)))[1])


def s3_analyze(d3, full_variants=True):
    P = d3["P"]
    dP = np.diff(P, axis=0)
    T_l = len(dP)
    gold, w_gold, tr, me, Pi_gold, Su_gold = s3_johansen(P, r_rank=2, p_lags=1)
    if not full_variants:
        return {"golden": gold}

    variants = {
        "Johansen_VECM_p1_r2": gold,
        "Johansen_VECM_p2_r2": s3_johansen(P, 2, 2)[0],
        "Johansen_VECM_p3_r2": s3_johansen(P, 2, 3)[0],
        "Johansen_VECM_p1_RC": s3_johansen(P, 2, 1, restr_const=True)[0],
        "Johansen_VECM_p2_RC": s3_johansen(P, 2, 2, restr_const=True)[0],
        "LongOnly_VECM_p1": s3_johansen(P, 2, 1, long_only=True)[0],
        "Shrink05_VECM_p1": s3_johansen(P, 2, 1, shrink=0.05)[0],
        "Shrink10_VECM_p1": s3_johansen(P, 2, 1, shrink=0.10)[0],
        "DOLS_q1_ECM": s3_dols_ecm(P, q=1),
        "DOLS_q2_ECM": s3_dols_ecm(P, q=2),
        "FMOLS_bw4_ECM": s3_fmols_ecm(P, bw=4),
        "FMOLS_bw6_ECM": s3_fmols_ecm(P, bw=6),
        "Subwin_2010_2025": s3_johansen(P[:-12], 2, 1)[0],
        "Subwin_2011_2026": s3_johansen(P[12:], 2, 1)[0],
    }

    S_dP = np.cov(dP.T)
    w_1m, te_1m, hr_1m = _opt_hedge(H_HOR * S_dP, H_HOR)
    S_lw = 0.85 * S_dP + 0.15 * (np.trace(S_dP) / 5.0) * np.eye(5)
    _, te_lw1m, hr_lw1m = _opt_hedge(H_HOR * S_lw, H_HOR)
    X_v1 = np.column_stack([np.ones(T_l - 1), dP[:-1]])
    B_v1 = np.linalg.lstsq(X_v1, dP[1:], rcond=None)[0]
    Su_v1 = np.cov((dP[1:] - X_v1 @ B_v1).T)
    _, te_vd1, hr_vd1 = _opt_hedge(_horizon_cov(np.zeros((5, 5)), B_v1[1:].T, Su_v1, H_HOR), H_HOR)
    X_v2 = np.column_stack([np.ones(T_l - 2), dP[1:-1], dP[:-2]])
    B_v2 = np.linalg.lstsq(X_v2, dP[2:], rcond=None)[0]
    Su_v2 = np.cov((dP[2:] - X_v2 @ B_v2).T)
    _, te_vd2, hr_vd2 = _opt_hedge(_horizon_cov(np.zeros((5, 5)), B_v2[1:6].T, Su_v2, H_HOR, G2=B_v2[6:11].T), H_HOR)
    S_ewma = S_dP.copy()
    for t in range(T_l):
        S_ewma = 0.94 * S_ewma + 0.06 * np.outer(dP[t] - dP.mean(0), dP[t] - dP.mean(0))
    _, te_dcc, hr_dcc = _opt_hedge(H_HOR * S_ewma, H_HOR)
    Xd = np.column_stack([np.ones(T_l + 1), P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]])
    bg = np.linalg.lstsq(Xd, P[:, 4] - P[:, 0], rcond=None)[0][1:]
    w_eg = np.array([1.0 - bg.sum(), bg[0], bg[1], bg[2]])
    wt_eg = np.concatenate([w_eg, [-1.0]])
    te_eg_1m = 100.0 * np.sqrt(12.0 * float(wt_eg @ S_dP @ wt_eg))
    hr_eg = 100.0 * float(w_eg[2] + w_eg[3])
    # Overlapping 12-month return covariance MVO (naive multi-horizon shortcut without VECM)
    dP12 = P[12:] - P[:-12]
    _, te_ov12, hr_ov12 = _opt_hedge((H_HOR / 12.0) * np.cov(dP12.T), H_HOR)

    pair_adfs = [s3_adf_t(P[:, i] - P[:, j]) for i in range(5) for j in range(i + 1, 5)]
    adf_ew = s3_adf_t(P[:, :4].mean(1) - P[:, 4])
    adf_1m = s3_adf_t(P[:, :4] @ w_1m - P[:, 4])
    lb_ps = [
        float(1.0 - stats.chi2.cdf(
            T_l * (T_l + 2) * sum(np.corrcoef(dP[:-k, i], dP[k:, i])[0, 1] ** 2 / (T_l - k) for k in range(1, 7)), 6))
        for i in range(5)
    ]

    folds = np.array_split(np.arange(1, T_l), 5)
    m_rw = m_vd = m_vc = 0.0
    for va in folds:
        tr_i = np.setdiff1d(np.arange(1, T_l), va)
        m_rw += np.mean((dP[va] - dP[tr_i].mean(0)) ** 2)
        Btr_d = np.linalg.lstsq(np.column_stack([np.ones(len(tr_i)), dP[tr_i - 1]]), dP[tr_i], rcond=None)[0]
        m_vd += np.mean((dP[va] - np.column_stack([np.ones(len(va)), dP[va - 1]]) @ Btr_d) ** 2)
        Btr_c = np.linalg.lstsq(np.column_stack([np.ones(len(tr_i)), P[tr_i]]), dP[tr_i], rcond=None)[0]
        m_vc += np.mean((dP[va] - np.column_stack([np.ones(len(va)), P[va]]) @ Btr_c) ** 2)

    # Realized 36-month OOS surplus tracking error (train 2010-2019 = 120m, test 2020-2026 = 84m)
    _, w_tr_vecm, _, _, _, _ = s3_johansen(P[:121], 2, 1)
    w_tr_1m, _, _ = _opt_hedge(H_HOR * np.cov(dP[:120].T), H_HOR)
    X_vtr = np.column_stack([np.ones(119), dP[:119]])
    B_vtr = np.linalg.lstsq(X_vtr, dP[1:120], rcond=None)[0]
    w_tr_vd, _, _ = _opt_hedge(_horizon_cov(np.zeros((5, 5)), B_vtr[1:].T, np.cov((dP[1:120] - X_vtr @ B_vtr).T), H_HOR), H_HOR)

    def realized_36m_te(w_vec):
        s_ser = P[120:, :4] @ w_vec - P[120:, 4]
        diffs36 = s_ser[36:] - s_ser[:-36]
        return float(100.0 * np.sqrt(np.mean(diffs36 ** 2) / 3.0))

    oos36_vecm = realized_36m_te(w_tr_vecm)
    oos36_1m = realized_36m_te(w_tr_1m)
    oos36_vd = realized_36m_te(w_tr_vd)

    return {
        "golden": gold, "w_gold": w_gold, "variants": variants,
        "rivals": {
            "mvo_1m": (te_1m, hr_1m),
            "lw_1m": (te_lw1m, hr_lw1m),
            "var1_diff": (te_vd1, hr_vd1),
            "var2_diff": (te_vd2, hr_vd2),
            "dcc_ewma": (te_dcc, hr_dcc),
            "static_eg_1m": (te_eg_1m, hr_eg),
            "overlap_12m": (te_ov12, hr_ov12),
        },
        "diag": {
            "trace": tr, "maxeig": me,
            "min_pair_adf": float(min(pair_adfs)),
            "adf_ew": float(adf_ew), "adf_1m": float(adf_1m),
            "lb_pvals": lb_ps, "min_lb_p": float(min(lb_ps)),
            "cv1m_rw": float(np.sqrt(m_rw / 5.0) * 100.0),
            "cv1m_var1": float(np.sqrt(m_vd / 5.0) * 100.0),
            "cv1m_vecm": float(np.sqrt(m_vc / 5.0) * 100.0),
            "oos36_vecm": oos36_vecm, "oos36_1m": oos36_1m, "oos36_vd": oos36_vd,
        },
    }


# ==============================================================================
# BUILD FULL CORE SPEC & AUDIT ALL GATES
# ==============================================================================
def build_spec():
    d1, d2, d3 = gen_step1(SEED_S1), gen_step2(SEED_S2), gen_step3(SEED_S3)
    s1, s2, s3 = s1_analyze(d1), s2_analyze(d2), s3_analyze(d3)

    lam_g, sr_g = s1["golden"]
    b_cred, cc_cred = s2["golden"]
    te_5y, hr_5y = s3["golden"]

    eff_truth, _, _ = eval_sleeves(d1["lam_pop"], d2["cc_pop"], d3["te_pop"])
    slate_gold, cum_sc_gold, knap_gold, eff_gold, sc_gold = approved_slate(lam_g, cc_cred, te_5y)

    v1_list = list(s1["variants"].values())
    v2_list = list(s2["variants"].values())
    v3_list = list(s3["variants"].values())

    fam_eff = {k: [] for k in SLEEVES}
    for l1, _ in v1_list:
        ef, _, _ = eval_sleeves(l1, cc_cred, te_5y)
        for k in SLEEVES:
            fam_eff[k].append(ef[k])
    for _, c2 in v2_list:
        ef, _, _ = eval_sleeves(lam_g, c2, te_5y)
        for k in SLEEVES:
            fam_eff[k].append(ef[k])
    for t3, _ in v3_list:
        ef, _, _ = eval_sleeves(lam_g, cc_cred, t3)
        for k in SLEEVES:
            fam_eff[k].append(ef[k])

    cart_flips = 0
    cart_total = 0
    min_hurdle_gap = 1e9
    min_cap_slack = 1e9
    for (l1, _), (_, c2), (t3, _) in itertools.product(v1_list, v2_list, v3_list):
        sl, csc, kn, ef, _ = approved_slate(l1, c2, t3)
        cart_total += 1
        if sl != slate_gold or kn != slate_gold:
            cart_flips += 1
        gap = min(abs(ef[k] - H_MIN) for k in SLEEVES)
        min_hurdle_gap = min(min_hurdle_gap, gap)
        min_cap_slack = min(min_cap_slack, B_CAP - csc)

    l1_hur, sr1_hur = s1["rivals"]["ridge_cv"]
    b2_hur, c2_hur = s2["rivals"]["ols_chol_ce"]
    t3_hur, h3_hur = s3["rivals"]["mvo_1m"]

    l1_dir, sr1_dir = s1["rivals"]["univ_fm"]
    b2_dir, c2_dir = s2["rivals"]["ols_chol_ce"]
    t3_dir, h3_dir = s3["rivals"]["mvo_1m"]

    l1_rig, sr1_rig = s1["rivals"]["gx_k4"]
    b2_rig, c2_rig = s2["rivals"]["dcc_garch_chol"]
    t3_rig, h3_rig = s3["rivals"]["var1_diff"]

    eff_dir, _, _ = eval_sleeves(l1_dir, c2_dir, t3_dir)
    eff_rig, _, _ = eval_sleeves(l1_rig, c2_rig, t3_rig)

    combos = [c for n in (1, 2, 3) for c in itertools.combinations(["S1", "S2", "S3"], n)]
    lattice = {}
    for c in combos:
        l_u = l1_hur if "S1" in c else lam_g
        c_u = c2_hur if "S2" in c else cc_cred
        t_u = t3_hur if "S3" in c else te_5y
        lattice["+".join(c)] = eval_sleeves(l_u, c_u, t_u)[0]

    l1_over = s1["rivals"]["fm5_ols"][0] * 0.25
    c2_over = 1.20
    t3_over = 0.35
    over_s1 = eval_sleeves(l1_over, cc_cred, te_5y)[0]
    over_s2 = eval_sleeves(lam_g, c2_over, te_5y)[0]
    over_s3 = eval_sleeves(lam_g, cc_cred, t3_over)[0]

    l1_gen, sr1_gen = l1_over, sr_g * 2.1
    b2_gen, c2_gen = -1.25, c2_over
    t3_gen, h3_gen = t3_over, 88.0
    eff_gen = eval_sleeves(l1_gen, c2_gen, t3_gen)[0]

    def _hedge_vals(w):
        return (
            w * lam_g + (1 - w) * l1_hur,
            w * sr_g + (1 - w) * sr1_hur,
            w * b_cred + (1 - w) * b2_hur,
            w * cc_cred + (1 - w) * c2_hur,
            w * te_5y + (1 - w) * t3_hur,
            w * hr_5y + (1 - w) * h3_hur,
        )

    h_mid = _hedge_vals(0.25)
    h_lo = _hedge_vals(0.15)
    h_hi = _hedge_vals(0.45)

    l1_cut, sr1_cut = s1["rivals"]["gx_k3"]
    b2_cut, c2_cut = s2["rivals"]["student_t_reg"]
    t3_cut, h3_cut = s3["rivals"]["overlap_12m"]
    eff_cut = eval_sleeves(l1_cut, c2_cut, t3_cut)[0]
    eff_cut_lo = eval_sleeves(s1["rivals"]["gx_k4"][0], s2["rivals"]["lad_quantile"][1], s3["rivals"]["lw_1m"][0])[0]
    eff_cut_hi = eval_sleeves(s1["rivals"]["ridge_cv"][0], s2["rivals"]["dcc_garch_chol"][1], s3["rivals"]["var2_diff"][0])[0]

    ofs_s1_lam, ofs_s1_sr = s1["rivals"]["gx_k4"]
    ofs_s2_b, ofs_s2_cc = s2["rivals"]["student_t_reg"]
    ofs_s3_te, ofs_s3_hr = s3["rivals"]["overlap_12m"]

    members = {}
    for k in SLEEVES:
        members[k] = {
            "lines": [H_MIN],
            "truth": eff_truth[k],
            "golden": eff_gold[k],
            "family": fam_eff[k],
            "routes": {"direct": eff_dir[k], "rigorous": eff_rig[k]},
        }

    def _band_3pct(gval, fam_vals):
        lo = min(min(fam_vals), gval)
        hi = max(max(fam_vals), gval)
        pad = 0.25 * (hi - lo)
        return [min(lo - pad, gval - 0.03 * abs(gval)), max(hi + pad, gval + 0.03 * abs(gval))]

    f1_lam = [v[0] for v in v1_list]
    f1_sr = [v[1] for v in v1_list]
    f2_b = [v[0] for v in v2_list]
    f2_cc = [v[1] for v in v2_list]
    f3_te = [v[0] for v in v3_list]
    f3_hr = [v[1] for v in v3_list]

    figures = [
        {
            "id": "S1_lambda_g", "step": "R1", "weight": 1.0,
            "golden": lam_g, "family": f1_lam, "band": _band_3pct(lam_g, f1_lam),
            "lattice": {"+".join(c): (l1_hur if "S1" in c else lam_g) for c in combos},
            "routes": {"rigorous": l1_rig, "generous": l1_gen, "hedge": h_mid[0], "cutoff": l1_cut},
        },
        {
            "id": "S1_sr_g", "step": "R1", "weight": 1.0,
            "golden": sr_g, "family": f1_sr, "band": _band_3pct(sr_g, f1_sr),
            "lattice": {"+".join(c): (sr1_hur if "S1" in c else sr_g) for c in combos},
            "routes": {"rigorous": sr1_rig, "generous": sr1_gen, "hedge": h_mid[1], "cutoff": sr1_cut},
        },
        {
            "id": "S2_beta_cred", "step": "R2", "weight": 1.0,
            "golden": b_cred, "family": f2_b, "band": _band_3pct(b_cred, f2_b),
            "lattice": {"+".join(c): (b2_hur if "S2" in c else b_cred) for c in combos},
            "routes": {"rigorous": b2_rig, "generous": b2_gen, "hedge": h_mid[2], "cutoff": b2_cut},
        },
        {
            "id": "S2_cc_cred", "step": "R2", "weight": 1.0,
            "golden": cc_cred, "family": f2_cc, "band": _band_3pct(cc_cred, f2_cc),
            "lattice": {"+".join(c): (c2_hur if "S2" in c else cc_cred) for c in combos},
            "routes": {"rigorous": c2_rig, "generous": c2_gen, "hedge": h_mid[3], "cutoff": c2_cut},
        },
        {
            "id": "S3_te_opt_5y", "step": "R3", "weight": 1.0,
            "golden": te_5y, "family": f3_te, "band": _band_3pct(te_5y, f3_te),
            "lattice": {"+".join(c): (t3_hur if "S3" in c else te_5y) for c in combos},
            "routes": {"rigorous": t3_rig, "generous": t3_gen, "hedge": h_mid[4], "cutoff": t3_cut},
        },
        {
            "id": "S3_h_real_5y", "step": "R3", "weight": 1.0,
            "golden": hr_5y, "family": f3_hr, "band": _band_3pct(hr_5y, f3_hr),
            "lattice": {"+".join(c): (h3_hur if "S3" in c else hr_5y) for c in combos},
            "routes": {"rigorous": h3_rig, "generous": h3_gen, "hedge": h_mid[5], "cutoff": h3_cut},
        },
    ]

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "Macro_Funding_Premia",
            "said_out_loud": "Portfolio returns contain two unlisted moderate-variance high-Sharpe latent factors beyond the four published equity benchmarks while the candidate macro-funding factor carries heavy measurement noise, requiring full-spectrum three-pass latent-factor pricing rather than Fama-MacBeth or regularized mimicking portfolios",
            "steps_left": 4,
            "precedents": ["L03", "N02"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": eval_sleeves(ofs_s1_lam, cc_cred, te_5y)[0],
                "figures": {"S1_lambda_g": ofs_s1_lam, "S1_sr_g": ofs_s1_sr},
            },
        },
        "S2": {
            "axis": "against",
            "opens": "Sterling_Corporate_Carry",
            "said_out_loud": "Daily sterling corporate credit-funding spreads and multi-asset balance-sheet returns react simultaneously within the trading day through drawdown-widening feedback with zero regime labels or external instruments, requiring simultaneous non-Gaussian or structural-GARCH unmixing rather than reduced-form regressions or Cholesky decompositions",
            "steps_left": 4,
            "precedents": ["L07", "N04"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": eval_sleeves(lam_g, ofs_s2_cc, te_5y)[0],
                "figures": {"S2_beta_cred": ofs_s2_b, "S2_cc_cred": ofs_s2_cc},
            },
        },
        "S3": {
            "axis": "when",
            "opens": "Real_Asset_Overlay",
            "said_out_loud": "Long-duration UK pension liabilities and the four investable asset sleeves share multivariate rank-2 cointegration that is invisible in pairwise spreads, monthly return autocorrelations, and 1-month cross-validation, requiring 60-month moving-average covariance propagation from a multivariate VECM",
            "steps_left": 4,
            "precedents": ["L11", "N06"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": eval_sleeves(lam_g, cc_cred, ofs_s3_te)[0],
                "figures": {"S3_te_opt_5y": ofs_s3_te, "S3_h_real_5y": ofs_s3_hr},
            },
        },
    }

    fal_gold = max(s1["diag"]["res_e6_over_mp"] - 1.0, 0.0) + 10.0 * abs(s2["diag"]["corr_sq_gold"]) + 0.5 * s3["diag"]["oos36_vecm"]
    fal_hur = max(s1["diag"]["res_e5_over_mp"] - 1.0, 0.0) + 10.0 * abs(s2["diag"]["corr_sq_ols"]) + 0.5 * s3["diag"]["oos36_1m"]
    fal_rig = max(s1["diag"]["e5_over_mp"] - 1.0, 0.0) + 10.0 * abs(s2["diag"]["corr_sq_dcc"]) + 0.5 * s3["diag"]["oos36_vd"]

    spec = {
        "task": "task1",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "R1": {"title": "Cross-sectional macro-funding risk premium and replicating Sharpe ratio", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Simultaneous daily credit-shock sensitivity and 10-day 99% equilibrium capital ratio", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "5-year cointegrated liability tracking-error volatility and real-asset hedge weight", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": "Orthogonal 3-stream observable structural closure: (S1) residual spectrum vs Marchenko-Pastur edge, (S2) squared-shock independence |Corr(e1^2,e2^2)|, (S3) realized 36-month out-of-sample liability tracking error",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {"direct": fal_hur, "rigorous": fal_rig},
        },
        "run_routes": {
            "generous": eff_gen,
            "calibrated": {"none": "No shipped archive observes true latent factor premia, structural credit-feedback parameters, or 2027-2031 realized balance-sheet efficiency ratios."},
            "hedge": eval_sleeves(h_mid[0], h_mid[3], h_mid[4])[0],
            "hedge:w15": eval_sleeves(h_lo[0], h_lo[3], h_lo[4])[0],
            "hedge:w45": eval_sleeves(h_hi[0], h_hi[3], h_hi[4])[0],
            "cutoff": eff_cut,
            "cutoff:lo": eff_cut_lo,
            "cutoff:hi": eff_cut_hi,
        },
    }

    aux = {
        "d1": d1, "d2": d2, "d3": d3, "s1": s1, "s2": s2, "s3": s3,
        "slate_gold": slate_gold, "cum_sc_gold": cum_sc_gold, "knap_gold": knap_gold,
        "eff_gold": eff_gold, "sc_gold": sc_gold,
        "cart_flips": cart_flips, "cart_total": cart_total,
        "min_hurdle_gap": min_hurdle_gap, "min_cap_slack": min_cap_slack,
    }
    return spec, aux


def run_extended_audits(spec, aux):
    s1, s2, s3 = aux["s1"], aux["s2"], aux["s3"]
    lam_g, sr_g = s1["golden"]
    b_cred, cc_cred = s2["golden"]
    te_5y, hr_5y = s3["golden"]
    slate_gold = aux["slate_gold"]

    print("\n" + "=" * 78)
    print("TASK 1 ARCHITECTURE 3: DIAGNOSTICS, UNIQUENESS & ANTI-CANCELLATION AUDIT")
    print("=" * 78)

    print(f"\n[Golden Constrained Slate under H_min={H_MIN:.1f}, B_cap=GBP {B_CAP:.1f}m]")
    print(f"  Approved count = {len(slate_gold)} of 5 | Slate = {list(slate_gold)}")
    print(f"  Exact Knapsack == Ranked Greedy: {aux['knap_gold'] == slate_gold} | Cum SC = GBP {aux['cum_sc_gold']:.2f}m (headroom GBP {B_CAP - aux['cum_sc_gold']:.2f}m)")
    for k, v in sorted(aux["eff_gold"].items(), key=lambda kv: -kv[1]):
        sp = max(abs(x - v) for x in spec["members"][k]["family"])
        margin = abs(v - H_MIN)
        st = "APPROVED" if k in slate_gold else ("CAPPED_OUT" if v >= H_MIN else "REJECTED_HURDLE")
        print(f"    {k:26s}: Eff={v:6.2f} (spread={sp:4.2f}, gap_to_58={margin:5.2f}, ratio={margin/max(sp,1e-9):4.1f}x) | SC=GBP {aux['sc_gold'][k]:5.2f}m | {st}")

    print(f"\n[Full Cartesian Structural Variant Stability]")
    print(f"  14 x 15 x 14 = {aux['cart_total']} cross-product combinations: {aux['cart_flips']}/{aux['cart_total']} flips!")
    print(f"  Worst corner hurdle gap = {aux['min_hurdle_gap']:.2f} bps/% | Worst corner cap slack = GBP {aux['min_cap_slack']:.2f}m")
    assert aux["cart_flips"] == 0, "Cartesian variant flip detected!"

    print(f"\n[Step 1: Giglio-Xiu Three-Pass (N={N1}, T={T1}, K={K1}, Bai-Ng K={s1['k_bn']})]")
    print(f"  Golden: lam_g = {lam_g:.2f} bps/yr, SR_g = {sr_g:.4f} (14-var lam [{min(v[0] for v in s1['variants'].values()):.1f}, {max(v[0] for v in s1['variants'].values()):.1f}], SR [{min(v[1] for v in s1['variants'].values()):.3f}, {max(v[1] for v in s1['variants'].values()):.3f}])")
    print(f"  Spectrum: PC1..4 var share = {100*s1['diag']['var_share_pc4']:.1f}%, e5/MP = {s1['diag']['e5_over_mp']:.2f}x, e6/MP = {s1['diag']['e6_over_mp']:.2f}x, e7/MP = {s1['diag']['e7_over_mp']:.2f}x")
    print(f"  CV Inversion: RidgeCV 5-fold MSE = {s1['diag']['mse_ridge']:.3f} < PCR-6 MSE = {s1['diag']['mse_pcr6']:.3f} < PLS-CV MSE = {s1['diag']['mse_pls']:.3f}")
    print(f"  5-Factor Carhart+g FM: CS R^2 = {s1['diag']['r2_cs_fm5']:.3f}, residual e_max/MP = {s1['diag']['res_e5_over_mp']:.2f}x vs K=6 {s1['diag']['res_e6_over_mp']:.2f}x")
    for rk, rv in s1["rivals"].items():
        print(f"    Rival {rk:12s}: lam = {rv[0]:8.1f} bps/yr, SR = {rv[1]:6.3f}")

    print(f"\n[Step 2: Label-Free Non-Gaussian Cumulant SVAR (T={T2}, ZERO regime labels, ZERO IV)]")
    print(f"  Golden: beta_cred = {b_cred:.4f}, CC_cred = {cc_cred:.4f}% (alpha = {s2['alpha_gold']:.4f}, sig_e1 = {s2['sig1_gold']:.4f})")
    print(f"  15-var range: beta [{min(v[0] for v in s2['variants'].values()):.3f}, {max(v[0] for v in s2['variants'].values()):.3f}], CC [{min(v[1] for v in s2['variants'].values()):.3f}%, {max(v[1] for v in s2['variants'].values()):.3f}%]")
    print(f"  Uniqueness Proof: |alpha*beta| = {abs(s2['diag']['ab_loop']):.4f} < 1 (swapped = {abs(s2['diag']['ab_swapped']):.2f} > 1 explosive!); skew(e1)={s2['diag']['skew_credit_shock']:+.2f}, skew(e2)={s2['diag']['skew_equity_shock']:+.2f}")
    print(f"  CV Inversion: OLS 5-fold CV RMSE = {s2['diag']['rmse_ols_cv']:.4f} < Structural = {s2['diag']['rmse_struct_cv']:.4f} | Lagged 2SLS F = {s2['diag']['F_lag_iv']:.2f}")
    print(f"  Refutation: Corr(e1^2,e2^2): Golden = {s2['diag']['corr_sq_gold']:+.4f} vs OLS/Chol = {s2['diag']['corr_sq_ols']:+.4f} vs DCC-GARCH = {s2['diag']['corr_sq_dcc']:+.4f} | dLL Skew-t vs Gauss = +{s2['diag']['dLL_skewt_vs_gauss']:.1f}")
    for rk, rv in s2["rivals"].items():
        print(f"    Rival {rk:15s}: beta = {rv[0]:7.3f}, CC = {rv[1]:7.3f}%")

    print(f"\n[Step 3: Multivariate Cointegrated VECM (r=2, T={T3}, H={H_HOR} months)]")
    print(f"  Golden: TE_opt_5y = {te_5y:.4f}%/yr, h_real_5y = {hr_5y:.2f}%, w* = {np.round(s3['w_gold'], 4)} (strictly interior > 0: {bool(np.all(s3['w_gold'] > 0.10))})")
    print(f"  14-var range: TE [{min(v[0] for v in s3['variants'].values()):.3f}%, {max(v[0] for v in s3['variants'].values()):.3f}%], h_real [{min(v[1] for v in s3['variants'].values()):.2f}%, {max(v[1] for v in s3['variants'].values()):.2f}%]")
    print(f"  Johansen Trace = {np.round(s3['diag']['trace'], 1)} | MaxEig = {np.round(s3['diag']['maxeig'], 1)}")
    print(f"  Masking: minPairADF = {s3['diag']['min_pair_adf']:.2f}, EW-L ADF = {s3['diag']['adf_ew']:.2f}, 1M-L ADF = {s3['diag']['adf_1m']:.2f}, minLB(6) p = {s3['diag']['min_lb_p']:.3f}")
    print(f"  1M CV Inversion: RW = {s3['diag']['cv1m_rw']:.4f}% < VAR(1)-diff = {s3['diag']['cv1m_var1']:.4f}% < Levels-ECM = {s3['diag']['cv1m_vecm']:.4f}%")
    print(f"  36-Month OOS Surplus TE: VECM = {s3['diag']['oos36_vecm']:.2f}%/yr vs 1M MVO = {s3['diag']['oos36_1m']:.2f}%/yr vs VAR(1)-diff = {s3['diag']['oos36_vd']:.2f}%/yr")
    for rk, rv in s3["rivals"].items():
        print(f"    Rival {rk:14s}: TE_5y = {rv[0]:6.3f}%/yr, h_real = {rv[1]:6.2f}%")

    # Extended Cross-Shortcut Anti-Cancellation Audit across ALL single, pairwise, and triple rival combinations
    s1_cuts = {"gold": lam_g, **{k: v[0] for k, v in s1["rivals"].items()}}
    s2_cuts = {"gold": cc_cred, **{k: v[1] for k, v in s2["rivals"].items()}}
    s3_cuts = {"gold": te_5y, **{k: v[0] for k, v in s3["rivals"].items()}}
    cancels, total_non_gold = 0, 0
    cancel_list = []
    for k1, l1 in s1_cuts.items():
        for k2, c2 in s2_cuts.items():
            for k3, t3 in s3_cuts.items():
                if k1 == "gold" and k2 == "gold" and k3 == "gold":
                    continue
                total_non_gold += 1
                sl, _, _, _, _ = approved_slate(l1, c2, t3)
                if sl == slate_gold:
                    cancels += 1
                    cancel_list.append((k1, k2, k3))
    print(f"\n[Extended Cross-Shortcut Anti-Cancellation Audit on Exact Capped Slate]")
    print(f"  Tested {total_non_gold} single/pairwise/triple shortcut combinations: {cancels}/{total_non_gold} cancellations!")
    if cancel_list:
        print("  WARNING cancellations:", cancel_list[:10])
    assert cancels == 0, f"Found {cancels} shortcut cancellations: {cancel_list[:5]}"

    # Three-Seed Stability Audit
    print(f"\n[Three-Seed Stability Audit (Exact Capped Slate)]")
    seed_triples = [(SEED_S1, SEED_S2, SEED_S3), (202712, 202703, 202805), (202713, 202708, 202809)]
    seed_flips = 0
    for sd1, sd2, sd3 in seed_triples:
        a1 = s1_analyze(gen_step1(sd1), full_variants=False)["golden"]
        a2 = s2_analyze(gen_step2(sd2), full_variants=False)["golden"]
        a3 = s3_analyze(gen_step3(sd3), full_variants=False)["golden"]
        sl, csc, kn, _, _ = approved_slate(a1[0], a2[1], a3[0])
        ok_s = (sl == slate_gold and kn == slate_gold)
        if not ok_s:
            seed_flips += 1
        print(f"  Seeds ({sd1},{sd2},{sd3}): lam={a1[0]:6.1f}, CC={a2[1]:.2f}%, TE={a3[0]:.2f}% -> count={len(sl)}, slate={list(sl)}, SC={csc:.1f}m | {'MATCH' if ok_s else 'FLIP'}")
    assert seed_flips == 0, "Seed instability detected!"
    print("=" * 78 + "\n")


if __name__ == "__main__":
    spec, aux = build_spec()
    run_extended_audits(spec, aux)
    sys.exit(corelib.run(spec))
