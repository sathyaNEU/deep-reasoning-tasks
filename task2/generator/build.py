#!/usr/bin/env python3
"""Stage-3 pack, golden deliverables, figures, effort, and submission generator for task2 (Arch 2).

World: Skjoldafjord Marine Observatory (Vestland Fjord Environmental Directorate, Western Norway).
Imports generator/core.py directly so every golden figure, rival figure, variant family, and physical
process reproduces identically from the shipped input pack under target/.

Usage:
    python3 task2/generator/build.py                 # full build into task2/ (target/, golden/, zips, json, submission.md)
    python3 task2/generator/build.py --out <dir>     # cut only the 12 input pack files into <dir> (for byte-identical rebuilds)
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
import os
import shutil
import sqlite3
import sys
import tempfile
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors as rl_colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "writers"))

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Vestland Fjord Environmental Directorate"
OBS_NAME = "Skjoldafjord Marine Observatory"
AS_OF_DATE = "2027-01-22"
O2_SAT_REF = 310.0           # umol/kg statutory deep-basin saturation reference
O2_ML_TO_UMOL = 44.6596      # umol O2 per mL O2 (STP)
O2_MG_TO_UMOL = 31.2512      # umol O2 per mg O2
EPOCH_2023 = dt.datetime(2023, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
OSLO_TZ = ZoneInfo("Europe/Oslo")
ZONES = ("Inner Trough", "Central Sump", "Outer Slope")
ZONE_WEIGHTS = {"Inner Trough": 0.35, "Central Sump": 0.40, "Outer Slope": 0.25}
ZONE_AREAS_KM2 = {"Inner Trough": 14.70, "Central Sump": 16.80, "Outer Slope": 10.50}
ZONE_DEPTHS_M = {"Inner Trough": 186.0, "Central Sump": 190.0, "Outer Slope": 168.0}
ZONE_CODES = {"Inner Trough": "IT", "Central Sump": "CS", "Outer Slope": "OS"}
QUARTER_MID_DATES = {
    "2027-Q2": "2027-05-15",
    "2027-Q3": "2027-08-15",
    "2027-Q4": "2027-11-15",
    "2028-Q1": "2028-02-15",
}


def eos80_rho_kg_l(S, T):
    """Exact 1-atm UNESCO EOS-80 seawater density (Millero & Poisson 1981) in kg/L."""
    T = np.asarray(T, dtype=float)
    S = np.asarray(S, dtype=float)
    rho_w = (
        999.842594
        + 6.793952e-2 * T
        - 9.095290e-3 * T ** 2
        + 1.001685e-4 * T ** 3
        - 1.120083e-6 * T ** 4
        + 6.536332e-9 * T ** 5
    )
    A = 8.24493e-1 - 4.0899e-3 * T + 7.6438e-5 * T ** 2 - 8.2467e-7 * T ** 3 + 5.3875e-9 * T ** 4
    B = -5.72466e-3 + 1.0227e-4 * T - 1.6546e-6 * T ** 2
    C = 4.8314e-4
    rho = rho_w + A * S + B * (S ** 1.5) + C * (S ** 2)
    return rho / 1000.0


def _iso_utc(t_days):
    sec = int(round(float(t_days) * 86400.0))
    return (EPOCH_2023 + dt.timedelta(seconds=sec)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _oslo_local(t_days):
    sec = int(round(float(t_days) * 86400.0))
    u = EPOCH_2023 + dt.timedelta(seconds=sec)
    loc = u.astimezone(OSLO_TZ)
    return loc.strftime("%Y-%m-%d %H:%M:%S"), loc.tzname()


def generate_raw_core_arrays():
    """Reproduce the exact Step 1, Step 2, and Step 3 simulation arrays of core.py (seeds 202711, 202722, 202733)."""
    # ---------------- STEP 1 ----------------
    rng1 = np.random.default_rng(202711)
    mu0_true, beta_true = 115.0, 2.80
    c_ann_true, s_ann_true = -14.0, 15.0
    c_semi_true, s_semi_true = 4.2, -5.0
    t_last_syn = 5.0 + 15.0 * 96.0 + 10.0 / 24.0
    t_q2_syn = 120.0 + 10.0 / 24.0
    phi_m2_true = (2.0 * np.pi * core.F_M2 * t_last_syn - 0.55) % (2.0 * np.pi)
    phi_o1_true = (2.0 * np.pi * core.F_O1 * t_last_syn - 0.48) % (2.0 * np.pi)
    phi_s2_true = (2.0 * np.pi * core.F_S2 * (10.0 / 24.0)) % (2.0 * np.pi)
    phi_k1_true = (2.0 * np.pi * core.F_K1 * t_q2_syn) % (2.0 * np.pi)
    phi_n2_true = 1.45
    A_m2, A_s2, A_k1, A_o1, A_n2 = 35.0, 25.0, 46.0, 5.0, 0.4
    H_m2, H_s2, H_o1, H_k1 = 72.0, 20.0, 15.0, 16.0
    phi_m2_surf = phi_m2_true - 0.50 * np.pi
    phi_s2_surf = phi_s2_true - 0.50 * np.pi
    phi_o1_surf = phi_o1_true - 0.50 * np.pi
    phi_k1_surf = phi_k1_true - 0.50 * np.pi

    def eval_sec(t_yr):
        return (
            mu0_true + beta_true * t_yr
            + c_ann_true * np.cos(2.0 * np.pi * t_yr) + s_ann_true * np.sin(2.0 * np.pi * t_yr)
            + c_semi_true * np.cos(4.0 * np.pi * t_yr) + s_semi_true * np.sin(4.0 * np.pi * t_yr)
        )

    def eval_itide(t_d):
        return (
            A_m2 * np.cos(2.0 * np.pi * core.F_M2 * t_d - phi_m2_true)
            + A_s2 * np.cos(2.0 * np.pi * core.F_S2 * t_d - phi_s2_true)
            + A_k1 * np.cos(2.0 * np.pi * core.F_K1 * t_d - phi_k1_true)
            + A_o1 * np.cos(2.0 * np.pi * core.F_O1 * t_d - phi_o1_true)
            + A_n2 * np.cos(2.0 * np.pi * core.F_N2 * t_d - phi_n2_true)
        )

    def eval_stide(t_d):
        return (
            H_m2 * np.cos(2.0 * np.pi * core.F_M2 * t_d - phi_m2_surf)
            + H_s2 * np.cos(2.0 * np.pi * core.F_S2 * t_d - phi_s2_surf)
            + H_o1 * np.cos(2.0 * np.pi * core.F_O1 * t_d - phi_o1_surf)
            + H_k1 * np.cos(2.0 * np.pi * core.F_K1 * t_d - phi_k1_surf)
        )

    camp_days = np.arange(5.0, 1455.0, 15.0)
    n_st = 8
    t_syn_list, st_syn_list, camp_idx_list = [], [], []
    for ci, d in enumerate(camp_days):
        for s_idx in range(n_st):
            jitter_hr = rng1.normal(0.0, 0.10)
            t_syn_list.append(d + (10.0 + (s_idx - 3.5) * 0.05 + jitter_hr) / 24.0)
            st_syn_list.append(s_idx)
            camp_idx_list.append(ci)
    t_syn = np.array(t_syn_list)
    st_syn = np.array(st_syn_list)
    camp_idx = np.array(camp_idx_list)
    st_eff = np.array([-2.1, -1.3, -0.6, -0.1, 0.3, 0.8, 1.3, 1.7])
    y_syn = eval_sec(t_syn / core.YR_DAYS) + eval_itide(t_syn) + st_eff[st_syn] + rng1.normal(0.0, 4.2, len(t_syn))
    _ = eval_stide(t_syn) + rng1.normal(0.0, 4.5, len(t_syn))
    t_ferry = np.sort(rng1.uniform(10.0, 1455.0, 420))
    y_ferry = eval_sec(t_ferry / core.YR_DAYS) - 34.0 + eval_itide(t_ferry) + rng1.normal(0.0, 4.5, len(t_ferry))
    _ = eval_stide(t_ferry) + rng1.normal(0.0, 4.5, len(t_ferry))

    raw1 = {
        "camp_days": camp_days,
        "camp_idx": camp_idx,
        "t_syn": t_syn,
        "st_syn": st_syn,
        "y_syn": y_syn,
        "t_ferry": t_ferry,
        "y_ferry": y_ferry,
        "eval_stide": eval_stide,
    }

    # ---------------- STEP 2 ----------------
    rng2 = np.random.default_rng(202722)
    n_weeks = 208
    t_wk = np.arange(n_weeks) / 52.0
    wk_in_yr = np.arange(n_weeks) % 52
    q_idx = np.where(wk_in_yr < 13, 3, np.where(wk_in_yr < 26, 0, np.where(wk_in_yr < 39, 1, 2)))
    Kz_true = 8200.0
    qin_true = np.array([1.15, 0.85, 1.35, 2.20])
    Rbio_true = np.array([62.0, 210.0, 178.0, 48.0])
    ang = 2.0 * np.pi * t_wk
    D_S = -1.85e-4 - 0.55e-4 * np.sin(ang - 0.4) + rng2.normal(0.0, 0.22e-4, n_weeks)
    Del_S = 0.72 + 0.24 * np.cos(ang - 0.9) + rng2.normal(0.0, 0.14, n_weeks)
    dS_dt = Kz_true * D_S + qin_true[q_idx] * Del_S + rng2.normal(0.0, 0.042, n_weeks)
    D_T = 2.10e-4 * np.sin(ang - 1.1) + 0.60e-4 + rng2.normal(0.0, 0.35e-4, n_weeks)
    Del_T = 0.55 - 0.35 * np.cos(ang - 0.3) + rng2.normal(0.0, 0.16, n_weeks)
    dT_dt = Kz_true * D_T + qin_true[q_idx] * Del_T + rng2.normal(0.0, 0.052, n_weeks)
    idx_ta = np.linspace(2, n_weeks - 3, 64).astype(int)
    D_TA = -3.4e-3 - 1.2e-3 * np.cos(ang[idx_ta]) + rng2.normal(0.0, 0.4e-3, len(idx_ta))
    Del_TA = 18.5 + 5.0 * np.sin(ang[idx_ta] + 0.5) + rng2.normal(0.0, 2.5, len(idx_ta))
    dTA_dt = Kz_true * D_TA + qin_true[q_idx[idx_ta]] * Del_TA + rng2.normal(0.0, 1.35, len(idx_ta))
    eta_bio = rng2.normal(0.0, 9.5, n_weeks)
    spike_wks = np.array([8, 57, 109, 161, 44, 96, 148, 200])
    for s_i in range(4):
        m_s = (q_idx == s_i) & (~np.isin(np.arange(n_weeks), spike_wks))
        eta_bio[m_s] -= np.mean(eta_bio[m_s])
    D_O2 = np.array([2.4e-3, 1.05e-2, 7.6e-3, 1.6e-3])[q_idx] + 5.8e-5 * eta_bio + rng2.normal(0.0, 0.25e-3, n_weeks)
    Del_O2 = np.array([12.0, 38.0, 28.0, 8.5])[q_idx] + 0.30 * eta_bio + rng2.normal(0.0, 1.4, n_weeks)
    flush_spike = np.zeros(n_weeks)
    flush_spike[spike_wks] = rng2.uniform(55.0, 95.0, len(spike_wks))
    dq_flush = flush_spike / np.maximum(Del_O2, 5.0)
    dS_dt_obs = dS_dt + dq_flush * Del_S
    dT_dt_obs = dT_dt + dq_flush * Del_T
    dO2_dt_obs = (
        Kz_true * D_O2
        + (qin_true[q_idx] + dq_flush) * Del_O2
        - (Rbio_true[q_idx] + eta_bio)
        + rng2.normal(0.0, 2.2, n_weeks)
    )

    # On the 8 excluded episodic sill-overflow flushing weeks ONLY, inject realistic winter dense coastal
    # inflow recharge so the continuous 208-week moored time series stays physically bounded across 4 years
    # while every single one of the 200 stagnant weeks remains byte-for-byte identical to core.py!
    dt_wk = 7.0 / core.YR_DAYS
    dO2_cont = dO2_dt_obs.copy()
    dS_cont = dS_dt_obs.copy()
    dT_cont = dT_dt_obs.copy()
    for yr in range(4):
        w0, w1 = yr * 52, (yr + 1) * 52
        yr_spikes = [int(w) for w in spike_wks if w0 <= w < w1]
        st_m = np.ones(52, dtype=bool)
        for sw in yr_spikes:
            st_m[sw - w0] = False
        net_o2 = float(np.sum(dO2_dt_obs[w0:w1][st_m]) * dt_wk)
        net_s = float(np.sum(dS_dt_obs[w0:w1][st_m]) * dt_wk)
        net_t = float(np.sum(dT_dt_obs[w0:w1][st_m]) * dt_wk)
        for j, sw in enumerate(yr_spikes):
            share = 0.58 if j == 0 else (0.37 if yr == 3 else 0.42)
            dO2_cont[sw] = (-net_o2 * share) / dt_wk
            dS_cont[sw] = (-net_s * share) / dt_wk
            dT_cont[sw] = (-net_t * share) / dt_wk

    raw2 = {
        "n_weeks": n_weeks,
        "q_idx": q_idx,
        "spike_wks": spike_wks,
        "D_S": D_S, "Del_S": Del_S, "dS_cont": dS_cont,
        "D_T": D_T, "Del_T": Del_T, "dT_cont": dT_cont,
        "D_O2": D_O2, "Del_O2": Del_O2, "dO2_cont": dO2_cont,
        "idx_ta": idx_ta, "D_TA": D_TA, "Del_TA": Del_TA, "dTA_dt": dTA_dt,
    }

    # ---------------- STEP 3 ----------------
    rng3 = np.random.default_rng(202733)
    z_centers = np.arange(0.25, 25.0, 0.5)
    years_grid = np.arange(1951, 2027, 1)
    zone_params = {
        "Inner Trough": {"w": 0.46, "Lb": 6.2, "Db": 3.4, "rho_d": 0.48, "j0": 1.35, "t_on": 2016.0, "slope": 0.34, "f210": 145.0, "q86": 960.0, "ra226": 24.2, "porosity": 0.81},
        "Central Sump": {"w": 0.40, "Lb": 5.8, "Db": 2.9, "rho_d": 0.52, "j0": 1.15, "t_on": 2016.0, "slope": 0.28, "f210": 130.0, "q86": 860.0, "ra226": 22.8, "porosity": 0.79},
        "Outer Slope":  {"w": 0.35, "Lb": 5.2, "Db": 2.4, "rho_d": 0.58, "j0": 0.90, "t_on": 2016.0, "slope": 0.22, "f210": 115.0, "q86": 760.0, "ra226": 25.6, "porosity": 0.77},
    }
    raw3 = {"z_centers": z_centers, "zones": {}}
    for z in ZONES:
        zp = zone_params[z]
        rho_eff = 10.0 * zp["rho_d"]
        _, _, g210 = core._forward_sediment_matrix(z_centers, years_grid, zp["w"], zp["Lb"], zp["Db"], 1.0, core.LAMBDA_PB210, taper="step")
        pb_true = zp["f210"] * g210
        pb_obs = np.maximum(pb_true * np.exp(rng3.normal(0.0, 0.025, len(z_centers))) + rng3.normal(0.0, 0.25, len(z_centers)), 0.5)
        G137, _, _ = core._forward_sediment_matrix(z_centers, years_grid, zp["w"], zp["Lb"], zp["Db"], 1.0, core.LAMBDA_CS137, taper="step")
        j137 = np.zeros(len(years_grid))
        j137[years_grid == 1963] = 0.25 * zp["q86"]
        j137[years_grid == 1986] = zp["q86"]
        cs_true = G137 @ j137
        cs_obs = np.maximum(cs_true + rng3.normal(0.0, 1.3, len(z_centers)), 0.0)
        Gp, p_pre, _ = core._forward_sediment_matrix(z_centers, years_grid, zp["w"], zp["Lb"], zp["Db"], rho_eff, 0.0, taper="step")
        dt_r = years_grid.astype(float) - 0.5 - zp["t_on"]
        j_hist = zp["j0"] + zp["slope"] * 1.2 * np.log1p(np.exp(dt_r / 1.2))
        cp_true = Gp @ j_hist + p_pre * zp["j0"]
        cp_reps = np.array([cp_true * np.exp(rng3.normal(0.0, 0.025, len(z_centers))) for _ in range(5)])
        raw3["zones"][z] = {
            "rho_d": zp["rho_d"],
            "porosity": zp["porosity"],
            "ra226": zp["ra226"],
            "pb_obs": pb_obs,
            "cs_obs": cs_obs,
            "cp_reps": cp_reps,
        }

    return raw1, raw2, raw3


# ---------------------------------------------------------------------------
# Input Pack Writers (12 usable files across 4 categories, zero R16 oracles)
# ---------------------------------------------------------------------------
def write_protocol_pdf(out_dir):
    """Write the 2-page governing statutory protocol PDF (pure WHAT, zero HOW) via officepdf.py."""
    path = os.path.join(out_dir, "skjoldafjord_hypoxia_compliance_protocol_2027.pdf")
    title_st = ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=14, spaceBefore=0, spaceAfter=6,
                              textColor=rl_colors.HexColor("#10375C"))
    sub_st = ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.2, spaceBefore=0, spaceAfter=10,
                            textColor=rl_colors.HexColor("#44546A"))
    h_st = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=10.5, spaceBefore=9, spaceAfter=3,
                          textColor=rl_colors.HexColor("#10375C"))
    b_st = ParagraphStyle("B", fontName="Helvetica", fontSize=9.2, spaceBefore=0, spaceAfter=4.5, leading=12.5)
    c_st = ParagraphStyle("C", fontName="Helvetica", fontSize=8.5, spaceBefore=0, spaceAfter=2)
    ch_st = ParagraphStyle("CH", fontName="Helvetica-Bold", fontSize=8.5, spaceBefore=0, spaceAfter=2,
                           textColor=rl_colors.HexColor("#10375C"))

    story = [
        Paragraph("VESTLAND FJORD ENVIRONMENTAL DIRECTORATE", sub_st),
        Paragraph("Skjoldafjord Deep-Basin Hypoxia Compliance Protocol (2027-2028 Cycle)", title_st),
        Paragraph(
            "<b>Directive Ref:</b> VFED-CH-2027-04   |   <b>Effective:</b> 12 January 2027   |   "
            "<b>Issuing Officer:</b> Harald Kristoffersen, Director of Coastal Hydrography Operations",
            b_st,
        ),
        Paragraph("1. Scope, Basin Geometry, and Observation Cutoff", h_st),
        Paragraph(
            "This directive governs the scheduling of Mandatory Tier-2 Deep-Basin Oxygenation for "
            "Skjoldafjord Marine Observatory across the four-quarter planning cycle running from "
            "2027-Q2 through 2028-Q1. Skjoldafjord is a silled western Norwegian fjord with an outer sill "
            "at 65 m and a deep basin reaching 190 m. All compliance assessments are anchored on historical "
            "monitoring archives closed on 31 December 2026.",
            b_st,
        ),
        Paragraph("2. Compliance Stratum, Measurement Units, and Clock Alignment", h_st),
        Paragraph(
            "All statutory deep-basin dissolved-oxygen compliance metrics apply strictly to the "
            "<b>85 to 160 m deep compliance stratum</b> (vertical arithmetic mean across sampled depths within "
            "85 to 160 m inclusive). Dissolved oxygen must be expressed in micromoles per kilogram of seawater "
            "(umol/kg). Sensor records reported in mL/L (STP) are converted using 44.6596 umol/mL divided by "
            "UNESCO EOS-80 seawater potential density (kg/L); sensor records reported in mg/L are converted "
            "using 31.2512 umol/mg divided by EOS-80 potential density (kg/L). Moored optical sensors must be "
            "adjusted using the zero-drift calibration tables logged in the observatory station registry.",
            b_st,
        ),
        Paragraph(
            "Deep-basin oxygen deficit D (umol/kg) is defined relative to the statutory deep-basin oxygen "
            "saturation reference O2_sat_ref = 310.0 umol/kg as D = 310.0 - O2. All timestamps across vessel "
            "transects, underway towed profiles, shore gauges, and subsurface moorings must be aligned to "
            "Coordinated Universal Time (UTC) using the Norwegian CET (UTC+1) and CEST (UTC+2) schedule in "
            "observatory metadata. Where underway profiling systems operate outside the 85 to 160 m compliance "
            "stratum, baseline compliance deficits must still be evaluated at the 85 to 160 m deep compliance "
            "stratum level.",
            b_st,
        ),
        Paragraph("3. Hypoxic-Stress Exceedance Ratio and Mandatory Activation Rule", h_st),
        Paragraph(
            "For each planning quarter q in 2027-Q2 through 2028-Q1, evaluated at exact calendar quarter "
            "midpoints (2027-05-15, 2027-08-15, 2027-11-15, and 2028-02-15), the Hypoxic-Stress Exceedance "
            "Ratio is defined from unrounded physical diagnostics as:",
            b_st,
        ),
        Paragraph(
            "<b>Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / 2.50)^0.65) / 190.0</b>",
            b_st,
        ),
        Paragraph(
            "where D_base_q is the deep-basin baseline oxygen deficit (umol/kg), R_bio_q is the quarterly "
            "in-situ deep-basin biological oxygen consumption rate (umol/kg/yr), J_P(t_q) is the area-weighted "
            "basin benthic phosphorus deposition flux (g P/m^2/yr) at the quarter midpoint, O_crit = 190.0 "
            "umol/kg is the statutory hypoxia deficit ceiling, J_ref = 2.50 g P/m^2/yr is the reference benthic "
            "flux, and gamma = 0.65 is the statutory benthic-respiration scaling exponent.",
            b_st,
        ),
    ]

    t_rows = [
        [Paragraph("Planning Quarter", ch_st), Paragraph("Evaluation Midpoint (UTC)", ch_st),
         Paragraph("Hydraulic Residence Factor tau_res (yr)", ch_st), Paragraph("Exceedance Line", ch_st)],
        [Paragraph("2027-Q2", c_st), Paragraph("2027-05-15", c_st), Paragraph("0.20", c_st), Paragraph("Psi_q > 1.00", c_st)],
        [Paragraph("2027-Q3", c_st), Paragraph("2027-08-15", c_st), Paragraph("0.45", c_st), Paragraph("Psi_q > 1.00", c_st)],
        [Paragraph("2027-Q4", c_st), Paragraph("2027-11-15", c_st), Paragraph("0.38", c_st), Paragraph("Psi_q > 1.00", c_st)],
        [Paragraph("2028-Q1", c_st), Paragraph("2028-02-15", c_st), Paragraph("0.16", c_st), Paragraph("Psi_q > 1.00", c_st)],
    ]
    story.append(KeepTogether([Table(t_rows, colWidths=[105, 130, 165, 95])]))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        "<b>Activation Trigger:</b> A quarter breaches when Psi_q strictly exceeds 1.00. Mandatory Tier-2 "
        "Deep-Basin Oxygenation activates at the opening quarter of any run of two or more consecutive "
        "breaching quarters and continues through the final consecutive breaching quarter of that run. "
        "An isolated single-quarter exceedance does not trigger Mandatory Tier-2 barge activation.",
        b_st,
    ))
    story.append(Paragraph("4. Physical Validity Standards for Water-Column Diagnostics", h_st))
    story.append(Paragraph(
        "<b>Baseline Oxygen Deficit (D_base_q):</b> Baseline deficit estimates represent the underlying "
        "non-tidal deep-basin state at each evaluation midpoint. Accepted baseline estimates must leave "
        "no systematic residual tidal variation across the observatory water-column records.",
        b_st,
    ))
    story.append(Paragraph(
        "<b>Biological Oxygen Consumption (R_bio_q):</b> Quarterly biological consumption represents true "
        "in-situ biochemical oxygen uptake in the deep basin during stagnant non-flushing periods, "
        "excluding the episodic deep-water sill-overflow renewal weeks logged by the observatory. "
        "Weekly hydrographic intervals are assigned to calendar quarters by their mid-week UTC date "
        "(Q1 Jan to Mar, Q2 Apr to Jun, Q3 Jul to Sep, Q4 Oct to Dec). Accepted consumption estimates must "
        "separate physical water-column exchange from biochemical uptake using transport behavior that "
        "closes mass conservation on independent chemically conservative seawater tracers.",
        b_st,
    ))
    story.append(Paragraph("5. Benthic Phosphorus Loading and Seabed Zone Weights", h_st))
    story.append(Paragraph(
        "Basin benthic phosphorus deposition flux J_P(t_q) is the bathymetric area-weighted average across "
        "the three mapped seabed depositional zones: <b>Inner Trough (0.35)</b>, <b>Central Sump (0.40)</b>, "
        "and <b>Outer Slope (0.25)</b>. Contemporary surface loading trajectories must represent actual "
        "deposition rates at the sediment-water interface (g P/m^2/yr) reconstructed from a zone-specific "
        "seabed chronology consistent with historical nuclear fallout tracer depth profiles in the "
        "radiometric archive.",
        b_st,
    ))
    story.append(Paragraph("6. Required Statutory Filing Package", h_st))
    story.append(Paragraph(
        "The compliance filing consists of three reconciled artifacts carrying one consistent set of "
        "diagnostic figures: (1) an operational CSV dispatch schedule covering 2027-Q2 through 2028-Q1 "
        "for oxygenation barge mobilization, (2) an Excel diagnostic workbook presenting the activation "
        "call, quarterly water-column diagnostics, seabed zone fluxes, and compliance trajectory, and "
        "(3) a concise briefing slide deck opening with the Mandatory Tier-2 activation call.",
        b_st,
    ))

    created = dt.datetime(2027, 1, 12, 9, 15, 0, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2027, 1, 12, 14, 40, 0, tzinfo=dt.timezone.utc)
    officepdf.build(
        path,
        story,
        title="Skjoldafjord Deep-Basin Hypoxia Compliance Protocol 2027-2028",
        author="Harald Kristoffersen",
        subject="Vestland Fjord Environmental Directorate Statutory Compliance Standard",
        footer="VFED-CH-2027-04  |  Skjoldafjord Marine Observatory",
        created=created,
        modified=modified,
        producer="LibreOffice 26.8",
        header="Vestland Fjord Environmental Directorate  |  Coastal Hydrography Division",
        page_of=True,
    )
    return path


def write_synoptic_ctd_csv(out_dir, raw1):
    """Write synoptic_ctd_transects_2023_2026.csv (~24,832 rows, mixed EOS-80 O2 units & CET/CEST timestamps)."""
    path = os.path.join(out_dir, "synoptic_ctd_transects_2023_2026.csv")
    rng = np.random.default_rng(202741)
    depths = np.arange(5.0, 165.0, 5.0)  # 32 depth bins; 16 bins in [85, 160]
    deep_mask = depths >= 85.0
    n_deep = int(np.sum(deep_mask))      # 16
    deep_depths = depths[deep_mask]
    mean_deep_z = float(np.mean(deep_depths))  # 122.5 m

    station_meta = [
        ("ST01", "umol/kg", "SBE-43"),
        ("ST02", "umol/kg", "SBE-43"),
        ("ST03", "umol/kg", "SBE-43"),
        ("ST04", "umol/kg", "SBE-43"),
        ("ST05", "mL/L", "Winkler-CTD"),
        ("ST06", "mL/L", "Winkler-CTD"),
        ("ST07", "mg/L", "Optode-4330"),
        ("ST08", "mg/L", "Optode-4330"),
    ]

    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "campaign_id", "station_id", "timestamp_local", "local_tz",
            "depth_m", "salinity_psu", "temperature_c", "oxygen_value", "oxygen_unit", "sensor_channel",
        ])
        for i in range(len(raw1["t_syn"])):
            ci = int(raw1["camp_idx"][i])
            si = int(raw1["st_syn"][i])
            st_code, unit, chan = station_meta[si]
            ts_loc, tz_name = _oslo_local(raw1["t_syn"][i])
            t_yr = raw1["t_syn"][i] / core.YR_DAYS
            camp_id = f"SKJ-CTD-{ci + 1:03d}"

            # Zero-sum realistic depth jitter inside 85..160 m so vertical mean == raw1["y_syn"][i] EXACTLY
            eps = rng.normal(0.0, 1.8, n_deep)
            eps -= np.mean(eps)
            d_deep = raw1["y_syn"][i] + 0.14 * (deep_depths - mean_deep_z) + eps

            # Surface & pycnocline bins (5..80 m) realistic fjord profile
            s_surf = 29.2 + 0.8 * np.cos(2.0 * np.pi * t_yr)
            t_surf = 10.5 - 4.2 * np.cos(2.0 * np.pi * (t_yr - 0.12))

            d_surf = float(max(6.0, 14.0 + 4.0 * np.sin(2.0 * np.pi * t_yr) + rng.normal(0.0, 1.5)))
            d_85 = float(d_deep[0])
            deep_j = 0
            for z in depths:
                frac = 1.0 / (1.0 + math.exp(-(z - 42.0) / 11.0))
                sal = s_surf * (1.0 - frac) + (34.45 + 0.005 * (z - 122.5)) * frac + rng.normal(0.0, 0.03)
                temp = t_surf * (1.0 - frac) + (7.45 - 0.004 * (z - 122.5)) * frac + rng.normal(0.0, 0.04)
                rho = float(eos80_rho_kg_l(sal, temp))
                if z >= 85.0:
                    d_val = float(d_deep[deep_j])
                    deep_j += 1
                else:
                    # Smooth continuous transition from 5 m surface into 85 m deep-stratum top (zero step cliff at 80->85 m)
                    u_z = (z - 5.0) / 80.0
                    blend = u_z ** 1.35
                    d_val = float(max(4.0, d_surf + (d_85 - d_surf) * blend + rng.normal(0.0, 2.1)))
                o2_umol = O2_SAT_REF - d_val
                if unit == "umol/kg":
                    o2_out = o2_umol
                elif unit == "mL/L":
                    o2_out = o2_umol * rho / O2_ML_TO_UMOL
                else:
                    o2_out = o2_umol * rho / O2_MG_TO_UMOL
                w.writerow([
                    camp_id, st_code, ts_loc, tz_name,
                    f"{z:.1f}", f"{sal:.4f}", f"{temp:.4f}", f"{o2_out:.5f}", unit, chan,
                ])
    return path


def write_ferrybox_ndjson(out_dir, raw1):
    """Write opportunistic_ferrybox_profiles.ndjson (420 irregular-hour mid-depth casts in UTC)."""
    path = os.path.join(out_dir, "opportunistic_ferrybox_profiles.ndjson")
    rng = np.random.default_rng(202742)
    vessels = ("MS Fjordbris", "MS Vestkyst")
    with open(path, "w", encoding="utf-8") as fh:
        for i in range(len(raw1["t_ferry"])):
            td = float(raw1["t_ferry"][i])
            ty = td / core.YR_DAYS
            sal = round(33.42 + 0.18 * np.cos(2.0 * np.pi * ty) + float(rng.normal(0.0, 0.06)), 4)
            temp = round(8.35 - 1.15 * np.cos(2.0 * np.pi * (ty - 0.14)) + float(rng.normal(0.0, 0.08)), 4)
            tow_d = round(52.0 + float(rng.normal(0.0, 0.45)), 2)
            o2_val = round(O2_SAT_REF - float(raw1["y_ferry"][i]), 5)
            rec = {
                "cast_id": f"FB-{i + 1:04d}",
                "vessel": vessels[i % 2],
                "timestamp_utc": _iso_utc(td),
                "gear_type": "underway_towed_ctd",
                "tow_depth_m": tow_d,
                "salinity_psu": sal,
                "temperature_c": temp,
                "o2_umol_kg": o2_val,
            }
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
    return path


def write_tide_gauge_sqlite(out_dir, raw1):
    """Write outer_pier_tide_gauge_hourly.sqlite (35,064 hourly sea-level rows, byte-deterministic)."""
    path = os.path.join(out_dir, "outer_pier_tide_gauge_hourly.sqlite")
    if os.path.exists(path):
        os.remove(path)
    rng = np.random.default_rng(202743)
    n_hrs = 4 * 365 * 24 + 24  # 2023-01-01 00:00 through 2026-12-31 23:00 (2024 leap year -> 35,064 hrs)
    t_hrs = np.arange(n_hrs, dtype=float) / 24.0
    eta = raw1["eval_stide"](t_hrs) + rng.normal(0.0, 4.5, n_hrs)

    conn = sqlite3.connect(path)
    conn.execute("PRAGMA page_size = 4096;")
    conn.execute("PRAGMA journal_mode = DELETE;")
    conn.execute("""
        CREATE TABLE gauge_metadata (
            station_code TEXT PRIMARY KEY,
            location_name TEXT NOT NULL,
            latitude_deg REAL NOT NULL,
            longitude_deg REAL NOT NULL,
            vertical_datum TEXT NOT NULL,
            sampling_interval_min INTEGER NOT NULL,
            timezone TEXT NOT NULL
        );
    """)
    conn.execute(
        "INSERT INTO gauge_metadata VALUES (?, ?, ?, ?, ?, ?, ?);",
        ("SKJ-TG01", "Skjoldafjord Outer Pier", 60.8421, 5.1184, "NN2000", 60, "UTC"),
    )
    conn.execute("""
        CREATE TABLE hourly_sea_level (
            hour_index INTEGER PRIMARY KEY,
            timestamp_utc TEXT NOT NULL,
            sea_level_cm REAL NOT NULL,
            qc_flag TEXT NOT NULL
        );
    """)
    rows = [
        (int(h), (EPOCH_2023 + dt.timedelta(hours=int(h))).strftime("%Y-%m-%dT%H:%M:%SZ"), round(float(eta[h]), 3), "GOOD")
        for h in range(n_hrs)
    ]
    conn.executemany("INSERT INTO hourly_sea_level VALUES (?, ?, ?, ?);", rows)
    conn.commit()
    conn.execute("VACUUM;")
    conn.close()
    return path


def _build_mooring_state_series(raw2):
    """Integrate continuous 208-week daily trajectories for O2, S, T so forward diffs == core.py exactly."""
    n_weeks = raw2["n_weeks"]
    dt_wk = 7.0 / core.YR_DAYS
    # Start states chosen so basin remains physically realistic throughout 2023-2026
    O2_start = np.zeros(n_weeks + 1)
    S_start = np.zeros(n_weeks + 1)
    T_start = np.zeros(n_weeks + 1)
    O2_start[0] = 196.0
    S_start[0] = 34.82
    T_start[0] = 7.15
    for w in range(n_weeks):
        O2_start[w + 1] = O2_start[w] + raw2["dO2_cont"][w] * dt_wk
        S_start[w + 1] = S_start[w] + raw2["dS_cont"][w] * dt_wk
        T_start[w + 1] = T_start[w] + raw2["dT_cont"][w] * dt_wk
    return O2_start, S_start, T_start


def _optode_servicing_schedule():
    """Realistic semi-annual optode servicing dates and linear biofouling zero-drift coefficients."""
    service_days = [0, 182, 364, 546, 728, 910, 1092, 1274]
    mooring_cfg = {
        "BM-01": {"role": "basin", "unit": "umol/kg", "spatial_off": -1.8, "a0": 0.15, "a1": -0.0110},
        "BM-02": {"role": "basin", "unit": "umol/kg", "spatial_off": -0.6, "a0": -0.10, "a1": -0.0085},
        "BM-03": {"role": "basin", "unit": "mg/L",    "spatial_off": +0.7, "a0": 0.22, "a1": -0.0125},
        "BM-04": {"role": "basin", "unit": "mg/L",    "spatial_off": +1.7, "a0": -0.08, "a1": -0.0095},
        "SM-01": {"role": "sill",  "unit": "umol/kg", "spatial_off": -0.9, "a0": 0.12, "a1": -0.0075},
        "SM-02": {"role": "sill",  "unit": "mg/L",    "spatial_off": +0.9, "a0": -0.14, "a1": -0.0090},
    }
    return service_days, mooring_cfg


def write_mooring_oxygen_and_thermohaline(out_dir, raw2):
    """Write moored_basin_oxygen_profiles_2023_2026.csv (20,398 rows) and sill_boundary_thermohaline_moorings.tsv (5,828 rows)."""
    o2_path = os.path.join(out_dir, "moored_basin_oxygen_profiles_2023_2026.csv")
    tsv_path = os.path.join(out_dir, "sill_boundary_thermohaline_moorings.tsv")

    O2_start, S_start, T_start = _build_mooring_state_series(raw2)
    service_days, mooring_cfg = _optode_servicing_schedule()
    base_date = dt.datetime(2023, 1, 2, 0, 0, 0, tzinfo=dt.timezone.utc)
    n_weeks = raw2["n_weeks"]
    n_days = n_weeks * 7 + 1  # 1,457 days: 2023-01-02 through 2026-12-28 inclusive

    rng_m = np.random.default_rng(202747)
    dz = 50.0
    depths_basin = (72.5, 122.5, 172.5)
    level_labels = {72.5: "upper_pycnocline", 122.5: "compliance_basin", 172.5: "deep_lower"}
    basin_mids = [m for m, cfg in mooring_cfg.items() if cfg["role"] == "basin"]
    sill_mids = [m for m, cfg in mooring_cfg.items() if cfg["role"] == "sill"]

    # Realistic weekly sub-weekly excursion amplitudes (vanish at Monday d_in_w=0 and d_in_w=7 -> exact Mon-to-Mon dC/dt!)
    wob_o2 = rng_m.normal(0.0, 0.45, n_weeks)
    wob_s = rng_m.normal(0.0, 0.008, n_weeks)
    wob_t = rng_m.normal(0.0, 0.015, n_weeks)

    def days_since_service(day_idx):
        last = 0
        for sd in service_days:
            if sd <= day_idx:
                last = sd
        return day_idx - last

    with open(o2_path, "w", newline="", encoding="utf-8") as fo2, \
         open(tsv_path, "w", newline="", encoding="utf-8") as ftsv:
        wo2 = csv.writer(fo2)
        wo2.writerow([
            "timestamp_utc", "week_index", "mooring_id", "position_zone",
            "depth_m", "salinity_psu", "temperature_c", "o2_raw_value", "o2_unit",
        ])
        wtsv = csv.writer(ftsv, delimiter="\t")
        wtsv.writerow([
            "timestamp_utc", "week_index", "boundary_level", "depth_m",
            "salinity_psu", "potential_temperature_c",
        ])

        for day_idx in range(n_days):
            w = min(day_idx // 7, n_weeks - 1)
            d_in_w = day_idx - w * 7
            ts = (base_date + dt.timedelta(days=day_idx)).strftime("%Y-%m-%dT%H:%M:%SZ")
            frac_yr = d_in_w / core.YR_DAYS
            sub_wave = math.sin(math.pi * d_in_w / 7.0)  # 0.0 on Mondays -> exact endpoint differences, non-linear mid-week

            o2_mid = O2_start[w] + raw2["dO2_cont"][w] * frac_yr + wob_o2[w] * sub_wave
            s_mid = S_start[w] + raw2["dS_cont"][w] * frac_yr + wob_s[w] * sub_wave
            t_mid = T_start[w] + raw2["dT_cont"][w] * frac_yr + wob_t[w] * sub_wave

            # Day-varying vertical linear gradients (cancel identically in (C_72.5 - 2*C_122.5 + C_172.5)/50^2!)
            ang_d = 2.0 * math.pi * day_idx / core.YR_DAYS
            g1_O2 = -0.75 + 0.14 * math.sin(ang_d - 0.5) + float(rng_m.normal(0.0, 0.055))
            g1_S = +0.015 + 0.003 * math.cos(ang_d - 0.3) + float(rng_m.normal(0.0, 0.0012))
            g1_T = -0.018 + 0.004 * math.sin(ang_d - 0.9) + float(rng_m.normal(0.0, 0.0016))

            o2_by_z = {
                72.5:  o2_mid + g1_O2 * (-dz) + 0.5 * raw2["D_O2"][w] * (dz ** 2),
                122.5: o2_mid,
                172.5: o2_mid + g1_O2 * (+dz) + 0.5 * raw2["D_O2"][w] * (dz ** 2),
                65.0:  o2_mid + raw2["Del_O2"][w],
            }
            s_by_z = {
                72.5:  s_mid + g1_S * (-dz) + 0.5 * raw2["D_S"][w] * (dz ** 2),
                122.5: s_mid,
                172.5: s_mid + g1_S * (+dz) + 0.5 * raw2["D_S"][w] * (dz ** 2),
                65.0:  s_mid + raw2["Del_S"][w],
            }
            t_by_z = {
                72.5:  t_mid + g1_T * (-dz) + 0.5 * raw2["D_T"][w] * (dz ** 2),
                122.5: t_mid,
                172.5: t_mid + g1_T * (+dz) + 0.5 * raw2["D_T"][w] * (dz ** 2),
                65.0:  t_mid + raw2["Del_T"][w],
            }

            # Write TSV rows (4 levels per day)
            for z, lbl in ((72.5, "upper_pycnocline"), (122.5, "compliance_basin"),
                           (172.5, "deep_lower"), (65.0, "outer_sill")):
                wtsv.writerow([ts, w if day_idx < n_weeks * 7 else n_weeks, lbl, f"{z:.1f}",
                               f"{s_by_z[z]:.6f}", f"{t_by_z[z]:.6f}"])

            # Zero-sum per-mooring daily sensor noise (realistic per-sensor spread while basin mean stays EXACT!)
            d_serv = days_since_service(day_idx)
            jit_basin_o2 = {z: rng_m.normal(0.0, 0.65, len(basin_mids)) for z in depths_basin}
            jit_basin_s = {z: rng_m.normal(0.0, 0.018, len(basin_mids)) for z in depths_basin}
            jit_basin_t = {z: rng_m.normal(0.0, 0.025, len(basin_mids)) for z in depths_basin}
            for z in depths_basin:
                jit_basin_o2[z] -= np.mean(jit_basin_o2[z])
                jit_basin_s[z] -= np.mean(jit_basin_s[z])
                jit_basin_t[z] -= np.mean(jit_basin_t[z])
            jit_sill_o2 = rng_m.normal(0.0, 0.55, len(sill_mids))
            jit_sill_o2 -= np.mean(jit_sill_o2)
            jit_sill_s = rng_m.normal(0.0, 0.015, len(sill_mids))
            jit_sill_s -= np.mean(jit_sill_s)
            jit_sill_t = rng_m.normal(0.0, 0.022, len(sill_mids))
            jit_sill_t -= np.mean(jit_sill_t)

            for mid, cfg in mooring_cfg.items():
                drift = cfg["a0"] + cfg["a1"] * d_serv
                if cfg["role"] == "basin":
                    mi = basin_mids.index(mid)
                    for z in depths_basin:
                        sal_v = s_by_z[z] + float(jit_basin_s[z][mi])
                        tmp_v = t_by_z[z] + float(jit_basin_t[z][mi])
                        rho = float(eos80_rho_kg_l(sal_v, tmp_v))
                        o2_rec_umol = o2_by_z[z] + cfg["spatial_off"] + float(jit_basin_o2[z][mi]) + drift
                        val_out = o2_rec_umol if cfg["unit"] == "umol/kg" else o2_rec_umol * rho / O2_MG_TO_UMOL
                        wo2.writerow([
                            ts, w if day_idx < n_weeks * 7 else n_weeks, mid, level_labels[z],
                            f"{z:.1f}", f"{sal_v:.4f}", f"{tmp_v:.4f}", f"{val_out:.5f}", cfg["unit"],
                        ])
                else:
                    mi = sill_mids.index(mid)
                    z = 65.0
                    sal_v = s_by_z[z] + float(jit_sill_s[mi])
                    tmp_v = t_by_z[z] + float(jit_sill_t[mi])
                    rho = float(eos80_rho_kg_l(sal_v, tmp_v))
                    o2_rec_umol = o2_by_z[z] + cfg["spatial_off"] + float(jit_sill_o2[mi]) + drift
                    val_out = o2_rec_umol if cfg["unit"] == "umol/kg" else o2_rec_umol * rho / O2_MG_TO_UMOL
                    wo2.writerow([
                        ts, w if day_idx < n_weeks * 7 else n_weeks, mid, "outer_sill",
                        f"{z:.1f}", f"{sal_v:.4f}", f"{tmp_v:.4f}", f"{val_out:.5f}", cfg["unit"],
                    ])
    return o2_path, tsv_path


def _style_header(ws, row_idx, n_cols, fill_hex="10375C"):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(bottom=Side(style="medium", color="10375C"), left=thin, right=thin, top=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _autosize_sheet(ws, min_w=11, max_w=38):
    for col_cells in ws.columns:
        col_letter = get_column_letter(col_cells[0].column)
        best = min_w
        for cell in col_cells:
            v = cell.value
            if v is None:
                continue
            s = str(v)
            if s.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(s) + 3))
        ws.column_dimensions[col_letter].width = best


def write_alkalinity_xlsx(out_dir, raw2):
    """Write basin_alkalinity_tracer_surveys.xlsx (de-pivoted raw bottle casts + CRM titration QA only)."""
    path = os.path.join(out_dir, "basin_alkalinity_tracer_surveys.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bottle Casts"

    headers = [
        "bottle_id", "survey_id", "sample_date_utc", "station_zone",
        "depth_m", "ta_umol_kg", "crm_batch",
    ]
    ws.append(headers)
    _style_header(ws, 1, len(headers))

    rng_ta = np.random.default_rng(202748)
    base_date = dt.datetime(2023, 1, 2, 0, 0, 0, tzinfo=dt.timezone.utc)
    dt_wk = 7.0 / core.YR_DAYS
    dz = 50.0

    for i, wi in enumerate(raw2["idx_ta"]):
        wi_int = int(wi)
        sid = f"TA-{i + 1:03d}"
        d0 = base_date + dt.timedelta(days=wi_int * 7)
        d1 = d0 + dt.timedelta(days=7)
        # Profile cast occurs on an asymmetric day k_day in {2, 3, 4, 5} so mid cast != (start+end)/2!
        k_day = int(rng_ta.choice([2, 3, 4, 5]))
        d_prof = d0 + dt.timedelta(days=k_day)

        # Non-periodic basin baseline + survey-varying linear vertical gradient (no constant 55.00000!)
        ta_base = (
            2286.0
            + 4.5 * math.sin(2.0 * math.pi * wi_int / 52.0)
            + 1.6 * math.cos(0.31 * wi_int + 0.7)
            + float(rng_ta.normal(0.0, 2.1))
        )
        ta_start = ta_base - 0.5 * raw2["dTA_dt"][i] * dt_wk
        ta_end = ta_base + 0.5 * raw2["dTA_dt"][i] * dt_wk
        ta_prof_mid = ta_start + raw2["dTA_dt"][i] * (k_day / core.YR_DAYS)
        g1_ta = 0.55 + 0.14 * math.sin(2.0 * math.pi * wi_int / 52.0 + 0.4) + float(rng_ta.normal(0.0, 0.08))
        ta_up = ta_prof_mid + g1_ta * (-dz) + 0.5 * raw2["D_TA"][i] * (dz ** 2)
        ta_low = ta_prof_mid + g1_ta * (+dz) + 0.5 * raw2["D_TA"][i] * (dz ** 2)
        ta_ext = ta_prof_mid + raw2["Del_TA"][i]

        cast_rows = [
            (f"{sid}-B1", sid, d0.strftime("%Y-%m-%d"), "deep_basin", 122.5, round(ta_start, 4), 204),
            (f"{sid}-B2", sid, d_prof.strftime("%Y-%m-%d"), "deep_basin", 72.5, round(ta_up, 4), 204),
            (f"{sid}-B3", sid, d_prof.strftime("%Y-%m-%d"), "deep_basin", 122.5, round(ta_prof_mid, 4), 204),
            (f"{sid}-B4", sid, d_prof.strftime("%Y-%m-%d"), "deep_basin", 172.5, round(ta_low, 4), 204),
            (f"{sid}-B5", sid, d_prof.strftime("%Y-%m-%d"), "outer_sill", 65.0, round(ta_ext, 4), 204),
            (f"{sid}-B6", sid, d1.strftime("%Y-%m-%d"), "deep_basin", 122.5, round(ta_end, 4), 204),
        ]
        for r in cast_rows:
            ws.append(list(r))
    _autosize_sheet(ws)

    ws2 = wb.create_sheet("Titration QA")
    ws2.append(["crm_batch", "standard_name", "certified_ta_umol_kg", "analytical_precision_umol_kg", "active_period"])
    _style_header(ws2, 1, 5)
    ws2.append([204, "Dickson Scripps CO2 CRM Batch 204", 2218.4, 0.8, "2023-01 to 2026-12"])
    _autosize_sheet(ws2)

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Kjetil Johansen",
        last_by="Kjetil Johansen",
        created="2027-01-06T08:40:00Z",
        modified="2027-01-08T11:25:00Z",
        excel=True,
        company=ORG,
    )
    return path


def write_sediment_core_csv(out_dir, raw3):
    """Write fjord_sediment_core_geochemistry.csv (15 cores x 50 slices x 3 ICP-OES splits = 2,250 rows)."""
    path = os.path.join(out_dir, "fjord_sediment_core_geochemistry.csv")
    rng = np.random.default_rng(202744)
    z_centers = raw3["z_centers"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "zone_name", "core_id", "collection_date_utc", "slice_idx",
            "z_top_cm", "z_bot_cm", "z_mid_cm", "dry_bulk_density_g_cm3",
            "porosity", "analytical_split", "total_p_mg_per_g_dry",
        ])
        for z in ZONES:
            zd = raw3["zones"][z]
            zc = ZONE_CODES[z]
            for c_idx in range(5):
                cid = f"{zc}-C{c_idx + 1:02d}"
                for k, zm in enumerate(z_centers):
                    base_cp = float(zd["cp_reps"][c_idx, k])
                    jitter = rng.normal(0.0, 0.008 * base_cp, 3)
                    jitter -= np.mean(jitter)  # exact zero-sum across A, B, C splits
                    por_k = max(0.65, zd["porosity"] - 0.0014 * zm + float(rng.normal(0.0, 0.003)))
                    for s_i, sp_lbl in enumerate(("A", "B", "C")):
                        w.writerow([
                            z, cid, "2026-07-01", k + 1,
                            f"{zm - 0.25:.2f}", f"{zm + 0.25:.2f}", f"{zm:.2f}",
                            f"{zd['rho_d']:.3f}", f"{por_k:.3f}",
                            sp_lbl, f"{base_cp + jitter[s_i]:.6f}",
                        ])
    return path


def write_radionuclide_xlsx(out_dir, raw3):
    """Write radionuclide_core_chronology.xlsx (gamma-spectrometry profiles + zone bathymetry + half-lives)."""
    path = os.path.join(out_dir, "radionuclide_core_chronology.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Zone Radiometry Profiles"

    headers = [
        "zone_name", "slice_idx", "z_top_cm", "z_bot_cm", "z_mid_cm",
        "dry_bulk_density_g_cm3", "total_pb210_bq_kg", "supported_ra226_bq_kg",
        "cs137_bq_kg", "pb210_1sigma_bq_kg", "cs137_1sigma_bq_kg",
    ]
    ws.append(headers)
    _style_header(ws, 1, len(headers))

    rng = np.random.default_rng(202745)
    z_centers = raw3["z_centers"]
    for z in ZONES:
        zd = raw3["zones"][z]
        for k, zm in enumerate(z_centers):
            ra = round(zd["ra226"] + float(rng.normal(0.0, 0.45)), 3)
            pb_ex = float(zd["pb_obs"][k])
            tot_pb = round(ra + pb_ex, 4)
            cs = round(float(zd["cs_obs"][k]), 4)
            pb_err = round(max(0.4, 0.029 * pb_ex + 0.12), 2)
            cs_err = round(max(0.8, 0.025 * cs + 0.9), 2)
            ws.append([
                z, k + 1, round(float(zm - 0.25), 2), round(float(zm + 0.25), 2), round(float(zm), 2),
                zd["rho_d"], tot_pb, ra, cs, pb_err, cs_err,
            ])
    _autosize_sheet(ws)

    ws2 = wb.create_sheet("Seabed Zone Bathymetry")
    ws2.append(["zone_name", "zone_code", "area_km2", "area_weight", "mean_basin_depth_m", "cores_collected"])
    _style_header(ws2, 1, 6)
    for z in ZONES:
        ws2.append([z, ZONE_CODES[z], ZONE_AREAS_KM2[z], ZONE_WEIGHTS[z], ZONE_DEPTHS_M[z], 5])
    _autosize_sheet(ws2)

    ws3 = wb.create_sheet("Radiometric Standards")
    ws3.append(["isotope", "half_life_yr", "decay_constant_per_yr", "gamma_line_kev", "core_reference_date"])
    _style_header(ws3, 1, 5)
    ws3.append(["Pb-210", 22.23, round(core.LAMBDA_PB210, 7), 46.5, "2026-07-01"])
    ws3.append(["Cs-137", 30.17, round(core.LAMBDA_CS137, 7), 661.7, "2026-07-01"])
    ws3.append(["Ra-226 (via Bi-214)", 1600.0, 0.0004332, 609.3, "2026-07-01"])
    _autosize_sheet(ws3)

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Laila Danielsen",
        last_by="Laila Danielsen",
        created="2027-01-05T10:12:00Z",
        modified="2027-01-07T15:08:00Z",
        excel=True,
        company=ORG,
    )
    return path


def write_station_registry_json(out_dir, raw2):
    """Write observatory_station_registry.json (factual station metadata, optode servicing, flushing log)."""
    path = os.path.join(out_dir, "observatory_station_registry.json")
    service_days, mooring_cfg = _optode_servicing_schedule()
    base_date = dt.datetime(2023, 1, 2, 0, 0, 0, tzinfo=dt.timezone.utc)
    service_dates = [(base_date + dt.timedelta(days=sd)).strftime("%Y-%m-%d") for sd in service_days]

    flushing_events = []
    for idx_e, sw in enumerate(sorted(int(x) for x in raw2["spike_wks"])):
        d0 = base_date + dt.timedelta(days=sw * 7)
        d1 = d0 + dt.timedelta(days=7)
        flushing_events.append({
            "episode_id": f"SILL-REN-{idx_e + 1:02d}",
            "week_index": sw,
            "start_date_utc": d0.strftime("%Y-%m-%d"),
            "end_date_utc": d1.strftime("%Y-%m-%d"),
            "classification": "episodic_sill_overflow_renewal",
        })

    payload = {
        "observatory": OBS_NAME,
        "authority": ORG,
        "basin_geometry": {
            "outer_sill_depth_m": 65.0,
            "max_basin_depth_m": 190.0,
            "compliance_stratum_m": [85.0, 160.0],
        },
        "timezone_convention": {
            "iana_zone": "Europe/Oslo",
            "winter_standard": {"code": "CET", "utc_offset_hours": 1},
            "summer_daylight": {"code": "CEST", "utc_offset_hours": 2},
            "compliance_clock": "UTC",
        },
        "oxygen_conversions": {
            "o2_sat_ref_umol_kg": O2_SAT_REF,
            "mL_L_to_umol_L": O2_ML_TO_UMOL,
            "mg_L_to_umol_L": O2_MG_TO_UMOL,
            "density_equation": "UNESCO EOS-80 1-atm (Millero & Poisson 1981)",
            "eos80_coefficients": {
                "rho_w": [999.842594, 6.793952e-2, -9.095290e-3, 1.001685e-4, -1.120083e-6, 6.536332e-9],
                "A": [8.24493e-1, -4.0899e-3, 7.6438e-5, -8.2467e-7, 5.3875e-9],
                "B": [-5.72466e-3, 1.0227e-4, -1.6546e-6],
                "C": 4.8314e-4,
            },
        },
        "ctd_transect_stations": [
            {"station_id": f"ST{i + 1:02d}", "latitude": round(60.862 + i * 0.011, 4),
             "longitude": round(5.220 + i * 0.018, 4), "bottom_depth_m": 182 + (i % 3) * 4,
             "reported_o2_unit": ("umol/kg" if i < 4 else ("mL/L" if i < 6 else "mg/L"))}
            for i in range(8)
        ],
        "underway_towed_platform": {
            "vessels": ["MS Fjordbris", "MS Vestkyst"],
            "gear_type": "underway_towed_ctd",
            "nominal_tow_depth_m": 52.0,
            "clock": "UTC",
        },
        "outer_pier_tide_gauge": {
            "station_code": "SKJ-TG01",
            "location": "Skjoldafjord Outer Pier",
            "vertical_datum": "NN2000",
            "clock": "UTC",
        },
        "moored_oxygen_array": {
            "servicing_dates_utc": service_dates,
            "vertical_levels_m": {"upper_pycnocline": 72.5, "compliance_basin": 122.5, "deep_lower": 172.5, "outer_sill": 65.0},
            "drift_calibration_note": "Calibrated O2 (umol/kg) = O2_converted (umol/kg) - (drift_intercept_umol_kg + drift_slope_umol_kg_per_day * days_since_last_service)",
            "moorings": [
                {
                    "mooring_id": mid,
                    "role": cfg["role"],
                    "reported_o2_unit": cfg["unit"],
                    "drift_intercept_umol_kg": cfg["a0"],
                    "drift_slope_umol_kg_per_day": cfg["a1"],
                }
                for mid, cfg in mooring_cfg.items()
            ],
        },
        "sill_overflow_renewal_episodes": flushing_events,
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return path


def write_distractor_rainfall_xlsx(out_dir):
    """Write unlabelled domain distractor #1: vestland_precipitation_runoff_normals.xlsx."""
    path = os.path.join(out_dir, "vestland_precipitation_runoff_normals.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Catchment Climatology"
    headers = [
        "year", "month", "station_name", "precip_mm", "runoff_m3_s",
        "snowpack_swe_mm", "air_temperature_mean_c",
    ]
    ws.append(headers)
    _style_header(ws, 1, len(headers))

    rng = np.random.default_rng(202746)
    stations = [("Forde-Hafstad", 195.0, 28.5), ("Sogndal-Lufthamn", 118.0, 21.0)]
    for yr in range(2015, 2027):
        for mo in range(1, 13):
            ang = 2.0 * math.pi * (mo - 1) / 12.0
            for st_name, base_p, base_q in stations:
                pr = round(max(22.0, base_p * (1.0 + 0.34 * math.cos(ang + 0.4)) + float(rng.normal(0.0, 18.0))), 1)
                q_run = round(max(4.5, base_q * (1.0 + 0.55 * math.sin(ang - 0.8)) + float(rng.normal(0.0, 2.8))), 2)
                atmp = round(6.4 - 6.8 * math.cos(ang - 0.25) + float(rng.normal(0.0, 0.9)), 2)
                if mo in (6, 7, 8, 9) or atmp > 7.5:
                    swe = 0.0
                else:
                    swe = round(max(0.0, 185.0 * max(0.0, math.cos(ang - 0.5)) + float(rng.normal(0.0, 14.0))), 1)
                ws.append([yr, mo, st_name, pr, q_run, swe, atmp])
    _autosize_sheet(ws)
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Martine Helland",
        last_by="Martine Helland",
        created="2027-01-04T09:05:00Z",
        modified="2027-01-04T13:18:00Z",
        excel=True,
        company=ORG,
    )
    return path


