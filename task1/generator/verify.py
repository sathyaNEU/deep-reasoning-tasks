#!/usr/bin/env python3
"""task1 Architecture 2 independent verifier (verify.py).

Reads ONLY the shipped archives (task1/target.zip, task1/limmat_2027_mandate_golden.zip,
task1/submission.md, task1/prompt.txt) on a 100% independent code path sharing ZERO imports
with generator/core.py or generator/build.py. Recomputes all three independent econometric
steps from raw CSV/SQLite/JSON/TSV/XLSX/NDJSON files and verifies exact numerical agreement
across the golden workbook, trustee slide deck, and submission.md.
"""
import csv
import io
import json
import math
import os
import re
import shutil
import sqlite3
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from pypdf import PdfReader
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


def _solve_step1_from_pack(tdir):
    """Independent Koijen-Yogo (2019) estimation directly from SQLite + CSV + JSON."""
    conn = sqlite3.connect(os.path.join(tdir, "mandate_charters_registry.sqlite"))
    fund_cls = {r[0]: r[1] for r in conn.execute("SELECT fund_id, investor_class FROM fund_master")}
    fx_rates = {(r[0], r[1]): float(r[2]) for r in conn.execute("SELECT quarter, currency, fx_to_chf FROM quarterly_fx_rates")}
    aum_db = {(r[0], r[1]): float(r[2]) for r in conn.execute("SELECT fund_id, quarter, aum_chf_m FROM fund_aum_flows")}
    elig_rows = list(conn.execute("SELECT fund_id, quarter, ticker FROM mandate_eligibility WHERE is_eligible=1"))
    conn.close()

    with open(os.path.join(tdir, "equity_reallocation_baskets_2027.json"), encoding="utf-8") as fh:
        bjson = json.load(fh)
    tickers = [x["ticker"] for x in bjson["target_reallocation_basket_2027"]]
    v27 = np.array([float(x["target_weight"]) for x in bjson["target_reallocation_basket_2027"]])
    tkr_to_idx = {t: idx for idx, t in enumerate(tickers)}

    # Build counterfactual leave-one-out equal-weighted mandate-universe capacity instrument purely from SQLite
    elig_count = {}
    for fid, qtr, _ in elig_rows:
        elig_count[(fid, qtr)] = elig_count.get((fid, qtr), 0) + 1
    tot_cap = {}
    for fid, qtr, tkr in elig_rows:
        c = aum_db[(fid, qtr)] / (1.0 + elig_count[(fid, qtr)])
        tot_cap[(qtr, tkr)] = tot_cap.get((qtr, tkr), 0.0) + c

    # Read institutional_holdings_2023_2026.csv
    by_class_ft = {}
    q4_H = {}
    q4_ME = {}
    q4_A = {}
    with open(os.path.join(tdir, "institutional_holdings_2023_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            fid = row["fund_id"]
            qtr = row["quarter"]
            tkr = row["ticker"]
            fx = fx_rates[(qtr, row["reporting_currency"])]
            h_chf_m = (float(row["shares_held"]) * float(row["price_local"]) * fx) / 1e6
            me_chf_m = float(row["shares_outstanding_m"]) * float(row["price_local"]) * fx
            a_val = aum_db[(fid, qtr)]
            w_in = h_chf_m / a_val
            w0_i = float(row["outside_asset_share"])
            y_val = math.log(w_in) - math.log(w0_i)
            m_val = math.log(me_chf_m)
            own_c = a_val / (1.0 + elig_count[(fid, qtr)])
            z_val = math.log(max(tot_cap[(qtr, tkr)] - own_c, 1.0))
            x_vec = [
                float(row["book_to_market"]),
                float(row["operating_profitability"]),
                float(row["dividend_yield"]),
                float(row["realized_vol"]),
            ]
            g = fund_cls[fid]
            by_class_ft.setdefault(g, {}).setdefault((fid, qtr), []).append((y_val, m_val, z_val, x_vec))
            if qtr == "2026-Q4":
                q4_H[(fid, tkr)] = h_chf_m
                q4_ME[tkr] = me_chf_m
                q4_A[fid] = a_val

    # Fit within-fund-quarter 2SLS by investor class
    b0_by_cls = {}
    for g, ft_map in by_class_ft.items():
        ys, ms, zs, xs = [], [], [], []
        for _, obs in ft_map.items():
            if len(obs) < 6:
                continue
            arr_y = np.array([o[0] for o in obs])
            arr_m = np.array([o[1] for o in obs])
            arr_z = np.array([o[2] for o in obs])
            arr_x = np.array([o[3] for o in obs])
            ys.append(arr_y - arr_y.mean())
            ms.append(arr_m - arr_m.mean())
            zs.append(arr_z - arr_z.mean())
            xs.append(arr_x - arr_x.mean(axis=0))
        yv = np.concatenate(ys)
        W_mat = np.column_stack([np.concatenate(ms), np.vstack(xs)])
        Z_mat = np.column_stack([np.concatenate(zs), np.vstack(xs)])
        coef = np.linalg.solve(Z_mat.T @ W_mat, Z_mat.T @ yv)
        b0_by_cls[g] = float(coef[0])

    # Invert full Q4 2026 80x80 market-clearing Jacobian
    fids = sorted(q4_A.keys())
    I_n, N_n = len(fids), len(tickers)
    W_q4 = np.zeros((I_n, N_n))
    A_q4 = np.zeros(I_n)
    b0_vec = np.zeros(I_n)
    ME_vec = np.array([q4_ME[t] for t in tickers])
    for i, fid in enumerate(fids):
        A_q4[i] = q4_A[fid]
        b0_vec[i] = b0_by_cls[fund_cls[fid]]
        for n, tkr in enumerate(tickers):
            if (fid, tkr) in q4_H:
                W_q4[i, n] = q4_H[(fid, tkr)] / A_q4[i]
    Aw = A_q4[:, None] * W_q4
    J_dem = np.diag((b0_vec[:, None] * Aw).sum(axis=0)) - (b0_vec[:, None] * Aw).T @ W_q4
    M_mat = np.eye(N_n) - (J_dem / ME_vec[:, None])
    dme = np.linalg.solve(M_mat, (100.0 * v27) / ME_vec)
    c_imp = float(1e4 * np.sum(v27 * dme))
    zeta_active = 1.0 - b0_by_cls["active_institutional"]
    return zeta_active, c_imp, bjson["candidate_mandates"]


def _solve_step2_from_pack(tdir):
    """Independent Rigobon (2003) 4-regime heteroskedastic MLE directly from CSV + TSV + JSON."""
    with open(os.path.join(tdir, "stress_capital_framework_2027.json"), encoding="utf-8") as fh:
        fw = json.load(fh)
    w_map = {x["sleeve_code"]: float(x["composite_weight"]) for x in fw["sub_sleeve_composite_weights"]}
    z99 = float(fw["normal_quantile_z99"])
    h_days = int(fw["stress_horizon_trading_days"])

    cal_reg = {}
    with open(os.path.join(tdir, "central_bank_and_earnings_calendar.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["trading_day_status"] == "OPEN":
                cal_reg[row["trade_date"]] = row["calendar_regime"]

    daily_r = {}
    daily_y1 = {}
    daily_c = {}
    with open(os.path.join(tdir, "daily_cross_asset_returns_2019_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["trading_day_status"] != "OPEN":
                continue
            d = row["trade_date"]
            sc = row["sleeve_code"]
            daily_r[d] = daily_r.get(d, 0.0) + w_map[sc] * float(row["sleeve_return_pct"])
            y1_raw = float(row["sovereign_10y_yield_change"])
            daily_y1[d] = (y1_raw / 100.0) if row["yield_quote_unit"] == "bps" else y1_raw
            daily_c[d] = float(row["global_macro_factor"])

    dates = sorted(daily_r.keys())
    assert len(dates) == 2000, f"Expected 2,000 active trading days, got {len(dates)}"
    y1 = np.array([daily_y1[d] for d in dates])
    y2 = np.array([daily_r[d] for d in dates])
    cm = np.array([daily_c[d] for d in dates])
    reg_list = ["Normal", "Policy_Auction", "Earnings_Peak", "Macro_CPI_QuarterEnd"]
    reg = np.array([reg_list.index(cal_reg[d]) for d in dates])

    # Partial out global macro factor
    Z = np.column_stack([np.ones(len(y1)), cm])
    u1 = y1 - Z @ np.linalg.lstsq(Z, y1, rcond=None)[0]
    u2 = y2 - Z @ np.linalg.lstsq(Z, y2, rcond=None)[0]

    covs = {s: np.cov(np.column_stack([u1[reg == s], u2[reg == s]]), rowvar=False, ddof=1) for s in range(4)}
    cnts = {s: int(np.sum(reg == s)) for s in range(4)}

    def nll(theta):
        a, b = theta
        dv = 1.0 - a * b
        if dv <= 0.05:
            return 1e12
        A = np.array([[1.0, -a], [-b, 1.0]])
        tot = 0.0
        for s in range(4):
            S = A @ covs[s] @ A.T
            if S[0, 0] <= 1e-12 or S[1, 1] <= 1e-12:
                return 1e12
            tot += cnts[s] * (0.5 * math.log(S[0, 0]) + 0.5 * math.log(S[1, 1]) - math.log(abs(dv)))
        return float(tot)

    res = optimize.minimize(nll, x0=[0.09, -5.0], method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-9, "maxiter": 5000})
    res = optimize.minimize(nll, x0=res.x, method="BFGS")
    alpha_hat, beta_hat = float(res.x[0]), float(res.x[1])
    A_hat = np.array([[1.0, -alpha_hat], [-beta_hat, 1.0]])
    sig1_pol = math.sqrt(float((A_hat @ covs[1] @ A_hat.T)[0, 0]))
    rc_rate = z99 * math.sqrt(h_days) * abs(beta_hat / (1.0 - alpha_hat * beta_hat)) * sig1_pol
    return beta_hat, rc_rate


def _solve_step3_from_pack(tdir):
    """Independent Korteweg-Nagel (2016) exponential-affine SDF GPME directly from XLSX + NDJSON + JSON."""
    with open(os.path.join(tdir, "private_mandate_terms_2027.json"), encoding="utf-8") as fh:
        terms = json.load(fh)
    rebate = float(terms["negotiated_2027_fee_rebate_bps_yr"]) / 1e4

    qtrs, log_Rm, rf_q = [], [], []
    with open(os.path.join(tdir, "public_benchmark_total_returns.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            obj = json.loads(line)
            qtrs.append(obj["quarter"])
            log_Rm.append(math.log(float(obj["gross_return_mkt"])))
            rf_q.append(math.log(float(obj["gross_return_rf"])))
    qtr_idx = {q: i for i, q in enumerate(qtrs)}
    log_Rm = np.array(log_Rm)
    rf_q = np.array(rf_q)

    # Calibrate quarterly public-market Euler SDF
    def euler_eq(ab):
        a, b = ab
        M = np.exp(a - b * log_Rm)
        return np.array([float(np.mean(M * np.exp(rf_q)) - 1.0), float(np.mean(M * np.exp(log_Rm)) - 1.0)])

    a_hat, b_hat = optimize.root(euler_eq, x0=[0.02, 2.5], method="hybr").x
    cum_M = np.concatenate([[0.0], np.cumsum(a_hat - b_hat * log_Rm)])

    wb = openpyxl.load_workbook(os.path.join(tdir, "private_buyout_cashflows_1981_2025.xlsx"), read_only=True)
    key_to_code = {}
    for row in wb["Admin_Key_Map"].iter_rows(min_row=2, values_only=True):
        if row[0]:
            key_to_code[row[0]] = row[2]
        if row[1]:
            key_to_code[row[1]] = row[2]
    fund_info = {}
    for row in wb["Fund_Metadata"].iter_rows(min_row=2, values_only=True):
        fund_info[row[0]] = (qtr_idx[row[3]], float(row[7]))
    fund_cfs = {fc: ([], []) for fc in fund_info}
    for row in wb["Cashflow_Ledger"].iter_rows(min_row=2, values_only=True):
        fc = key_to_code[row[1]]
        q_i = qtr_idx[row[2]]
        c_type = row[4]
        net_amt = float(row[7])
        _, comm = fund_info[fc]
        norm_amt = net_amt / comm
        if c_type == "CAPITAL_CALL":
            fund_cfs[fc][0].append((q_i, norm_amt))
        elif c_type == "DISTRIBUTION":
            fund_cfs[fc][1].append((q_i, norm_amt))
    wb.close()

    pv_d_tot, pv_c_tot = 0.0, 0.0
    disc_items = []
    for fc, (c_list, d_list) in fund_cfs.items():
        t0, _ = fund_info[fc]
        tc = np.array([(q - t0 + 1) / 4.0 for q, _ in c_list])
        vc = np.array([amt * math.exp(cum_M[q + 1] - cum_M[t0]) for q, amt in c_list])
        td = np.array([(q - t0 + 1) / 4.0 for q, _ in d_list])
        vd = np.array([amt * math.exp(cum_M[q + 1] - cum_M[t0]) for q, amt in d_list])
        pv_c_tot += float(np.sum(vc))
        pv_d_tot += float(np.sum(vd))
        disc_items.append((tc, vc, td, vd))

    gpme_ratio = pv_d_tot / pv_c_tot
    alpha_hist = float(optimize.brentq(
        lambda ay: sum(float(np.sum(vd * np.exp(-ay * td)) - np.sum(vc * np.exp(-ay * tc))) for tc, vc, td, vd in disc_items),
        -0.35, 0.35,
    ))
    alpha_2027_bps = (alpha_hist + rebate) * 1e4
    return gpme_ratio, alpha_2027_bps


def main():
    tmp = tempfile.mkdtemp(prefix="verify-task1-")
    try:
        tdir = os.path.join(tmp, "target")
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(os.path.join(TASK_DIR, "limmat_2027_mandate_golden.zip")) as zf:
            zf.extractall(gdir)

        zeta_act, c_imp, mandates = _solve_step1_from_pack(tdir)
        beta_s, rc_rate = _solve_step2_from_pack(tdir)
        gpme, alpha_pe = _solve_step3_from_pack(tdir)

        rarocs = {}
        for m in mandates:
            net_r = m["mu_pub_bps_yr"] + m["w_pe"] * alpha_pe - (m["q_pub_chf_m"] / 100.0) * (c_imp / 5.0) - m["fee_bps_yr"]
            cap = math.sqrt(m["rc_base_pct_nav"] ** 2 + (m["d_rate"] * rc_rate) ** 2)
            rarocs[m["mandate_name"]] = net_r / cap
        winner = max(rarocs, key=rarocs.get)
        assert winner == "Hedged Multi-Factor Equity", f"Independent winner mismatch: {winner}"

        # Compare against submission.md verbatim text
        sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
        for expected_tok in [
            "Hedged Multi-Factor Equity",
            f"{zeta_act:.4f}",
            f"{c_imp:.2f}",
            f"{beta_s:.3f}",
            f"{rc_rate:.3f}",
            f"{gpme:.4f}",
            f"{alpha_pe:.1f}",
            f"{rarocs['Hedged Multi-Factor Equity']:.2f}",
            f"{rarocs['Buyout Expansion']:.2f}",
        ]:
            assert expected_tok in sub, f"Independent figure {expected_tok!r} missing from submission.md"

        # Read back golden XLSX and verify active sheet & key numeric values
        wb = openpyxl.load_workbook(os.path.join(gdir, "limmat_2027_mandate_analysis.xlsx"), data_only=False)
        assert wb.active.title == "Executive Recommendation", f"Wrong active sheet: {wb.active.title}"
        assert "Hedged Multi-Factor Equity" in str(wb["Executive Recommendation"]["A2"].value)
        assert abs(float(wb["Equity Market Clearing"]["C13"].value) - c_imp) < 1e-3
        assert abs(float(wb["Sovereign Rate Stress"]["C12"].value) - beta_s) < 1e-3
        assert abs(float(wb["Private Buyout Valuation"]["C7"].value) - gpme) < 1e-4
        # Confirm live formulas exist on Mandate RAROC Ranking
        assert str(wb["Mandate RAROC Ranking"]["L12"].value).startswith("=J12/K12")
        wb.close()

        # Read back golden PPTX and verify Slide 1 recommendation + all 6 headline figures
        prs = Presentation(os.path.join(gdir, "limmat_2027_trustee_briefing.pptx"))
        assert len(prs.slides) == 6, f"Expected 6 slides, got {len(prs.slides)}"
        sl1_txt = "\n".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
        for tok in ["Hedged Multi-Factor Equity", f"{zeta_act:.4f}", f"{c_imp:.2f}", f"{beta_s:.3f}", f"{rc_rate:.3f}", f"{gpme:.4f}", f"{alpha_pe:.1f}"]:
            assert tok in sl1_txt, f"Slide 1 missing headline token {tok!r}"

        # Read back Charter PDF and confirm governing formula present
        pdf_txt = "\n".join((p.extract_text() or "") for p in PdfReader(os.path.join(tdir, "limmat_2027_restructuring_charter.pdf")).pages)
        assert "RAROC_k = Net_Excess_k / Stress_Cap_k" in pdf_txt

        print("PASS task1/generator/verify.py (independent rebuild from target.zip):")
        print(f"  Step 1: zeta_active={zeta_act:.4f}, c_imp={c_imp:.2f} bps/100M")
        print(f"  Step 2: beta_struct={beta_s:.3f}%, RC_rate={rc_rate:.3f}% NAV")
        print(f"  Step 3: GPME_hist={gpme:.4f}x, alpha_pe_2027={alpha_pe:.1f} bps/yr")
        print(f"  Combine: winner={winner} (RAROC={rarocs[winner]:.2f} vs Buyout Expansion={rarocs['Buyout Expansion']:.2f})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
