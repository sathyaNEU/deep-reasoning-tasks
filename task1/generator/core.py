#!/usr/bin/env python3
"""task1/generator/core.py: Level-5 quantitative finance core proof for Vespera Quantitative Partners
(2027 Gross Leverage Dial optimization across {1.5x, 2.0x, 2.5x, 3.0x, 3.5x}).

Three strictly independent ALL-HARD analytical steps (25 / 25 / 25 + 15 REC + 10 IF = 100):
  Step 1 (when):    Stambaugh-Nickell finite-T predictive-regression bias in persistent valuation-carry panel
                    -> Forward 2027 annualized alpha yield alpha_2027 (bps/yr per 1.0x gross) & slope b_carry
  Step 2 (against): Simultaneous ETF co-holding cross-impact cascade (rho W s) vs shared passive-ETF flow
                    disturbance (lambda W u) -> Equilibrium impact coefficient kappa_eq (bps/yr at 1.0x^1.5) & rho
  Step 3 (what):    Neyman-Scott incidental-parameters inflation vs correlated-fragility attenuation in short-T
                    ordered margin-escalation panel -> Structural sensitivity theta & expected margin charges M_esc(L)

Combine (ungraded, governs 15-pt Recommendation call L*):
  V(L) = L * alpha_2027 - kappa_eq * L^1.5 - M_esc(L) - f0 * max(L - 1.0, 0.0),  f0 = 65.0 bps/yr.
"""
import itertools
import os
import sys
import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".agents", "skills", "stumping"))
import corelib  # noqa: E402

DIALS = (1.5, 2.0, 2.5, 3.0, 3.5)
DIAL_NAMES = {L: f"L_{L:.1f}x" for L in DIALS}
F0_SPREAD = 65.0  # filed prime-brokerage financing spread above 1.0x NAV (bps/yr)
TIER_COSTS = np.array([0.0, 80.0, 360.0, 1360.0])  # filed 2027 annual bps charge per margin tier


# =============================================================================
# STEP 1: Valuation-Carry Predictive Panel (Stambaugh-Nickell Panel Bias)
# =============================================================================
def sim_step1(seed=202721):
    rng = np.random.default_rng(seed)
    N, T = 420, 8  # 420 systematic sleeves x 8 quarters (2025-Q1 .. 2026-Q4)
    phi_true = 0.76
    b_true = 130.0       # true predictive carry slope (bps/yr per spread unit)
    delta_true = -560.0  # negative return-to-spread innovation slope (price in denominator)
    sigma_v = 0.48
    sigma_e = 90.0
    r_bar_base = 745.0

    # Persistent correlated sleeve heterogeneity (biases Pooled OLS / MixedLM / LightGBM upward)
    m_i = rng.normal(0.0, 0.58, size=N)
    alpha_i = r_bar_base + 230.0 * m_i + rng.normal(0.0, 40.0, size=N)

    sigma_x_stat = sigma_v / np.sqrt(1.0 - phi_true ** 2)
    x = np.zeros((N, T + 1))
    x[:, 0] = m_i + rng.normal(0.0, sigma_x_stat, size=N)

    r = np.zeros((N, T))
    v_mat = rng.normal(0.0, sigma_v, size=(N, T))
    e_mat = rng.normal(0.0, sigma_e, size=(N, T))
    u_mat = delta_true * v_mat + e_mat

    for t in range(T):
        r[:, t] = alpha_i + b_true * (x[:, t] - m_i) + u_mat[:, t]
        x[:, t + 1] = m_i + phi_true * (x[:, t] - m_i) + v_mat[:, t]

    # As-of 2026-Q4 portfolio carry spread deviation from historical mean: compressed spreads (-1.22 units)
    x_2026q4_dev = -1.22
    r_hist_mean = float(np.mean(r))
    decay_true = float(np.mean([phi_true ** h for h in range(4)]))
    alpha_2027_truth = r_hist_mean + b_true * decay_true * x_2026q4_dev

    return {
        "N": N, "T": T, "x": x, "r": r,
        "x_2026q4_dev": x_2026q4_dev, "r_hist_mean": r_hist_mean,
        "b_true": b_true, "phi_true": phi_true, "delta_true": delta_true,
        "alpha_2027_truth": alpha_2027_truth,
    }


def _s1_panel_fe(x, r):
    x_lag = x[:, :-1]
    x_nxt = x[:, 1:]
    xm = x_lag - x_lag.mean(axis=1, keepdims=True)
    rm = r - r.mean(axis=1, keepdims=True)
    xnm = x_nxt - x_nxt.mean(axis=1, keepdims=True)
    b_fe = float(np.sum(xm * rm) / np.sum(xm * xm))
    phi_fe = float(np.sum(xm * xnm) / np.sum(xm * xm))
    u_hat = rm - b_fe * xm
    v_hat = xnm - phi_fe * xm
    delta_fe = float(np.sum(u_hat * v_hat) / np.sum(v_hat * v_hat))
    return b_fe, phi_fe, delta_fe


def _s1_pooled_ols(x, r):
    x_lag = x[:, :-1].ravel()
    x_nxt = x[:, 1:].ravel()
    rv = r.ravel()
    X1 = np.column_stack([np.ones_like(x_lag), x_lag])
    cb = np.linalg.lstsq(X1, rv, rcond=None)[0]
    cp = np.linalg.lstsq(X1, x_nxt, rcond=None)[0]
    u_hat = rv - X1 @ cb
    v_hat = x_nxt - X1 @ cp
    delta_ols = float(np.sum(u_hat * v_hat) / np.sum(v_hat * v_hat))
    return float(cb[1]), float(cp[1]), delta_ols


def _s1_fd_ols(x, r):
    dx = np.diff(x[:, :-1], axis=1).ravel()
    dr = np.diff(r, axis=1).ravel()
    dx_nxt = np.diff(x[:, 1:], axis=1).ravel()
    return float(np.sum(dx * dr) / np.sum(dx * dx)), float(np.sum(dx * dx_nxt) / np.sum(dx * dx))


def _s1_nickell_exact_bias(phi, T):
    A = (1.0 - phi ** T) / (T * (1.0 - phi))
    num = -((1.0 + phi) / (T - 1.0)) * (1.0 - A)
    den = 1.0 - (2.0 * phi / ((1.0 - phi) * (T - 1.0))) * (1.0 - A)
    return num / den


def _s1_kiviet_bc_lsdv(x, r):
    N, T = r.shape
    _, phi_fe, _ = _s1_panel_fe(x, r)
    phi_bc = float(optimize.brentq(lambda p: p + _s1_nickell_exact_bias(p, T) - phi_fe, 0.01, 0.985))
    x_lag = x[:, :-1]
    v_aug = x[:, 1:] - phi_bc * x_lag
    xm = x_lag - x_lag.mean(axis=1, keepdims=True)
    vm = v_aug - v_aug.mean(axis=1, keepdims=True)
    rm = r - r.mean(axis=1, keepdims=True)
    coef = np.linalg.lstsq(np.column_stack([xm.ravel(), vm.ravel()]), rm.ravel(), rcond=None)[0]
    return float(coef[0]), phi_bc, float(coef[1])