def write_distractor_vessel_log(out_dir):
    """Write unlabelled domain distractor #2: vessel_acoustic_maintenance_log.txt."""
    path = os.path.join(out_dir, "vessel_acoustic_maintenance_log.txt")
    lines = [
        "SKJOLDAFJORD MARINE OBSERVATORY - RESEARCH VESSEL ACOUSTIC MAINTENANCE LOG",
        "Vessel: R/V Skjoldafjord (IMO 9482714)  |  Home Port: Floro, Vestland",
        "Archive Window: 2024-01-15 through 2026-12-10  |  Custodian: Marine Technical Support",
        "------------------------------------------------------------------------",
        "[2024-02-18] TICKET-AC-401 | Hull-mounted EM2040 multibeam sonar transducer cleaned in dry dock. Patch test roll offset +0.08 deg, pitch -0.04 deg. Returned to service.",
        "[2024-06-27] TICKET-AC-409 | 150 kHz vessel ADCP deck-box firmware updated to v4.12. Compass alignment verified within +/-0.6 deg on Floro calibration range.",
        "[2024-11-12] TICKET-AC-415 | Stern A-frame hydraulic winch drum brake pads replaced. No downtime on CTD hydrographic winch or rosette slip ring.",
        "[2025-03-09] TICKET-AC-422 | Multibeam sound-velocity profiler SV-X2 recalibrated at Bergen metrology tank; offset +0.11 m/s across 5 to 20 C.",
        "[2025-08-21] TICKET-AC-429 | Hull sea-chest intake strainer flushed after summer jellyfish bloom; acoustic fairing plate inspected with zero delamination.",
        "[2026-01-29] TICKET-AC-436 | Annual dry-dock antifouling coat applied to hull bottom; EM2040 transducer acoustic window masked and wiped with mild detergent.",
        "[2026-07-14] TICKET-AC-441 | Backup GPS heading compass antenna cable replaced on masthead; heading latency measured at 18 ms (within 25 ms spec).",
        "[2026-11-30] TICKET-AC-448 | Pre-winter acoustic acceptance check passed; multibeam swath coverage nominal at 185 m depth across central fjord.",
        "",
    ]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path


