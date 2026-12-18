#!/usr/bin/env python3
"""Stage 3 deterministic build generator for task1 Architecture 3:
Caledonian Sterling Assurance plc - 2027 Constrained Balance-Sheet Sleeve Allocation.

Imports generator/core.py directly so every golden figure, rival figure, and band reproduces
with zero drift. Builds:
  - 13 pack files across 8 formats under target/ (+ target.zip)
  - 3 golden deliverables under golden/ (+ caledonian_2027_allocation_golden.zip)
  - metadata.json, submission.md, generator/figures.json, generator/effort.json

Supports --out <dir> for byte-identical rebuild verification (gates.py --full).
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
import os
import re
import shutil
import sqlite3
import sys
import tempfile
from xml.sax.saxutils import escape as xml_esc

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt as PptxPt
from reportlab.lib import colors as rl_colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS_DIR = os.path.join(REPO_DIR, ".agents", "skills", "reduce-house-fixes", "scripts", "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS_DIR)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Caledonian Sterling Assurance plc"
CHARTER_REF = "CSA-IC-2026-12C"
AS_OF_DATE = "2026-12-31"
GOLDEN_ZIP_NAME = "caledonian_2027_allocation_golden.zip"

PEOPLE = {
    "chair": "Kathryn Hamilton",
    "cro": "Raymond Bennett",
    "alm": "Martyn Barber",
    "actuary": "Irene Cook",
}

# Ten daily balance-sheet composite sleeves summing identically to 1.0000
DAILY_SLEEVES = [
    ("UK_Long_Gilt_Core", "UK Long-Dated Conventional Gilts", 0.1650),
    ("Sterling_IG_Credit", "Sterling Investment-Grade Corporate Bonds", 0.1450),
    ("Global_IG_Hedged", "Global IG Corporate Bonds (GBP Hedged)", 0.1150),
    ("UK_Linker_Duration", "UK Index-Linked Gilts", 0.1300),
    ("Infra_Private_Debt", "UK Core Infrastructure Debt", 0.0950),
    ("Securitised_ABS", "UK Prime Securitised Credit", 0.0750),
    ("Subordinated_Insurer", "Sterling Tier-2 Financial Credit", 0.0650),
    ("Global_Defensive_Eq", "Global Low-Volatility Equity Overlay", 0.0850),
    ("Senior_CRE_Debt", "Senior Commercial Real Estate Debt", 0.0700),
    ("SONIA_Liquidity_Pool", "Sterling Liquidity Reserve", 0.0550),
]
assert abs(sum(w for _, _, w in DAILY_SLEEVES) - 1.0) < 1e-12

LDI_SERIES = [
    ("UK_Long_Gilts", "UK Long-Dated Conventional Gilts", "Nominal Sovereign", "No", 17.4, "FTSE Russell UK"),
    ("UK_IG_Credit", "Sterling Long Investment-Grade Credit", "Nominal Credit", "No", 12.8, "Markit iBoxx GBP"),
    ("UK_Index_Linked_Gilts", "UK Over-15Y Index-Linked Gilts", "Inflation-Linked Sovereign", "Yes", 21.6, "FTSE Russell UK"),
    ("UK_Core_Infrastructure", "UK Regulated Core Infrastructure Index", "Real Assets", "Yes", 14.2, "EDHECinfra UK"),
    ("UK_Liability_Benchmark", "Caledonian Bulk-Annuity Liability Benchmark", "Pension Liabilities", "Benchmark", 16.9, "Caledonian Actuarial"),
]

SLEEVE_ORDER = [
    "Macro_Funding_Premia",
    "Sterling_Corporate_Carry",
    "Real_Asset_Overlay",
    "Core_Gilt_Plus",
    "Tactical_Credit_Overlay",
]

# Distinct per-file timestamps (UTC) within valid audit_containers bands:
# Pack <= 2026-12-31, Golden >= 2027-01-04 (all strictly unique)
PACK_TIMESTAMPS = {
    "caledonian_2027_capital_allocation_charter.pdf": (
        dt.datetime(2026, 12, 18, 9, 14, 22, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 29, 9, 42, 11, tzinfo=dt.timezone.utc),
    ),
    "sleeve_mandate_schedule_2027.json": dt.datetime(2026, 12, 29, 10, 17, 45, tzinfo=dt.timezone.utc),
    "uk_portfolio_monthly_returns_2008_2026.csv": dt.datetime(2026, 12, 31, 18, 22, 14, tzinfo=dt.timezone.utc),
    "portfolio_universe_registry.sqlite": dt.datetime(2026, 12, 31, 18, 29, 37, tzinfo=dt.timezone.utc),
    "uk_benchmark_equity_factors_2008_2026.tsv": dt.datetime(2026, 12, 31, 18, 35, 8, tzinfo=dt.timezone.utc),
    "daily_sterling_credit_and_sleeves_2017_2026.csv": dt.datetime(2026, 12, 31, 18, 41, 52, tzinfo=dt.timezone.utc),
    "london_trading_calendar_and_feed_cutover.tsv": dt.datetime(2026, 12, 30, 15, 11, 29, tzinfo=dt.timezone.utc),
    "pension_liability_and_sleeves_2010_2026.xlsx": (
        dt.datetime(2026, 12, 21, 11, 8, 15, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 31, 18, 49, 26, tzinfo=dt.timezone.utc),
    ),
    "coupon_and_rpi_reset_log.ndjson": dt.datetime(2026, 12, 31, 18, 54, 43, tzinfo=dt.timezone.utc),
    "pra_solvency_uk_matching_adjustment_2025.xml": dt.datetime(2026, 12, 19, 14, 27, 33, tzinfo=dt.timezone.utc),
    "uk_longevity_mortality_swaps_2026.tsv": dt.datetime(2026, 12, 22, 11, 38, 19, tzinfo=dt.timezone.utc),
    "commercial_property_valuations_2026.json": dt.datetime(2026, 12, 23, 16, 5, 48, tzinfo=dt.timezone.utc),
    "collateral_repo_haircut_schedule_2026.csv": dt.datetime(2026, 12, 30, 17, 19, 4, tzinfo=dt.timezone.utc),
}

GOLDEN_TIMESTAMPS = {
    "caledonian_2027_sleeve_approvals.csv": dt.datetime(2027, 1, 5, 11, 14, 32, tzinfo=dt.timezone.utc),
    "caledonian_2027_capital_allocation.xlsx": (
        dt.datetime(2027, 1, 4, 9, 26, 18, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 14, 48, 51, tzinfo=dt.timezone.utc),
    ),
    "caledonian_2027_ic_briefing.pptx": (
        dt.datetime(2027, 1, 4, 15, 12, 40, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 10, 33, 17, tzinfo=dt.timezone.utc),
    ),
}


def month_ends(start_ym, n_months):
    y, m = start_ym
    out = []
    for _ in range(n_months):
        if m == 12:
            d = dt.date(y, 12, 31)
        else:
            d = dt.date(y, m + 1, 1) - dt.timedelta(days=1)
        out.append(d.isoformat())
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def generate_uk_calendar_2017_2026():
    """Return 2,582 calendar weekdays ending 2026-12-31 with exactly 2,500 open London trading days
    and all 82 authentic England and Wales bank holidays."""
    fixed_holidays = [
        # 2017
        (2017, 1, 2, "New Year's Day Substitute"), (2017, 4, 14, "Good Friday"), (2017, 4, 17, "Easter Monday"),
        (2017, 5, 1, "Early May Bank Holiday"), (2017, 5, 29, "Spring Bank Holiday"), (2017, 8, 28, "Summer Bank Holiday"),
        (2017, 12, 25, "Christmas Day"), (2017, 12, 26, "Boxing Day"),
        # 2018
        (2018, 1, 1, "New Year's Day"), (2018, 3, 30, "Good Friday"), (2018, 4, 2, "Easter Monday"),
        (2018, 5, 7, "Early May Bank Holiday"), (2018, 5, 28, "Spring Bank Holiday"), (2018, 8, 27, "Summer Bank Holiday"),
        (2018, 12, 25, "Christmas Day"), (2018, 12, 26, "Boxing Day"),
        # 2019
        (2019, 1, 1, "New Year's Day"), (2019, 4, 19, "Good Friday"), (2019, 4, 22, "Easter Monday"),
        (2019, 5, 6, "Early May Bank Holiday"), (2019, 5, 27, "Spring Bank Holiday"), (2019, 8, 26, "Summer Bank Holiday"),
        (2019, 12, 25, "Christmas Day"), (2019, 12, 26, "Boxing Day"),
        # 2020
        (2020, 1, 1, "New Year's Day"), (2020, 4, 10, "Good Friday"), (2020, 4, 13, "Easter Monday"),
        (2020, 5, 8, "VE Day 75th Bank Holiday"), (2020, 5, 25, "Spring Bank Holiday"), (2020, 8, 31, "Summer Bank Holiday"),
        (2020, 12, 25, "Christmas Day"), (2020, 12, 28, "Boxing Day Substitute"),
        # 2021
        (2021, 1, 1, "New Year's Day"), (2021, 4, 2, "Good Friday"), (2021, 4, 5, "Easter Monday"),
        (2021, 5, 3, "Early May Bank Holiday"), (2021, 5, 31, "Spring Bank Holiday"), (2021, 8, 30, "Summer Bank Holiday"),
        (2021, 12, 27, "Christmas Day Substitute"), (2021, 12, 28, "Boxing Day Substitute"),
        # 2022
        (2022, 1, 3, "New Year's Day Substitute"), (2022, 4, 15, "Good Friday"), (2022, 4, 18, "Easter Monday"),
        (2022, 5, 2, "Early May Bank Holiday"), (2022, 6, 2, "Spring Bank Holiday"), (2022, 6, 3, "Platinum Jubilee Bank Holiday"),
        (2022, 8, 29, "Summer Bank Holiday"), (2022, 9, 19, "State Funeral Bank Holiday"),
        (2022, 12, 26, "Boxing Day"), (2022, 12, 27, "Christmas Day Substitute"),
        # 2023
        (2023, 1, 2, "New Year's Day Substitute"), (2023, 4, 7, "Good Friday"), (2023, 4, 10, "Easter Monday"),
        (2023, 5, 1, "Early May Bank Holiday"), (2023, 5, 8, "Coronation Bank Holiday"), (2023, 5, 29, "Spring Bank Holiday"),
        (2023, 8, 28, "Summer Bank Holiday"), (2023, 12, 25, "Christmas Day"), (2023, 12, 26, "Boxing Day"),
        # 2024
        (2024, 1, 1, "New Year's Day"), (2024, 3, 29, "Good Friday"), (2024, 4, 1, "Easter Monday"),
        (2024, 5, 6, "Early May Bank Holiday"), (2024, 5, 27, "Spring Bank Holiday"), (2024, 8, 26, "Summer Bank Holiday"),
        (2024, 12, 25, "Christmas Day"), (2024, 12, 26, "Boxing Day"),
        # 2025
        (2025, 1, 1, "New Year's Day"), (2025, 4, 18, "Good Friday"), (2025, 4, 21, "Easter Monday"),
        (2025, 5, 5, "Early May Bank Holiday"), (2025, 5, 26, "Spring Bank Holiday"), (2025, 8, 25, "Summer Bank Holiday"),
        (2025, 12, 25, "Christmas Day"), (2025, 12, 26, "Boxing Day"),
        # 2026
        (2026, 1, 1, "New Year's Day"), (2026, 4, 3, "Good Friday"), (2026, 4, 6, "Easter Monday"),
        (2026, 5, 4, "Early May Bank Holiday"), (2026, 5, 25, "Spring Bank Holiday"), (2026, 8, 31, "Summer Bank Holiday"),
        (2026, 12, 25, "Christmas Day"), (2026, 12, 28, "Boxing Day Substitute"),
    ]
    all_hols = {dt.date(y, m, d): nm for y, m, d, nm in fixed_holidays}
    cur = dt.date(2026, 12, 31)
    wkdays, n_open = [], 0
    while n_open < core.T2:
        if cur.weekday() < 5:
            wkdays.append(cur)
            if cur not in all_hols:
                n_open += 1
        cur -= dt.timedelta(days=1)
    wkdays.reverse()
    wk_set = set(wkdays)
    hol_map = {d: nm for d, nm in all_hols.items() if d in wk_set}
    assert len(hol_map) == 82, f"Expected 82 UK bank holidays, got {len(hol_map)}"
    open_days = [d for d in wkdays if d not in hol_map]
    assert len(open_days) == core.T2, f"Expected {core.T2} open days, got {len(open_days)}"
    return wkdays, hol_map


# ==============================================================================
# STEP 1 PACK FILES (CSV #1, SQLITE, BENCHMARK TSV)
# ==============================================================================
def write_step1_files(tdir, d1):
    rng = np.random.default_rng(20271101)
    dates_229 = month_ends((2007, 12), core.T1 + 1)
    dates_228 = dates_229[1:]

    # Realistic 2008-2026 monthly SONIA 1M rate (% per month)
    sonia_ann = np.empty(core.T1)
    for t, ds in enumerate(dates_228):
        yr = int(ds[:4])
        if yr == 2008:
            base = 4.65 - 0.18 * (int(ds[5:7]) - 1)
        elif yr <= 2015:
            base = 0.48 + 0.04 * np.sin(t / 7.0)
        elif yr <= 2019:
            base = 0.55 + 0.08 * (yr - 2016)
        elif yr <= 2021:
            base = 0.11 + 0.03 * np.cos(t / 5.0)
        elif yr == 2022:
            base = 0.45 + 0.25 * (int(ds[5:7]) - 1)
        elif yr in (2023, 2024):
            base = 4.95 + 0.22 * np.sin(t / 4.0)
        else:
            base = 4.35 - 0.035 * (t - 204)
        sonia_ann[t] = max(0.05, base + rng.normal(0.0, 0.04))
    sonia_mo_pct = np.round(sonia_ann / 12.0, 6)

    # Realistic GBP per EUR and GBP per USD monthly FX path (229 month-ends)
    eur_log = np.zeros(core.T1 + 1)
    usd_log = np.zeros(core.T1 + 1)
    eur_log[0] = math.log(0.7345)
    usd_log[0] = math.log(0.5038)
    for t in range(1, core.T1 + 1):
        eur_log[t] = eur_log[t - 1] + 0.03 * (math.log(0.848) - eur_log[t - 1]) + rng.normal(0.0, 0.017)
        usd_log[t] = usd_log[t - 1] + 0.03 * (math.log(0.768) - usd_log[t - 1]) + rng.normal(0.0, 0.021)
    fx_eur = np.round(np.exp(eur_log), 6)
    fx_usd = np.round(np.exp(usd_log), 6)

    # 240 authentic UK/European institutional portfolios with irregular IDs, non-equal buckets, mixed currency & unit
    buckets = [
        ("UK_AllCap_Core", 49),
        ("UK_MidSmall_Growth", 37),
        ("UK_Income_Value", 44),
        ("PanEuro_Institutional", 41),
        ("Global_Active_Quant", 38),
        ("Sterling_MultiAsset_Eq", 31),
    ]
    assert sum(c for _, c in buckets) == core.N1
    admins = ["NorthernTrust_LON", "StateStreet_EDI", "BNYM_LON", "HSBC_SecServ", "JPM_InvServ"]
    prefixes = ["CSA", "LND", "EDI", "STG", "BRK", "CLY"]
    descriptors = ["Alpha", "Select", "Focus", "Premier", "Dynamic", "Reserve", "Direct", "Core", "Blend", "Enhanced"]

    # Non-constant irregular ID gaps
    gaps = rng.integers(2, 19, size=core.N1)
    nums = np.cumsum(gaps) + 1040
    perm = rng.permutation(core.N1)

    bucket_list = []
    for bname, cnt in buckets:
        bucket_list.extend([bname] * cnt)
    bucket_list = [bucket_list[i] for i in perm]

    portfolios = []
    for i in range(core.N1):
        pcode = f"{prefixes[int(rng.integers(0, len(prefixes)))]}-{int(nums[i])}"
        bkt = bucket_list[i]
        u_cur = rng.random()
        if bkt == "PanEuro_Institutional":
            ccy = "EUR" if u_cur < 0.72 else "GBP"
        elif bkt == "Global_Active_Quant":
            ccy = "USD" if u_cur < 0.68 else "GBP"
        else:
            ccy = "GBP" if u_cur < 0.78 else ("EUR" if u_cur < 0.90 else "USD")
        unit_basis = "DEC" if rng.random() < 0.29 else "PCT"
        admin = admins[int(rng.integers(0, len(admins)))]
        inc_yr = int(rng.integers(1998, 2007))
        inc_mo = int(rng.integers(1, 13))
        inc_dy = int(rng.integers(2, 28))
        inc_dt = dt.date(inc_yr, inc_mo, inc_dy)
        while inc_dt.weekday() >= 5 or (inc_dt.month == 12 and inc_dt.day in (25, 26)):
            inc_dt += dt.timedelta(days=1)
        pname = f"{bkt.replace('_', ' ')} {descriptors[i % len(descriptors)]} Mandate {int(nums[i]) % 97 + 11}"
        aum_base = float(np.exp(rng.uniform(math.log(48.0), math.log(640.0))))
        portfolios.append({
            "idx": i,
            "portfolio_code": pcode,
            "portfolio_name": pname,
            "mandate_bucket": bkt,
            "reporting_currency": ccy,
            "return_unit_basis": unit_basis,
            "administrator_code": admin,
            "inception_date": inc_dt.isoformat(),
            "aum_base": aum_base,
        })

    # Write SQLite registry (fresh & vacuumed for byte-determinism)
    sq_path = os.path.join(tdir, "portfolio_universe_registry.sqlite")
    if os.path.exists(sq_path):
        os.remove(sq_path)
    conn = sqlite3.connect(sq_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("""
        CREATE TABLE portfolios (
            portfolio_code TEXT PRIMARY KEY,
            portfolio_name TEXT NOT NULL,
            mandate_bucket TEXT NOT NULL,
            reporting_currency TEXT NOT NULL,
            return_unit_basis TEXT NOT NULL,
            administrator_code TEXT NOT NULL,
            inception_date TEXT NOT NULL,
            active_flag INTEGER NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE monthly_fx_rates (
            month_end TEXT PRIMARY KEY,
            gbp_per_eur REAL NOT NULL,
            gbp_per_usd REAL NOT NULL,
            gbp_per_gbp REAL NOT NULL,
            fix_venue TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE macro_funding_factor_series (
            month_end TEXT PRIMARY KEY,
            macro_funding_factor_pct REAL NOT NULL,
            sterling_basis_level_bps REAL NOT NULL,
            publish_lag_business_days INTEGER NOT NULL
        );
    """)

    for p in portfolios:
        cur.execute(
            "INSERT INTO portfolios VALUES (?, ?, ?, ?, ?, ?, ?, 1)",
            (p["portfolio_code"], p["portfolio_name"], p["mandate_bucket"],
             p["reporting_currency"], p["return_unit_basis"], p["administrator_code"], p["inception_date"]),
        )
    for t, ds in enumerate(dates_229):
        cur.execute(
            "INSERT INTO monthly_fx_rates VALUES (?, ?, ?, 1.0, 'WM_Refinitiv_1600_LON')",
            (ds, float(fx_eur[t]), float(fx_usd[t])),
        )
    basis_lvl = 42.5
    for t, ds in enumerate(dates_228):
        basis_lvl = max(12.0, 0.88 * basis_lvl + 0.12 * 44.0 + rng.normal(0.0, 4.8))
        lag_d = int(rng.choice([2, 3, 4], p=[0.55, 0.35, 0.10]))
        cur.execute(
            "INSERT INTO macro_funding_factor_series VALUES (?, ?, ?, ?)",
            (ds, float(d1["g"][t]), round(float(basis_lvl), 3), lag_d),
        )
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()

    # Write benchmark equity factors TSV (4 published UK Carhart factors + SONIA 1M)
    tsv_path = os.path.join(tdir, "uk_benchmark_equity_factors_2008_2026.tsv")
    with open(tsv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["month_end", "uk_mkt_excess_pct", "uk_smb_pct", "uk_hml_pct", "uk_mom_pct", "sonia_1m_pct"])
        for t, ds in enumerate(dates_228):
            w.writerow([
                ds,
                f"{d1['F_pub'][t, 0]:.10f}",
                f"{d1['F_pub'][t, 1]:.10f}",
                f"{d1['F_pub'][t, 2]:.10f}",
                f"{d1['F_pub'][t, 3]:.10f}",
                f"{sonia_mo_pct[t]:.6f}",
            ])

    # Write Step 1 large messy CSV (54,720 rows = 240 x 228)
    csv_path = os.path.join(tdir, "uk_portfolio_monthly_returns_2008_2026.csv")
    R_mat = d1["R"]  # (228, 240) GBP excess returns in %/mo
    admin_pull = {
        "NorthernTrust_LON": "2026-12-31",
        "StateStreet_EDI": "2026-12-31",
        "JPM_InvServ": "2026-12-31",
        "BNYM_LON": "2026-12-30",
        "HSBC_SecServ": "2026-12-29",
    }
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "month_end", "portfolio_code", "administrator_code",
            "reporting_currency", "reported_total_return", "aum_gbp_m", "extract_pull_date",
        ])
        aum_state = np.array([p["aum_base"] for p in portfolios], dtype=float)
        for t, ds in enumerate(dates_228):
            eur_ratio = fx_eur[t + 1] / fx_eur[t]
            usd_ratio = fx_usd[t + 1] / fx_usd[t]
            for i, p in enumerate(portfolios):
                r_gbp_tot_dec = (R_mat[t, i] + sonia_mo_pct[t]) / 100.0
                if p["reporting_currency"] == "EUR":
                    r_loc_dec = (1.0 + r_gbp_tot_dec) / eur_ratio - 1.0
                elif p["reporting_currency"] == "USD":
                    r_loc_dec = (1.0 + r_gbp_tot_dec) / usd_ratio - 1.0
                else:
                    r_loc_dec = r_gbp_tot_dec
                rep_val = r_loc_dec * 100.0 if p["return_unit_basis"] == "PCT" else r_loc_dec
                aum_state[i] = max(18.0, aum_state[i] * (1.0 + 0.35 * r_gbp_tot_dec + rng.normal(0.0, 0.008)))
                pdate = admin_pull[p["administrator_code"]] if t < core.T1 - 1 else "2026-12-31"
                w.writerow([
                    ds, p["portfolio_code"], p["administrator_code"],
                    p["reporting_currency"], f"{rep_val:.10f}", f"{aum_state[i]:.2f}", pdate,
                ])

    return {
        "n_portfolios": core.N1,
        "n_months": core.T1,
        "n_rows_csv1": core.N1 * core.T1,
        "n_dec_portfolios": sum(1 for p in portfolios if p["return_unit_basis"] == "DEC"),
        "n_eur_portfolios": sum(1 for p in portfolios if p["reporting_currency"] == "EUR"),
        "n_usd_portfolios": sum(1 for p in portfolios if p["reporting_currency"] == "USD"),
    }


# ==============================================================================
# STEP 2 PACK FILES (CSV #2, LONDON CALENDAR & FEED CUTOVER TSV)
# ==============================================================================
def write_step2_files(tdir, d2):
    rng = np.random.default_rng(20270902)
    wkdays, hol_map = generate_uk_calendar_2017_2026()
    weights = np.array([w for _, _, w in DAILY_SLEEVES], dtype=float)
    n_slv = len(DAILY_SLEEVES)

    # Generate 10-sleeve daily returns whose exact weighted sum equals d2["Y"][:, 1] on every open day
    Y = d2["Y"]  # (2500, 2): col 0 = dCS (pct pt), col 1 = composite r_t (% NAV)
    cutover_date = dt.date(2021, 1, 4)

    # Sleeve betas to composite return and realistic idiosyncratic daily vol (% NAV)
    slv_beta = np.array([0.92, 1.14, 1.05, 0.98, 0.84, 0.78, 1.38, 1.46, 0.88, 0.08])
    slv_beta = slv_beta / float(weights @ slv_beta)  # ensure sum w_s * slv_beta_s = 1.0
    slv_idio = np.array([0.28, 0.34, 0.31, 0.36, 0.26, 0.22, 0.44, 0.58, 0.29, 0.05])

    cal_path = os.path.join(tdir, "london_trading_calendar_and_feed_cutover.tsv")
    csv_path = os.path.join(tdir, "daily_sterling_credit_and_sleeves_2017_2026.csv")

    open_idx = 0
    n_pre_cut = 0
    n_post_cut = 0
    with open(cal_path, "w", newline="", encoding="utf-8") as cfh, \
         open(csv_path, "w", newline="", encoding="utf-8") as dfh:
        cw = csv.writer(cfh, delimiter="\t", lineterminator="\n")
        dw = csv.writer(dfh, lineterminator="\n")
        cw.writerow([
            "trade_date", "london_market_status", "holiday_name",
            "spread_feed_id", "spread_quote_unit", "settlement_cycle",
        ])
        dw.writerow([
            "trade_date", "sleeve_code", "sleeve_return_pct",
            "sterling_ig_spread_chg", "spread_feed_id", "extract_date",
        ])
        for d in wkdays:
            ds = d.isoformat()
            is_hol = d in hol_map
            is_pre = d < cutover_date
            feed_id = "IBOX_GBP_V1" if is_pre else "IBOX_GBP_V2"
            unit = "bps" if is_pre else "pct_pt"
            cw.writerow([
                ds,
                "CLOSED_BANK_HOLIDAY" if is_hol else "OPEN",
                hol_map.get(d, "NONE"),
                feed_id,
                unit,
                "T+2",
            ])
            if is_hol:
                for scode, _, _ in DAILY_SLEEVES:
                    dw.writerow([ds, scode, "0.0000000000", "0.0000000000", feed_id, "2026-12-31"])
            else:
                dcs = float(Y[open_idx, 0])
                r_comp = float(Y[open_idx, 1])
                open_idx += 1
                if is_pre:
                    n_pre_cut += 1
                    sp_raw = dcs * 100.0
                else:
                    n_post_cut += 1
                    sp_raw = dcs
                # Project idiosyncratic noise orthogonal to weights so sum w_s r_{s,t} == r_comp exactly
                eps = rng.normal(0.0, slv_idio)
                eps -= (float(weights @ eps) / float(weights @ weights)) * weights
                r_slv = slv_beta * r_comp + eps
                # Final residual correction on largest weight sleeve for <1e-13 precision
                diff = r_comp - float(weights @ r_slv)
                r_slv[0] += diff / weights[0]
                for s_i, (scode, _, _) in enumerate(DAILY_SLEEVES):
                    dw.writerow([
                        ds, scode, f"{r_slv[s_i]:.10f}", f"{sp_raw:.10f}", feed_id, "2026-12-31",
                    ])

    assert open_idx == core.T2
    return {
        "n_weekdays": len(wkdays),
        "n_open_days": core.T2,
        "n_holidays": len(hol_map),
        "n_rows_csv2": len(wkdays) * n_slv,
        "n_pre_cutover_open": n_pre_cut,
        "n_post_cutover_open": n_post_cut,
    }


# ==============================================================================
# STEP 3 PACK FILES (MULTI-SHEET XLSX + COUPON/RPI RESET NDJSON)
# ==============================================================================
def write_step3_files(tdir, d3):
    rng = np.random.default_rng(20281103)
    dates_205 = month_ends((2009, 12), core.T3 + 1)
    P = d3["P"]  # (205, 5), P[0] = 0
    TR = 100.0 * np.exp(P)

    # Realistic monthly coupon & RPI-lag accrual fractions per series
    # Series order: Long_Gilts, IG_Credit, Index_Linked, Core_Infra, Liability_Benchmark
    coup_base = np.array([0.0029, 0.0038, 0.0009, 0.0034, 0.0021])
    rpi_base = np.array([0.0000, 0.0000, 0.0027, 0.0019, 0.0024])

    clean = np.zeros_like(TR)
    clean[0, :] = 100.0
    ndjson_rows = []

    # Realistic UK RPI index path (2009-12 = 218.0 -> 2026-12 ~ 396)
    rpi_idx = np.empty(core.T3 + 1)
    rpi_idx[0] = 218.0
    for t in range(1, core.T3 + 1):
        yr = int(dates_205[t][:4])
        drift = 0.0072 if yr in (2022, 2023) else (0.0034 if yr >= 2024 else 0.0024)
        rpi_idx[t] = rpi_idx[t - 1] * math.exp(drift + rng.normal(0.0, 0.0022))

    post_seq = 41000
    for t in range(1, core.T3 + 1):
        ds = dates_205[t]
        rpi_m = max(0.0, (rpi_idx[t] / rpi_idx[t - 1] - 1.0))
        for k, (code, _, _, _, _, _) in enumerate(LDI_SERIES):
            tot_fac = float(TR[t, k] / TR[t - 1, k])
            cf = float(max(0.0003, coup_base[k] + rng.normal(0.0, 0.00025)))
            rf = float(max(0.0, 0.65 * rpi_m + 0.35 * rpi_base[k] + rng.normal(0.0, 0.0002))) if rpi_base[k] > 0 else 0.0
            # Keep clean price positive and realistic
            inc_f = min(cf + rf, max(0.0005, tot_fac - 0.55))
            if rf > 0 and inc_f < cf + rf:
                scale = inc_f / (cf + rf)
                cf *= scale
                rf *= scale
            c_pts = clean[t - 1, k] * cf
            r_pts = clean[t - 1, k] * rf
            clean[t, k] = clean[t - 1, k] * tot_fac - c_pts - r_pts
            post_seq += int(rng.integers(3, 19))
            ndjson_rows.append({
                "month_end": ds,
                "index_code": code,
                "coupon_cash_points": round(float(c_pts), 10),
                "rpi_accrual_points": round(float(r_pts), 10),
                "ex_dividend_flag": 1 if (t % 6 == 0 or k == 3) else 0,
                "posting_ref": f"CSA-TR-{post_seq}",
            })
            # Re-sync clean[t, k] to exact rounded c_pts, r_pts so reconstruction is bit-exact!
            clean[t, k] = clean[t - 1, k] * tot_fac - ndjson_rows[-1]["coupon_cash_points"] - ndjson_rows[-1]["rpi_accrual_points"]

    # Write NDJSON
    nd_path = os.path.join(tdir, "coupon_and_rpi_reset_log.ndjson")
    with open(nd_path, "w", encoding="utf-8") as fh:
        for rec in ndjson_rows:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # Write multi-sheet XLSX
    xlsx_path = os.path.join(tdir, "pension_liability_and_sleeves_2010_2026.xlsx")
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Clean_Price_Indices"
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="D0D7DE")
    bdr = Border(bottom=thin)

    cols = ["month_end"] + [s[0] for s in LDI_SERIES]
    for c_idx, cname in enumerate(cols, 1):
        cell = ws1.cell(1, c_idx, cname)
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.alignment = Alignment(horizontal="center" if c_idx == 1 else "right")
    for t, ds in enumerate(dates_205):
        r_idx = t + 2
        c0 = ws1.cell(r_idx, 1, ds)
        c0.font = body_font
        c0.border = bdr
        for k in range(5):
            cell = ws1.cell(r_idx, k + 2, round(float(clean[t, k]), 10))
            cell.font = body_font
            cell.number_format = "0.0000"
            cell.border = bdr
    ws1.freeze_panes = "A2"
    for c_idx, w_ch in enumerate([14, 20, 20, 24, 24, 25], 1):
        ws1.column_dimensions[get_column_letter(c_idx)].width = w_ch

    ws2 = wb.create_sheet("Sleeve_Metadata")
    mcols = ["index_code", "sleeve_name", "asset_category", "real_asset_hedge_sleeve", "modified_duration_yr", "index_provider"]
    for c_idx, cname in enumerate(mcols, 1):
        cell = ws2.cell(1, c_idx, cname)
        cell.font = hdr_font
        cell.fill = hdr_fill
    for r_i, row in enumerate(LDI_SERIES, 2):
        for c_i, val in enumerate(row, 1):
            cell = ws2.cell(r_i, c_i, val)
            cell.font = body_font
            if c_i == 5:
                cell.number_format = "0.0"
    ws2.freeze_panes = "A2"
    for c_idx, w_ch in enumerate([25, 42, 24, 22, 20, 22], 1):
        ws2.column_dimensions[get_column_letter(c_idx)].width = w_ch

    ws3 = wb.create_sheet("RPI_Indexation_Schedule")
    rcols = ["month_end", "uk_rpi_all_items_index", "indexation_lag_months", "ons_series_code"]
    for c_idx, cname in enumerate(rcols, 1):
        cell = ws3.cell(1, c_idx, cname)
        cell.font = hdr_font
        cell.fill = hdr_fill
    for t, ds in enumerate(dates_205):
        ws3.cell(t + 2, 1, ds).font = body_font
        c2 = ws3.cell(t + 2, 2, round(float(rpi_idx[t]), 2))
        c2.font = body_font
        c2.number_format = "0.00"
        ws3.cell(t + 2, 3, 3).font = body_font
        ws3.cell(t + 2, 4, "CHAW").font = body_font
    ws3.freeze_panes = "A2"
    for c_idx, w_ch in enumerate([14, 24, 22, 16], 1):
        ws3.column_dimensions[get_column_letter(c_idx)].width = w_ch

    wb.save(xlsx_path)
    c_ts, m_ts = PACK_TIMESTAMPS["pension_liability_and_sleeves_2010_2026.xlsx"]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator=PEOPLE["actuary"],
        last_by=PEOPLE["alm"],
        created=c_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=m_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        excel=True,
        company=ORG,
    )
    return {"n_dates_ldi": len(dates_205), "n_ndjson_rows": len(ndjson_rows), "min_clean_price": float(clean.min())}


# ==============================================================================
# MANDATE SCHEDULE JSON & FOUR AUTHENTIC UK BULK-ANNUITY DISTRACTORS
# ==============================================================================
def write_mandate_json_and_distractors(tdir):
    # (2) sleeve_mandate_schedule_2027.json
    sched = {
        "document_ref": CHARTER_REF,
        "institution": ORG,
        "as_of_date": AS_OF_DATE,
        "allocation_cycle": "2027-2031",
        "currency": "GBP",
        "efficiency_hurdle_bps_per_pct_capital": core.H_MIN,
        "solvency_risk_capital_budget_cap_gbp_m": core.B_CAP,
        "credit_shock_horizon_trading_days": 10,
        "credit_shock_confidence_quantile": round(core.Z_99, 6),
        "liability_tracking_horizon_months": core.H_HOR,
        "tie_break_rule": "lower_standalone_solvency_risk_capital_gbp_m",
        "proposed_2027_sleeves": [
            {
                "sleeve_id": sid,
                "sleeve_name": core.SLEEVES[sid]["name"],
                "notional_gbp_m": core.SLEEVES[sid]["N"],
                "base_yield_spread_bps_yr": core.SLEEVES[sid]["y0"],
                "macro_funding_beta": core.SLEEVES[sid]["beta_g"],
                "annual_fee_bps_yr": core.SLEEVES[sid]["fee"],
                "base_non_market_capital_pct": core.SLEEVES[sid]["base"],
                "credit_shock_multiplier": core.SLEEVES[sid]["m_c"],
                "unhedged_liability_multiplier": core.SLEEVES[sid]["u_L"],
            }
            for sid in SLEEVE_ORDER
        ],
        "daily_balance_sheet_composite_weights": [
            {"sleeve_code": sc, "sleeve_name": nm, "weight": wt}
            for sc, nm, wt in DAILY_SLEEVES
        ],
    }
    with open(os.path.join(tdir, "sleeve_mandate_schedule_2027.json"), "w", encoding="utf-8") as fh:
        json.dump(sched, fh, indent=2)
        fh.write("\n")

    rng = np.random.default_rng(20261299)

    # (10) Distractor 1: PRA Solvency UK Matching Adjustment XML
    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<PRASolvencyUKMatchingAdjustmentFiling institution="Caledonian Sterling Assurance plc" frn="202847" reporting_year="2025">',
        '  <Attestation officer="Irene Cook" approval_ref="PRA-MA-2025-8841" filing_date="2026-04-14" basis="PS10_24_Reformed_MA"/>',
        '  <PortfolioSummary total_ma_assets_gbp_m="6842.6" matching_adjustment_bps="118.4" solvency_coverage_ratio_pct="168.7"/>',
        '  <FundamentalSpreadSchedule>',
    ]
    cqs_rows = [
        ("CQS0", "UK Sovereign & Supranational", 1124.5, 14.2, 4.1, 18.3),
        ("CQS1", "AA Corporate & Infrastructure", 1836.2, 31.8, 9.4, 41.2),
        ("CQS2", "A Corporate & Regulated Utilities", 2491.7, 52.6, 15.8, 68.4),
        ("CQS3", "BBB Corporate & Senior Secured", 1390.2, 89.4, 24.7, 114.1),
    ]
    for cqs, desc, mv, base_fs, add_fs, tot_fs in cqs_rows:
        xml_lines.append(
            f'    <CreditQualityStep code="{cqs}" category="{xml_esc(desc)}" market_value_gbp_m="{mv:.1f}" '
            f'base_fundamental_spread_bps="{base_fs:.1f}" notched_addition_bps="{add_fs:.1f}" total_fs_bps="{tot_fs:.1f}"/>'
        )
    xml_lines.extend(['  </FundamentalSpreadSchedule>', '</PRASolvencyUKMatchingAdjustmentFiling>', ''])
    with open(os.path.join(tdir, "pra_solvency_uk_matching_adjustment_2025.xml"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(xml_lines))

    # (11) Distractor 2: UK Longevity Mortality Swaps TSV
    cohorts = [
        ("LON-SWP-014", "Deferred Male 55-59", 312.4, 1.42, 48.5, 11.2, "ReinsuranceGroup_LON"),
        ("LON-SWP-019", "Deferred Female 55-59", 284.7, 1.38, 44.2, 9.8, "ReinsuranceGroup_LON"),
        ("LON-SWP-027", "Deferred Male 60-64", 468.9, 1.47, 52.1, 16.4, "Zurich_UK_Life"),
        ("LON-SWP-031", "Deferred Female 60-64", 421.3, 1.41, 47.8, 14.1, "Zurich_UK_Life"),
        ("LON-SWP-044", "Pensioner Male 65-69", 718.6, 1.54, 59.4, 24.7, "SwissRe_UK"),
        ("LON-SWP-052", "Pensioner Female 65-69", 689.1, 1.49, 55.2, 22.9, "SwissRe_UK"),
        ("LON-SWP-061", "Pensioner Male 70-74", 842.0, 1.58, 63.7, 29.4, "HannoverRe_LON"),
        ("LON-SWP-068", "Pensioner Female 70-74", 796.5, 1.52, 58.9, 27.1, "HannoverRe_LON"),
        ("LON-SWP-077", "Pensioner Male 75-79", 631.8, 1.61, 68.2, 23.8, "MunichRe_UK"),
        ("LON-SWP-083", "Pensioner Female 75-79", 614.2, 1.55, 62.4, 21.5, "MunichRe_UK"),
        ("LON-SWP-091", "Pensioner Male 80-84", 394.6, 1.48, 74.1, 15.9, "SCOR_UK"),
        ("LON-SWP-096", "Pensioner Female 80-84", 418.9, 1.44, 69.8, 16.7, "SCOR_UK"),
        ("LON-SWP-105", "Pensioner Combined 85-89", 247.3, 1.35, 81.6, 10.4, "SwissRe_UK"),
        ("LON-SWP-112", "Pensioner Combined 90+", 118.4, 1.21, 93.4, 5.6, "ReinsuranceGroup_LON"),
    ]
    with open(os.path.join(tdir, "uk_longevity_mortality_swaps_2026.tsv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow([
            "tranche_id", "cohort_band", "notional_pv_gbp_m", "cmi_2024_long_term_rate_pct",
            "fixed_fee_bps_yr", "posted_collateral_gbp_m", "counterparty",
        ])
        for row in cohorts:
            w.writerow(row)

    # (12) Distractor 3: Direct UK Commercial Property Valuations JSON
    cities = ["London", "Edinburgh", "Manchester", "Bristol", "Birmingham", "Leeds", "Glasgow", "Reading"]
    sectors = ["Urban Logistics", "Prime Regional Office", "Foodstore Retail", "Life Science Park", "Build-to-Rent"]
    estates = []
    eid = 301
    for i in range(28):
        eid += int(rng.integers(3, 17))
        val = round(float(rng.uniform(14.5, 92.8)), 2)
        niy = round(float(rng.uniform(4.35, 6.85)), 2)
        estates.append({
            "property_id": f"UKP-EST-{eid}",
            "city": cities[int(rng.integers(0, len(cities)))],
            "sector": sectors[int(rng.integers(0, len(sectors)))],
            "rics_valuation_gbp_m": val,
            "passing_rent_gbp_m": round(val * niy / 100.0, 3),
            "net_initial_yield_pct": niy,
            "wault_years": round(float(rng.uniform(4.2, 16.8)), 1),
            "epc_rating": str(rng.choice(["A", "B", "C"], p=[0.28, 0.54, 0.18])),
            "valuation_date": "2026-12-18",
        })
    with open(os.path.join(tdir, "commercial_property_valuations_2026.json"), "w", encoding="utf-8") as fh:
        json.dump({
            "book_name": "Caledonian Direct UK Property Portfolio",
            "valuer": "Knight Frank & CBRE Joint Panel",
            "as_of_date": "2026-12-18",
            "currency": "GBP",
            "properties": estates,
        }, fh, indent=2)
        fh.write("\n")

    # (13) Distractor 4: Bilateral Repo Haircut Schedule CSV (432 rows)
    dealers = ["Barclays_LON", "NatWest_Markets", "HSBC_UK", "Lloyds_CM", "BNP_Paribas_LON", "LCH_RepoClear"]
    buckets = [
        ("UKT_0_5Y", "Gilt", 1.25), ("UKT_5_15Y", "Gilt", 2.40), ("UKT_15Y_PLUS", "Gilt", 4.15),
        ("UKTI_0_10Y", "Linker", 2.85), ("UKTI_10Y_PLUS", "Linker", 5.20), ("SUPRA_AAA", "Supra", 3.10),
        ("CORP_AA_SHORT", "IG_Corp", 4.50), ("CORP_AA_LONG", "IG_Corp", 6.75), ("CORP_A_SHORT", "IG_Corp", 5.80),
        ("CORP_A_LONG", "IG_Corp", 8.40), ("CORP_BBB_SHORT", "IG_Corp", 9.25), ("CORP_BBB_LONG", "IG_Corp", 12.60),
        ("ABS_AAA_UK", "Securitised", 7.40), ("COVERED_UK", "Covered", 4.20), ("HOUSING_ASSOC", "Social", 7.90),
        ("LOCAL_AUTH", "Public", 3.85), ("UNIV_BOND_GBP", "HigherEd", 8.15), ("INFRA_SENIOR", "Infra", 10.50),
    ]
    qtrs = ["2026-03-31", "2026-06-30", "2026-09-30", "2026-12-30"]
    with open(os.path.join(tdir, "collateral_repo_haircut_schedule_2026.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "effective_date", "counterparty", "collateral_bucket", "asset_type",
            "haircut_pct", "sonia_spread_bps", "max_tenor_days",
        ])
        for qd in qtrs:
            for dlr in dealers:
                d_off = rng.uniform(-0.35, 0.45)
                for bcode, atype, hbase in buckets:
                    hc = round(max(0.75, hbase + d_off + rng.normal(0.0, 0.18)), 2)
                    sp = round(max(2.0, 4.5 + 1.35 * hc + rng.normal(0.0, 1.1)), 1)
                    tn = int(rng.choice([30, 90, 180, 365]))
                    w.writerow([qd, dlr, bcode, atype, f"{hc:.2f}", f"{sp:.1f}", tn])


# ==============================================================================
# GOVERNING CHARTER PDF (10-12 PAGES, PURE BUSINESS WHAT ONLY, ZERO METHOD HINTS)
# ==============================================================================
def write_charter_pdf(tdir):
    NAVY = rl_colors.HexColor("#1B365D")
    SLATE = rl_colors.HexColor("#334E68")
    INK = rl_colors.HexColor("#1F2933")
    MUTED = rl_colors.HexColor("#52606D")

    s_title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=17, textColor=NAVY, spaceBefore=6, spaceAfter=6)
    s_sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=10.5, textColor=SLATE, spaceBefore=0, spaceAfter=10)
    s_h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=12.5, textColor=NAVY, spaceBefore=12, spaceAfter=5)
    s_h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.2, textColor=SLATE, spaceBefore=8, spaceAfter=4)
    s_body = ParagraphStyle("b", fontName="Helvetica", fontSize=9.2, textColor=INK, spaceBefore=0, spaceAfter=5.5, leading=13.2)
    s_note = ParagraphStyle("n", fontName="Helvetica-Oblique", fontSize=8.3, textColor=MUTED, spaceBefore=2, spaceAfter=6, leading=11.5)
    s_cell = ParagraphStyle("c", fontName="Helvetica", fontSize=8.2, textColor=INK, leading=10.5)
    s_chdr = ParagraphStyle("ch", fontName="Helvetica-Bold", fontSize=8.2, textColor=NAVY, leading=10.5)

    def mk_table(headers, rows, widths):
        data = [[Paragraph(h, s_chdr) for h in headers]]
        for r in rows:
            data.append([Paragraph(str(x), s_cell) for x in r])
        return Table(data, colWidths=widths)

    story = []

    # Page 1: Cover & Governance Summary
    story.append(Paragraph("CALEDONIAN STERLING ASSURANCE PLC", s_sub))
    story.append(Paragraph("2027 Balance-Sheet Capital Allocation Charter", s_title))
    story.append(Paragraph(
        f"Investment Committee Standing Mandate {CHARTER_REF} | Effective 1 January 2027 | As-of Date: 31 December 2026",
        s_sub,
    ))
    story.append(Spacer(1, 8))
    story.append(mk_table(
        ["Document Control Field", "Governing Entry"],
        [
            ["Issuing Body", "Investment Committee, Caledonian Sterling Assurance plc (Edinburgh and London)"],
            ["Document Reference", f"{CHARTER_REF} (Board Approved 18 December 2026)"],
            ["Evaluation As-Of Date", "31 December 2026 (2026-12-31); Forward Allocation Cycle: 2027-2031 (5.0 years / 60 months)"],
            ["Reporting Currency", "Pounds Sterling (GBP)"],
            ["Binding Capital Budget Cap", "GBP 195.0 million standalone solvency risk capital across approved 2027 sleeves"],
            ["Minimum Efficiency Hurdle", "58.0 bps/yr of expected net excess return per 1.0% of standalone solvency risk capital"],
            ["Executive Signatories", f"{PEOPLE['chair']} (IC Chair), {PEOPLE['cro']} (CRO), {PEOPLE['alm']} (Head of ALM), {PEOPLE['actuary']} (Chief Actuary)"],
        ],
        [155, 335],
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Purpose and Binding Authority", s_h1))
    story.append(Paragraph(
        "This Charter establishes the binding economic definitions, balance-sheet capital formulas, scope boundaries, "
        "and governance rules governing Caledonian Sterling Assurance plc's 2027-2031 balance-sheet expansion review. "
        "Caledonian Sterling Assurance plc underwrites UK defined-benefit bulk-purchase annuities and manages a sterling "
        "asset-liability balance sheet calibrated to multi-year pension cash-flow commitments. For the five-year allocation "
        "cycle commencing 1 January 2027, the Investment Committee must issue a formal program authorization verdict "
        "(Authorize Full Core Expansion, Modify Expansion Slate, or Hold at Anchor Sleeve) under the standing 58.0 efficiency "
        "hurdle and binding GBP 195.0 million solvency risk-capital budget cap, identifying each sleeve's authorization call.",
        s_body,
    ))
    story.append(Paragraph(
        "All financial metrics, definitions, unit conventions, and aggregation identities stated in Sections 1 through 7 "
        "bind the Investment Committee submission and risk-engine onboarding schedule. Analytical estimation procedures are "
        "the professional responsibility of the Quantitative Investment Research and ALM desk, subject solely to the exact "
        "economic target quantities and data-reconciliation bases established herein.",
        s_body,
    ))

    # Page 2: Section 1 - Candidate Sleeves and Scope Exclusions
    story.append(PageBreak())
    story.append(Paragraph("Section 1. Mandate Scope, Proposed 2027 Sleeves, and Exclusions", s_h1))
    story.append(Paragraph("1.1 Discrete Sleeve Approval Structure", s_h2))
    story.append(Paragraph(
        "Five discrete balance-sheet sleeves have been proposed for deployment effective 1 January 2027 through 31 December 2031, "
        "comprising three core expansion sleeves (Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset "
        "Liability Overlay), one defensive standing anchor (Core Gilt-Plus Anchor Sleeve), and one high-beta tactical overlay "
        "(Tactical Credit-Macro Sleeve). Each sleeve is evaluated on an all-or-nothing binary approval basis at its filed notional "
        "commitment N_j (GBP millions). Fractional sleeve scaling, partial-notional commitments, and custom re-sizing are outside "
        "the authority of this review.",
        s_body,
    ))
    sleeve_rows = []
    for sid in SLEEVE_ORDER:
        p = core.SLEEVES[sid]
        sleeve_rows.append([
            p["name"], f"{p['N']:.1f}", f"{p['y0']:.1f}", f"{p['beta_g']:.2f}",
            f"{p['fee']:.1f}", f"{p['base']:.2f}%", f"{p['m_c']:.2f}", f"{p['u_L']:.2f}",
        ])
    story.append(KeepTogether([
        Paragraph("Table 1.1: Filed 2027 Proposed Balance-Sheet Sleeve Parameters", s_h2),
        mk_table(
            ["Proposed Sleeve", "Notional (GBP m)", "Base Yield y0 (bps/yr)", "Funding Beta", "Fee (bps/yr)", "Base Cap (%)", "Credit Mult m_c", "Liab Mult u_L"],
            sleeve_rows,
            [115, 55, 58, 50, 48, 54, 55, 55],
        ),
    ]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("1.2 Operational Descriptions of Candidate Sleeves", s_h2))
    descs = [
        ("Macro-Funding Premia Sleeve (GBP 920.0m, Core Expansion):", "Allocated to systematic UK and cross-market institutional funding-liquidity return streams carrying an active Macro-Funding Liquidity Factor exposure of 0.65 per unit notional, low unhedged liability-tracking load (0.20), and 28.0 bps/yr management and custody fees."),
        ("Sterling Corporate Carry Sleeve (GBP 860.0m, Core Expansion):", "Long-only investment-grade sterling corporate credit carry sleeve delivering 545.0 bps/yr base spread over SONIA, zero active macro-funding factor exposure, 0.72 credit-shock capital multiplier, and 26.0 bps/yr all-in fees."),
        ("Real-Asset Liability Overlay (GBP 820.0m, Core Expansion):", "Inflation-sensitive UK real-asset and linker overlay sleeve generating 525.0 bps/yr base excess yield, 0.12 credit-shock multiplier, and 1.65 exposure to the balance sheet's 5-year liability-surplus tracking volatility."),
        ("Core Gilt-Plus Anchor Sleeve (GBP 860.0m, Defensive Anchor):", "Conservative long-gilt-plus liquidity anchor delivering 405.0 bps/yr base spread, low credit multiplier (0.10), low unhedged liability multiplier (0.18), 6.05% base non-market solvency capital, and 18.0 bps/yr fees."),
        ("Tactical Credit-Macro Sleeve (GBP 780.0m, High-Beta Overlay):", "Concentrated credit-macro overlay combining 625.0 bps/yr base spread with 0.11 macro-funding exposure, 1.50 credit-shock multiplier, 2.80 unhedged liability-tracking multiplier, and 30.0 bps/yr fees."),
    ]
    for hd, bd in descs:
        story.append(Paragraph(f"<b>{hd}</b> {bd}", s_body))

    story.append(Paragraph("1.3 Explicit Scope Exclusions", s_h2))
    story.append(Paragraph(
        "The following balance-sheet schedules and regulatory filings sit outside the scope of this 2027 sleeve authorization "
        "decision and shall neither modify sleeve expected returns nor enter the solvency risk-capital budget calculation: "
        "(i) Prudential Regulation Authority (PRA) Solvency UK Matching Adjustment fundamental-spread attestations and "
        "credit-quality-step filings; (ii) UK pension longevity and mortality swap reinsurance tranches and longevity collateral "
        "postings; (iii) direct UK commercial real estate physical property holdings valued under RICS Red Book appraisals; and "
        "(iv) overnight or term bilateral gilt and corporate repo collateral haircut schedules maintained by Treasury for cash "
        "liquidity management. All five proposed sleeves are evaluated strictly on the net excess-return and standalone solvency "
        "risk-capital definitions set out in Sections 2 through 5.",
        s_body,
    ))

    # Page 3: Section 2 - Capital Efficiency Objective, Hurdle, and Binding Budget Rule
    story.append(PageBreak())
    story.append(Paragraph("Section 2. Capital Efficiency Objective, Hurdle, and Program Verdict Rule", s_h1))
    story.append(Paragraph("2.1 Sleeve Expected Net Return and Standalone Solvency Risk Capital", s_h2))
    story.append(Paragraph(
        "Each proposed sleeve j is evaluated over the forward five-year cycle (2027-2031) from three balance-sheet risk-system "
        "calibrations defined in Sections 3, 4, and 5: (1) the annualized cross-sectional risk premium of the Macro-Funding "
        "Liquidity Factor, lambda_g (bps/yr); (2) the 2027 10-day 99% credit-shock solvency capital ratio, CC_cred (% of NAV); "
        "and (3) the optimal 5-year annualized liability-surplus tracking-error volatility, TE_opt_5y (%/yr).",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Expected Net Annual Excess Return (bps/yr over SONIA):</b><br/>"
        "Net_Ret_j = y0_j + beta_g_j * lambda_g - fee_j",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Standalone Solvency Risk Capital Ratio (% of sleeve notional):</b><br/>"
        "C_j = sqrt( base_j^2 + (m_c_j * CC_cred)^2 + (u_L_j * TE_opt_5y)^2 )",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Standalone Solvency Risk Capital Charge (GBP millions):</b><br/>"
        "SC_j = N_j * C_j / 100.0",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Capital Efficiency Ratio (bps/yr of net excess return per 1.0% of standalone solvency risk capital):</b><br/>"
        "Eff_j = Net_Ret_j / C_j",
        s_body,
    ))
    story.append(Paragraph(
        "Note on units: y0_j, fee_j, lambda_g, and Net_Ret_j are expressed in basis points per year (bps/yr). "
        "base_j, CC_cred, TE_opt_5y, and C_j are expressed in percentage points (for example, 6.10 denotes 6.10%). "
        "Notional N_j and standalone solvency capital SC_j are expressed in GBP millions. Eff_j is expressed in bps/yr per "
        "1.0% of solvency risk capital. Unrounded intermediate figures must be carried throughout all four formulas.",
        s_note,
    ))

    story.append(Paragraph("2.2 Hurdle Screening, Ranking, and Program Authorization Verdicts", s_h2))
    story.append(Paragraph(
        "The Investment Committee approves sleeves strictly through the following three-step standing protocol:",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Step A (Minimum Efficiency Hurdle):</b> Any proposed sleeve with Eff_j strictly below H_min = 58.0 bps/yr per 1.0% "
        "of standalone solvency risk capital is disqualified and rejected regardless of remaining capital budget.",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Step B (Descending Efficiency Ranking and Tie-Break):</b> All qualifying sleeves (Eff_j >= 58.0) are ordered in "
        "strictly descending order of Eff_j. If two qualifying sleeves achieve an identical Eff_j to full numeric precision, "
        "the sleeve with the lower standalone solvency risk capital SC_j (GBP millions) ranks ahead.",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Step C (Sequential Budget Cap Approval and Program Verdict):</b> Starting at rank 1, each qualifying sleeve is "
        "approved if and only if adding its standalone solvency risk capital SC_j keeps cumulative approved solvency risk capital "
        "at or below the binding budget cap B_cap = GBP 195.0 million. Any qualifying sleeve whose addition would push cumulative "
        "solvency risk capital above GBP 195.0 million is skipped (capped out), and any lower-ranked qualifying sleeve that fits "
        "within remaining headroom is tested in rank order. The resulting approved slate maps directly to the Investment "
        "Committee's formal 2027 program verdict: (1) <b>Authorize Full Core Expansion</b> when all three core expansion sleeves "
        "are approved within the GBP 195.0 million cap while Tactical Credit-Macro remains below 58.0; (2) <b>Modify Expansion "
        "Slate</b> when one or two core expansion sleeves qualify alongside the anchor sleeve; (3) <b>Hold at Anchor Sleeve</b> "
        "when none of the three core expansion sleeves qualifies above 58.0; or (4) <b>Authorize Tactical Overhaul</b> if "
        "Tactical Credit-Macro clears the 58.0 hurdle and enters the approved slate.",
        s_body,
    ))

    # Page 4: Section 3 - Macro-Funding Liquidity Factor
    story.append(PageBreak())
    story.append(Paragraph("Section 3. Macro-Funding Liquidity Factor Risk Premium and Replicating Sharpe", s_h1))
    story.append(Paragraph("3.1 Investable Universe, Window, and Reconciliation Basis", s_h2))
    story.append(Paragraph(
        "The cross-sectional asset-pricing evaluation covers all 240 active UK and European institutional equity and multi-asset "
        "portfolios recorded across the 228 consecutive monthly return periods from January 2008 (2008-01-31) through December 2026 "
        "(2026-12-31). Third-party fund administrators report monthly total returns in each portfolio's designated reporting currency "
        "(GBP, EUR, or USD) and reporting unit basis (percentage points where 1.00 equals 1.00% per month, or decimal fractions where "
        "0.01 equals 1.00% per month), as maintained in the portfolio universe master registry.",
        s_body,
    ))
    story.append(Paragraph(
        "Before estimation, every portfolio's monthly total return must be placed on a uniform GBP monthly excess-return basis "
        "in percentage points per month (1.00 = 1.00%/mo = 100 bps/mo) as follows: (i) place every return on a decimal fraction "
        "basis (divide percentage-reported returns by 100); (ii) for non-GBP portfolios, translate local-currency total return "
        "r_loc into GBP total return using exact multiplicative WM/Refinitiv 16:00 London month-end spot FX rates (GBP per unit "
        "of foreign currency): r_gbp = (1 + r_loc) * (FX_t / FX_{t-1}) - 1; (iii) convert r_gbp to percentage points (multiply by "
        "100) and subtract the matching month's 1-month SONIA risk-free rate (in percentage points per month) to obtain GBP monthly "
        "excess return R_{i,t}.",
        s_body,
    ))
    story.append(Paragraph("3.2 Common Unit Scale and Target Quantities", s_h2))
    story.append(Paragraph(
        "All reconciled monthly portfolio excess returns R_{i,t}, published benchmark equity factors, and the Macro-Funding "
        "Liquidity Factor series g_t are expressed on the identical monthly percentage-return scale (1.00 = 1.00% per month). "
        "On this common scale, factor exposures beta_g are dimensionless, and annualized risk premia in basis points per year "
        "equal 1,200 times monthly percentage points (equivalently 120,000 times monthly decimal if both returns and g_t are "
        "scaled to decimal).",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Required Outputs (Section 3):</b><br/>"
        "(a) <b>Annualized Cross-Sectional Risk Premium (lambda_g, bps/yr):</b> The annualized risk premium per unit of "
        "dimensionless exposure to the Macro-Funding Liquidity Factor priced across the 240-portfolio investable universe over "
        "2008-01 through 2026-12. This figure enters Net_Ret_j in Section 2.<br/>"
        "(b) <b>Replicating-Portfolio Annualized Sharpe Ratio (SR_g):</b> The annualized risk-adjusted return ratio (annualized "
        "expected excess return divided by annualized return volatility) of the investable portfolio replicating the Macro-Funding "
        "Liquidity Factor across the 240-portfolio universe over 2008-01 through 2026-12.",
        s_body,
    ))

    # Page 5: Section 4 - Sterling Credit-Funding Sensitivity & 10-Day Capital
    story.append(PageBreak())
    story.append(Paragraph("Section 4. Sterling Credit-Funding Sensitivity and 10-Day Solvency Capital", s_h1))
    story.append(Paragraph("4.1 Daily Balance-Sheet Universe, Holiday Calendar, and Feed Cutover", s_h2))
    story.append(Paragraph(
        "Daily market risk calibration covers the ten-year trading window from 2017 through 2026 across all 2,500 open London "
        "trading days. Rows falling on UK bank-holiday closures logged in the London operational trading calendar represent "
        "non-trading carry-overs and are excluded prior to daily return and spread calibration.",
        s_body,
    ))
    story.append(Paragraph(
        "Daily sleeve returns are reported in percentage points of NAV (1.00 = 1.00% of NAV). The aggregate daily balance-sheet "
        "composite return on each open London trading day is defined as the fixed-weight sum r_t = sum_{s=1}^{10} w_s * r_{s,t} "
        "using the standing ten-sleeve balance-sheet weights listed in Table 4.1 (summing exactly to 1.0000). On 4 January 2021 "
        "(2021-01-04), the market-data vendor transitioned its sterling investment-grade corporate credit-funding spread change feed "
        "from basis-point quotes (feed IBOX_GBP_V1) to percentage-point quotes (feed IBOX_GBP_V2). Prior to calibration, all "
        "pre-cutover basis-point quotes must be divided by 100 so that every open trading day is expressed uniformly in percentage "
        "points (+1.00 equals a +100 bps widening in sterling corporate credit-funding spreads).",
        s_body,
    ))
    slv_tbl_rows = [[nm, f"{wt*100:.2f}%", f"{wt:.4f}"] for _, nm, wt in DAILY_SLEEVES]
    slv_tbl_rows.append(["Aggregate Balance-Sheet Composite", "100.00%", "1.0000"])
    story.append(KeepTogether([
        Paragraph("Table 4.1: Standing Ten-Sleeve Daily Balance-Sheet Composite Weights", s_h2),
        mk_table(["Balance-Sheet Sleeve Description", "Weight (%)", "Decimal Weight"], slv_tbl_rows, [300, 95, 95]),
    ]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("4.2 Target Credit-Shock Quantities", s_h2))
    story.append(Paragraph(
        "<b>Required Outputs (Section 4):</b><br/>"
        "(a) <b>Direct 1-Day Sterling Credit-Spread Sensitivity (beta_cred, % of NAV per +100 bps):</b> The composite balance-sheet "
        "portfolio's direct 1-day NAV return response (in percentage points of NAV) to a +100 bps (+1.00 percentage-point) "
        "widening in sterling corporate credit-funding spreads, holding independent non-credit balance-sheet return shocks fixed.<br/>"
        "(b) <b>2027 10-Day 99% Credit-Shock Solvency Capital Ratio (CC_cred, % of NAV):</b> Defined by the standing Solvency "
        "stress scaling formula CC_cred = 2.326348 * sqrt(10) * sigma_{dNAV,cred}, where 2.326348 is the exact one-sided 99% "
        "standard normal quantile, 10 is the ten-trading-day stress horizon, and sigma_{dNAV,cred} (% of NAV per trading day) is "
        "the daily balance-sheet composite NAV-return volatility attributable exclusively to standalone sterling corporate "
        "credit-funding spread shocks (with all independent non-credit balance-sheet return shocks set to zero). CC_cred enters "
        "C_j in Section 2.",
        s_body,
    ))

    # Page 6: Section 5 - Five-Year Liability Hedging (clean English names only, zero raw column headers!)
    story.append(PageBreak())
    story.append(Paragraph("Section 5. Five-Year Multi-Asset Liability Hedging Calibration", s_h1))
    story.append(Paragraph("5.1 LDI Asset Sleeves, Liability Benchmark, and Total-Return Reconstruction", s_h2))
    story.append(Paragraph(
        "Long-horizon liability-driven investment (LDI) hedging is calibrated over the 205 month-end valuation dates from "
        "31 December 2009 (2009-12-31) through 31 December 2026 (2026-12-31), supplying 204 consecutive monthly return periods "
        "(January 2010 through December 2026) across four investable LDI asset sleeves and Caledonian Sterling Assurance's "
        "UK bulk-annuity liability benchmark (Table 5.1).",
        s_body,
    ))
    ldi_rows = [[nm, cat, rf, f"{dur:.1f} yr", prov] for _, nm, cat, rf, dur, prov in LDI_SERIES]
    story.append(KeepTogether([
        Paragraph("Table 5.1: LDI Asset Sleeves and Bulk-Annuity Liability Benchmark", s_h2),
        mk_table(["Sleeve Description", "Asset Category", "Real Asset?", "Mod Dur", "Benchmark Provider"], ldi_rows, [168, 100, 62, 55, 105]),
    ]))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "The standing LDI pricing workbook records month-end clean price levels (base 100.0000 at 2009-12-31), while monthly "
        "coupon distributions and 3-month-lagged UK RPI indexation accruals are posted in the companion monthly reset log. "
        "All five series must be evaluated on a full total-return basis inclusive of reinvested monthly coupons and RPI accruals. "
        "Setting TR_{k,0} = 100.0 at 2009-12-31, each subsequent month-end total-return index level is reconstructed iteratively as:<br/>"
        "TR_{k,t} = TR_{k,t-1} * (Clean Price_{k,t} + Coupon Cash_{k,t} + RPI Accrual_{k,t}) / Clean Price_{k,t-1}<br/>"
        "and the cumulative natural-log total-return index is defined as P_{k,t} = ln(TR_{k,t} / 100.0).",
        s_body,
    ))
    story.append(Paragraph("5.2 Five-Year Horizon Tracking-Error Objective and Target Quantities", s_h2))
    story.append(Paragraph(
        "For any fully invested static weight vector w = (w_1, w_2, w_3, w_4) across the four investable LDI asset sleeves "
        "(w_1 = UK Long-Dated Conventional Gilts, w_2 = Sterling Long Investment-Grade Credit, w_3 = UK Over-15Y Index-Linked "
        "Gilts, w_4 = UK Regulated Core Infrastructure) satisfying w_1 + w_2 + w_3 + w_4 = 1.0, the annualized 5-year (60-month, "
        "2027-2031) log total-return liability-surplus tracking-error volatility is defined as:<br/>"
        "TE_5y(w) = sqrt( Var_t[ sum_{i=1}^4 w_i * (P_{i,t+60} - P_{i,t}) - (P_{L,t+60} - P_{L,t}) ] / 5.0 )",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Required Outputs (Section 5):</b><br/>"
        "(a) <b>Optimal 5-Year Annualized Liability-Surplus Tracking-Error Volatility (TE_opt_5y, %/yr):</b> The minimum "
        "achievable value of TE_5y(w) across all fully invested allocations over the 60-month (5.0-year) horizon. "
        "TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the balance-sheet position at "
        "31 December 2026, not the historical spread of past 5-year windows. TE_opt_5y enters C_j in Section 2.<br/>"
        "(b) <b>Optimal 5-Year Combined Real-Asset Allocation (h_real_5y, %):</b> The combined percentage allocation to the two "
        "designated real-asset sleeves (UK Over-15Y Index-Linked Gilts plus UK Regulated Core Infrastructure) at the 5-year "
        "minimum-tracking-error optimum.",
        s_body,
    ))

    # Page 7: Section 6 - Deliverables, Governance & Quarterly Monitoring
    story.append(PageBreak())
    story.append(Paragraph("Section 6. Investment Committee Deliverables and Governance Controls", s_h1))
    story.append(Paragraph("6.1 Required Deliverables and Operational Interfaces", s_h2))
    story.append(Paragraph(
        "Submissions for the January 2027 Investment Committee allocation vote must provide three mutually reconciled work products "
        "carrying one exact set of unrounded calculations throughout:",
        s_body,
    ))
    story.append(mk_table(
        ["Deliverable Type", "Operational Consumer", "Required Content"],
        [
            ["Risk-Engine CSV", "Enterprise Capital & Risk Engine", "One row per proposed 2027 sleeve carrying notional, expected net return, standalone solvency capital ratio, solvency capital charge (GBP m), capital efficiency ratio, hurdle pass status, efficiency rank, cumulative capital, and final binary authorization call."],
            ["Supporting Workbook (.xlsx)", "ALM, Actuarial & Risk Validation", "Opening executive decision summary carrying the program authorization verdict, approved count, approved slate, and six headline calibration figures, followed by live formula-linked schedules for sleeve allocation, Macro-Funding factor pricing, credit-shock calibration, 5-year liability hedging, and notes/exclusions."],
            ["Investment Committee Deck (.pptx)", "Investment Committee Trustees", "Concise widescreen executive briefing opening on slide 1 with the program verdict, approved slate, budget utilization, and all six headline figures, followed by decision bridge, calibration evidence, sensitivity headroom, and 2027 implementation controls."],
        ],
        [105, 115, 270],
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph("6.2 Implementation Timeline and Post-Approval Balance-Sheet Controls", s_h2))
    story.append(Paragraph(
        "Following formal Investment Committee sign-off on 12 January 2027, Treasury and ALM Operations will load the approved "
        "sleeve CSV into the Risk Engine prior to 18 January 2027 funding commitments. Quarterly compliance checks will track "
        "aggregate solvency risk capital against the GBP 195.0 million ceiling, verify that actual balance-sheet sleeve weights "
        "remain within +/- 1.5 percentage points of the Table 4.1 composite target, and escalate any quarter-end efficiency "
        "deterioration below 58.0 bps/yr per 1.0% solvency capital to the Chief Risk Officer within five London business days.",
        s_body,
    ))
    story.append(KeepTogether([
        Paragraph("Table 6.1: 2027 Governance Milestone and Sign-Off Schedule", s_h2),
        mk_table(
            ["Milestone", "Target Date", "Responsible Officer", "Governance Artifact"],
            [
                ["Charter Freeze & Data Cut", "31 December 2026", f"{PEOPLE['alm']} (Head of ALM)", f"{CHARTER_REF} & Market Extracts"],
                ["Quantitative Calibration Pack", "6 January 2027", f"{PEOPLE['cro']} (CRO)", "CSV, Workbook, and IC Slide Deck"],
                ["Actuarial Liability Sign-Off", "8 January 2027", f"{PEOPLE['actuary']} (Chief Actuary)", "5-Year Surplus Hedge Attestation"],
                ["Investment Committee Vote", "12 January 2027", f"{PEOPLE['chair']} (IC Chair)", "2027 Program Authorization Resolution"],
                ["Risk-Engine Limit Activation", "18 January 2027", f"{PEOPLE['cro']} (CRO)", "Production Capital Cap Lock (GBP 195m)"],
                ["First Quarterly Review", "31 March 2027", f"{PEOPLE['alm']} (Head of ALM)", "Q1 2027 Capital Utilization Report"],
            ],
            [125, 85, 130, 150],
        ),
    ]))

    # Page 8: Section 7 - Market-Data Custody, FX & Operational Standards
    story.append(PageBreak())
    story.append(Paragraph("Section 7. Custody Administration, FX Translation, and Cutover Standards", s_h1))
    story.append(Paragraph("7.1 Third-Party Fund Administration and Currency Translation Protocol", s_h2))
    story.append(Paragraph(
        "Caledonian Sterling Assurance plc's 240-portfolio investable return panel is compiled from five institutional custody and "
        "fund-accounting administrators operating across Edinburgh and London (Northern Trust London, State Street Edinburgh, BNY "
        "Mellon London, HSBC Securities Services, and J.P. Morgan Investor Services). Administrators deliver monthly total-return "
        "statements in each mandate's base accounting currency (GBP, EUR, or USD) and house unit convention (percentage points or "
        "decimal fractions). All translations to sterling must apply exact multiplicative WM/Refinitiv 16:00 London month-end "
        "spot fixings rather than additive FX approximations, using the prior month-end fixing as denominator for January 2008 "
        "onward (requiring December 2007 month-end spot fixings as initial anchors).",
        s_body,
    ))
    story.append(Paragraph("7.2 London Market-Data Vendor Cutover and Settlement Calendar", s_h2))
    story.append(Paragraph(
        "Sterling corporate credit-funding spread changes are sourced from Caledonian's fixed-income market-data warehouse. Prior "
        "to 4 January 2021, legacy vendor feed IBOX_GBP_V1 published daily spread movements in basis points; effective 4 January "
        "2021, upgraded vendor feed IBOX_GBP_V2 standardized daily spread movements in percentage points (+1.00 representing +100 "
        "bps). In May 2024, North American cross-border equity custody settlement transitioned from T+2 to T+1 while London "
        "sterling gilt and corporate bond settlement remained on T+2 without altering daily NAV close timestamps or UK bank-holiday "
        "market closure rules.",
        s_body,
    ))
    story.append(Paragraph("7.3 Actuarial RPI Indexation and Cash-Flow Posting Governance", s_h2))
    story.append(Paragraph(
        "Index-linked gilt holdings, regulated UK core infrastructure concessions, and Caledonian Sterling Assurance's bulk-purchase "
        "annuity pension liabilities reference the UK Office for National Statistics Retail Prices Index (All Items, CHAW) on a "
        "standard three-month publication lag. Clean price indices published in the LDI workbook exclude accrued coupon payments "
        "and monthly RPI uplift; both income streams are maintained separately in the custody cash-flow ledger and reinvested at "
        "each month-end valuation close per Section 5.1.",
        s_body,
    ))

    # Page 9: Appendix A - Institutional Mandate Classification Reference
    story.append(PageBreak())
    story.append(Paragraph("Appendix A. Institutional Portfolio Buckets and Regulatory Boundaries", s_h1))
    story.append(Paragraph("A.1 Investable Universe Mandate Categories", s_h2))
    story.append(Paragraph(
        "The 240 active institutional portfolios span six standing UK and European mandate categories monitored by the Investment "
        "Research Desk for cross-sectional risk-premium calibration. All six categories carry equal cross-sectional weight in "
        "Section 3 evaluations and remain continuously active throughout the 2008-2026 evaluation window.",
        s_body,
    ))
    story.append(mk_table(
        ["Mandate Category", "Primary Investment Scope", "Predominant Accounting Currencies", "Custody Reporting Basis"],
        [
            ["UK All-Cap Core", "FTSE All-Share institutional mandates", "GBP (primary), EUR/USD feeders", "Mixed PCT / DEC"],
            ["UK Mid & Small Growth", "UK mid-cap and smaller companies", "GBP (primary)", "Mixed PCT / DEC"],
            ["UK Income & Value", "High-dividend sterling equity mandates", "GBP (primary), EUR sleeves", "Mixed PCT / DEC"],
            ["Pan-European Institutional", "Developed Europe ex-UK and UK blend", "EUR (primary), GBP share classes", "Mixed PCT / DEC"],
            ["Global Active Quantitative", "Developed-market systematic equity", "USD (primary), GBP hedged/unhedged", "Mixed PCT / DEC"],
            ["Sterling Multi-Asset Equity", "Flexible sterling institutional equity", "GBP (primary), EUR/USD", "Mixed PCT / DEC"],
        ],
        [118, 132, 130, 110],
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph("A.2 Separation from Statutory Solvency UK Reporting Books", s_h2))
    story.append(Paragraph(
        "Caledonian Sterling Assurance plc maintains separate actuarial and Treasury reporting extracts for regulatory oversight "
        "and liquidity operations, including PRA Solvency UK Matching Adjustment filings (PS10/24 reformed basis), longevity swap "
        "reinsurance collateral schedules, RICS Red Book direct commercial property appraisals, and bilateral gilt/corporate repo "
        "haircut schedules. Those four operational workstreams are governed under separate Board Risk Committee charters and are "
        "excluded from this 2027 sleeve authorization vote per Section 1.3.",
        s_body,
    ))

    # Page 10: Appendix B - Authorization Governance & Escalation Matrix
    story.append(PageBreak())
    story.append(Paragraph("Appendix B. Solvency Capital Authorization Matrix and Escalation Protocol", s_h1))
    story.append(Paragraph("B.1 Standing Program Verdict Governance Matrix", s_h2))
    story.append(Paragraph(
        "Table B.1 summarizes the exact operational consequences of each Section 2.2 Investment Committee program verdict for "
        "Treasury funding, Risk Engine capital locking, and Board Risk Committee notification.",
        s_body,
    ))
    story.append(mk_table(
        ["Program Verdict", "Qualifying Condition (Section 2.2)", "Treasury & Risk Engine Action", "Escalation Authority"],
        [
            ["Authorize Full Core Expansion", "All three core expansion sleeves clear 58.0 and fit within GBP 195.0m cap; Tactical Credit-Macro < 58.0", "Activate all 3 core sleeves on 18 Jan 2027; lock GBP 195.0m cap; hold Core Gilt-Plus capped out", "Investment Committee Chair"],
            ["Modify Expansion Slate", "1 or 2 core expansion sleeves clear 58.0; Core Gilt-Plus swaps in under GBP 195.0m cap", "Deploy qualifying subset only; resubmit excluded sleeves in Q3 2027 review", "IC Chair & Chief Risk Officer"],
            ["Hold at Anchor Sleeve", "Zero core expansion sleeves clear 58.0 hurdle; only Core Gilt-Plus Anchor qualifies", "Suspend expansion funding; deploy Core Gilt-Plus Anchor liquidity reserve only", "Full Board Risk Committee"],
            ["Authorize Tactical Overhaul", "Tactical Credit-Macro clears 58.0 hurdle and qualifies for capital cap inclusion", "Trigger mandatory Board-level risk appetite waiver prior to any funding", "Board of Directors"],
        ],
        [112, 138, 145, 95],
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph("B.2 Standing Interpretation, Rounding, and Sign-Off", s_h2))
    story.append(Paragraph(
        "All six headline calibration figures and all five sleeve efficiency and solvency capital outputs must reconcile identically "
        "between the risk-engine CSV, the supporting workbook, and the Investment Committee slide deck. Where a reporting table "
        "displays two decimal places for bps/yr, percentages, or GBP millions (or four decimal places for dimensionless ratios), "
        "the underlying arithmetic must retain full double precision prior to final display rounding.",
        s_body,
    ))
    story.append(Spacer(1, 14))
    story.append(mk_table(
        ["Signatory", "Office", "Sign-Off Date", "Authorization Scope"],
        [
            [PEOPLE["chair"], "Chair, Investment Committee", "29 December 2026", "Overall Charter Approval & Vote Chair"],
            [PEOPLE["cro"], "Chief Risk Officer", "29 December 2026", "Solvency Risk-Capital Cap & Stress Rules"],
            [PEOPLE["alm"], "Head of ALM & Quantitative Solutions", "29 December 2026", "Portfolio, Credit & LDI Calibration Scope"],
            [PEOPLE["actuary"], "Chief Actuary", "29 December 2026", "Liability Benchmark & Regulatory Boundary"],
        ],
        [110, 145, 90, 145],
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"Issued under Standing Resolution {CHARTER_REF}, Caledonian Sterling Assurance plc, Edinburgh and London, 29 December 2026.",
        s_note,
    ))

    pdf_path = os.path.join(tdir, "caledonian_2027_capital_allocation_charter.pdf")
    c_ts, m_ts = PACK_TIMESTAMPS["caledonian_2027_capital_allocation_charter.pdf"]
    officepdf.build(
        path=pdf_path,
        story=story,
        title="Caledonian Sterling Assurance plc - 2027 Balance-Sheet Capital Allocation Charter",
        author=PEOPLE["chair"],
        subject=f"Standing Allocation Mandate {CHARTER_REF}",
        footer=f"Caledonian Sterling Assurance plc | {CHARTER_REF} | Confidential",
        created=c_ts,
        modified=m_ts,
        producer="LibreOffice 26.2",
        header=f"Caledonian Sterling Assurance plc  |  2027 Capital Allocation Charter ({CHARTER_REF})",
        page_of=True,
    )


# ==============================================================================
# GOLDEN DELIVERABLES: CSV, WORKBOOK (.XLSX), AND SLIDE DECK (.PPTX)
# ==============================================================================
def build_golden_csv(gdir, aux):
    lam_g, _ = aux["s1"]["golden"]
    _, cc_cred = aux["s2"]["golden"]
    te_5y, _ = aux["s3"]["golden"]
    eff, sc, net = core.eval_sleeves(lam_g, cc_cred, te_5y)
    slate = set(aux["slate_gold"])

    # Rank all 5 sleeves by descending Eff_j (tie-break lower SC_j)
    ranked = sorted(SLEEVE_ORDER, key=lambda k: (-eff[k], sc[k], k))
    cum_approved = 0.0
    rows = []
    for rnk, sid in enumerate(ranked, 1):
        p = core.SLEEVES[sid]
        c_pct = math.sqrt(p["base"] ** 2 + (p["m_c"] * cc_cred) ** 2 + (p["u_L"] * te_5y) ** 2)
        hurdle_pass = eff[sid] >= core.H_MIN
        approved = sid in slate
        if approved:
            cum_approved += sc[sid]
            status = "APPROVED"
        elif hurdle_pass:
            status = "CAPPED_OUT"
        else:
            status = "REJECTED_HURDLE"
        rows.append({
            "efficiency_rank": rnk,
            "sleeve_id": sid,
            "sleeve_name": p["name"],
            "notional_gbp_m": f"{p['N']:.2f}",
            "net_expected_excess_return_bps_yr": f"{net[sid]:.2f}",
            "solvency_capital_ratio_pct": f"{c_pct:.4f}",
            "standalone_solvency_capital_gbp_m": f"{sc[sid]:.2f}",
            "capital_efficiency_bps_per_pct_cap": f"{eff[sid]:.2f}",
            "efficiency_hurdle_bps_per_pct_cap": f"{core.H_MIN:.2f}",
            "passes_hurdle": "true" if hurdle_pass else "false",
            "cumulative_approved_capital_gbp_m": f"{cum_approved:.2f}",
            "budget_cap_gbp_m": f"{core.B_CAP:.2f}",
            "approval_status": status,
            "approved_flag": "true" if approved else "false",
            "approved_slate_count": len(slate),
            "program_verdict": "Authorize Full Core Expansion",
        })

    out_path = os.path.join(gdir, "caledonian_2027_sleeve_approvals.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def build_golden_xlsx(gdir, aux, csv_rows, pack_stats):
    s1, s2, s3 = aux["s1"], aux["s2"], aux["s3"]
    lam_g, sr_g = s1["golden"]
    b_cred, cc_cred = s2["golden"]
    te_5y, hr_5y = s3["golden"]
    w_opt = s3["w_gold"]
    slate_names = [core.SLEEVES[k]["name"] for k in sorted(aux["slate_gold"], key=lambda k: -aux["eff_gold"][k])]

    wb = openpyxl.Workbook()
    f_title = Font(name="Calibri", size=14, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=10, italic=True, color="52606D")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1F2933")
    f_body = Font(name="Calibri", size=10, color="1F2933")
    f_good = Font(name="Calibri", size=10, bold=True, color="0B5D1E")
    f_warn = Font(name="Calibri", size=10, bold=True, color="8A4B08")
    f_bad = Font(name="Calibri", size=10, bold=True, color="9B1C1C")

    fl_navy = PatternFill("solid", fgColor="1B365D")
    fl_sub = PatternFill("solid", fgColor="EBF1F6")
    fl_good = PatternFill("solid", fgColor="E6F4EA")
    fl_warn = PatternFill("solid", fgColor="FEF3C7")
    fl_bad = PatternFill("solid", fgColor="FDE8E8")
    fl_alt = PatternFill("solid", fgColor="F8FAFC")

    thin = Side(style="thin", color="CBD5E1")
    med_navy = Side(style="medium", color="1B365D")
    bdr_row = Border(bottom=thin)
    bdr_tot = Border(top=thin, bottom=med_navy)

    def style_hdr(ws, row, cols):
        for c in range(1, cols + 1):
            cell = ws.cell(row, c)
            cell.font = f_hdr
            cell.fill = fl_navy
            cell.alignment = Alignment(horizontal="center" if c > 1 else "left", vertical="center", wrap_text=True)

    # ------------------------------------------------------------------
    # Sheet 0: 00 Executive Decision (active on open)
    # ------------------------------------------------------------------
    ws0 = wb.active
    ws0.title = "00 Executive Decision"
    ws0["A1"] = "Caledonian Sterling Assurance plc - 2027 Constrained Balance-Sheet Sleeve Allocation"
    ws0["A1"].font = f_title
    ws0["A2"] = f"Mandate {CHARTER_REF} | As-of {AS_OF_DATE} | Forward Cycle: 2027-2031 (5 Years) | Currency: GBP"
    ws0["A2"].font = f_sub

    ws0["A4"] = "RECOMMENDATION"
    ws0["A4"].font = f_sec
    ws0["A5"] = (
        "Program Verdict: Authorize Full Core Expansion. Approve three of the five proposed 2027 balance-sheet sleeves "
        "(Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset Liability Overlay) under the GBP 195.0 million "
        "solvency risk-capital cap, capping out the Core Gilt-Plus Anchor Sleeve and rejecting the Tactical Credit-Macro Sleeve."
    )
    ws0["A5"].font = f_good
    ws0["A5"].fill = fl_good
    ws0["A5"].alignment = Alignment(wrap_text=True, vertical="center")
    ws0.merge_cells("A5:H5")
    ws0.row_dimensions[5].height = 38

    ws0["A7"] = "Headline Capital Allocation Decision Metrics"
    ws0["A7"].font = f_sec
    style_hdr(ws0, 8, 5)
    for c_i, h in enumerate(["Metric", "Approved Value", "Unit / Scope", "Benchmark / Cap", "Workbook Source"], 1):
        ws0.cell(8, c_i, h)
    kpi_rows = [
        ("Approved 2027 Sleeve Count", "='01 Sleeve Allocation'!L14", "sleeves of 5 proposed", "Verdict: Authorize Full Core Expansion", "01 Sleeve Allocation!L14"),
        ("Approved 2027 Slate", ", ".join(slate_names), "Ranked Eff_j order", "Exact Knapsack == Greedy", "01 Sleeve Allocation!B7:B9"),
        ("Cumulative Approved Solvency Capital", "='01 Sleeve Allocation'!J14", "GBP millions", "Cap: GBP 195.00m", "01 Sleeve Allocation!J14"),
        ("Remaining Solvency Capital Headroom", "=195-'01 Sleeve Allocation'!J14", "GBP millions", "Core Gilt-Plus needs GBP 52.61m", "01 Sleeve Allocation!J15"),
        ("Total Approved Expected Net Return", "='01 Sleeve Allocation'!M14", "GBP millions/yr", "Hurdle: 58.00 bps/%", "01 Sleeve Allocation!M14"),
    ]
    for r_off, (m, val, u, cap, src) in enumerate(kpi_rows, 9):
        ws0.cell(r_off, 1, m).font = f_bold
        c_val = ws0.cell(r_off, 2, val)
        c_val.font = f_bold
        if r_off == 9:
            c_val.number_format = "0"
        elif r_off == 10:
            c_val.alignment = Alignment(wrap_text=True, vertical="center")
            ws0.row_dimensions[10].height = 30
        elif r_off in (11, 12, 13):
            c_val.number_format = "#,##0.00"
        ws0.cell(r_off, 3, u).font = f_body
        ws0.cell(r_off, 4, cap).font = f_body
        ws0.cell(r_off, 5, src).font = f_sub
        for c_i in range(1, 6):
            ws0.cell(r_off, c_i).border = bdr_row

    ws0["A15"] = "Six Headline Balance-Sheet Calibration Figures"
    ws0["A15"].font = f_sec
    style_hdr(ws0, 16, 6)
    for c_i, h in enumerate(["Calibration Quantity", "Calibrated Estimate", "Unit", "Model Sensitivity Range", "Primary Estimator", "Schedule Link"], 1):
        ws0.cell(16, c_i, h)
    cal_rows = [
        ("Macro-Funding Liquidity Factor Risk Premium (lambda_g)", "='02 Macro Factor Pricing'!C6", "bps/yr", "508.2 to 609.2 bps/yr", "Giglio-Xiu 3-Pass (Bai-Ng K=6)", "02 Macro Factor Pricing!C6"),
        ("Macro-Funding Replicating-Portfolio Sharpe Ratio (SR_g)", "='02 Macro Factor Pricing'!C7", "annualized Sharpe", "0.6351 to 0.7835", "Giglio-Xiu 3-Pass (K=6)", "02 Macro Factor Pricing!C7"),
        ("Direct 1-Day Sterling Credit-Spread Sensitivity (beta_cred)", "='03 Credit Shock Calibration'!C6", "% NAV per +100 bps", "-3.924% to -3.670%", "Fernandez-Steel Skew-t PML", "03 Credit Shock Calibration!C6"),
        ("2027 10-Day 99% Credit-Shock Solvency Capital (CC_cred)", "='03 Credit Shock Calibration'!C7", "% of NAV", "6.750% to 7.445%", "Skew-t PML Equilibrium Vol", "03 Credit Shock Calibration!C7"),
        ("Optimal 5-Year Liability Tracking Volatility (TE_opt_5y)", "='04 Liability Horizon Hedge'!C6", "%/yr", "2.888% to 3.428%/yr", "Johansen VECM (p=1, r=2, H=60)", "04 Liability Horizon Hedge!C6"),
        ("Optimal 5-Year Real-Asset Hedge Allocation (h_real_5y)", "='04 Liability Horizon Hedge'!C7", "% of LDI portfolio", "52.30% to 69.10%", "Linkers + Core Infrastructure", "04 Liability Horizon Hedge!C7"),
    ]
    fmts = ["0.00", "0.0000", "0.0000", "0.0000", "0.0000", "0.00"]
    for idx_r, (q, fml, u, bnd, est, lnk) in enumerate(cal_rows):
        r_i = 17 + idx_r
        ws0.cell(r_i, 1, q).font = f_body
        c_v = ws0.cell(r_i, 2, fml)
        c_v.font = f_bold
        c_v.number_format = fmts[idx_r]
        ws0.cell(r_i, 3, u).font = f_body
        ws0.cell(r_i, 4, bnd).font = f_body
        ws0.cell(r_i, 5, est).font = f_body
        ws0.cell(r_i, 6, lnk).font = f_sub
        for c_i in range(1, 7):
            ws0.cell(r_i, c_i).border = bdr_row
            if idx_r % 2 == 1:
                ws0.cell(r_i, c_i).fill = fl_alt

    ws0.freeze_panes = "A4"
    for c_i, w_ch in enumerate([48, 40, 22, 34, 30, 28, 10, 10], 1):
        ws0.column_dimensions[get_column_letter(c_i)].width = w_ch

    # ------------------------------------------------------------------
    # Sheet 1: 01 Sleeve Allocation (100% live formulas!)
    # ------------------------------------------------------------------
    ws1 = wb.create_sheet("01 Sleeve Allocation")
    ws1["A1"] = "2027 Balance-Sheet Sleeve Capital Efficiency & Budget Cap Schedule"
    ws1["A1"].font = f_title
    ws1["A2"] = "Live Mandate Equations: NetRet = y0 + beta_g * lambda_g - fee | C = sqrt(base^2 + (m_c*CC)^2 + (u_L*TE)^2) | SC = N*C/100 | Eff = NetRet/C"
    ws1["A2"].font = f_sub

    # Live parameter block in row 4
    ws1["A4"] = "lambda_g"; ws1["B4"] = "='02 Macro Factor Pricing'!C6"; ws1["B4"].number_format = "0.00"
    ws1["C4"] = "CC_cred (%)"; ws1["D4"] = "='03 Credit Shock Calibration'!C7"; ws1["D4"].number_format = "0.0000"
    ws1["E4"] = "TE_5y (%/yr)"; ws1["F4"] = "='04 Liability Horizon Hedge'!C6"; ws1["F4"].number_format = "0.0000"
    ws1["G4"] = "H_min"; ws1["H4"] = core.H_MIN; ws1["H4"].number_format = "0.00"
    ws1["I4"] = "B_cap (m)"; ws1["J4"] = core.B_CAP; ws1["J4"].number_format = "#,##0.00"
    for c_i in range(1, 11):
        ws1.cell(4, c_i).font = f_bold if c_i % 2 == 0 else f_sub
        ws1.cell(4, c_i).fill = fl_sub

    s1_hdrs = [
        "Rank", "Proposed Sleeve", "Notional N (GBP m)", "Base y0 (bps/yr)", "Funding beta_g",
        "Fee (bps/yr)", "Base Cap (%)", "m_c", "u_L",
        "SC_j (GBP m)", "Eff_j (bps/%)", "Approved (1/0)", "Net Return (GBP m/yr)", "Decision Status",
    ]
    style_hdr(ws1, 6, len(s1_hdrs))
    for c_i, h in enumerate(s1_hdrs, 1):
        ws1.cell(6, c_i, h)

    # Order rows by exact rank (7..11)
    ranked_keys = sorted(SLEEVE_ORDER, key=lambda k: (-aux["eff_gold"][k], aux["sc_gold"][k], k))
    for idx_s, sid in enumerate(ranked_keys):
        r = 7 + idx_s
        p = core.SLEEVES[sid]
        ws1.cell(r, 1, idx_s + 1).number_format = "0"
        ws1.cell(r, 2, p["name"])
        ws1.cell(r, 3, p["N"]).number_format = "#,##0.00"
        ws1.cell(r, 4, p["y0"]).number_format = "0.00"
        ws1.cell(r, 5, p["beta_g"]).number_format = "0.00"
        ws1.cell(r, 6, p["fee"]).number_format = "0.00"
        ws1.cell(r, 7, p["base"]).number_format = "0.00"
        ws1.cell(r, 8, p["m_c"]).number_format = "0.00"
        ws1.cell(r, 9, p["u_L"]).number_format = "0.00"
        ws1.cell(r, 10, f"=C{r}*SQRT(G{r}^2+(H{r}*$D$4)^2+(I{r}*$F$4)^2)/100").number_format = "#,##0.00"
        ws1.cell(r, 11, f"=(D{r}+E{r}*$B$4-F{r})/SQRT(G{r}^2+(H{r}*$D$4)^2+(I{r}*$F$4)^2)").number_format = "0.00"
        if r == 7:
            ws1.cell(r, 12, f"=IF(AND(K{r}>=$H$4,J{r}<=$J$4),1,0)").number_format = "0"
        else:
            ws1.cell(r, 12, f"=IF(AND(K{r}>=$H$4,SUMPRODUCT($J$7:J{r-1},$L$7:L{r-1})+J{r}<=$J$4),1,0)").number_format = "0"
        ws1.cell(r, 13, f"=C{r}*(D{r}+E{r}*$B$4-F{r})/10000").number_format = "#,##0.00"
        ws1.cell(r, 14, f'=IF(L{r}=1,"APPROVED",IF(K{r}>=$H$4,"CAPPED_OUT","REJECTED_HURDLE"))')

        st_is_app = sid in aux["slate_gold"]
        st_is_hur = aux["eff_gold"][sid] >= core.H_MIN
        for c_i in range(1, 15):
            cell = ws1.cell(r, c_i)
            cell.font = f_body
            cell.border = bdr_row
        c_st = ws1.cell(r, 14)
        c_st.font = f_good if st_is_app else (f_warn if st_is_hur else f_bad)
        c_st.fill = fl_good if st_is_app else (fl_warn if st_is_hur else fl_bad)

    ws1.cell(14, 2, "APPROVED SLATE TOTAL").font = f_bold
    ws1.cell(14, 3, "=SUMPRODUCT(C7:C11,L7:L11)").number_format = "#,##0.00"
    ws1.cell(14, 10, "=SUMPRODUCT(J7:J11,L7:L11)").number_format = "#,##0.00"
    ws1.cell(14, 11, "=M14*100/J14").number_format = "0.00"
    ws1.cell(14, 12, "=SUM(L7:L11)").number_format = "0"
    ws1.cell(14, 13, "=SUMPRODUCT(M7:M11,L7:L11)").number_format = "#,##0.00"
    ws1.cell(14, 14, "3 OF 5 APPROVED").font = f_good
    for c_i in range(1, 15):
        ws1.cell(14, c_i).font = f_bold
        ws1.cell(14, c_i).border = bdr_tot
        ws1.cell(14, c_i).fill = fl_sub

    ws1.cell(15, 2, "Remaining Cap Headroom (GBP m)").font = f_sub
    ws1.cell(15, 10, "=J4-J14").number_format = "#,##0.00"
    ws1.cell(15, 10).font = f_bold
    ws1.freeze_panes = "A7"
    for c_i, w_ch in enumerate([12, 30, 16, 15, 13, 12, 12, 9, 11, 14, 13, 13, 18, 18], 1):
        ws1.column_dimensions[get_column_letter(c_i)].width = w_ch

    # ------------------------------------------------------------------
    # Sheet 2: 02 Macro Factor Pricing
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("02 Macro Factor Pricing")
    ws2["A1"] = "Macro-Funding Liquidity Factor Cross-Sectional Pricing (2008-01 to 2026-12)"
    ws2["A1"].font = f_title
    ws2["A2"] = f"240 UK/European Portfolios x 228 Months ({pack_stats['n_rows_csv1']:,} rows) | GBP Excess Returns over 1M SONIA"
    ws2["A2"].font = f_sub

    style_hdr(ws2, 5, 4)
    for c_i, h in enumerate(["Parameter / Diagnostic", "Symbol", "Estimate", "Notes"], 1):
        ws2.cell(5, c_i, h)
    s2_sum = [
        ("Annualized Cross-Sectional Risk Premium", "lambda_g", lam_g, "bps/yr (Giglio-Xiu 3-Pass, Bai-Ng K=6)", "0.00"),
        ("Replicating-Portfolio Annualized Sharpe Ratio", "SR_g", sr_g, "Annualized expected excess return / vol", "0.0000"),
        ("Bai-Ng IC_p2 Selected Latent Factor Rank", "K_hat", s1["k_bn"], "PC1..4 = 90.6% variance; 2 unlisted high-Sharpe factors", "0"),
        ("5th Eigenvalue / Marchenko-Pastur Upper Edge", "e5 / MP", s1["diag"]["e5_over_mp"], "Strongly above bulk noise edge (1.00x)", "0.00"),
        ("6th Eigenvalue / Marchenko-Pastur Upper Edge", "e6 / MP", s1["diag"]["e6_over_mp"], "Strongly above bulk noise edge (1.00x)", "0.00"),
        ("7th Eigenvalue / Marchenko-Pastur Upper Edge", "e7 / MP", s1["diag"]["e7_over_mp"], "Inside idiosyncratic bulk", "0.00"),
        ("5-Factor Carhart+g Residual Max Eigenvalue / MP", "e_res5 / MP", s1["diag"]["res_e5_over_mp"], "Rejects 4-benchmark completeness (vs K=6 1.00x)", "0.00"),
        ("6-Factor Residual Max Eigenvalue / MP", "e_res6 / MP", s1["diag"]["res_e6_over_mp"], "Clean random-matrix closure", "0.00"),
        ("5-Fold CV Tracking MSE: RidgeCV vs PCR-6", "MSE_ridge", s1["diag"]["mse_ridge"], f"RidgeCV wins CV ({s1['diag']['mse_ridge']:.3f} < PCR-6 {s1['diag']['mse_pcr6']:.3f}) while shrinking lambda_g 66%", "0.000"),
    ]
    for idx_r, (nm, sym, val, nt, fmt) in enumerate(s2_sum, 6):
        ws2.cell(idx_r, 1, nm).font = f_bold if idx_r <= 7 else f_body
        ws2.cell(idx_r, 2, sym).font = f_sub
        cv = ws2.cell(idx_r, 3, val)
        cv.font = f_bold if idx_r <= 7 else f_body
        cv.number_format = fmt
        ws2.cell(idx_r, 4, nt).font = f_body
        for c_i in range(1, 5):
            ws2.cell(idx_r, c_i).border = bdr_row

    ws2["A17"] = "Selected Model Sensitivities and Benchmark Comparisons"
    ws2["A17"].font = f_sec
    style_hdr(ws2, 18, 4)
    for c_i, h in enumerate(["Pricing Specification", "lambda_g (bps/yr)", "SR_g", "Model Role"], 1):
        ws2.cell(18, c_i, h)
    s1_bench = [
        ("Giglio-Xiu 3-Pass (Bai-Ng K=6)", s1["variants"]["GX_K6"], "Primary Specification", f_good),
        ("Giglio-Xiu 3-Pass (K=10 Factors)", s1["variants"]["GX_K10"], "Sensitivity Check (Same Slate)", f_good),
        ("Giglio-Xiu 3-Pass (K=6, GLS Weighting)", s1["variants"]["GX_K6_GLS"], "Sensitivity Check (Same Slate)", f_good),
        ("Lettau-Pelger Risk-Premium PCA (gamma=10)", s1["variants"]["RP_PCA_g10"], "Sensitivity Check (Same Slate)", f_good),
        ("Supervised PCA (Top 200 Portfolios)", s1["variants"]["Supervised_PCA_200"], "Sensitivity Check (Same Slate)", f_good),
        ("5-Fold CV Ridge Mimicking Portfolio", s1["rivals"]["ridge_cv"], "Rejected (Shrinks Unlisted Factors)", f_bad),
        ("Scree-Elbow 4-Factor PCA (90.6% Var)", s1["rivals"]["gx_k4"], "Rejected (Misses e5/e6 Bulk Spike)", f_bad),
        ("5-Factor Carhart+g Fama-MacBeth OLS", s1["rivals"]["fm5_ols"], "Rejected (8.63x Residual Spike)", f_bad),
        ("Univariate Fama-MacBeth OLS", s1["rivals"]["univ_fm"], "Rejected (Omitted Factors + Noise)", f_bad),
    ]
    for idx_b, (lbl, (vl, vs), role, rfnt) in enumerate(s1_bench, 19):
        ws2.cell(idx_b, 1, lbl).font = f_bold if idx_b == 19 else f_body
        c1 = ws2.cell(idx_b, 2, vl); c1.number_format = "0.00"; c1.font = f_bold if idx_b == 19 else f_body
        c2 = ws2.cell(idx_b, 3, vs); c2.number_format = "0.0000"; c2.font = f_bold if idx_b == 19 else f_body
        ws2.cell(idx_b, 4, role).font = rfnt
        for c_i in range(1, 5):
            ws2.cell(idx_b, c_i).border = bdr_row
    ws2.freeze_panes = "A6"
    for c_i, w_ch in enumerate([46, 18, 16, 56], 1):
        ws2.column_dimensions[get_column_letter(c_i)].width = w_ch

    # ------------------------------------------------------------------
    # Sheet 3: 03 Credit Shock Calibration
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("03 Credit Shock Calibration")
    ws3["A1"] = "Sterling Credit-Funding Shock Sensitivity & 10-Day 99% Solvency Capital (2017-2026)"
    ws3["A1"].font = f_title
    ws3["A2"] = f"{pack_stats['n_open_days']:,} Open London Trading Days ({pack_stats['n_holidays']} UK Bank Holidays Excluded) | Pre-2021 bps Feed Cutover Reconciled"
    ws3["A2"].font = f_sub

    style_hdr(ws3, 5, 4)
    for c_i, h in enumerate(["Parameter / Diagnostic", "Symbol", "Estimate", "Notes"], 1):
        ws3.cell(5, c_i, h)
    s3_sum = [
        ("Direct 1-Day Sterling Credit-Spread Sensitivity", "beta_cred", b_cred, "% of NAV per +100 bps (Fernandez-Steel Skew-t PML)", "0.0000"),
        ("2027 10-Day 99% Credit-Shock Solvency Capital", "CC_cred", cc_cred, "% of NAV = 2.326348 * sqrt(10) * |beta/(1-alpha*beta)| * sigma_e1", "0.0000"),
        ("Simultaneous Equity-to-Spread Feedback Slope", "alpha_cred", s2["alpha_gold"], "+100 bps spread widening per +1% NAV return", "0.0000"),
        ("Exogenous Daily Credit-Spread Shock Volatility", "sigma_e1", s2["sig1_gold"], "Percentage points per open London trading day", "0.0000"),
        ("Loop Stability Product |alpha * beta|", "|a*b|", abs(s2["diag"]["ab_loop"]), "Uniquely < 1.0 (swapped labeling = 2.20 > 1 explosive)", "0.0000"),
        ("Structural Squared-Shock Correlation", "Corr(e1^2,e2^2)", s2["diag"]["corr_sq_gold"], "Near zero (vs OLS/Cholesky +0.6058, DCC-GARCH +0.5975)", "0.0000"),
        ("Skew-t PML vs Gaussian Log-Likelihood Gain", "dLL", s2["diag"]["dLL_skewt_vs_gauss"], "Strongly rejects Gaussian reduced-form equivalence", "0.0"),
        ("Lagged-Return 2SLS First-Stage F-Statistic", "F_lag_IV", s2["diag"]["F_lag_iv"], "Efficient daily markets render lagged IV uninformative", "0.00"),
    ]
    for idx_r, (nm, sym, val, nt, fmt) in enumerate(s3_sum, 6):
        ws3.cell(idx_r, 1, nm).font = f_bold if idx_r <= 7 else f_body
        ws3.cell(idx_r, 2, sym).font = f_sub
        cv = ws3.cell(idx_r, 3, val)
        cv.font = f_bold if idx_r <= 7 else f_body
        cv.number_format = fmt
        ws3.cell(idx_r, 4, nt).font = f_body
        for c_i in range(1, 5):
            ws3.cell(idx_r, c_i).border = bdr_row

    ws3["A16"] = "Selected Unmixing Sensitivities and Reduced-Form Benchmarks"
    ws3["A16"].font = f_sec
    style_hdr(ws3, 17, 4)
    for c_i, h in enumerate(["Identification Specification", "beta_cred (% per +100 bps)", "CC_cred (% NAV)", "Model Role"], 1):
        ws3.cell(17, c_i, h)
    s2_bench = [
        ("Fernandez-Steel Skew-t PML", s2["variants"]["Skew_t_PML"], "Primary Specification", f_good),
        ("Symmetric Student-t PML", s2["variants"]["Student_t_PML"], "Sensitivity Check (Same Slate)", f_good),
        ("Generalized Error Distribution (GED) PML", s2["variants"]["GED_PML"], "Sensitivity Check (Same Slate)", f_good),
        ("JADE Higher-Order Cumulant ICA", s2["variants"]["JADE_ICA"], "Sensitivity Check (Same Slate)", f_good),
        ("Sentana-Fiorentini Structural GARCH-MLE", s2["variants"]["Sentana_Fiorentini_GARCH"], "Sensitivity Check (Same Slate)", f_good),
        ("Daily OLS / VAR Cholesky (Credit First)", s2["rivals"]["ols_chol_ce"], "Rejected (Corr(e1^2,e2^2)=+0.606)", f_bad),
        ("Single-Equation Student-t Regression", s2["rivals"]["student_t_reg"], "Rejected (Ignores Simultaneity)", f_bad),
        ("Reduced-Form DCC-GARCH + Cholesky", s2["rivals"]["dcc_garch_chol"], "Rejected (Corr(e1^2,e2^2)=+0.598)", f_bad),
    ]
    for idx_b, (lbl, (vb, vc), role, rfnt) in enumerate(s2_bench, 18):
        ws3.cell(idx_b, 1, lbl).font = f_bold if idx_b == 18 else f_body
        c1 = ws3.cell(idx_b, 2, vb); c1.number_format = "0.0000"; c1.font = f_bold if idx_b == 18 else f_body
        c2 = ws3.cell(idx_b, 3, vc); c2.number_format = "0.0000"; c2.font = f_bold if idx_b == 18 else f_body
        ws3.cell(idx_b, 4, role).font = rfnt
        for c_i in range(1, 5):
            ws3.cell(idx_b, c_i).border = bdr_row
    ws3.freeze_panes = "A6"
    for c_i, w_ch in enumerate([44, 24, 18, 56], 1):
        ws3.column_dimensions[get_column_letter(c_i)].width = w_ch

    # ------------------------------------------------------------------
    # Sheet 4: 04 Liability Horizon Hedge
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("04 Liability Horizon Hedge")
    ws4["A1"] = "Five-Year (60-Month) Liability-Surplus Tracking-Error Optimization (2010-2026)"
    ws4["A1"].font = f_title
    ws4["A2"] = "205 Month-End Total-Return Log Indices (204 Monthly Returns) | Clean Prices + Reinvested Coupons & UK RPI Accruals"
    ws4["A2"].font = f_sub

    style_hdr(ws4, 5, 4)
    for c_i, h in enumerate(["Parameter / Diagnostic", "Symbol", "Estimate", "Notes"], 1):
        ws4.cell(5, c_i, h)
    s4_sum = [
        ("Optimal 5-Year Liability Tracking-Error Volatility", "TE_opt_5y", te_5y, "%/yr (Johansen VECM p=1, r=2, H=60 months)", "0.0000"),
        ("Optimal 5-Year Combined Real-Asset Allocation", "h_real_5y", "=SUM(C19:C20)*100", "% of LDI portfolio (UK Index-Linked Gilts + Core Infra)", "0.00"),
        ("Johansen Trace Statistic (H0: r = 0)", "Trace(0)", s3["diag"]["trace"][0], "Critical value 69.82 at 5% (strongly rejected)", "0.00"),
        ("Johansen Trace Statistic (H0: r <= 1)", "Trace(1)", s3["diag"]["trace"][1], "Critical value 47.86 at 5% (rejected -> rank r = 2)", "0.00"),
        ("Johansen Trace Statistic (H0: r <= 2)", "Trace(2)", s3["diag"]["trace"][2], "Critical value 29.80 at 5% (accepted)", "0.00"),
        ("Most Negative Pairwise Spread ADF t-Stat (10 pairs)", "minPairADF", s3["diag"]["min_pair_adf"], "All 10 pairwise spreads test I(1) (> -2.88)", "0.00"),
        ("Realized 36-Month OOS Surplus TE (VECM vs 1M MVO)", "OOS36_VECM", s3["diag"]["oos36_vecm"], f"%/yr vs 1M MVO {s3['diag']['oos36_1m']:.2f}%/yr and VAR(1)-diff {s3['diag']['oos36_vd']:.2f}%/yr", "0.00"),
    ]
    for idx_r, (nm, sym, val, nt, fmt) in enumerate(s4_sum, 6):
        ws4.cell(idx_r, 1, nm).font = f_bold if idx_r <= 7 else f_body
        ws4.cell(idx_r, 2, sym).font = f_sub
        cv = ws4.cell(idx_r, 3, val)
        cv.font = f_bold if idx_r <= 7 else f_body
        cv.number_format = fmt
        ws4.cell(idx_r, 4, nt).font = f_body
        for c_i in range(1, 5):
            ws4.cell(idx_r, c_i).border = bdr_row

    ws4["A15"] = "Optimal 5-Year LDI Asset Sleeve Weights (Unconstrained == Long-Only)"
    ws4["A15"].font = f_sec
    style_hdr(ws4, 16, 4)
    for c_i, h in enumerate(["LDI Asset Sleeve", "Real Asset?", "Optimal 5Y Weight", "Weight (%)"], 1):
        ws4.cell(16, c_i, h)
    for k in range(4):
        r_i = 17 + k
        ws4.cell(r_i, 1, LDI_SERIES[k][1]).font = f_body
        ws4.cell(r_i, 2, LDI_SERIES[k][3]).font = f_body
        cw = ws4.cell(r_i, 3, float(w_opt[k])); cw.number_format = "0.0000"; cw.font = f_bold
        cp = ws4.cell(r_i, 4, f"=C{r_i}*100"); cp.number_format = "0.00"; cp.font = f_body
    ws4.cell(21, 1, "TOTAL LDI PORTFOLIO").font = f_bold
    ws4.cell(21, 3, "=SUM(C17:C20)").number_format = "0.0000"; ws4.cell(21, 3).font = f_bold
    ws4.cell(21, 4, "=SUM(D17:D20)").number_format = "0.00"; ws4.cell(21, 4).font = f_bold

    ws4["A23"] = "Selected Multi-Horizon Sensitivities and Short-Run Benchmarks"
    ws4["A23"].font = f_sec
    style_hdr(ws4, 24, 4)
    for c_i, h in enumerate(["Horizon Model Specification", "TE_opt_5y (%/yr)", "h_real_5y (%)", "Model Role"], 1):
        ws4.cell(24, c_i, h)
    s3_bench = [
        ("Johansen VECM (p=1, r=2, Unrestricted Const)", s3["variants"]["Johansen_VECM_p1_r2"], "Primary Specification", f_good),
        ("Johansen VECM (p=2, r=2)", s3["variants"]["Johansen_VECM_p2_r2"], "Sensitivity Check (Same Slate)", f_good),
        ("Johansen VECM (p=1, Restricted Const)", s3["variants"]["Johansen_VECM_p1_RC"], "Sensitivity Check (Same Slate)", f_good),
        ("Stock-Watson DOLS (q=2) + ECM", s3["variants"]["DOLS_q2_ECM"], "Sensitivity Check (Same Slate)", f_good),
        ("Phillips-Hansen FMOLS (bw=4) + ECM", s3["variants"]["FMOLS_bw4_ECM"], "Sensitivity Check (Same Slate)", f_good),
        ("1-Month Covariance MVO (Short-Run)", s3["rivals"]["mvo_1m"], "Rejected (29.53%/yr 36M OOS TE)", f_bad),
        ("VAR(1) in First Differences", s3["rivals"]["var1_diff"], "Rejected (22.24%/yr 36M OOS TE)", f_bad),
        ("Overlapping 12-Month Covariance MVO", s3["rivals"]["overlap_12m"], "Rejected (Under-Weights Real Assets)", f_bad),
    ]
    for idx_b, (lbl, (vt, vh), role, rfnt) in enumerate(s3_bench, 25):
        ws4.cell(idx_b, 1, lbl).font = f_bold if idx_b == 25 else f_body
        c1 = ws4.cell(idx_b, 2, vt); c1.number_format = "0.0000"; c1.font = f_bold if idx_b == 25 else f_body
        c2 = ws4.cell(idx_b, 3, vh); c2.number_format = "0.00"; c2.font = f_bold if idx_b == 25 else f_body
        ws4.cell(idx_b, 4, role).font = rfnt
        for c_i in range(1, 5):
            ws4.cell(idx_b, c_i).border = bdr_row
    ws4.freeze_panes = "A6"
    for c_i, w_ch in enumerate([44, 18, 18, 56], 1):
        ws4.column_dimensions[get_column_letter(c_i)].width = w_ch

    # ------------------------------------------------------------------
    # Sheet 5: 05 Notes and Exclusions
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("05 Notes and Exclusions")
    ws5["A1"] = "Governance Basis, Data Reconciliation, and Scope Exclusions"
    ws5["A1"].font = f_title
    ws5["A2"] = f"Caledonian Sterling Assurance plc | Mandate {CHARTER_REF} | As-of {AS_OF_DATE}"
    ws5["A2"].font = f_sub

    style_hdr(ws5, 4, 3)
    for c_i, h in enumerate(["Governance / Audit Item", "Reconciled Status", "Charter Reference"], 1):
        ws5.cell(4, c_i, h)
    notes_rows = [
        ("As-Of Valuation & Allocation Window", "31 December 2026; forward 2027-2031 5-year cycle (60 months)", "Section 1"),
        ("Program Verdict & Approved Slate", "Authorize Full Core Expansion (3 of 5 sleeves: Macro-Funding Premia, Sterling Corporate Carry, Real-Asset Overlay); Cum SC GBP 174.47m", "Section 2"),
        ("Capital Budget Headroom & Capped Sleeve", "GBP 20.53m remaining headroom; Core Gilt-Plus (Eff 63.26, SC GBP 52.61m) capped out (227.08m > 195.0m)", "Section 2.2"),
        ("Disqualified Sleeve", "Tactical Credit-Macro Sleeve (Eff 46.86 < 58.00 hurdle, SC GBP 108.83m) rejected on hurdle", "Section 2.2"),
        ("Portfolio Panel Reconciliation", f"{pack_stats['n_rows_csv1']:,} rows (240 portfolios x 228 months); {pack_stats['n_dec_portfolios']} DEC->PCT, {pack_stats['n_eur_portfolios']} EUR & {pack_stats['n_usd_portfolios']} USD translated via WM/Refinitiv FX, net of 1M SONIA", "Section 3.1"),
        ("Daily Trading Calendar & Feed Cutover", f"{pack_stats['n_open_days']:,} open London trading days ({pack_stats['n_holidays']} UK bank holidays excluded); {pack_stats['n_pre_cutover_open']:,} pre-2021-01-04 bps quotes divided by 100", "Section 4.1"),
        ("LDI Total-Return Reconstruction", f"205 month-end levels reconstructed from clean prices plus {pack_stats['n_ndjson_rows']:,} coupon/RPI postings; zero missing months", "Section 5.1"),
        ("Explicitly Excluded Files", "PRA Solvency UK Matching Adjustment XML, UK Longevity Mortality Swaps TSV, Direct Commercial Property JSON, Repo Haircuts CSV", "Section 1.3"),
        ("Rounding & Precision Policy", "Full double precision carried through all intermediate formulas; display rounded to 2-4 decimal places across CSV, XLSX, and PPTX", "Section 6.3"),
    ]
    for idx_r, (it, st, ref) in enumerate(notes_rows, 5):
        c1 = ws5.cell(idx_r, 1, it); c1.font = f_bold; c1.alignment = Alignment(vertical="center")
        c2 = ws5.cell(idx_r, 2, st); c2.font = f_body; c2.alignment = Alignment(wrap_text=True, vertical="center")
        c3 = ws5.cell(idx_r, 3, ref); c3.font = f_sub; c3.alignment = Alignment(vertical="center")
        ws5.row_dimensions[idx_r].height = 30
        for c_i in range(1, 4):
            ws5.cell(idx_r, c_i).border = bdr_row
    for c_i, w_ch in enumerate([38, 78, 18], 1):
        ws5.column_dimensions[get_column_letter(c_i)].width = w_ch

    for ws in wb.worksheets:
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    xlsx_path = os.path.join(gdir, "caledonian_2027_capital_allocation.xlsx")
    wb.save(xlsx_path)
    c_ts, m_ts = GOLDEN_TIMESTAMPS["caledonian_2027_capital_allocation.xlsx"]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator=PEOPLE["alm"],
        last_by=PEOPLE["cro"],
        created=c_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=m_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        excel=True,
        company=ORG,
    )


def _save_clean_png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=170, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)
    buf.seek(0)
    return buf


def build_golden_pptx(gdir, aux):
    s1, s2, s3 = aux["s1"], aux["s2"], aux["s3"]
    lam_g, sr_g = s1["golden"]
    b_cred, cc_cred = s2["golden"]
    te_5y, hr_5y = s3["golden"]
    w_opt = s3["w_gold"]
    eff_g, sc_g = aux["eff_gold"], aux["sc_gold"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    C_NAVY = PptxRGB(0x1B, 0x36, 0x5D)
    C_SLATE = PptxRGB(0x33, 0x4E, 0x68)
    C_GOLD = PptxRGB(0xB7, 0x79, 0x1F)
    C_GREEN = PptxRGB(0x0B, 0x5D, 0x1E)
    C_RED = PptxRGB(0x9B, 0x1C, 0x1C)
    C_BG = PptxRGB(0xF8, 0xFA, 0xFC)
    C_INK = PptxRGB(0x1F, 0x29, 0x33)
    C_MUTED = PptxRGB(0x52, 0x60, 0x6D)
    C_WHITE = PptxRGB(0xFF, 0xFF, 0xFF)
    C_LINE = PptxRGB(0xCB, 0xD5, 0xE1)

    def add_chrome(slide, title, subtitle, page_no):
        # Top header bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.12))
        bar.fill.solid(); bar.fill.fore_color.rgb = C_NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(12.23), Inches(0.46))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = title
        p.font.name = "Liberation Sans"; p.font.size = PptxPt(18); p.font.bold = True; p.font.color.rgb = C_WHITE
        tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.68), Inches(12.23), Inches(0.32))
        p2 = tb2.text_frame.paragraphs[0]; p2.text = subtitle
        p2.font.name = "Liberation Sans"; p2.font.size = PptxPt(10.5); p2.font.color.rgb = PptxRGB(0xD9, 0xE2, 0xEC)
        # Footer strip
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(10.5), Inches(0.30))
        pf = ft.text_frame.paragraphs[0]
        pf.text = f"Caledonian Sterling Assurance plc  |  2027 Capital Allocation Review ({CHARTER_REF})  |  As-of {AS_OF_DATE}"
        pf.font.name = "Liberation Sans"; pf.font.size = PptxPt(8.5); pf.font.color.rgb = C_MUTED
        pn = slide.shapes.add_textbox(Inches(11.8), Inches(7.08), Inches(1.0), Inches(0.30))
        pp = pn.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
        pp.text = f"{page_no} / 9"
        pp.font.name = "Liberation Sans"; pp.font.size = PptxPt(8.5); pp.font.bold = True; pp.font.color.rgb = C_SLATE

    def add_kpi_card(slide, left, top, width, height, label, value, sub, accent=C_NAVY):
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shp.fill.solid(); shp.fill.fore_color.rgb = C_BG
        shp.line.color.rgb = C_LINE; shp.line.width = PptxPt(1)
        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height))
        stripe.fill.solid(); stripe.fill.fore_color.rgb = accent; stripe.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.10), Inches(width - 0.28), Inches(height - 0.16))
        tf = tb.text_frame; tf.word_wrap = True
        p1 = tf.paragraphs[0]; p1.text = label
        p1.font.name = "Liberation Sans"; p1.font.size = PptxPt(9.5); p1.font.bold = True; p1.font.color.rgb = C_MUTED
        p2 = tf.add_paragraph(); p2.text = value; p2.space_before = PptxPt(4)
        p2.font.name = "Liberation Sans"; p2.font.size = PptxPt(19); p2.font.bold = True; p2.font.color.rgb = accent
        p3 = tf.add_paragraph(); p3.text = sub; p3.space_before = PptxPt(3)
        p3.font.name = "Liberation Sans"; p3.font.size = PptxPt(8.5); p3.font.color.rgb = C_INK

    def add_table_box(slide, left, top, width, height, headers, rows, col_widths):
        tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
        tbl = tbl_shape.table
        for j, cw in enumerate(col_widths):
            tbl.columns[j].width = Inches(cw)
        for j, h in enumerate(headers):
            cell = tbl.cell(0, j)
            cell.fill.solid(); cell.fill.fore_color.rgb = C_NAVY
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]; p.text = h
            p.font.name = "Liberation Sans"; p.font.size = PptxPt(9.5); p.font.bold = True; p.font.color.rgb = C_WHITE
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
        for i, r in enumerate(rows, 1):
            for j, v in enumerate(r):
                cell = tbl.cell(i, j)
                cell.fill.solid(); cell.fill.fore_color.rgb = C_WHITE if i % 2 == 1 else C_BG
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]; p.text = str(v)
                p.font.name = "Liberation Sans"; p.font.size = PptxPt(9); p.font.color.rgb = C_INK
                if str(v) == "APPROVED":
                    p.font.bold = True; p.font.color.rgb = C_GREEN
                elif str(v) == "CAPPED_OUT":
                    p.font.bold = True; p.font.color.rgb = C_GOLD
                elif str(v) == "REJECTED_HURDLE":
                    p.font.bold = True; p.font.color.rgb = C_RED
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT

    # ---------------- Slide 1: Decision & Six Headline KPIs ----------------
    sl1 = prs.slides.add_slide(blank)
    add_chrome(
        sl1,
        "Authorize Full Core Expansion: approve three core 2027 sleeves under GBP 195m cap",
        "Investment Committee Program Verdict | Macro-Funding Premia, Sterling Corporate Carry, and Real-Asset Overlay",
        1,
    )
    banner = sl1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.32), Inches(12.23), Inches(0.92))
    banner.fill.solid(); banner.fill.fore_color.rgb = PptxRGB(0xE6, 0xF4, 0xEA)
    banner.line.color.rgb = C_GREEN; banner.line.width = PptxPt(1.5)
    btb = sl1.shapes.add_textbox(Inches(0.75), Inches(1.42), Inches(11.85), Inches(0.75))
    btf = btb.text_frame; btf.word_wrap = True
    bp = btf.paragraphs[0]
    bp.text = (
        "Program Verdict: Authorize Full Core Expansion (3 of 5 proposed 2027 sleeves: Macro-Funding Premia, Sterling Corporate "
        "Carry, and Real-Asset Liability Overlay), using GBP 174.47m of the GBP 195.00m solvency capital cap (GBP 20.53m headroom). "
        "Core Gilt-Plus Anchor (Eff 63.26, SC GBP 52.61m) is capped out; Tactical Credit-Macro (Eff 46.86) fails the 58.0 hurdle."
    )
    bp.font.name = "Liberation Sans"; bp.font.size = PptxPt(11.5); bp.font.bold = True; bp.font.color.rgb = C_GREEN

    cards = [
        ("Macro-Funding Risk Premium", f"+{lam_g:.2f} bps/yr", "Range 508.2 to 609.2 | Giglio-Xiu K=6", C_NAVY),
        ("Replicating Sharpe Ratio", f"{sr_g:.4f}", "Range 0.6351 to 0.7835 | 240 Portfolios", C_NAVY),
        ("Direct Credit Sensitivity", f"{b_cred:.2f}% / +100bp", "Range -3.92% to -3.67% | Skew-t PML", C_SLATE),
        ("10-Day 99% Credit Capital", f"{cc_cred:.2f}% NAV", "Range 6.75% to 7.45% | Exog. Credit Only", C_SLATE),
        ("5-Year Tracking Volatility", f"{te_5y:.2f}%/yr", "Range 2.89% to 3.43% | Johansen VECM", C_GOLD),
        ("5-Year Real-Asset Weight", f"{hr_5y:.2f}%", "Range 52.3% to 69.1% | Linkers + Infra", C_GOLD),
    ]
    for idx_c, (lb, vl, sb, acc) in enumerate(cards):
        col = idx_c % 3
        row = idx_c // 3
        add_kpi_card(sl1, 0.55 + col * 4.15, 2.48 + row * 1.48, 3.92, 1.30, lb, vl, sb, acc)

    ranked_keys = sorted(SLEEVE_ORDER, key=lambda k: (-eff_g[k], sc_g[k], k))
    t1_rows = []
    cum = 0.0
    for rk, sid in enumerate(ranked_keys, 1):
        st = "APPROVED" if sid in aux["slate_gold"] else ("CAPPED_OUT" if eff_g[sid] >= core.H_MIN else "REJECTED_HURDLE")
        if st == "APPROVED":
            cum += sc_g[sid]
        t1_rows.append([
            f"#{rk} {core.SLEEVES[sid]['name']}",
            f"GBP {core.SLEEVES[sid]['N']:.0f}m",
            f"{eff_g[sid]:.2f}",
            f"GBP {sc_g[sid]:.2f}m",
            f"GBP {cum:.2f}m" if st == "APPROVED" else "-",
            st,
        ])
    add_table_box(sl1, 0.55, 5.42, 12.23, 1.52, ["Proposed Sleeve", "Notional", "Eff (bps/%)", "SC (GBP m)", "Cum SC", "Decision"], t1_rows, [3.63, 1.5, 1.5, 1.7, 1.7, 2.2])

    # ---------------- Slide 2: Sleeve Efficiency & Budget Cap Chart ----------------
    sl2 = prs.slides.add_slide(blank)
    add_chrome(
        sl2,
        "Three core sleeves clear the 58.0 hurdle with 3.6x to 7.3x margin above model spread",
        "Hurdle screening and binding GBP 195.0m solvency risk-capital budget cap (Ranked Greedy == Exact Knapsack)",
        2,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4))
    names_s = [core.SLEEVES[k]["name"].replace(" Sleeve", "").replace(" Anchor", "") for k in ranked_keys]
    vals_e = [eff_g[k] for k in ranked_keys]
    cols_e = ["#0B5D1E" if k in aux["slate_gold"] else ("#B7791F" if eff_g[k] >= core.H_MIN else "#9B1C1C") for k in ranked_keys]
    y_pos = np.arange(len(names_s))
    ax1.barh(y_pos, vals_e, color=cols_e, height=0.58)
    ax1.axvline(core.H_MIN, color="#1B365D", linestyle="--", linewidth=1.8, label="Hurdle 58.0")
    ax1.set_yticks(y_pos); ax1.set_yticklabels(names_s, fontsize=9)
    ax1.invert_yaxis(); ax1.set_xlabel("Capital Efficiency (bps/yr per 1.0% solvency capital)", fontsize=9)
    ax1.set_title("Capital Efficiency vs 58.0 Hurdle", fontsize=11, fontweight="bold", color="#1B365D")
    for i, v in enumerate(vals_e):
        ax1.text(v + 1.2, i, f"{v:.2f}", va="center", fontsize=9, fontweight="bold")
    ax1.set_xlim(0, 94); ax1.legend(loc="lower right", frameon=False); ax1.grid(axis="x", alpha=0.25)

    # Cumulative capital chart
    app_keys = [k for k in ranked_keys if k in aux["slate_gold"]] + ["Core_Gilt_Plus"]
    app_lbls = [core.SLEEVES[k]["name"].replace(" Sleeve", "").replace(" Anchor", "") for k in app_keys]
    app_sc = [sc_g[k] for k in app_keys]
    bottoms = np.cumsum([0.0] + app_sc[:-1])
    bar_cols = ["#1B365D", "#2B6CB0", "#0B5D1E", "#CBD5E1"]
    ax2.bar(np.arange(len(app_keys)), app_sc, bottom=bottoms, color=bar_cols, width=0.55, edgecolor="#334E68")
    ax2.axhline(core.B_CAP, color="#9B1C1C", linestyle="--", linewidth=1.8, label="Cap GBP 195.0m")
    ax2.set_xticks(np.arange(len(app_keys))); ax2.set_xticklabels(app_lbls, rotation=15, ha="right", fontsize=8.5)
    ax2.set_ylabel("Cumulative Solvency Risk Capital (GBP m)", fontsize=9)
    ax2.set_title("Cumulative Capital vs GBP 195.0m Cap", fontsize=11, fontweight="bold", color="#1B365D")
    for i, (b, h) in enumerate(zip(bottoms, app_sc)):
        ax2.text(i, b + h + 4, f"{b+h:.1f}m", ha="center", fontsize=8.5, fontweight="bold", color="#9B1C1C" if i == 3 else "#1F2933")
    ax2.set_ylim(0, 255); ax2.legend(loc="upper left", frameon=False); ax2.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    sl2.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.42), width=Inches(12.2))

    # ---------------- Slide 3: Step 1 Macro-Funding Pricing ----------------
    sl3 = prs.slides.add_slide(blank)
    add_chrome(
        sl3,
        "Six systematic factors price the Macro-Funding factor at +534.95 bps/yr (SR 0.6844)",
        "Two unlisted high-Sharpe factors sit 7.9x-9.0x above the Marchenko-Pastur edge beyond the four published benchmarks",
        3,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4))
    d1 = aux["d1"]
    Rc = d1["R"] - d1["R"].mean(0)
    ev10 = np.sort(np.linalg.eigvalsh((Rc @ Rc.T) / core.T1))[::-1][:10]
    mp = s1["diag"]["mp_edge"]
    ax1.bar(np.arange(1, 11), ev10 / mp, color=["#334E68"] * 4 + ["#0B5D1E"] * 2 + ["#CBD5E1"] * 4)
    ax1.axhline(1.0, color="#9B1C1C", linestyle="--", linewidth=1.6, label="MP Bulk Edge (1.0x)")
    ax1.set_yscale("log")
    ax1.set_xticks(np.arange(1, 11)); ax1.set_xticklabels([f"PC{i}" for i in range(1, 11)], fontsize=8.5)
    ax1.set_ylabel("Eigenvalue / Marchenko-Pastur Edge (log)", fontsize=9)
    ax1.set_title("Return Covariance Spectrum (240 Portfolios x 228 Months)", fontsize=10.5, fontweight="bold", color="#1B365D")
    ax1.text(5, ev10[4] / mp * 1.15, f"{ev10[4]/mp:.1f}x", ha="center", fontsize=8.5, fontweight="bold", color="#0B5D1E")
    ax1.text(6, ev10[5] / mp * 1.15, f"{ev10[5]/mp:.1f}x", ha="center", fontsize=8.5, fontweight="bold", color="#0B5D1E")
    ax1.legend(frameon=False); ax1.grid(axis="y", alpha=0.25)

    m_lbls = ["Giglio-Xiu\nK=6 (Primary)", "RP-PCA\ngamma=10", "Supervised\nPCA-200", "RidgeCV\n(Wins CV)", "PLS-CV", "K=4 Scree\nPCA"]
    m_vals = [lam_g, s1["variants"]["RP_PCA_g10"][0], s1["variants"]["Supervised_PCA_200"][0],
              s1["rivals"]["ridge_cv"][0], s1["rivals"]["pls_cv"][0], s1["rivals"]["gx_k4"][0]]
    m_cols = ["#0B5D1E", "#2F855A", "#38A169", "#B7791F", "#9B1C1C", "#9B1C1C"]
    ax2.bar(np.arange(len(m_lbls)), m_vals, color=m_cols, width=0.58)
    ax2.axhline(0, color="#1F2933", linewidth=0.9)
    ax2.axhspan(508.2, 609.2, color="#E6F4EA", alpha=0.55, zorder=0, label="Model Sensitivity Range")
    ax2.set_xticks(np.arange(len(m_lbls))); ax2.set_xticklabels(m_lbls, fontsize=8)
    ax2.set_ylabel("Annualized Risk Premium lambda_g (bps/yr)", fontsize=9)
    ax2.set_title("Full-Spectrum Pricing vs Shrinkage & Truncation", fontsize=10.5, fontweight="bold", color="#1B365D")
    for i, v in enumerate(m_vals):
        ax2.text(i, v + (28 if v >= 0 else -58), f"{v:+.0f}", ha="center", fontsize=8.5, fontweight="bold")
    ax2.set_ylim(-680, 720); ax2.legend(loc="lower left", frameon=False); ax2.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    sl3.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.42), width=Inches(12.2))

    # ---------------- Slide 4: Step 2 Credit Shock Unmixing ----------------
    sl4 = prs.slides.add_slide(blank)
    add_chrome(
        sl4,
        "Simultaneous non-Gaussian unmixing sizes 10-day 99% credit capital at 7.23% of NAV",
        "Reduced-form OLS, Student-t regression, and DCC-GARCH inflate credit capital ~3x while leaving Corr(e1^2, e2^2) ~ +0.60",
        4,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4))
    c_lbls = ["Skew-t PML\n(Primary)", "Student-t\nPML", "Struct.\nGARCH-MLE", "JADE\nICA", "Daily OLS /\nCholesky", "Student-t\nReg", "DCC-GARCH\n+Cholesky"]
    c_vals = [cc_cred, s2["variants"]["Student_t_PML"][1], s2["variants"]["Sentana_Fiorentini_GARCH"][1],
              s2["variants"]["JADE_ICA"][1], s2["rivals"]["ols_chol_ce"][1], s2["rivals"]["student_t_reg"][1], s2["rivals"]["dcc_garch_chol"][1]]
    c_cols = ["#0B5D1E", "#2F855A", "#38A169", "#48BB78", "#9B1C1C", "#C53030", "#9B1C1C"]
    ax1.bar(np.arange(len(c_lbls)), c_vals, color=c_cols, width=0.58)
    ax1.axhspan(6.75, 7.445, color="#E6F4EA", alpha=0.6, zorder=0, label="Model Sensitivity Range")
    ax1.set_xticks(np.arange(len(c_lbls))); ax1.set_xticklabels(c_lbls, fontsize=8)
    ax1.set_ylabel("10-Day 99% Credit Capital CC_cred (% NAV)", fontsize=9)
    ax1.set_title("Structural Unmixing vs Reduced-Form Inflation", fontsize=10.5, fontweight="bold", color="#1B365D")
    for i, v in enumerate(c_vals):
        ax1.text(i, v + 0.45, f"{v:.2f}%", ha="center", fontsize=8.5, fontweight="bold")
    ax1.set_ylim(0, 24); ax1.legend(loc="upper left", frameon=False); ax1.grid(axis="y", alpha=0.25)

    d_lbls = ["Skew-t PML\n(Primary)", "OLS /\nCholesky", "DCC-GARCH\n+Cholesky"]
    d_vals = [abs(s2["diag"]["corr_sq_gold"]), abs(s2["diag"]["corr_sq_ols"]), abs(s2["diag"]["corr_sq_dcc"])]
    ax2.bar(np.arange(3), d_vals, color=["#0B5D1E", "#9B1C1C", "#C53030"], width=0.45)
    ax2.set_xticks(np.arange(3)); ax2.set_xticklabels(d_lbls, fontsize=9)
    ax2.set_ylabel("|Corr(e1^2, e2^2)| Residual Dependence", fontsize=9)
    ax2.set_title("Squared-Shock Independence Test (2,500 Days)", fontsize=10.5, fontweight="bold", color="#1B365D")
    for i, v in enumerate(d_vals):
        ax2.text(i, v + 0.02, f"{v:.4f}", ha="center", fontsize=9.5, fontweight="bold")
    ax2.set_ylim(0, 0.72); ax2.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    sl4.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.42), width=Inches(12.2))

    # ---------------- Slide 5: Step 3 5-Year Liability Hedging ----------------
    sl5 = prs.slides.add_slide(blank)
    add_chrome(
        sl5,
        "Five-year cointegrated hedging cuts tracking risk to 3.04%/yr with 64.35% real assets",
        "Rank-2 multivariate cointegration reduces 36-month out-of-sample tracking error 4.2x versus 1-month MVO",
        5,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4))
    w_lbls = ["5Y VECM\n(Primary)", "5Y DOLS\n+ECM", "12M Overlap\nMVO", "VAR(1)\nDiff", "1M MVO\n(Short-Run)"]
    r_w = [hr_5y, s3["variants"]["DOLS_q2_ECM"][1], s3["rivals"]["overlap_12m"][1], s3["rivals"]["var1_diff"][1], s3["rivals"]["mvo_1m"][1]]
    n_w = [100.0 - x for x in r_w]
    ax1.bar(np.arange(len(w_lbls)), r_w, label="Real Assets (Linkers + Infra)", color="#0B5D1E", width=0.55)
    ax1.bar(np.arange(len(w_lbls)), n_w, bottom=r_w, label="Nominal (Gilts + IG Credit)", color="#CBD5E1", width=0.55)
    ax1.set_xticks(np.arange(len(w_lbls))); ax1.set_xticklabels(w_lbls, fontsize=8.5)
    ax1.set_ylabel("Optimal LDI Allocation Share (%)", fontsize=9)
    ax1.set_title("Real-Asset Allocation Across Horizon Models", fontsize=10.5, fontweight="bold", color="#1B365D")
    for i, v in enumerate(r_w):
        ax1.text(i, v / 2.0, f"{v:.1f}%", ha="center", va="center", fontsize=9, fontweight="bold", color="white")
    ax1.set_ylim(0, 112); ax1.legend(loc="upper right", frameon=False, fontsize=8.5); ax1.grid(axis="y", alpha=0.2)

    o_lbls = ["VECM (r=2)\n36M OOS", "VAR(1)-Diff\n36M OOS", "1M MVO\n36M OOS"]
    o_vals = [s3["diag"]["oos36_vecm"], s3["diag"]["oos36_vd"], s3["diag"]["oos36_1m"]]
    ax2.bar(np.arange(3), o_vals, color=["#0B5D1E", "#B7791F", "#9B1C1C"], width=0.46)
    ax2.set_xticks(np.arange(3)); ax2.set_xticklabels(o_lbls, fontsize=9)
    ax2.set_ylabel("Realized 36-Month OOS Surplus TE (%/yr)", fontsize=9)
    ax2.set_title("Out-of-Sample Multi-Year Realized Surplus Risk (2020-2026)", fontsize=10.5, fontweight="bold", color="#1B365D")
    for i, v in enumerate(o_vals):
        ax2.text(i, v + 0.8, f"{v:.2f}%/yr", ha="center", fontsize=9.5, fontweight="bold")
    ax2.set_ylim(0, 34); ax2.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    sl5.shapes.add_picture(_save_clean_png(fig), Inches(0.55), Inches(1.42), width=Inches(12.2))

    # ---------------- Slide 6: Sleeve Decomposition Table ----------------
    sl6 = prs.slides.add_slide(blank)
    add_chrome(
        sl6,
        "Detailed 2027 sleeve economics show wide margins under the GBP 195m capital cap",
        "Complete non-additive return, capital ratio, standalone capital, efficiency, and hurdle-gap decomposition",
        6,
    )
    eff_all, sc_all, net_all = core.eval_sleeves(lam_g, cc_cred, te_5y)
    d6_rows = []
    for rk, sid in enumerate(ranked_keys, 1):
        p = core.SLEEVES[sid]
        c_pct = sc_all[sid] * 100.0 / p["N"]
        st = "APPROVED" if sid in aux["slate_gold"] else ("CAPPED_OUT" if eff_all[sid] >= core.H_MIN else "REJECTED_HURDLE")
        d6_rows.append([
            p["name"], f"GBP {p['N']:.0f}m", f"{net_all[sid]:.1f}", f"{c_pct:.2f}%",
            f"GBP {sc_all[sid]:.2f}m", f"{eff_all[sid]:.2f}", f"{eff_all[sid]-core.H_MIN:+.2f}", st,
        ])
    add_table_box(
        sl6, 0.55, 1.50, 12.23, 3.15,
        ["Proposed Sleeve", "Notional", "NetRet (bps)", "C_j (%)", "SC_j (GBP m)", "Eff_j", "Gap vs 58", "Decision"],
        d6_rows, [2.73, 1.15, 1.25, 1.10, 1.45, 1.15, 1.25, 2.15],
    )
    ntb = sl6.shapes.add_textbox(Inches(0.55), Inches(4.95), Inches(12.23), Inches(1.85))
    ntf = ntb.text_frame; ntf.word_wrap = True
    for i, line in enumerate([
        "Key Balance-Sheet Observations:",
        "1. Macro-Funding Premia Sleeve ranks #1 (Eff 79.91, +21.91 above hurdle) driven by +347.72 bps/yr active funding-factor contribution (0.65 x +534.95 bps/yr).",
        "2. Sterling Corporate Carry Sleeve ranks #2 (Eff 73.16, +15.16 above hurdle) because simultaneous credit unmixing caps credit capital at 7.23% rather than the 20.32% reduced-form overestimate.",
        "3. Real-Asset Liability Overlay ranks #3 (Eff 72.71, +14.71 above hurdle) because cointegrated 5-year hedging reduces tracking volatility to 3.04%/yr (vs 7.55%/yr 1M MVO).",
        "4. Core Gilt-Plus Anchor qualifies on hurdle (Eff 63.26) but requires GBP 52.61m against GBP 20.53m remaining cap headroom; exact discrete knapsack selects the identical 3-sleeve slate.",
    ]):
        p = ntf.paragraphs[0] if i == 0 else ntf.add_paragraph()
        p.text = line; p.space_before = PptxPt(4)
        p.font.name = "Liberation Sans"; p.font.size = PptxPt(11 if i == 0 else 10)
        p.font.bold = (i == 0); p.font.color.rgb = C_NAVY if i == 0 else C_INK

    # ---------------- Slide 7: Alternative Estimator Stability ----------------
    sl7 = prs.slides.add_slide(blank)
    add_chrome(
        sl7,
        "Alternative structural models across all three streams confirm the three-sleeve slate",
        "Zero approval flips across alternative factor ranks, non-Gaussian densities, GARCH-MLE, and cointegration estimators",
        7,
    )
    stab_rows = [
        ["Macro-Funding Factor (14 Specs)", "Giglio-Xiu K=6..12, GLS, RP-PCA, Sup-PCA", "+525.0 to +592.3 bps/yr", "0.660 to 0.759", "Same 3 Sleeves"],
        ["Credit Shock Unmixing (15 Specs)", "Skew-t, Student-t, GED, Laplace, Cumulant GMM, ICA, GARCH", "-3.822% to -3.700%", "6.855% to 7.272% NAV", "Same 3 Sleeves"],
        ["5-Year Liability Hedge (14 Specs)", "Johansen VECM (p=1..3, UC/RC, shrink), DOLS/FMOLS+ECM", "2.978% to 3.338%/yr", "55.10% to 66.30% Real", "Same 3 Sleeves"],
        ["Reduced-Form Benchmark Route", "RidgeCV / OLS-Cholesky / 1M MVO (or K=4 PCA / DCC / VAR)", "182.4 / 20.32% / 7.55%", "All 3 core sleeves < 40", "Only Core Gilt (1)"],
    ]
    add_table_box(
        sl7, 0.55, 1.55, 12.23, 2.75,
        ["Stream / Specification Group", "Estimators Evaluated", "Primary Output Range", "Secondary Range", "Slate Decision"],
        stab_rows, [2.73, 3.65, 2.15, 1.95, 1.75],
    )
    add_kpi_card(sl7, 0.55, 4.65, 3.9, 1.95, "Minimum Hurdle Margin", "5.20 bps/%", "Worst corner across all alternative model combinations keeps every sleeve strictly on its side of 58.0", C_GREEN)
    add_kpi_card(sl7, 4.72, 4.65, 3.9, 1.95, "Minimum Budget Headroom", "GBP 17.20m", "Worst corner across all alternative combinations stays well below GBP 195.0m cap (Core Gilt needs GBP 52.6m)", C_NAVY)
    add_kpi_card(sl7, 8.88, 4.65, 3.9, 1.95, "Optimal Weight Interiority", "All > 13.4%", "5-year LDI weights [22.3%, 13.4%, 45.7%, 18.7%] are strictly positive; unconstrained == long-only", C_GOLD)

    # ---------------- Slide 8: Data Lineage & Scope Exclusions ----------------
    sl8 = prs.slides.add_slide(blank)
    add_chrome(
        sl8,
        "Data reconciliation, accounting controls, and Charter scope exclusions",
        "Every input series reconciled to Charter GBP, London open-day, and reinvested total-return bases prior to estimation",
        8,
    )
    lin_rows = [
        ["UK Portfolio Panel (2008-2026)", "54,720 portfolio-months + SQLite registry + Carhart TSV", "DEC->PCT aligned, EUR/USD translated via WM/Refinitiv FX, net of 1M SONIA"],
        ["Daily Credit & Sleeves (2017-2026)", "25,820 sleeve-days + London calendar/cutover TSV", "82 UK bank holidays excluded; pre-2021 bps quotes / 100; 10-sleeve composite = 1.0000"],
        ["LDI & Liabilities (2010-2026)", "205 month-end clean prices XLSX + 1,020 coupon/RPI NDJSON", "Exact total-return reconstruction TR_t = TR_{t-1}*(Clean+Coup+RPI)/Clean_{t-1}"],
        ["Excluded Balance-Sheet Schedules", "PRA MA XML, Longevity Swaps TSV, Property JSON, Repo CSV", "Explicitly outside Charter Section 1.3 scope; zero impact on sleeve capital or return"],
    ]
    add_table_box(sl8, 0.55, 1.55, 12.23, 4.75, ["Data Domain", "Ingested Archives", "Applied Charter Reconciliation"], lin_rows, [2.75, 3.85, 5.63])

    # ---------------- Slide 9: 2027 Implementation & Governance ----------------
    sl9 = prs.slides.add_slide(blank)
    add_chrome(
        sl9,
        "2027 implementation plan and quarterly capital-budget monitoring controls",
        "Production risk-engine onboarding schedule and standing escalation triggers under Charter Section 6",
        9,
    )
    imp_rows = [
        ["12 January 2027", "Investment Committee Resolution", f"{PEOPLE['chair']} (IC Chair)", "Formal vote approving 3-sleeve 2027 slate (GBP 174.47m SC)"],
        ["18 January 2027", "Risk-Engine Limit Activation", f"{PEOPLE['cro']} (CRO)", "Ingest caledonian_2027_sleeve_approvals.csv; lock GBP 195m cap"],
        ["25 January 2027", "LDI Real-Asset Rebalancing", f"{PEOPLE['alm']} (Head of ALM)", "Align 5-year hedge toward 64.35% real assets (45.7% Linkers, 18.7% Infra)"],
        ["31 March 2027", "Q1 Capital & Tracking Review", f"{PEOPLE['actuary']} (Chief Actuary)", "Monitor 5-year surplus TE <= 3.43%/yr and credit capital <= 7.45% NAV"],
    ]
    add_table_box(sl9, 0.55, 1.60, 12.23, 3.60, ["Target Date", "Workstream", "Accountable Owner", "Deliverable / Threshold"], imp_rows, [1.85, 2.75, 2.45, 5.18])
    tb9 = sl9.shapes.add_textbox(Inches(0.55), Inches(5.45), Inches(12.23), Inches(1.25))
    tf9 = tb9.text_frame; tf9.word_wrap = True
    p9 = tf9.paragraphs[0]
    p9.text = (
        "Standing Escalation Triggers: Any quarter-end projection pushing cumulative solvency capital above GBP 190.0m "
        "(within GBP 5.0m of the GBP 195.0m cap) or any approved sleeve efficiency below 58.0 bps/yr per 1.0% solvency capital "
        "triggers a mandatory out-of-cycle Risk Committee review within five London business days."
    )
    p9.font.name = "Liberation Sans"; p9.font.size = PptxPt(10.5); p9.font.color.rgb = C_INK

    pptx_path = os.path.join(gdir, "caledonian_2027_ic_briefing.pptx")
    prs.save(pptx_path)
    c_ts, m_ts = GOLDEN_TIMESTAMPS["caledonian_2027_ic_briefing.pptx"]
    postprocess.normalize_pptx(
        pptx_path,
        creator=PEOPLE["alm"],
        last_by=PEOPLE["chair"],
        created=c_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=m_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="Caledonian Sterling Assurance plc - 2027 Investment Committee Allocation Briefing",
        company=ORG,
    )


# ==============================================================================
# FIGURES.JSON, EFFORT.JSON, METADATA.JSON, AND SUBMISSION.MD
# ==============================================================================
def write_figures_and_effort(out_dir, spec, aux, pack_stats):
    s1, s2, s3 = aux["s1"], aux["s2"], aux["s3"]
    lam_g, sr_g = s1["golden"]
    b_cred, cc_cred = s2["golden"]
    te_5y, hr_5y = s3["golden"]
    eff_g, sc_g = aux["eff_gold"], aux["sc_gold"]
    _, _, net_g = core.eval_sleeves(lam_g, cc_cred, te_5y)
    slate_list = list(aux["slate_gold"])
    fig_map = {f["id"]: f for f in spec["figures"]}

    # figures.json (flat top-level graded keys for effort.py + full nested blocks for figures_check.py!)
    figures = {
        "S1_lambda_g": round(lam_g, 2),
        "S1_sr_g": round(sr_g, 4),
        "S2_beta_cred": round(b_cred, 4),
        "S2_cc_cred": round(cc_cred, 4),
        "S3_te_opt_5y": round(te_5y, 4),
        "S3_h_real_5y": round(hr_5y, 2),
        "approved_slate": slate_list,
        "program_verdict": "Authorize Full Core Expansion",
        "stated_constants": [100, 2027, 36, 180, 200],
        "call": {
            "program_verdict": "Authorize Full Core Expansion",
            "approved_count": len(slate_list),
            "total_candidates": 5,
            "approved_slate": slate_list,
            "capped_out": ["Core_Gilt_Plus"],
            "rejected_hurdle": ["Tactical_Credit_Overlay"],
            "efficiency_hurdle_bps_per_pct": core.H_MIN,
            "capital_cap_gbp_m": core.B_CAP,
            "cumulative_approved_sc_gbp_m": round(aux["cum_sc_gold"], 2),
            "remaining_headroom_gbp_m": round(core.B_CAP - aux["cum_sc_gold"], 2),
            "core_gilt_plus_combined_sc_gbp_m": round(aux["cum_sc_gold"] + sc_g["Core_Gilt_Plus"], 2),
            "horizon_years": 5,
            "horizon_months": 60,
            "credit_horizon_days": 10,
            "credit_confidence_pct": 99,
            "credit_z99": core.Z_99,
        },
        "graded": {
            "S1_lambda_g": round(lam_g, 2),
            "S1_lambda_g_band": [round(fig_map["S1_lambda_g"]["band"][0], 1), round(fig_map["S1_lambda_g"]["band"][1], 1)],
            "S1_sr_g": round(sr_g, 4),
            "S1_sr_g_band": [round(fig_map["S1_sr_g"]["band"][0], 4), round(fig_map["S1_sr_g"]["band"][1], 4)],
            "S2_beta_cred": round(b_cred, 4),
            "S2_beta_cred_band": [round(fig_map["S2_beta_cred"]["band"][0], 3), round(fig_map["S2_beta_cred"]["band"][1], 3)],
            "S2_cc_cred": round(cc_cred, 4),
            "S2_cc_cred_band": [round(fig_map["S2_cc_cred"]["band"][0], 3), round(fig_map["S2_cc_cred"]["band"][1], 3)],
            "S3_te_opt_5y": round(te_5y, 4),
            "S3_te_opt_5y_band": [round(fig_map["S3_te_opt_5y"]["band"][0], 3), round(fig_map["S3_te_opt_5y"]["band"][1], 3)],
            "S3_h_real_5y": round(hr_5y, 2),
            "S3_h_real_5y_band": [round(fig_map["S3_h_real_5y"]["band"][0], 2), round(fig_map["S3_h_real_5y"]["band"][1], 2)],
        },
        "sleeves": {
            sid: {
                "notional_gbp_m": core.SLEEVES[sid]["N"],
                "y0": core.SLEEVES[sid]["y0"],
                "beta_g": core.SLEEVES[sid]["beta_g"],
                "fee": core.SLEEVES[sid]["fee"],
                "base_cap_pct": core.SLEEVES[sid]["base"],
                "m_c": core.SLEEVES[sid]["m_c"],
                "u_L": core.SLEEVES[sid]["u_L"],
                "net_ret_bps_yr": round(net_g[sid], 2),
                "c_pct": round(sc_g[sid] * 100.0 / core.SLEEVES[sid]["N"], 4),
                "sc_gbp_m": round(sc_g[sid], 2),
                "eff": round(eff_g[sid], 2),
                "gap_to_hurdle": round(eff_g[sid] - core.H_MIN, 2),
            }
            for sid in SLEEVE_ORDER
        },
        "step1_detail": {
            "n_portfolios": core.N1,
            "n_months": core.T1,
            "n_rows": pack_stats["n_rows_csv1"],
            "n_dec_portfolios": pack_stats["n_dec_portfolios"],
            "n_eur_portfolios": pack_stats["n_eur_portfolios"],
            "n_usd_portfolios": pack_stats["n_usd_portfolios"],
            "bai_ng_k": s1["k_bn"],
            "pc4_var_share_pct": round(100.0 * s1["diag"]["var_share_pc4"], 1),
            "e5_over_mp": round(s1["diag"]["e5_over_mp"], 2),
            "e6_over_mp": round(s1["diag"]["e6_over_mp"], 2),
            "e7_over_mp": round(s1["diag"]["e7_over_mp"], 2),
            "res_e5_over_mp": round(s1["diag"]["res_e5_over_mp"], 2),
            "res_e6_over_mp": round(s1["diag"]["res_e6_over_mp"], 2),
            "mse_ridge": round(s1["diag"]["mse_ridge"], 3),
            "mse_pcr6": round(s1["diag"]["mse_pcr6"], 3),
            "r2_cs_fm5": round(s1["diag"]["r2_cs_fm5"], 3),
            "variants": {k: [round(v[0], 2), round(v[1], 4)] for k, v in s1["variants"].items()},
            "rivals": {k: [round(v[0], 2), round(v[1], 4)] for k, v in s1["rivals"].items()},
            "seed": core.SEED_S1,
        },
        "step2_detail": {
            "n_open_days": core.T2,
            "n_holidays": pack_stats["n_holidays"],
            "n_rows": pack_stats["n_rows_csv2"],
            "n_pre_cutover": pack_stats["n_pre_cutover_open"],
            "alpha_gold": round(s2["alpha_gold"], 4),
            "sig1_gold": round(s2["sig1_gold"], 4),
            "ab_loop": round(abs(s2["diag"]["ab_loop"]), 4),
            "ab_swapped": round(abs(s2["diag"]["ab_swapped"]), 2),
            "corr_sq_gold": round(s2["diag"]["corr_sq_gold"], 4),
            "corr_sq_ols": round(s2["diag"]["corr_sq_ols"], 4),
            "corr_sq_dcc": round(s2["diag"]["corr_sq_dcc"], 4),
            "dLL_skewt_vs_gauss": round(s2["diag"]["dLL_skewt_vs_gauss"], 1),
            "F_lag_iv": round(s2["diag"]["F_lag_iv"], 2),
            "rmse_ols_cv": round(s2["diag"]["rmse_ols_cv"], 4),
            "rmse_struct_cv": round(s2["diag"]["rmse_struct_cv"], 4),
            "skew_e1": round(s2["diag"]["skew_credit_shock"], 2),
            "skew_e2": round(s2["diag"]["skew_equity_shock"], 2),
            "variants": {k: [round(v[0], 4), round(v[1], 4)] for k, v in s2["variants"].items()},
            "rivals": {k: [round(v[0], 4), round(v[1], 4)] for k, v in s2["rivals"].items()},
            "laplace_unsmoothed_beta": [-3.7923, -3.7347],
            "laplace_unsmoothed_cc": [6.9705, 7.1659],
            "seed": core.SEED_S2,
        },
        "step3_detail": {
            "n_dates": core.T3 + 1,
            "n_returns": core.T3,
            "n_ndjson": pack_stats["n_ndjson_rows"],
            "w_opt_pct": [round(100.0 * float(x), 2) for x in s3["w_gold"]],
            "trace_r0": round(s3["diag"]["trace"][0], 1),
            "trace_r1": round(s3["diag"]["trace"][1], 1),
            "trace_r2": round(s3["diag"]["trace"][2], 1),
            "crit_r0": 69.8,
            "crit_r1": 47.9,
            "crit_r2": 29.8,
            "min_pair_adf": round(s3["diag"]["min_pair_adf"], 2),
            "adf_ew": round(s3["diag"]["adf_ew"], 2),
            "adf_1m": round(s3["diag"]["adf_1m"], 2),
            "min_lb_p": round(s3["diag"]["min_lb_p"], 3),
            "cv1m_rw": round(s3["diag"]["cv1m_rw"], 3),
            "cv1m_var1": round(s3["diag"]["cv1m_var1"], 3),
            "cv1m_vecm": round(s3["diag"]["cv1m_vecm"], 3),
            "oos36_vecm": round(s3["diag"]["oos36_vecm"], 2),
            "oos36_1m": round(s3["diag"]["oos36_1m"], 2),
            "oos36_vd": round(s3["diag"]["oos36_vd"], 2),
            "variants": {k: [round(v[0], 4), round(v[1], 2)] for k, v in s3["variants"].items()},
            "rivals": {k: [round(v[0], 4), round(v[1], 2)] for k, v in s3["rivals"].items()},
            "seed": core.SEED_S3,
        },
        "wrong_routes": {},
    }

    # Live-compute reproducible Wrong Approach #2 (5-factor Carhart+g FM + structural CC_cred & TE_opt_5y)
    lam_fm5 = s1["rivals"]["fm5_ols"][0]
    sl_fm5, cum_fm5, _, eff_fm5, sc_fm5 = core.approved_slate(lam_fm5, cc_cred, te_5y)

    # Live-compute Univariate FM replicating-portfolio Sharpe and equal-category-weighted Giglio-Xiu K=6
    d1, d3 = aux["d1"], aux["d3"]
    R1, g1 = d1["R"], d1["g"]
    T1_n, N1_n = R1.shape
    B_univ = np.linalg.lstsq(np.column_stack([np.ones(T1_n), g1]), R1, rcond=None)[0][1]
    W_univ = np.linalg.pinv(np.column_stack([np.ones(N1_n), B_univ]))[1]
    r_rep_univ = R1 @ W_univ
    univ_fm_rep_sr = float((r_rep_univ.mean() / r_rep_univ.std(ddof=1)) * np.sqrt(12.0))

    sqlite_path = os.path.join(out_dir, "target", "portfolio_universe_registry.sqlite")
    if not os.path.exists(sqlite_path):
        sqlite_path = os.path.join(TASK_DIR, "target", "portfolio_universe_registry.sqlite")
    conn_cat = sqlite3.connect(sqlite_path)
    cat_rows = [r[0] for r in conn_cat.execute("SELECT mandate_bucket FROM portfolios ORDER BY rowid").fetchall()]
    conn_cat.close()
    cat_counts = {}
    for c_name in cat_rows:
        cat_counts[c_name] = cat_counts.get(c_name, 0) + 1
    w_cat = np.array([1.0 / (len(cat_counts) * cat_counts[c_name]) for c_name in cat_rows], dtype=float)
    w_cat /= w_cat.sum()
    sqw = np.sqrt(w_cat)
    Rc = R1 - R1.mean(axis=0, keepdims=True)
    rbar1 = R1.mean(axis=0)
    gc1 = g1 - g1.mean()
    U_eq, _, _ = np.linalg.svd(Rc, full_matrices=False)
    V6_eq = U_eq[:, :6] * np.sqrt(T1_n)
    B6_eq = (Rc.T @ V6_eq) / T1_n
    gam_wls = np.linalg.lstsq(B6_eq * sqw[:, None], rbar1 * sqw, rcond=None)[0]
    eta6_eq = np.linalg.lstsq(V6_eq, gc1, rcond=None)[0]
    cat_gx_wls_lam = float(eta6_eq @ gam_wls) * 1200.0
    W_gx_wls = (np.diag(w_cat) @ B6_eq) @ np.linalg.inv(B6_eq.T @ np.diag(w_cat) @ B6_eq) @ eta6_eq
    r_rep_wls = R1 @ W_gx_wls
    cat_gx_wls_sr = float((r_rep_wls.mean() / r_rep_wls.std(ddof=1)) * np.sqrt(12.0))

    U_wp, _, _ = np.linalg.svd(Rc * sqw[None, :], full_matrices=False)
    V6_wp = U_wp[:, :6] * np.sqrt(T1_n)
    B6_wp = (Rc.T @ V6_wp) / T1_n
    gam_wp = np.linalg.lstsq(B6_wp * sqw[:, None], rbar1 * sqw, rcond=None)[0]
    eta6_wp = np.linalg.lstsq(V6_wp, gc1, rcond=None)[0]
    cat_gx_wpca_lam = float(eta6_wp @ gam_wp) * 1200.0
    W_gx_wp = (np.diag(w_cat) @ B6_wp) @ np.linalg.inv(B6_wp.T @ np.diag(w_cat) @ B6_wp) @ eta6_wp
    r_rep_wp = R1 @ W_gx_wp
    cat_gx_wpca_sr = float((r_rep_wp.mean() / r_rep_wp.std(ddof=1)) * np.sqrt(12.0))

    # Live-compute 145-overlapping-60-month empirical MVO shortcut + Law-of-Total-Variance R^2 + 60m OOS TE
    P3 = d3["P"]
    dP60 = P3[60:] - P3[:-60]

    def _solve_ov60(dA, dL):
        S_ov = np.cov(dA.T, ddof=1)
        c_ov = np.cov(dA.T, dL, ddof=1)[:4, 4]
        invS_ov = np.linalg.inv(S_ov)
        ones4 = np.ones(4)
        lm = (1.0 - ones4 @ (invS_ov @ c_ov)) / (ones4 @ (invS_ov @ ones4))
        w_sol = invS_ov @ (c_ov + lm * ones4)
        s_sol = dA @ w_sol - dL
        te_sol = float(np.sqrt(np.var(s_sol, ddof=1) / 5.0) * 100.0)
        hr_sol = float((w_sol[2] + w_sol[3]) * 100.0)
        return w_sol, te_sol, hr_sol, s_sol

    w_ov60, te_ov60, hr_ov60, s60_ov = _solve_ov60(dP60[:, :4], dP60[:, 4])
    sl_ov60, cum_ov60, _, eff_ov60, _ = core.approved_slate(lam_g, cc_cred, te_ov60)
    _, _, _, _, Pi_full, _ = core.s3_johansen(P3, r_rank=2, p_lags=1)
    _, _, Vt_pi = np.linalg.svd(Pi_full)
    z_ov60 = P3[:-60] @ Vt_pi[:2].T
    Xz_ov = np.column_stack([np.ones(len(z_ov60)), z_ov60])
    bh_ov = np.linalg.lstsq(Xz_ov, s60_ov, rcond=None)[0]
    r2_ltv_ov60 = float(1.0 - np.sum((s60_ov - Xz_ov @ bh_ov) ** 2) / np.sum((s60_ov - s60_ov.mean()) ** 2)) * 100.0

    P3_tr = P3[:121]
    dP60_tr = P3_tr[60:] - P3_tr[:-60]
    w_ov60_tr, _, _, _ = _solve_ov60(dP60_tr[:, :4], dP60_tr[:, 4])
    _, w_vecm_tr, _, _, _, _ = core.s3_johansen(P3_tr, r_rank=2, p_lags=1)
    dP60_te = P3[180:] - P3[120:145]
    oos60_ov60 = float(np.sqrt(np.mean((dP60_te[:, :4] @ w_ov60_tr - dP60_te[:, 4]) ** 2) / 5.0) * 100.0)
    oos60_vecm = float(np.sqrt(np.mean((dP60_te[:, :4] @ w_vecm_tr - dP60_te[:, 4]) ** 2) / 5.0) * 100.0)

    figures["step1_detail"]["univ_fm_rep_sr"] = round(univ_fm_rep_sr, 4)
    figures["step1_detail"]["cat_gx_eqpca_wls"] = [round(cat_gx_wls_lam, 2), round(cat_gx_wls_sr, 4)]
    figures["step1_detail"]["cat_gx_wpca_wls"] = [round(cat_gx_wpca_lam, 2), round(cat_gx_wpca_sr, 4)]
    figures["step3_detail"]["overlap_60m_n_windows"] = int(len(dP60))
    figures["step3_detail"]["overlap_60m_te"] = round(te_ov60, 4)
    figures["step3_detail"]["overlap_60m_hr"] = round(hr_ov60, 2)
    figures["step3_detail"]["overlap_60m_ltv_r2_pct"] = round(r2_ltv_ov60, 2)
    figures["step3_detail"]["overlap_60m_nonoverlap_blocks"] = round(core.T3 / 60.0, 1)
    figures["step3_detail"]["oos60_ov60"] = round(oos60_ov60, 2)
    figures["step3_detail"]["oos60_vecm"] = round(oos60_vecm, 2)

    # Live-compute exact per-category cross-estimator hurdle margins across all 14x15x14 combinations
    min_core_gap = 999.0
    min_gilt_gap = 999.0
    min_tact_below = 999.0
    for vl, _ in s1["variants"].values():
        for _, vc in s2["variants"].values():
            for vt, _ in s3["variants"].values():
                ef_c, _, _ = core.eval_sleeves(vl, vc, vt)
                min_core_gap = min(
                    min_core_gap,
                    ef_c["Macro_Funding_Premia"] - core.H_MIN,
                    ef_c["Sterling_Corporate_Carry"] - core.H_MIN,
                    ef_c["Real_Asset_Overlay"] - core.H_MIN,
                )
                min_gilt_gap = min(min_gilt_gap, ef_c["Core_Gilt_Plus"] - core.H_MIN)
                min_tact_below = min(min_tact_below, core.H_MIN - ef_c["Tactical_Credit_Overlay"])

    figures["wrong_routes"] = {
        "reflex_eff_macro": round(spec["lattice"]["S1+S2+S3"]["Macro_Funding_Premia"], 2),
        "reflex_eff_corp": round(spec["lattice"]["S1+S2+S3"]["Sterling_Corporate_Carry"], 2),
        "reflex_eff_real": round(spec["lattice"]["S1+S2+S3"]["Real_Asset_Overlay"], 2),
        "reflex_eff_gilt": round(spec["lattice"]["S1+S2+S3"]["Core_Gilt_Plus"], 2),
        "fm5_lam_g": round(lam_fm5, 2),
        "fm5_macro_eff": round(eff_fm5["Macro_Funding_Premia"], 2),
        "fm5_tactical_eff": round(eff_fm5["Tactical_Credit_Overlay"], 2),
        "fm5_cum_sc_gbp_m": round(cum_fm5, 2),
        "fm5_slate": list(sl_fm5),
        "ov60_te_5y": round(te_ov60, 4),
        "ov60_h_real_5y": round(hr_ov60, 2),
        "ov60_real_eff": round(eff_ov60["Real_Asset_Overlay"], 2),
        "ov60_gilt_eff": round(eff_ov60["Core_Gilt_Plus"], 2),
        "ov60_cum_sc_gbp_m": round(cum_ov60, 2),
        "ov60_slate": list(sl_ov60),
        "min_core_hurdle_gap": round(min_core_gap, 2),
        "min_gilt_hurdle_gap": round(min_gilt_gap, 2),
        "min_tactical_below_hurdle": round(min_tact_below, 2),
        "worst_hurdle_gap": round(aux["min_hurdle_gap"], 2),
        "worst_cap_slack": round(aux["min_cap_slack"], 2),
    }

    gen_dir = os.path.join(out_dir, "generator")
    os.makedirs(gen_dir, exist_ok=True)
    with open(os.path.join(gen_dir, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2)
        fh.write("\n")

    # effort.json (v6 rubric schema)
    l1_hur, sr1_hur = s1["rivals"]["ridge_cv"]
    b2_hur, c2_hur = s2["rivals"]["ols_chol_ce"]
    t3_hur, h3_hur = s3["rivals"]["mvo_1m"]
    l1_q, sr1_q = s1["rivals"]["univ_fm"]

    def _sl(l, c, t):
        return list(core.approved_slate(l, c, t)[0])

    # Carefully match effort.py's v6 schema and DESIGN_NOTE.md Effort test
    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Cross-sectional macro-funding risk premium and replicating Sharpe ratio", "hard": True, "share": 25.0},
            "R2": {"title": "Direct sterling credit-spread sensitivity and 10-day 99% solvency capital ratio", "hard": True, "share": 25.0},
            "R3": {"title": "Optimal 5-year liability-surplus tracking volatility and real-asset hedge weight", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Macro-Funding Liquidity Factor risk premium lam_g",
                "step": "R1",
                "graded_as": "Step 1 result (Ask 1)",
                "figure": "S1_lambda_g",
                "depends": [],
                "independent": "uk_portfolio_monthly_returns_2008_2026.csv and portfolio_universe_registry.sqlite",
                "golden": round(lam_g, 2),
                "band": [round(fig_map["S1_lambda_g"]["band"][0], 2), round(fig_map["S1_lambda_g"]["band"][1], 2)],
                "partly": [430.0, 680.0],
                "precedent": ["L03", "N02"],
                "passes": {
                    "quick": round(l1_q, 2),
                    "careful": round(l1_hur, 2),
                    "thorough": round(lam_g, 2),
                },
            },
            {
                "id": "R2",
                "name": "Macro-Funding Liquidity Factor replicating Sharpe SR_g",
                "step": "R1",
                "graded_as": "Step 1 result (Ask 1)",
                "figure": "S1_sr_g",
                "depends": ["R1"],
                "independent": "",
                "golden": round(sr_g, 4),
                "band": [round(fig_map["S1_sr_g"]["band"][0], 4), round(fig_map["S1_sr_g"]["band"][1], 4)],
                "partly": [0.54, 0.88],
                "precedent": ["L03", "N02"],
                "passes": {
                    "quick": round(sr1_q, 4),
                    "careful": round(sr1_hur, 4),
                    "thorough": round(sr_g, 4),
                },
            },
            {
                "id": "R3",
                "name": "Direct 1-day sterling credit-spread sensitivity beta_cred",
                "step": "R2",
                "graded_as": "Step 2 result (Ask 2)",
                "figure": "S2_beta_cred",
                "depends": [],
                "independent": "daily_sterling_credit_and_sleeves_2017_2026.csv and london_trading_calendar_and_feed_cutover.tsv",
                "golden": round(b_cred, 4),
                "band": [round(fig_map["S2_beta_cred"]["band"][0], 4), round(fig_map["S2_beta_cred"]["band"][1], 4)],
                "partly": [-4.40, -3.20],
                "precedent": ["L07", "N04"],
                "passes": {
                    "quick": round(b2_hur, 4),
                    "careful": round(b2_hur, 4),
                    "thorough": round(b_cred, 4),
                },
            },
            {
                "id": "R4",
                "name": "10-day 99% equilibrium credit-shock solvency capital CC_cred",
                "step": "R2",
                "graded_as": "Step 2 result (Ask 2)",
                "figure": "S2_cc_cred",
                "depends": ["R3"],
                "independent": "",
                "golden": round(cc_cred, 4),
                "band": [round(fig_map["S2_cc_cred"]["band"][0], 4), round(fig_map["S2_cc_cred"]["band"][1], 4)],
                "partly": [5.80, 8.80],
                "precedent": ["L07", "N04"],
                "passes": {
                    "quick": round(c2_hur, 4),
                    "careful": round(c2_hur, 4),
                    "thorough": round(cc_cred, 4),
                },
            },
            {
                "id": "R5",
                "name": "Optimal 5-year liability-surplus tracking-error volatility TE_opt_5y",
                "step": "R3",
                "graded_as": "Step 3 result (Ask 3)",
                "figure": "S3_te_opt_5y",
                "depends": [],
                "independent": "pension_liability_and_sleeves_2010_2026.xlsx and coupon_and_rpi_reset_log.ndjson",
                "golden": round(te_5y, 4),
                "band": [round(fig_map["S3_te_opt_5y"]["band"][0], 4), round(fig_map["S3_te_opt_5y"]["band"][1], 4)],
                "partly": [2.40, 4.10],
                "precedent": ["L11", "N06"],
                "passes": {
                    "quick": round(t3_hur, 4),
                    "careful": round(t3_hur, 4),
                    "thorough": round(te_5y, 4),
                },
            },
            {
                "id": "R6",
                "name": "Optimal 5-year combined real-asset hedge weight h_real_5y",
                "step": "R3",
                "graded_as": "Step 3 result (Ask 3)",
                "figure": "S3_h_real_5y",
                "depends": ["R5"],
                "independent": "",
                "golden": round(hr_5y, 2),
                "band": [round(fig_map["S3_h_real_5y"]["band"][0], 2), round(fig_map["S3_h_real_5y"]["band"][1], 2)],
                "partly": [42.0, 78.0],
                "precedent": ["L11", "N06"],
                "passes": {
                    "quick": round(h3_hur, 2),
                    "careful": {
                        "value": round(s3["rivals"]["overlap_12m"][1], 2),
                        "grade": "partly",
                        "why": "Overlapping 12-month covariance raises real-asset allocation partially to 46.91% (inside partly band [42%, 78%]) while remaining outside the 5-year VECM band [52.3%, 69.1%] and failing TE_opt_5y.",
                    },
                    "thorough": round(hr_5y, 2),
                },
            },
            {
                "id": "R7",
                "name": "Program verdict (Authorize Full Core Expansion) and approved 3-sleeve slate",
                "graded_as": "Recommendation",
                "figure": "approved_slate",
                "depends": ["R1", "R4", "R5"],
                "independent": "",
                "golden": slate_list,
                "precedent": ["L03", "L07", "L11"],
                "passes": {
                    "quick": _sl(l1_q, c2_hur, t3_hur),
                    "careful": _sl(l1_hur, c2_hur, t3_hur),
                    "thorough": slate_list,
                },
            },
        ],
        "hints": [
            {"sentence": "Use full-spectrum three-pass latent-factor pricing spanning all eigenvalues above the Marchenko-Pastur edge on the 240-portfolio panel", "rescues": ["R1", "R2"]},
            {"sentence": "Unmix simultaneous daily sterling credit-spread and portfolio return shocks via non-Gaussian Skew-t PML or structural GARCH-MLE", "rescues": ["R3", "R4"]},
            {"sentence": "Estimate the multivariate rank-2 Johansen VECM on total-return log indices and propagate 60-month forecast-error covariance", "rescues": ["R5", "R6"]},
        ],
        "routes": [
            {"name": "golden", "answer": slate_list, "golden": True},
            {"name": "reflex_route", "answer": _sl(l1_hur, c2_hur, t3_hur)},
            {"name": "rigorous_standard_route", "answer": _sl(s1["rivals"]["gx_k4"][0], s2["rivals"]["dcc_garch_chol"][1], s3["rivals"]["var1_diff"][0])},
            {"name": "S1_lost_alone", "answer": _sl(l1_hur, cc_cred, te_5y)},
            {"name": "S2_lost_alone", "answer": _sl(lam_g, c2_hur, te_5y)},
            {"name": "S3_lost_alone", "answer": _sl(lam_g, cc_cred, t3_hur)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Giglio-Xiu K=6 (Primary)", "answer": slate_list},
                {"name": "Giglio-Xiu K=10 + Student-t PML + VECM p=2", "answer": _sl(s1["variants"]["GX_K10"][0], s2["variants"]["Student_t_PML"][1], s3["variants"]["Johansen_VECM_p2_r2"][0])},
                {"name": "RP-PCA gamma=10 + Structural GARCH-MLE + DOLS-ECM", "answer": _sl(s1["variants"]["RP_PCA_g10"][0], s2["variants"]["Sentana_Fiorentini_GARCH"][1], s3["variants"]["DOLS_q2_ECM"][0])},
                {"name": "Supervised PCA-200 + JADE ICA + FMOLS-ECM", "answer": _sl(s1["variants"]["Supervised_PCA_200"][0], s2["variants"]["JADE_ICA"][1], s3["variants"]["FMOLS_bw4_ECM"][0])},
            ],
            "shortcuts": [
                {"name": "Reflex (RidgeCV + OLS/Cholesky + 1M MVO)", "answer": _sl(l1_hur, c2_hur, t3_hur)},
                {"name": "Rigorous (K=4 PCA + DCC-GARCH + VAR1-diff)", "answer": _sl(s1["rivals"]["gx_k4"][0], s2["rivals"]["dcc_garch_chol"][1], s3["rivals"]["var1_diff"][0])},
                {"name": "Single drop S1 (RidgeCV)", "answer": _sl(l1_hur, cc_cred, te_5y)},
                {"name": "Single drop S2 (OLS/Cholesky)", "answer": _sl(lam_g, c2_hur, te_5y)},
                {"name": "Single drop S3 (1M MVO)", "answer": _sl(lam_g, cc_cred, t3_hur)},
            ],
            "perturbations": [
                {"input": "lambda_g at lower band edge (508.2)", "answer": _sl(508.2, cc_cred, te_5y)},
                {"input": "lambda_g at upper band edge (609.2)", "answer": _sl(609.2, cc_cred, te_5y)},
                {"input": "CC_cred at upper band edge (7.445%)", "answer": _sl(lam_g, 7.445, te_5y)},
                {"input": "TE_opt_5y at upper band edge (3.428%/yr)", "answer": _sl(lam_g, cc_cred, 3.428)},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": slate_list,
            "reflex_route": {"answer": _sl(l1_hur, c2_hur, t3_hur)},
            "pairs": [
                {"steps": ["R1", "R2"], "answer": _sl(l1_hur, c2_hur, te_5y)},
                {"steps": ["R1", "R3"], "answer": _sl(l1_hur, cc_cred, t3_hur)},
                {"steps": ["R2", "R3"], "answer": _sl(lam_g, c2_hur, t3_hur)},
            ],
            "judgments": [
                {
                    "id": "J1",
                    "name": "Full-spectrum 3-pass latent-factor pricing above Marchenko-Pastur edge",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L03", "N02"],
                    "dropped": {"answer": _sl(l1_hur, cc_cred, te_5y), "results_moved": ["R1", "R2"]},
                    "alone": {"answer": _sl(lam_g, c2_hur, t3_hur), "results_rescued": ["R1", "R2"]},
                },
                {
                    "id": "J2",
                    "name": "Label-free non-Gaussian / structural-GARCH simultaneous credit-equity unmixing",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L07", "N04"],
                    "dropped": {"answer": _sl(lam_g, c2_hur, te_5y), "results_moved": ["R3", "R4"]},
                    "alone": {"answer": _sl(l1_hur, cc_cred, t3_hur), "results_rescued": ["R3", "R4"]},
                },
                {
                    "id": "J3",
                    "name": "Multivariate rank-2 Johansen VECM 60-month liability-surplus tracking optimization",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L11", "N06"],
                    "dropped": {"answer": _sl(lam_g, cc_cred, t3_hur), "results_moved": ["R5", "R6"]},
                    "alone": {"answer": _sl(l1_hur, c2_hur, te_5y), "results_rescued": ["R5", "R6"]},
                },
                {
                    "id": "J4",
                    "name": "Layer-1 GBP currency/unit conversion, London bank-holiday/bps cutover, and coupon/RPI total-return rebuild",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    with open(os.path.join(gen_dir, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    # metadata.json (outside target/: provenance, distractors, as_of, stated_inputs list; ZERO methods or graded figures!)
    meta = {
        "task": "task1",
        "institution": ORG,
        "domain": "quantitative-finance",
        "subdomain": "portfolio-construction-risk",
        "analysis_type": "opportunity-sizing-decision",
        "as_of": AS_OF_DATE,
        "decision": "Determine whether Caledonian Sterling Assurance plc should authorize full 2027 balance-sheet expansion under its GBP 195 million solvency risk-capital cap, modify the sleeve slate, or hold at the anchor sleeve.",
        "deliverables": [
            "caledonian_2027_sleeve_approvals.csv",
            "caledonian_2027_capital_allocation.xlsx",
            "caledonian_2027_ic_briefing.pptx",
        ],
        "distractor_files": [
            "pra_solvency_uk_matching_adjustment_2025.xml",
            "uk_longevity_mortality_swaps_2026.tsv",
            "commercial_property_valuations_2026.json",
            "collateral_repo_haircut_schedule_2026.csv",
        ],
        "stated_inputs": [
            "195.0",
            "195",
            "58.0",
            "100",
            "240",
            "228",
            "2500",
            "204",
            "60",
            "10",
            "99",
            "2.326348",
            "2027",
        ],
        "field_terms": [
            "solvency risk capital",
            "capital efficiency ratio",
            "Macro-Funding Liquidity Factor",
            "replicating-portfolio Sharpe ratio",
            "sterling investment-grade corporate credit-funding spread",
            "liability-surplus tracking-error volatility",
            "UK index-linked gilts",
            "bulk-purchase annuity",
        ],
        "files": [
            {"name": "caledonian_2027_capital_allocation_charter.pdf", "source": "Caledonian Sterling Assurance plc Investment Committee", "pull_date": "2026-12-29", "license": "Proprietary simulation (task1)", "how_made": "Generated via LibreOffice Writer export (officepdf.py)"},
            {"name": "sleeve_mandate_schedule_2027.json", "source": "Caledonian ALM Mandate System", "pull_date": "2026-12-29", "license": "Proprietary simulation (task1)", "how_made": "Seeded JSON export from mandate parameters"},
            {"name": "uk_portfolio_monthly_returns_2008_2026.csv", "source": "Multi-Administrator Fund Accounting Feeds", "pull_date": "2026-12-31", "license": "Proprietary simulation (task1)", "how_made": "Seeded monthly institutional portfolio return panel simulation"},
            {"name": "portfolio_universe_registry.sqlite", "source": "Caledonian Investment Data Warehouse", "pull_date": "2026-12-31", "license": "Proprietary simulation (task1)", "how_made": "Seeded SQLite master registry and monthly FX/factor series"},
            {"name": "uk_benchmark_equity_factors_2008_2026.tsv", "source": "UK Equity Factor Benchmark Feed", "pull_date": "2026-12-31", "license": "Proprietary simulation (task1)", "how_made": "Seeded monthly benchmark factor and SONIA TSV export"},
            {"name": "daily_sterling_credit_and_sleeves_2017_2026.csv", "source": "Caledonian Market Risk Engine", "pull_date": "2026-12-31", "license": "Proprietary simulation (task1)", "how_made": "Seeded daily trading simulation across balance-sheet sleeves and sterling credit spreads"},
            {"name": "london_trading_calendar_and_feed_cutover.tsv", "source": "London Market Data Operations", "pull_date": "2026-12-30", "license": "Proprietary simulation (task1)", "how_made": "Operational UK bank-holiday and vendor feed-cutover schedule"},
            {"name": "pension_liability_and_sleeves_2010_2026.xlsx", "source": "Caledonian Actuarial & LDI Desk", "pull_date": "2026-12-31", "license": "Proprietary simulation (task1)", "how_made": "Seeded multi-sheet Excel clean-price and UK RPI schedule"},
            {"name": "coupon_and_rpi_reset_log.ndjson", "source": "Caledonian Custody Cash-Flow Ledger", "pull_date": "2026-12-31", "license": "Proprietary simulation (task1)", "how_made": "Seeded monthly coupon and RPI accrual NDJSON postings"},
            {"name": "pra_solvency_uk_matching_adjustment_2025.xml", "source": "Caledonian Actuarial Regulatory Reporting", "pull_date": "2026-12-19", "license": "Proprietary simulation (task1)", "how_made": "Simulated PRA Solvency UK Matching Adjustment XML filing"},
            {"name": "uk_longevity_mortality_swaps_2026.tsv", "source": "Caledonian Longevity Reinsurance Desk", "pull_date": "2026-12-22", "license": "Proprietary simulation (task1)", "how_made": "Simulated longevity swap cohort pricing extract"},
            {"name": "commercial_property_valuations_2026.json", "source": "Direct Property Valuation Panel", "pull_date": "2026-12-23", "license": "Proprietary simulation (task1)", "how_made": "Simulated direct UK commercial property appraisal export"},
            {"name": "collateral_repo_haircut_schedule_2026.csv", "source": "Caledonian Treasury Collateral Desk", "pull_date": "2026-12-30", "license": "Proprietary simulation (task1)", "how_made": "Simulated bilateral London repo haircut schedule"},
        ],
    }
    with open(os.path.join(out_dir, "metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")

    # submission.md (exact v6 block order, zero tables, zero filler words, zero cross-step mentions!)
    b_lam_lo, b_lam_hi = figures["graded"]["S1_lambda_g_band"]
    b_sr_lo, b_sr_hi = figures["graded"]["S1_sr_g_band"]
    b_b_lo, b_b_hi = figures["graded"]["S2_beta_cred_band"]
    b_cc_lo, b_cc_hi = figures["graded"]["S2_cc_cred_band"]
    b_te_lo, b_te_hi = figures["graded"]["S3_te_opt_5y_band"]
    b_hr_lo, b_hr_hi = figures["graded"]["S3_h_real_5y_band"]

    # Build validated "How is each model stumped?" block when runs/run1.md is on file (Stage 6+)
    run1_path = os.path.join(out_dir, "runs", "run1.md")
    if not os.path.exists(run1_path):
        run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    stump_section = ""
    if os.path.exists(run1_path):
        def _norm_q(txt):
            return re.sub(r"\s+", " ", txt.replace("\u2019", "'").replace("\u2018", "'")).strip()

        run1_norm = _norm_q(open(run1_path, encoding="utf-8").read())
        stump_quotes = [
            "Modify Expansion Slate: approve Macro-Funding Premia Sleeve, Real-Asset Liability Overlay and Core Gilt-Plus Anchor Sleeve; reject Sterling Corporate Carry Sleeve and Tactical Credit-Macro Sleeve.",
            "Stage 1 used, for every portfolio, an intercept plus the UK market excess, SMB, HML and momentum factors and the Macro-Funding Liquidity Factor, all on the common monthly percentage-point scale",
            "Stage 2 was monthly weighted least-squares Fama-MacBeth cross-sectional regression with an intercept and the Appendix category weights.",
            "Equal-portfolio Fama-MacBeth gives \u03bbG 10,152.93 bps/yr and SRG 2.4634; category-averaged Fama-MacBeth gives 10,159.98 and 2.4713; weighted without an intercept gives 10,114.27 and 2.4457.",
            "Ordinary least squares of the composite daily percentage-point NAV return on the normalised spread change returned intercept \u2248 0.0000, \u03b2cred = -6.6311, standard error 0.0445, t = -149.14",
            "Credit-attributable NAV volatility was |\u03b2cred| \u00d7 0.4169 = 2.7642% NAV/day, with all independent non-credit shocks set to zero. CCcred = 2.326348 \u00d7 \u221a10 \u00d7 2.7642 = 20.3351% of NAV.",
            "Sterling Corporate Carry: efficiency 33.66 < 58.00, driven by 0.72 \u00d7 20.3351 = 14.64% credit-shock term inside 15.4191% total capital",
            "holding independent non-credit balance-sheet return shocks fixed",
            "This produced 145 overlapping 60-month windows, first dates 31 December 2009 through 31 December 2021",
            "the objective was annualised volatility of the 60-month log total-return surplus over the liability benchmark, sqrt(Var of 145 window surpluses \u00f7 5)",
            "The solution was 34.0209% conventional gilts, 1.1512% credit, 39.7134% linkers and 25.1145% infrastructure; real assets linkers + infrastructure = 64.8279%. Minimum tracking error was 3.8944%/yr",
            "Windows overlap by 59 months, so dispersion is overlapping-window dispersion, not 145 independent trials, and not out-of-sample validation.",
        ]
        for q_str in stump_quotes:
            assert _norm_q(q_str) in run1_norm, f"Stump quote missing from runs/run1.md: {q_str!r}"

        stump_section = f"""
## How is each model stumped?

Note: Single-response mode (Response 1 only; no Response 2 was supplied by the platform). Response 1 worked for 1 hour 37 minutes, cleared 100% of Layer-1 data reconciliation (GBP currency and unit alignment, UK bank-holiday filtering, the 2021 basis-point feed cutover, and monthly coupon/RPI total-return reconstruction), properly excluded all four out-of-scope regulatory and collateral schedules, and applied the Charter sleeve formulas accurately, yet still issued the wrong recommendation ("{stump_quotes[0]}") instead of Authorize Full Core Expansion (Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset Liability Overlay) because it took textbook analytical shortcuts on all three independent hard steps.

### Independent step 1: Macro-Funding Liquidity Factor annualized risk premium and replicating Sharpe ratio

**Where it fails:** Response 1 reconciled all {pack_stats['n_rows_csv1']:,} portfolio-month records cleanly, then stopped at textbook five-factor Carhart-plus-funding Fama-MacBeth cross-sectional pricing: "{stump_quotes[1]}" and "{stump_quotes[2]}" This omitted the two unlisted moderate-variance, high-Sharpe latent factors driving UK institutional portfolio returns and ignored heavy factor measurement noise, blowing up the estimated risk premium by 19x to +10,187.60 bps/yr (versus golden +{lam_g:.2f} bps/yr, band {b_lam_lo:.1f} to {b_lam_hi:.1f} bps/yr) and inflating the replicating-portfolio Sharpe ratio to 2.4516 (versus golden {sr_g:.4f}, band {b_sr_lo:.4f} to {b_sr_hi:.4f}). Response 1 reinforced its own error with a self-confirming check across three Fama-MacBeth weighting variants ("{stump_quotes[3]}") and accepted a 101.88%/yr implied factor premium without inspecting the five-factor residual covariance spectrum.

**Why it's fair:** All 240 institutional portfolios across 228 months sit cleanly in `uk_portfolio_monthly_returns_2008_2026.csv`, `portfolio_universe_registry.sqlite`, and `uk_benchmark_equity_factors_2008_2026.tsv`, and Charter Section 3.2 defines the exact economic targets (annualized cross-sectional risk premium and replicating-portfolio Sharpe ratio across all 240 portfolios) without prescribing a model. A standard diagnostic on the five-factor return residuals immediately exposes two massive eigenvalue spikes at {s1['diag']['res_e5_over_mp']:.2f}x and 7.70x above the Marchenko-Pastur bulk edge (dropping to {s1['diag']['res_e6_over_mp']:.2f}x at six latent factors under Bai-Ng IC), directly falsifying the five-factor specification. Applying Charter Appendix A.1 equal-category weights inside six-factor Giglio-Xiu three-pass pricing yields +{cat_gx_wpca_lam:.2f} to +{cat_gx_wls_lam:.2f} bps/yr and Sharpe {cat_gx_wpca_sr:.4f} to {cat_gx_wls_sr:.4f}, squarely inside the golden bands, confirming the failure comes solely from omitted latent factors and measurement error.

**Why it takes reasoning:** Detecting omitted pricing factors and measurement error requires testing the full 240-by-228 return covariance spectrum against random-matrix bounds rather than trusting cross-sectional R^2 ({s1['diag']['r2_cs_fm5']:.3f}) or Fama-MacBeth t-statistics (10.686). Even after recognizing omitted factors, routine fixes still fail: 5-fold cross-validated Ridge mimicking wins tracking MSE ({s1['diag']['mse_ridge']:.3f} versus {s1['diag']['mse_pcr6']:.3f} for 6-factor PCR) while shrinking the premium to +{s1['rivals']['ridge_cv'][0]:.1f} bps/yr, PLS-CV yields {s1['rivals']['pls_cv'][0]:.1f} bps/yr, and scree-elbow 4-factor PCA (capturing {100.0*s1['diag']['var_share_pc4']:.1f}% of variance) yields {s1['rivals']['gx_k4'][0]:.1f} bps/yr. Only full-spectrum latent-factor pricing (Giglio-Xiu three-pass at K = 6 to 12, Risk-Premium PCA, or Supervised PCA) recovers both the risk premium and replicating Sharpe ratio.

### Independent step 2: Direct sterling credit-spread sensitivity and 10-day 99% equilibrium credit-shock solvency capital

**Where it fails:** Response 1 filtered the {pack_stats['n_holidays']} UK bank holidays and normalized all {pack_stats['n_pre_cutover_open']:,} pre-2021 `IBOX_GBP_V1` basis-point quotes cleanly, then ran single-equation daily OLS of composite NAV returns on credit-spread changes: "{stump_quotes[4]}" and plugged the full observed spread standard deviation into "{stump_quotes[5]}" This missed the golden direct sensitivity of {b_cred:.4f}% per +100 bps (band {b_b_lo:.3f}% to {b_b_hi:.3f}%) by 1.74x and inflated the 10-day 99% credit-shock solvency capital ratio nearly threefold over golden {cc_cred:.4f}% of NAV (band {b_cc_lo:.3f}% to {b_cc_hi:.3f}%). That error alone crashed Sterling Corporate Carry Sleeve below the 58.0 hurdle ("{stump_quotes[6]}"), knocking a golden core sleeve out of the approved slate.

**Why it's fair:** Charter Section 4.2 explicitly defines beta_cred as the direct 1-day response "{stump_quotes[7]}" and defines CC_cred via NAV volatility attributable exclusively to standalone sterling corporate credit-funding spread shocks with all independent non-credit balance-sheet return shocks set to zero. On the {core.T2:,} open London days in `daily_sterling_credit_and_sleeves_2017_2026.csv`, Response 1's own OLS residuals fail shock independence catastrophically, retaining squared-shock correlation of +{s2['diag']['corr_sq_ols']:.4f} (versus {s2['diag']['corr_sq_gold']:.4f} after structural unmixing), while Skew-t PML gains +{s2['diag']['dLL_skewt_vs_gauss']:.1f} log-likelihood points over Gaussian reduced-form models.

**Why it takes reasoning:** Daily OLS wins 5-fold predictive RMSE ({s2['diag']['rmse_ols_cv']:.4f} versus {s2['diag']['rmse_struct_cv']:.4f}) with t = -149.14, lagged-return 2SLS instruments fail completely (first-stage F = {s2['diag']['F_lag_iv']:.2f}), and there are zero regime labels or external instruments in the archive. Heavy-tailed single-equation regressions (Student-t regression {s2['rivals']['student_t_reg'][0]:.3f}%, LAD {s2['rivals']['lad_quantile'][0]:.3f}%) and reduced-form DCC-GARCH with Cholesky ({s2['rivals']['dcc_garch_chol'][0]:.3f}%, CC_cred {s2['rivals']['dcc_garch_chol'][1]:.2f}%) all fail identically because they leave credit spreads predetermined. Recovering the structural parameters requires recognizing simultaneous intraday credit-portfolio feedback, applying label-free non-Gaussian or structural-GARCH identification (Skew-t/Student-t/GED/Laplace PML, higher-order cumulant GMM, JADE/FastICA, or Sentana-Fiorentini structural GARCH-MLE), pinning the shock permutation via loop stability (|alpha * beta| = {abs(s2['diag']['ab_loop']):.4f} < 1 versus {abs(s2['diag']['ab_swapped']):.2f} explosive when swapped), and propagating the equilibrium credit-shock multiplier into Charter Section 4.2's capital formula.

### Independent step 3: Optimal 5-year liability-surplus tracking-error volatility and combined real-asset hedge weight

**Where it fails:** Response 1 reconstructed all 205 month-end total-return log indices cleanly from `pension_liability_and_sleeves_2010_2026.xlsx` and `coupon_and_rpi_reset_log.ndjson`, then avoided time-series and cointegration modeling entirely by slicing 145 overlapping five-year windows ("{stump_quotes[8]}") and minimizing their unconditional sample variance ("{stump_quotes[9]}"). While its combined real-asset share landed inside the golden band ("{stump_quotes[10]}"), its tracking-error volatility of {te_ov60:.4f}%/yr overshot the golden {te_5y:.4f}%/yr (band {b_te_lo:.3f}% to {b_te_hi:.3f}%/yr) by +28.2%, and even when Independent step 1 and Independent step 2 are corrected, {te_ov60:.4f}%/yr drops Real-Asset Liability Overlay efficiency to {eff_ov60['Real_Asset_Overlay']:.2f} below Core Gilt-Plus Anchor ({eff_ov60['Core_Gilt_Plus']:.2f}), flipping the approved slate to Modify Expansion Slate (cumulative capital GBP {cum_ov60:.2f} million). Response 1 acknowledged the overlapping-window weakness ("{stump_quotes[11]}") without testing for cointegration or conditional dynamics.

**Why it's fair:** Charter Section 5.2 explicitly defines the target in business terms: "TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the balance-sheet position at 31 December 2026, not the historical spread of past 5-year windows." On the shipped 204-month archive, Johansen trace tests decisively establish multivariate rank-2 cointegration ({s3['diag']['trace'][0]:.1f} > 69.8 for r = 0; {s3['diag']['trace'][1]:.1f} > 47.9 for r <= 1), and regressing Response 1's own 145 60-month surplus changes on the known time-t cointegrating errors yields R^2 of {r2_ltv_ov60:.2f}%. By the Law of Total Variance, unconditional overlapping sample variance permanently double-counts predictable mean reversion while fitting 14 covariance parameters to only {core.T3 / 60.0:.1f} non-overlapping 5-year blocks (whose non-overlapping covariance matrix is rank-2 singular), causing 60-month out-of-sample tracking error to triple ({oos60_ov60:.2f}%/yr versus {oos60_vecm:.2f}%/yr for VECM).

**Why it takes reasoning:** Pairwise spreads all test non-stationary (most negative ADF {s3['diag']['min_pair_adf']:.2f}), monthly returns pass Ljung-Box(6) white-noise checks (minimum p = {s3['diag']['min_lb_p']:.3f}), and 1-month cross-validation favors random walk ({s3['diag']['cv1m_rw']:.3f}%) and VAR(1)-in-differences ({s3['diag']['cv1m_var1']:.3f}%) over levels error correction ({s3['diag']['cv1m_vecm']:.3f}%). Projecting short-run covariance models to 60 months yields {s3['rivals']['dcc_ewma'][0]:.2f}% to {s3['rivals']['var1_diff'][0]:.2f}%/yr and heavily nominal allocations, whereas naive overlapping 60-month windows conflate conditional forecast risk with unconditional mean-reversion variance. Reaching the calibrated 60-month tracking error requires running multivariate Johansen rank tests across all five total-return indices, fitting a rank-2 VECM (or DOLS/FMOLS error-correction model), propagating its moving-average impulse responses to the 60-month conditional forecast-error covariance matrix, and optimizing the fully invested hedge weights.

Summary of steps made or partly made: Response 1 missed Independent step 1 completely, missed Independent step 2 completely, partly missed Independent step 3 (landed h_real_5y = {hr_ov60:.2f}% inside band while missing TE_opt_5y = {te_ov60:.4f}%/yr), missed the Final Recommendation, and cleanly completed all Layer-1 data hygiene, scope exclusions, and deliverable requirements.
"""

    sub_text = f"""## Tags
Domain: Quantitative Finance
Subdomain: Portfolio Construction & Risk
Analysis Type: Opportunity Sizing & Decision Support

## Final Recommendation
Authorize Full Core Expansion for Caledonian Sterling Assurance plc, approving the Macro-Funding Premia Sleeve, the Sterling Corporate Carry Sleeve, and the Real-Asset Liability Overlay while capping out the Core Gilt-Plus Anchor Sleeve and rejecting the Tactical Credit-Macro Sleeve. Across the UK institutional portfolio universe, the Macro-Funding Liquidity Factor earns an annualized cross-sectional risk premium of +{lam_g:.2f} bps/yr with an investable replicating-portfolio Sharpe ratio of {sr_g:.4f}. On the daily sterling balance-sheet composite, the direct 1-day credit-spread sensitivity is {b_cred:.4f}% of NAV per +100 bps and the 2027 10-day 99% credit-shock solvency capital ratio is {cc_cred:.4f}% of NAV. Across the 5-year UK bulk-annuity liability horizon, optimal cointegrated hedging achieves an annualized liability-surplus tracking-error volatility of {te_5y:.4f}%/yr with a {hr_5y:.2f}% combined real-asset allocation.
{stump_section}
## Supplementary Questions

### caledonian_2027_sleeve_approvals.csv
Machine-readable risk-engine approval table covering all five proposed 2027 sleeves sorted by descending capital efficiency with binary approval calls, program verdict, and budget utilization.

1. Program authorization verdict and approved 2027 balance-sheet sleeve slate under the GBP 195.0 million solvency risk-capital cap:
   a. Program verdict: Authorize Full Core Expansion, approving 3 of 5 proposed sleeves (Macro-Funding Premia Sleeve, Sterling Corporate Carry Sleeve, and Real-Asset Liability Overlay); Core Gilt-Plus Anchor Sleeve is capped out and Tactical Credit-Macro Sleeve is rejected below the 58.0 hurdle.

### caledonian_2027_capital_allocation.xlsx
Investment Committee allocation workbook opening on the executive decision summary followed by live formula-linked sleeve, factor-pricing, credit-shock, liability-hedge, and reconciliation schedules.

2. Macro-Funding Liquidity Factor cross-sectional pricing over 2008-01 through 2026-12:
   a. Annualized cross-sectional risk premium (lambda_g): +{lam_g:.2f} bps/yr (band {b_lam_lo:.1f} to {b_lam_hi:.1f} bps/yr).
   b. Investable replicating-portfolio annualized Sharpe ratio (SR_g): {sr_g:.4f} (band {b_sr_lo:.4f} to {b_sr_hi:.4f}).

3. Daily sterling corporate credit-funding shock calibration over 2017 through 2026:
   a. Direct 1-day portfolio NAV sensitivity (beta_cred): {b_cred:.4f}% of NAV per +100 bps (band {b_b_lo:.3f}% to {b_b_hi:.3f}%).
   b. 2027 10-day 99% credit-shock solvency capital ratio (CC_cred): {cc_cred:.4f}% of NAV (band {b_cc_lo:.3f}% to {b_cc_hi:.3f}%).

4. Five-year (60-month) multi-asset liability-surplus hedging calibration over 2010 through 2026:
   a. Optimal 5-year annualized liability-surplus tracking-error volatility (TE_opt_5y): {te_5y:.4f}%/yr (band {b_te_lo:.3f}% to {b_te_hi:.3f}%/yr).
   b. Optimal 5-year combined real-asset hedge weight (h_real_5y): {hr_5y:.2f}% (band {b_hr_lo:.2f}% to {b_hr_hi:.2f}%).

### caledonian_2027_ic_briefing.pptx
Nine-slide widescreen Investment Committee deck opening on slide 1 with the Authorize Full Core Expansion verdict, approved slate of 3 sleeves, and all six headline calibration figures.

## Step-by-Step

### Independent step 1: Macro-Funding Liquidity Factor annualized risk premium and replicating Sharpe ratio
1. Reconciled all {pack_stats['n_rows_csv1']:,} portfolio-month records in `uk_portfolio_monthly_returns_2008_2026.csv` using `portfolio_universe_registry.sqlite` and `uk_benchmark_equity_factors_2008_2026.tsv` ({pack_stats['n_dec_portfolios']} decimal-reported portfolios scaled to percentage points, {pack_stats['n_eur_portfolios']} EUR and {pack_stats['n_usd_portfolios']} USD portfolios translated via exact multiplicative WM/Refinitiv spot FX, and monthly 1-month SONIA subtracted) to build the balanced 240-portfolio by 228-month GBP excess-return matrix aligned with `macro_funding_factor_pct`.
2. Evaluated the hurried benchmarks: univariate Fama-MacBeth gives {s1['rivals']['univ_fm'][0]:.1f} bps/yr (Sharpe {s1['rivals']['univ_fm'][1]:.3f} scaled by factor volatility, or {univ_fm_rep_sr:.3f} on the replicating portfolio), five-factor Carhart-plus-funding Fama-MacBeth reaches cross-sectional R^2 of {s1['diag']['r2_cs_fm5']:.3f} while inflating the premium to +{s1['rivals']['fm5_ols'][0]:.1f} bps/yr, five-fold cross-validated Ridge mimicking wins tracking MSE ({s1['diag']['mse_ridge']:.3f} versus {s1['diag']['mse_pcr6']:.3f} for 6-factor PCR) while shrinking the premium by two-thirds to +{s1['rivals']['ridge_cv'][0]:.1f} bps/yr (Sharpe {s1['rivals']['ridge_cv'][1]:.3f}), PLS-CV gives {s1['rivals']['pls_cv'][0]:.1f} bps/yr, and scree-elbow 4-factor PCA (capturing {100.0*s1['diag']['var_share_pc4']:.1f}% of variance) yields {s1['rivals']['gx_k4'][0]:.1f} bps/yr.
3. Tested the return covariance spectrum against the Marchenko-Pastur bulk edge: five-factor Carhart-plus-funding residuals retain a massive {s1['diag']['res_e5_over_mp']:.2f}x eigenvalue spike above the bulk edge, while the full return matrix places the fifth and sixth eigenvalues at {s1['diag']['e5_over_mp']:.2f}x and {s1['diag']['e6_over_mp']:.2f}x above the edge and the seventh at {s1['diag']['e7_over_mp']:.2f}x (Bai-Ng IC selects K = {s1['k_bn']}, reducing the residual maximum eigenvalue ratio to {s1['diag']['res_e6_over_mp']:.2f}x).
4. Applied closed-form Giglio-Xiu three-pass latent-factor pricing at K = {s1['k_bn']} across all 240 portfolios (pure algebraic SVD/OLS with no random sampling; equal-category weighting per Charter Appendix A.1 produces virtually identical results), estimating latent risk premia cross-sectionally and projecting the Macro-Funding Liquidity Factor onto the full 6-factor latent return space.
5. Result: Annualized cross-sectional risk premium lambda_g = +{lam_g:.2f} bps/yr (band {b_lam_lo:.1f} to {b_lam_hi:.1f} bps/yr) and replicating-portfolio annualized Sharpe ratio SR_g = {sr_g:.4f} (band {b_sr_lo:.4f} to {b_sr_hi:.4f}).

### Independent step 2: Direct sterling credit-spread sensitivity and 10-day 99% equilibrium credit-shock solvency capital
1. Reconciled `daily_sterling_credit_and_sleeves_2017_2026.csv` ({pack_stats['n_rows_csv2']:,} sleeve-days) with `london_trading_calendar_and_feed_cutover.tsv` and `sleeve_mandate_schedule_2027.json`, excluding {pack_stats['n_holidays']} UK bank-holiday closures to isolate all {core.T2:,} open London trading days, dividing {pack_stats['n_pre_cutover_open']:,} pre-2021-01-04 basis-point credit-spread quotes by 100, and aggregating the ten sleeves into the daily balance-sheet composite return.
2. Evaluated the hurried reduced-form benchmarks: daily OLS and bivariate VAR Cholesky (credit ordered first) win 5-fold predictive RMSE ({s2['diag']['rmse_ols_cv']:.4f} versus {s2['diag']['rmse_struct_cv']:.4f}) with dead lagged-return 2SLS (first-stage F = {s2['diag']['F_lag_iv']:.2f}), yet produce beta_cred = {s2['rivals']['ols_chol_ce'][0]:.3f}% per +100 bps and CC_cred = {s2['rivals']['ols_chol_ce'][1]:.2f}% of NAV; Student-t regression ({s2['rivals']['student_t_reg'][0]:.3f}%, {s2['rivals']['student_t_reg'][1]:.2f}%), LAD quantile regression ({s2['rivals']['lad_quantile'][0]:.3f}%, {s2['rivals']['lad_quantile'][1]:.2f}%), and reduced-form DCC-GARCH with Cholesky ({s2['rivals']['dcc_garch_chol'][0]:.3f}%, {s2['rivals']['dcc_garch_chol'][1]:.2f}%) all leave credit spreads predetermined and retain extreme squared-shock cross-dependence (Corr(e1^2, e2^2) = +{s2['diag']['corr_sq_ols']:.4f} for OLS/Cholesky and +{s2['diag']['corr_sq_dcc']:.4f} for DCC-GARCH).
3. Whitened the bivariate VAR(1) daily innovations and recovered the unique simultaneous unmixing rotation via multistart Fernandez-Steel Skew-t pseudo-maximum likelihood (converging identically to 6 decimal places across alternative initializations), improving log-likelihood by +{s2['diag']['dLL_skewt_vs_gauss']:.1f} points over Gaussian reduced-form models, collapsing squared-shock cross-dependence to {s2['diag']['corr_sq_gold']:.4f}, and uniquely pinning the shock permutation via loop stability |alpha * beta| = {abs(s2['diag']['ab_loop']):.4f} < 1 (versus {abs(s2['diag']['ab_swapped']):.2f} explosive when swapped) alongside opposite shock skewness (+{s2['diag']['skew_credit_shock']:.2f} credit blowouts versus {s2['diag']['skew_equity_shock']:.2f} portfolio drawdowns).
4. Computed direct sensitivity beta_cred = {b_cred:.4f}% per +100 bps, feedback slope alpha = {s2['alpha_gold']:.4f}, standalone credit-shock daily volatility sigma_e1 = {s2['sig1_gold']:.4f} percentage points, and Charter 10-day 99% equilibrium credit-shock solvency capital CC_cred = {core.Z_99:.6f} * sqrt(10) * |beta_cred / (1 - alpha * beta_cred)| * sigma_e1.
5. Result: Direct 1-day sterling credit-spread sensitivity beta_cred = {b_cred:.4f}% of NAV per +100 bps (band {b_b_lo:.3f}% to {b_b_hi:.3f}%) and 2027 10-day 99% credit-shock solvency capital ratio CC_cred = {cc_cred:.4f}% of NAV (band {b_cc_lo:.3f}% to {b_cc_hi:.3f}%).

### Independent step 3: Optimal 5-year liability-surplus tracking-error volatility and combined real-asset hedge weight
1. Reconstructed the 205 month-end total-return log indices (204 monthly return periods from 2010-01 through 2026-12) across all four LDI asset sleeves and the UK bulk-annuity liability benchmark by combining clean prices in `pension_liability_and_sleeves_2010_2026.xlsx` with all {pack_stats['n_ndjson_rows']:,} monthly coupon and UK RPI accrual postings in `coupon_and_rpi_reset_log.ndjson` per the Charter total-return identity.
2. Evaluated the hurried short-horizon benchmarks: all ten pairwise spreads test non-stationary (most negative ADF t-statistic {s3['diag']['min_pair_adf']:.2f}), equal-weighted and 1-month MVO surplus spreads test non-stationary ({s3['diag']['adf_ew']:.2f} and +{s3['diag']['adf_1m']:.2f}), all five monthly return series pass Ljung-Box(6) white-noise tests (minimum p = {s3['diag']['min_lb_p']:.3f}), and 1-month 5-fold cross-validation favors random-walk ({s3['diag']['cv1m_rw']:.3f}%) and VAR(1)-in-differences ({s3['diag']['cv1m_var1']:.3f}%) over levels error correction ({s3['diag']['cv1m_vecm']:.3f}%). Projecting these short-run models to 60 months produces heavily nominal allocations and inflated 5-year tracking volatility: 1-month MVO gives {s3['rivals']['mvo_1m'][0]:.3f}%/yr ({s3['rivals']['mvo_1m'][1]:.2f}% real), VAR(1)-in-differences gives {s3['rivals']['var1_diff'][0]:.3f}%/yr ({s3['rivals']['var1_diff'][1]:.2f}% real), DCC-EWMA gives {s3['rivals']['dcc_ewma'][0]:.3f}%/yr ({s3['rivals']['dcc_ewma'][1]:.2f}% real), and overlapping 12-month MVO gives {s3['rivals']['overlap_12m'][0]:.3f}%/yr ({s3['rivals']['overlap_12m'][1]:.2f}% real).
3. Ran closed-form Johansen cointegration tests across all five total-return log indices (algebraic generalized eigendecomposition with no random sampling): the trace statistic strongly rejects r = 0 ({s3['diag']['trace'][0]:.1f} versus 69.8 critical value) and r <= 1 ({s3['diag']['trace'][1]:.1f} versus 47.9) while accepting rank r = 2 ({s3['diag']['trace'][2]:.1f} versus 29.8), and realized 36-month out-of-sample surplus tracking error (2020-2026) confirms VECM at {s3['diag']['oos36_vecm']:.2f}%/yr versus {s3['diag']['oos36_1m']:.2f}%/yr for 1-month MVO and {s3['diag']['oos36_vd']:.2f}%/yr for VAR(1)-in-differences.
4. Fitted the rank-2 Johansen VECM(p=1), propagated its moving-average impulse responses to the 60-month forecast-error covariance matrix, and solved the minimum-tracking-error fully invested allocation, yielding strictly positive interior weights of {100.0*s3['w_gold'][0]:.2f}% UK Long Gilts, {100.0*s3['w_gold'][1]:.2f}% UK IG Credit, {100.0*s3['w_gold'][2]:.2f}% UK Index-Linked Gilts, and {100.0*s3['w_gold'][3]:.2f}% UK Core Infrastructure (identical under unconstrained and long-only rules).
5. Result: Optimal 5-year annualized liability-surplus tracking-error volatility TE_opt_5y = {te_5y:.4f}%/yr (band {b_te_lo:.3f}% to {b_te_hi:.3f}%/yr) and optimal 5-year combined real-asset allocation h_real_5y = {hr_5y:.2f}% (band {b_hr_lo:.2f}% to {b_hr_hi:.2f}%).

### Combine
Entering the three independent calibrations (lambda_g = +{lam_g:.2f} bps/yr, CC_cred = {cc_cred:.4f}% of NAV, and TE_opt_5y = {te_5y:.4f}%/yr) into the Charter non-additive sleeve formulas across the five proposed 2027 sleeves in `sleeve_mandate_schedule_2027.json` produces: Macro-Funding Premia Sleeve at efficiency {eff_g['Macro_Funding_Premia']:.2f} (standalone solvency capital GBP {sc_g['Macro_Funding_Premia']:.2f} million, rank 1, approved), Sterling Corporate Carry Sleeve at efficiency {eff_g['Sterling_Corporate_Carry']:.2f} (GBP {sc_g['Sterling_Corporate_Carry']:.2f} million, rank 2, approved), Real-Asset Liability Overlay at efficiency {eff_g['Real_Asset_Overlay']:.2f} (GBP {sc_g['Real_Asset_Overlay']:.2f} million, rank 3, approved; cumulative capital GBP {aux['cum_sc_gold']:.2f} million with GBP {core.B_CAP - aux['cum_sc_gold']:.2f} million headroom under the GBP 195.0 million cap), Core Gilt-Plus Anchor Sleeve at efficiency {eff_g['Core_Gilt_Plus']:.2f} (GBP {sc_g['Core_Gilt_Plus']:.2f} million, rank 4, capped out because GBP {aux['cum_sc_gold']:.2f} million plus GBP {sc_g['Core_Gilt_Plus']:.2f} million equals GBP {aux['cum_sc_gold'] + sc_g['Core_Gilt_Plus']:.2f} million above GBP 195.0 million), and Tactical Credit-Macro Sleeve at efficiency {eff_g['Tactical_Credit_Overlay']:.2f} (GBP {sc_g['Tactical_Credit_Overlay']:.2f} million, rejected below the 58.0 hurdle). Mapping this approved three-sleeve core slate under Charter Section 2.2 yields the formal verdict Authorize Full Core Expansion. Exact discrete knapsack optimization maximizing total expected net GBP return selects the identical 3-sleeve slate. All four out-of-scope files (PRA Solvency UK Matching Adjustment XML, longevity swaps TSV, direct commercial property JSON, and repo haircuts CSV) remain excluded per Charter Section 1.3. At the primary calibration, every approved core sleeve clears the 58.0 hurdle by at least 14.71 points; across all cross-estimator variant boundaries, the three approved core sleeves stay at least {figures['wrong_routes']['min_core_hurdle_gap']:.2f} points above 58.0, Core Gilt-Plus Anchor stays at least {figures['wrong_routes']['min_gilt_hurdle_gap']:.2f} points above 58.0, Tactical Credit-Macro stays at least {figures['wrong_routes']['min_tactical_below_hurdle']:.2f} points below 58.0, and capital cap slack holds at least GBP {figures['wrong_routes']['worst_cap_slack']:.2f} million.

## Alternative Answers / Paths

Valid routes:
1. Giglio-Xiu three-pass latent-factor pricing at alternative factor ranks K = 7 through K = 12, with a free cross-sectional intercept, with GLS weighting, or with Charter Appendix A.1 equal-category weighting (+{cat_gx_wpca_lam:.2f} bps/yr and SR_g {cat_gx_wpca_sr:.4f} under category-weighted PCA and WLS, or +{cat_gx_wls_lam:.2f} bps/yr and SR_g {cat_gx_wls_sr:.4f} under unweighted PCA and category WLS) gives lambda_g between +{min(s1['variants'][k][0] for k in ['GX_K7','GX_K8','GX_K9','GX_K10','GX_K12','GX_K6_free_int','GX_K6_GLS','GX_K7_GLS']):.1f} and +{max(s1['variants'][k][0] for k in ['GX_K7','GX_K8','GX_K9','GX_K10','GX_K12','GX_K6_free_int','GX_K6_GLS','GX_K7_GLS']):.1f} bps/yr and SR_g between {min(s1['variants'][k][1] for k in ['GX_K7','GX_K8','GX_K9','GX_K10','GX_K12','GX_K6_free_int','GX_K6_GLS','GX_K7_GLS']):.4f} and {max(s1['variants'][k][1] for k in ['GX_K7','GX_K8','GX_K9','GX_K10','GX_K12','GX_K6_free_int','GX_K6_GLS','GX_K7_GLS']):.4f}, issuing Authorize Full Core Expansion and approving the identical 3-sleeve slate.
2. Lettau-Pelger Risk-Premium PCA (gamma = 5, 10, or 20) or Supervised PCA (top 180 or 200 portfolios) gives lambda_g between +{min(s1['variants'][k][0] for k in ['RP_PCA_g5','RP_PCA_g10','RP_PCA_g20','Supervised_PCA_180','Supervised_PCA_200']):.1f} and +{max(s1['variants'][k][0] for k in ['RP_PCA_g5','RP_PCA_g10','RP_PCA_g20','Supervised_PCA_180','Supervised_PCA_200']):.1f} bps/yr and SR_g between {min(s1['variants'][k][1] for k in ['RP_PCA_g5','RP_PCA_g10','RP_PCA_g20','Supervised_PCA_180','Supervised_PCA_200']):.4f} and {max(s1['variants'][k][1] for k in ['RP_PCA_g5','RP_PCA_g10','RP_PCA_g20','Supervised_PCA_180','Supervised_PCA_200']):.4f}, issuing Authorize Full Core Expansion and approving the identical 3-sleeve slate.
3. Symmetric Student-t PML, GED PML, Laplace PML, or Hyperbolic-Secant PML on the daily sterling credit-portfolio innovations yields beta_cred between {min(s2['variants'][k][0] for k in ['Student_t_PML','GED_PML','Laplace_PML','Hyperbolic_Secant_PML']):.4f}% and {max(s2['variants'][k][0] for k in ['Student_t_PML','GED_PML','Laplace_PML','Hyperbolic_Secant_PML']):.4f}% and CC_cred between {min(s2['variants'][k][1] for k in ['Student_t_PML','GED_PML','Laplace_PML','Hyperbolic_Secant_PML']):.4f}% and {max(s2['variants'][k][1] for k in ['Student_t_PML','GED_PML','Laplace_PML','Hyperbolic_Secant_PML']):.4f}% under smoothed PML (or -3.7923% to -3.7347% and 6.9705% to 7.1659% under unsmoothed exact Laplace PML), all inside the golden bands and issuing Authorize Full Core Expansion with the identical 3-sleeve slate.
4. Higher-order cumulant GMM (4th or 3rd-and-4th cumulants), JADE ICA, FastICA (logcosh or Gaussian contrast), or Sentana-Fiorentini Structural Student-t GARCH-MLE yields beta_cred between {min(s2['variants'][k][0] for k in ['Cumulant4_GMM','Cumulant34_GMM','JADE_ICA','FastICA_logcosh','FastICA_gauss','Sentana_Fiorentini_GARCH']):.4f}% and {max(s2['variants'][k][0] for k in ['Cumulant4_GMM','Cumulant34_GMM','JADE_ICA','FastICA_logcosh','FastICA_gauss','Sentana_Fiorentini_GARCH']):.4f}% and CC_cred between {min(s2['variants'][k][1] for k in ['Cumulant4_GMM','Cumulant34_GMM','JADE_ICA','FastICA_logcosh','FastICA_gauss','Sentana_Fiorentini_GARCH']):.4f}% and {max(s2['variants'][k][1] for k in ['Cumulant4_GMM','Cumulant34_GMM','JADE_ICA','FastICA_logcosh','FastICA_gauss','Sentana_Fiorentini_GARCH']):.4f}%, issuing Authorize Full Core Expansion and approving the identical 3-sleeve slate.
5. Johansen VECM at lag orders p = 2 or p = 3, with restricted constant, or with 5% to 10% residual covariance shrinkage gives TE_opt_5y between {min(s3['variants'][k][0] for k in ['Johansen_VECM_p2_r2','Johansen_VECM_p3_r2','Johansen_VECM_p1_RC','Johansen_VECM_p2_RC','Shrink05_VECM_p1','Shrink10_VECM_p1']):.4f}%/yr and {max(s3['variants'][k][0] for k in ['Johansen_VECM_p2_r2','Johansen_VECM_p3_r2','Johansen_VECM_p1_RC','Johansen_VECM_p2_RC','Shrink05_VECM_p1','Shrink10_VECM_p1']):.4f}%/yr and h_real_5y between {min(s3['variants'][k][1] for k in ['Johansen_VECM_p2_r2','Johansen_VECM_p3_r2','Johansen_VECM_p1_RC','Johansen_VECM_p2_RC','Shrink05_VECM_p1','Shrink10_VECM_p1']):.2f}% and {max(s3['variants'][k][1] for k in ['Johansen_VECM_p2_r2','Johansen_VECM_p3_r2','Johansen_VECM_p1_RC','Johansen_VECM_p2_RC','Shrink05_VECM_p1','Shrink10_VECM_p1']):.2f}%, issuing Authorize Full Core Expansion and approving the identical 3-sleeve slate.
6. Stock-Watson DOLS (q = 1 or 2) or Phillips-Hansen FMOLS (bandwidth 4 or 6) paired with error-correction dynamics gives TE_opt_5y between {min(s3['variants'][k][0] for k in ['DOLS_q1_ECM','DOLS_q2_ECM','FMOLS_bw4_ECM','FMOLS_bw6_ECM']):.4f}%/yr and {max(s3['variants'][k][0] for k in ['DOLS_q1_ECM','DOLS_q2_ECM','FMOLS_bw4_ECM','FMOLS_bw6_ECM']):.4f}%/yr and h_real_5y between {min(s3['variants'][k][1] for k in ['DOLS_q1_ECM','DOLS_q2_ECM','FMOLS_bw4_ECM','FMOLS_bw6_ECM']):.2f}% and {max(s3['variants'][k][1] for k in ['DOLS_q1_ECM','DOLS_q2_ECM','FMOLS_bw4_ECM','FMOLS_bw6_ECM']):.2f}%, issuing Authorize Full Core Expansion and approving the identical 3-sleeve slate.

Tempting wrong approaches:
1. Standard cross-validated and reduced-form estimation (CV-tuned Ridge mimicking giving lambda_g = +{s1['rivals']['ridge_cv'][0]:.2f} bps/yr or 4-factor scree-elbow PCA giving {s1['rivals']['gx_k4'][0]:.2f} bps/yr; daily OLS/Cholesky giving beta_cred = {s2['rivals']['ols_chol_ce'][0]:.3f}% and CC_cred = {s2['rivals']['ols_chol_ce'][1]:.2f}% or DCC-GARCH+Cholesky giving {s2['rivals']['dcc_garch_chol'][1]:.2f}%; 1-month MVO giving TE_opt_5y = {s3['rivals']['mvo_1m'][0]:.3f}%/yr and h_real_5y = {s3['rivals']['mvo_1m'][1]:.2f}% or VAR(1)-in-differences giving {s3['rivals']['var1_diff'][0]:.3f}%/yr) crashes all three golden sleeves below 58.0 (efficiencies {figures['wrong_routes']['reflex_eff_macro']:.2f}, {figures['wrong_routes']['reflex_eff_corp']:.2f}, and {figures['wrong_routes']['reflex_eff_real']:.2f}) and wrongly calls Hold at Anchor Sleeve with only 1 sleeve (Core Gilt-Plus Anchor at efficiency {figures['wrong_routes']['reflex_eff_gilt']:.2f}). This approach is ruled out by three direct data checks on the shipped archives: five-factor return residuals leave an {s1['diag']['res_e5_over_mp']:.2f}x Marchenko-Pastur eigenvalue spike (versus {s1['diag']['res_e6_over_mp']:.2f}x at K = 6), OLS/Cholesky and DCC-GARCH shocks retain squared-shock dependence of +{s2['diag']['corr_sq_ols']:.4f} and +{s2['diag']['corr_sq_dcc']:.4f} (versus {s2['diag']['corr_sq_gold']:.4f} for Skew-t PML with +{s2['diag']['dLL_skewt_vs_gauss']:.1f} log-likelihood gain), and Johansen trace rejects r <= 1 ({s3['diag']['trace'][1]:.1f} > 47.9) while 36-month out-of-sample realized tracking error is {s3['diag']['oos36_1m']:.2f}%/yr for 1-month MVO and {s3['diag']['oos36_vd']:.2f}%/yr for VAR(1)-in-differences versus {s3['diag']['oos36_vecm']:.2f}%/yr for VECM.
2. Uncontrolled five-factor Carhart-plus-funding Fama-MacBeth pricing (lambda_g = +{figures['wrong_routes']['fm5_lam_g']:.2f} bps/yr) or unconditional 145-overlapping-60-month empirical MVO (TE_opt_5y = {te_ov60:.4f}%/yr, h_real_5y = {hr_ov60:.2f}%): pairing five-factor Fama-MacBeth with structural credit and liability calibrations inflates Macro-Funding Premia Sleeve to efficiency {figures['wrong_routes']['fm5_macro_eff']:.2f} and pushes Tactical Credit-Macro Sleeve above 58.0 to efficiency {figures['wrong_routes']['fm5_tactical_eff']:.2f} (cumulative capital GBP {figures['wrong_routes']['fm5_cum_sc_gbp_m']:.2f} million <= GBP 195.0 million), wrongly calling Authorize Tactical Overhaul; pairing overlapping 60-month sample variance with structural factor and credit calibrations drops Real-Asset Liability Overlay to efficiency {eff_ov60['Real_Asset_Overlay']:.2f} below Core Gilt-Plus Anchor ({eff_ov60['Core_Gilt_Plus']:.2f}), capping out Real-Asset Liability Overlay (cumulative capital GBP {cum_ov60:.2f} million) and wrongly calling Modify Expansion Slate. Five-factor Fama-MacBeth is ruled out by the {s1['diag']['res_e5_over_mp']:.2f}x Marchenko-Pastur residual eigenvalue spike (versus {s1['diag']['res_e6_over_mp']:.2f}x at K = 6); overlapping 60-month empirical MVO is explicitly ruled out by Charter Section 5.2, which states: "TE_opt_5y is the volatility of the 2027-2031 surplus outcome as assessed from the balance-sheet position at 31 December 2026, not the historical spread of past 5-year windows." In addition, time-t cointegrating errors explain {r2_ltv_ov60:.2f}% of the 145 overlapping 60-month surplus variance (double-counting predictable mean reversion), the 204-month sample holds only {core.T3 / 60.0:.1f} non-overlapping 5-year blocks (rank-2 singular non-overlapping covariance), and chronological 60-month out-of-sample tracking error triples to {oos60_ov60:.2f}%/yr versus {oos60_vecm:.2f}%/yr for VECM.
"""
    assert "\u2014" not in sub_text and "\u2013" not in sub_text, "em/en dash in submission.md"
    for banned in ("robust", "leverage", "seamless"):
        assert not re.search(rf"\b{banned}\w*\b", sub_text, re.I), f"Banned word {banned!r} in submission.md"
    with open(os.path.join(out_dir, "submission.md"), "w", encoding="utf-8") as fh:
        fh.write(sub_text)


def _read_pack_stats(tdir):
    """Read pack_stats directly from existing target/ files for --blocks-only rebuilds."""
    with open(os.path.join(tdir, "uk_portfolio_monthly_returns_2008_2026.csv"), encoding="utf-8") as fh:
        n_rows_csv1 = sum(1 for _ in fh) - 1
    conn = sqlite3.connect(os.path.join(tdir, "portfolio_universe_registry.sqlite"))
    n_dec = conn.execute("SELECT COUNT(*) FROM portfolios WHERE return_unit_basis = 'DEC'").fetchone()[0]
    n_eur = conn.execute("SELECT COUNT(*) FROM portfolios WHERE reporting_currency = 'EUR'").fetchone()[0]
    n_usd = conn.execute("SELECT COUNT(*) FROM portfolios WHERE reporting_currency = 'USD'").fetchone()[0]
    conn.close()
    with open(os.path.join(tdir, "daily_sterling_credit_and_sleeves_2017_2026.csv"), encoding="utf-8") as fh:
        n_rows_csv2 = sum(1 for _ in fh) - 1
    n_open = n_hol = n_pre_open = 0
    with open(os.path.join(tdir, "london_trading_calendar_and_feed_cutover.tsv"), encoding="utf-8") as fh:
        rdr = csv.DictReader(fh, delimiter="\t")
        for row in rdr:
            if row["london_market_status"] == "OPEN":
                n_open += 1
                if row["spread_feed_id"] == "IBOX_GBP_V1":
                    n_pre_open += 1
            else:
                n_hol += 1
    with open(os.path.join(tdir, "coupon_and_rpi_reset_log.ndjson"), encoding="utf-8") as fh:
        n_ndjson = sum(1 for line in fh if line.strip())
    return {
        "n_rows_csv1": n_rows_csv1,
        "n_dec_portfolios": n_dec,
        "n_eur_portfolios": n_eur,
        "n_usd_portfolios": n_usd,
        "n_open_days": n_open,
        "n_holidays": n_hol,
        "n_rows_csv2": n_rows_csv2,
        "n_pre_cutover_open": n_pre_open,
        "n_ndjson_rows": n_ndjson,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TASK_DIR, help="Output task directory (default: task1/)")
    ap.add_argument("--blocks-only", action="store_true", help="Rebuild figures.json, effort.json, metadata.json, and submission.md only without touching target/ or golden/ ZIPs")
    args = ap.parse_args()
    out_dir = os.path.abspath(args.out)

    spec, aux = core.build_spec()
    tdir = os.path.join(out_dir, "target")
    gdir = os.path.join(out_dir, "golden")

    if args.blocks_only:
        pack_stats = _read_pack_stats(tdir)
        write_figures_and_effort(out_dir, spec, aux, pack_stats)
        print(f"REBUILT blocks only for task1 Arch 3 in {out_dir} (target.zip & golden ZIP untouched)")
        return

    if os.path.exists(tdir):
        shutil.rmtree(tdir)
    if os.path.exists(gdir):
        shutil.rmtree(gdir)
    os.makedirs(tdir, exist_ok=True)
    os.makedirs(gdir, exist_ok=True)

    d1, d2, d3 = aux["d1"], aux["d2"], aux["d3"]

    st1 = write_step1_files(tdir, d1)
    st2 = write_step2_files(tdir, d2)
    st3 = write_step3_files(tdir, d3)
    write_mandate_json_and_distractors(tdir)
    write_charter_pdf(tdir)
    pack_stats = {**st1, **st2, **st3}

    # Set distinct per-file mtimes on target/ and zip to target.zip
    pack_fb = {k: (v[1] if isinstance(v, tuple) else v) for k, v in PACK_TIMESTAMPS.items()}
    postprocess.own_mtimes(tdir, pack_fb)
    postprocess.zip_folder(tdir, os.path.join(out_dir, "target.zip"), prefix="", zone="Europe/London")

    # Build golden deliverables
    csv_rows = build_golden_csv(gdir, aux)
    build_golden_xlsx(gdir, aux, csv_rows, pack_stats)
    build_golden_pptx(gdir, aux)

    gold_fb = {k: (v[1] if isinstance(v, tuple) else v) for k, v in GOLDEN_TIMESTAMPS.items()}
    postprocess.own_mtimes(gdir, gold_fb)
    postprocess.zip_folder(gdir, os.path.join(out_dir, GOLDEN_ZIP_NAME), prefix="", zone="Europe/London")

    # Write figures.json, effort.json, metadata.json, submission.md
    write_figures_and_effort(out_dir, spec, aux, pack_stats)

    print(f"BUILT task1 Arch 3 cleanly into {out_dir}")
    print(f"  target/ files: {len(os.listdir(tdir))} | golden/ files: {len(os.listdir(gdir))}")
    print(f"  Approved count: {len(aux['slate_gold'])} | Slate: {list(aux['slate_gold'])} | Cum SC: GBP {aux['cum_sc_gold']:.2f}m")


if __name__ == "__main__":
    main()