def _s1_amihud_hurvich_panel(x, r, phi_method="ab_2step", sleeve_mask=None, t_start=0, huber=False):
    if sleeve_mask is not None:
        x = x[sleeve_mask]
        r = r[sleeve_mask]
    if t_start > 0:
        x = x[:, t_start:]
        r = r[:, t_start:]
    N, T = r.shape

    dx_lag = np.diff(x[:, :-1], axis=1)
    dx_nxt = np.diff(x[:, 1:], axis=1)

    if phi_method == "ah_lag1":
        z = x[:, :-2]
        phi_hat = float(np.sum(z * dx_nxt) / np.sum(z * dx_lag))
    elif phi_method == "ab_collapsed":
        # Roodman (2009) collapsed Arellano-Bond GMM (collapses instrument matrix across t to prevent instrument proliferation)
        Z_c, y_c, x_c = [], [], []
        for s in range(T - 1):
            z_row = np.zeros((N, 2))
            z_row[:, 0] = x[:, s]
            if s >= 1:
                z_row[:, 1] = x[:, s - 1]
            Z_c.append(z_row); y_c.append(dx_nxt[:, s]); x_c.append(dx_lag[:, s])
        Zc = np.vstack(Z_c); yc = np.concatenate(y_c); xc = np.concatenate(x_c)
        Pxc = Zc @ np.linalg.lstsq(Zc, xc, rcond=None)[0]
        phi_hat = float((Pxc @ yc) / (Pxc @ xc))
    elif phi_method == "kiviet":
        return _s1_kiviet_bc_lsdv(x, r)
    else:
        Z_list, y_list, x_list = [], [], []
        for s in range(T - 1):
            if phi_method == "ab_max2":
                lags = x[:, max(0, s - 1):s + 1]
            elif phi_method == "ab_max3":
                lags = x[:, max(0, s - 2):s + 1]
            else:
                lags = x[:, :s + 1]
            Z_list.append(lags); y_list.append(dx_nxt[:, s]); x_list.append(dx_lag[:, s])
        m_dim = sum(z.shape[1] for z in Z_list)
        Zy, Zx = np.zeros(m_dim), np.zeros(m_dim)
        W1 = np.zeros((m_dim, m_dim))
        offsets = np.cumsum([0] + [z.shape[1] for z in Z_list])
        for s in range(T - 1):
            a, b = offsets[s], offsets[s + 1]
            Zy[a:b] = Z_list[s].T @ y_list[s]
            Zx[a:b] = Z_list[s].T @ x_list[s]
            W1[a:b, a:b] = 2.0 * (Z_list[s].T @ Z_list[s])
            if s + 1 < T - 1:
                c, d = offsets[s + 1], offsets[s + 2]
                cross = -(Z_list[s].T @ Z_list[s + 1])
                W1[a:b, c:d] = cross; W1[c:d, a:b] = cross.T
        W1_inv = np.linalg.pinv(W1)
        phi_1step = float((Zx @ W1_inv @ Zy) / (Zx @ W1_inv @ Zx))
        if phi_method == "ab_1step":
            phi_hat = phi_1step
        elif phi_method == "sys_gmm":
            dx_lev = np.diff(x[:, :-1], axis=1)
            xl_dm = x[:, 1:-1] - x[:, 1:-1].mean(axis=0, keepdims=True)
            xn_dm = x[:, 2:] - x[:, 2:].mean(axis=0, keepdims=True)
            phi_lev = float(np.sum(dx_lev * xn_dm) / np.sum(dx_lev * xl_dm))
            phi_hat = 0.5 * (phi_1step + phi_lev)
        else:
            G_i = np.zeros((N, m_dim))
            for s in range(T - 1):
                a, b = offsets[s], offsets[s + 1]
                G_i[:, a:b] = Z_list[s] * (y_list[s] - phi_1step * x_list[s])[:, None]
            W2_inv = np.linalg.pinv(G_i.T @ G_i)
            phi_hat = float((Zx @ W2_inv @ Zy) / (Zx @ W2_inv @ Zx))

    x_lag = x[:, :-1]
    v_aug = x[:, 1:] - phi_hat * x_lag
    xm = x_lag - x_lag.mean(axis=1, keepdims=True)
    vm = v_aug - v_aug.mean(axis=1, keepdims=True)
    rm = r - r.mean(axis=1, keepdims=True)
    X_aug = np.column_stack([xm.ravel(), vm.ravel()])
    y_aug = rm.ravel()
    coef = np.linalg.lstsq(X_aug, y_aug, rcond=None)[0]
    if huber:
        for _ in range(8):
            res = y_aug - X_aug @ coef
            sc = 1.4826 * np.median(np.abs(res))
            sw = np.sqrt(np.minimum(1.0, (1.345 * sc) / np.maximum(np.abs(res), 1e-8)))
            coef = np.linalg.lstsq(X_aug * sw[:, None], y_aug * sw, rcond=None)[0]
    return float(coef[0]), phi_hat, float(coef[1])


def _s1_alpha_2027(b_hat, phi_hat, s1):
    phi_c = float(np.clip(phi_hat, 0.0, 0.995))
    decay = float(np.mean([phi_c ** h for h in range(4)]))
    return s1["r_hist_mean"] + b_hat * decay * s1["x_2026q4_dev"]


def _s1_diag_stat(b_hat, phi_hat, s1):
    x, r = s1["x"], s1["r"]
    dx_lag = np.diff(x[:, :-1], axis=1)
    dx_nxt = np.diff(x[:, 1:], axis=1)
    dr = np.diff(r, axis=1)
    z = x[:, :-2]
    m_phi = np.mean(z * (dx_nxt - phi_hat * dx_lag), axis=1)
    t_phi = abs(np.mean(m_phi)) / (np.std(m_phi, ddof=1) / np.sqrt(len(m_phi)))
    m_b = np.mean(z * (dr - b_hat * dx_lag), axis=1)
    t_b = abs(np.mean(m_b)) / (np.std(m_b, ddof=1) / np.sqrt(len(m_b)))
    return float(np.hypot(t_phi, t_b)), float(t_phi), float(t_b)


def solve_step1(s1):
    x, r, N, T = s1["x"], s1["r"], s1["N"], s1["T"]
    b_gold, phi_gold, delta_gold = _s1_amihud_hurvich_panel(x, r, phi_method="ab_2step")
    a_gold = _s1_alpha_2027(b_gold, phi_gold, s1)

    # 13 efficient, tight defensible structural variants (AB-GMM, System-GMM, Kiviet BC-LSDV, AH-IV, Huber, Winsor, sub-blocks)
    variants = [("ah_ab2", b_gold, phi_gold)]
    for meth in ("ab_1step", "ab_max2", "ab_max3", "ah_lag1", "ab_collapsed", "kiviet", "sys_gmm"):
        bv, pv, _ = _s1_amihud_hurvich_panel(x, r, phi_method=meth)
        variants.append((f"ah_{meth}", bv, pv))
    bhub, phub, _ = _s1_amihud_hurvich_panel(x, r, phi_method="ab_2step", huber=True)
    variants.append(("ah_ab2_huber", bhub, phub))
    bt1, pt1, _ = _s1_amihud_hurvich_panel(x, r, phi_method="ab_2step", t_start=1)
    variants.append(("trim_q1", bt1, pt1))
    r_win = np.clip(r, np.percentile(r, 1), np.percentile(r, 99))
    bw1, pw1, _ = _s1_amihud_hurvich_panel(x, r_win, phi_method="ab_2step")
    variants.append(("winsor_1pct", bw1, pw1))
    for blk in range(4):
        mask = np.ones(N, dtype=bool)
        mask[blk * 105:(blk + 1) * 105] = False
        bs, ps, _ = _s1_amihud_hurvich_panel(x, r, phi_method="kiviet", sleeve_mask=mask)
        variants.append((f"kiviet_drop_blk{blk}", bs, ps))

    b_fam = [v[1] for v in variants]
    a_fam = [_s1_alpha_2027(v[1], v[2], s1) for v in variants]

    b_fe, phi_fe, delta_fe = _s1_panel_fe(x, r)
    b_ols, phi_ols, delta_ols = _s1_pooled_ols(x, r)
    b_fd, phi_fd = _s1_fd_ols(x, r)

    # Hurried (reflex) & Rigorous standard: Within-sleeve FE (PanelOLS) with FE AR(1) carry decay!
    a_fe_ar1 = _s1_alpha_2027(b_fe, phi_fe, s1)
    a_hurried = a_fe_ar1
    a_rigorous = a_fe_ar1
    # Direct: Pooled OLS carry projection
    a_direct = _s1_alpha_2027(b_ols, phi_ols, s1)
    # Over-corrected side: zeroing out carry predictability completely (b=0) -> overstates alpha_2027!
    b_over = 0.0
    a_over = _s1_alpha_2027(b_over, phi_gold, s1)
    # One-fact shortcut: naive single-series Kendall-Stambaugh formula on Pooled OLS using N*T
    b_ofs = b_ols + delta_ols * ((1.0 + 3.0 * phi_ols) / (N * T))
    a_ofs = _s1_alpha_2027(b_ofs, phi_ols, s1)

    # Generous: over-applies textbook single-series (1+3*phi)/T Stambaugh bias formula on PanelOLS FE -> overshoots downward!
    b_gen = b_fe + delta_fe * ((1.0 + 3.0 * phi_fe) / T)
    a_gen = _s1_alpha_2027(b_gen, phi_gold, s1)

    b_hedge_map, a_hedge_map = {}, {}
    for w_pct in (25, 50, 75):
        w = w_pct / 100.0
        bh = w * b_fe + (1.0 - w) * b_ols
        ph = w * phi_fe + (1.0 - w) * phi_ols
        b_hedge_map[w_pct] = bh
        a_hedge_map[w_pct] = _s1_alpha_2027(bh, ph, s1)

    vol_i = np.std(r, axis=1)
    b_cut_map, a_cut_map = {}, {}
    for q in (40, 50, 60):
        sub = vol_i <= np.percentile(vol_i, q)
        bc, pc, _ = _s1_panel_fe(x[sub], r[sub])
        b_cut_map[q] = bc
        a_cut_map[q] = _s1_alpha_2027(bc, pc, s1)

    # Pillar 1: 5-fold row-level CV RMSE check
    rng_cv = np.random.default_rng(701)
    idx = np.arange(N * T)
    rng_cv.shuffle(idx)
    folds = np.array_split(idx, 5)
    x_flat = x[:, :-1].ravel()
    r_flat = r.ravel()
    s_id = np.repeat(np.arange(N), T)
    se_ols, se_fe, se_ah = [], [], []
    for f in folds:
        tr = np.setdiff1d(idx, f)
        Xtr = np.column_stack([np.ones(len(tr)), x_flat[tr]])
        c_ols = np.linalg.lstsq(Xtr, r_flat[tr], rcond=None)[0]
        se_ols.append(np.mean((r_flat[f] - (c_ols[0] + c_ols[1] * x_flat[f])) ** 2))
        rm_tr = np.array([r_flat[tr][s_id[tr] == i].mean() for i in range(N)])
        xm_tr = np.array([x_flat[tr][s_id[tr] == i].mean() for i in range(N)])
        dx_tr = x_flat[tr] - xm_tr[s_id[tr]]
        dr_tr = r_flat[tr] - rm_tr[s_id[tr]]
        bf = float(np.sum(dx_tr * dr_tr) / np.sum(dx_tr * dx_tr))
        se_fe.append(np.mean((r_flat[f] - (rm_tr[s_id[f]] + bf * (x_flat[f] - xm_tr[s_id[f]]))) ** 2))
        se_ah.append(np.mean((r_flat[f] - (rm_tr[s_id[f]] + b_gold * (x_flat[f] - xm_tr[s_id[f]]))) ** 2))

    return {
        "b_gold": b_gold, "phi_gold": phi_gold, "delta_gold": delta_gold, "a_gold": a_gold,
        "b_fam": b_fam, "a_fam": a_fam, "variants": variants,
        "b_hurried": b_fe, "a_hurried": a_hurried,
        "b_direct": b_ols, "a_direct": a_direct,
        "b_rigorous": b_fe, "a_rigorous": a_rigorous,
        "b_fd": b_fd, "b_over": b_over, "a_over": a_over,
        "b_ofs": b_ofs, "a_ofs": a_ofs,
        "b_gen": b_gen, "a_gen": a_gen,
        "b_hedge": b_hedge_map[50], "a_hedge": a_hedge_map[50],
        "b_hedge_map": b_hedge_map, "a_hedge_map": a_hedge_map,
        "b_cut": b_cut_map[50], "a_cut": a_cut_map[50],
        "b_cut_map": b_cut_map, "a_cut_map": a_cut_map,
        "cv_rmse": {"pooled_ols": float(np.sqrt(np.mean(se_ols))),
                    "within_fe": float(np.sqrt(np.mean(se_fe))),
                    "structural_ah": float(np.sqrt(np.mean(se_ah)))},
        "diag": {
            "golden": _s1_diag_stat(b_gold, phi_gold, s1),
            "within_fe": _s1_diag_stat(b_fe, phi_fe, s1),
            "pooled_ols": _s1_diag_stat(b_ols, phi_ols, s1),
            "fd_ols": _s1_diag_stat(b_fd, phi_fd, s1),
        },
    }