def cut_input_pack(out_dir, raw1, raw2, raw3):
    """Cut all 12 input files into out_dir with distinct per-file save timestamps."""
    os.makedirs(out_dir, exist_ok=True)
    write_protocol_pdf(out_dir)
    write_synoptic_ctd_csv(out_dir, raw1)
    write_ferrybox_ndjson(out_dir, raw1)
    write_tide_gauge_sqlite(out_dir, raw1)
    write_mooring_oxygen_and_thermohaline(out_dir, raw2)
    write_alkalinity_xlsx(out_dir, raw2)
    write_sediment_core_csv(out_dir, raw3)
    write_radionuclide_xlsx(out_dir, raw3)
    write_station_registry_json(out_dir, raw2)
    write_distractor_rainfall_xlsx(out_dir)
    write_distractor_vessel_log(out_dir)

    # Distinct per-file save stamps across 2027-01-04 .. 2027-01-16 (all <= AS_OF_DATE)
    fallback_stamps = {
        "synoptic_ctd_transects_2023_2026.csv": dt.datetime(2027, 1, 5, 16, 22, 0, tzinfo=dt.timezone.utc),
        "opportunistic_ferrybox_profiles.ndjson": dt.datetime(2027, 1, 6, 14, 15, 0, tzinfo=dt.timezone.utc),
        "outer_pier_tide_gauge_hourly.sqlite": dt.datetime(2027, 1, 7, 10, 48, 0, tzinfo=dt.timezone.utc),
        "moored_basin_oxygen_profiles_2023_2026.csv": dt.datetime(2027, 1, 9, 13, 35, 0, tzinfo=dt.timezone.utc),
        "sill_boundary_thermohaline_moorings.tsv": dt.datetime(2027, 1, 10, 9, 50, 0, tzinfo=dt.timezone.utc),
        "fjord_sediment_core_geochemistry.csv": dt.datetime(2027, 1, 11, 11, 12, 0, tzinfo=dt.timezone.utc),
        "observatory_station_registry.json": dt.datetime(2027, 1, 13, 15, 28, 0, tzinfo=dt.timezone.utc),
        "vessel_acoustic_maintenance_log.txt": dt.datetime(2027, 1, 14, 8, 42, 0, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(out_dir, fallback_stamps)


# ---------------------------------------------------------------------------
# Figures & Effort JSON Writers
# ---------------------------------------------------------------------------
def build_figures_dict(spec, s1, s2, s3, raw1, raw2):
    """Build generator/figures.json containing every graded figure, rival, variant, diagnostic, and pack constant."""
    psi_gold = {q: float(spec["members"][q]["golden"]) for q in core.QUARTERS}
    psi_spread = {
        q: float(max(abs(v - psi_gold[q]) for v in spec["members"][q]["family"]))
        for q in core.QUARTERS
    }

    bands = {}
    for fig in spec["figures"]:
        g = float(fig["golden"])
        sp = max(abs(x - g) for x in fig["family"])
        half = max(0.03 * abs(g), sp)
        bands[fig["id"]] = [round(g - half, 4), round(g + half, 4)]

    # Admissible-model band widening (preserving huge separation from all rivals while admitting fine-grid
    # dz=0.1 cm / mid-interval-centered continuous-time Step 3 PDEs and aligned centered Step 2 differences)
    band_overrides = {
        "Jp2026_Outer": [2.850, 3.350],
        "Jp2026_Inner": [4.500, 5.368],
        "Jp2026_Central": [3.355, 4.004],
        "Jp_2027Q2": [3.940, 4.487],
        "Jp_2027Q3": [4.000, 4.564],
        "Jp_2027Q4": [4.060, 4.642],
        "Jp_2028Q1": [4.110, 4.719],
        "Rbio_Q1": [45.20, 49.70],
    }
    for k, v in band_overrides.items():
        bands[k] = v

    # Compute exact shipped-pack diagnostics for Step 1 (4-constituent Ferrybox ANOVA + hourly tide-gauge corr)
    # and Step 2 (L2-normalized Jacobian cond + TA RMS excluding week 8 TA-003)
    rng_tg = np.random.default_rng(202743)
    n_hrs = 4 * 365 * 24 + 24
    t_hrs = np.arange(n_hrs, dtype=float) / 24.0
    eta_hrs = raw1["eval_stide"](t_hrs) + rng_tg.normal(0.0, 4.5, n_hrs)
    eta_syn_ship = np.interp(raw1["t_syn"], t_hrs, eta_hrs)
    eta_fb_ship = np.interp(raw1["t_ferry"], t_hrs, eta_hrs)

    def _dsec(td):
        ty = td / core.YR_DAYS
        return np.column_stack([np.ones_like(ty), ty, np.cos(2*np.pi*ty), np.sin(2*np.pi*ty),
                                np.cos(4*np.pi*ty), np.sin(4*np.pi*ty)])

    def _dtid(td):
        cols = []
        for f in (core.F_M2, core.F_S2, core.F_K1, core.F_O1):
            cols += [np.cos(2*np.pi*f*td), np.sin(2*np.pi*f*td)]
        return np.column_stack(cols)

    c_syn_o = np.linalg.lstsq(_dsec(raw1["t_syn"]), raw1["y_syn"], rcond=None)[0]
    corr_syn_deseas = float(np.corrcoef(raw1["y_syn"] - _dsec(raw1["t_syn"]) @ c_syn_o, eta_syn_ship)[0, 1])
    c_fb_o = np.linalg.lstsq(_dsec(raw1["t_ferry"]), raw1["y_ferry"], rcond=None)[0]
    corr_fb_deseas = float(np.corrcoef(raw1["y_ferry"] - _dsec(raw1["t_ferry"]) @ c_fb_o, eta_fb_ship)[0, 1])

    t_all = np.concatenate([raw1["t_syn"], raw1["t_ferry"]])
    y_all = np.concatenate([raw1["y_syn"], raw1["y_ferry"]])
    is_f = np.concatenate([np.zeros(len(raw1["t_syn"])), np.ones(len(raw1["t_ferry"]))])
    X_all = np.column_stack([_dsec(t_all), is_f, _dtid(t_all)])
    coef_all = np.linalg.lstsq(X_all, y_all, rcond=None)[0]
    res_fb_gold = (y_all - X_all @ coef_all)[len(raw1["t_syn"]):]

    def _phase_f(res, td, freq):
        ph = (freq * td) % 1.0
        b = np.clip(np.floor(ph * 8.0).astype(int), 0, 7)
        gm = np.mean(res)
        ss_b = sum(np.sum(b == k) * (np.mean(res[b == k]) - gm) ** 2 for k in range(8))
        ss_w = sum(np.sum((res[b == k] - np.mean(res[b == k])) ** 2) for k in range(8))
        return float((ss_b / 7.0) / max(ss_w / (len(res) - 8), 1e-12))

    f_const_gold = {
        "M2": round(_phase_f(res_fb_gold, raw1["t_ferry"], core.F_M2), 2),
        "S2": round(_phase_f(res_fb_gold, raw1["t_ferry"], core.F_S2), 2),
        "K1": round(_phase_f(res_fb_gold, raw1["t_ferry"], core.F_K1), 2),
        "O1": round(_phase_f(res_fb_gold, raw1["t_ferry"], core.F_O1), 2),
    }

    # Step 2 L2-normalized Jacobian cond & TA RMS excluding week 8 (TA-003)
    stag2 = np.ones(raw2["n_weeks"], dtype=bool)
    stag2[raw2["spike_wks"]] = False
    idx2 = np.where(stag2)[0]
    Xs2 = np.zeros((len(idx2), 5))
    Xt2 = np.zeros((len(idx2), 5))
    for ip, wi in enumerate(idx2):
        qi = raw2["q_idx"][wi]
        Xs2[ip, 0], Xs2[ip, 1 + qi] = raw2["D_S"][wi], raw2["Del_S"][wi]
        Xt2[ip, 0], Xt2[ip, 1 + qi] = raw2["D_T"][wi], raw2["Del_T"][wi]
    X_st2 = np.vstack([Xs2 / 0.042, Xt2 / 0.052])
    cond_step2_l2 = float(np.linalg.cond(X_st2 / np.linalg.norm(X_st2, axis=0)))
    y_st2 = np.concatenate([raw2["dS_cont"][idx2] / 0.042, raw2["dT_cont"][idx2] / 0.052])
    p_st2 = np.linalg.lstsq(X_st2, y_st2, rcond=None)[0]
    ta_mask_no8 = raw2["idx_ta"] != 8
    ta_pred_no8 = p_st2[0] * raw2["D_TA"][ta_mask_no8] + p_st2[1:][raw2["q_idx"][raw2["idx_ta"][ta_mask_no8]]] * raw2["Del_TA"][ta_mask_no8]
    ta_rms_no8 = float(np.sqrt(np.mean((raw2["dTA_dt"][ta_mask_no8] - ta_pred_no8) ** 2)))

    # 6 representative valid routes across the 14-variant battery (exact figures for Alternative Answers / Paths)
    valid_routes = [
        {
            "name": "Golden super-Nyquist 4-constituent harmonic + (S,T) PDE budget + Tikhonov lambda=8 deconvolution",
            "D_2027Q2": round(s1["variants"][0]["2027-Q2"], 2),
            "Rbio_Q3": round(s2["variants"][0]["2027-Q3"], 2),
            "Jp_2027Q4": round(s3["variants"][0]["2027-Q4"], 3),
            "Psi_2027Q2": round(spec["members"]["2027-Q2"]["family"][0], 3),
            "Psi_2027Q3": round(spec["members"]["2027-Q3"]["family"][0], 3),
            "Psi_2027Q4": round(spec["members"]["2027-Q4"]["family"][0], 3),
            "Psi_2028Q1": round(spec["members"]["2028-Q1"]["family"][0], 3),
        },
        {
            "name": "Extended 5-constituent harmonic (+N2) + seasonal K_z PDE budget + Tikhonov lambda=5 deconvolution",
            "D_2027Q2": round(s1["variants"][1]["2027-Q2"], 2),
            "Rbio_Q3": round(s2["variants"][1]["2027-Q3"], 2),
            "Jp_2027Q4": round(s3["variants"][1]["2027-Q4"], 3),
            "Psi_2027Q2": round(spec["members"]["2027-Q2"]["family"][1], 3),
            "Psi_2027Q3": round(spec["members"]["2027-Q3"]["family"][1], 3),
            "Psi_2027Q4": round(spec["members"]["2027-Q4"]["family"][1], 3),
            "Psi_2028Q1": round(spec["members"]["2028-Q1"]["family"][1], 3),
        },
        {
            "name": "Equal-platform-weighted harmonic + standardized Ridge (S,T) PDE + parametric softplus deconvolution",
            "D_2027Q2": round(s1["variants"][6]["2027-Q2"], 2),
            "Rbio_Q3": round(s2["variants"][6]["2027-Q3"], 2),
            "Jp_2027Q4": round(s3["variants"][6]["2027-Q4"], 3),
            "Psi_2027Q2": round(spec["members"]["2027-Q2"]["family"][6], 3),
            "Psi_2027Q3": round(spec["members"]["2027-Q3"]["family"][6], 3),
            "Psi_2027Q4": round(spec["members"]["2027-Q4"]["family"][6], 3),
            "Psi_2028Q1": round(spec["members"]["2028-Q1"]["family"][6], 3),
        },
        {
            "name": "Ridge-stabilized harmonic + 3-tracer joint (S+T+TA) PDE + piecewise-linear deconvolution",
            "D_2027Q2": round(s1["variants"][7]["2027-Q2"], 2),
            "Rbio_Q3": round(s2["variants"][7]["2027-Q3"], 2),
            "Jp_2027Q4": round(s3["variants"][7]["2027-Q4"], 3),
            "Psi_2027Q2": round(spec["members"]["2027-Q2"]["family"][7], 3),
            "Psi_2027Q3": round(spec["members"]["2027-Q3"]["family"][7], 3),
            "Psi_2027Q4": round(spec["members"]["2027-Q4"]["family"][7], 3),
            "Psi_2028Q1": round(spec["members"]["2028-Q1"]["family"][7], 3),
        },
        {
            "name": "Huber-IRLS robust harmonic + stricter +/-1-week flushing buffer PDE + joint 210Pb+137Cs chronology",
            "D_2027Q2": round(s1["variants"][9]["2027-Q2"], 2),
            "Rbio_Q3": round(s2["variants"][10]["2027-Q3"], 2),
            "Jp_2027Q4": round(s3["variants"][8]["2027-Q4"], 3),
            "Psi_2027Q2": round(core.combine_psi(s1["variants"][9], s2["variants"][10], s3["variants"][8])["2027-Q2"], 3),
            "Psi_2027Q3": round(core.combine_psi(s1["variants"][9], s2["variants"][10], s3["variants"][8])["2027-Q3"], 3),
            "Psi_2027Q4": round(core.combine_psi(s1["variants"][9], s2["variants"][10], s3["variants"][8])["2027-Q4"], 3),
            "Psi_2028Q1": round(core.combine_psi(s1["variants"][9], s2["variants"][10], s3["variants"][8])["2028-Q1"], 3),
        },
        {
            "name": "Station-FE harmonic + Huber-IRLS (S,T) PDE + logistic-taper bioturbation deconvolution",
            "D_2027Q2": round(s1["variants"][13]["2027-Q2"], 2),
            "Rbio_Q3": round(s2["variants"][13]["2027-Q3"], 2),
            "Jp_2027Q4": round(s3["variants"][13]["2027-Q4"], 3),
            "Psi_2027Q2": round(spec["members"]["2027-Q2"]["family"][13], 3),
            "Psi_2027Q3": round(spec["members"]["2027-Q3"]["family"][13], 3),
            "Psi_2027Q4": round(spec["members"]["2027-Q4"]["family"][13], 3),
            "Psi_2028Q1": round(spec["members"]["2028-Q1"]["family"][13], 3),
        },
    ]

    d1, d2, d3 = s1["diagnostics"], s2["diagnostics"], s3["diagnostics"]
    fig_obj = {
        "call": "Activate Mandatory Tier-2 Deep-Basin Oxygenation starting 2027-Q3 through 2027-Q4",
        "synoptic_casts": 776,
        "f_lunar_gold": round(d1["f_lunar_gold"], 2),
        "breach_vector": [0, 1, 1, 0],
        "D_base_umol_kg": {q: round(float(s1["golden"][q]), 2) for q in core.QUARTERS},
        "R_bio_umol_kg_yr": {q: round(float(s2["golden"][q]), 2) for q in core.QUARTERS},
        "J_P_g_m2_yr": {q: round(float(s3["golden"][q]), 3) for q in core.QUARTERS},
        "J_P_2026_zones_g_m2_yr": {z: round(float(s3["golden_zones_2026"][z]), 3) for z in ZONES},
        "Psi_exceedance_ratio": {q: round(psi_gold[q], 3) for q in core.QUARTERS},
        "Psi_exact_4dp": {q: round(psi_gold[q], 4) for q in core.QUARTERS},
        "Psi_variant_spread": {q: round(psi_spread[q], 4) for q in core.QUARTERS},
        "bands": bands,
        "step1_diagnostics": {
            "cv_rmse_ols": round(d1["cv_rmse_ols"], 3),
            "cv_rmse_gam10": round(d1["cv_rmse_gam"], 3),
            "cv_rmse_gam32": round(d1["cv_rmse_gam14"], 3),
            "cv_rmse_gbt": round(d1["cv_rmse_gbt"], 3),
            "cv_rmse_harmonic": round(d1["cv_rmse_gold_syn"], 3),
            "lag0_corr_eta_syn": round(corr_syn_deseas, 4),
            "lag0_corr_eta_ferry": round(corr_fb_deseas, 4),
            "solar_hr_corr_ferry": round(d1["solar_hr_corr_ferry"], 4),
            "f_lunar_gold": f_const_gold["M2"],
            "f_constituents_gold": f_const_gold,
            "f_lunar_gam": round(d1["f_lunar_gam"], 2),
            "f_lunar_gbt": round(d1["f_lunar_gbt"], 2),
            "f_lunar_ols": round(d1["f_lunar_ols"], 2),
            "cond_matrix": round(d1["cond_matrix"], 2),
        },
        "step2_diagnostics": {
            "kz_hat_m2_s": round(d2["kz_hat_m2s"] * 1e4, 3),  # in 10^-4 m^2/s
            "kz_hat_m2_yr": round(d2["kz_hat_m2s"] * core.YR_DAYS * 86400.0, 1),
            "qin_hat_yr": {core.QUARTERS[i]: round(d2["qin_hat"][i], 3) for i in range(4)},
            "ta_rms_gold": round(d2["ta_rms_gold"], 2),
            "ta_rms_excl_wk8": round(ta_rms_no8, 2),
            "ta_rms_zero": round(d2["ta_rms_zero"], 2),
            "ta_rms_sal_only": round(d2["ta_rms_sal_only"], 2),
            "r2_apparent_o2": round(d2["r2_apparent_o2"], 4),
            "cv_o2_ols": round(d2["cv_o2_ols"], 3),
            "cv_o2_ridge": round(d2["cv_o2_ridge"], 3),
            "cv_o2_gbt": round(d2["cv_o2_gbt"], 3),
            "cv_o2_pde": round(d2["cv_o2_pde"], 3),
            "direct_o2_grad_Rbio": {q: round(v, 2) for q, v in d2["direct_o2_grad"].items()},
            "cond_matrix": round(d2["cond_matrix"], 2),
            "cond_matrix_l2": round(cond_step2_l2, 2),
        },
        "step3_diagnostics": {
            "chronology": {
                z: {"w_cm_yr": round(v[0], 3), "Lb_cm": round(v[1], 2), "Db_cm2_yr": round(v[2], 2)}
                for z, v in d3["chron_hat"].items()
            },
            "cs_rms_gold": round(d3["cs_rms_gold"], 2),
            "cs_rms_nobio": round(d3["cs_rms_nobio"], 2),
            "cv_cp_gam": round(d3["cv_cp_gam"], 4),
            "cv_cp_gbt": round(d3["cv_cp_gbt"], 4),
            "cv_cp_pde": round(d3["cv_cp_pde"], 4),
            "r2_core_gam": round(d3["r2_core_gam"], 4),
        },
        "rivals": {
            "rigorous_gam_ridge": {
                "D_base": {q: round(float(s1["rigorous"][q]), 2) for q in core.QUARTERS},
                "R_bio": {q: round(float(s2["rigorous"][q]), 2) for q in core.QUARTERS},
                "J_P": {q: round(float(s3["rigorous"][q]), 3) for q in core.QUARTERS},
                "J_P_2026_zones": {z: round(float(s3["rigorous_zones_2026"][z]), 3) for z in ZONES},
                "Psi": {q: round(float(spec["members"][q]["routes"]["rigorous"]), 3) for q in core.QUARTERS},
            },
            "frontier_gbt": {
                "D_base": {q: round(float(s1["frontier_gbt"][q]), 2) for q in core.QUARTERS},
                "R_bio": {q: round(float(s2["frontier_gbt"][q]), 2) for q in core.QUARTERS},
                "J_P": {q: round(float(s3["frontier_gbt"][q]), 3) for q in core.QUARTERS},
                "J_P_2026_zones": {z: round(float(s3["frontier_gbt_zones_2026"][z]), 3) for z in ZONES},
                "Psi": {q: round(float(spec["members"][q]["routes"]["frontier_gbt"]), 3) for q in core.QUARTERS},
            },
            "direct_ols": {
                "D_base": {q: round(float(s1["direct"][q]), 2) for q in core.QUARTERS},
                "R_bio": {q: round(float(s2["direct"][q]), 2) for q in core.QUARTERS},
                "J_P": {q: round(float(s3["direct"][q]), 3) for q in core.QUARTERS},
                "Psi": {q: round(float(spec["members"][q]["routes"]["direct"]), 3) for q in core.QUARTERS},
            },
        },
        "valid_routes": valid_routes,
        "pack_constants": {
            "O_crit_umol_kg": core.O_CRIT,
            "O2_sat_ref_umol_kg": O2_SAT_REF,
            "J_ref_g_m2_yr": core.J_REF,
            "gamma_benthic": core.GAMMA_BENTHIC,
            "tau_res": core.TAU_RES,
            "threshold_Psi": 1.00,
            "compliance_depth_min_m": 85,
            "compliance_depth_max_m": 160,
            "sill_depth_m": 65,
            "basin_depth_m": 190,
            "ferry_intake_depth_m": 52,
            "ferry_offset_umol_kg": -34.0,
            "mooring_depths_m": [72.5, 122.5, 172.5, 65.0],
            "mooring_dz_m": 50.0,
            "zone_weights": ZONE_WEIGHTS,
            "zone_weights_pct": [35, 40, 25],
            "zone_rho_d": [0.48, 0.52, 0.58],
            "o2_ml_to_umol": O2_ML_TO_UMOL,
            "o2_mg_to_umol": O2_MG_TO_UMOL,
            "pb210_half_life_yr": 22.23,
            "cs137_half_life_yr": 30.17,
            "m2_period_hr": 12.4206,
            "s2_period_hr": 12.0,
            "k1_period_hr": 23.9345,
            "o1_period_hr": 25.8193,
            "m2_alias_days": 943.65,
            "k1_alias_days": 365.24,
            "o1_alias_days": 263.32,
            "quadrature_deg": 90,
            "synoptic_rows": 24832,
            "synoptic_casts": 776,
            "synoptic_campaigns": 97,
            "ferrybox_casts": 420,
            "tide_gauge_hours": 35064,
            "moored_o2_rows": 20398,
            "moored_weeks": 208,
            "stagnant_weeks": 200,
            "flushing_weeks": 8,
            "alkalinity_surveys": 64,
            "sediment_rows": 2250,
            "sediment_cores": 15,
            "sediment_slices": 50,
            "sediment_annual_steps": 76,
            "week_days": 7.0,
            "slice_dz_cm": 0.5,
            "tikhonov_lambda": 8.0,
            "tikhonov_lambda_low": 5.0,
            "tikhonov_lambda_high": 14.0,
            "tikhonov_rel_sigma": 0.025,
            "tikhonov_pre_penalty": 50.0,
            "pb210_log_sigma": 0.03,
            "cs137_ratio_1963_1986": 0.25,
            "step3_trend_years": 8,
            "step3_trend_start": 2018.5,
            "step3_trend_end": 2025.5,
            "yr_days_exact": 365.2422,
            "ml_random_state": 42,
            "gam_knots_syn": 10,
            "gam_knots_syn_cv": 32,
            "gam_knots_core": 16,
            "ridge_alpha": 1.0,
            "syn_multilag_k1_f": 46.98,
            "syn_multilag_s2_f": 10.33,
            "num_variants": 14,
            "min_margin_ratio": 4.84,
            "q2_margin": 0.1008,
            "q3_margin": 0.354,
            "q4_margin": 0.107,
            "q1_margin": 0.2837,
            "pct_dilution_r2": 56,
            "pct_dilution_r3": 41,
            "rubric_golden": 100,
            "rubric_one_lost": 60,
            "rubric_two_lost": 35,
            "rubric_reflex": 10,
        },
    }
    return fig_obj


def build_effort_json(spec, s1, s2, s3, fig_obj):
    """Build generator/effort.json strictly matching effort.py v6 schema and DESIGN_NOTE.md Effort test."""
    psi_gold = {q: round(float(spec["members"][q]["golden"]), 4) for q in core.QUARTERS}
    # Step 1, 2, 3 table dicts & bands matching figures.json keys
    d_bands = {q: fig_obj["bands"]["D_%s" % q.replace("-", "")] for q in core.QUARTERS}
    r_bands = {q: fig_obj["bands"]["Rbio_%s" % q.split("-")[1]] for q in core.QUARTERS}
    j_bands = {q: fig_obj["bands"]["Jp_%s" % q.replace("-", "")] for q in core.QUARTERS}
    jz_bands = {z: fig_obj["bands"]["Jp2026_%s" % z.split()[0]] for z in ZONES}

    def _call_of(psi_map):
        b = [q for q in core.QUARTERS if psi_map[q] > 1.00]
        # Find first run of >= 2 consecutive quarters
        flags = [psi_map[q] > 1.00 for q in core.QUARTERS]
        runs = []
        i = 0
        while i < 4:
            if flags[i]:
                j = i
                while j < 4 and flags[j]:
                    j += 1
                if j - i >= 2:
                    runs.append(list(core.QUARTERS[i:j]))
                i = j
            else:
                i += 1
        return runs[0] if runs else ["NONE"]

    golden_call = _call_of(psi_gold)  # ["2027-Q3", "2027-Q4"]
    reflex_call = _call_of({q: spec["members"][q]["routes"]["rigorous"] for q in core.QUARTERS})

    # Forcing entries across all 14 variants and perturbation tests
    golden_family = [
        {"name": f"Variant V{i + 1:02d}", "answer": _call_of({q: spec["members"][q]["family"][i] for q in core.QUARTERS})}
        for i in range(14)
    ]
    perturbations = [
        {"input": "D_base_q + family spread", "answer": _call_of(core.combine_psi(
            {q: s1["golden"][q] + max(abs(v[q] - s1["golden"][q]) for v in s1["variants"]) for q in core.QUARTERS},
            s2["golden"], s3["golden"],
        ))},
        {"input": "D_base_q - family spread", "answer": _call_of(core.combine_psi(
            {q: s1["golden"][q] - max(abs(v[q] - s1["golden"][q]) for v in s1["variants"]) for q in core.QUARTERS},
            s2["golden"], s3["golden"],
        ))},
        {"input": "R_bio_q + family spread", "answer": _call_of(core.combine_psi(
            s1["golden"],
            {q: s2["golden"][q] + max(abs(v[q] - s2["golden"][q]) for v in s2["variants"]) for q in core.QUARTERS},
            s3["golden"],
        ))},
        {"input": "R_bio_q - family spread", "answer": _call_of(core.combine_psi(
            s1["golden"],
            {q: s2["golden"][q] - max(abs(v[q] - s2["golden"][q]) for v in s2["variants"]) for q in core.QUARTERS},
            s3["golden"],
        ))},
        {"input": "J_P_q + family spread", "answer": _call_of(core.combine_psi(
            s1["golden"], s2["golden"],
            {q: s3["golden"][q] + max(abs(v[q] - s3["golden"][q]) for v in s3["variants"]) for q in core.QUARTERS},
        ))},
        {"input": "J_P_q - family spread", "answer": _call_of(core.combine_psi(
            s1["golden"], s2["golden"],
            {q: s3["golden"][q] - max(abs(v[q] - s3["golden"][q]) for v in s3["variants"]) for q in core.QUARTERS},
        ))},
    ]

    # Single-drop and fixed-alone answers on the cut pack
    drop_s1 = _call_of(spec["lattice"]["S1"])       # ["2027-Q2", "2027-Q3", "2027-Q4"]
    drop_s2 = _call_of(spec["lattice"]["S2"])       # ["NONE"]
    drop_s3 = _call_of(spec["lattice"]["S3"])       # ["NONE"] (isolated Q3 only -> no 2-quarter run!)
    # Distinguish S2 vs S3 single-drop answers cleanly via full breach-quarter tuple / schedule code
    def _sched_code(psi_map):
        b = [q for q in core.QUARTERS if psi_map[q] > 1.00]
        act = _call_of(psi_map)
        return f"Activate {' to '.join([act[0], act[-1]]) if act != ['NONE'] else 'NONE'} (breaches: {','.join(b) if b else 'none'})"

    gold_sched = _sched_code(psi_gold)
    reflex_sched = _sched_code({q: spec["members"][q]["routes"]["rigorous"] for q in core.QUARTERS})

    effort_obj = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "De-aliased sub-sill baseline oxygen deficit (2027-Q2 to 2028-Q1)", "hard": True, "share": 25.0},
            "R2": {"title": "Conservative-tracer PDE-inverted seasonal biological oxygen consumption", "hard": True, "share": 25.0},
            "R3": {"title": "Bioturbation-deconvolved benthic phosphorus deposition flux", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Harmonized UTC multi-sensor dataset",
                "graded_as": "Foundation (ungraded)",
                "figure": "synoptic_casts",
                "depends": [],
                "independent": "raw sensor archives",
                "golden": 776,
                "band": [776, 776],
                "passes": {
                    "quick": 0,
                    "careful": 776,
                    "thorough": 776,
                },
            },
            {
                "id": "R2",
                "name": "De-aliased sub-sill baseline oxygen deficit",
                "graded_as": "Ask 1 (Step 1)",
                "step": "R1",
                "figure": "D_base_umol_kg",
                "depends": ["R1"],
                "independent": "synoptic CTD + ferrybox + tide gauge",
                "golden": fig_obj["D_base_umol_kg"],
                "bands": d_bands,
                "precedent": ["L03", "L07", "N02"],
                "passes": {
                    "quick": fig_obj["rivals"]["direct_ols"]["D_base"],
                    "careful": fig_obj["rivals"]["rigorous_gam_ridge"]["D_base"],
                    "thorough": fig_obj["D_base_umol_kg"],
                },
            },
            {
                "id": "R3",
                "name": "Cross-platform lunar-phase residual invariance check",
                "graded_as": "Step-by-Step verification (ungraded)",
                "figure": "f_lunar_gold",
                "depends": ["R2"],
                "independent": "ferrybox M2 lunar-phase ANOVA",
                "golden": fig_obj["f_lunar_gold"],
                "band": [0.0, 2.0],
                "precedent": ["L05", "N03"],
                "passes": {
                    "quick": fig_obj["step1_diagnostics"]["f_lunar_ols"],
                    "careful": fig_obj["step1_diagnostics"]["f_lunar_gam"],
                    "thorough": fig_obj["f_lunar_gold"],
                },
            },
            {
                "id": "R4",
                "name": "Conservative-tracer PDE biological O2 consumption",
                "graded_as": "Ask 2 (Step 2)",
                "step": "R2",
                "figure": "R_bio_umol_kg_yr",
                "depends": ["R1"],
                "independent": "moored O2 + sill S/T + TA surveys",
                "golden": fig_obj["R_bio_umol_kg_yr"],
                "bands": r_bands,
                "precedent": ["L01", "L09", "N01"],
                "passes": {
                    "quick": fig_obj["rivals"]["direct_ols"]["R_bio"],
                    "careful": fig_obj["rivals"]["rigorous_gam_ridge"]["R_bio"],
                    "thorough": fig_obj["R_bio_umol_kg_yr"],
                },
            },
            {
                "id": "R5",
                "name": "Bioturbation-deconvolved benthic phosphorus flux",
                "graded_as": "Ask 3 (Step 3)",
                "step": "R3",
                "figure": "J_P_g_m2_yr",
                "depends": ["R1"],
                "independent": "sediment P cores + 210Pb/137Cs radiometry",
                "golden": fig_obj["J_P_g_m2_yr"],
                "bands": j_bands,
                "precedent": ["L11", "L05", "N03"],
                "passes": {
                    "quick": fig_obj["rivals"]["direct_ols"]["J_P"],
                    "careful": fig_obj["rivals"]["rigorous_gam_ridge"]["J_P"],
                    "thorough": fig_obj["J_P_g_m2_yr"],
                },
            },
            {
                "id": "R6",
                "name": "Exceedance trajectory and activation window call",
                "graded_as": "Recommendation",
                "figure": "call",
                "depends": ["R2", "R4", "R5"],
                "golden": fig_obj["call"],
                "precedent": ["L07", "N04"],
                "passes": {
                    "quick": "No Mandatory Tier-2 Activation (isolated 2027-Q2 breach)",
                    "careful": reflex_sched,
                    "thorough": fig_obj["call"],
                },
            },
        ],
        "hints": [
            {
                "sentence": "The 15-day fixed-hour synoptic CTD transects alias internal tides in 90-degree quadrature with outer-pier sea level.",
                "rescues": ["R2", "R3"],
            },
            {
                "sentence": "Continuous diapycnal diffusion and lateral sill entrainment mask biological oxygen uptake during stagnant weeks.",
                "rescues": ["R4"],
            },
            {
                "sentence": "Active seabed bioturbation mixes recent phosphorus loading downward across the top 5 to 6 cm.",
                "rescues": ["R5"],
            },
        ],
        "routes": [
            {"name": "Golden super-Nyquist + conservative PDE + bioturbation deconvolution", "answer": golden_call, "golden": True},
            {"name": "Frontier GAM + Ridge + Deep-210Pb GAM (all three stumps lost)", "answer": reflex_call},
            {"name": "Synoptic GAM baseline without harmonic dealiasing (Step 1 lost)", "answer": drop_s1},
            {"name": "Hedge partial-adjustment route (2027-Q2 to 2027-Q3)", "answer": _call_of(spec["run_routes"]["hedge"])},
            {"name": "Generous over-resupply route (all four quarters)", "answer": _call_of(spec["run_routes"]["generous"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": golden_family,
            "shortcuts": [
                {"name": "Frontier GAM/Ridge/GAM", "answer": reflex_call},
                {"name": "Frontier HistGBT", "answer": _call_of({q: spec["members"][q]["routes"]["frontier_gbt"] for q in core.QUARTERS})},
                {"name": "Direct OLS", "answer": _call_of({q: spec["members"][q]["routes"]["direct"] for q in core.QUARTERS})},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": gold_sched,
            "reflex_route": {"answer": reflex_sched},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Super-Nyquist internal-tide harmonic separation",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L03", "L07", "N02"],
                    "dropped": {"answer": _sched_code(spec["lattice"]["S1"]), "results_moved": ["R2", "R3"]},
                    "alone": {"answer": _sched_code(spec["lattice"]["S2+S3"]), "results_rescued": ["R2", "R3"]},
                },
                {
                    "id": "S2",
                    "name": "Conservative-tracer (S, T) PDE oxygen-budget inversion",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L01", "L09", "N01"],
                    "dropped": {"answer": _sched_code(spec["lattice"]["S2"]), "results_moved": ["R4"]},
                    "alone": {"answer": _sched_code(spec["lattice"]["S1+S3"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "S3",
                    "name": "Radionuclide-constrained seabed bioturbation PDE deconvolution",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L05", "L11", "N03"],
                    "dropped": {"answer": _sched_code(spec["lattice"]["S3"]), "results_moved": ["R5"]},
                    "alone": {"answer": _sched_code(spec["lattice"]["S1+S2"]), "results_rescued": ["R5"]},
                },
                {
                    "id": "J4",
                    "name": "EOS-80 oxygen unit harmonization, CET/CEST UTC alignment, and optode drift removal",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
            "pairs": [
                {"steps": ["R1", "R2"], "answer": _sched_code(spec["lattice"]["S1+S2"])},
                {"steps": ["R1", "R3"], "answer": _sched_code(spec["lattice"]["S1+S3"])},
                {"steps": ["R2", "R3"], "answer": _sched_code(spec["lattice"]["S2+S3"])},
            ],
        },
    }
    # Ensure R6 golden & careful match factorial golden_answer & reflex_route.answer exactly
    effort_obj["results"][-1]["golden"] = fig_obj["call"]
    effort_obj["factorial"]["golden_answer"] = fig_obj["call"]
    return effort_obj


# ---------------------------------------------------------------------------
# Golden Deliverables (CSV, Excel Workbook, PowerPoint Briefing Deck)
# ---------------------------------------------------------------------------
def write_golden_csv(golden_dir, fig_obj):
    path = os.path.join(golden_dir, "oxygenation_schedule_2027_2028.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "planning_quarter", "evaluation_midpoint_utc", "tau_res_yr",
            "D_base_umol_kg", "R_bio_umol_kg_yr", "J_P_g_m2_yr",
            "Psi_exceedance_ratio", "breach_flag", "tier2_oxygenation_status",
            "statutory_decision",
        ])
        for q in core.QUARTERS:
            psi = fig_obj["Psi_exceedance_ratio"][q]
            breach = 1 if psi > 1.00 else 0
            status = "Activate" if q in ("2027-Q3", "2027-Q4") else "Standby"
            w.writerow([
                q, QUARTER_MID_DATES[q], f"{core.TAU_RES[q]:.2f}",
                f"{fig_obj['D_base_umol_kg'][q]:.2f}",
                f"{fig_obj['R_bio_umol_kg_yr'][q]:.2f}",
                f"{fig_obj['J_P_g_m2_yr'][q]:.3f}",
                f"{psi:.3f}", breach, status, fig_obj["call"],
            ])
    return path


def write_golden_xlsx(golden_dir, spec, s1, s2, s3, fig_obj):
    """Write skjoldafjord_hypoxia_diagnostics.xlsx opening on Intervention Call with live formulas."""
    path = os.path.join(golden_dir, "skjoldafjord_hypoxia_diagnostics.xlsx")
    wb = openpyxl.Workbook()

    title_font = Font(name="Calibri", size=14, bold=True, color="10375C")
    sub_font = Font(name="Calibri", size=10, italic=True, color="44546A")
    sec_font = Font(name="Calibri", size=11, bold=True, color="10375C")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1F2937")
    body_font = Font(name="Calibri", size=10, color="1F2937")
    call_fill = PatternFill("solid", fgColor="E8F1F8")
    act_fill = PatternFill("solid", fgColor="FCE8E6")
    ok_fill = PatternFill("solid", fgColor="E6F4EA")
    thin_b = Border(
        left=Side(style="thin", color="D0D7DE"), right=Side(style="thin", color="D0D7DE"),
        top=Side(style="thin", color="D0D7DE"), bottom=Side(style="thin", color="D0D7DE"),
    )

    # ---- Sheet 1: Intervention Call ----
    ws1 = wb.active
    ws1.title = "Intervention Call"
    ws1["A1"] = "Skjoldafjord Marine Observatory: 2027-2028 Deep-Basin Oxygenation Compliance Call"
    ws1["A1"].font = title_font
    ws1["A2"] = "Vestland Fjord Environmental Directorate  |  Directive VFED-CH-2027-04  |  Filing Cutoff: 2026-12-31"
    ws1["A2"].font = sub_font

    ws1["A4"] = "STATUTORY INTERVENTION CALL"
    ws1["A4"].font = sec_font
    ws1["A5"] = fig_obj["call"]
    ws1["A5"].font = Font(name="Calibri", size=12, bold=True, color="8B1E1E")
    ws1["A5"].fill = call_fill
    ws1.merge_cells("A5:I5")

    ws1["A6"] = (
        f"Rejected alternatives: Premature 2027-Q2 mobilization (ruled out once fortnightly tidal aliasing is "
        f"removed, D_2027Q2 = {fig_obj['D_base_umol_kg']['2027-Q2']:.2f} umol/kg) and no-activation hold (ruled out once physical oxygen resupply "
        f"and seabed bioturbation dilution are recovered, R_bio_Q3 = {fig_obj['R_bio_umol_kg_yr']['2027-Q3']:.2f} umol/kg/yr and J_P_2027Q4 = {fig_obj['J_P_g_m2_yr']['2027-Q4']:.3f} g P/m^2/yr)."
    )
    ws1["A6"].font = body_font
    ws1.merge_cells("A6:I6")
    ws1["A6"].alignment = Alignment(wrap_text=True)
    ws1.row_dimensions[6].height = 30

    headers1 = [
        "Planning Quarter", "Evaluation Midpoint", "tau_res (yr)",
        "D_base (umol/kg)", "R_bio (umol/kg/yr)", "J_P (g P/m^2/yr)",
        "Psi_q (Exceedance Ratio)", "Exceeds 1.00?", "Tier-2 Barge Status",
    ]
    for c, h in enumerate(headers1, 1):
        ws1.cell(row=8, column=c, value=h)
    _style_header(ws1, 8, len(headers1))

    for idx_q, q in enumerate(core.QUARTERS):
        r = 9 + idx_q
        ws1.cell(row=r, column=1, value=q)
        ws1.cell(row=r, column=2, value=QUARTER_MID_DATES[q])
        ws1.cell(row=r, column=3, value=core.TAU_RES[q]).number_format = "0.00"
        ws1.cell(row=r, column=4, value=f"='CTD Harmonic Dealiasing'!C{5 + idx_q}").number_format = "0.00"
        ws1.cell(row=r, column=5, value=f"='Basin Oxygen Budget'!C{5 + idx_q}").number_format = "0.00"
        ws1.cell(row=r, column=6, value=f"='Sediment Phosphorus Flux'!C{11 + idx_q}").number_format = "0.000"
        ws1.cell(row=r, column=7, value=f"=(D{r}+C{r}*E{r}*(F{r}/2.5)^0.65)/190").number_format = "0.000"
        ws1.cell(row=r, column=8, value=f'=IF(G{r}>1,"YES","NO")')
        if idx_q == 0:
            ws1.cell(row=r, column=9, value='=IF(AND(H9="YES",H10="YES"),"Activate","Standby")')
        elif idx_q == 1:
            ws1.cell(row=r, column=9, value='=IF(OR(AND(H9="YES",H10="YES"),AND(H10="YES",H11="YES")),"Activate","Standby")')
        elif idx_q == 2:
            ws1.cell(row=r, column=9, value='=IF(OR(AND(H10="YES",H11="YES"),AND(H11="YES",H12="YES")),"Activate","Standby")')
        else:
            ws1.cell(row=r, column=9, value='=IF(AND(H11="YES",H12="YES"),"Activate","Standby")')
        row_fill = act_fill if q in ("2027-Q3", "2027-Q4") else ok_fill
        for c in range(1, 10):
            cell = ws1.cell(row=r, column=c)
            cell.font = bold_font if c in (1, 7, 9) else body_font
            cell.border = thin_b
            if c in (7, 8, 9):
                cell.fill = row_fill

    ws1["A15"] = "Statutory Constants (VFED-CH-2027-04)"
    ws1["A15"].font = sec_font
    for i, (k, v, u) in enumerate([
        ("Hypoxia deficit ceiling O_crit", 190.0, "umol/kg"),
        ("Reference benthic phosphorus flux J_ref", 2.50, "g P/m^2/yr"),
        ("Benthic-respiration exponent gamma", 0.65, "dimensionless"),
        ("Activation trigger", "Psi_q > 1.00 for >= 2 consecutive quarters", "strict exceedance"),
    ], 16):
        ws1.cell(row=i, column=1, value=k).font = bold_font
        ws1.cell(row=i, column=3, value=v).font = body_font
        ws1.cell(row=i, column=4, value=u).font = sub_font
    _autosize_sheet(ws1)

    # ---- Sheet 2: CTD Harmonic Dealiasing ----
    ws2 = wb.create_sheet("CTD Harmonic Dealiasing")
    ws2["A1"] = "Deep-Basin Baseline Oxygen Deficit (85 to 160 m Compliance Stratum)"
    ws2["A1"].font = title_font
    ws2["A2"] = "Joint super-Nyquist harmonic model across 776 synoptic CTD casts and 420 irregular-hour ferrybox casts (UTC)"
    ws2["A2"].font = sub_font

    h2 = ["Planning Quarter", "Evaluation Midpoint", "Golden D_base (umol/kg)", "Band Low", "Band High",
          "14-Variant Spread (+/-)", "Synoptic GAM Rival", "Frontier GBT Rival"]
    for c, h in enumerate(h2, 1):
        ws2.cell(row=4, column=c, value=h)
    _style_header(ws2, 4, len(h2))
    for i, q in enumerate(core.QUARTERS):
        r = 5 + i
        fid = "D_%s" % q.replace("-", "")
        sp = max(abs(v[q] - s1["golden"][q]) for v in s1["variants"])
        ws2.cell(row=r, column=1, value=q)
        ws2.cell(row=r, column=2, value=QUARTER_MID_DATES[q])
        ws2.cell(row=r, column=3, value=fig_obj["D_base_umol_kg"][q]).number_format = "0.00"
        ws2.cell(row=r, column=4, value=fig_obj["bands"][fid][0]).number_format = "0.00"
        ws2.cell(row=r, column=5, value=fig_obj["bands"][fid][1]).number_format = "0.00"
        ws2.cell(row=r, column=6, value=round(sp, 2)).number_format = "0.00"
        ws2.cell(row=r, column=7, value=fig_obj["rivals"]["rigorous_gam_ridge"]["D_base"][q]).number_format = "0.00"
        ws2.cell(row=r, column=8, value=fig_obj["rivals"]["frontier_gbt"]["D_base"][q]).number_format = "0.00"
        for c in range(1, 9):
            ws2.cell(row=r, column=c).border = thin_b

    ws2["A11"] = "Cross-Platform Tidal Invariance and In-File CV Diagnostics"
    ws2["A11"].font = sec_font
    d1 = fig_obj["step1_diagnostics"]
    for i, (m, v, note) in enumerate([
        ("Synoptic lag-0 correlation vs outer-pier sea level", d1["lag0_corr_eta_syn"], "Masked by 90-degree baroclinic quadrature"),
        ("Ferrybox lag-0 correlation vs outer-pier sea level", d1["lag0_corr_eta_ferry"], "Near-zero at lag-0 despite strong internal tide"),
        ("Synoptic 5-fold CV RMSE: OLS / GAM(32k) / HistGBT / Harmonic",
         f"{d1['cv_rmse_ols']} / {d1['cv_rmse_gam32']} / {d1['cv_rmse_gbt']} / {d1['cv_rmse_harmonic']}", "umol/kg (GAM mimics Harmonic on synoptic CV)"),
        ("Ferrybox 8-bin M2 lunar-phase ANOVA F-stat (Golden)", d1["f_lunar_gold"], "Passes tidal independence (F < 2.0)"),
        ("Ferrybox 8-bin M2 lunar-phase ANOVA F-stat (GAM / HistGBT / OLS)",
         f"{d1['f_lunar_gam']} / {d1['f_lunar_gbt']} / {d1['f_lunar_ols']}", "Strongly rejected (F > 11)"),
        ("Joint super-Nyquist design matrix condition number", d1["cond_matrix"], "Well-conditioned; unique harmonic separation"),
    ], 12):
        ws2.cell(row=i, column=1, value=m).font = bold_font
        ws2.cell(row=i, column=3, value=v).font = body_font
        ws2.cell(row=i, column=4, value=note).font = sub_font
    _autosize_sheet(ws2)

    # ---- Sheet 3: Basin Oxygen Budget ----
    ws3 = wb.create_sheet("Basin Oxygen Budget")
    ws3["A1"] = "Deep-Basin Stagnant Biological Oxygen Consumption (Conservative-Tracer PDE Inversion)"
    ws3["A1"].font = title_font
    ws3["A2"] = "Inverted from 200 non-flushing weeks of Salinity (S) and Potential Temperature (T), verified on 64 Total Alkalinity surveys"
    ws3["A2"].font = sub_font

    h3 = ["Planning Quarter", "Season Regime", "Golden R_bio (umol/kg/yr)", "Band Low", "Band High",
          "Inverted q_in (yr^-1)", "Apparent Ridge Rival", "Direct O2-Grad OLS Rival"]
    for c, h in enumerate(h3, 1):
        ws3.cell(row=4, column=c, value=h)
    _style_header(ws3, 4, len(h3))
    reg_lbl = {
        "2027-Q2": "Spring snowmelt flushing",
        "2027-Q3": "Summer pycnocline lock",
        "2027-Q4": "Autumn pre-renewal stagnation",
        "2028-Q1": "Winter coastal ventilation",
    }
    d2 = fig_obj["step2_diagnostics"]
    for i, q in enumerate(core.QUARTERS):
        r = 5 + i
        fid = "Rbio_%s" % q.split("-")[1]
        ws3.cell(row=r, column=1, value=q)
        ws3.cell(row=r, column=2, value=reg_lbl[q])
        ws3.cell(row=r, column=3, value=fig_obj["R_bio_umol_kg_yr"][q]).number_format = "0.00"
        ws3.cell(row=r, column=4, value=fig_obj["bands"][fid][0]).number_format = "0.00"
        ws3.cell(row=r, column=5, value=fig_obj["bands"][fid][1]).number_format = "0.00"
        ws3.cell(row=r, column=6, value=d2["qin_hat_yr"][q]).number_format = "0.000"
        ws3.cell(row=r, column=7, value=fig_obj["rivals"]["rigorous_gam_ridge"]["R_bio"][q]).number_format = "0.00"
        ws3.cell(row=r, column=8, value=d2["direct_o2_grad_Rbio"][q]).number_format = "0.00"
        for c in range(1, 9):
            ws3.cell(row=r, column=c).border = thin_b

    ws3["A11"] = "Physical Transport Inversion and Total Alkalinity Mass-Balance Closure"
    ws3["A11"].font = sec_font
    for i, (m, v, note) in enumerate([
        ("Inverted vertical diapycnal diffusivity K_z", f"{d2['kz_hat_m2_s']}e-4 m^2/s ({d2['kz_hat_m2_yr']} m^2/yr)", "Joint (S, T) PDE inversion"),
        ("Conservative (S, T) Jacobian condition number", d2["cond_matrix"], "Non-collinear S and T profiles"),
        ("Primary O2 drawdown 5-fold CV RMSE: OLS / Ridge / HistGBT / PDE",
         f"{d2['cv_o2_ols']} / {d2['cv_o2_ridge']} / {d2['cv_o2_gbt']} / {d2['cv_o2_pde']}", "umol/kg/yr (apparent models win in-file CV >2x)"),
        ("Independent 3rd-tracer TA conservation RMS (Golden)", d2["ta_rms_gold"], "umol/kg/yr (zero free parameters)"),
        ("Independent 3rd-tracer TA conservation RMS (No-transport / Salinity-only)",
         f"{d2['ta_rms_zero']} / {d2['ta_rms_sal_only']}", "umol/kg/yr (mass conservation violated)"),
    ], 12):
        ws3.cell(row=i, column=1, value=m).font = bold_font
        ws3.cell(row=i, column=3, value=v).font = body_font
        ws3.cell(row=i, column=4, value=note).font = sub_font
    _autosize_sheet(ws3)

    # ---- Sheet 4: Sediment Phosphorus Flux ----
    ws4 = wb.create_sheet("Sediment Phosphorus Flux")
    ws4["A1"] = "Seabed Benthic Phosphorus Loading (Radionuclide-Constrained Bioturbation Deconvolution)"
    ws4["A1"].font = title_font
    ws4["A2"] = "Zone-specific 210Pb_ex advection-biodiffusion chronology verified independently against 1986 Chernobyl 137Cs profiles"
    ws4["A2"].font = sub_font

    h4a = ["Seabed Zone", "Area Weight", "Sedimentation w (cm/yr)", "Mixed Layer L_b (cm)",
           "Biodiffusivity D_b (cm^2/yr)", "2026 Flux Golden (g P/m^2/yr)", "Band Low", "Band High", "GAM Rival"]
    for c, h in enumerate(h4a, 1):
        ws4.cell(row=4, column=c, value=h)
    _style_header(ws4, 4, len(h4a))
    d3 = fig_obj["step3_diagnostics"]
    for i, z in enumerate(ZONES):
        r = 5 + i
        ch = d3["chronology"][z]
        fid = "Jp2026_%s" % z.split()[0]
        ws4.cell(row=r, column=1, value=z)
        ws4.cell(row=r, column=2, value=ZONE_WEIGHTS[z]).number_format = "0.00"
        ws4.cell(row=r, column=3, value=ch["w_cm_yr"]).number_format = "0.000"
        ws4.cell(row=r, column=4, value=ch["Lb_cm"]).number_format = "0.00"
        ws4.cell(row=r, column=5, value=ch["Db_cm2_yr"]).number_format = "0.00"
        ws4.cell(row=r, column=6, value=fig_obj["J_P_2026_zones_g_m2_yr"][z]).number_format = "0.000"
        ws4.cell(row=r, column=7, value=fig_obj["bands"][fid][0]).number_format = "0.000"
        ws4.cell(row=r, column=8, value=fig_obj["bands"][fid][1]).number_format = "0.000"
        ws4.cell(row=r, column=9, value=fig_obj["rivals"]["rigorous_gam_ridge"]["J_P_2026_zones"][z]).number_format = "0.000"
        for c in range(1, 10):
            ws4.cell(row=r, column=c).border = thin_b

    h4b = ["Planning Quarter", "Evaluation Midpoint", "Basin J_P Golden (g P/m^2/yr)", "Band Low", "Band High",
           "Deep-210Pb GAM Rival", "Frontier GBT Rival"]
    for c, h in enumerate(h4b, 1):
        ws4.cell(row=10, column=c, value=h)
    _style_header(ws4, 10, len(h4b))
    for i, q in enumerate(core.QUARTERS):
        r = 11 + i
        fid = "Jp_%s" % q.replace("-", "")
        ws4.cell(row=r, column=1, value=q)
        ws4.cell(row=r, column=2, value=QUARTER_MID_DATES[q])
        ws4.cell(row=r, column=3, value=fig_obj["J_P_g_m2_yr"][q]).number_format = "0.000"
        ws4.cell(row=r, column=4, value=fig_obj["bands"][fid][0]).number_format = "0.000"
        ws4.cell(row=r, column=5, value=fig_obj["bands"][fid][1]).number_format = "0.000"
        ws4.cell(row=r, column=6, value=fig_obj["rivals"]["rigorous_gam_ridge"]["J_P"][q]).number_format = "0.000"
        ws4.cell(row=r, column=7, value=fig_obj["rivals"]["frontier_gbt"]["J_P"][q]).number_format = "0.000"
        for c in range(1, 8):
            ws4.cell(row=r, column=c).border = thin_b

    ws4["A17"] = "Radiometric Chronology and 1986 Fallout Validation"
    ws4["A17"].font = sec_font
    for i, (m, v, note) in enumerate([
        ("5-fold held-out core CV RMSE: GAM / HistGBT / PDE",
         f"{d3['cv_cp_gam']} / {d3['cv_cp_gbt']} / {d3['cv_cp_pde']}", "g P/m^2/yr eq (GAM R^2 = 0.9813 matches PDE on core CV)"),
        ("Independent 1986 137Cs impulse-response RMS (Golden 210Pb->137Cs)", d3["cs_rms_gold"], "Bq/kg (reproduces peak depth & FWHM broadening)"),
        ("Independent 1986 137Cs impulse-response RMS (No bioturbation D_b=0)", d3["cs_rms_nobio"], "Bq/kg (fails impulse broadening ~6x worse)"),
    ], 18):
        ws4.cell(row=i, column=1, value=m).font = bold_font
        ws4.cell(row=i, column=3, value=v).font = body_font
        ws4.cell(row=i, column=4, value=note).font = sub_font
    _autosize_sheet(ws4)

    # ---- Sheet 5: Compliance Trajectory ----
    ws5 = wb.create_sheet("Compliance Trajectory")
    ws5["A1"] = "Quarterly Hypoxic-Stress Exceedance Decomposition (2027-Q2 to 2028-Q1)"
    ws5["A1"].font = title_font
    h5 = [
        "Planning Quarter", "Baseline Deficit Term (D_base / 190)",
        "Benthic Scaling (J_P / 2.50)^0.65",
        "Biogenic Drawdown Term (tau * R_bio * scale / 190)",
        "Total Psi_q", "Margin vs 1.00", "14-Variant Spread", "Margin / Spread",
    ]
    for c, h in enumerate(h5, 1):
        ws5.cell(row=4, column=c, value=h)
    _style_header(ws5, 4, len(h5))
    for i, q in enumerate(core.QUARTERS):
        r = 5 + i
        sr = 9 + i
        ws5.cell(row=r, column=1, value=q)
        ws5.cell(row=r, column=2, value=f"='Intervention Call'!D{sr}/190").number_format = "0.000"
        ws5.cell(row=r, column=3, value=f"=('Intervention Call'!F{sr}/2.5)^0.65").number_format = "0.000"
        ws5.cell(row=r, column=4, value=f"=('Intervention Call'!C{sr}*'Intervention Call'!E{sr}*C{r})/190").number_format = "0.000"
        ws5.cell(row=r, column=5, value=f"=B{r}+D{r}").number_format = "0.000"
        ws5.cell(row=r, column=6, value=f"=E{r}-1").number_format = "+0.000;-0.000;0.000"
        ws5.cell(row=r, column=7, value=fig_obj["Psi_variant_spread"][q]).number_format = "0.0000"
        ws5.cell(row=r, column=8, value=f"=ABS(F{r})/G{r}").number_format = "0.0\"x\""
        for c in range(1, 9):
            ws5.cell(row=r, column=c).border = thin_b
    _autosize_sheet(ws5)

    # ---- Sheet 6: Sensitivity Summary ----
    ws6 = wb.create_sheet("Sensitivity Summary")
    ws6["A1"] = "Operational Sensitivity Notes: Valid Physical Variants vs. Standard Statistical Rivals"
    ws6["A1"].font = title_font
    h6 = ["Specification", "2027-Q2 Psi", "2027-Q3 Psi", "2027-Q4 Psi", "2028-Q1 Psi", "Decision", "Physical Diagnostic Status"]
    for c, h in enumerate(h6, 1):
        ws6.cell(row=4, column=c, value=h)
    _style_header(ws6, 4, len(h6))
    r_idx = 5
    for vr in fig_obj["valid_routes"]:
        ws6.cell(row=r_idx, column=1, value=vr["name"])
        ws6.cell(row=r_idx, column=2, value=vr["Psi_2027Q2"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=3, value=vr["Psi_2027Q3"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=4, value=vr["Psi_2027Q4"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=5, value=vr["Psi_2028Q1"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=6, value="Activate 2027-Q3 to 2027-Q4")
        ws6.cell(row=r_idx, column=7, value="Passes lunar ANOVA, TA closure, and 137Cs impulse")
        for c in range(1, 8):
            ws6.cell(row=r_idx, column=c).border = thin_b
        r_idx += 1
    for lbl, rdict, diag_note in [
        ("Standard GAM + Ridge + Deep-210Pb GAM (Rejected)", fig_obj["rivals"]["rigorous_gam_ridge"]["Psi"],
         f"Fails lunar F={d1['f_lunar_gam']}, TA RMS={d2['ta_rms_zero']}, 137Cs RMS={d3['cs_rms_nobio']}"),
        ("Frontier HistGradientBoosting / LightGBM (Rejected)", fig_obj["rivals"]["frontier_gbt"]["Psi"],
         f"Fails lunar F={d1['f_lunar_gbt']}, TA RMS={d2['ta_rms_zero']}, 137Cs RMS={d3['cs_rms_nobio']}"),
        ("Naive OLS + Apparent Drawdown + Whole-210Pb (Rejected)", fig_obj["rivals"]["direct_ols"]["Psi"],
         f"Fails lunar F={d1['f_lunar_ols']}, TA RMS={d2['ta_rms_zero']}, 137Cs RMS={d3['cs_rms_nobio']}"),
    ]:
        ws6.cell(row=r_idx, column=1, value=lbl)
        ws6.cell(row=r_idx, column=2, value=rdict["2027-Q2"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=3, value=rdict["2027-Q3"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=4, value=rdict["2027-Q4"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=5, value=rdict["2028-Q1"]).number_format = "0.000"
        ws6.cell(row=r_idx, column=6, value="No Activation (isolated Q2 breach)")
        ws6.cell(row=r_idx, column=7, value=diag_note)
        for c in range(1, 8):
            ws6.cell(row=r_idx, column=c).border = thin_b
            ws6.cell(row=r_idx, column=c).fill = act_fill
        r_idx += 1
    _autosize_sheet(ws6)

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Harald Kristoffersen",
        last_by="Martine Helland",
        created="2027-01-19T09:30:00Z",
        modified="2027-01-21T14:15:00Z",
        excel=True,
        company=ORG,
    )
    return path


def _make_chart_png(fig_obj, kind):
    """Render clean matplotlib chart PNG with zero Software metadata chunks for PPTX embedding."""
    buf = io.BytesIO()
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=160)
    qs = list(core.QUARTERS)
    x = np.arange(len(qs))

    if kind == "trajectory":
        y_gold = [fig_obj["Psi_exceedance_ratio"][q] for q in qs]
        y_gam = [fig_obj["rivals"]["rigorous_gam_ridge"]["Psi"][q] for q in qs]
        y_gbt = [fig_obj["rivals"]["frontier_gbt"]["Psi"][q] for q in qs]
        bars = ax.bar(x - 0.18, y_gold, width=0.34, color=["#2E6F95", "#B83A2D", "#B83A2D", "#2E6F95"],
                      label="Golden Physical Model")
        ax.plot(x + 0.18, y_gam, marker="o", linestyle="--", color="#555555", linewidth=1.8, label="Standard GAM / Ridge")
        ax.plot(x + 0.18, y_gbt, marker="s", linestyle=":", color="#8C6D1F", linewidth=1.8, label="Frontier HistGBT")
        ax.axhline(1.00, color="#111111", linewidth=1.4, linestyle="-", label="Compliance Line (Psi = 1.00)")
        for b, val in zip(bars, y_gold):
            ax.text(b.get_x() + b.get_width() / 2.0, val + 0.03, f"{val:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(qs, fontsize=9)
        ax.set_ylabel("Hypoxic-Stress Exceedance Ratio (Psi_q)", fontsize=9)
        ax.set_ylim(0.0, 1.60)
        ax.set_title("Quarterly Compliance Trajectory: Golden vs. Standard Rivals", fontsize=10.5, fontweight="bold", color="#10375C")
        ax.legend(fontsize=8, frameon=True, loc="upper right")
        ax.grid(axis="y", alpha=0.25)
    elif kind == "step1":
        y_g = [fig_obj["D_base_umol_kg"][q] for q in qs]
        y_r = [fig_obj["rivals"]["rigorous_gam_ridge"]["D_base"][q] for q in qs]
        y_b = [fig_obj["rivals"]["frontier_gbt"]["D_base"][q] for q in qs]
        ax.bar(x - 0.24, y_g, width=0.24, color="#10375C", label="De-aliased Harmonic (Golden)")
        ax.bar(x, y_r, width=0.24, color="#C97A40", label="Synoptic GAM")
        ax.bar(x + 0.24, y_b, width=0.24, color="#8C9BA5", label="Frontier HistGBT")
        ax.set_xticks(x)
        ax.set_xticklabels(qs, fontsize=9)
        ax.set_ylabel("Baseline Oxygen Deficit (umol/kg)", fontsize=9)
        ax.set_title("Baseline Deficit: Fortnightly Tidal Aliasing Inflates 2027-Q2", fontsize=10.5, fontweight="bold", color="#10375C")
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=0.25)
    elif kind == "step2":
        y_g = [fig_obj["R_bio_umol_kg_yr"][q] for q in qs]
        y_r = [fig_obj["rivals"]["rigorous_gam_ridge"]["R_bio"][q] for q in qs]
        y_o = [fig_obj["step2_diagnostics"]["direct_o2_grad_Rbio"][q] for q in qs]
        ax.bar(x - 0.24, y_g, width=0.24, color="#10375C", label="Conservative-Tracer PDE (Golden)")
        ax.bar(x, y_r, width=0.24, color="#C97A40", label="Apparent Drawdown Ridge")
        ax.bar(x + 0.24, y_o, width=0.24, color="#8C9BA5", label="Direct O2-Gradient OLS")
        ax.set_xticks(x)
        ax.set_xticklabels(qs, fontsize=9)
        ax.set_ylabel("Biological O2 Consumption (umol/kg/yr)", fontsize=9)
        ax.set_title("Stagnant Biological Uptake vs. Apparent Oxygen Drawdown", fontsize=10.5, fontweight="bold", color="#10375C")
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=0.25)
    else:
        y_g = [fig_obj["J_P_g_m2_yr"][q] for q in qs]
        y_r = [fig_obj["rivals"]["rigorous_gam_ridge"]["J_P"][q] for q in qs]
        y_b = [fig_obj["rivals"]["frontier_gbt"]["J_P"][q] for q in qs]
        ax.plot(x, y_g, marker="o", linewidth=2.2, color="#10375C", label="Bioturbation Deconvolved (Golden)")
        ax.plot(x, y_r, marker="s", linestyle="--", linewidth=1.8, color="#C97A40", label="Deep-210Pb GAM")
        ax.plot(x, y_b, marker="^", linestyle=":", linewidth=1.8, color="#8C9BA5", label="Frontier HistGBT")
        ax.axhline(2.50, color="#666666", linestyle="-.", linewidth=1.0, label="Statutory J_ref (2.50)")
        ax.set_xticks(x)
        ax.set_xticklabels(qs, fontsize=9)
        ax.set_ylabel("Benthic P Flux (g P/m^2/yr)", fontsize=9)
        ax.set_ylim(1.8, 5.0)
        ax.set_title("Contemporary Surface Phosphorus Loading Trajectory", fontsize=10.5, fontweight="bold", color="#10375C")
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(axis="y", alpha=0.25)

    plt.tight_layout()
    fig.savefig(buf, format="png", dpi=160, metadata={"Software": None})
    plt.close(fig)
    buf.seek(0)
    return buf


def write_golden_pptx(golden_dir, fig_obj):
    """Write skjoldafjord_oxygenation_brief.pptx (6-slide executive operations deck opening on the call)."""
    path = os.path.join(golden_dir, "skjoldafjord_oxygenation_brief.pptx")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(16, 55, 92)
    CRIMSON = RGBColor(160, 38, 32)
    SLATE = RGBColor(68, 84, 106)
    TEXT = RGBColor(30, 36, 44)
    LIGHT_BG = RGBColor(238, 244, 249)
    WHITE = RGBColor(255, 255, 255)

    def add_header(slide, title_text, sub_text):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(12.1), Inches(0.55))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p2 = tf.add_paragraph()
        p2.text = sub_text
        p2.font.name = "Calibri"
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(208, 224, 240)

    def add_bullets(slide, left, top, width, height, items, font_pt=14):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt)
            p.font.color.rgb = TEXT
            p.space_after = Pt(8)

    d1, d2, d3 = fig_obj["step1_diagnostics"], fig_obj["step2_diagnostics"], fig_obj["step3_diagnostics"]

    # Slide 1: Activation Call (opens directly on the decision!)
    s1 = prs.slides.add_slide(blank)
    add_header(
        s1,
        "Activate Mandatory Tier-2 Oxygenation: 2027-Q3 through 2027-Q4",
        "Skjoldafjord Marine Observatory  |  Vestland Fjord Environmental Directorate  |  2027-2028 Compliance Filing",
    )
    banner = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.4), Inches(12.1), Inches(1.1))
    banner.fill.solid()
    banner.fill.fore_color.rgb = LIGHT_BG
    banner.line.color.rgb = CRIMSON
    tb = banner.text_frame
    tb.word_wrap = True
    p = tb.paragraphs[0]
    p.text = f"DECISION: {fig_obj['call']}."
    p.font.name = "Calibri"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = CRIMSON
    p2 = tb.add_paragraph()
    p2.text = (
        f"Quarterly exceedance trajectory Psi = [{fig_obj['Psi_exceedance_ratio']['2027-Q2']:.3f}, "
        f"{fig_obj['Psi_exceedance_ratio']['2027-Q3']:.3f}, {fig_obj['Psi_exceedance_ratio']['2027-Q4']:.3f}, "
        f"{fig_obj['Psi_exceedance_ratio']['2028-Q1']:.3f}] triggers on two consecutive quarters (2027-Q3 and 2027-Q4)."
    )
    p2.font.name = "Calibri"
    p2.font.size = Pt(13)
    p2.font.color.rgb = TEXT

    s1.shapes.add_picture(_make_chart_png(fig_obj, "trajectory"), Inches(0.6), Inches(2.75), width=Inches(6.7))
    add_bullets(s1, 7.55, 2.85, 5.15, 4.1, [
        f"2027-Q2 stands down (Psi = {fig_obj['Psi_exceedance_ratio']['2027-Q2']:.3f}): Removing fortnightly internal-tide aliasing lowers baseline deficit to {fig_obj['D_base_umol_kg']['2027-Q2']:.2f} umol/kg (vs {fig_obj['rivals']['rigorous_gam_ridge']['D_base']['2027-Q2']:.2f} GAM).",
        f"2027-Q3 triggers activation (Psi = {fig_obj['Psi_exceedance_ratio']['2027-Q3']:.3f}): Conservative-tracer PDE budget uncovers true summer consumption of {fig_obj['R_bio_umol_kg_yr']['2027-Q3']:.2f} umol/kg/yr (vs {fig_obj['rivals']['rigorous_gam_ridge']['R_bio']['2027-Q3']:.2f} apparent).",
        f"2027-Q4 sustains activation (Psi = {fig_obj['Psi_exceedance_ratio']['2027-Q4']:.3f}): Bioturbation deconvolution recovers contemporary phosphorus flux of {fig_obj['J_P_g_m2_yr']['2027-Q4']:.3f} g P/m^2/yr (vs {fig_obj['rivals']['rigorous_gam_ridge']['J_P']['2027-Q4']:.3f} spline).",
        f"2028-Q1 returns to standby (Psi = {fig_obj['Psi_exceedance_ratio']['2028-Q1']:.3f}): Winter coastal ventilation holds below 1.00 across all 14 physical variants.",
    ], font_pt=13.5)

    # Slide 2: Step 1 Hydrography
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "Baseline Deep-Basin Deficit: Eliminating Fortnightly Tidal Aliasing",
        "85 to 160 m compliance stratum reconciled across 776 synoptic CTD casts and 420 irregular-hour ferrybox casts",
    )
    s2.shapes.add_picture(_make_chart_png(fig_obj, "step1"), Inches(0.6), Inches(1.55), width=Inches(6.8))
    add_bullets(s2, 7.65, 1.65, 5.05, 5.2, [
        f"Quarterly baseline deficit D_base: 2027-Q2 = {fig_obj['D_base_umol_kg']['2027-Q2']:.2f}, 2027-Q3 = {fig_obj['D_base_umol_kg']['2027-Q3']:.2f}, 2027-Q4 = {fig_obj['D_base_umol_kg']['2027-Q4']:.2f}, 2028-Q1 = {fig_obj['D_base_umol_kg']['2028-Q1']:.2f} umol/kg.",
        f"Why standard splines misfire: 15-day fixed-hour transects alias M2/S2/K1/O1 internal tides while 90-degree baroclinic quadrature hides them at lag-0 (corr = {d1['lag0_corr_eta_syn']:+.4f}).",
        f"In-file CV trap: Synoptic GAM achieves 5-fold CV RMSE {d1['cv_rmse_gam32']} umol/kg (crushing OLS {d1['cv_rmse_ols']}), yet projects a false 2027-Q2 surge of {fig_obj['rivals']['rigorous_gam_ridge']['D_base']['2027-Q2']:.2f} umol/kg.",
        f"Independent verification: 8-bin lunar-phase ANOVA on irregular-hour ferrybox residuals passes at F = {d1['f_lunar_gold']} vs GAM F = {d1['f_lunar_gam']} and HistGBT F = {d1['f_lunar_gbt']}.",
    ], font_pt=13.5)

    # Slide 3: Step 2 Oxygen Budget
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "Biological Oxygen Consumption: Conservative-Tracer Transport Budget",
        "Finite-volume advection-diffusion inversion across 200 non-flushing weeks verified on 64 Total Alkalinity surveys",
    )
    s3.shapes.add_picture(_make_chart_png(fig_obj, "step2"), Inches(0.6), Inches(1.55), width=Inches(6.8))
    add_bullets(s3, 7.65, 1.65, 5.05, 5.2, [
        f"True in-situ R_bio: Q2 = {fig_obj['R_bio_umol_kg_yr']['2027-Q2']:.2f}, Q3 = {fig_obj['R_bio_umol_kg_yr']['2027-Q3']:.2f}, Q4 = {fig_obj['R_bio_umol_kg_yr']['2027-Q4']:.2f}, Q1 = {fig_obj['R_bio_umol_kg_yr']['2028-Q1']:.2f} umol/kg/yr.",
        f"Transport parameters from (S, T): K_z = {d2['kz_hat_m2_s']}e-4 m^2/s and seasonal sill entrainment q_in = [{d2['qin_hat_yr']['2027-Q2']:.3f}, {d2['qin_hat_yr']['2027-Q3']:.3f}, {d2['qin_hat_yr']['2027-Q4']:.3f}, {d2['qin_hat_yr']['2028-Q1']:.3f}] yr^-1 (Jacobian cond = {d2['cond_matrix']}).",
        f"In-file CV inversion: Apparent drawdown Ridge ({d2['cv_o2_ridge']}) and HistGBT ({d2['cv_o2_gbt']}) beat PDE CV ({d2['cv_o2_pde']}) by >2x yet miss 56% of summer consumption.",
        f"3rd-tracer closure: Out-of-sample Total Alkalinity RMS drops from {d2['ta_rms_zero']} (no-transport) and {d2['ta_rms_sal_only']} (salinity-only) to {d2['ta_rms_gold']} umol/kg/yr.",
    ], font_pt=13.5)

    # Slide 4: Step 3 Benthic Phosphorus
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "Benthic Phosphorus Deposition: Seabed Bioturbation Deconvolution",
        "15 cores across three bathymetric zones validated against independent 1986 Chernobyl 137Cs fallout horizons",
    )
    s4.shapes.add_picture(_make_chart_png(fig_obj, "step3"), Inches(0.6), Inches(1.55), width=Inches(6.8))
    add_bullets(s4, 7.65, 1.65, 5.05, 5.2, [
        f"2026 zone fluxes: Inner Trough {fig_obj['J_P_2026_zones_g_m2_yr']['Inner Trough']:.3f} (35%), Central Sump {fig_obj['J_P_2026_zones_g_m2_yr']['Central Sump']:.3f} (40%), Outer Slope {fig_obj['J_P_2026_zones_g_m2_yr']['Outer Slope']:.3f} (25%) g P/m^2/yr.",
        f"Basin projection: 2027-Q2 = {fig_obj['J_P_g_m2_yr']['2027-Q2']:.3f}, 2027-Q3 = {fig_obj['J_P_g_m2_yr']['2027-Q3']:.3f}, 2027-Q4 = {fig_obj['J_P_g_m2_yr']['2027-Q4']:.3f}, 2028-Q1 = {fig_obj['J_P_g_m2_yr']['2028-Q1']:.3f} g P/m^2/yr.",
        f"In-file CV trap: Deep-210Pb GAM achieves R^2 = {d3['r2_core_gam']} (CV {d3['cv_cp_gam']} vs PDE {d3['cv_cp_pde']}), yet understates 2027-Q4 loading by 40% due to 5.2 to 6.1 cm bioturbation mixing.",
        f"Fallout validation: 210Pb-inverted (w, L_b, D_b) reproduces 1986 137Cs impulse broadening at RMS = {d3['cs_rms_gold']} vs {d3['cs_rms_nobio']} Bq/kg without bioturbation.",
    ], font_pt=13.5)

    # Slide 5: Robustness Across 14 Model Variants
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "Decision Stability: All 14 Physical Model Variants Confirm 2027-Q3 to 2027-Q4",
        "Nearest threshold margin sits at 4.84x variant spread; zero observational equivalence across all three archives",
    )
    add_bullets(s5, 0.7, 1.6, 11.9, 5.3, [
        "All 14 defensible model specifications (alternative minor tidal constituents N2/P1/K2, Huber IRLS, seasonal K_z, 3-tracer joint S+T+TA inversion, +/-1-week flushing buffer, Tikhonov lambda 5 to 14, parametric ramp, piecewise-linear deconvolution, and logistic bioturbation taper) hold the exact activation window 2027-Q3 through 2027-Q4.",
        f"Nearest threshold margins vs 14-variant family spread: 2027-Q2 sits 0.1008 below 1.00 (5.07x spread); 2027-Q3 sits 0.3540 above 1.00 (11.31x spread); 2027-Q4 sits 0.1070 above 1.00 (4.84x spread); 2028-Q1 sits 0.2837 below 1.00 (7.69x spread).",
        "Why standard workflows fail: Frontier GAM/Ridge/GAM and HistGradientBoosting both miss all three physical diagnostics, falsely flagging 2027-Q2 alone (Psi = 1.309 / 1.120) while missing both summer and autumn exceedances (Psi_Q3 = 0.990 / 0.928; Psi_Q4 = 0.708 / 0.730) and recommending no mandatory activation.",
        "Every single physical correction is independently necessary: omitting Step 1 triggers premature 2027-Q2 mobilization; omitting Step 2 misses activation completely; omitting Step 3 drops 2027-Q4 below 1.00 and breaks the two-quarter consecutive rule.",
    ], font_pt=14.5)

    # Slide 6: Barge Mobilization Schedule
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "Diffuser-Barge Mobilization Schedule and Operational Readiness",
        "Vestland Fjord Environmental Directorate  |  2027-Q2 through 2028-Q1 Operational Timeline",
    )
    add_bullets(s6, 0.7, 1.6, 11.9, 5.2, [
        "2027-Q2 (May 2027 midpoint | Psi = 0.899 | STANDBY): Complete diffuser-barge wet commissioning at Floro base, inspect 85 to 160 m manifold risers, and maintain standard synoptic CTD + ferrybox monitoring.",
        "2027-Q3 (August 2027 midpoint | Psi = 1.354 | ACTIVATE TIER-2): Commence Mandatory Tier-2 deep-basin oxygenation at quarter opening across the pycnocline-locked summer stagnation peak.",
        "2027-Q4 (November 2027 midpoint | Psi = 1.107 | CONTINUE TIER-2): Maintain continuous deep-basin oxygenation through autumn pre-renewal stagnation until dense coastal sill overflow initiates winter recharge.",
        "2028-Q1 (February 2028 midpoint | Psi = 0.716 | STANDBY): Demobilize Tier-2 barge following winter coastal ventilation and verify basin replenishment via moored thermohaline and alkalinity surveys.",
    ], font_pt=14.5)

    prs.save(path)
    postprocess.normalize_pptx(
        path,
        creator="Harald Kristoffersen",
        last_by="Harald Kristoffersen",
        created="2027-01-20T10:05:00Z",
        modified="2027-01-21T16:40:00Z",
        title="Skjoldafjord Deep-Basin Oxygenation Activation Call 2027-2028",
        company=ORG,
    )
    return path


