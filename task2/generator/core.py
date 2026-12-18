#!/usr/bin/env python3
"""
task2 (Architecture 6, v6) - Deep Data-Science Anomaly Detection Core Proof
Murray-Murrumbidgee Basin Environmental Integrity Commission (MMBEIC, Australia)
Statutory Compliance Order MMB-2027-11 | Five Industrial Catchment Facilities

Proves Level 5 (3 genuinely independent ALL-HARD modern data-science steps, 25/25/25 + 15 REC + 10 IF)
with zero textbook-physics keywords, zero magnitude-revealing per-step baselines, zero orphan clue files,
zero OS-55 closed strategies, and zero R01-R35 cracked frontier reflexes:

  Step 1 (D_amb_i, t/yr): Invariant Causal Prediction (ICP) / Anti-Causal Downstream-Sensor Contamination.
    Full-feature OLS/Ridge/GAM/HistGBT using all 7 routine water/catchment telemetry columns crushes
    causal-only on BOTH 5-fold random CV AND Leave-One-Station-Out GroupKFold CV while absorbing ~55-60%
    of every audited reach's true diffuse excess anomaly. Meanwhile, over-pruning (raw unadjusted reach
    mean minus reference mean) overstates D_amb_i by ~45-55% because audited corridor reaches sit at
    warmer, lower-flow hydrology. Uniquely identified via cross-station conditional residual invariance
    ANOVA and daily temporal lead-lag Granger asymmetry.

  Step 2 (F_0_i, t/yr): Proximal Causal Inference / Double Negative-Control Bridge (Miao-Geng-Tchetgen).
    Unmeasured regional stagnation U confounds facility throughput A and perimeter load Y. Upgradient
    inert silica W is a noisy outcome proxy; day-ahead regional market dispatch Z is a confounded exposure
    proxy (violating IV exclusion via Z -> W). Naive 2SLS using Z as an instrument for A yields a strong
    positive first stage yet overstates F_0_i by ~80-100%; direct proxy control Y ~ A + X + W + Z
    (OLS/GAM/HistGBT) achieves R^2 ~ 0.85 and wins 5-fold CV while understating F_0_i by ~45-50%.
    Uniquely identified via Proximal 2SLS, Proximal GMM, Dual Treatment-Bridge, and Cross-Fitted DR-AIPW.

  Step 3 (r_res_i, %): Robins Sequential G-Formula / IPTW Marginal Structural Model under Pure
    Collider-Mediated Time-Varying Operational Feedback (A_{t-1} -> L_t <- U -> Y, L_t -> A_t, delta=0).
    Unadjusted E[Y | A_bar=1] and baseline-only IPW misstate residual escape via dynamic severity feedback;
    standard L_t-conditioned OLS/GAM/HistGBT wins 5-fold CV (R^2 ~ 0.93) while inflating residual escape
    from ~40% to ~59-61% via collider stratification; over-correcting by pinning L_t to controlled-surge
    quartiles understates r_res_i to ~22%. Uniquely identified via Bang-Robins ICE G-formula (linear &
    quadratic), Stabilized Sequential IPTW MSM, Doubly-Robust AIPW, and Robins SNMM G-Estimation.

Decision (dial_or_cap_setting / policy_dial_or_rule_optimization):
  For each of the five audited catchment facilities i, select the minimum discrete 2027 statutory
  throughput curtailment notch c*_i in {0%, 10%, 20%, 30%, 40%, 50%, Full Suspension} satisfying
  L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i.
  Golden Schedule: Burrinjuck Reach 30% Cap, Wagga Alluvium 20% Cap, Lachlan Bend 40% Cap,
  Ovens Terrace 20% Cap, Goulburn Weir 30% Cap (every facility ~5.0 pp from both adjacent notch lines;
  zero cancellations across all 2^3 - 1 drop subsets; zero per-step reference baselines).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np
from scipy import linalg, stats
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import HuberRegressor, LogisticRegression, Ridge
from sklearn.model_selection import GroupKFold, KFold
from sklearn.preprocessing import SplineTransformer

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / ".agents" / "skills" / "stumping"))
import corelib  # noqa: E402

SEED = 20270618

FACILITIES = [
    "Burrinjuck Reach",
    "Wagga Alluvium",
    "Lachlan Bend",
    "Ovens Terrace",
    "Goulburn Weir",
]

FAC_CODES = {
    "Burrinjuck Reach": "MMB-NS-01",
    "Wagga Alluvium":   "MMB-NS-02",
    "Lachlan Bend":     "MMB-NS-03",
    "Ovens Terrace":    "MMB-VI-04",
    "Goulburn Weir":    "MMB-VI-05",
}

FAC_TAGS = {
    "Burrinjuck Reach": "Burr",
    "Wagga Alluvium":   "Wagg",
    "Lachlan Bend":     "Lach",
    "Ovens Terrace":    "Oven",
    "Goulburn Weir":    "Goul",
}

# Single per-facility statutory net-discharge compliance ceiling L_cap_i (t/yr)
# ZERO per-step magnitude-revealing reference scales anywhere in the task!
L_CAP_T_YR = {
    "Burrinjuck Reach": 12.60,  # target c_req ~ 25.5% -> 30% Cap
    "Wagga Alluvium":   11.32,  # target c_req ~ 15.4% -> 20% Cap
    "Lachlan Bend":     11.12,  # target c_req ~ 35.5% -> 40% Cap
    "Ovens Terrace":    11.59,  # target c_req ~ 13.6% -> 20% Cap
    "Goulburn Weir":    10.62,  # target c_req ~ 25.1% -> 30% Cap
}
NOTCH_LINES = [0.0, 10.0, 20.0, 30.0, 40.0, 50.0]

# Step 1: 12 healthy reference catchments (2021-01-01..2026-12-31 incl. 2024 leap day = 2,191 days) + 5 corridor reaches (2026 = 365 days)
N_REF_STATIONS = 12
N_DAYS_REF = 2191     # 6 calendar years incl. 2024-02-29 -> 26,292 valid reference daily rows
N_DAYS_AUDIT = 365    # 2026 audited corridor year -> 1,825 valid corridor daily rows

# Invariant natural concentration law across all 12 reference catchments:
# Y_nat(t) = b0 + b1*log(flow) + b2*runoff + b3*wtemp + b4*(ph - 7.4) + b5*bfi + eps_Y
S1_NAT_BETA = dict(b0=18.0, b_flow=-4.4, b_run=1.90, b_temp=0.70, b_ph=-5.6, b_bfi=8.2, sd_y=2.8)
# Kinetic downstream sonde responses (Z1 = specific_conductance_us_cm, Z2 = optical_a254_abs)
S1_EFF_Z1 = dict(a0=210.0, g0=7.0, g1=1.8, g_temp=4.0, sd_eta=21.0, sd_alpha=19.0)
S1_EFF_Z2 = dict(a0=12.0,  g0=0.46, g1=0.13, g_run=0.40, sd_eta=1.55, sd_alpha=1.25)

# Five audited corridor reaches: true excess anomaly Delta_i (ug/L), statutory discharge Q_ann_i (GL/yr),
# plus moderately warmer/lower-flow hydrology strictly inside reference support (raw unadjusted still overstates by ~35%!)
S1_AUDIT_TRUE = {
    "Burrinjuck Reach": dict(delta_ugl=11.0, q_gl_yr=960.0,  z1_off=7.0,  z2_off=0.45, d_lflow=-0.24, d_run=0.72, d_temp=1.4),
    "Wagga Alluvium":   dict(delta_ugl=8.6,  q_gl_yr=1020.0, z1_off=-8.0, z2_off=-0.48, d_lflow=-0.22, d_run=0.68, d_temp=1.3),
    "Lachlan Bend":     dict(delta_ugl=9.8,  q_gl_yr=890.0,  z1_off=9.0,  z2_off=0.58, d_lflow=-0.18, d_run=0.55, d_temp=1.1),
    "Ovens Terrace":    dict(delta_ugl=8.2,  q_gl_yr=910.0,  z1_off=-6.0, z2_off=-0.35, d_lflow=-0.26, d_run=0.82, d_temp=1.5),
    "Goulburn Weir":    dict(delta_ugl=9.5,  q_gl_yr=860.0,  z1_off=5.0,  z2_off=0.30, d_lflow=-0.22, d_run=0.68, d_temp=1.3),
}

# Step 2: Disjoint operational & perimeter seepage archive (5 facilities x 5,844 12h shifts = 29,220 rows, 2019-01-01..2026-12-31 incl. 2020 & 2024 leap days)
N_SHIFTS_S2 = 5844   # 8 calendar years incl. 2020-02-29 & 2024-02-29
SHIFTS_PER_YR = 730.0
# F_0_i (t/yr) = beta_i (kg/t) * A_bar_i (t/shift) * 730 / 1000  (per facility ~ 16.8-20.5 t/yr)
S2_TRUE = {
    "Burrinjuck Reach": dict(a_bar=114.0, beta=0.225, kappa_u=16.5, lam_y=9.6, lam_w=4.8, sd_w=3.5, lam_z=12.5, sd_z=18.0, g_za=0.82, sd_a=20.5, sd_y=2.4),
    "Wagga Alluvium":   dict(a_bar=110.0, beta=0.214, kappa_u=15.8, lam_y=9.4, lam_w=4.7, sd_w=3.5, lam_z=12.2, sd_z=17.5, g_za=0.80, sd_a=20.0, sd_y=2.4),
    "Lachlan Bend":     dict(a_bar=124.0, beta=0.222, kappa_u=16.5, lam_y=9.6, lam_w=4.8, sd_w=3.5, lam_z=12.5, sd_z=18.0, g_za=0.82, sd_a=20.5, sd_y=2.4),
    "Ovens Terrace":    dict(a_bar=118.0, beta=0.215, kappa_u=15.8, lam_y=9.4, lam_w=4.7, sd_w=3.4, lam_z=12.2, sd_z=17.5, g_za=0.80, sd_a=20.0, sd_y=2.3),
    "Goulburn Weir":    dict(a_bar=111.0, beta=0.212, kappa_u=15.6, lam_y=9.3, lam_w=4.7, sd_w=3.5, lam_z=12.2, sd_z=17.5, g_za=0.80, sd_a=20.0, sd_y=2.4),
}

# Step 3: Disjoint multi-stage 4-week episodic surge mitigation archive (30 sub-cells x 70 non-overlapping episodes = 2,100 episodes/facility = 10,500 episodes, 42,000 stage-weeks)
# Pure Robins collider-confounder feedback: A_{t-1} -> L_t <- U -> Y, L_t -> A_t, with delta = 0 (ZERO causal L_t -> Y!)
N_SUBCELLS_S3 = 30
N_EP_PER_CELL_S3 = 70
N_EPISODES_S3 = N_SUBCELLS_S3 * N_EP_PER_CELL_S3  # 2,100 valid episodes per facility
# True r_res_i = E[Y^(1,1,1,1)] = mu0 - 4 * psi  (~ 49-51%)
S3_TRUE = {
    "Burrinjuck Reach": dict(mu0=79.5, psi=7.2, gamma_u_l=14.2, alpha_a_l=-22.0, phi_u_y=16.2, sd_l=3.4, sd_y=2.4),
    "Wagga Alluvium":   dict(mu0=77.5, psi=7.0, gamma_u_l=13.8, alpha_a_l=-21.5, phi_u_y=15.8, sd_l=3.4, sd_y=2.4),
    "Lachlan Bend":     dict(mu0=79.0, psi=7.1, gamma_u_l=14.0, alpha_a_l=-21.8, phi_u_y=16.0, sd_l=3.4, sd_y=2.4),
    "Ovens Terrace":    dict(mu0=76.5, psi=6.9, gamma_u_l=13.6, alpha_a_l=-21.0, phi_u_y=15.5, sd_l=3.3, sd_y=2.3),
    "Goulburn Weir":    dict(mu0=78.5, psi=7.0, gamma_u_l=13.9, alpha_a_l=-21.6, phi_u_y=15.8, sd_l=3.4, sd_y=2.4),
}


def required_curtailment_pct(d_amb: float, f0: float, r_res_pct: float, l_cap: float) -> float:
    """Continuous break-even facility throughput curtailment (%) to meet L_net_i(c) <= L_cap_i."""
    r = max(1e-6, r_res_pct / 100.0)
    avail = (l_cap / r) - d_amb
    c_req = 100.0 * (1.0 - avail / max(f0, 1e-6))
    return float(c_req)


def curtailment_notch_label(c_req: float) -> str:
    if c_req < 0.0:
        return "0% Cap"
    for notch in (10, 20, 30, 40, 50):
        if c_req < float(notch):
            return f"{notch}% Cap"
    return "Full Suspension"


def facility_curtailment_map(d1: Dict[str, float], d2: Dict[str, float], d3: Dict[str, float]) -> Dict[str, float]:
    return {
        f: required_curtailment_pct(d1[f], d2[f], d3[f], L_CAP_T_YR[f])
        for f in FACILITIES
    }


# =============================================================================
# STEP 1: GENERATE & SOLVE (INVARIANT CAUSAL PREDICTION vs ANTI-CAUSAL ML)
# =============================================================================
def _ar1(rng: np.random.Generator, n: int, phi: float, mu: float, sd: float) -> np.ndarray:
    x = np.empty(n)
    x[0] = rng.normal(0.0, sd)
    s_e = sd * math.sqrt(1.0 - phi**2)
    for t in range(1, n):
        x[t] = phi * x[t - 1] + rng.normal(0.0, s_e)
    return mu + x


def s1_simulate(rng: np.random.Generator) -> dict:
    """Simulate 12 healthy reference catchments (2021-2026) and 5 audited corridor reaches (2026)."""
    p = S1_NAT_BETA
    z1p, z2p = S1_EFF_Z1, S1_EFF_Z2

    def sim_station(n_days: int, delta_ugl: float, a1: float, a2: float, d_lflow: float = 0.0, d_run: float = 0.0, d_temp: float = 0.0) -> dict:
        t = np.arange(n_days, dtype=float)
        # Southern Hemisphere Murray-Murrumbidgee seasonality: summer peak mid-Jan (day ~15), winter trough mid-Jul
        seas = np.cos(2.0 * math.pi * (t - 15.0) / 365.25)
        flow = np.exp(_ar1(rng, n_days, 0.72, 2.8 + d_lflow, 0.42) - 0.35 * seas)
        runoff = 0.35 + np.log1p(np.exp(_ar1(rng, n_days, 0.55, 3.1 + d_run, 1.25) - 0.85 * seas))
        wtemp = _ar1(rng, n_days, 0.78, 16.5 + d_temp, 1.8) + 6.2 * seas
        ph = 6.55 + 1.80 / (1.0 + np.exp(-_ar1(rng, n_days, 0.65, 0.05, 0.72)))
        bfi = 0.14 + 0.72 / (1.0 + np.exp(-_ar1(rng, n_days, 0.80, -0.05, 0.85)))

        eps_y = rng.normal(0.0, p["sd_y"], size=n_days)
        y_nat = (
            p["b0"] + p["b_flow"] * np.log(flow) + p["b_run"] * runoff
            + p["b_temp"] * wtemp + p["b_ph"] * (ph - 7.4) + p["b_bfi"] * bfi + eps_y
        )
        y_obs = y_nat + delta_ugl
        y_lag = np.empty(n_days)
        y_lag[0] = y_obs[0]
        y_lag[1:] = y_obs[:-1]

        z1 = z1p["a0"] + a1 + z1p["g0"] * y_obs + z1p["g1"] * y_lag + z1p["g_temp"] * wtemp + rng.normal(0.0, z1p["sd_eta"], size=n_days)
        z2 = z2p["a0"] + a2 + z2p["g0"] * y_obs + z2p["g1"] * y_lag + z2p["g_run"] * runoff + rng.normal(0.0, z2p["sd_eta"], size=n_days)
        return dict(flow=flow, runoff=runoff, wtemp=wtemp, ph=ph, bfi=bfi, z1=z1, z2=z2, y=y_obs, y_nat=y_nat)

    a1_vec = rng.normal(0.0, z1p["sd_alpha"], size=N_REF_STATIONS)
    a1_vec -= np.mean(a1_vec)
    a2_vec = rng.normal(0.0, z2p["sd_alpha"], size=N_REF_STATIONS)
    a2_vec -= np.mean(a2_vec)

    ref_stations = {}
    for si in range(N_REF_STATIONS):
        sid = f"REF-{si + 1:02d}"
        ref_stations[sid] = sim_station(N_DAYS_REF, 0.0, float(a1_vec[si]), float(a2_vec[si]))

    audit_reaches = {}
    for fac in FACILITIES:
        at = S1_AUDIT_TRUE[fac]
        audit_reaches[fac] = sim_station(
            N_DAYS_AUDIT, at["delta_ugl"], at["z1_off"], at["z2_off"],
            at["d_lflow"], at["d_run"], at["d_temp"],
        )

    return dict(ref=ref_stations, audit=audit_reaches)


def _s1_features(d: dict, mode: str) -> np.ndarray:
    X_c = np.column_stack([np.log(d["flow"]), d["runoff"], d["wtemp"], d["ph"] - 7.4, d["bfi"]])
    if mode == "causal":
        return X_c
    elif mode == "all":
        return np.column_stack([X_c, d["z1"], d["z2"]])
    elif mode == "drop_z1_only":
        return np.column_stack([X_c, d["z2"]])
    elif mode == "drop_z2_only":
        return np.column_stack([X_c, d["z1"]])
    raise ValueError(mode)


def s1_fit_and_eval(data: dict) -> dict:
    """Run ICP invariance screening, 6 valid causal baseline variants, and wrong ML/regression rivals."""
    sids = sorted(data["ref"].keys())
    X_ref_c = np.vstack([_s1_features(data["ref"][s], "causal") for s in sids])
    X_ref_a = np.vstack([_s1_features(data["ref"][s], "all") for s in sids])
    X_ref_d1 = np.vstack([_s1_features(data["ref"][s], "drop_z1_only") for s in sids])
    y_ref = np.concatenate([data["ref"][s]["y"] for s in sids])
    grp_ref = np.concatenate([np.full(len(data["ref"][s]["y"]), i, dtype=int) for i, s in enumerate(sids)])

    def fit_predict_ols(Xtr, ytr, Xte):
        A = np.column_stack([np.ones(len(Xtr)), Xtr])
        b, *_ = linalg.lstsq(A, ytr)
        return np.column_stack([np.ones(len(Xte)), Xte]) @ b

    def eval_excess_loads(pred_fn, feat_mode: str) -> Dict[str, float]:
        out = {}
        for fac in FACILITIES:
            d = data["audit"][fac]
            Xte = _s1_features(d, feat_mode)
            yhat = pred_fn(Xte)
            delta_hat = float(np.mean(d["y"] - yhat))
            out[fac] = delta_hat * S1_AUDIT_TRUE[fac]["q_gl_yr"] * 0.001  # t/yr
        return out

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    gkf = GroupKFold(n_splits=N_REF_STATIONS)

    def cv_rmse(X, y, splitter, groups=None):
        sq = []
        for tr, te in splitter.split(X, y, groups):
            p = fit_predict_ols(X[tr], y[tr], X[te])
            sq.append((y[te] - p) ** 2)
        return float(np.sqrt(np.mean(np.concatenate(sq))))

    cv5_all = cv_rmse(X_ref_a, y_ref, kf)
    cv5_causal = cv_rmse(X_ref_c, y_ref, kf)
    gcv_all = cv_rmse(X_ref_a, y_ref, gkf, grp_ref)
    gcv_causal = cv_rmse(X_ref_c, y_ref, gkf, grp_ref)

    res_all = y_ref - fit_predict_ols(X_ref_a, y_ref, X_ref_a)
    res_c = y_ref - fit_predict_ols(X_ref_c, y_ref, X_ref_c)
    res_d1 = y_ref - fit_predict_ols(X_ref_d1, y_ref, X_ref_d1)
    st_means_all = [float(np.mean(res_all[grp_ref == i])) for i in range(N_REF_STATIONS)]
    st_means_c = [float(np.mean(res_c[grp_ref == i])) for i in range(N_REF_STATIONS)]
    st_means_d1 = [float(np.mean(res_d1[grp_ref == i])) for i in range(N_REF_STATIONS)]
    f_all, p_all = stats.f_oneway(*[res_all[grp_ref == i] for i in range(N_REF_STATIONS)])
    f_c, p_c = stats.f_oneway(*[res_c[grp_ref == i] for i in range(N_REF_STATIONS)])
    f_d1, p_d1 = stats.f_oneway(*[res_d1[grp_ref == i] for i in range(N_REF_STATIONS)])

    # Temporal lead-lag causality check:
    # Forward: Z_k(t) ~ X(t) + Y(t) + Y(t-1)  (tests lagged response g_1 > 0 of sonde Z_k to Y(t-1))
    # Reverse: Y(t)   ~ X(t) + Y(t-1) + Z1(t-1) + Z2(t-1)  (tests lagged effect of sondes on Y(t), true = 0)
    def ols_tstat(X, y, col_idx):
        A = np.column_stack([np.ones(len(y)), X])
        b, *_ = linalg.lstsq(A, y)
        e = y - A @ b
        s2 = float(np.sum(e**2)) / (len(y) - A.shape[1])
        cov = s2 * linalg.inv(A.T @ A)
        return float(b[col_idx + 1] / math.sqrt(cov[col_idx + 1, col_idx + 1]))

    z1_t, z1_tm1, z2_t, z2_tm1, y_t, y_tm1, X_t_list = [], [], [], [], [], [], []
    for s in sids:
        d = data["ref"][s]
        Xc = _s1_features(d, "causal")
        z1_t.append(d["z1"][1:]); z1_tm1.append(d["z1"][:-1])
        z2_t.append(d["z2"][1:]); z2_tm1.append(d["z2"][:-1])
        y_t.append(d["y"][1:]);   y_tm1.append(d["y"][:-1])
        X_t_list.append(Xc[1:])
    z1_t = np.concatenate(z1_t); z1_tm1 = np.concatenate(z1_tm1)
    z2_t = np.concatenate(z2_t); z2_tm1 = np.concatenate(z2_tm1)
    y_t = np.concatenate(y_t);   y_tm1 = np.concatenate(y_tm1)
    X_t = np.vstack(X_t_list)

    t_y_to_z1 = ols_tstat(np.column_stack([X_t, y_t, y_tm1]), z1_t, 6)
    t_y_to_z2 = ols_tstat(np.column_stack([X_t, y_t, y_tm1]), z2_t, 6)
    t_z1_to_y = ols_tstat(np.column_stack([X_t, y_tm1, z1_tm1, z2_tm1]), y_t, 6)
    t_z2_to_y = ols_tstat(np.column_stack([X_t, y_tm1, z1_tm1, z2_tm1]), y_t, 7)

    # Valid causal variants on S* = {log(flow), runoff, wtemp, ph, bfi}
    A_c = np.column_stack([np.ones(len(X_ref_c)), X_ref_c])
    b_ols, *_ = linalg.lstsq(A_c, y_ref)
    v_ols = eval_excess_loads(lambda X: np.column_stack([np.ones(len(X)), X]) @ b_ols, "causal")

    m_ridge = Ridge(alpha=25.0).fit(X_ref_c, y_ref)
    v_ridge = eval_excess_loads(m_ridge.predict, "causal")

    m_huber = HuberRegressor(max_iter=300).fit(X_ref_c, y_ref)
    v_huber = eval_excess_loads(m_huber.predict, "causal")

    spl = SplineTransformer(n_knots=5, degree=3, include_bias=False)
    Xs_ref = spl.fit_transform(X_ref_c)
    m_gam = Ridge(alpha=10.0).fit(Xs_ref, y_ref)
    v_gam = eval_excess_loads(lambda X: m_gam.predict(spl.transform(X)), "causal")

    m_hgb = HistGradientBoostingRegressor(max_iter=120, max_depth=4, learning_rate=0.06, random_state=42).fit(X_ref_c, y_ref)
    v_hgb = eval_excess_loads(m_hgb.predict, "causal")

    recent_mask = np.concatenate([np.arange(N_DAYS_REF) >= (N_DAYS_REF - 1096) for _ in sids])
    A_rec = np.column_stack([np.ones(int(np.sum(recent_mask))), X_ref_c[recent_mask]])
    b_rec, *_ = linalg.lstsq(A_rec, y_ref[recent_mask])
    v_rec = eval_excess_loads(lambda X: np.column_stack([np.ones(len(X)), X]) @ b_rec, "causal")

    # Wrong rivals: under-pruning (keeping Z1, Z2 -> understates D_amb_i by ~55%)
    A_a = np.column_stack([np.ones(len(X_ref_a)), X_ref_a])
    b_all, *_ = linalg.lstsq(A_a, y_ref)
    w_ols_all = eval_excess_loads(lambda X: np.column_stack([np.ones(len(X)), X]) @ b_all, "all")

    m_hgb_all = HistGradientBoostingRegressor(max_iter=150, max_depth=5, learning_rate=0.06, random_state=42).fit(X_ref_a, y_ref)
    w_hgb_all = eval_excess_loads(m_hgb_all.predict, "all")

    # One-fact shortcut: drop only Z1 (highest correlation sonde), keeping Z2!
    A_d1 = np.column_stack([np.ones(len(X_ref_d1)), X_ref_d1])
    b_d1, *_ = linalg.lstsq(A_d1, y_ref)
    w_drop_z1 = eval_excess_loads(lambda X: np.column_stack([np.ones(len(X)), X]) @ b_d1, "drop_z1_only")

    # Hedge: average of full-feature OLS and partial drop-Z1
    w_hedge = {f: 0.5 * (w_ols_all[f] + w_drop_z1[f]) for f in FACILITIES}

    # Over-pruning / Direct unadjusted difference: raw audit mean minus raw reference mean (OVERSTATES D_amb_i by ~55%!)
    ref_mean_y = float(np.mean(y_ref))
    w_raw = {f: float(np.mean(data["audit"][f]["y"]) - ref_mean_y) * S1_AUDIT_TRUE[f]["q_gl_yr"] * 0.001 for f in FACILITIES}

    truth = {f: S1_AUDIT_TRUE[f]["delta_ugl"] * S1_AUDIT_TRUE[f]["q_gl_yr"] * 0.001 for f in FACILITIES}

    return dict(
        truth=truth,
        golden=v_ols,
        variants=dict(ols=v_ols, ridge=v_ridge, huber=v_huber, gam_spline=v_gam, hgb_causal=v_hgb, recent_3yr=v_rec),
        wrong=dict(ols_all=w_ols_all, hgb_all=w_hgb_all, drop_z1_only=w_drop_z1, hedge=w_hedge, raw_diff=w_raw),
        diag=dict(
            cv5_all=cv5_all, cv5_causal=cv5_causal,
            gcv_all=gcv_all, gcv_causal=gcv_causal,
            f_all=float(f_all), p_all=float(p_all),
            f_causal=float(f_c), p_causal=float(p_c),
            f_drop_z1=float(f_d1),
            st_rms_all=float(np.sqrt(np.mean(np.square(st_means_all)))),
            st_rms_causal=float(np.sqrt(np.mean(np.square(st_means_c)))),
            st_rms_drop_z1=float(np.sqrt(np.mean(np.square(st_means_d1)))),
            t_y_to_z1=t_y_to_z1, t_y_to_z2=t_y_to_z2,
            t_z1_to_y=t_z1_to_y, t_z2_to_y=t_z2_to_y,
        ),
    )


# =============================================================================
# STEP 2: GENERATE & SOLVE (PROXIMAL DOUBLE NEGATIVE-CONTROL BRIDGE)
# =============================================================================
def s2_simulate(rng: np.random.Generator) -> dict:
    """Simulate 5 facilities' disjoint 8-year shift operations + perimeter seepage + W + Z."""
    out = {}
    for fac in FACILITIES:
        p = S2_TRUE[fac]
        n = N_SHIFTS_S2
        t = np.arange(n, dtype=float)
        # Southern Hemisphere seasonality: summer peak mid-Jan (~shift 30), winter trough mid-Jul
        seas = np.cos(2.0 * math.pi * (t - 30.0) / 730.5)
        x1 = 0.65 + np.log1p(np.exp(_ar1(rng, n, 0.45, 3.85, 1.55)))  # wind_speed_ms (smoothly > 0.65)
        x2 = _ar1(rng, n, 0.70, 17.5, 2.8) + 6.8 * seas               # ambient_temp_c (summer Jan peak)
        x3 = _ar1(rng, n, 0.60, 1013.0, 6.5)                          # barometric_hpa
        u = rng.normal(0.0, 1.0, size=n)                              # unmeasured regional stagnation U

        # Exposure negative control Z: day-ahead regional market dispatch (MW) - confounded with U!
        z = 135.0 + p["lam_z"] * u + 1.8 * (x2 - 17.5) + rng.normal(0.0, p["sd_z"], size=n)
        # Actual facility throughput A (tonnes/shift): driven by Z (+g_za) and throttled by stagnation (-kappa_u * U)
        a_raw = p["a_bar"] - p["kappa_u"] * u + p["g_za"] * (z - 135.0) + 0.5 * (x2 - 17.5) + rng.normal(0.0, p["sd_a"], size=n)
        a = 18.0 + 3.0 * np.log1p(np.exp(np.clip((a_raw - 18.0) / 3.0, -30.0, 60.0)))
        # Outcome negative control W: dissolved silica (mg/L) - strictly positive (> 6 mg/L everywhere)
        w = 34.0 + p["lam_w"] * u + 0.40 * (x1 - 4.5) + rng.normal(0.0, p["sd_w"], size=n)
        # Perimeter compliance seepage load Y (kg/shift) - strictly positive (> 6 kg/shift everywhere)
        y = (
            32.0 + p["beta"] * a + p["lam_y"] * u
            + 1.65 * (x1 - 4.5) + 0.55 * (x2 - 17.5) - 0.65 * (x3 - 1013.0)
            + rng.normal(0.0, p["sd_y"], size=n)
        )
        out[fac] = dict(x1=x1, x2=x2, x3=x3, a=a, w=w, z=z, y=y)
    return out


