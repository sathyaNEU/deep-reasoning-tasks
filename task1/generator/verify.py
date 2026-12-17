#!/usr/bin/env python3
"""task1/generator/verify.py: Independent end-to-end verifier reading ONLY target.zip,
vespera_2027_exposure_golden.zip, and golden/ on its own standalone code path (imports
nothing from core.py or build.py). Recomputes every graded figure from raw unzipped files
and verifies exact agreement with golden CSV, golden XLSX, and figures.json."""
import csv
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
QUARTERS = ["2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4", "2026-Q1", "2026-Q2", "2026-Q3", "2026-Q4"]
DIALS = (1.5, 2.0, 2.5, 3.0, 3.5)


def verify_step1(tdir):
    sig = json.load(open(os.path.join(tdir, "signal_universe_2027.json"), encoding="utf-8"))
    sids = [s["sleeve_id"] for s in sig["sleeves"]]
    smap = {s: i for i, s in enumerate(sids)}
    qmap = {q: t for t, q in enumerate(QUARTERS)}
    N, T = len(sids), len(QUARTERS)
    r = np.zeros((N, T))
    x = np.zeros((N, T + 1))
    with open(os.path.join(tdir, "sleeve_carry_returns_2022_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            i, t, sp = smap[row["sleeve_id"]], qmap[row["quarter"]], int(row["subperiod_idx"])
            r[i, t] += 4.0 * (float(row["price_return_bps"]) + float(row["corp_action_div_bps"]))
            if sp == 1:
                x[i, t] = float(row["carry_spread_open"])
            if sp == 8:
                x[i, t + 1] = float(row["carry_spread_close"])

    # Standalone 2-step Arellano-Bond GMM + Amihud-Hurvich augmentation
    dx_lag = np.diff(x[:, :-1], axis=1)
    dx_nxt = np.diff(x[:, 1:], axis=1)
    Z_list, y_list, x_list = [], [], []
    for s in range(T - 1):
        Z_list.append(x[:, :s + 1])
        y_list.append(dx_nxt[:, s])
        x_list.append(dx_lag[:, s])
    m_dim = sum(z.shape[1] for z in Z_list)
    Zy, Zx = np.zeros(m_dim), np.zeros(m_dim)
    W1 = np.zeros((m_dim, m_dim))
    off = np.cumsum([0] + [z.shape[1] for z in Z_list])
    for s in range(T - 1):
        a, b = off[s], off[s + 1]
        Zy[a:b] = Z_list[s].T @ y_list[s]
        Zx[a:b] = Z_list[s].T @ x_list[s]
        W1[a:b, a:b] = 2.0 * (Z_list[s].T @ Z_list[s])
        if s + 1 < T - 1:
            c, d = off[s + 1], off[s + 2]
            cr = -(Z_list[s].T @ Z_list[s + 1])
            W1[a:b, c:d] = cr
            W1[c:d, a:b] = cr.T
    W1i = np.linalg.pinv(W1)
    phi1 = float((Zx @ W1i @ Zy) / (Zx @ W1i @ Zx))
    Gi = np.zeros((N, m_dim))
    for s in range(T - 1):
        a, b = off[s], off[s + 1]
        Gi[:, a:b] = Z_list[s] * (y_list[s] - phi1 * x_list[s])[:, None]
    W2i = np.linalg.pinv(Gi.T @ Gi)
    phi = float((Zx @ W2i @ Zy) / (Zx @ W2i @ Zx))

    x_lag = x[:, :-1]
    v_aug = x[:, 1:] - phi * x_lag
    xm = x_lag - x_lag.mean(axis=1, keepdims=True)
    vm = v_aug - v_aug.mean(axis=1, keepdims=True)
    rm = r - r.mean(axis=1, keepdims=True)
    b_carry = float(np.linalg.lstsq(np.column_stack([xm.ravel(), vm.ravel()]), rm.ravel(), rcond=None)[0][0])
    x_dev = float(sig["portfolio_carry_spread_dev_2026q4"])
    alpha_2027 = float(np.mean(r)) + b_carry * float(np.mean([phi ** h for h in range(4)])) * x_dev
    return b_carry, alpha_2027


def verify_step2(tdir):
    eqs, fx, adv, w27, q27 = [], {}, {}, [], []
    turn = None
    with open(os.path.join(tdir, "broker_fee_schedule.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            eid = row["equity_id"]
            eqs.append(eid)
            fx[eid] = float(row["fx_to_usd"])
            adv[eid] = float(row["adv_20d_usd_m"]) * 1e6
            w27.append(float(row["target_weight_2027"]))
            q27.append(float(row["ref_participation_1x"]))
            turn = float(row["ref_turnover_1x"])
    emap = {e: i for i, e in enumerate(eqs)}
    N = len(eqs)
    w27, q27 = np.array(w27), np.array(q27)

    conn = sqlite3.connect(os.path.join(tdir, "etf_coholding_network.sqlite"))
    W = np.zeros((N, N))
    for s, d, wt in conn.execute("SELECT source_equity_id, peer_equity_id, overlap_weight FROM pairwise_overlap"):
        W[emap[s], emap[d]] = float(wt)
    conn.close()

    rows = list(csv.DictReader(open(os.path.join(tdir, "execution_parent_orders_2023_2026.csv"), encoding="utf-8")))
    waves = sorted({r["rebalance_wave"] for r in rows}, key=lambda w: int(w.split("-W")[1]))
    wmap = {w: m for m, w in enumerate(waves)}
    M = len(waves)
    tot, sz, ss = np.zeros((M, N)), np.zeros((M, N)), np.zeros((M, N))
    for row in rows:
        m, i = wmap[row["rebalance_wave"]], emap[row["equity_id"]]
        nu = float(row["order_notional_local"]) * fx[row["equity_id"]]
        sf = float(row["impl_shortfall"]) * (10000.0 if row["oms_schema_ver"] == "OMS_v2.4" else 1.0)
        tot[m, i] += nu
        sz[m, i] += nu * float(row["intraday_vol_z"])
        ss[m, i] += nu * sf
    Q = tot / np.array([adv[e] for e in eqs])[None, :]
    Z = sz / tot
    S = ss / tot

    eigW = np.linalg.eigvals(W)
    WS, WQ, WZ = S @ W.T, Q @ W.T, Z @ W.T
    ones = np.ones((M, N))

    def nll(p):
        rho, lam = p
        if abs(rho) >= 0.95 or abs(lam) >= 0.95:
            return 1e18
        Ay = S - rho * WS
        BAy = Ay - lam * (Ay @ W.T)
        X = np.column_stack([((1.0 - lam) * ones).ravel(), (Q - lam * WQ).ravel(), (Z - lam * WZ).ravel()])
        y = BAy.ravel()
        bt = np.linalg.lstsq(X, y, rcond=None)[0]
        s2 = float(np.mean((y - X @ bt) ** 2))
        return 0.5 * M * N * np.log(s2) - M * float(np.sum(np.log(np.abs(1.0 - rho * eigW))) + np.sum(np.log(np.abs(1.0 - lam * eigW))))

    res = optimize.minimize(nll, [0.38, 0.48], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6, "maxiter": 600})
    rho, lam = float(res.x[0]), float(res.x[1])
    Ay = S - rho * WS
    BAy = Ay - lam * (Ay @ W.T)
    X = np.column_stack([((1.0 - lam) * ones).ravel(), (Q - lam * WQ).ravel(), (Z - lam * WZ).ravel()])
    bq = float(np.linalg.lstsq(X, BAy.ravel(), rcond=None)[0][1])
    Ainv = np.linalg.inv(np.eye(N) - rho * W)
    kappa_eq = float(turn * (w27 @ (Ainv @ (bq * q27))))
    return rho, kappa_eq


def verify_step3(tdir):
    tar = json.load(open(os.path.join(tdir, "pb_haircut_tariff_2027.json"), encoding="utf-8"))
    costs = np.array([float(tar["tier_annual_charge_bps"][str(k)]) for k in range(4)])
    v27 = float(tar["expected_stress_vol_regime_2027"])
    bids = [b["book_id"] for b in tar["book_baselines_2027"]]
    bmap = {b: i for i, b in enumerate(bids)}
    zbase = np.array([float(b["z_base_2027"]) for b in tar["book_baselines_2027"]])
    N, T = len(bids), 3

    wb = openpyxl.load_workbook(os.path.join(tdir, "pb_margin_stress_history.xlsx"), read_only=True, data_only=True)
    cmap = {str(r[1]): str(r[0]) for r in wb["Book_Registry"].iter_rows(min_row=2, values_only=True)}
    z, v, Y = np.zeros((N, T)), np.zeros((N, T)), np.zeros((N, T), dtype=int)
    for ti, sh in enumerate(["Ep_2024Q3", "Ep_2025Q2", "Ep_2026Q1"]):
        ws = wb[sh]
        hdr = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
        ic = (str(hdr[0]) == "cusip_code")
        for r in ws.iter_rows(min_row=2, values_only=True):
            i = bmap[cmap[str(r[0])] if ic else str(r[0])]
            z[i, ti], v[i, ti], Y[i, ti] = float(r[2]), float(r[3]), int(r[4])
    wb.close()

    zb, vb = z.mean(axis=1), v.mean(axis=1)
    gx, gw = np.polynomial.hermite.hermgauss(25)
    nodes, lw, wt = np.sqrt(2.0) * gx, np.log(gw / np.sqrt(np.pi)), gw / np.sqrt(np.pi)

    def nll(p):
        th, ga, pz, pv, ls, c1, l2, l3 = p
        sig = np.exp(np.clip(ls, -5.0, 2.5))
        c2 = c1 + np.exp(np.clip(l2, -5.0, 3.0))
        c3 = c2 + np.exp(np.clip(l3, -5.0, 3.0))
        eta = (pz * zb[:, None] + pv * vb[:, None] + th * z + ga * v)[:, :, None] + sig * nodes[None, None, :]
        po = np.empty_like(eta)
        for k in range(4):
            m = (Y == k)
            if not np.any(m):
                continue
            if k == 0: po[m] = 1.0 - special.expit(eta[m] - c1)
            elif k == 1: po[m] = special.expit(eta[m] - c1) - special.expit(eta[m] - c2)
            elif k == 2: po[m] = special.expit(eta[m] - c2) - special.expit(eta[m] - c3)
            else: po[m] = special.expit(eta[m] - c3)
        lp = np.log(np.clip(po, 1e-15, 1.0)).sum(axis=1)
        return -float(np.sum(special.logsumexp(lp + lw[None, :], axis=1)))

    res = optimize.minimize(nll, [2.0, 0.6, -1.4, 0.0, np.log(0.8), 1.0, np.log(1.6), np.log(1.6)], method="BFGS", options={"gtol": 1e-5, "maxiter": 250})
    th, ga, pz, pv, ls, c1, l2, l3 = [float(u) for u in res.x]
    sig = float(np.exp(np.clip(ls, -5.0, 2.5)))
    cuts = [c1, c1 + float(np.exp(l2)), c1 + float(np.exp(l2)) + float(np.exp(l3))]
    m_esc = {}
    for L in DIALS:
        eta = (pz * zb + pv * vb + th * (zbase * (L / 2.0)) + ga * v27)[:, None] + sig * nodes[None, :]
        s0, s1, s2 = special.expit(eta - cuts[0]), special.expit(eta - cuts[1]), special.expit(eta - cuts[2])
        ec = (costs[0] * (1 - s0) + costs[1] * (s0 - s1) + costs[2] * (s1 - s2) + costs[3] * s2) @ wt
        m_esc[L] = float(np.mean(ec))
    return th, m_esc


def main():
    tmp = tempfile.mkdtemp(prefix="verify-t1-")
    try:
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as z:
            z.extractall(tmp)
        tdir = os.path.join(tmp, "target")

        # Read back PDF pinned text
        pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(tdir, "vespera_2027_leverage_mandate.pdf")).pages)
        assert "V(L) = L * alpha_2027 - kappa_eq * L^1.5 - M_esc(L) - 65.0 * max(L - 1.0, 0)" in pdf_txt

        b_c, a27 = verify_step1(tdir)
        rho, kap = verify_step2(tdir)
        th, m_esc = verify_step3(tdir)
        v_map = {L: L * a27 - kap * (L ** 1.5) - m_esc[L] - 65.0 * max(L - 1.0, 0.0) for L in DIALS}
        best_L = max(v_map, key=lambda L: v_map[L])

        figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
        assert abs(round(b_c, 1) - figs["S1_b_carry"]) < 1e-6, (b_c, figs["S1_b_carry"])
        assert abs(round(a27, 1) - figs["S1_alpha_2027"]) < 1e-6, (a27, figs["S1_alpha_2027"])
        assert abs(round(rho, 3) - figs["S2_rho_cascade"]) < 1e-6, (rho, figs["S2_rho_cascade"])
        assert abs(round(kap, 1) - figs["S2_kappa_eq"]) < 1e-6, (kap, figs["S2_kappa_eq"])
        assert abs(round(th, 3) - figs["S3_theta_sens"]) < 1e-6, (th, figs["S3_theta_sens"])
        assert abs(round(m_esc[3.5], 1) - figs["S3_M_esc_35x"]) < 1e-6, (m_esc[3.5], figs["S3_M_esc_35x"])
        assert f"{best_L:.1f}x" == figs["recommended_multiple"]

        # Verify golden ZIP contents match recomputed figures
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(os.path.join(TASK_DIR, "vespera_2027_exposure_golden.zip")) as z:
            z.extractall(gdir)
        csv_rows = list(csv.DictReader(open(os.path.join(gdir, "vespera_2027_exposure_outputs.csv"), encoding="utf-8")))
        csv_params = {r["parameter_name"]: float(r["value"]) for r in csv_rows if r["record_type"] == "structural_parameter"}
        assert abs(csv_params["forward_2027_signal_alpha_yield"] - round(a27, 1)) < 1e-6
        assert abs(csv_params["equilibrium_execution_impact_kappa_eq"] - round(kap, 1)) < 1e-6
        assert abs(csv_params["expected_margin_escalation_charge_3_5x"] - round(m_esc[3.5], 1)) < 1e-6

        wb = openpyxl.load_workbook(os.path.join(gdir, "vespera_2027_exposure_model.xlsx"), data_only=True)
        ws1 = wb["Executive Recommendation"]
        assert "2.5x" in str(ws1["A2"].value)
        assert abs(float(ws1["F19"].value) - round(v_map[2.5], 1)) < 1e-6
        wb.close()

        print(f"PASS  verify.py: independent unzip recomputed call={best_L:.1f}x (V={v_map[best_L]:.1f}) and all 6 graded figures at 0.0000 drift")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