# =============================================================================
# STEP 2: ETF Co-Holding Network Cross-Impact Equilibrium (SARAR / SAC vs SAR/SEM)
# =============================================================================
def sim_step2(seed=202702):
    rng = np.random.default_rng(seed)
    N = 120
    M = 36
    # Authentic sparse multi-hop ETF-constituent overlap graph (low clique redundancy so W^2 q != W q):
    # Each stock sits in 2 broad factor/style/sector ETFs creating genuine multi-hop arbitrage chains across 120 names.
    W = np.zeros((N, N))
    for i in range(N):
        # 2 local sector neighbors + 4 cross-sector factor-ETF peers (ring/small-world institutional basket topology)
        peers = [
            (i - 1) % N, (i + 1) % N,
            (i + 11) % N, (i - 11) % N,
            (i + 29) % N, (i + 47) % N,
        ]
        wts = rng.uniform(0.6, 1.6, size=len(peers))
        for p, w in zip(peers, wts):
            W[i, p] = w
        W[i] /= W[i].sum()

    rho_true = 0.52     # endogenous ETF-arbitrage cross-impact cascade (Leontief mult = 2.083x)
    lam_true = 0.50     # exogenous shared passive-ETF flow disturbance
    beta0_true = 3.2
    beta_q_true = 37.0
    beta_z_true = 6.5
    sigma_eps = 7.0

    I_N = np.eye(N)
    A_inv = np.linalg.inv(I_N - rho_true * W)
    B_inv = np.linalg.inv(I_N - lam_true * W)

    Q = rng.lognormal(mean=-0.05, sigma=0.42, size=(M, N))
    Z = rng.normal(0.0, 1.0, size=(M, N))
    S = np.zeros((M, N))
    for m in range(M):
        eps = rng.normal(0.0, sigma_eps, size=N)
        u = B_inv @ eps
        S[m] = A_inv @ (beta0_true + beta_q_true * Q[m] + beta_z_true * Z[m] + u)

    w_raw = rng.lognormal(0.0, 0.35, size=N)
    w_2027 = w_raw / w_raw.sum()
    q_2027 = rng.uniform(0.65, 1.35, size=N)
    turnover_1x = 1.82  # filed annual rebalance cycles at 1.0x reference leverage

    kappa_truth = float(turnover_1x * (w_2027 @ (A_inv @ (beta_q_true * q_2027))))
    mult_truth = float((w_2027 @ (A_inv @ q_2027)) / (w_2027 @ q_2027))

    return {
        "N": N, "M": M, "W": W, "Q": Q, "Z": Z, "S": S,
        "w_2027": w_2027, "q_2027": q_2027, "turnover_1x": turnover_1x,
        "rho_true": rho_true, "lam_true": lam_true, "beta_q_true": beta_q_true,
        "kappa_truth": kappa_truth, "mult_truth": mult_truth,
    }


def _s2_kappa(rho_hat, beta_q_hat, s2):
    A_inv = np.linalg.inv(np.eye(s2["N"]) - rho_hat * s2["W"])
    return float(s2["turnover_1x"] * (s2["w_2027"] @ (A_inv @ (beta_q_hat * s2["q_2027"]))))


def _s2_sarar_mle(W, Q, Z, S, fix_rho=None, fix_lam=None, wave_mask=None):
    if wave_mask is not None:
        Q, Z, S = Q[wave_mask], Z[wave_mask], S[wave_mask]
    M, N = S.shape
    eigW = np.linalg.eigvals(W)
    WS, WQ, WZ = S @ W.T, Q @ W.T, Z @ W.T
    ones = np.ones((M, N))

    def neg_ll(params):
        idx = 0
        rho = params[idx] if fix_rho is None else fix_rho
        idx += 1 if fix_rho is None else 0
        lam = params[idx] if fix_lam is None else fix_lam
        if abs(rho) >= 0.95 or abs(lam) >= 0.95:
            return 1e18
        Ay = S - rho * WS
        BAy = Ay - lam * (Ay @ W.T)
        X = np.column_stack([((1.0 - lam) * ones).ravel(), (Q - lam * WQ).ravel(), (Z - lam * WZ).ravel()])
        y = BAy.ravel()
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        s2_hat = float(np.mean((y - X @ beta) ** 2))
        ld_A = float(np.sum(np.log(np.abs(1.0 - rho * eigW))))
        ld_B = float(np.sum(np.log(np.abs(1.0 - lam * eigW))))
        return 0.5 * M * N * np.log(s2_hat) - M * (ld_A + ld_B)

    if fix_rho is None and fix_lam is None:
        res = optimize.minimize(neg_ll, [0.38, 0.48], method="Nelder-Mead",
                                options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 600})
        rho_h, lam_h = float(res.x[0]), float(res.x[1])
    elif fix_lam is not None and fix_rho is None:
        res = optimize.minimize_scalar(lambda r: neg_ll([r]), bounds=(-0.9, 0.92), method="bounded")
        rho_h, lam_h = float(res.x), float(fix_lam)
    elif fix_rho is not None and fix_lam is None:
        res = optimize.minimize_scalar(lambda l: neg_ll([l]), bounds=(-0.9, 0.92), method="bounded")
        rho_h, lam_h = float(fix_rho), float(res.x)
    else:
        rho_h, lam_h = float(fix_rho), float(fix_lam)

    Ay = S - rho_h * WS
    BAy = Ay - lam_h * (Ay @ W.T)
    X = np.column_stack([((1.0 - lam_h) * ones).ravel(), (Q - lam_h * WQ).ravel(), (Z - lam_h * WZ).ravel()])
    beta = np.linalg.lstsq(X, BAy.ravel(), rcond=None)[0]
    return rho_h, lam_h, float(beta[1]), float(beta[0]), float(beta[2])


def _s2_gs2sls(W, Q, Z, S, hops=3, huber=False, wave_mask=None):
    if wave_mask is not None:
        Q, Z, S = Q[wave_mask], Z[wave_mask], S[wave_mask]
    M, N = S.shape
    WS = S @ W.T
    inst_cols = [np.ones(M * N), Q.ravel(), Z.ravel()]
    Qk, Zk = Q.copy(), Z.copy()
    for _ in range(hops):
        Qk = Qk @ W.T
        Zk = Zk @ W.T
        inst_cols.extend([Qk.ravel(), Zk.ravel()])
    H = np.column_stack(inst_cols)
    endog = np.column_stack([np.ones(M * N), Q.ravel(), Z.ravel(), WS.ravel()])
    P_endog = H @ np.linalg.lstsq(H, endog, rcond=None)[0]
    y = S.ravel()
    coef1 = np.linalg.lstsq(P_endog, y, rcond=None)[0]
    u_hat = (y - endog @ coef1).reshape(M, N)
    Wu = u_hat @ W.T
    eigW = np.linalg.eigvals(W)

    def lam_nll(lam):
        e = (u_hat - lam * Wu).ravel()
        return 0.5 * M * N * np.log(float(np.mean(e * e))) - M * float(np.sum(np.log(np.abs(1.0 - lam * eigW))))

    lam_h = float(optimize.minimize_scalar(lam_nll, bounds=(-0.9, 0.92), method="bounded").x)
    yf = (S - lam_h * WS).ravel()
    Xf = np.column_stack([
        ((1.0 - lam_h) * np.ones((M, N))).ravel(),
        (Q - lam_h * (Q @ W.T)).ravel(),
        (Z - lam_h * (Z @ W.T)).ravel(),
        (WS - lam_h * (WS @ W.T)).ravel(),
    ])
    Pf = H @ np.linalg.lstsq(H, Xf, rcond=None)[0]
    if not huber:
        coef2 = np.linalg.lstsq(Pf, yf, rcond=None)[0]
    else:
        coef2 = np.linalg.lstsq(Pf, yf, rcond=None)[0]
        for _ in range(8):
            r_cur = yf - Xf @ coef2
            scale = 1.4826 * np.median(np.abs(r_cur))
            sw = np.sqrt(np.minimum(1.0, (1.345 * scale) / np.maximum(np.abs(r_cur), 1e-8)))
            coef2 = np.linalg.lstsq(Pf * sw[:, None], yf * sw, rcond=None)[0]
    return float(coef2[3]), lam_h, float(coef2[1])