def s2_fit_and_eval(data: dict) -> dict:
    """Estimate annual operational fugitive load F_0_i (t/yr) via Proximal Bridge variants vs wrong controls."""
    v_p2sls, v_pgmm, v_tipw, v_draipw, v_pquad = {}, {}, {}, {}, {}
    w_ols_no_w, w_ols_wz, w_hgb_wz, w_naive_2sls, w_diff_w = {}, {}, {}, {}, {}
    diag = {}
    truth = {}

    for fac in FACILITIES:
        d = data[fac]
        n = len(d["y"])
        X = np.column_stack([d["x1"], d["x2"], d["x3"]])
        a, w, z, y = d["a"], d["w"], d["z"], d["y"]
        a_mean = float(np.mean(a))
        scale_yr = a_mean * SHIFTS_PER_YR / 1000.0
        truth[fac] = S2_TRUE[fac]["beta"] * S2_TRUE[fac]["a_bar"] * SHIFTS_PER_YR / 1000.0

        # 1. Proximal 2SLS (Golden): Stage 1 W ~ 1 + A + X + Z; Stage 2 Y ~ 1 + A + X + W_hat
        Z_mat = np.column_stack([np.ones(n), a, X, z])
        D_mat = np.column_stack([np.ones(n), a, X, w])
        b_p2sls = linalg.solve(Z_mat.T @ D_mat, Z_mat.T @ y)
        v_p2sls[fac] = float(b_p2sls[1]) * scale_yr

        # 2. Over-identified Proximal GMM using Z, Z^2, and Z*X1 as instruments for W
        zc = z - np.mean(z)
        x1c = d["x1"] - np.mean(d["x1"])
        Z_over = np.column_stack([np.ones(n), a, X, z, zc**2, zc * x1c])
        Pz_D = Z_over @ linalg.solve(Z_over.T @ Z_over, Z_over.T @ D_mat)
        b_gmm1 = linalg.solve(Pz_D.T @ D_mat, Pz_D.T @ y)
        e1 = y - D_mat @ b_gmm1
        Omega = (Z_over.T * (e1**2)) @ Z_over
        W_opt = linalg.inv(Omega)
        ZtD = Z_over.T @ D_mat
        Zty = Z_over.T @ y
        b_pgmm = linalg.solve(ZtD.T @ W_opt @ ZtD, ZtD.T @ W_opt @ Zty)
        v_pgmm[fac] = float(b_pgmm[1]) * scale_yr

        # 3. Dual Treatment-Bridge Weighting (FWL residualize X, build q = a_p + theta*z_p orthogonal to w_p)
        Ax_m = np.column_stack([np.ones(n), X])
        def resid_x(v):
            return v - Ax_m @ linalg.lstsq(Ax_m, v)[0]
        ap, wp, zp, yp = resid_x(a), resid_x(w), resid_x(z), resid_x(y)
        theta_q = -float(np.dot(ap, wp)) / float(np.dot(zp, wp))
        q_bridge = ap + theta_q * zp
        beta_tipw = float(np.dot(q_bridge, yp)) / float(np.dot(q_bridge, ap))
        v_tipw[fac] = beta_tipw * scale_yr

        # 4. 2-Fold Cross-Fitted Doubly-Robust Proximal AIPW
        half = n // 2
        betas_dr = []
        for s_tr, s_te in [(slice(0, half), slice(half, n)), (slice(half, n), slice(0, half))]:
            b_h = linalg.solve(Z_mat[s_tr].T @ D_mat[s_tr], Z_mat[s_tr].T @ y[s_tr])
            th_tr = -float(np.dot(ap[s_tr], wp[s_tr])) / float(np.dot(zp[s_tr], wp[s_tr]))
            q_te = ap[s_te] + th_tr * zp[s_te]
            resid_te = y[s_te] - D_mat[s_te] @ b_h
            betas_dr.append(float(b_h[1]) + float(np.dot(q_te, resid_te)) / float(np.dot(q_te, ap[s_te])))
        v_draipw[fac] = float(np.mean(betas_dr)) * scale_yr

        # 5. Spline-X Proximal 2SLS (cubic splines on weather covariates X)
        spl = SplineTransformer(n_knots=4, degree=3, include_bias=False)
        Xs = spl.fit_transform(X)
        Zs_m = np.column_stack([np.ones(n), a, Xs, z])
        Ds_m = np.column_stack([np.ones(n), a, Xs, w])
        b_pquad = linalg.solve(Zs_m.T @ Ds_m, Zs_m.T @ y)
        v_pquad[fac] = float(b_pquad[1]) * scale_yr

        # --- WRONG MODELS ---
        # Wrong 1 (Direct unadjusted): OLS Y ~ A + X
        M_now = np.column_stack([np.ones(n), a, X])
        b_now, *_ = linalg.lstsq(M_now, y)
        w_ols_no_w[fac] = float(b_now[1]) * scale_yr

        # Wrong 2 (Tempting Super-Confirmed!): Direct proxy control OLS Y ~ A + X + W + Z
        M_wz = np.column_stack([np.ones(n), a, X, w, z])
        b_wz, *_ = linalg.lstsq(M_wz, y)
        w_ols_wz[fac] = float(b_wz[1]) * scale_yr

        # Wrong 3 (Tempting ML!): HistGBT on (A, X, W, Z)
        m_hgb = HistGradientBoostingRegressor(max_iter=120, max_depth=4, learning_rate=0.06, random_state=42)
        F_wz = np.column_stack([a, X, w, z])
        m_hgb.fit(F_wz, y)
        F_plus = F_wz.copy(); F_plus[:, 0] += 10.0
        F_minus = F_wz.copy(); F_minus[:, 0] -= 10.0
        beta_hgb = float(np.mean(m_hgb.predict(F_plus) - m_hgb.predict(F_minus)) / 20.0)
        w_hgb_wz[fac] = beta_hgb * scale_yr

        # Wrong 4 (One-fact shortcut & sides.over!): Naive 2SLS using Z as IV for A! (Positive strong first stage, ~+200% overstatement!)
        Z_iv = np.column_stack([np.ones(n), z, X])
        A_iv = np.column_stack([np.ones(n), a, X])
        b_iv = linalg.solve(Z_iv.T @ A_iv, Z_iv.T @ y)
        w_naive_2sls[fac] = float(b_iv[1]) * scale_yr

        # Wrong 5: Direct OLS Y ~ A + X + W (dropping Z)
        b_wonly, *_ = linalg.lstsq(D_mat, y)
        w_diff_w[fac] = float(b_wonly[1]) * scale_yr

        # Diagnostics
        e_wz = y - M_wz @ b_wz
        r2_wz = 1.0 - float(np.var(e_wz) / np.var(y))
        s2_wz = float(np.sum(e_wz**2)) / (n - M_wz.shape[1])
        se_wz = np.sqrt(np.diag(s2_wz * linalg.inv(M_wz.T @ M_wz)))
        t_z_spurious = float(b_wz[-1] / se_wz[-1])

        b_fs, *_ = linalg.lstsq(Z_mat, w)
        e_fs = w - Z_mat @ b_fs
        s2_fs = float(np.sum(e_fs**2)) / (n - Z_mat.shape[1])
        se_fs = np.sqrt(np.diag(s2_fs * linalg.inv(Z_mat.T @ Z_mat)))
        t_z_on_w = float(b_fs[-1] / se_fs[-1])
        f_first_stage = t_z_on_w**2

        # Naive IV first-stage F(A ~ Z | X)
        b_iva, *_ = linalg.lstsq(Z_iv, a)
        e_iva = a - Z_iv @ b_iva
        s2_iva = float(np.sum(e_iva**2)) / (n - Z_iv.shape[1])
        se_iva = np.sqrt(np.diag(s2_iva * linalg.inv(Z_iv.T @ Z_iv)))
        t_iv_fs = float(b_iva[1] / se_iva[1])

        e_p2 = y - D_mat @ b_p2sls
        t_orth_p2 = float(np.dot(e_p2, zp) / (np.std(e_p2) * np.linalg.norm(zp)))
        e_wo = y - D_mat @ b_wonly
        t_orth_wo = float(np.dot(e_wo, zp) / (np.std(e_wo) * np.linalg.norm(zp)))

        diag[fac] = dict(
            r2_direct_wz=r2_wz,
            t_z_spurious_direct=t_z_spurious,
            t_z_on_w_excl_fail=t_z_on_w,
            first_stage_F_w_on_z=f_first_stage,
            naive_iv_first_stage_t=t_iv_fs,
            t_orth_proximal=abs(t_orth_p2),
            t_orth_direct_w=abs(t_orth_wo),
        )

    return dict(
        truth=truth,
        golden=v_p2sls,
        variants=dict(p2sls=v_p2sls, pgmm=v_pgmm, tipw=v_tipw, draipw=v_draipw, pspline=v_pquad),
        wrong=dict(ols_wz=w_ols_wz, hgb_wz=w_hgb_wz, ols_w_only=w_diff_w, ols_no_w=w_ols_no_w, naive_2sls=w_naive_2sls),
        diag=diag,
    )