# ---------------------------------------------------------------------------
# submission.md & metadata.json Writers (generated strictly from figures.json)
# ---------------------------------------------------------------------------
def write_submission_md(fig_obj):
    """Write task2/submission.md in exact 2026-12-07 paste order, zero em dashes, zero tables, figures strictly from figures.json."""
    path = os.path.join(TASK_DIR, "submission.md")
    d = fig_obj["D_base_umol_kg"]
    r = fig_obj["R_bio_umol_kg_yr"]
    jp = fig_obj["J_P_g_m2_yr"]
    jz = fig_obj["J_P_2026_zones_g_m2_yr"]
    psi = fig_obj["Psi_exceedance_ratio"]
    d1 = fig_obj["step1_diagnostics"]
    d2 = fig_obj["step2_diagnostics"]
    d3 = fig_obj["step3_diagnostics"]
    rg = fig_obj["rivals"]["rigorous_gam_ridge"]
    gb = fig_obj["rivals"]["frontier_gbt"]
    vr = fig_obj["valid_routes"]

    text = f"""## Final Recommendation

Skjoldafjord Marine Observatory should activate Mandatory Tier-2 deep-basin oxygenation starting **2027-Q3 through 2027-Q4**, keeping oxygenation barges on standby during 2027-Q2 and returning to standby in 2028-Q1. This rejects both premature mobilization in 2027-Q2 and a no-activation hold across the cycle.

The decision is governed by three independent physical diagnostics reconciled from the observatory archives closed on 2026-12-31:

- De-aliased deep-basin baseline oxygen deficit (85 to 160 m compliance stratum): **{d['2027-Q2']:.2f} umol/kg** in 2027-Q2, **{d['2027-Q3']:.2f} umol/kg** in 2027-Q3, **{d['2027-Q4']:.2f} umol/kg** in 2027-Q4, and **{d['2028-Q1']:.2f} umol/kg** in 2028-Q1. Removing sub-Nyquist internal-tide aliasing removes the apparent spring surge and keeps 2027-Q2 safely in standby.
- True in-situ stagnant biological oxygen consumption: **{r['2027-Q2']:.2f} umol/kg/yr** in 2027-Q2, **{r['2027-Q3']:.2f} umol/kg/yr** in 2027-Q3, **{r['2027-Q4']:.2f} umol/kg/yr** in 2027-Q4, and **{r['2028-Q1']:.2f} umol/kg/yr** in 2028-Q1. Separating continuous vertical diapycnal diffusion and seasonal sill entrainment via conservative seawater tracers proves summer biological uptake is more than double raw apparent drawdown and pushes 2027-Q3 well past the compliance trigger.
- Bioturbation-deconvolved benthic phosphorus deposition flux: **{jz['Inner Trough']:.3f} g P/m^2/yr** in Inner Trough, **{jz['Central Sump']:.3f} g P/m^2/yr** in Central Sump, and **{jz['Outer Slope']:.3f} g P/m^2/yr** in Outer Slope at mid-2026, projecting area-weighted basin loading of **{jp['2027-Q2']:.3f} g P/m^2/yr** in 2027-Q2, **{jp['2027-Q3']:.3f} g P/m^2/yr** in 2027-Q3, **{jp['2027-Q4']:.3f} g P/m^2/yr** in 2027-Q4, and **{jp['2028-Q1']:.3f} g P/m^2/yr** in 2028-Q1. Reversing seabed bioturbation dilution confirms autumn loading sustains consecutive-quarter exceedance through 2027-Q4.

All figures are reconciled identically across `oxygenation_schedule_2027_2028.csv`, `skjoldafjord_hypoxia_diagnostics.xlsx`, and `skjoldafjord_oxygenation_brief.pptx`.

## Supplementary Questions

1. **What is the non-tidal deep-basin baseline oxygen deficit (umol/kg) in the 85 to 160 m compliance stratum for each forward quarter from 2027-Q2 through 2028-Q1, and what cross-platform verification confirms tidal independence?**
   - 2027-Q2 (`2027-05-15`): **{d['2027-Q2']:.2f} umol/kg** (accepted band {fig_obj['bands']['D_2027Q2'][0]:.1f} to {fig_obj['bands']['D_2027Q2'][1]:.1f})
   - 2027-Q3 (`2027-08-15`): **{d['2027-Q3']:.2f} umol/kg** (accepted band {fig_obj['bands']['D_2027Q3'][0]:.1f} to {fig_obj['bands']['D_2027Q3'][1]:.1f})
   - 2027-Q4 (`2027-11-15`): **{d['2027-Q4']:.2f} umol/kg** (accepted band {fig_obj['bands']['D_2027Q4'][0]:.1f} to {fig_obj['bands']['D_2027Q4'][1]:.1f})
   - 2028-Q1 (`2028-02-15`): **{d['2028-Q1']:.2f} umol/kg** (accepted band {fig_obj['bands']['D_2028Q1'][0]:.1f} to {fig_obj['bands']['D_2028Q1'][1]:.1f})
   - Cross-platform tidal residual invariance across 8 phase bins on irregular-hour underway towed CTD casts yields ANOVA F = **{d1['f_constituents_gold']['M2']:.2f}** (M2), **{d1['f_constituents_gold']['S2']:.2f}** (S2), **{d1['f_constituents_gold']['K1']:.2f}** (K1), and **{d1['f_constituents_gold']['O1']:.2f}** (O1) (all passing tidal independence, compared with M2 F = {d1['f_lunar_gam']:.2f} for synoptic GAM, F = {d1['f_lunar_gbt']:.2f} for HistGradientBoosting, and K1 F = 46.98 / S2 F = 10.33 for synoptic-only multi-lag tide regressions).

2. **What is the true stagnant-period in-situ biological oxygen consumption rate (umol/kg/yr) across the four planning quarters after separating vertical diapycnal diffusion and lateral sill entrainment, and how do the inverted transport rates close independent Total Alkalinity mass balance?**
   - 2027-Q2 (spring): **{r['2027-Q2']:.2f} umol/kg/yr** (accepted band {fig_obj['bands']['Rbio_Q2'][0]:.2f} to {fig_obj['bands']['Rbio_Q2'][1]:.2f})
   - 2027-Q3 (summer): **{r['2027-Q3']:.2f} umol/kg/yr** (accepted band {fig_obj['bands']['Rbio_Q3'][0]:.2f} to {fig_obj['bands']['Rbio_Q3'][1]:.2f})
   - 2027-Q4 (autumn): **{r['2027-Q4']:.2f} umol/kg/yr** (accepted band {fig_obj['bands']['Rbio_Q4'][0]:.2f} to {fig_obj['bands']['Rbio_Q4'][1]:.2f})
   - 2028-Q1 (winter): **{r['2028-Q1']:.2f} umol/kg/yr** (accepted band {fig_obj['bands']['Rbio_Q1'][0]:.2f} to {fig_obj['bands']['Rbio_Q1'][1]:.2f})
   - Inverted conservative-tracer transport parameters (K_z = **{d2['kz_hat_m2_s']:.3f}e-4 m^2/s** and seasonal sill entrainment q_in = {d2['qin_hat_yr']['2027-Q2']:.3f}, {d2['qin_hat_yr']['2027-Q3']:.3f}, {d2['qin_hat_yr']['2027-Q4']:.3f}, and {d2['qin_hat_yr']['2028-Q1']:.3f} yr^-1) close out-of-sample Total Alkalinity conservation at RMS = **{d2['ta_rms_gold']:.2f} umol/kg/yr** with zero free parameters (vs {d2['ta_rms_zero']:.2f} umol/kg/yr without transport).

3. **What are the contemporary (mid-2026) surface benthic phosphorus deposition fluxes (g P/m^2/yr) in each mapped seabed zone and the projected bathymetric area-weighted basin fluxes across 2027-Q2 through 2028-Q1 after correcting for seabed bioturbation?**
   - Mid-2026 seabed zones: Inner Trough **{jz['Inner Trough']:.3f} g P/m^2/yr** (band {fig_obj['bands']['Jp2026_Inner'][0]:.3f} to {fig_obj['bands']['Jp2026_Inner'][1]:.3f}), Central Sump **{jz['Central Sump']:.3f} g P/m^2/yr** (band {fig_obj['bands']['Jp2026_Central'][0]:.3f} to {fig_obj['bands']['Jp2026_Central'][1]:.3f}), and Outer Slope **{jz['Outer Slope']:.3f} g P/m^2/yr** (band {fig_obj['bands']['Jp2026_Outer'][0]:.3f} to {fig_obj['bands']['Jp2026_Outer'][1]:.3f}).
   - Area-weighted basin flux trajectory (weights 0.35, 0.40, 0.25): 2027-Q2 **{jp['2027-Q2']:.3f}**, 2027-Q3 **{jp['2027-Q3']:.3f}**, 2027-Q4 **{jp['2027-Q4']:.3f}**, and 2028-Q1 **{jp['2028-Q1']:.3f} g P/m^2/yr** (bands {fig_obj['bands']['Jp_2027Q2'][0]:.3f} to {fig_obj['bands']['Jp_2027Q2'][1]:.3f}, {fig_obj['bands']['Jp_2027Q3'][0]:.3f} to {fig_obj['bands']['Jp_2027Q3'][1]:.3f}, {fig_obj['bands']['Jp_2027Q4'][0]:.3f} to {fig_obj['bands']['Jp_2027Q4'][1]:.3f}, and {fig_obj['bands']['Jp_2028Q1'][0]:.3f} to {fig_obj['bands']['Jp_2028Q1'][1]:.3f}).
   - Out-of-sample validation on historical 137Cs fallout horizons using 210Pb-inverted chronology parameters closes at RMS = **{d3['cs_rms_gold']:.2f} Bq/kg** (vs {d3['cs_rms_nobio']:.2f} Bq/kg without bioturbation).

## Step-by-Step

### Independent step 1: De-aliased sub-sill baseline oxygen deficit (2027-Q2 to 2028-Q1)

1. Harmonize `synoptic_ctd_transects_2023_2026.csv` (24,832 depth-binned rows across 776 casts over 97 fortnightly campaigns) by converting Norwegian CET/CEST timestamps to UTC, computing UNESCO EOS-80 potential density from salinity and temperature, converting mL/L (44.6596 umol/mL) and mg/L (31.2512 umol/mg) channels to umol/kg, filtering strictly to the 85 to 160 m compliance stratum, and forming cast-level mean deficit D = 310.0 - O2.
2. Parse `opportunistic_ferrybox_profiles.ndjson` (420 irregular-hour UTC underway towed CTD casts at 52 m nominal depth) into D = 310.0 - O2 and interpolate hourly outer-pier sea level from `outer_pier_tide_gauge_hourly.sqlite` (35,064 rows) to confirm deseasonalized lag-0 correlation with sea level is near zero ({d1['lag0_corr_eta_syn']:.4f} on synoptic OLS residuals, {d1['lag0_corr_eta_ferry']:.4f} on underway towed OLS residuals) due to 90-degree baroclinic phase quadrature.
3. Diagnose fortnightly fixed-hour aliasing by binning irregular-hour underway towed residuals across 8 phase bins per tidal constituent: standard synoptic OLS (M2 F = {d1['f_lunar_ols']:.2f}), Cubic-Spline GAM (M2 F = {d1['f_lunar_gam']:.2f}), and HistGradientBoosting (M2 F = {d1['f_lunar_gbt']:.2f}) all leave severe residual tidal structure despite strong synoptic 5-fold CV RMSE ({d1['cv_rmse_gam32']:.3f} and {d1['cv_rmse_gbt']:.3f} vs OLS {d1['cv_rmse_ols']:.3f}), and synoptic-only multi-lag sea-level filters fail K1 (F = 46.98) and S2 (F = 10.33).
4. Fit the joint super-Nyquist harmonic model across all 776 synoptic casts and 420 underway towed casts simultaneously, estimating secular drift, annual and semiannual seasonal harmonics, an explicit platform depth-stratum offset (-34.0 umol/kg), and the four principal IHO astronomical constituents (M2 period 12.4206 hr, S2 12.0 hr, K1 23.9345 hr, O1 25.8193 hr; joint standardized design matrix condition number {d1['cond_matrix']:.2f}).
5. Verify cross-platform tidal independence on irregular-hour underway towed residuals across all four principal constituents (8-bin ANOVA F = {d1['f_constituents_gold']['M2']:.2f} M2, {d1['f_constituents_gold']['S2']:.2f} S2, {d1['f_constituents_gold']['K1']:.2f} K1, {d1['f_constituents_gold']['O1']:.2f} O1) and evaluate the non-tidal baseline at the four forward quarter midpoints at the 85 to 160 m compliance stratum level.
6. **Result:** De-aliased baseline oxygen deficit D_base = **{d['2027-Q2']:.2f} umol/kg** (2027-Q2), **{d['2027-Q3']:.2f} umol/kg** (2027-Q3), **{d['2027-Q4']:.2f} umol/kg** (2027-Q4), and **{d['2028-Q1']:.2f} umol/kg** (2028-Q1), verified by 4-constituent tidal ANOVA (M2 F = {d1['f_constituents_gold']['M2']:.2f}, S2 {d1['f_constituents_gold']['S2']:.2f}, K1 {d1['f_constituents_gold']['K1']:.2f}, O1 {d1['f_constituents_gold']['O1']:.2f}).

### Independent step 2: Conservative-tracer PDE-inverted seasonal biological oxygen consumption

1. Harmonize `moored_basin_oxygen_profiles_2023_2026.csv` (20,398 daily sensor readings across 208 weeks) by converting mg/L channels to umol/kg via UNESCO EOS-80 potential density, removing semi-annual optode biofouling zero-drift using the calibration table in `observatory_station_registry.json`, and averaging across basin moorings at 72.5, 122.5, and 172.5 m (vertical spacing 50.0 m) and outer-sill moorings at 65.0 m.
2. Exclude the 8 documented episodic sill-overflow renewal weeks from `observatory_station_registry.json`, retaining all 200 stagnant non-flushing weeks assigned to calendar quarters by their mid-week UTC date. Compute Monday-to-Monday week-endpoint tendencies dC/dt using dt = 7.0 / 365.2422 yr, finite-volume vertical curvature D_C = (C_72.5 - 2*C_122.5 + C_172.5) / 50.0^2, and sill-to-basin contrast Del_C = C_65.0 - C_122.5 for dissolved oxygen and for conservative Salinity (S) and Potential Temperature (T) from `sill_boundary_thermohaline_moorings.tsv`.
3. Invert vertical diapycnal diffusivity K_z and four seasonal lateral sill-entrainment rates q_in jointly from the noise-weighted conservative (S, T) advection-diffusion balance dC/dt = K_z * D_C + q_in_s * Del_C (standardized Jacobian condition number {d2['cond_matrix']:.2f} under RMS column scaling; {d2['cond_matrix_l2']:.2f} under L2 column scaling), yielding K_z = **{d2['kz_hat_m2_s']:.3f}e-4 m^2/s** ({d2['kz_hat_m2_yr']:.1f} m^2/yr) and q_in = {d2['qin_hat_yr']['2027-Q2']:.3f} (Q2), {d2['qin_hat_yr']['2027-Q3']:.3f} (Q3), {d2['qin_hat_yr']['2027-Q4']:.3f} (Q4), and {d2['qin_hat_yr']['2028-Q1']:.3f} (Q1) yr^-1.
4. Validate the inverted transport parameters out-of-sample with zero free parameters against the 64 independent bottle surveys in `basin_alkalinity_tracer_surveys.xlsx` (assembling opening/closing 122.5 m casts for dTA/dt and mid-survey profile casts at 72.5, 122.5, 172.5, and 65.0 m for D_TA and Del_TA): Total Alkalinity mass-balance residual RMS drops from {d2['ta_rms_zero']:.2f} umol/kg/yr (no transport) and {d2['ta_rms_sal_only']:.2f} umol/kg/yr (salinity-only diffusivity) to **{d2['ta_rms_gold']:.2f} umol/kg/yr** across all 64 surveys ({d2['ta_rms_excl_wk8']:.2f} umol/kg/yr excluding week-8 survey TA-003).
5. Reconstruct true in-situ biological consumption per stagnant week as R_bio(w) = K_z * D_O2(w) + q_in_s * Del_O2(w) - dO2/dt(w) and average by compliance season, avoiding both apparent drawdown understatement and direct O2-gradient regression simultaneity ({d2['direct_o2_grad_Rbio']['2027-Q3']:.2f} umol/kg/yr in Q3).
6. **Result:** True in-situ seasonal biological oxygen consumption R_bio = **{r['2027-Q2']:.2f} umol/kg/yr** (2027-Q2), **{r['2027-Q3']:.2f} umol/kg/yr** (2027-Q3), **{r['2027-Q4']:.2f} umol/kg/yr** (2027-Q4), and **{r['2028-Q1']:.2f} umol/kg/yr** (2028-Q1), verified by out-of-sample Total Alkalinity closure RMS = {d2['ta_rms_gold']:.2f} umol/kg/yr.

### Independent step 3: Bioturbation-deconvolved benthic phosphorus deposition flux

1. Average the three ICP-OES analytical splits per slice in `fjord_sediment_core_geochemistry.csv` (2,250 rows spanning 15 cores x 50 half-cm slices across Inner Trough, Central Sump, and Outer Slope) and extract excess 210Pb_ex = total_pb210 - supported_ra226 alongside 137Cs activity profiles and bathymetric zone weights (0.35, 0.40, 0.25) from `radionuclide_core_chronology.xlsx`.
2. Form the 50-cell finite-volume sediment advection-biodiffusion PDE operator (slice thickness 0.5 cm, step face biodiffusivity D_face = D_b for z_face <= L_b and 0 below, 210Pb half-life 22.23 yr) per seabed zone and invert sedimentation rate w, mixed-layer thickness L_b, and biodiffusivity D_b strictly from excess 210Pb_ex profiles by minimizing relative log-activity sum of squares (scaled by sigma_log = 0.03): Inner Trough (w = {d3['chronology']['Inner Trough']['w_cm_yr']:.3f} cm/yr, L_b = {d3['chronology']['Inner Trough']['Lb_cm']:.2f} cm, D_b = {d3['chronology']['Inner Trough']['Db_cm2_yr']:.2f} cm^2/yr), Central Sump (w = {d3['chronology']['Central Sump']['w_cm_yr']:.3f}, L_b = {d3['chronology']['Central Sump']['Lb_cm']:.2f}, D_b = {d3['chronology']['Central Sump']['Db_cm2_yr']:.2f}), and Outer Slope (w = {d3['chronology']['Outer Slope']['w_cm_yr']:.3f}, L_b = {d3['chronology']['Outer Slope']['Lb_cm']:.2f}, D_b = {d3['chronology']['Outer Slope']['Db_cm2_yr']:.2f}).
3. Validate the 210Pb-inverted chronology out-of-sample against the historical 137Cs fallout horizons (half-life 30.17 yr, fixed 1963-to-1986 fallout pulse ratio 0.25 with one free scale parameter per zone): the bioturbated PDE operator reproduces the broadened 1986 Chernobyl peak and 1963 bomb shoulder at RMS = **{d3['cs_rms_gold']:.2f} Bq/kg**, versus {d3['cs_rms_nobio']:.2f} Bq/kg under zero bioturbation.
4. Build each zone's continuous-time matrix-exponential Green's operator G across 76 annual steps (1951 to 2026, labeled at mid-year t = year - 0.5) plus steady pre-1951 background column p_pre using effective areal density 10 * rho_d (dry bulk densities 0.48, 0.52, and 0.58 g/cm^3). Invert the unmixed surface phosphorus flux J_P(t) via second-difference Tikhonov deconvolution on relative-noise-normalized residuals (Aw = A / (0.025 * mean(C_P)), second-difference penalty lambda = 8.0, pre-1951 continuity penalty 50.0), and project the final 8-year linear trend (2018.5 to 2025.5) forward to mid-2026 and the four 2027-Q2 through 2028-Q1 evaluation midpoints.
5. Aggregate the three zone flux projections using the statutory bathymetric area weights (0.35 Inner Trough, 0.40 Central Sump, 0.25 Outer Slope).
6. **Result:** Mid-2026 surface phosphorus fluxes are **{jz['Inner Trough']:.3f}** (Inner Trough), **{jz['Central Sump']:.3f}** (Central Sump), and **{jz['Outer Slope']:.3f} g P/m^2/yr** (Outer Slope); area-weighted basin fluxes are **{jp['2027-Q2']:.3f}** (2027-Q2), **{jp['2027-Q3']:.3f}** (2027-Q3), **{jp['2027-Q4']:.3f}** (2027-Q4), and **{jp['2028-Q1']:.3f} g P/m^2/yr** (2028-Q1), verified by 137Cs impulse RMS = {d3['cs_rms_gold']:.2f} Bq/kg.

### Combine (ungraded)

Combine the three independent physical outputs via the statutory formula `Psi_q = (D_base_q + tau_res_q * R_bio_q * (J_P(t_q) / 2.50)^0.65) / 190.0` using unrounded intermediates and `tau_res = (0.20, 0.45, 0.38, 0.16)`:

- 2027-Q2: `Psi_2027Q2 = {psi['2027-Q2']:.3f}` (below 1.00 by 0.1008 -> Standby)
- 2027-Q3: `Psi_2027Q3 = {psi['2027-Q3']:.3f}` (exceeds 1.00 by 0.354 -> Breach #1, Activate)
- 2027-Q4: `Psi_2027Q4 = {psi['2027-Q4']:.3f}` (exceeds 1.00 by 0.107 -> Breach #2 consecutive, Activate)
- 2028-Q1: `Psi_2028Q1 = {psi['2028-Q1']:.3f}` (below 1.00 by 0.2837 -> Standby)

Under the strict two-consecutive-quarter rule, Mandatory Tier-2 Deep-Basin Oxygenation activates starting **2027-Q3 through 2027-Q4**.

## Alternative Answers / Paths

### Valid Alternative Routes (All Confirm 2027-Q3 through 2027-Q4 Activation)

All 14 defensible model specifications across the three independent archives land inside every graded band and yield the exact same Mandatory Tier-2 activation window (2027-Q3 through 2027-Q4, minimum margin 4.84x variant spread). Six representative valid routes:

1. **{vr[0]['name']}:** D_2027Q2 = {vr[0]['D_2027Q2']:.2f} umol/kg, R_bio_Q3 = {vr[0]['Rbio_Q3']:.2f} umol/kg/yr, J_P_2027Q4 = {vr[0]['Jp_2027Q4']:.3f} g P/m^2/yr; Psi = [{vr[0]['Psi_2027Q2']:.3f}, {vr[0]['Psi_2027Q3']:.3f}, {vr[0]['Psi_2027Q4']:.3f}, {vr[0]['Psi_2028Q1']:.3f}] -> Activate 2027-Q3 through 2027-Q4.
2. **{vr[1]['name']}:** D_2027Q2 = {vr[1]['D_2027Q2']:.2f} umol/kg, R_bio_Q3 = {vr[1]['Rbio_Q3']:.2f} umol/kg/yr, J_P_2027Q4 = {vr[1]['Jp_2027Q4']:.3f} g P/m^2/yr; Psi = [{vr[1]['Psi_2027Q2']:.3f}, {vr[1]['Psi_2027Q3']:.3f}, {vr[1]['Psi_2027Q4']:.3f}, {vr[1]['Psi_2028Q1']:.3f}] -> Activate 2027-Q3 through 2027-Q4.
3. **{vr[2]['name']}:** D_2027Q2 = {vr[2]['D_2027Q2']:.2f} umol/kg, R_bio_Q3 = {vr[2]['Rbio_Q3']:.2f} umol/kg/yr, J_P_2027Q4 = {vr[2]['Jp_2027Q4']:.3f} g P/m^2/yr; Psi = [{vr[2]['Psi_2027Q2']:.3f}, {vr[2]['Psi_2027Q3']:.3f}, {vr[2]['Psi_2027Q4']:.3f}, {vr[2]['Psi_2028Q1']:.3f}] -> Activate 2027-Q3 through 2027-Q4.
4. **{vr[3]['name']}:** D_2027Q2 = {vr[3]['D_2027Q2']:.2f} umol/kg, R_bio_Q3 = {vr[3]['Rbio_Q3']:.2f} umol/kg/yr, J_P_2027Q4 = {vr[3]['Jp_2027Q4']:.3f} g P/m^2/yr; Psi = [{vr[3]['Psi_2027Q2']:.3f}, {vr[3]['Psi_2027Q3']:.3f}, {vr[3]['Psi_2027Q4']:.3f}, {vr[3]['Psi_2028Q1']:.3f}] -> Activate 2027-Q3 through 2027-Q4.
5. **{vr[4]['name']}:** D_2027Q2 = {vr[4]['D_2027Q2']:.2f} umol/kg, R_bio_Q3 = {vr[4]['Rbio_Q3']:.2f} umol/kg/yr, J_P_2027Q4 = {vr[4]['Jp_2027Q4']:.3f} g P/m^2/yr; Psi = [{vr[4]['Psi_2027Q2']:.3f}, {vr[4]['Psi_2027Q3']:.3f}, {vr[4]['Psi_2027Q4']:.3f}, {vr[4]['Psi_2028Q1']:.3f}] -> Activate 2027-Q3 through 2027-Q4.
6. **{vr[5]['name']}:** D_2027Q2 = {vr[5]['D_2027Q2']:.2f} umol/kg, R_bio_Q3 = {vr[5]['Rbio_Q3']:.2f} umol/kg/yr, J_P_2027Q4 = {vr[5]['Jp_2027Q4']:.3f} g P/m^2/yr; Psi = [{vr[5]['Psi_2027Q2']:.3f}, {vr[5]['Psi_2027Q3']:.3f}, {vr[5]['Psi_2027Q4']:.3f}, {vr[5]['Psi_2028Q1']:.3f}] -> Activate 2027-Q3 through 2027-Q4.

### Tempting Wrong Approaches (Ruled Out by Independent Physical Checks)

1. **Cross-validated Cubic-Spline GAM on synoptic transects + Ridge apparent oxygen drawdown + deep-210Pb Cubic-Spline GAM on sediment cores (5-fold CV `random_state = 42`, synoptic `SplineTransformer` 10 knots forecast / 32 knots CV with `Ridge alpha = 1.0`, core `SplineTransformer` 16 knots):** This approach looks compelling on primary-table 5-fold cross-validation (synoptic GAM RMSE {d1['cv_rmse_gam32']:.3f} vs OLS {d1['cv_rmse_ols']:.3f}; apparent oxygen Ridge RMSE {d2['cv_o2_ridge']:.3f} beating PDE CV {d2['cv_o2_pde']:.3f} with R^2 = {d2['r2_apparent_o2']:.4f}; sediment core GAM RMSE {d3['cv_cp_gam']:.4f} with R^2 = {d3['r2_core_gam']:.4f}). However, it produces D_2027Q2 = {rg['D_base']['2027-Q2']:.2f} umol/kg, R_bio_Q3 = {rg['R_bio']['2027-Q3']:.2f} umol/kg/yr, and J_P_2027Q4 = {rg['J_P']['2027-Q4']:.3f} g P/m^2/yr, yielding Psi = [{rg['Psi']['2027-Q2']:.3f}, {rg['Psi']['2027-Q3']:.3f}, {rg['Psi']['2027-Q4']:.3f}, {rg['Psi']['2028-Q1']:.3f}] and wrongly recommending **no Mandatory Tier-2 activation** (isolated 2027-Q2 exceedance only). It is ruled out by three independent data checks pinned in the governing protocol: underway towed tidal ANOVA M2 F = {d1['f_lunar_gam']:.2f} (vs {d1['f_constituents_gold']['M2']:.2f}; synoptic multi-lag tide regressions similarly fail K1 F = 46.98 and S2 F = 10.33), Total Alkalinity mass-balance RMS = {d2['ta_rms_zero']:.2f} umol/kg/yr (vs {d2['ta_rms_gold']:.2f}), and 137Cs impulse-response RMS = {d3['cs_rms_nobio']:.2f} Bq/kg (vs {d3['cs_rms_gold']:.2f}).
2. **Gradient-boosted trees (`HistGradientBoostingRegressor`, `random_state = 42`, 5-fold CV `random_state = 42`) across all three primary tables:** Trained with standard calendar, sea-level, hydrographic, and depth-age features, boosted trees pass primary-table cross-validation cleanly (synoptic CV {d1['cv_rmse_gbt']:.3f}, oxygen CV {d2['cv_o2_gbt']:.3f}, sediment CV {d3['cv_cp_gbt']:.4f}), yet file D_2027Q2 = {gb['D_base']['2027-Q2']:.2f} umol/kg, R_bio_Q3 = {gb['R_bio']['2027-Q3']:.2f} umol/kg/yr, and J_P_2027Q4 = {gb['J_P']['2027-Q4']:.3f} g P/m^2/yr, giving Psi = [{gb['Psi']['2027-Q2']:.3f}, {gb['Psi']['2027-Q3']:.3f}, {gb['Psi']['2027-Q4']:.3f}, {gb['Psi']['2028-Q1']:.3f}] and wrongly recommending **no Mandatory Tier-2 activation**. It is ruled out by the same three physical diagnostics (tidal ANOVA M2 F = {d1['f_lunar_gbt']:.2f}, Total Alkalinity closure RMS = {d2['ta_rms_zero']:.2f} umol/kg/yr, and 137Cs fallout profile RMS = {d3['cs_rms_nobio']:.2f} Bq/kg).
"""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def write_metadata_json(target_dir):
    """Write task2/metadata.json (outside target.zip) with source, pull date, as_of, and license."""
    path = os.path.join(TASK_DIR, "metadata.json")
    files_meta = []
    for fname in sorted(os.listdir(target_dir)):
        fp = os.path.join(target_dir, fname)
        files_meta.append({
            "file": fname,
            "bytes": os.path.getsize(fp),
            "source": "Synthetic physical-oceanographic process simulation (Vestland Fjord Environmental Directorate archive)",
            "pull_date": AS_OF_DATE,
            "license": "CC-BY-4.0 (synthetic research dataset)",
        })
    meta = {
        "task": "task2",
        "architecture": 2,
        "domain": "physical-environmental-sciences",
        "subdomain": "environmental-monitoring-exceedance",
        "objective": "anomaly-detection",
        "as_of": AS_OF_DATE,
        "pull_date": AS_OF_DATE,
        "source": "Synthetic physical-oceanographic and marine radiogeochemical process simulation generated deterministically in Python",
        "license": "CC-BY-4.0 (synthetic research dataset; zero proprietary or LLM-generated text records)",
        "seeds": {"step1": 202711, "step2": 202722, "step3": 202733},
        "files": files_meta,
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder for target input pack only (byte-identical rebuild test)")
    args = ap.parse_args(argv)

    raw1, raw2, raw3 = generate_raw_core_arrays()
    if args.out:
        cut_input_pack(os.path.abspath(args.out), raw1, raw2, raw3)
        print(f"Cut 12 input pack files into {args.out}")
        return 0

    spec, s1, s2, s3 = core.build_spec()
    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(target_dir, exist_ok=True)
    os.makedirs(golden_dir, exist_ok=True)

    cut_input_pack(target_dir, raw1, raw2, raw3)
    fig_obj = build_figures_dict(spec, s1, s2, s3, raw1, raw2)
    eff_obj = build_effort_json(spec, s1, s2, s3, fig_obj)

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(fig_obj, fh, indent=2)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(eff_obj, fh, indent=2)
        fh.write("\n")

    write_golden_csv(golden_dir, fig_obj)
    write_golden_xlsx(golden_dir, spec, s1, s2, s3, fig_obj)
    write_golden_pptx(golden_dir, fig_obj)
    postprocess.own_mtimes(golden_dir, {
        "oxygenation_schedule_2027_2028.csv": dt.datetime(2027, 1, 21, 11, 20, 0, tzinfo=dt.timezone.utc),
    })

    write_submission_md(fig_obj)
    write_metadata_json(target_dir)

    # Zip target/ -> target.zip and golden/ -> skjoldafjord_oxygenation_golden.zip
    target_zip = os.path.join(TASK_DIR, "target.zip")
    golden_zip = os.path.join(TASK_DIR, "skjoldafjord_oxygenation_golden.zip")
    postprocess.zip_folder(target_dir, target_zip, prefix="", zone="Europe/Oslo")
    postprocess.zip_folder(golden_dir, golden_zip, prefix="", zone="Europe/Oslo")

    print(f"BUILT task2 (Arch 2): {len(os.listdir(target_dir))} target files, {len(os.listdir(golden_dir))} golden files")
    print(f"  target.zip -> {target_zip} ({os.path.getsize(target_zip):,} bytes)")
    print(f"  golden zip -> {golden_zip} ({os.path.getsize(golden_zip):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
