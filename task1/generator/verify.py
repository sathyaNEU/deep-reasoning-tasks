#!/usr/bin/env python3
"""Independent bundle verifier for task1 Architecture 3: Caledonian Sterling Assurance plc.

Reads ONLY task1/target/ (and task1/golden/ + task1/generator/figures.json for cross-checking),
NEVER imports generator/core.py, and independently recomputes every single graded figure and
the approved 2027 balance-sheet sleeve slate from raw shipped files.
"""
import csv
import json
import math
import os
import sqlite3
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
import openpyxl
from pptx import Presentation
from scipy import linalg, optimize, stats
from scipy.special import gammaln

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TDIR = os.path.join(TASK_DIR, "target")
GDIR = os.path.join(TASK_DIR, "golden")


def verify_step1():
    """Independently reconstruct 240x228 GBP excess returns and compute Giglio-Xiu 3-pass (K=Bai-Ng)."""
    conn = sqlite3.connect(os.path.join(TDIR, "portfolio_universe_registry.sqlite"))
    cur = conn.cursor()
    p_rows = cur.execute(
        "SELECT portfolio_code, reporting_currency, return_unit_basis FROM portfolios ORDER BY rowid"
    ).fetchall()
    fx_rows = cur.execute(
        "SELECT month_end, gbp_per_eur, gbp_per_usd FROM monthly_fx_rates ORDER BY month_end"
    ).fetchall()
    g_rows = cur.execute(
        "SELECT month_end, macro_funding_factor_pct FROM macro_funding_factor_series ORDER BY month_end"
    ).fetchall()
    conn.close()

    assert len(p_rows) == 240, f"Expected 240 portfolios, got {len(p_rows)}"
    assert len(fx_rows) == 229, f"Expected 229 FX rows, got {len(fx_rows)}"
    assert len(g_rows) == 228, f"Expected 228 macro factor rows, got {len(g_rows)}"

    p_meta = {r[0]: (r[1], r[2], idx) for idx, r in enumerate(p_rows)}
    fx_eur = {r[0]: float(r[1]) for r in fx_rows}
    fx_usd = {r[0]: float(r[2]) for r in fx_rows}
    fx_dates = [r[0] for r in fx_rows]
    prev_date = {fx_dates[t]: fx_dates[t - 1] for t in range(1, len(fx_dates))}

    sonia = {}
    with open(os.path.join(TDIR, "uk_benchmark_equity_factors_2008_2026.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            sonia[row["month_end"]] = float(row["sonia_1m_pct"])

    m_dates = [r[0] for r in g_rows]
    m_idx = {d: t for t, d in enumerate(m_dates)}
    g = np.array([float(r[1]) for r in g_rows], dtype=float)
    R = np.full((len(m_dates), len(p_rows)), np.nan, dtype=float)

    n_rows = 0
    with open(os.path.join(TDIR, "uk_portfolio_monthly_returns_2008_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            n_rows += 1
            ds = row["month_end"]
            pc = row["portfolio_code"]
            ccy, unit, j = p_meta[pc]
            raw = float(row["reported_total_return"])
            r_loc_dec = raw / 100.0 if unit == "PCT" else raw
            if ccy == "EUR":
                r_gbp_dec = (1.0 + r_loc_dec) * (fx_eur[ds] / fx_eur[prev_date[ds]]) - 1.0
            elif ccy == "USD":
                r_gbp_dec = (1.0 + r_loc_dec) * (fx_usd[ds] / fx_usd[prev_date[ds]]) - 1.0
            else:
                r_gbp_dec = r_loc_dec
            R[m_idx[ds], j] = r_gbp_dec * 100.0 - sonia[ds]

    assert n_rows == 54720 and not np.isnan(R).any(), "Missing entries in Step 1 return panel"

    # Bai-Ng IC_p2 rank selection
    T_l, N_l = R.shape
    Rc = R - R.mean(axis=0)
    Rb = R.mean(axis=0)
    gc = g - g.mean()
    evals = np.sort(linalg.eigvalsh((Rc @ Rc.T) / T_l))[::-1]
    tot = float(np.sum(evals))
    c_nt = min(N_l, T_l)
    best_k = min(
        range(1, 13),
        key=lambda k: math.log(max((tot - float(np.sum(evals[:k]))) / N_l, 1e-12))
        + k * ((N_l + T_l) / (N_l * T_l)) * math.log(c_nt),
    )
    assert best_k == 6, f"Expected Bai-Ng K=6, got {best_k}"

    # Giglio-Xiu three-pass
    vals, vecs = linalg.eigh((Rc.T @ Rc) / T_l)
    Bh = vecs[:, np.argsort(vals)[::-1][:best_k]]
    Vh = R @ Bh
    Vc = Vh - Vh.mean(axis=0)
    gh = np.linalg.lstsq(Bh, Rb, rcond=None)[0]
    eh = np.linalg.lstsq(Vc, gc, rcond=None)[0]
    lam_g = float(eh @ gh) * 1200.0
    sr_g = (lam_g / 100.0) / (math.sqrt(12.0) * float(np.std(Vc @ eh, ddof=1)))
    return lam_g, sr_g


def verify_step2(sched):
    """Independently build daily composite return & reconciled spreads, fit Fernandez-Steel Skew-t PML."""
    w_map = {x["sleeve_code"]: float(x["weight"]) for x in sched["daily_balance_sheet_composite_weights"]}
    assert abs(sum(w_map.values()) - 1.0) < 1e-12

    cal = {}
    with open(os.path.join(TDIR, "london_trading_calendar_and_feed_cutover.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            cal[row["trade_date"]] = (row["london_market_status"], row["spread_quote_unit"])

    day_ret = {}
    day_sp = {}
    with open(os.path.join(TDIR, "daily_sterling_credit_and_sleeves_2017_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            td = row["trade_date"]
            status, unit = cal[td]
            if status != "OPEN":
                continue
            sc = row["sleeve_code"]
            day_ret[td] = day_ret.get(td, 0.0) + w_map[sc] * float(row["sleeve_return_pct"])
            sp_val = float(row["sterling_ig_spread_chg"])
            day_sp[td] = sp_val / 100.0 if unit == "bps" else sp_val

    dates = sorted(day_ret.keys())
    assert len(dates) == 2500, f"Expected 2500 open trading days, got {len(dates)}"
    Y = np.column_stack([[day_sp[d] for d in dates], [day_ret[d] for d in dates]])

    # VAR(1) residuals & whitening
    n = len(Y) - 1
    X = np.column_stack([np.ones(n), Y[:-1]])
    B = np.linalg.lstsq(X, Y[1:], rcond=None)[0]
    U = Y[1:] - X @ B
    Su = np.cov(U.T)
    ev, ec = linalg.eigh(Su)
    W_wh = ec @ np.diag(1.0 / np.sqrt(ev)) @ ec.T
    S_half = ec @ np.diag(np.sqrt(ev)) @ ec.T
    Z = U @ W_wh

    def fs_logpdf(x, df, xi):
        m1 = 2.0 * math.sqrt(df / math.pi) * math.exp(gammaln((df + 1.0) / 2.0) - gammaln(df / 2.0)) / (df - 1.0)
        mu = m1 * (xi - 1.0 / xi)
        sd = math.sqrt(max((df / (df - 2.0)) * (xi ** 2 + 1.0 / xi ** 2 - 1.0) - mu ** 2, 1e-8))
        y = x * sd + mu
        sc = np.where(y >= 0.0, xi, 1.0 / xi)
        return math.log(2.0 / (xi + 1.0 / xi)) + stats.t.logpdf(y / sc, df=df) + math.log(sd)

    grid = np.linspace(0.0, math.pi / 2.0, 24, endpoint=False)
    th0 = min(grid, key=lambda th: np.mean(np.abs(np.cos(th) * Z[:, 0] - np.sin(th) * Z[:, 1]))
              + np.mean(np.abs(np.sin(th) * Z[:, 0] + np.cos(th) * Z[:, 1])))

    def obj(p):
        th, ldf1, ldf2, lxi1, lxi2 = p
        df1, df2 = 2.1 + math.exp(np.clip(ldf1, -4, 4)), 2.1 + math.exp(np.clip(ldf2, -4, 4))
        xi1, xi2 = math.exp(np.clip(lxi1, -1.5, 1.5)), math.exp(np.clip(lxi2, -1.5, 1.5))
        c, s = math.cos(th), math.sin(th)
        return -(float(np.sum(fs_logpdf(c * Z[:, 0] - s * Z[:, 1], df1, xi1)))
                 + float(np.sum(fs_logpdf(s * Z[:, 0] + c * Z[:, 1], df2, xi2))))

    best = min(
        (optimize.minimize(obj, [ti, math.log(2.5), math.log(2.5), sgn * 0.35, -sgn * 0.35], method="BFGS")
         for ti in (th0, (th0 + math.pi / 4.0) % (math.pi / 2.0)) for sgn in (1.0, -1.0)),
        key=lambda r: r.fun,
    )
    th = best.x[0]
    c, s = math.cos(th), math.sin(th)
    B0 = S_half @ np.array([[c, s], [-s, c]])
    aA, bA = B0[0, 1] / B0[1, 1], B0[1, 0] / B0[0, 0]
    if abs(aA * bA) < 1.0:
        a, b, sig1 = aA, bA, abs(1.0 - aA * bA) * abs(B0[0, 0])
    else:
        aB, bB = B0[0, 0] / B0[1, 0], B0[1, 1] / B0[0, 1]
        a, b, sig1 = aB, bB, abs(1.0 - aB * bB) * abs(B0[0, 1])

    z99 = float(sched["credit_shock_confidence_quantile"])
    h_days = float(sched["credit_shock_horizon_trading_days"])
    cc_cred = z99 * math.sqrt(h_days) * abs(b / (1.0 - a * b)) * sig1
    return float(b), float(cc_cred)


def verify_step3(sched):
    """Independently reconstruct total-return log indices from XLSX + NDJSON, fit Johansen VECM(p=1, r=2)."""
    wb = openpyxl.load_workbook(os.path.join(TDIR, "pension_liability_and_sleeves_2010_2026.xlsx"), data_only=True)
    ws = wb["Clean_Price_Indices"]
    hdr = [ws.cell(1, c).value for c in range(1, 7)]
    codes = hdr[1:]
    dates, clean = [], []
    for r in range(2, ws.max_row + 1):
        dates.append(str(ws.cell(r, 1).value))
        clean.append([float(ws.cell(r, c).value) for c in range(2, 7)])
    clean = np.array(clean, dtype=float)
    assert len(dates) == 205, f"Expected 205 LDI dates, got {len(dates)}"

    post = {}
    with open(os.path.join(TDIR, "coupon_and_rpi_reset_log.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            post[(rec["month_end"], rec["index_code"])] = (
                float(rec["coupon_cash_points"]),
                float(rec["rpi_accrual_points"]),
            )
    assert len(post) == 204 * 5

    TR = np.zeros_like(clean)
    TR[0, :] = 100.0
    for t in range(1, len(dates)):
        for k, code in enumerate(codes):
            cp, rp = post[(dates[t], code)]
            TR[t, k] = TR[t - 1, k] * (clean[t, k] + cp + rp) / clean[t - 1, k]
    P = np.log(TR / 100.0)

    # Johansen VECM(p=1, r=2, unrestricted constant)
    dP = np.diff(P, axis=0)
    T_eff = len(dP)
    Y0 = dP
    Y1 = P[:-1]
    Z = np.ones((T_eff, 1))
    R0 = Y0 - Z @ np.linalg.lstsq(Z, Y0, rcond=None)[0]
    R1 = Y1 - Z @ np.linalg.lstsq(Z, Y1, rcond=None)[0]
    S00 = (R0.T @ R0) / T_eff
    S11 = (R1.T @ R1) / T_eff
    S01 = (R0.T @ R1) / T_eff
    ev, ec = linalg.eig(linalg.solve(S11, S01.T @ linalg.solve(S00, S01)))
    ev = np.real(ev); ec = np.real(ec)
    idx = np.argsort(ev)[::-1]
    bh = ec[:, idx[:2]]
    for j in range(2):
        bh[:, j] /= math.sqrt(float(bh[:, j] @ S11 @ bh[:, j]))
    Pi_h = (S01 @ bh) @ bh.T
    Y_adj = Y0 - Y1 @ Pi_h.T
    BZ = np.linalg.lstsq(Z, Y_adj, rcond=None)[0]
    U_h = Y_adj - Z @ BZ
    Su = (U_h.T @ U_h) / (T_eff - 3)

    H = int(sched["liability_tracking_horizon_months"])
    A1 = np.eye(5) + Pi_h
    Psi = [np.eye(5)]
    for _ in range(1, H):
        Psi.append(A1 @ Psi[-1])
    Om = sum(Psi[h] @ Su @ Psi[h].T for h in range(H))

    ones = np.ones(4)
    KKT = np.block([[Om[:4, :4], ones[:, None]], [ones[None, :], np.zeros((1, 1))]])
    w = linalg.solve(KKT, np.concatenate([Om[:4, 4], [1.0]]))[:4]
    wt = np.concatenate([w, [-1.0]])
    te_5y = 100.0 * math.sqrt(float(wt @ Om @ wt) / (H / 12.0))
    hr_5y = 100.0 * float(w[2] + w[3])
    return float(te_5y), float(hr_5y), w


def verify_shipped_artifacts(lam_g, sr_g, b_cred, cc_cred, te_5y, hr_5y, slate, sched):
    """Read back Charter PDF and all three golden deliverables to verify exact agreement."""
    # 1. Charter PDF text read-back
    pdf_path = os.path.join(TDIR, "caledonian_2027_capital_allocation_charter.pdf")
    txt = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    for phrase in [
        "GBP 195.0 million",
        "58.0 bps/yr",
        "2.326348",
        "2026-12-31",
        "UK Over-15Y Index-Linked Gilts",
        "Macro-Funding Premia Sleeve",
        "Authorize Full Core Expansion",
    ]:
        assert phrase in txt, f"Missing governing Charter phrase: {phrase}"
    txt_norm = " ".join(txt.split())
    assert (
        "TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the "
        "balance-sheet position at 31 December 2026, not the historical spread of past 5-year windows."
    ) in txt_norm, "Missing SF11 Charter Section 5.2 forward-surplus definition"

    # 2. Golden CSV read-back
    with open(os.path.join(GDIR, "caledonian_2027_sleeve_approvals.csv"), encoding="utf-8") as fh:
        crows = list(csv.DictReader(fh))
    assert len(crows) == 5
    csv_slate = sorted(r["sleeve_id"] for r in crows if r["approved_flag"] == "true")
    assert csv_slate == list(slate), f"CSV slate mismatch: {csv_slate} vs {slate}"

    # 3. Golden XLSX read-back (formulas + numerical inputs)
    wb = openpyxl.load_workbook(os.path.join(GDIR, "caledonian_2027_capital_allocation.xlsx"), data_only=False)
    assert wb.sheetnames == [
        "00 Executive Decision",
        "01 Sleeve Allocation",
        "02 Macro Factor Pricing",
        "03 Credit Shock Calibration",
        "04 Liability Horizon Hedge",
        "05 Notes and Exclusions",
    ]
    assert abs(float(wb["02 Macro Factor Pricing"]["C6"].value) - lam_g) < 1e-4
    assert abs(float(wb["02 Macro Factor Pricing"]["C7"].value) - sr_g) < 1e-5
    assert abs(float(wb["03 Credit Shock Calibration"]["C6"].value) - b_cred) < 1e-4
    assert abs(float(wb["03 Credit Shock Calibration"]["C7"].value) - cc_cred) < 1e-4
    assert abs(float(wb["04 Liability Horizon Hedge"]["C6"].value) - te_5y) < 1e-4
    assert wb["04 Liability Horizon Hedge"]["C7"].value == "=SUM(C19:C20)*100", wb["04 Liability Horizon Hedge"]["C7"].value
    assert str(wb["01 Sleeve Allocation"]["K7"].value).startswith("=")

    # 4. Golden PPTX read-back
    prs = Presentation(os.path.join(GDIR, "caledonian_2027_ic_briefing.pptx"))
    assert len(prs.slides) == 9
    s1_txt = " ".join(shp.text for shp in prs.slides[0].shapes if shp.has_text_frame)
    for token in [f"+{lam_g:.2f}", f"{sr_g:.4f}", f"{cc_cred:.2f}%", f"{te_5y:.2f}%", f"{hr_5y:.2f}%", "3 of 5"]:
        assert token in s1_txt, f"Slide 1 missing headline token: {token}"


def main():
    sched = json.load(open(os.path.join(TDIR, "sleeve_mandate_schedule_2027.json"), encoding="utf-8"))
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))

    lam_g, sr_g = verify_step1()
    b_cred, cc_cred = verify_step2(sched)
    te_5y, hr_5y, w_opt = verify_step3(sched)

    # Independent combine
    H_min = float(sched["efficiency_hurdle_bps_per_pct_capital"])
    B_cap = float(sched["solvency_risk_capital_budget_cap_gbp_m"])
    evals = []
    for s in sched["proposed_2027_sleeves"]:
        nr = s["base_yield_spread_bps_yr"] + s["macro_funding_beta"] * lam_g - s["annual_fee_bps_yr"]
        c_pct = math.sqrt(
            s["base_non_market_capital_pct"] ** 2
            + (s["credit_shock_multiplier"] * cc_cred) ** 2
            + (s["unhedged_liability_multiplier"] * te_5y) ** 2
        )
        sc = s["notional_gbp_m"] * c_pct / 100.0
        eff = nr / c_pct
        evals.append((s["sleeve_id"], eff, sc))

    elig = sorted([x for x in evals if x[1] >= H_min], key=lambda x: (-x[1], x[2], x[0]))
    chosen, cum = [], 0.0
    for sid, eff, sc in elig:
        if cum + sc <= B_cap + 1e-12:
            chosen.append(sid)
            cum += sc
    slate = tuple(sorted(chosen))

    # Compare against figures.json to tight tolerance
    assert abs(lam_g - figs["graded"]["S1_lambda_g"]) < 0.02, (lam_g, figs["graded"]["S1_lambda_g"])
    assert abs(sr_g - figs["graded"]["S1_sr_g"]) < 1e-4, (sr_g, figs["graded"]["S1_sr_g"])
    assert abs(b_cred - figs["graded"]["S2_beta_cred"]) < 5e-4, (b_cred, figs["graded"]["S2_beta_cred"])
    assert abs(cc_cred - figs["graded"]["S2_cc_cred"]) < 5e-4, (cc_cred, figs["graded"]["S2_cc_cred"])
    assert abs(te_5y - figs["graded"]["S3_te_opt_5y"]) < 5e-4, (te_5y, figs["graded"]["S3_te_opt_5y"])
    assert abs(hr_5y - figs["graded"]["S3_h_real_5y"]) < 0.02, (hr_5y, figs["graded"]["S3_h_real_5y"])
    assert list(slate) == figs["call"]["approved_slate"], (slate, figs["call"]["approved_slate"])
    assert abs(cum - figs["call"]["cumulative_approved_sc_gbp_m"]) < 0.02

    verify_shipped_artifacts(lam_g, sr_g, b_cred, cc_cred, te_5y, hr_5y, slate, sched)

    print("VERIFY PASS: all 6 graded figures, approved 3-sleeve slate, Charter PDF, CSV, XLSX, and PPTX reproduced independently!")
    print(f"  S1: lam_g = +{lam_g:.2f} bps/yr, SR_g = {sr_g:.4f}")
    print(f"  S2: beta_cred = {b_cred:.4f}% / +100bp, CC_cred = {cc_cred:.4f}% NAV")
    print(f"  S3: TE_opt_5y = {te_5y:.4f}%/yr, h_real_5y = {hr_5y:.2f}%, w = {np.round(w_opt, 4)}")
    print(f"  Combine: count = {len(slate)}, slate = {list(slate)}, cum_SC = GBP {cum:.2f}m")


if __name__ == "__main__":
    main()