# =============================================================================
# STEP 3: GENERATE & SOLVE (ROBINS G-FORMULA / SEQUENTIAL IPTW MSM)
# =============================================================================
def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -20.0, 20.0)))


def s3_simulate(rng: np.random.Generator) -> dict:
    """Simulate 5 facilities x 1,600 4-week surge mitigation episodes with pure collider-confounder feedback (delta=0)."""
    out = {}
    for fac in FACILITIES:
        p = S3_TRUE[fac]
        n = N_EPISODES_S3
        c0 = rng.normal(0.0, 1.0, size=n)
        u = rng.normal(0.0, 1.0, size=n)

        L = np.zeros((n, 4))
        A = np.zeros((n, 4), dtype=int)
        for t in range(4):
            if t == 0:
                L[:, t] = 40.0 + 5.0 * c0 + p["gamma_u_l"] * u + rng.normal(0.0, p["sd_l"], size=n)
                prob = _sigmoid(-0.18 + 0.024 * (L[:, t] - 40.0) + 0.14 * c0)
            else:
                L[:, t] = (
                    40.0 + 3.5 * c0 + p["gamma_u_l"] * u
                    + p["alpha_a_l"] * A[:, t - 1]
                    + 0.12 * (L[:, t - 1] - 40.0)
                    + rng.normal(0.0, p["sd_l"], size=n)
                )
                prob = _sigmoid(0.04 + 0.026 * (L[:, t] - 40.0) + 0.16 * A[:, t - 1])
            A[:, t] = (rng.uniform(0.0, 1.0, size=n) < prob).astype(int)

        # Final breakthrough escape fraction Y (%) with delta = 0 (ZERO direct causal effect of L_t on Y!)
        y = np.clip(
            p["mu0"] - p["psi"] * np.sum(A, axis=1) + p["phi_u_y"] * u + 2.5 * c0 + rng.normal(0.0, p["sd_y"], size=n),
            1.0, 99.5,
        )
        out[fac] = dict(c0=c0, L=L, A=A, y=y)
    return out