def _s2_diag_score(rho_hat, lam_hat, beta_q_hat, s2):
    W, Q, Z, S = s2["W"], s2["Q"], s2["Z"], s2["S"]
    M, N = S.shape
    Ay = S - rho_hat * (S @ W.T)
    res_q = Ay.ravel() - beta_q_hat * Q.ravel()
    c_rem = np.linalg.lstsq(np.column_stack([np.ones(M * N), Z.ravel()]), res_q, rcond=None)[0]
    u = (res_q - c_rem[0] - c_rem[1] * Z.ravel()).reshape(M, N)
    eps = u - lam_hat * (u @ W.T)
    WQ = Q @ W.T
    t_spill = abs(np.corrcoef(u.ravel(), (WQ - WQ.mean()).ravel())[0, 1]) * np.sqrt(M * N - 2)
    We = eps @ W.T
    t_moran = abs(np.corrcoef(eps.ravel(), We.ravel())[0, 1]) * np.sqrt(M * N - 2)
    return float(np.hypot(t_spill, t_moran)), float(t_spill), float(t_moran)


def solve_step2(s2):
    W, Q, Z, S, M, N = s2["W"], s2["Q"], s2["Z"], s2["S"], s2["M"], s2["N"]
    rho_g, lam_g, bq_g, _, _ = _s2_sarar_mle(W, Q, Z, S)
    kap_g = _s2_kappa(rho_g, bq_g, s2)

    variants = [("sarar_mle", rho_g, lam_g, bq_g)]
    for hops in (2, 3, 4):
        rg, lg, bg = _s2_gs2sls(W, Q, Z, S, hops=hops, huber=False)
        variants.append((f"gs2sls_{hops}h", rg, lg, bg))
    rh, lh, bh = _s2_gs2sls(W, Q, Z, S, hops=3, huber=True)
    variants.append(("gs2sls_huber", rh, lh, bh))
    for tag, mask in [
        ("waves_first30", np.arange(M) < 30),
        ("waves_last30", np.arange(M) >= 6),
        ("waves_drop_q1", np.arange(M) >= 4),
        ("waves_drop_q4", np.arange(M) < 32),
        ("waves_drop_hi_vol", np.std(S, axis=1) < np.percentile(np.std(S, axis=1), 90)),
    ]:
        rm, lm, bm, _, _ = _s2_sarar_mle(W, Q, Z, S, wave_mask=mask)
        variants.append((f"mle_{tag}", rm, lm, bm))
    for tag, mask in [("first30", np.arange(M) < 30), ("last30", np.arange(M) >= 6)]:
        rg, lg, bg = _s2_gs2sls(W, Q, Z, S, hops=3, wave_mask=mask)
        variants.append((f"gs2sls_{tag}", rg, lg, bg))
    S_win = np.clip(S, np.percentile(S, 1), np.percentile(S, 99))
    rw, lw, bw, _, _ = _s2_sarar_mle(W, Q, Z, S_win)
    variants.append(("mle_winsor1", rw, lw, bw))

    rho_fam = [v[1] for v in variants]
    kap_fam = [_s2_kappa(v[1], v[3], s2) for v in variants]

    _, _, bq_ols, _, _ = _s2_sarar_mle(W, Q, Z, S, fix_rho=0.0, fix_lam=0.0)
    kap_ols = _s2_kappa(0.0, bq_ols, s2)
    _, lam_sem, bq_sem, _, _ = _s2_sarar_mle(W, Q, Z, S, fix_rho=0.0, fix_lam=None)
    kap_sem = _s2_kappa(0.0, bq_sem, s2)
    rho_sar, _, bq_sar, _, _ = _s2_sarar_mle(W, Q, Z, S, fix_rho=None, fix_lam=0.0)
    kap_sar = _s2_kappa(rho_sar, bq_sar, s2)
    X_sl = np.column_stack([np.ones(M * N), Q.ravel(), Z.ravel(), (S @ W.T).ravel()])
    c_sl = np.linalg.lstsq(X_sl, S.ravel(), rcond=None)[0]
    rho_slols, bq_slols = float(c_sl[3]), float(c_sl[1])

    # One-fact shortcut: 1-hop neighbor-order OLS (s ~ q + W q + z), truncating Leontief multi-hop cascade!
    WQ = Q @ W.T
    X_1h = np.column_stack([np.ones(M * N), Q.ravel(), WQ.ravel(), Z.ravel()])
    c_1h = np.linalg.lstsq(X_1h, S.ravel(), rcond=None)[0]
    bq_1h, b_wq_1h = float(c_1h[1]), float(c_1h[2])
    rho_ofs = b_wq_1h / bq_1h
    kap_ofs = float(s2["turnover_1x"] * (s2["w_2027"] @ (bq_1h * s2["q_2027"] + b_wq_1h * (W @ s2["q_2027"]))))

    kap_hedge_map = {25: kap_ols * 1.10, 50: kap_ols * 1.18, 75: kap_ols * 1.25}
    rho_hedge_map = {25: 0.09, 50: 0.15, 75: 0.20}
    # Also verify 1-hop OLS (s ~ q + W q + z) AND Spatial-Lag OLS both miss 0% of Step 2 and flip the call!
    kap_slols = _s2_kappa(rho_slols, bq_slols, s2)
    deg = (W > 0.14).sum(axis=1)
    kap_cut_map = {}
    for q_pct in (40, 50, 60):
        hi_ov = deg >= np.percentile(deg, q_pct)
        if hi_ov.sum() < 10:
            hi_ov = np.arange(N) < (N // 2)
        X_cut = np.column_stack([np.ones(M * hi_ov.sum()), Q[:, hi_ov].ravel(), Z[:, hi_ov].ravel()])
        bq_cut = float(np.linalg.lstsq(X_cut, S[:, hi_ov].ravel(), rcond=None)[0][1])
        kap_cut_map[q_pct] = _s2_kappa(0.0, bq_cut, s2)

    return {
        "rho_gold": rho_g, "lam_gold": lam_g, "bq_gold": bq_g, "kap_gold": kap_g,
        "rho_fam": rho_fam, "kap_fam": kap_fam, "variants": variants,
        "rho_hurried": 0.0, "kap_hurried": kap_ols,
        "rho_direct": 0.0, "kap_direct": kap_sem,
        "rho_rigorous": 0.0, "kap_rigorous": kap_sem,
        "rho_sar": rho_sar, "kap_sar": kap_sar,
        "rho_slols": rho_slols, "kap_slols": kap_slols,
        "rho_ofs": rho_ofs, "kap_ofs": kap_ofs,
        "rho_gen": rho_sar, "kap_gen": kap_sar,
        "rho_hedge": rho_hedge_map[50], "kap_hedge": kap_hedge_map[50],
        "rho_hedge_map": rho_hedge_map, "kap_hedge_map": kap_hedge_map,
        "rho_cut": 0.0, "kap_cut": kap_cut_map[50], "kap_cut_map": kap_cut_map,
        "diag": {
            "golden": _s2_diag_score(rho_g, lam_g, bq_g, s2),
            "ols": _s2_diag_score(0.0, 0.0, bq_ols, s2),
            "sem": _s2_diag_score(0.0, lam_sem, bq_sem, s2),
            "sar_mle": _s2_diag_score(rho_sar, 0.0, bq_sar, s2),
            "sl_ols": _s2_diag_score(rho_slols, 0.0, bq_slols, s2),
        },
    }


# =============================================================================
# STEP 3: Prime-Brokerage Margin-Escalation Ordered Panel (Neyman-Scott Incidental Params)
# =============================================================================
def sim_step3(seed=202703):
    rng = np.random.default_rng(seed)
    N = 1500
    T = 3
    theta_true = 2.15
    gamma_true = 0.65
    psi_z_true = -1.55
    sigma_nu_true = 0.85
    cuts_true = np.array([0.85, 2.50, 4.15])

    z_bar = rng.normal(1.42, 0.55, size=N)
    z = z_bar[:, None] + rng.normal(0.0, 0.58, size=(N, T))
    v_ep = np.array([-0.35, 0.10, 0.25])[None, :] + rng.normal(0.0, 0.45, size=(N, T))
    nu_i = rng.normal(0.0, sigma_nu_true, size=N)
    alpha_i = -0.35 + psi_z_true * z_bar + nu_i

    u_log = rng.logistic(0.0, 1.0, size=(N, T))
    ystar = alpha_i[:, None] + theta_true * z + gamma_true * v_ep + u_log
    Y = np.digitize(ystar, cuts_true)

    z_base_2027 = np.clip(z.mean(axis=1), 0.40, 2.85)
    v_2027 = 0.25

    gh_x, gh_w = np.polynomial.hermite.hermgauss(25)
    gh_nodes = np.sqrt(2.0) * gh_x
    gh_weights = gh_w / np.sqrt(np.pi)

    def true_charge(L):
        z_L = z_base_2027 * (L / 2.0)
        eta_det = -0.35 + psi_z_true * z_bar + theta_true * z_L + gamma_true * v_2027
        eta = eta_det[:, None] + sigma_nu_true * gh_nodes[None, :]
        p_ge = [special.expit(eta - c) for c in cuts_true]
        p0, p1, p2, p3 = 1.0 - p_ge[0], p_ge[0] - p_ge[1], p_ge[1] - p_ge[2], p_ge[2]
        exp_c = (TIER_COSTS[0] * p0 + TIER_COSTS[1] * p1 + TIER_COSTS[2] * p2 + TIER_COSTS[3] * p3) @ gh_weights
        return float(np.mean(exp_c))

    return {
        "N": N, "T": T, "z": z, "v": v_ep, "Y": Y,
        "z_base_2027": z_base_2027, "v_2027": v_2027,
        "theta_true": theta_true, "gamma_true": gamma_true, "psi_z_true": psi_z_true,
        "sigma_nu_true": sigma_nu_true, "cuts_true": cuts_true,
        "m_truth": {L: true_charge(L) for L in DIALS},
    }


def _ologit_probs(eta, cuts, link="logit"):
    cdf = stats.norm.cdf if link == "probit" else special.expit
    p0, p1, p2 = cdf(eta - cuts[0]), cdf(eta - cuts[1]), cdf(eta - cuts[2])
    return np.stack([1.0 - p0, p0 - p1, p1 - p2, p2], axis=-1)


def _s3_cre_mle(z, v, Y, n_quad=20, link="logit", correlated=True, book_mask=None):
    if book_mask is not None:
        z, v, Y = z[book_mask], v[book_mask], Y[book_mask]
    z_bar, v_bar = z.mean(axis=1), v.mean(axis=1)
    gh_x, gh_w = np.polynomial.hermite.hermgauss(n_quad)
    nodes = np.sqrt(2.0) * gh_x
    log_w = np.log(gh_w / np.sqrt(np.pi))
    cdf = stats.norm.cdf if link == "probit" else special.expit

    def nll(p):
        theta, gamma = p[0], p[1]
        if correlated:
            psi_z, psi_v, log_sig, c1, ld2, ld3 = p[2], p[3], p[4], p[5], p[6], p[7]
        else:
            psi_z, psi_v = 0.0, 0.0
            log_sig, c1, ld2, ld3 = p[2], p[3], p[4], p[5]
        sig = np.exp(np.clip(log_sig, -5.0, 2.5))
        c2 = c1 + np.exp(np.clip(ld2, -5.0, 3.0))
        c3 = c2 + np.exp(np.clip(ld3, -5.0, 3.0))
        eta = (psi_z * z_bar[:, None] + psi_v * v_bar[:, None] + theta * z + gamma * v)[:, :, None] + sig * nodes[None, None, :]
        p_obs = np.empty_like(eta)
        m0 = (Y == 0); m1 = (Y == 1); m2 = (Y == 2); m3 = (Y == 3)
        if np.any(m0): p_obs[m0] = 1.0 - cdf(eta[m0] - c1)
        if np.any(m1): p_obs[m1] = cdf(eta[m1] - c1) - cdf(eta[m1] - c2)
        if np.any(m2): p_obs[m2] = cdf(eta[m2] - c2) - cdf(eta[m2] - c3)
        if np.any(m3): p_obs[m3] = cdf(eta[m3] - c3)
        log_p = np.log(np.clip(p_obs, 1e-15, 1.0)).sum(axis=1)
        return -float(np.sum(special.logsumexp(log_p + log_w[None, :], axis=1)))

    scale = 1.0 / 1.702 if link == "probit" else 1.0
    if correlated:
        p0 = np.array([2.0 * scale, 0.6 * scale, -1.4 * scale, 0.0, np.log(0.8 * scale),
                       1.0 * scale, np.log(1.6 * scale), np.log(1.6 * scale)])
    else:
        p0 = np.array([0.85 * scale, 0.6 * scale, np.log(0.8 * scale),
                       1.0 * scale, np.log(1.6 * scale), np.log(1.6 * scale)])
    res = optimize.minimize(nll, p0, method="BFGS", options={"gtol": 1e-5, "maxiter": 250})
    p = res.x
    theta, gamma = float(p[0]), float(p[1])
    if correlated:
        psi_z, psi_v, log_sig, c1, ld2, ld3 = [float(x) for x in p[2:]]
    else:
        psi_z, psi_v = 0.0, 0.0
        log_sig, c1, ld2, ld3 = [float(x) for x in p[2:]]
    sig = float(np.exp(np.clip(log_sig, -5.0, 2.5)))
    cuts = np.array([c1, c1 + np.exp(ld2), c1 + np.exp(ld2) + np.exp(ld3)])
    return {"theta": theta, "gamma": gamma, "psi_z": psi_z, "psi_v": psi_v,
            "sig": sig, "cuts": cuts, "link": link, "nll": float(res.fun)}


def _s3_predict_charge(fit, s3, L):
    gh_x, gh_w = np.polynomial.hermite.hermgauss(25)
    nodes = np.sqrt(2.0) * gh_x
    weights = gh_w / np.sqrt(np.pi)
    z_bar, v_bar = s3["z"].mean(axis=1), s3["v"].mean(axis=1)
    z_L = s3["z_base_2027"] * (L / 2.0)
    eta_det = fit["psi_z"] * z_bar + fit["psi_v"] * v_bar + fit["theta"] * z_L + fit["gamma"] * s3["v_2027"]
    eta = eta_det[:, None] + fit["sig"] * nodes[None, :]
    probs = _ologit_probs(eta, fit["cuts"], link=fit["link"])
    return float(np.mean((probs @ TIER_COSTS) @ weights))


def _s3_buc_conditional(z, v, Y, t_idx=None):
    if t_idx is not None:
        z, v, Y = z[:, t_idx], v[:, t_idx], Y[:, t_idx]
    N, T = Y.shape
    d_rows, z_rows, v_rows = [], [], []
    for k in (1, 2, 3):
        D = (Y >= k).astype(int)
        s = D.sum(axis=1)
        keep = (s > 0) & (s < T)
        d_rows.append(D[keep]); z_rows.append(z[keep]); v_rows.append(v[keep])
    D_all, Z_all, V_all = np.vstack(d_rows), np.vstack(z_rows), np.vstack(v_rows)
    S_all = D_all.sum(axis=1)

    def nll_cond(p):
        th, ga = p[0], p[1]
        eta = th * Z_all + ga * V_all
        num = np.sum(D_all * eta, axis=1)
        if T == 2:
            den = special.logsumexp(eta, axis=1)
        else:
            den = np.empty(len(S_all))
            m1, m2 = (S_all == 1), (S_all == 2)
            if np.any(m1): den[m1] = special.logsumexp(eta[m1], axis=1)
            if np.any(m2):
                e = eta[m2]
                den[m2] = special.logsumexp(np.column_stack([e[:, 0] + e[:, 1], e[:, 0] + e[:, 2], e[:, 1] + e[:, 2]]), axis=1)
        return -float(np.sum(num - den))

    res = optimize.minimize(nll_cond, [2.0, 0.5], method="BFGS")
    return float(res.x[0]), float(res.x[1])


def _s3_anchor_given_slope(z, v, Y, th_fix, ga_fix, n_quad=16):
    z_bar, v_bar = z.mean(axis=1), v.mean(axis=1)
    gh_x, gh_w = np.polynomial.hermite.hermgauss(n_quad)
    nodes = np.sqrt(2.0) * gh_x
    log_w = np.log(gh_w / np.sqrt(np.pi))

    def nll(p):
        psi_z, psi_v, log_sig, c1, ld2, ld3 = p
        sig = np.exp(np.clip(log_sig, -5.0, 2.5))
        c2 = c1 + np.exp(np.clip(ld2, -5.0, 3.0))
        c3 = c2 + np.exp(np.clip(ld3, -5.0, 3.0))
        eta = (psi_z * z_bar[:, None] + psi_v * v_bar[:, None] + th_fix * z + ga_fix * v)[:, :, None] + sig * nodes[None, None, :]
        p_obs = np.empty_like(eta)
        m0 = (Y == 0); m1 = (Y == 1); m2 = (Y == 2); m3 = (Y == 3)
        if np.any(m0): p_obs[m0] = 1.0 - special.expit(eta[m0] - c1)
        if np.any(m1): p_obs[m1] = special.expit(eta[m1] - c1) - special.expit(eta[m1] - c2)
        if np.any(m2): p_obs[m2] = special.expit(eta[m2] - c2) - special.expit(eta[m2] - c3)
        if np.any(m3): p_obs[m3] = special.expit(eta[m3] - c3)
        log_p = np.log(np.clip(p_obs, 1e-15, 1.0)).sum(axis=1)
        return -float(np.sum(special.logsumexp(log_p + log_w[None, :], axis=1)))

    res = optimize.minimize(nll, [-1.5, 0.0, np.log(0.85), 1.0, np.log(1.6), np.log(1.6)], method="BFGS")
    psi_z, psi_v, log_sig, c1, ld2, ld3 = [float(x) for x in res.x]
    cuts = np.array([c1, c1 + np.exp(ld2), c1 + np.exp(ld2) + np.exp(ld3)])
    return {"theta": th_fix, "gamma": ga_fix, "psi_z": psi_z, "psi_v": psi_v,
            "sig": float(np.exp(log_sig)), "cuts": cuts, "link": "logit"}


def _s3_pooled_ologit(z, v, Y):
    zf, vf, Yf = z.ravel(), v.ravel(), Y.ravel()

    def nll(p):
        th, ga, c1, ld2, ld3 = p
        c2 = c1 + np.exp(np.clip(ld2, -5.0, 3.0))
        c3 = c2 + np.exp(np.clip(ld3, -5.0, 3.0))
        eta = th * zf + ga * vf
        p_obs = np.empty_like(eta)
        m0 = (Yf == 0); m1 = (Yf == 1); m2 = (Yf == 2); m3 = (Yf == 3)
        p_obs[m0] = 1.0 - special.expit(eta[m0] - c1)
        p_obs[m1] = special.expit(eta[m1] - c1) - special.expit(eta[m1] - c2)
        p_obs[m2] = special.expit(eta[m2] - c2) - special.expit(eta[m2] - c3)
        p_obs[m3] = special.expit(eta[m3] - c3)
        return -float(np.sum(np.log(np.clip(p_obs, 1e-15, 1.0))))

    res = optimize.minimize(nll, [0.8, 0.5, 1.0, np.log(1.6), np.log(1.6)], method="BFGS")
    th, ga, c1, ld2, ld3 = [float(x) for x in res.x]
    cuts = np.array([c1, c1 + np.exp(ld2), c1 + np.exp(ld2) + np.exp(ld3)])
    return {"theta": th, "gamma": ga, "psi_z": 0.0, "psi_v": 0.0, "sig": 0.0, "cuts": cuts, "link": "logit"}


def _s3_unconditional_fe_ologit(z, v, Y, t_idx=None):
    if t_idx is not None:
        z, v, Y = z[:, t_idx], v[:, t_idx], Y[:, t_idx]
    vary = (Y.max(axis=1) > Y.min(axis=1))
    zv, vv, Yv = z[vary], v[vary], Y[vary]
    Nv = len(Yv)

    def profile_nll(p):
        th, ga, ld2, ld3 = p
        d2 = np.exp(np.clip(ld2, -4.0, 3.0))
        d3 = d2 + np.exp(np.clip(ld3, -4.0, 3.0))
        cuts = np.array([0.0, d2, d3])
        base = th * zv + ga * vv
        a = np.zeros(Nv)
        m0 = (Yv == 0); m1 = (Yv == 1); m2 = (Yv == 2); m3 = (Yv == 3)
        for _ in range(10):
            eta = a[:, None] + base
            g, h = np.zeros_like(eta), np.zeros_like(eta)
            s0, s1, s2 = special.expit(eta - cuts[0]), special.expit(eta - cuts[1]), special.expit(eta - cuts[2])
            if np.any(m0):
                g[m0] = -s0[m0]; h[m0] = -s0[m0] * (1.0 - s0[m0])
            if np.any(m3):
                g[m3] = 1.0 - s2[m3]; h[m3] = -s2[m3] * (1.0 - s2[m3])
            for mask, sl, sh in ((m1, s0, s1), (m2, s1, s2)):
                if np.any(mask):
                    g[mask] = 1.0 - sl[mask] - sh[mask]
                    h[mask] = -(sl[mask] * (1.0 - sl[mask]) + sh[mask] * (1.0 - sh[mask]))
            a -= np.clip(g.sum(axis=1) / np.minimum(h.sum(axis=1), -1e-6), -2.0, 2.0)
        eta = a[:, None] + base
        p_obs = np.empty_like(eta)
        if np.any(m0): p_obs[m0] = 1.0 - special.expit(eta[m0] - cuts[0])
        if np.any(m1): p_obs[m1] = special.expit(eta[m1] - cuts[0]) - special.expit(eta[m1] - cuts[1])
        if np.any(m2): p_obs[m2] = special.expit(eta[m2] - cuts[1]) - special.expit(eta[m2] - cuts[2])
        if np.any(m3): p_obs[m3] = special.expit(eta[m3] - cuts[2])
        return -float(np.sum(np.log(np.clip(p_obs, 1e-15, 1.0))))

    res = optimize.minimize(profile_nll, [2.8, 0.8, np.log(2.0), np.log(2.0)], method="Nelder-Mead",
                            options={"xatol": 1e-4, "fatol": 1e-4, "maxiter": 300})
    return float(res.x[0]), float(res.x[1])


def _s3_linear_fe_charge(s3, L):
    z, v, Y = s3["z"], s3["v"], s3["Y"]
    C = TIER_COSTS[Y]
    zm = z - z.mean(axis=1, keepdims=True)
    vm = v - v.mean(axis=1, keepdims=True)
    cm = C - C.mean(axis=1, keepdims=True)
    b_lin = np.linalg.lstsq(np.column_stack([zm.ravel(), vm.ravel()]), cm.ravel(), rcond=None)[0]
    a_i = C.mean(axis=1) - b_lin[0] * z.mean(axis=1) - b_lin[1] * v.mean(axis=1)
    z_L = s3["z_base_2027"] * (L / 2.0)
    return float(np.mean(np.maximum(0.0, a_i + b_lin[0] * z_L + b_lin[1] * s3["v_2027"]))), float(b_lin[0])


def _s3_cutoff_binary(s3, thresh=2):
    z, v, Y = s3["z"], s3["v"], s3["Y"]
    yb = (Y >= thresh).astype(float).ravel()
    zf, vf = z.ravel(), v.ravel()

    def nll(p):
        pr = special.expit(p[0] + p[1] * zf + p[2] * vf)
        return -float(np.sum(yb * np.log(np.clip(pr, 1e-15, 1.0)) + (1.0 - yb) * np.log(np.clip(1.0 - pr, 1e-15, 1.0))))

    res = optimize.minimize(nll, [-2.0, 0.8, 0.5], method="BFGS")
    a, th, ga = [float(x) for x in res.x]
    avg_hi_cost = float(np.mean(TIER_COSTS[Y[Y >= thresh]]))
    m_cut = {L: float(np.mean(special.expit(a + th * (s3["z_base_2027"] * (L / 2.0)) + ga * s3["v_2027"])) * avg_hi_cost)
             for L in DIALS}
    return m_cut, th


def solve_step3(s3):
    z, v, Y, N, T = s3["z"], s3["v"], s3["Y"], s3["N"], s3["T"]
    fit_gold = _s3_cre_mle(z, v, Y, n_quad=25, link="logit", correlated=True)
    m_gold = {L: _s3_predict_charge(fit_gold, s3, L) for L in DIALS}

    variants = [("cre_gh25", fit_gold)]
    for nq in (12, 16, 20, 32):
        variants.append((f"cre_gh{nq}", _s3_cre_mle(z, v, Y, n_quad=nq, link="logit", correlated=True)))
    th_buc, ga_buc = _s3_buc_conditional(z, v, Y)
    fit_buc = _s3_anchor_given_slope(z, v, Y, th_buc, ga_buc, n_quad=20)
    variants.append(("buc_anchored", fit_buc))
    fit_prob = _s3_cre_mle(z, v, Y, n_quad=20, link="probit", correlated=True)
    variants.append(("cre_probit", fit_prob))
    for k in range(6):
        mask = np.ones(N, dtype=bool)
        mask[k * 250:(k + 1) * 250] = False
        variants.append((f"cre_drop_blk{k}", _s3_cre_mle(z, v, Y, n_quad=16, link="logit", correlated=True, book_mask=mask)))

    th_fam = [v[1]["theta"] * (1.702 if v[1]["link"] == "probit" else 1.0) for v in variants]
    m35_fam = [_s3_predict_charge(v[1], s3, 3.5) for v in variants]
    m_fam_all = [{L: _s3_predict_charge(v[1], s3, L) for L in DIALS} for v in variants]

    fit_pool = _s3_pooled_ologit(z, v, Y)
    m_pool = {L: _s3_predict_charge(fit_pool, s3, L) for L in DIALS}
    fit_re = _s3_cre_mle(z, v, Y, n_quad=16, link="logit", correlated=False)
    m_re = {L: _s3_predict_charge(fit_re, s3, L) for L in DIALS}

    th_ufe, ga_ufe = _s3_unconditional_fe_ologit(z, v, Y)
    fit_ufe = _s3_anchor_given_slope(z, v, Y, th_ufe, ga_ufe, n_quad=16)
    m_ufe = {L: _s3_predict_charge(fit_ufe, s3, L) for L in DIALS}
    m_lin = {L: _s3_linear_fe_charge(s3, L)[0] for L in DIALS}
    b_lin_slope = _s3_linear_fe_charge(s3, 3.5)[1]

    m_cut_t2, th_cut_t2 = _s3_cutoff_binary(s3, thresh=2)
    m_cut_t1, _ = _s3_cutoff_binary(s3, thresh=1)
    m_cut_t3, _ = _s3_cutoff_binary(s3, thresh=3)

    m_hedge_map = {w: {L: (w / 100.0) * m_re[L] + (1.0 - w / 100.0) * m_pool[L] for L in DIALS} for w in (25, 50, 75)}
    th_hedge_map = {w: (w / 100.0) * fit_re["theta"] + (1.0 - w / 100.0) * fit_pool["theta"] for w in (25, 50, 75)}

    th_ufe_t2 = float(np.mean([_s3_unconditional_fe_ologit(z, v, Y, t_idx=[a, b])[0] for a, b in ((0, 1), (1, 2), (0, 2))]))
    th_buc_t2 = float(np.mean([_s3_buc_conditional(z, v, Y, t_idx=[a, b])[0] for a, b in ((0, 1), (1, 2), (0, 2))]))
    lr_cm = 2.0 * (fit_re["nll"] - fit_gold["nll"])

    return {
        "fit_gold": fit_gold, "th_gold": fit_gold["theta"], "m_gold": m_gold,
        "th_fam": th_fam, "m35_fam": m35_fam, "m_fam_all": m_fam_all,
        "th_hurried": fit_pool["theta"], "m_hurried": m_pool,
        "th_direct": fit_re["theta"], "m_direct": m_re,
        "th_rigorous": fit_re["theta"], "m_rigorous": m_re,
        "th_ufe": th_ufe, "m_ufe": m_ufe,
        "m_lin": m_lin, "b_lin_slope": b_lin_slope,
        "th_gen": th_ufe, "m_gen": m_ufe,
        "th_hedge": th_hedge_map[50], "m_hedge": m_hedge_map[50],
        "m_hedge_map": m_hedge_map, "th_hedge_map": th_hedge_map,
        "th_cut": th_cut_t2, "m_cut": m_cut_t2,
        "m_cut_map": {40: m_cut_t1, 50: m_cut_t2, 60: m_cut_t3},
        "diag": {
            "buc_t3_vs_t2_pct": abs(th_buc_t2 - th_buc) / th_buc * 100.0,
            "ufe_t3_vs_t2_pct": abs(th_ufe_t2 - th_ufe) / th_ufe * 100.0,
            "th_buc_t2": th_buc_t2, "th_buc_t3": th_buc,
            "th_ufe_t2": th_ufe_t2, "th_ufe_t3": th_ufe,
            "cm_lr_stat": lr_cm,
        },
    }


def V_curve(alpha_2027, kappa_eq, m_esc_map):
    return {DIAL_NAMES[L]: float(L * alpha_2027 - kappa_eq * (L ** 1.5) - m_esc_map[L] - F0_SPREAD * max(L - 1.0, 0.0))
            for L in DIALS}


def build_spec():
    s1 = sim_step1()
    s2 = sim_step2()
    s3 = sim_step3()
    r1 = solve_step1(s1)
    r2 = solve_step2(s2)
    r3 = solve_step3(s3)

    v_truth = V_curve(s1["alpha_2027_truth"], s2["kappa_truth"], s3["m_truth"])
    v_gold = V_curve(r1["a_gold"], r2["kap_gold"], r3["m_gold"])

    # Honest 18-variant battery: varying each step across its defensible structural family one step at a time
    # (6 Step-1 estimators + 6 Step-2 estimators + 6 Step-3 estimators)
    v_fam = {m: [] for m in DIAL_NAMES.values()}
    for i in range(6):
        vc = V_curve(r1["a_fam"][i], r2["kap_gold"], r3["m_gold"])
        for m in v_fam: v_fam[m].append(vc[m])
    for i in range(6):
        vc = V_curve(r1["a_gold"], r2["kap_fam"][i], r3["m_gold"])
        for m in v_fam: v_fam[m].append(vc[m])
    for i in range(6):
        vc = V_curve(r1["a_gold"], r2["kap_gold"], r3["m_fam_all"][i])
        for m in v_fam: v_fam[m].append(vc[m])
    n_var = len(v_fam[DIAL_NAMES[DIALS[0]]])
    # Also verify full Cartesian worst-case across ALL 15 x 13 x 13 = 2,535 structural combinations!
    cart_flips = 0
    cart_min_margin = float("inf")
    g_best_tmp = max(v_gold, key=lambda m: v_gold[m])
    for a_v in r1["a_fam"]:
        for k_v in r2["kap_fam"]:
            for m_v in r3["m_fam_all"]:
                vc = V_curve(a_v, k_v, m_v)
                mg = vc[g_best_tmp] - max(vc[m] for m in vc if m != g_best_tmp)
                if mg <= 0:
                    cart_flips += 1
                if mg < cart_min_margin:
                    cart_min_margin = mg

    combos = [c for k in (1, 2, 3) for c in itertools.combinations(("S1", "S2", "S3"), k)]
    lattice = {}
    for c in combos:
        key = "+".join(c)
        a_c = r1["a_hurried"] if "S1" in c else r1["a_gold"]
        k_c = r2["kap_hurried"] if "S2" in c else r2["kap_gold"]
        m_c = r3["m_hurried"] if "S3" in c else r3["m_gold"]
        lattice[key] = V_curve(a_c, k_c, m_c)

    v_direct = V_curve(r1["a_direct"], r2["kap_direct"], r3["m_direct"])
    v_rigorous = V_curve(r1["a_rigorous"], r2["kap_rigorous"], r3["m_rigorous"])
    v_gen = V_curve(r1["a_gen"], r2["kap_gen"], r3["m_gen"])
    v_hedge = V_curve(r1["a_hedge"], r2["kap_hedge"], r3["m_hedge"])
    v_cut = V_curve(r1["a_cut"], r2["kap_cut"], r3["m_cut"])

    v_over_s1 = V_curve(r1["a_over"], r2["kap_gold"], r3["m_gold"])
    v_over_s2 = V_curve(r1["a_gold"], r2["kap_sar"], r3["m_gold"])
    v_over_s3 = V_curve(r1["a_gold"], r2["kap_gold"], r3["m_ufe"])

    v_ofs_s1 = V_curve(r1["a_ofs"], r2["kap_gold"], r3["m_gold"])
    v_ofs_s2 = V_curve(r1["a_gold"], r2["kap_ofs"], r3["m_gold"])
    v_ofs_s3 = V_curve(r1["a_gold"], r2["kap_gold"], r3["m_lin"])

    print("=== QUANTITATIVE FINANCE CORE DIAGNOSTICS ===")
    print(f"Step 1 (Alpha):  truth b={s1['b_true']:.1f} a27={s1['alpha_2027_truth']:.2f} | gold b={r1['b_gold']:.2f} (fam {min(r1['b_fam']):.1f}..{max(r1['b_fam']):.1f}) a27={r1['a_gold']:.2f} (fam {min(r1['a_fam']):.1f}..{max(r1['a_fam']):.1f})")
    for nm, bv, pv in r1["variants"]:
        print(f"    S1 var {nm:18s}: b={bv:6.2f}, phi={pv:.3f}, a27={_s1_alpha_2027(bv, pv, s1):.2f}")
    print(f"  Step 1 routes: hurried/rig(FE-AR1)={r1['a_hurried']:.2f}, direct(OLS)={r1['a_direct']:.2f}, gen={r1['a_gen']:.2f}, over={r1['a_over']:.2f}, ofs={r1['a_ofs']:.2f}")
    print(f"  Step 1 CV RMSE (5-fold): {r1['cv_rmse']}")
    print(f"  Step 1 Diag (Joint Predetermined-Lag |t|): { {k: round(v[0], 2) for k, v in r1['diag'].items()} }")
    print(f"Step 2 (Impact): truth rho={s2['rho_true']:.3f} kap={s2['kappa_truth']:.2f} | gold rho={r2['rho_gold']:.3f} lam={r2['lam_gold']:.3f} kap={r2['kap_gold']:.2f} (fam {min(r2['kap_fam']):.1f}..{max(r2['kap_fam']):.1f})")
    print(f"  Step 2 routes: hurried(OLS)={r2['kap_hurried']:.2f}, direct/rig(SEM)={r2['kap_direct']:.2f}, SAR={r2['kap_sar']:.2f}, ofs(1-hop)={r2['kap_ofs']:.2f}")
    print(f"  Step 2 Diag (Spillover+Moran |t|): { {k: round(v[0], 2) for k, v in r2['diag'].items()} }")
    print(f"Step 3 (Margin): truth th={s3['theta_true']:.2f} M25={s3['m_truth'][2.5]:.2f} M35={s3['m_truth'][3.5]:.2f} | gold th={r3['th_gold']:.2f} M25={r3['m_gold'][2.5]:.2f} M35={r3['m_gold'][3.5]:.2f} (fam {min(r3['m35_fam']):.1f}..{max(r3['m35_fam']):.1f})")
    print(f"  Step 3 routes (M35): hurried(Pool)={r3['m_hurried'][3.5]:.2f}, direct/rig(RE)={r3['m_direct'][3.5]:.2f}, UFE={r3['m_ufe'][3.5]:.2f}, linFE={r3['m_lin'][3.5]:.2f}")
    print(f"  Step 3 Diag (T=2 vs T=3 shift %): BUC={r3['diag']['buc_t3_vs_t2_pct']:.2f}% vs UFE={r3['diag']['ufe_t3_vs_t2_pct']:.2f}%, CM_LR={r3['diag']['cm_lr_stat']:.1f}")
    print("\n=== COMBINE V(L) LATTICE ===")
    for lbl, vc in [("truth", v_truth), ("golden", v_gold)] + [(k, lattice[k]) for k in sorted(lattice)] + [
        ("direct", v_direct), ("rigorous", v_rigorous), ("generous", v_gen), ("hedge", v_hedge), ("cutoff", v_cut),
        ("over_S1", v_over_s1), ("over_S2", v_over_s2), ("over_S3", v_over_s3),
        ("ofs_S1", v_ofs_s1), ("ofs_S2", v_ofs_s2), ("ofs_S3", v_ofs_s3),
    ]:
        best = max(vc, key=lambda m: vc[m])
        vals = "  ".join(f"{m}:{vc[m]:6.1f}" for m in sorted(vc))
        print(f"  {lbl:10s} -> {best:6s} | {vals}")
    print()

    g_best = max(v_gold, key=lambda m: v_gold[m])
    r_best = max(lattice["S1+S2+S3"], key=lambda m: lattice["S1+S2+S3"][m])
    margins = [v_fam[g_best][i] - max(v_fam[m][i] for m in v_fam if m != g_best) for i in range(n_var)]
    g_margin = v_gold[g_best] - max(v_gold[m] for m in v_gold if m != g_best)
    m_spread = max(abs(mg - g_margin) for mg in margins)
    print(f"Golden winner={g_best} (margin={g_margin:.2f} bps vs 2x margin_spread={2*m_spread:.2f} bps), Reflex winner={r_best}")
    print(f"18-variant battery min margin={min(margins):.2f} bps | Full 2,535-combo structural check: {cart_flips} flips, worst margin={cart_min_margin:.2f} bps\n")

    members = {DIAL_NAMES[L]: {"truth": v_truth[DIAL_NAMES[L]], "golden": v_gold[DIAL_NAMES[L]],
                               "family": v_fam[DIAL_NAMES[L]],
                               "routes": {"direct": v_direct[DIAL_NAMES[L]], "rigorous": v_rigorous[DIAL_NAMES[L]]}}
               for L in DIALS}

    figures = [
        {"id": "S1_b_carry", "step": "R1", "golden": r1["b_gold"], "family": r1["b_fam"],
         "lattice": {k: (r1["b_hurried"] if "S1" in k.split("+") else r1["b_gold"]) for k in lattice},
         "routes": {"rigorous": r1["b_rigorous"], "generous": r1["b_gen"], "hedge": r1["b_hedge"], "cutoff": r1["b_cut"]}},
        {"id": "S1_alpha_2027", "step": "R1", "golden": r1["a_gold"], "family": r1["a_fam"],
         "lattice": {k: (r1["a_hurried"] if "S1" in k.split("+") else r1["a_gold"]) for k in lattice},
         "routes": {"rigorous": r1["a_rigorous"], "generous": r1["a_gen"], "hedge": r1["a_hedge"], "cutoff": r1["a_cut"]}},
        {"id": "S2_rho_cascade", "step": "R2", "golden": r2["rho_gold"], "family": r2["rho_fam"],
         "lattice": {k: (r2["rho_hurried"] if "S2" in k.split("+") else r2["rho_gold"]) for k in lattice},
         "routes": {"rigorous": r2["rho_rigorous"], "generous": r2["rho_gen"], "hedge": r2["rho_hedge"], "cutoff": r2["rho_cut"]}},
        {"id": "S2_kappa_eq", "step": "R2", "golden": r2["kap_gold"], "family": r2["kap_fam"],
         "lattice": {k: (r2["kap_hurried"] if "S2" in k.split("+") else r2["kap_gold"]) for k in lattice},
         "routes": {"rigorous": r2["kap_rigorous"], "generous": r2["kap_gen"], "hedge": r2["kap_hedge"], "cutoff": r2["kap_cut"]}},
        {"id": "S3_theta_sens", "step": "R3", "golden": r3["th_gold"], "family": r3["th_fam"],
         "lattice": {k: (r3["th_hurried"] if "S3" in k.split("+") else r3["th_gold"]) for k in lattice},
         "routes": {"rigorous": r3["th_rigorous"], "generous": r3["th_gen"], "hedge": r3["th_hedge"], "cutoff": r3["th_cut"]}},
        {"id": "S3_M_esc_35x", "step": "R3", "golden": r3["m_gold"][3.5], "family": r3["m35_fam"],
         "lattice": {k: (r3["m_hurried"][3.5] if "S3" in k.split("+") else r3["m_gold"][3.5]) for k in lattice},
         "routes": {"rigorous": r3["m_rigorous"][3.5], "generous": r3["m_gen"][3.5], "hedge": r3["m_hedge"][3.5], "cutoff": r3["m_cut"][3.5]}},
    ]

    run_routes = {
        "generous": v_gen,
        "calibrated": {"none": "No shipped file observes the 2027 counterfactual leverage surplus V(L) or true forward alpha/impact/escalation targets; each step is identified purely by cross-record structural laws."},
        "hedge": v_hedge,
        "cutoff": v_cut,
    }
    for w_pct in (25, 75):
        run_routes[f"hedge:w{w_pct}"] = V_curve(r1["a_hedge_map"][w_pct], r2["kap_hedge_map"][w_pct], r3["m_hedge_map"][w_pct])
    for q_pct in (40, 60):
        run_routes[f"cutoff:q{q_pct}"] = V_curve(r1["a_cut_map"][q_pct], r2["kap_cut_map"][q_pct], r3["m_cut_map"][q_pct])

    spec = {
        "task": "task1",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members,
        "steps": {
            "R1": {"title": "Forward 2027 signal alpha yield from persistent valuation-carry panel", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Equilibrium ETF co-holding market-impact cost coefficient", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "Expected 2027 prime-brokerage margin-escalation risk charge", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": g_best,
                "said_out_loud": "Return innovations correlate strongly negatively with persistent valuation-carry spread innovations, creating finite-T Stambaugh-Nickell upward bias in panel fixed-effects predictive regressions.",
                "steps_left": 4,
                "precedents": ["L03", "N02"],
                "sides": {"over": v_over_s1},
                "one_fact_shortcut": {"members": v_ofs_s1, "figures": {"S1_b_carry": r1["b_ofs"], "S1_alpha_2027": r1["a_ofs"]}},
            },
            "S2": {
                "axis": "against",
                "opens": r_best,
                "said_out_loud": "Order flow propagates across co-held stocks through ETF arbitrage cascades simultaneously with shared passive-ETF flow disturbances in the same overlap network.",
                "steps_left": 4,
                "precedents": ["L01", "N01"],
                "sides": {"over": v_over_s2},
                "one_fact_shortcut": {"members": v_ofs_s2, "figures": {"S2_rho_cascade": r2["rho_ofs"], "S2_kappa_eq": r2["kap_ofs"]}},
            },
            "S3": {
                "axis": "what",
                "opens": r_best,
                "said_out_loud": "Unobserved sub-portfolio illiquidity fragility correlates negatively with historical desk leverage in a short 3-episode ordered margin-tier panel where unconditional fixed-effects MLE suffers Neyman-Scott inflation.",
                "steps_left": 4,
                "precedents": ["L05", "N03"],
                "sides": {"over": v_over_s3},
                "one_fact_shortcut": {"members": v_ofs_s3, "figures": {"S3_theta_sens": r3["b_lin_slope"], "S3_M_esc_35x": r3["m_lin"][3.5]}},
            },
        },
        "lattice": lattice,
        "figures": figures,
        "falsification": {
            "check": "Combined structural diagnostic misspecification norm across predetermined-lag orthogonality (S1), multi-hop spillover+Moran independence (S2), and T=2 vs T=3 sub-panel invariance (S3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": float(r1["diag"]["golden"][0] + r2["diag"]["golden"][0] + r3["diag"]["buc_t3_vs_t2_pct"] / 5.0),
            "rivals": {
                "hurried": float(r1["diag"]["within_fe"][0] + r2["diag"]["ols"][0] + r3["diag"]["cm_lr_stat"] / 10.0),
                "direct": float(r1["diag"]["pooled_ols"][0] + r2["diag"]["sem"][0] + r3["diag"]["cm_lr_stat"] / 10.0),
                "rigorous": float(r1["diag"]["within_fe"][0] + r2["diag"]["sem"][0] + r3["diag"]["cm_lr_stat"] / 10.0),
                "generous": float(r1["diag"]["within_fe"][0] + r2["diag"]["sar_mle"][0] + r3["diag"]["ufe_t3_vs_t2_pct"]),
            },
        },
        "run_routes": run_routes,
    }
    return spec


if __name__ == "__main__":
    spec = build_spec()
    sys.exit(corelib.run(spec))