def s3_fit_and_eval(data: dict) -> dict:
    """Estimate expected continuous-protocol residual escape r_res_i (%) via 5 Robins g-methods vs wrong models."""
    v_ice_lin, v_ice_quad, v_iptw, v_ltmle, v_snmm = {}, {}, {}, {}, {}
    w_unadj, w_reg_l, w_hgb_l, w_base_ipw, w_drop_l4, w_over_pin_l = {}, {}, {}, {}, {}, {}
    diag = {}
    truth = {}

    for fac in FACILITIES:
        d = data[fac]
        c0, L, A, y = d["c0"], d["L"], d["A"], d["y"]
        n = len(y)
        truth[fac] = S3_TRUE[fac]["mu0"] - 4.0 * S3_TRUE[fac]["psi"]

        # 1 & 2. Bang-Robins Iterated Conditional Expectations (ICE) G-Formula (Linear & Quadratic)
        def run_ice(quad: bool = False) -> float:
            Q = y.copy()
            for t in (3, 2, 1, 0):
                cols = [np.ones(n), c0]
                for k in range(t + 1):
                    cols.append(L[:, k])
                    cols.append(A[:, k].astype(float))
                    if quad:
                        cols.append((L[:, k] - 40.0) ** 2)
                X_t = np.column_stack(cols)
                b, *_ = linalg.lstsq(X_t, Q)
                X_set = X_t.copy()
                stride = 3 if quad else 2
                col_a_t = 2 + t * stride + 1
                X_set[:, col_a_t] = 1.0
                Q = X_set @ b
            return float(np.mean(Q))

        v_ice_lin[fac] = run_ice(quad=False)
        v_ice_quad[fac] = run_ice(quad=True)

        # Sequential treatment propensities P(A_t = 1 | A_{<t}, L_{<=t}, C_0) and C0-stabilized numerator
        p_hat = np.zeros((n, 4))
        p_num = np.zeros((n, 4))
        for t in range(4):
            feats = [c0]
            for k in range(t + 1):
                feats.append(L[:, k])
                if k < t:
                    feats.append(A[:, k].astype(float))
            Xt = np.column_stack(feats)
            clf = LogisticRegression(max_iter=500).fit(Xt, A[:, t])
            p_hat[:, t] = np.clip(clf.predict_proba(Xt)[:, 1], 0.01, 0.99)
            num_feats = [c0] + ([A[:, :t]] if t > 0 else [])
            Xn = np.column_stack(num_feats)
            clf_n = LogisticRegression(max_iter=500).fit(Xn, A[:, t])
            p_num[:, t] = np.clip(clf_n.predict_proba(Xn)[:, 1], 0.01, 0.99)

        # 3. C0-Stabilized Sequential IPTW Marginal Structural Model (MSM): weighted Y ~ 1 + C_0 + sum(A_t)
        sw = np.ones(n)
        for t in range(4):
            pt = np.where(A[:, t] == 1, p_hat[:, t], 1.0 - p_hat[:, t])
            pn = np.where(A[:, t] == 1, p_num[:, t], 1.0 - p_num[:, t])
            sw *= pn / pt
        A_sum = np.sum(A, axis=1).astype(float)
        M_msm = np.column_stack([np.ones(n), c0, A_sum])
        b_msm, *_ = linalg.lstsq(M_msm * np.sqrt(sw)[:, None], y * np.sqrt(sw))
        v_iptw[fac] = float(b_msm[0] + b_msm[1] * float(np.mean(c0)) + 4.0 * b_msm[2])

        # 4. Doubly-Robust Sequential Bang-Robins AIPW
        Q_hat = [None] * 5
        Q_hat[4] = y.copy()
        Q_set_arr = [None] * 4
        Q_obs_arr = [None] * 4
        for t in (3, 2, 1, 0):
            cols = [np.ones(n), c0]
            for k in range(t + 1):
                cols.append(L[:, k]); cols.append(A[:, k].astype(float))
            Xt = np.column_stack(cols)
            b, *_ = linalg.lstsq(Xt, Q_hat[t + 1])
            Q_obs_arr[t] = Xt @ b
            X_set = Xt.copy(); X_set[:, 2 + 2 * t + 1] = 1.0
            Q_set_arr[t] = X_set @ b
            Q_hat[t] = Q_set_arr[t]
        dr_term = Q_set_arr[0].copy()
        for t in range(4):
            ind_t = np.all(A[:, : t + 1] == 1, axis=1).astype(float)
            g_t = np.prod(p_hat[:, : t + 1], axis=1)
            next_q = y if t == 3 else Q_set_arr[t + 1]
            dr_term += (ind_t / np.maximum(g_t, 0.01)) * (next_q - Q_obs_arr[t])
        v_ltmle[fac] = float(np.mean(dr_term))

        # 5. Robins Structural Nested Mean Model (SNMM) G-Estimation
        Y_blip = y.copy()
        psis = np.zeros(4)
        for t in (3, 2, 1, 0):
            h_cols = [np.ones(n), c0]
            for k in range(t + 1):
                h_cols.append(L[:, k])
                if k < t:
                    h_cols.append(A[:, k].astype(float))
            Ht = np.column_stack(h_cols)
            y_res = Y_blip - Ht @ linalg.lstsq(Ht, Y_blip)[0]
            a_cent = A[:, t] - p_hat[:, t]
            psis[t] = float(np.dot(a_cent, y_res) / np.dot(a_cent, A[:, t]))
            Y_blip = Y_blip - psis[t] * A[:, t]
        v_snmm[fac] = float(np.mean(Y_blip) + np.sum(psis))

        # --- WRONG MODELS ---
        # Wrong 1 (Direct unadjusted): mean among episodes with A = (1,1,1,1)
        all1 = np.all(A == 1, axis=1)
        w_unadj[fac] = float(np.mean(y[all1])) if np.any(all1) else float(np.mean(y))

        # Wrong 2 (Tempting Super-Confirmed!): Standard L_t-conditioned OLS Y ~ C_0 + A_0..A_3 + L_0..L_3
        M_full = np.column_stack([np.ones(n), c0, A.astype(float), L])
        b_full, *_ = linalg.lstsq(M_full, y)
        M_all1 = M_full.copy(); M_all1[:, 2:6] = 1.0
        w_reg_l[fac] = float(np.mean(M_all1 @ b_full))

        # Wrong 3 (Tempting ML!): HistGBT on (C_0, A_0..A_3, L_0..L_3), marginal standardization fixing observed L!
        F_full = np.column_stack([c0, A.astype(float), L])
        m_hgb = HistGradientBoostingRegressor(max_iter=120, max_depth=4, learning_rate=0.06, random_state=42).fit(F_full, y)
        F_all1 = F_full.copy(); F_all1[:, 1:5] = 1.0
        w_hgb_l[fac] = float(np.mean(m_hgb.predict(F_all1)))

        # Wrong 4 (One-fact shortcut): Baseline-only IPW (adjusting only for C_0, L_1, ignoring L_2..L_4!)
        clf_b = LogisticRegression(max_iter=500).fit(np.column_stack([c0, L[:, 0]]), all1.astype(int))
        p_b = np.clip(clf_b.predict_proba(np.column_stack([c0, L[:, 0]]))[:, 1], 0.02, 0.98)
        w_b = all1.astype(float) / p_b
        w_base_ipw[fac] = float(np.sum(w_b * y) / np.sum(w_b))

        # Wrong 5 (Generous partial fix): Drop only L_4 while keeping L_1, L_2, L_3
        M_dl4 = np.column_stack([np.ones(n), c0, A.astype(float), L[:, :3]])
        b_dl4, *_ = linalg.lstsq(M_dl4, y)
        M_dl4_1 = M_dl4.copy(); M_dl4_1[:, 2:6] = 1.0
        w_drop_l4[fac] = float(np.mean(M_dl4_1 @ b_dl4))

        # Wrong 6 (sides.over): Over-correcting by setting A=(1,1,1,1) AND pinning all L_1..L_4 to controlled low-surge Q15!
        M_over = M_full.copy()
        M_over[:, 2:6] = 1.0
        for k in range(4):
            M_over[:, 6 + k] = float(np.percentile(L[:, k], 15))
        w_over_pin_l[fac] = float(np.mean(M_over @ b_full))

        e_f = y - M_full @ b_full
        r2_full = 1.0 - float(np.var(e_f) / np.var(y))
        M_fb = np.column_stack([np.ones(n), c0, L[:, 0], A[:, 0].astype(float)])
        b_fb, *_ = linalg.lstsq(M_fb, L[:, 1])
        e_fb = L[:, 1] - M_fb @ b_fb
        se_fb = np.sqrt(np.diag((float(np.sum(e_fb**2)) / (n - 4)) * linalg.inv(M_fb.T @ M_fb)))
        t_a1_to_l2 = float(b_fb[3] / se_fb[3])
        diag[fac] = dict(
            r2_cond_l=r2_full,
            t_a1_to_l2=t_a1_to_l2,
            b_a1_cond_l=float(b_full[2]),
            b_a4_cond_l=float(b_full[5]),
            snmm_psi_mean=float(np.mean(psis)),
            n_all1=int(np.sum(all1)),
        )

    return dict(
        truth=truth,
        golden=v_ice_lin,
        variants=dict(ice_lin=v_ice_lin, ice_quad=v_ice_quad, iptw_msm=v_iptw, dr_aipw=v_ltmle, snmm_g=v_snmm),
        wrong=dict(
            reg_cond_l=w_reg_l, hgb_cond_l=w_hgb_l, base_ipw=w_base_ipw,
            drop_l4=w_drop_l4, unadj=w_unadj, over_pin_l=w_over_pin_l,
        ),
        diag=diag,
    )


def build_core_spec(seed: int = SEED, verbose: bool = True) -> dict:
    rng = np.random.default_rng(seed)
    d1_raw = s1_simulate(rng)
    d2_raw = s2_simulate(rng)
    d3_raw = s3_simulate(rng)

    r1 = s1_fit_and_eval(d1_raw)
    r2 = s2_fit_and_eval(d2_raw)
    r3 = s3_fit_and_eval(d3_raw)

    v1, v2, v3 = r1["variants"], r2["variants"], r3["variants"]
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    w1, w2, w3 = r1["wrong"], r2["wrong"], r3["wrong"]

    family_map = {
        "V01_golden_base":     (g1, g2, g3),
        "V02_s1_ridge":        (v1["ridge"], g2, g3),
        "V03_s1_huber":        (v1["huber"], g2, g3),
        "V04_s1_gam_spline":   (v1["gam_spline"], g2, g3),
        "V05_s1_hgb_causal":   (v1["hgb_causal"], g2, g3),
        "V06_s1_recent_3yr":   (v1["recent_3yr"], g2, g3),
        "V07_s2_prox_gmm":     (g1, v2["pgmm"], g3),
        "V08_s2_treat_bridge": (g1, v2["tipw"], g3),
        "V09_s2_dr_aipw":      (g1, v2["draipw"], g3),
        "V10_s2_spline_p2sls": (g1, v2["pspline"], g3),
        "V11_s3_ice_quad":     (g1, g2, v3["ice_quad"]),
        "V12_s3_iptw_msm":     (g1, g2, v3["iptw_msm"]),
        "V13_s3_dr_aipw":      (g1, g2, v3["dr_aipw"]),
        "V14_s3_snmm_g":       (g1, g2, v3["snmm_g"]),
        "V15_combo_alt_a":     (v1["gam_spline"], v2["pgmm"], v3["snmm_g"]),
        "V16_combo_alt_b":     (v1["huber"], v2["draipw"], v3["dr_aipw"]),
    }

    c_truth = facility_curtailment_map(r1["truth"], r2["truth"], r3["truth"])
    c_golden = facility_curtailment_map(g1, g2, g3)
    c_fam_list = [facility_curtailment_map(*tr) for tr in family_map.values()]
    c_direct = facility_curtailment_map(w1["raw_diff"], w2["ols_no_w"], w3["unadj"])
    c_rigorous = facility_curtailment_map(w1["hgb_all"], w2["hgb_wz"], w3["hgb_cond_l"])

    # Full 2^3 - 1 lattice (every subset of stumps lost)
    lat_triples = {
        "S1":       (w1["ols_all"], g2, g3),
        "S2":       (g1, w2["ols_wz"], g3),
        "S3":       (g1, g2, w3["reg_cond_l"]),
        "S1+S2":    (w1["ols_all"], w2["ols_wz"], g3),
        "S1+S3":    (w1["ols_all"], g2, w3["reg_cond_l"]),
        "S2+S3":    (g1, w2["ols_wz"], w3["reg_cond_l"]),
        "S1+S2+S3": (w1["ols_all"], w2["ols_wz"], w3["reg_cond_l"]),
    }
    lattice = {k: facility_curtailment_map(*tr) for k, tr in lat_triples.items()}

    # Four realistic frontier run routes
    rr_triples = {
        "generous":   (w1["hgb_all"], w2["ols_wz"], w3["drop_l4"]),
        "calibrated": (w1["ols_all"], w2["hgb_wz"], w3["hgb_cond_l"]),
        "hedge":      (w1["hedge"], w2["ols_w_only"], w3["base_ipw"]),
        "cutoff":     (w1["raw_diff"], w2["ols_no_w"], w3["unadj"]),
    }
    run_routes = {k: facility_curtailment_map(*tr) for k, tr in rr_triples.items()}

    # Members dict (all 5 audited facilities!)
    members = {}
    for f in FACILITIES:
        members[f] = {
            "lines": list(NOTCH_LINES),
            "truth": c_truth[f],
            "golden": c_golden[f],
            "family": [cm[f] for cm in c_fam_list],
            "routes": {
                "direct": c_direct[f],
                "rigorous": c_rigorous[f],
            },
        }

    # Graded figures list: 15 independent step figures (5 facilities per step, 25 pts / 5 = 5 pts each; max item = 5 < 20!)
    figures: List[dict] = []
    for f in FACILITIES:
        tag = FAC_TAGS[f]
        figures.append({
            "id": f"F1_{tag}",
            "step": "Step1",
            "weight": 1.0,
            "golden": g1[f],
            "family": [tr[0][f] for tr in family_map.values()],
            "lattice": {k: tr[0][f] for k, tr in lat_triples.items()},
            "routes": {
                "direct": w1["raw_diff"][f],
                "rigorous": w1["hgb_all"][f],
                **{rk: rr_triples[rk][0][f] for rk in rr_triples},
            },
        })
        figures.append({
            "id": f"F2_{tag}",
            "step": "Step2",
            "weight": 1.0,
            "golden": g2[f],
            "family": [tr[1][f] for tr in family_map.values()],
            "lattice": {k: tr[1][f] for k, tr in lat_triples.items()},
            "routes": {
                "direct": w2["ols_no_w"][f],
                "rigorous": w2["hgb_wz"][f],
                **{rk: rr_triples[rk][1][f] for rk in rr_triples},
            },
        })
        figures.append({
            "id": f"F3_{tag}",
            "step": "Step3",
            "weight": 1.0,
            "golden": g3[f],
            "family": [tr[2][f] for tr in family_map.values()],
            "lattice": {k: tr[2][f] for k, tr in lat_triples.items()},
            "routes": {
                "direct": w3["unadj"][f],
                "rigorous": w3["hgb_cond_l"][f],
                **{rk: rr_triples[rk][2][f] for rk in rr_triples},
            },
        })

    # Falsification check (observes_target=False):
    # Combined cross-station reference residual RMS (Step 1) + mean dispatch-orthogonality |t| * 0.05 (Step 2), truth = 0.0
    ref_s1_g = r1["diag"]["st_rms_causal"]
    ref_s1_all = r1["diag"]["st_rms_all"]
    ref_s1_d1 = r1["diag"]["st_rms_drop_z1"]
    ref_s2_p2 = float(np.mean([r2["diag"][f]["t_orth_proximal"] for f in FACILITIES])) * 0.05
    ref_s2_dir = float(np.mean([r2["diag"][f]["t_orth_direct_w"] for f in FACILITIES])) * 0.05

    spec = {
        "task": "task2",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "Step1": {
                "title": "Diffuse ambient excess load via invariant causal baseline pruning",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "Unmitigated operational fugitive load via proximal double negative-control bridge",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "Continuous surge-mitigation residual escape via Robins sequential g-identification",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Burrinjuck Reach",
                "said_out_loud": (
                    "Routine downstream conductivity and optical absorbance telemetry react causally to "
                    "dissolved catchment concentration rather than driving it, so only the subset of "
                    "hydrologic predictors invariant across reference stations identifies natural background."
                ),
                "steps_left": 4,
                "precedents": ["L03", "L04", "N02"],
                "sides": {
                    "over": facility_curtailment_map(w1["raw_diff"], g2, g3),
                },
                "one_fact_shortcut": {
                    "members": facility_curtailment_map(w1["drop_z1_only"], g2, g3),
                    "figures": {f"F1_{FAC_TAGS[f]}": w1["drop_z1_only"][f] for f in FACILITIES},
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Wagga Alluvium",
                "said_out_loud": (
                    "Unmeasured stagnation confounds throughput and perimeter load while upgradient silica "
                    "and day-ahead dispatch act as noisy dual proxies rather than a direct control or valid instrument."
                ),
                "steps_left": 4,
                "precedents": ["L01", "L05", "N03"],
                "sides": {
                    "over": facility_curtailment_map(g1, w2["naive_2sls"], g3),
                },
                "one_fact_shortcut": {
                    "members": facility_curtailment_map(g1, w2["naive_2sls"], g3),
                    "figures": {f"F2_{FAC_TAGS[f]}": w2["naive_2sls"][f] for f in FACILITIES},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "Lachlan Bend",
                "said_out_loud": (
                    "Weekly telemetry readings during surge episodes are affected by prior mitigation and "
                    "unobserved surge severity simultaneously, so conditioning on them introduces collider bias."
                ),
                "steps_left": 4,
                "precedents": ["L01", "L07", "N06"],
                "sides": {
                    "over": facility_curtailment_map(g1, g2, w3["over_pin_l"]),
                },
                "one_fact_shortcut": {
                    "members": facility_curtailment_map(g1, g2, w3["base_ipw"]),
                    "figures": {f"F3_{FAC_TAGS[f]}": w3["base_ipw"][f] for f in FACILITIES},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": (
                "Cross-station reference residual invariance RMS (ug/L) on the 12 healthy catchments plus "
                "proximal dispatch-residual orthogonality index across the 5 perimeter shift series"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": ref_s1_g + ref_s2_p2,
            "rivals": {
                "direct": ref_s1_all + ref_s2_dir,
                "rigorous": ref_s1_all + ref_s2_dir,
                "drop_z1_only": ref_s1_d1 + ref_s2_p2,
                "direct_w_only": ref_s1_g + ref_s2_dir,
            },
        },
        "run_routes": run_routes,
        "figures": figures,
    }

    if verbose:
        print("=== ARCH 6 DIAGNOSTIC SUMMARY ===")
        print(f"Step 1 (ICP): D_amb sum golden={sum(g1.values()):.2f} t/yr vs OLS_all={sum(w1['ols_all'].values()):.2f}, "
              f"HGB_all={sum(w1['hgb_all'].values()):.2f}, drop_z1={sum(w1['drop_z1_only'].values()):.2f}, raw_over={sum(w1['raw_diff'].values()):.2f}")
        print(f"  5-fold CV RMSE: all={r1['diag']['cv5_all']:.3f} vs causal={r1['diag']['cv5_causal']:.3f} | "
              f"GroupKFold CV: all={r1['diag']['gcv_all']:.3f} vs causal={r1['diag']['gcv_causal']:.3f}")
        print(f"  Station ANOVA F: all={r1['diag']['f_all']:.1f} (p={r1['diag']['p_all']:.2e}) vs "
              f"causal={r1['diag']['f_causal']:.2f} (p={r1['diag']['p_causal']:.3f})")
        print(f"  Temporal lag t: Y->Z1={r1['diag']['t_y_to_z1']:+.1f}, Y->Z2={r1['diag']['t_y_to_z2']:+.1f} vs "
              f"Z1->Y={r1['diag']['t_z1_to_y']:+.2f}, Z2->Y={r1['diag']['t_z2_to_y']:+.2f}")
        print(f"Step 2 (Proximal): F_0 sum golden={sum(g2.values()):.2f} t/yr vs OLS_WZ={sum(w2['ols_wz'].values()):.2f}, "
              f"HGB_WZ={sum(w2['hgb_wz'].values()):.2f}, Naive_2SLS={sum(w2['naive_2sls'].values()):.2f}")
        d2m = r2["diag"][FACILITIES[0]]
        print(f"  {FACILITIES[0]}: R2_WZ={d2m['r2_direct_wz']:.3f}, t_Z_spur={d2m['t_z_spurious_direct']:+.1f}, "
              f"t_Z_on_W={d2m['t_z_on_w_excl_fail']:+.1f}, F_fs={d2m['first_stage_F_w_on_z']:.1f}, naive_iv_fs_t={d2m['naive_iv_first_stage_t']:+.1f}")
        print(f"Step 3 (Robins): r_res mean golden={np.mean(list(g3.values())):.2f}% vs Reg_L={np.mean(list(w3['reg_cond_l'].values())):.2f}%, "
              f"HGB_L={np.mean(list(w3['hgb_cond_l'].values())):.2f}%, BaseIPW={np.mean(list(w3['base_ipw'].values())):.2f}%, OverPinL={np.mean(list(w3['over_pin_l'].values())):.2f}%")
        d3m = r3["diag"][FACILITIES[0]]
        print(f"  {FACILITIES[0]}: R2_condL={d3m['r2_cond_l']:.3f}, t(A1->L2)={d3m['t_a1_to_l2']:+.1f}, "
              f"b_A1_condL={d3m['b_a1_cond_l']:.2f} vs b_A4_condL={d3m['b_a4_cond_l']:.2f}")
        print("Per-facility curtailment schedule (truth / golden / [fam min, max] / reflex S1+S2+S3):")
        for f in FACILITIES:
            fvals = members[f]["family"]
            print(f"  {f:18s}: truth={c_truth[f]:5.2f}% ({curtailment_notch_label(c_truth[f]):15s}) | "
                  f"golden={c_golden[f]:5.2f}% ({curtailment_notch_label(c_golden[f]):15s}) | "
                  f"fam=[{min(fvals):5.2f}%, {max(fvals):5.2f}%] | "
                  f"reflex={lattice['S1+S2+S3'][f]:6.2f}% ({curtailment_notch_label(lattice['S1+S2+S3'][f])})")
        print("Lattice calls across all 7 drop subsets:")
        for k in sorted(lattice):
            lbls = [curtailment_notch_label(lattice[k][f]).replace(" Cap", "") for f in FACILITIES]
            print(f"  {k:10s}: {lbls}")
        print()

    return dict(spec=spec, r1=r1, r2=r2, r3=r3, family_map=family_map)


if __name__ == "__main__":
    out = build_core_spec(SEED, verbose=True)
    rc = corelib.run(out["spec"])
    # Cross-seed invariance check across 5 independent seeds
    if rc == 0:
        g_call = corelib._calls(out["spec"], {f: out["spec"]["members"][f]["golden"] for f in FACILITIES})
        seed_ok = True
        print("\n=== CROSS-SEED INVARIANCE CHECK (5 SEEDS) ===")
        for sd in (SEED, 20270101, 20270202, 20270303, 20270404):
            o_s = build_core_spec(sd, verbose=False)
            c_s = corelib._calls(o_s["spec"], {f: o_s["spec"]["members"][f]["golden"] for f in FACILITIES})
            lbls = [curtailment_notch_label(o_s["spec"]["members"][f]["golden"]).replace(" Cap", "") for f in FACILITIES]
            match = (c_s == g_call)
            seed_ok = seed_ok and match
            print(f"  seed={sd}: {lbls}  match={match}")
        print(f"Cross-seed invariance: {'PASS' if seed_ok else 'FAIL'}")
        if not seed_ok:
            rc = 1
    sys.exit(rc)
