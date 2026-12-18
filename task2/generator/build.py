#!/usr/bin/env python3
"""
task2 (Architecture 6, v6) - Generator for Murray-Murrumbidgee Basin Statutory Curtailment Schedule
Murray-Murrumbidgee Basin Environmental Integrity Commission (MMBEIC, Australia)
Statutory Compliance Order MMB-2027-11 | Archive Close: 2026-12-31 UTC | Filing Date: 2027-01-22

Generates:
  - 12 authentic multi-format input files under target/ (pdf, tsv, csv, ndjson, xlsx, sqlite, json, xml, txt)
  - Re-reads ALL records strictly off disk, applies Layer-1 hygiene, runs golden + alternative causal routes + wrong routes
  - 3 scrubbed golden deliverables under golden/ (CSV schedule, 6-sheet XLSX audit workbook, 8-slide PPTX deck)
  - Deterministic target.zip and mmbeic_curtailment_golden.zip via postprocess.own_mtimes + zip_folder
  - generator/figures.json, generator/effort.json, metadata.json, and submission.md
"""
from __future__ import annotations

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
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, Spacer, Table, TableStyle
from scipy import linalg, stats
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import HuberRegressor, LogisticRegression, Ridge
from sklearn.model_selection import GroupKFold, KFold
from sklearn.preprocessing import SplineTransformer

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO_ROOT = TASK_DIR.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"
GEN_OUT_DIR = HERE

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO_ROOT / ".agents" / "skills" / "reduce-house-fixes" / "scripts"))
import core  # noqa: E402
from writers import officepdf, postprocess  # noqa: E402

plt.rcParams["svg.hashsalt"] = "mmbeic2027"
plt.rcParams["font.family"] = "DejaVu Sans"

ORG = "Murray-Murrumbidgee Basin Environmental Integrity Commission"
ORG_SHORT = "MMBEIC"
ORDER_ID = "MMB-2027-11"
FILING_DATE = "2027-01-22"
ARCHIVE_CLOSE = "2026-12-31"
LB_TO_KG = 0.45359237

FAC_META = {
    "Burrinjuck Reach": dict(
        code="MMB-NS-01", state="NSW", sub="Upper Murrumbidgee",
        solute_unit="mg/L", seepage_unit="kg", escape_unit="percent", tz="AEST_AEDT",
        lat=-35.0042, lon=148.5844, nem="NSW1", logger="MMB-SG-01", install_yr=2019,
    ),
    "Wagga Alluvium": dict(
        code="MMB-NS-02", state="NSW", sub="Mid-Murrumbidgee",
        solute_unit="ug/L", seepage_unit="kg", escape_unit="fraction", tz="AEST_AEDT",
        lat=-35.1082, lon=147.3598, nem="NSW1", logger="MMB-SG-02", install_yr=2019,
    ),
    "Lachlan Bend": dict(
        code="MMB-NS-03", state="NSW", sub="Lower Lachlan",
        solute_unit="mg/L", seepage_unit="kg", escape_unit="percent", tz="UTC",
        lat=-33.4945, lon=145.5312, nem="NSW1", logger="MMB-SG-03", install_yr=2020,
    ),
    "Ovens Terrace": dict(
        code="MMB-VI-04", state="VIC", sub="Ovens Valley",
        solute_unit="ug/L", seepage_unit="lbs", escape_unit="percent", tz="AEST_AEDT",
        lat=-36.3586, lon=146.3228, nem="VIC1", logger="MMB-SG-04", install_yr=2018,
    ),
    "Goulburn Weir": dict(
        code="MMB-VI-05", state="VIC", sub="Mid-Goulburn",
        solute_unit="ug/L", seepage_unit="lbs", escape_unit="fraction", tz="UTC",
        lat=-36.7180, lon=145.1695, nem="VIC1", logger="MMB-SG-05", install_yr=2020,
    ),
}

CODE_TO_FAC = {v["code"]: k for k, v in FAC_META.items()}

REF_META = [
    dict(code="REF-01", name="Tumut Headwaters",     state="NSW", sub="Upper Murrumbidgee", solute_unit="ug/L", tz="AEST_AEDT", lat=-35.3021, lon=148.2215),
    dict(code="REF-02", name="Goodradigbee Gorge",   state="NSW", sub="Upper Murrumbidgee", solute_unit="mg/L", tz="AEST_AEDT", lat=-35.1580, lon=148.6930),
    dict(code="REF-03", name="Adelong Creek",        state="NSW", sub="Mid-Murrumbidgee",   solute_unit="ug/L", tz="UTC",       lat=-35.3095, lon=148.0630),
    dict(code="REF-04", name="Boorowa Flats",        state="NSW", sub="Upper Lachlan",      solute_unit="ug/L", tz="AEST_AEDT", lat=-34.4388, lon=148.7165),
    dict(code="REF-05", name="Abercrombie Weir",     state="NSW", sub="Upper Lachlan",      solute_unit="mg/L", tz="UTC",       lat=-33.9490, lon=149.3540),
    dict(code="REF-06", name="Kiewa Meadow",         state="VIC", sub="Upper Murray",       solute_unit="ug/L", tz="AEST_AEDT", lat=-36.2650, lon=147.0012),
    dict(code="REF-07", name="Mitta Mitta Reach",    state="VIC", sub="Upper Murray",       solute_unit="ug/L", tz="AEST_AEDT", lat=-36.5290, lon=147.3720),
    dict(code="REF-08", name="King River Crossing",  state="VIC", sub="Ovens Valley",       solute_unit="mg/L", tz="UTC",       lat=-36.6540, lon=146.4180),
    dict(code="REF-09", name="Buffalo Creek",        state="VIC", sub="Ovens Valley",       solute_unit="ug/L", tz="AEST_AEDT", lat=-36.6010, lon=146.6780),
    dict(code="REF-10", name="Howqua Upland",        state="VIC", sub="Upper Goulburn",     solute_unit="ug/L", tz="UTC",       lat=-37.2110, lon=146.1530),
    dict(code="REF-11", name="Rubicon Forebay",      state="VIC", sub="Upper Goulburn",     solute_unit="mg/L", tz="AEST_AEDT", lat=-37.2840, lon=145.8420),
    dict(code="REF-12", name="Seven Creeks Basin",   state="VIC", sub="Mid-Goulburn",       solute_unit="ug/L", tz="AEST_AEDT", lat=-36.7530, lon=145.5710),
]


def _first_sunday(year: int, month: int) -> dt.date:
    d = dt.date(year, month, 1)
    offset = (6 - d.weekday()) % 7
    return d + dt.timedelta(days=offset)


def _is_aedt(utc_dt: dt.datetime) -> bool:
    """Exact NSW/VIC Australian Eastern Daylight Time (UTC+11):
    starts first Sunday in October at 02:00 AEST (16:00 UTC previous day),
    ends first Sunday in April at 03:00 AEDT (16:00 UTC previous day).
    """
    yr = utc_dt.year
    apr_sun = _first_sunday(yr, 4)
    oct_sun = _first_sunday(yr, 10)
    dst_end_utc = dt.datetime(yr, 4, apr_sun.day, 0, 0, 0, tzinfo=dt.timezone.utc) - dt.timedelta(hours=8)
    dst_start_utc = dt.datetime(yr, 10, oct_sun.day, 0, 0, 0, tzinfo=dt.timezone.utc) - dt.timedelta(hours=8)
    return utc_dt < dst_end_utc or utc_dt >= dst_start_utc


def _format_local_ts(utc_dt: dt.datetime, tz_mode: str) -> Tuple[str, str]:
    if tz_mode == "UTC":
        return utc_dt.strftime("%Y-%m-%d %H:%M:%S"), "UTC"
    if _is_aedt(utc_dt):
        loc = utc_dt + dt.timedelta(hours=11)
        return loc.strftime("%Y-%m-%d %H:%M:%S"), "AEDT"
    loc = utc_dt + dt.timedelta(hours=10)
    return loc.strftime("%Y-%m-%d %H:%M:%S"), "AEST"


def _parse_to_utc(ts_str: str, tz_label: str) -> dt.datetime:
    base = dt.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    if tz_label == "AEDT":
        return base - dt.timedelta(hours=11)
    if tz_label == "AEST":
        return base - dt.timedelta(hours=10)
    return base


# =============================================================================
# 1. GOVERNING COMPLIANCE ORDER PDF (WHAT PINNED, HOW 100% SILENT)
# =============================================================================
def build_compliance_order_pdf(out_path: Path) -> None:
    """Build balanced 2-page Compliance Order MMB-2027-11 via officepdf.py (pure business WHATs, zero method hints)."""
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("t", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=13.5, leading=17.0, spaceAfter=4, textColor=colors.HexColor("#102A43"))
    s_sub = ParagraphStyle("sub", parent=styles["Normal"], fontName="Helvetica", fontSize=8.8, leading=12.0, spaceAfter=8, textColor=colors.HexColor("#486581"))
    s_h = ParagraphStyle("h", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13.8, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#102A43"))
    s_b = ParagraphStyle("b", parent=styles["Normal"], fontName="Helvetica", fontSize=9.3, leading=13.2, spaceAfter=5, textColor=colors.HexColor("#1F2933"))
    s_f = ParagraphStyle("f", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.5, leading=13.5, spaceBefore=4, spaceAfter=5, leftIndent=12, textColor=colors.HexColor("#102A43"))
    s_sig = ParagraphStyle("sig", parent=styles["Normal"], fontName="Helvetica", fontSize=8.8, leading=12.2, spaceBefore=10, textColor=colors.HexColor("#334E68"))

    flow = [
        Paragraph(f"{ORG} ({ORG_SHORT})", s_title),
        Paragraph(
            f"Statutory Compliance Order {ORDER_ID} | Issued: 22 January 2027 | Monitoring Archive Close: 31 December 2026 UTC | Commissioner: Elizabeth Keller",
            s_sub,
        ),
        Paragraph("Subject: 2027 Industrial Catchment Throughput Curtailment Schedule and Net Discharge Compliance Standard", s_h),

        Paragraph("Section 1. Statutory Scope and Telemetry Standardization", s_h),
        Paragraph(
            "This order establishes mandatory 2027 throughput curtailment caps for the five audited Murray-Murrumbidgee "
            "industrial corridor facilities: Burrinjuck Reach (MMB-NS-01), Wagga Alluvium (MMB-NS-02), Lachlan Bend "
            "(MMB-NS-03), Ovens Terrace (MMB-VI-04), and Goulburn Weir (MMB-VI-05). All basin monitoring archives close "
            "at 2026-12-31 23:59:59 UTC. Prior to compliance estimation, monitoring records must be aligned to UTC "
            "(converting AEST as UTC+10 and AEDT as UTC+11), trace dissolved solute concentrations reported in mg/L "
            "must be converted to ug/L (1 mg/L = 1,000 ug/L), perimeter seepage loads reported in pounds (lbs) must "
            "be converted to kilograms (1 lb = 0.45359237 kg), and breakthrough escape values reported as decimal "
            "fractions must be expressed as percentages (fraction x 100). Quality-assurance flagged records marked "
            "SENSOR_DRIFT, MAINT_BYPASS, or SENSOR_FAULT must be excluded prior to calculation. Only industrial "
            "corridor and basin water-quality, operational seepage, energy-dispatch, and surge-mitigation monitoring "
            "records enter compliance calculations; unrelated administrative and non-industrial basin records are "
            "outside the scope of this Order.",
            s_b,
        ),

        Paragraph("Section 2. Diffuse Ambient Excess Load (D_amb_i, tonnes/year)", s_h),
        Paragraph(
            "For each audited corridor reach i, diffuse ambient excess load is defined as "
            "D_amb_i = Delta_i * Q_ann_i * 0.001 (tonnes/year), where Q_ann_i (GL/year) is the facility's statutory "
            "annual corridor discharge recorded in the basin facility register (1 ug/L over 1 GL equals 0.001 tonnes), "
            "and Delta_i (ug/L) is the 2026 calendar-year mean excess dissolved solute concentration attributable to "
            "corridor activity above the natural catchment background expected under that reach's observed 2026 "
            "catchment hydrology and ambient stream conditions, referenced to the twelve unimpacted basin monitoring "
            "catchments (2021-2026).",
            s_b,
        ),

        Paragraph("Section 3. Unmitigated Operational Fugitive Load (F_0_i, tonnes/year)", s_h),
        Paragraph(
            "For each audited facility i, annual unmitigated operational fugitive load is defined as "
            "F_0_i = beta_i * A_bar_i * 730 / 1000 (tonnes/year), where A_bar_i (tonnes/shift) is the facility's "
            "mean industrial throughput across all valid 2019-2026 twelve-hour shifts standardized to 730 shifts "
            "per 365-day year, and beta_i (kg/tonne) is the causal marginal perimeter seepage load generated per "
            "additional tonne of facility throughput across the 2019-2026 archive, isolated from concurrent regional "
            "meteorological and ambient environmental conditions.",
            s_b,
        ),

        Paragraph("Section 4. Continuous Surge-Mitigation Residual Escape Fraction (r_res_i, %)", s_h),
        Paragraph(
            "For each audited facility i, r_res_i (%) is defined as the expected post-episode breakthrough escape "
            "percentage across the facility's 2021-2026 four-week surge-episode population under a statutory "
            "operating policy enforcing continuous surge mitigation across weeks 1, 2, 3, and 4 of each episode.",
            s_b,
        ),

        PageBreak(),

        Paragraph("Section 5. Statutory Net Discharge Ceilings, Discrete Curtailment Schedule, and Filing Package", s_h),
        Paragraph(
            "Under continuous four-week surge mitigation and a facility throughput curtailment cap of c_i percent, "
            "expected post-mitigation net annual corridor discharge L_net_i(c_i) (tonnes/year) is evaluated from "
            "unrounded facility diagnostics as:",
            s_b,
        ),
        Paragraph("L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i", s_f),
        Paragraph(
            "The continuous unclipped break-even curtailment percentage is defined as "
            "c_req_i = 100 * (1 - ((L_cap_i / (r_res_i / 100)) - D_amb_i) / F_0_i). Each facility shall be assigned "
            "the minimum discrete statutory curtailment notch from the ordered schedule "
            "{0% Cap, 10% Cap, 20% Cap, 30% Cap, 40% Cap, 50% Cap, Full Suspension} satisfying "
            "L_net_i(c*_i) <= L_cap_i (assigning Full Suspension only if L_net_i(50%) strictly exceeds L_cap_i). "
            "Post-curtailment compliance headroom is defined as headroom_i = L_cap_i - L_net_i(c*_i) (tonnes/year).",
            s_b,
        ),
    ]

    tbl_data = [
        ["Facility Code", "Corridor Facility", "Jurisdiction", "Statutory Q_ann (GL/yr)", "License Ceiling L_cap (t/yr)"],
        ["MMB-NS-01", "Burrinjuck Reach", "NSW", "960.0", f"{core.L_CAP_T_YR['Burrinjuck Reach']:.2f}"],
        ["MMB-NS-02", "Wagga Alluvium",   "NSW", "1,020.0", f"{core.L_CAP_T_YR['Wagga Alluvium']:.2f}"],
        ["MMB-NS-03", "Lachlan Bend",     "NSW", "890.0", f"{core.L_CAP_T_YR['Lachlan Bend']:.2f}"],
        ["MMB-VI-04", "Ovens Terrace",    "VIC", "910.0", f"{core.L_CAP_T_YR['Ovens Terrace']:.2f}"],
        ["MMB-VI-05", "Goulburn Weir",    "VIC", "860.0", f"{core.L_CAP_T_YR['Goulburn Weir']:.2f}"],
    ]
    tbl = Table(tbl_data, colWidths=[26 * mm, 38 * mm, 24 * mm, 41 * mm, 43 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102A43")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BCCCDC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.0),
    ]))
    flow.extend([
        Spacer(1, 3.0 * mm),
        tbl,
        Spacer(1, 5.0 * mm),
        Paragraph("Required Statutory Filing Package", s_h),
        Paragraph(
            "Compliance submissions under Order MMB-2027-11 shall include three reconciled deliverables carrying one "
            "consistent set of facility diagnostics and curtailment determinations: (1) a machine-readable CSV "
            "facility curtailment schedule reporting facility code, facility name, jurisdiction, license ceiling "
            "L_cap_i, diffuse ambient excess D_amb_i (t/yr), unmitigated operational fugitive load F_0_i (t/yr), "
            "continuous-mitigation residual escape r_res_i (%), break-even curtailment c_req_i (%), assigned "
            "statutory curtailment cap c*_i, post-curtailment net load L_net_i(c*_i), compliance headroom, and the "
            "governing five-facility curtailment schedule on every row; (2) a formatted engineering audit workbook "
            "documenting the curtailment schedule, component diagnostics, compliance margins, and source verification; "
            "and (3) a concise Commission briefing slide deck opening with the five-facility curtailment schedule.",
            s_b,
        ),
        Paragraph(
            "Statutory Attestation: Issued under Section 42 of the Interstate River-Basin Environmental Integrity Act. "
            "Curtailment determinations take effect for the 2027 operating year upon Commission ratification.<br/>"
            "Signed: Elizabeth Keller, Chief Basin Compliance Commissioner | Canberra and Albury Registry | 22 January 2027",
            s_sig,
        ),
    ])

    officepdf.build(
        str(out_path),
        flow,
        title=f"{ORG_SHORT} Statutory Compliance Order {ORDER_ID}",
        author="Elizabeth Keller",
        subject="2027 Murray-Murrumbidgee Corridor Facility Throughput Curtailment Schedule Standard",
        footer=f"{ORG_SHORT} | Compliance Order {ORDER_ID}",
        created=dt.datetime(2027, 1, 22, 8, 40, 12, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2027, 1, 22, 9, 18, 44, tzinfo=dt.timezone.utc),
        header=f"{ORG} | Compliance Order {ORDER_ID}",
        page_of=True,
    )


# =============================================================================
# 2. GENERATE ALL 12 TARGET PACK FILES
# =============================================================================
def generate_pack(seed: int = core.SEED) -> dict:
    """Generate all 12 multi-format input files under TARGET_DIR from core.SEED."""
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR)
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(seed)
    d1 = core.s1_simulate(rng)
    d2 = core.s2_simulate(rng)
    d3 = core.s3_simulate(rng)
    rng_hyg = np.random.default_rng(seed + 991)

    # --- FILE 1: Compliance Order PDF ---
    build_compliance_order_pdf(TARGET_DIR / "mmbeic_compliance_order_2027.pdf")

    # --- FILE 2: basin_facility_register.tsv ---
    reg_path = TARGET_DIR / "basin_facility_register.tsv"
    with open(reg_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow([
            "station_code", "station_name", "station_role", "state_jurisdiction", "basin_subcatchment",
            "statutory_q_ann_gl_yr", "statutory_l_cap_t_yr", "solute_unit", "seepage_unit",
            "escape_unit", "timezone_std", "latitude", "longitude",
        ])
        for fac in core.FACILITIES:
            m = FAC_META[fac]
            w.writerow([
                m["code"], fac, "CORRIDOR_AUDIT", m["state"], m["sub"],
                f"{core.S1_AUDIT_TRUE[fac]['q_gl_yr']:.1f}", f"{core.L_CAP_T_YR[fac]:.2f}",
                m["solute_unit"], m["seepage_unit"], m["escape_unit"], m["tz"],
                f"{m['lat']:.4f}", f"{m['lon']:.4f}",
            ])
        for rm in REF_META:
            w.writerow([
                rm["code"], rm["name"], "REFERENCE_BASELINE", rm["state"], rm["sub"],
                "NA", "NA", rm["solute_unit"], "NA", "NA", rm["tz"],
                f"{rm['lat']:.4f}", f"{rm['lon']:.4f}",
            ])

    # --- FILE 3: reference_catchment_daily_telemetry_2021_2026.csv (26,292 PASS + 400 SENSOR_DRIFT = 26,692 rows) ---
    ref_csv = TARGET_DIR / "reference_catchment_daily_telemetry_2021_2026.csv"
    t0_ref = dt.datetime(2021, 1, 1, 6, 0, 0, tzinfo=dt.timezone.utc)
    ref_rows = []
    rec_num = 1
    drift_ref_count = 0
    for si, rm in enumerate(REF_META):
        sid = rm["code"]
        arr = d1["ref"][sid]
        unit = rm["solute_unit"]
        tz_mode = rm["tz"]
        n_drift = 34 if si < 4 else 33
        drift_days = set(int(x) for x in rng_hyg.choice(core.N_DAYS_REF, size=n_drift, replace=False))
        for day_i in range(core.N_DAYS_REF):
            u_dt = t0_ref + dt.timedelta(days=day_i)
            loc_str, tz_lbl = _format_local_ts(u_dt, tz_mode)
            y_val = float(arr["y"][day_i])
            y_out = y_val / 1000.0 if unit == "mg/L" else y_val
            ref_rows.append([
                f"REFREC-{rec_num:06d}", sid, loc_str, tz_lbl,
                f"{arr['flow'][day_i]:.4f}", f"{arr['runoff'][day_i]:.4f}",
                f"{arr['wtemp'][day_i]:.3f}", f"{arr['ph'][day_i]:.4f}",
                f"{arr['bfi'][day_i]:.4f}", f"{arr['z1'][day_i]:.3f}",
                f"{arr['z2'][day_i]:.4f}", f"{y_out:.6f}" if unit == "mg/L" else f"{y_out:.4f}",
                unit, "PASS",
            ])
            rec_num += 1
            if day_i in drift_days:
                # Irregular drift re-poll (47..215 min later): symmetric mean-zero jitter on ALL 7 covariates; only solute_conc drifts
                off_min = int(rng_hyg.integers(47, 216))
                d_dt = u_dt + dt.timedelta(minutes=off_min)
                d_loc, d_tz = _format_local_ts(d_dt, tz_mode)
                bad_flow = max(0.5, float(arr["flow"][day_i] * np.exp(rng_hyg.normal(0.0, 0.14))))
                bad_run = max(0.1, float(arr["runoff"][day_i] + rng_hyg.normal(0.0, 0.9)))
                bad_wt = float(arr["wtemp"][day_i] + rng_hyg.normal(0.0, 1.4))
                bad_ph = float(np.clip(arr["ph"][day_i] + rng_hyg.normal(0.0, 0.28), 5.6, 9.2))
                bad_bfi = float(np.clip(arr["bfi"][day_i] + rng_hyg.normal(0.0, 0.08), 0.06, 0.94))
                bad_z1 = max(50.0, float(arr["z1"][day_i] + rng_hyg.normal(0.0, 28.0)))
                bad_z2 = max(1.0, float(arr["z2"][day_i] + rng_hyg.normal(0.0, 1.9)))
                bad_y = max(2.0, float(arr["y"][day_i] + rng_hyg.uniform(35.0, 98.0)))
                bad_out = bad_y / 1000.0 if unit == "mg/L" else bad_y
                ref_rows.append([
                    f"REFREC-{rec_num:06d}", sid, d_loc, d_tz,
                    f"{bad_flow:.4f}", f"{bad_run:.4f}", f"{bad_wt:.3f}",
                    f"{bad_ph:.4f}", f"{bad_bfi:.4f}", f"{bad_z1:.3f}",
                    f"{bad_z2:.4f}", f"{bad_out:.6f}" if unit == "mg/L" else f"{bad_out:.4f}",
                    unit, "SENSOR_DRIFT",
                ])
                rec_num += 1
                drift_ref_count += 1

    with open(ref_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "record_id", "station_code", "obs_timestamp_local", "tz_label",
            "flow_m3s", "runoff_mm", "water_temp_c", "ph_su", "baseflow_index",
            "specific_conductance_us_cm", "optical_a254_abs", "solute_conc", "solute_unit", "qa_flag",
        ])
        w.writerows(ref_rows)

    # --- FILE 4: corridor_reach_telemetry_2026.ndjson (1,825 PASS + 30 SENSOR_DRIFT = 1,855 records) ---
    cor_ndjson = TARGET_DIR / "corridor_reach_telemetry_2026.ndjson"
    t0_aud = dt.datetime(2026, 1, 1, 6, 0, 0, tzinfo=dt.timezone.utc)
    aud_num = 1
    drift_aud_count = 0
    with open(cor_ndjson, "w", encoding="utf-8") as fh:
        for fac in core.FACILITIES:
            m = FAC_META[fac]
            arr = d1["audit"][fac]
            unit = m["solute_unit"]
            tz_mode = m["tz"]
            drift_days = set(int(x) for x in rng_hyg.choice(core.N_DAYS_AUDIT, size=6, replace=False))
            for day_i in range(core.N_DAYS_AUDIT):
                u_dt = t0_aud + dt.timedelta(days=day_i)
                loc_str, tz_lbl = _format_local_ts(u_dt, tz_mode)
                y_val = float(arr["y"][day_i])
                y_out = round(y_val / 1000.0, 6) if unit == "mg/L" else round(y_val, 4)
                rec = {
                    "record_id": f"CORREC-{aud_num:05d}",
                    "facility_code": m["code"],
                    "facility_name": fac,
                    "obs_timestamp_local": loc_str,
                    "tz_label": tz_lbl,
                    "flow_m3s": round(float(arr["flow"][day_i]), 4),
                    "runoff_mm": round(float(arr["runoff"][day_i]), 4),
                    "water_temp_c": round(float(arr["wtemp"][day_i]), 3),
                    "ph_su": round(float(arr["ph"][day_i]), 4),
                    "baseflow_index": round(float(arr["bfi"][day_i]), 4),
                    "specific_conductance_us_cm": round(float(arr["z1"][day_i]), 3),
                    "optical_a254_abs": round(float(arr["z2"][day_i]), 4),
                    "solute_conc": y_out,
                    "solute_unit": unit,
                    "qa_flag": "PASS",
                }
                fh.write(json.dumps(rec) + "\n")
                aud_num += 1
                if day_i in drift_days:
                    off_min = int(rng_hyg.integers(47, 216))
                    d_dt = u_dt + dt.timedelta(minutes=off_min)
                    d_loc, d_tz = _format_local_ts(d_dt, tz_mode)
                    bad_y = max(2.0, float(arr["y"][day_i] + rng_hyg.uniform(42.0, 108.0)))
                    bad_out = round(bad_y / 1000.0, 6) if unit == "mg/L" else round(bad_y, 4)
                    rec_bad = {
                        "record_id": f"CORREC-{aud_num:05d}",
                        "facility_code": m["code"],
                        "facility_name": fac,
                        "obs_timestamp_local": d_loc,
                        "tz_label": d_tz,
                        "flow_m3s": round(max(0.5, float(arr["flow"][day_i] * np.exp(rng_hyg.normal(0.0, 0.14)))), 4),
                        "runoff_mm": round(max(0.1, float(arr["runoff"][day_i] + rng_hyg.normal(0.0, 0.9))), 4),
                        "water_temp_c": round(float(arr["wtemp"][day_i] + rng_hyg.normal(0.0, 1.4)), 3),
                        "ph_su": round(float(np.clip(arr["ph"][day_i] + rng_hyg.normal(0.0, 0.28), 5.6, 9.2)), 4),
                        "baseflow_index": round(float(np.clip(arr["bfi"][day_i] + rng_hyg.normal(0.0, 0.08), 0.06, 0.94)), 4),
                        "specific_conductance_us_cm": round(max(50.0, float(arr["z1"][day_i] + rng_hyg.normal(0.0, 28.0))), 3),
                        "optical_a254_abs": round(max(1.0, float(arr["z2"][day_i] + rng_hyg.normal(0.0, 1.9))), 4),
                        "solute_conc": bad_out,
                        "solute_unit": unit,
                        "qa_flag": "SENSOR_DRIFT",
                    }
                    fh.write(json.dumps(rec_bad) + "\n")
                    aud_num += 1
                    drift_aud_count += 1

    # --- FILES 5, 6, 7: facility_shift_seepage_2019_2026.csv + basin_silica_geochemistry_2019_2026.xlsx + nem_regional_dispatch_2019_2026.tsv ---
    s2_csv = TARGET_DIR / "facility_shift_seepage_2019_2026.csv"
    t0_s2 = dt.datetime(2019, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    # Single shared NEM Regional Reference Price per (nem_region, shift_index) across all facilities in the same region
    t_s2 = np.arange(core.N_SHIFTS_S2, dtype=float)
    seas_s2 = np.cos(2.0 * math.pi * (t_s2 - 30.0) / 730.5)
    rrp_nsw1 = np.maximum(24.0, 96.0 + 18.0 * seas_s2 + core._ar1(rng_hyg, core.N_SHIFTS_S2, 0.55, 0.0, 22.0))
    rrp_vic1 = np.maximum(20.0, 84.0 + 16.0 * seas_s2 + core._ar1(rng_hyg, core.N_SHIFTS_S2, 0.55, 0.0, 20.0))
    rrp_map = {"NSW1": rrp_nsw1, "VIC1": rrp_vic1}

    s2_rows = []
    silica_rows = []
    dispatch_rows = []
    sh_num = 1
    assay_num = 1
    disp_num = 1
    bypass_count = 0
    for fac in core.FACILITIES:
        m = FAC_META[fac]
        arr = d2[fac]
        s_unit = m["seepage_unit"]
        tz_mode = m["tz"]
        bypass_shifts = set(int(x) for x in rng_hyg.choice(core.N_SHIFTS_S2, size=89, replace=False))
        for si in range(core.N_SHIFTS_S2):
            u_dt = t0_s2 + dt.timedelta(hours=12 * si)
            utc_str = u_dt.strftime("%Y-%m-%d %H:%M:%S")
            loc_str, tz_lbl = _format_local_ts(u_dt, tz_mode)
            sh_id = f"SH-{sh_num:06d}"
            y_kg = float(arr["y"][si])
            y_out = y_kg / LB_TO_KG if s_unit == "lbs" else y_kg
            s2_rows.append([
                sh_id, m["code"], loc_str, tz_lbl,
                f"{arr['a'][si]:.4f}", f"{arr['x1'][si]:.4f}", f"{arr['x2'][si]:.3f}", f"{arr['x3'][si]:.3f}",
                f"{y_out:.4f}", s_unit, "PASS",
            ])
            iso_yr, iso_wk, _ = u_dt.isocalendar()
            batch_id = f"GEO-{iso_yr}-W{iso_wk:02d}"
            silica_rows.append([
                f"SIL-{assay_num:06d}", m["sub"], m["code"], utc_str, round(float(arr["w"][si]), 4), batch_id,
            ])
            spot_aud = round(float(rrp_map[m["nem"]][si]), 2)
            dispatch_rows.append([
                f"NEM-{disp_num:06d}", m["nem"], m["code"], utc_str, f"{float(arr['z'][si]):.4f}", f"{spot_aud:.2f}",
            ])
            sh_num += 1
            assay_num += 1
            disp_num += 1
            if si in bypass_shifts:
                off_min = int(rng_hyg.integers(137, 444))
                b_dt = u_dt + dt.timedelta(minutes=off_min)
                b_loc, b_tz = _format_local_ts(b_dt, tz_mode)
                b_id = f"SH-{sh_num:06d}"
                bad_kg = float(rng_hyg.uniform(0.8, 4.5))
                bad_out = bad_kg / LB_TO_KG if s_unit == "lbs" else bad_kg
                bad_x1 = max(0.3, float(arr["x1"][si] + rng_hyg.normal(0.0, 0.9)))
                bad_x2 = float(arr["x2"][si] + rng_hyg.normal(0.0, 1.5))
                bad_x3 = float(arr["x3"][si] + rng_hyg.normal(0.0, 3.0))
                s2_rows.append([
                    b_id, m["code"], b_loc, b_tz,
                    f"{float(rng_hyg.uniform(6.0, 24.0)):.4f}", f"{bad_x1:.4f}", f"{bad_x2:.3f}", f"{bad_x3:.3f}",
                    f"{bad_out:.4f}", s_unit, "MAINT_BYPASS",
                ])
                sh_num += 1
                bypass_count += 1

    with open(s2_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "shift_id", "facility_code", "shift_start_local", "tz_label",
            "throughput_tonnes", "wind_speed_ms", "ambient_temp_c", "barometric_hpa",
            "seepage_load", "seepage_unit", "qa_flag",
        ])
        w.writerows(s2_rows)

    wb_sil = openpyxl.Workbook()
    ws_sil = wb_sil.active
    ws_sil.title = "Silica_Assays_2019_2026"
    ws_sil.append(["assay_id", "subcatchment_region", "facility_code", "sample_utc", "dissolved_silica_mg_l", "lab_batch_id"])
    for r in silica_rows:
        ws_sil.append(r)
    sil_xlsx = TARGET_DIR / "basin_silica_geochemistry_2019_2026.xlsx"
    wb_sil.save(str(sil_xlsx))
    postprocess.normalize_ooxml(
        str(sil_xlsx), "Dennis Wells", "Dennis Wells",
        "2027-01-08T09:15:10Z", "2027-01-08T14:28:35Z",
        title="Murray-Murrumbidgee Basin Dissolved Silica Geochemistry Archive 2019-2026",
        excel=True, company=ORG,
    )

    disp_tsv = TARGET_DIR / "nem_regional_dispatch_2019_2026.tsv"
    with open(disp_tsv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["dispatch_ref", "nem_region", "facility_code", "dispatch_utc", "scheduled_dispatch_mw", "regional_spot_aud_mwh"])
        w.writerows(dispatch_rows)

    # --- FILE 8: surge_mitigation_episodes_2021_2026.sqlite (10,500 PASS + 150 SENSOR_FAULT = 10,650 episodes across 30 sub-cells/facility) ---
    s3_db = TARGET_DIR / "surge_mitigation_episodes_2021_2026.sqlite"
    if s3_db.exists():
        s3_db.unlink()
    conn = sqlite3.connect(str(s3_db))
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096")
    cur.execute("""
        CREATE TABLE episodes (
            episode_id TEXT PRIMARY KEY,
            facility_code TEXT NOT NULL,
            subcell_id TEXT NOT NULL,
            onset_date_utc TEXT NOT NULL,
            peak_inflow_z REAL NOT NULL,
            breakthrough_escape REAL NOT NULL,
            escape_unit TEXT NOT NULL,
            qa_flag TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE weekly_stages (
            episode_id TEXT NOT NULL,
            facility_code TEXT NOT NULL,
            stage_week INTEGER NOT NULL,
            surge_index REAL NOT NULL,
            mitigation_active INTEGER NOT NULL,
            PRIMARY KEY (episode_id, stage_week)
        )
    """)
    cur.execute("""
        CREATE TABLE sensor_unit_conventions (
            facility_code TEXT PRIMARY KEY,
            facility_name TEXT NOT NULL,
            logger_id TEXT NOT NULL,
            escape_unit TEXT NOT NULL,
            install_year INTEGER NOT NULL
        )
    """)
    for fac in core.FACILITIES:
        m = FAC_META[fac]
        cur.execute(
            "INSERT INTO sensor_unit_conventions VALUES (?, ?, ?, ?, ?)",
            (m["code"], fac, m["logger"], m["escape_unit"], m["install_yr"]),
        )

    ep_num = 1
    fault_ep_count = 0
    t0_ep = dt.datetime(2021, 1, 4, 0, 0, 0, tzinfo=dt.timezone.utc)
    ep_batch = []
    st_batch = []
    n_cells = core.N_SUBCELLS_S3
    n_per_cell = core.N_EP_PER_CELL_S3
    fault_counts_per_fac = [27, 32, 29, 34, 28]  # varied natural counts summing to 150
    for f_idx, fac in enumerate(core.FACILITIES):
        m = FAC_META[fac]
        arr = d3[fac]
        e_unit = m["escape_unit"]
        fault_eps = set(int(x) for x in rng_hyg.choice(core.N_EPISODES_S3, size=fault_counts_per_fac[f_idx], replace=False))
        # Build irregular non-overlapping onset dates per sub-cell (strides in {29, 30, 31}, max onset <= 2026-11-30)
        cell_offsets = {}
        for c_i in range(n_cells):
            cur_d = int(rng_hyg.integers(0, 12))
            offs = []
            for s_i in range(n_per_cell):
                offs.append(cur_d)
                rem = n_per_cell - 1 - s_i
                max_step = min(32, (2152 - cur_d - rem * 29) if rem > 0 else 31)
                step = int(rng_hyg.integers(29, max(30, max_step + 1)))
                cur_d += step
            cell_offsets[c_i] = offs
        for ei in range(core.N_EPISODES_S3):
            cell_idx = ei // n_per_cell
            seq_idx = ei % n_per_cell
            subcell = f"{m['code']}-C{cell_idx + 1:02d}"
            day_off = cell_offsets[cell_idx][seq_idx]
            onset_dt = t0_ep + dt.timedelta(days=day_off)
            onset_str = onset_dt.strftime("%Y-%m-%d")
            ep_id = f"EP-{ep_num:05d}"
            y_pct = float(arr["y"][ei])
            y_out = round(y_pct / 100.0, 6) if e_unit == "fraction" else round(y_pct, 4)
            ep_batch.append((ep_id, m["code"], subcell, onset_str, round(float(arr["c0"][ei]), 4), y_out, e_unit, "PASS"))
            for wk in range(4):
                st_batch.append((ep_id, m["code"], wk + 1, round(float(arr["L"][ei, wk]), 4), int(arr["A"][ei, wk])))
            ep_num += 1
            if ei in fault_eps:
                bad_id = f"EP-{ep_num:05d}"
                bad_pct = float(rng_hyg.uniform(86.0, 99.4))
                bad_out = round(bad_pct / 100.0, 6) if e_unit == "fraction" else round(bad_pct, 4)
                bad_c0 = float(arr["c0"][ei] + rng_hyg.uniform(-0.9, 1.4))
                bad_subcell = f"{m['code']}-C{((cell_idx + 5) % n_cells) + 1:02d}"
                ep_batch.append((bad_id, m["code"], bad_subcell, onset_str, round(bad_c0, 4), bad_out, e_unit, "SENSOR_FAULT"))
                for wk in range(4):
                    bad_l = float(arr["L"][ei, wk] + rng_hyg.uniform(14.0, 46.0))
                    st_batch.append((bad_id, m["code"], wk + 1, round(bad_l, 4), int(arr["A"][ei, wk])))
                ep_num += 1
                fault_ep_count += 1

    cur.executemany("INSERT INTO episodes VALUES (?, ?, ?, ?, ?, ?, ?, ?)", ep_batch)
    cur.executemany("INSERT INTO weekly_stages VALUES (?, ?, ?, ?, ?)", st_batch)
    conn.commit()
    cur.execute("VACUUM")
    conn.close()

    # --- FILE 9: monitoring_logger_config_2026.json (authentic logger hardware/firmware/unit/QA config) ---
    fw_revs = ["4.2.8", "4.2.8", "4.3.1", "4.2.5", "4.3.1"]
    cfg_json = {
        "network_id": "MMBEIC-BASIN-TELEMETRY-V4",
        "authority": ORG,
        "archive_close_utc": "2026-12-31T23:59:59Z",
        "clock_standards": {"UTC": 0, "AEST": 10, "AEDT": 11},
        "qa_status_codes": {
            "PASS": "Routine validated logger output.",
            "SENSOR_DRIFT": "Post-calibration sonde drift threshold exceeded during automated check.",
            "MAINT_BYPASS": "Manifold bypass valve active during scheduled maintenance.",
            "SENSOR_FAULT": "Surge retention logger telemetry saturation fault.",
        },
        "corridor_loggers": [
            {
                "facility_code": FAC_META[f]["code"],
                "logger_id": FAC_META[f]["logger"],
                "firmware_rev": fw_revs[i],
                "install_year": FAC_META[f]["install_yr"],
                "retention_subcells": n_cells,
                "timezone_mode": FAC_META[f]["tz"],
                "reported_units": {
                    "solute_conc": FAC_META[f]["solute_unit"],
                    "seepage_load": FAC_META[f]["seepage_unit"],
                    "breakthrough_escape": FAC_META[f]["escape_unit"],
                },
            }
            for i, f in enumerate(core.FACILITIES)
        ],
    }
    (TARGET_DIR / "monitoring_logger_config_2026.json").write_text(
        json.dumps(cfg_json, indent=2) + "\n", encoding="utf-8"
    )

    # --- FILE 10: basin_monitoring_station_metadata.xml ---
    root = ET.Element("basin_monitoring_network", authority=ORG_SHORT, order=ORDER_ID, archive_close=ARCHIVE_CLOSE)
    cal_base = dt.date(2026, 7, 6)
    for fac in core.FACILITIES:
        m = FAC_META[fac]
        cal_dt = cal_base + dt.timedelta(days=int(rng_hyg.integers(0, 165)))
        st = ET.SubElement(root, "station", code=m["code"], role="CORRIDOR_AUDIT", jurisdiction=m["state"])
        ET.SubElement(st, "name").text = fac
        ET.SubElement(st, "subcatchment").text = m["sub"]
        ET.SubElement(st, "sonde_model").text = "YSI EXO3 Multi-Parameter"
        ET.SubElement(st, "optical_probe").text = "s::can spectro::lyser V3"
        ET.SubElement(st, "surge_logger").text = m["logger"]
        ET.SubElement(st, "last_calibration_utc").text = cal_dt.strftime("%Y-%m-%d")
    for rm in REF_META:
        cal_dt = cal_base + dt.timedelta(days=int(rng_hyg.integers(0, 165)))
        st = ET.SubElement(root, "station", code=rm["code"], role="REFERENCE_BASELINE", jurisdiction=rm["state"])
        ET.SubElement(st, "name").text = rm["name"]
        ET.SubElement(st, "subcatchment").text = rm["sub"]
        ET.SubElement(st, "sonde_model").text = "YSI EXO3 Multi-Parameter"
        ET.SubElement(st, "optical_probe").text = "s::can spectro::lyser V3"
        ET.SubElement(st, "last_calibration_utc").text = cal_dt.strftime("%Y-%m-%d")
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(str(TARGET_DIR / "basin_monitoring_station_metadata.xml"), encoding="utf-8", xml_declaration=True)

    # --- FILE 11 (Unlabelled Distractor #1): basin_irrigation_allocations_2026.xlsx (authentic July-June Australian water year) ---
    wb_irr = openpyxl.Workbook()
    ws_irr = wb_irr.active
    ws_irr.title = "Irrigation_Entitlements_2026"
    ws_irr.append([
        "determination_id", "valley_district", "state", "entitlement_class",
        "water_year_quarter", "licensed_volume_ml", "seasonal_determination_pct",
        "spot_allocation_aud_per_ml", "primary_crop",
    ])
    districts = [
        ("IRR-NSW-01", "Coleambally Irrigation Area", "NSW", "General Security", 118500, 62.0, 38.0, "Rice and Cotton"),
        ("IRR-NSW-02", "Murrumbidgee Irrigation East", "NSW", "High Security", 64200, 95.0, 95.0, "Citrus and Wine Grapes"),
        ("IRR-NSW-03", "Jemalong Valley District", "NSW", "General Security", 42800, 56.0, 32.0, "Lucerne and Winter Cereal"),
        ("IRR-NSW-04", "Murray Irrigation Berriquin", "NSW", "General Security", 136400, 58.0, 35.0, "Dairy Pasture"),
        ("IRR-VIC-05", "Shepparton Irrigation Area", "VIC", "High Reliability", 78900, 92.0, 74.0, "Orchards and Pome Fruit"),
        ("IRR-VIC-06", "Central Goulburn Channels", "VIC", "High Reliability", 94600, 88.0, 68.0, "Dairy Pasture"),
        ("IRR-VIC-07", "Rochester Campaspe", "VIC", "Low Reliability", 31500, 28.0, 10.0, "Fodder Crops"),
        ("IRR-VIC-08", "Wangaratta Ovens Flats", "VIC", "High Reliability", 26400, 100.0, 86.0, "Viticulture and Hops"),
    ]
    wy_quarters = ["2025-26 Q3", "2025-26 Q4", "2026-27 Q1", "2026-27 Q2"]
    for dc, dname, dst, ecls, vol, det_25_q3, det_26_q1, crop in districts:
        d_q3 = det_25_q3
        d_q4 = min(100.0, round(d_q3 + float(rng_hyg.uniform(2.0, 10.0)), 1))
        d_n1 = det_26_q1
        d_n2 = min(100.0, round(d_n1 + float(rng_hyg.uniform(4.0, 14.0)), 1))
        for qi, (wy_q, det) in enumerate(zip(wy_quarters, [d_q3, d_q4, d_n1, d_n2]), 1):
            prc = round(max(65.0, 295.0 - 1.85 * det + float(rng_hyg.normal(0.0, 14.0))), 2)
            ws_irr.append([f"{dc}-Q{qi}", dname, dst, ecls, wy_q, vol, det, prc, crop])
    irr_xlsx = TARGET_DIR / "basin_irrigation_allocations_2026.xlsx"
    wb_irr.save(str(irr_xlsx))
    postprocess.normalize_ooxml(
        str(irr_xlsx), "Colton Price", "Colton Price",
        "2027-01-05T11:04:18Z", "2027-01-05T15:22:40Z",
        title="Murray-Murrumbidgee Agricultural Irrigation Entitlements 2026",
        excel=True, company=ORG,
    )

    # --- FILE 12 (Unlabelled Distractor #2): river_lock_maintenance_log_2026.txt ---
    lock_lines = [
        f"{ORG} - Navigation Weir and Lock Gate Maintenance Register (2026)",
        "Murray River Navigation Works Log | Prepared by: Robert Benton, Navigation Assets Officer",
        "====================================================================================",
    ]
    weirs = ["Lock 7 Rufus River", "Lock 8 Wangumma", "Lock 9 Kulnine", "Lock 10 Wentworth", "Lock 11 Mildura", "Lock 15 Euston"]
    tasks = [
        "hydraulic miter-gate ram seal inspection",
        "trestle crane winch cable lubrication",
        "navigation buoy solar beacon battery swap",
        "recreational vessel lockage counter calibration",
        "concrete apron timber fender bolt tightening",
        "stop-log lifting beam load-pin verification",
    ]
    cur_lk = dt.date(2026, 1, 5)
    lock_count = 0
    while cur_lk <= dt.date(2026, 12, 28):
        wname = weirs[int(rng_hyg.integers(0, len(weirs)))]
        tname = tasks[int(rng_hyg.integers(0, len(tasks)))]
        # Austral summer peak in recreational vessel lockages, quiet winter Jun-Aug
        doy = cur_lk.timetuple().tm_yday
        v_base = 24.0 + 16.0 * math.cos(2.0 * math.pi * (doy - 15.0) / 365.0)
        vess = int(max(2, round(v_base + float(rng_hyg.normal(0.0, 5.5)))))
        hrs = round(float(rng_hyg.uniform(1.5, 7.0)), 1)
        lock_lines.append(f"{cur_lk.strftime('%Y-%m-%d')} | {wname:18s} | {tname:47s} | labor_hrs={hrs:4.1f} | vessels_passed={vess:2d}")
        lock_count += 1
        cur_lk += dt.timedelta(days=int(rng_hyg.integers(1, 8)))
    (TARGET_DIR / "river_lock_maintenance_log_2026.txt").write_text("\n".join(lock_lines) + "\n", encoding="utf-8")

    return dict(
        drift_ref_count=drift_ref_count,
        drift_aud_count=drift_aud_count,
        bypass_count=bypass_count,
        fault_ep_count=fault_ep_count,
        n_ref_total=len(ref_rows),
        n_aud_total=aud_num - 1,
        n_s2_total=len(s2_rows),
        n_ep_total=len(ep_batch),
        lock_count=lock_count,
    )


# =============================================================================
# 3. SOLVE STRICTLY FROM DISK (TARGET_DIR)
# =============================================================================
def solve_from_disk(target_dir: Path) -> dict:
    """Read raw files from target_dir, perform Layer-1 hygiene, and run golden + 16 variants + wrong routes."""
    # Read register
    q_ann_map, l_cap_map = {}, {}
    with open(target_dir / "basin_facility_register.tsv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["station_role"] == "CORRIDOR_AUDIT":
                fname = row["station_name"]
                q_ann_map[fname] = float(row["statutory_q_ann_gl_yr"])
                l_cap_map[fname] = float(row["statutory_l_cap_t_yr"])

    # --- STEP 1: Read reference CSV & corridor NDJSON from disk ---
    ref_buckets: Dict[str, List[tuple]] = {}
    n_ref_raw, n_ref_drop = 0, 0
    with open(target_dir / "reference_catchment_daily_telemetry_2021_2026.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            n_ref_raw += 1
            if row["qa_flag"] != "PASS":
                n_ref_drop += 1
                continue
            utc_dt = _parse_to_utc(row["obs_timestamp_local"], row["tz_label"])
            y_val = float(row["solute_conc"])
            if row["solute_unit"] == "mg/L":
                y_val *= 1000.0
            ref_buckets.setdefault(row["station_code"], []).append((
                utc_dt, float(row["flow_m3s"]), float(row["runoff_mm"]), float(row["water_temp_c"]),
                float(row["ph_su"]), float(row["baseflow_index"]),
                float(row["specific_conductance_us_cm"]), float(row["optical_a254_abs"]), y_val,
            ))

    ref_data = {}
    for sid, rows in sorted(ref_buckets.items()):
        rows.sort(key=lambda r: r[0])
        arr = np.array([r[1:] for r in rows], dtype=float)
        ref_data[sid] = dict(
            flow=arr[:, 0], runoff=arr[:, 1], wtemp=arr[:, 2], ph=arr[:, 3],
            bfi=arr[:, 4], z1=arr[:, 5], z2=arr[:, 6], y=arr[:, 7],
        )

    aud_buckets: Dict[str, List[tuple]] = {}
    n_aud_raw, n_aud_drop = 0, 0
    with open(target_dir / "corridor_reach_telemetry_2026.ndjson", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            n_aud_raw += 1
            if rec["qa_flag"] != "PASS":
                n_aud_drop += 1
                continue
            utc_dt = _parse_to_utc(rec["obs_timestamp_local"], rec["tz_label"])
            y_val = float(rec["solute_conc"])
            if rec["solute_unit"] == "mg/L":
                y_val *= 1000.0
            aud_buckets.setdefault(rec["facility_name"], []).append((
                utc_dt, float(rec["flow_m3s"]), float(rec["runoff_mm"]), float(rec["water_temp_c"]),
                float(rec["ph_su"]), float(rec["baseflow_index"]),
                float(rec["specific_conductance_us_cm"]), float(rec["optical_a254_abs"]), y_val,
            ))

    aud_data = {}
    for fac in core.FACILITIES:
        rows = sorted(aud_buckets[fac], key=lambda r: r[0])
        arr = np.array([r[1:] for r in rows], dtype=float)
        aud_data[fac] = dict(
            flow=arr[:, 0], runoff=arr[:, 1], wtemp=arr[:, 2], ph=arr[:, 3],
            bfi=arr[:, 4], z1=arr[:, 5], z2=arr[:, 6], y=arr[:, 7],
        )

    r1 = core.s1_fit_and_eval(dict(ref=ref_data, audit=aud_data))

    # --- STEP 2: Read shift CSV + independent silica XLSX + independent NEM dispatch TSV, joined on (facility_code, utc_timestamp) ---
    wb_sil = openpyxl.load_workbook(str(target_dir / "basin_silica_geochemistry_2019_2026.xlsx"), read_only=True, data_only=True)
    sil_map: Dict[Tuple[str, str], float] = {}
    for row in wb_sil["Silica_Assays_2019_2026"].iter_rows(min_row=2, values_only=True):
        sil_map[(str(row[2]), str(row[3]))] = float(row[4])
    wb_sil.close()

    dsp_map: Dict[Tuple[str, str], float] = {}
    with open(target_dir / "nem_regional_dispatch_2019_2026.tsv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            dsp_map[(row["facility_code"], row["dispatch_utc"])] = float(row["scheduled_dispatch_mw"])

    s2_buckets: Dict[str, List[tuple]] = {f: [] for f in core.FACILITIES}
    n_s2_raw, n_s2_drop = 0, 0
    with open(target_dir / "facility_shift_seepage_2019_2026.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            n_s2_raw += 1
            if row["qa_flag"] != "PASS":
                n_s2_drop += 1
                continue
            fcode = row["facility_code"]
            fac = CODE_TO_FAC[fcode]
            utc_dt = _parse_to_utc(row["shift_start_local"], row["tz_label"])
            utc_key = (fcode, utc_dt.strftime("%Y-%m-%d %H:%M:%S"))
            y_kg = float(row["seepage_load"])
            if row["seepage_unit"] == "lbs":
                y_kg *= LB_TO_KG
            s2_buckets[fac].append((
                utc_dt, float(row["wind_speed_ms"]), float(row["ambient_temp_c"]), float(row["barometric_hpa"]),
                float(row["throughput_tonnes"]), sil_map[utc_key], dsp_map[utc_key], y_kg,
            ))

    s2_data = {}
    for fac in core.FACILITIES:
        rows = sorted(s2_buckets[fac], key=lambda r: r[0])
        arr = np.array([r[1:] for r in rows], dtype=float)
        s2_data[fac] = dict(
            x1=arr[:, 0], x2=arr[:, 1], x3=arr[:, 2], a=arr[:, 3], w=arr[:, 4], z=arr[:, 5], y=arr[:, 6],
        )

    r2 = core.s2_fit_and_eval(s2_data)

    # --- STEP 3: Read surge mitigation SQLite from disk ---
    conn = sqlite3.connect(str(target_dir / "surge_mitigation_episodes_2021_2026.sqlite"))
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM episodes")
    n_ep_raw = int(cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM episodes WHERE qa_flag != 'PASS'")
    n_ep_drop = int(cur.fetchone()[0])

    s3_data = {}
    for fac in core.FACILITIES:
        fcode = FAC_META[fac]["code"]
        cur.execute("""
            SELECT e.episode_id, e.peak_inflow_z, e.breakthrough_escape, e.escape_unit,
                   w1.surge_index, w1.mitigation_active,
                   w2.surge_index, w2.mitigation_active,
                   w3.surge_index, w3.mitigation_active,
                   w4.surge_index, w4.mitigation_active
            FROM episodes e
            JOIN weekly_stages w1 ON e.episode_id = w1.episode_id AND w1.stage_week = 1
            JOIN weekly_stages w2 ON e.episode_id = w2.episode_id AND w2.stage_week = 2
            JOIN weekly_stages w3 ON e.episode_id = w3.episode_id AND w3.stage_week = 3
            JOIN weekly_stages w4 ON e.episode_id = w4.episode_id AND w4.stage_week = 4
            WHERE e.facility_code = ? AND e.qa_flag = 'PASS'
            ORDER BY e.episode_id
        """, (fcode,))
        rows = cur.fetchall()
        c0 = np.array([r[1] for r in rows], dtype=float)
        y = np.array([r[2] * 100.0 if r[3] == "fraction" else r[2] for r in rows], dtype=float)
        L = np.column_stack([[r[4] for r in rows], [r[6] for r in rows], [r[8] for r in rows], [r[10] for r in rows]]).astype(float)
        A = np.column_stack([[r[5] for r in rows], [r[7] for r in rows], [r[9] for r in rows], [r[11] for r in rows]]).astype(int)
        s3_data[fac] = dict(c0=c0, L=L, A=A, y=y)
    conn.close()

    r3 = core.s3_fit_and_eval(s3_data)

    # Assemble alternative routes + outward-rounded honest bands + combine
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

    def honest_band(gval: float, fvals: List[float]) -> List[float]:
        lo_f, hi_f = min(fvals + [gval]), max(fvals + [gval])
        w_f = hi_f - lo_f
        lo_raw = min(lo_f - 0.25 * w_f, gval * 0.97)
        hi_raw = max(hi_f + 0.25 * w_f, gval * 1.03)
        # Outward 2dp rounding guarantees strictly >= +/-3.00% on both sides at printed precision
        lo = math.floor(lo_raw * 100.0) / 100.0
        hi = math.ceil(hi_raw * 100.0) / 100.0
        return [round(lo, 2), round(hi, 2)]

    s1_bands = {f: honest_band(g1[f], [tr[0][f] for tr in family_map.values()]) for f in core.FACILITIES}
    s2_bands = {f: honest_band(g2[f], [tr[1][f] for tr in family_map.values()]) for f in core.FACILITIES}
    s3_bands = {f: honest_band(g3[f], [tr[2][f] for tr in family_map.values()]) for f in core.FACILITIES}

    c_golden = core.facility_curtailment_map(g1, g2, g3)
    notches_golden = {f: core.curtailment_notch_label(c_golden[f]) for f in core.FACILITIES}
    notch_pct_map = {"0% Cap": 0.0, "10% Cap": 10.0, "20% Cap": 20.0, "30% Cap": 30.0, "40% Cap": 40.0, "50% Cap": 50.0, "Full Suspension": 100.0}
    l_net_0 = {f: (g3[f] / 100.0) * (g1[f] + g2[f]) for f in core.FACILITIES}
    l_net_cap = {f: (g3[f] / 100.0) * (g1[f] + (1.0 - notch_pct_map[notches_golden[f]] / 100.0) * g2[f]) for f in core.FACILITIES}
    headroom = {f: l_cap_map[f] - l_net_cap[f] for f in core.FACILITIES}

    variant_c = {vk: core.facility_curtailment_map(*tr) for vk, tr in family_map.items()}
    variant_notches = {vk: {f: core.curtailment_notch_label(cm[f]) for f in core.FACILITIES} for vk, cm in variant_c.items()}

    # Wrong composite schedules
    wrong_routes = {
        "reflex_ols": core.facility_curtailment_map(w1["ols_all"], w2["ols_wz"], w3["reg_cond_l"]),
        "rigorous_hgb": core.facility_curtailment_map(w1["hgb_all"], w2["hgb_wz"], w3["hgb_cond_l"]),
        "direct_unadjusted": core.facility_curtailment_map(w1["raw_diff"], w2["ols_no_w"], w3["unadj"]),
        "s1_only_lost": core.facility_curtailment_map(w1["ols_all"], g2, g3),
        "s2_only_lost": core.facility_curtailment_map(g1, w2["ols_wz"], g3),
        "s3_only_lost": core.facility_curtailment_map(g1, g2, w3["reg_cond_l"]),
        "s1_s2_lost": core.facility_curtailment_map(w1["ols_all"], w2["ols_wz"], g3),
        "s1_s3_lost": core.facility_curtailment_map(w1["ols_all"], g2, w3["reg_cond_l"]),
        "s2_s3_lost": core.facility_curtailment_map(g1, w2["ols_wz"], w3["reg_cond_l"]),
        "s1_one_fact_drop_z1": core.facility_curtailment_map(w1["drop_z1_only"], g2, g3),
        "s2_one_fact_naive_2sls": core.facility_curtailment_map(g1, w2["naive_2sls"], g3),
        "s3_one_fact_base_ipw": core.facility_curtailment_map(g1, g2, w3["base_ipw"]),
    }

    return dict(
        r1=r1, r2=r2, r3=r3,
        s1_bands=s1_bands, s2_bands=s2_bands, s3_bands=s3_bands,
        c_golden=c_golden, notches_golden=notches_golden,
        l_net_0=l_net_0, l_net_cap=l_net_cap, headroom=headroom,
        q_ann=q_ann_map, l_cap=l_cap_map,
        family_map=family_map, variant_c=variant_c, variant_notches=variant_notches,
        wrong_routes=wrong_routes,
        qa_counts=dict(
            n_ref_raw=n_ref_raw, n_ref_drop=n_ref_drop, n_ref_valid=n_ref_raw - n_ref_drop,
            n_aud_raw=n_aud_raw, n_aud_drop=n_aud_drop, n_aud_valid=n_aud_raw - n_aud_drop,
            n_s2_raw=n_s2_raw, n_s2_drop=n_s2_drop, n_s2_valid=n_s2_raw - n_s2_drop,
            n_ep_raw=n_ep_raw, n_ep_drop=n_ep_drop, n_ep_valid=n_ep_raw - n_ep_drop,
        ),
    )


# =============================================================================
# 4. DETERMINISTIC CHART HELPERS (STRIPPED PNG METADATA)
# =============================================================================
def _fig_to_png_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)
    return buf.getvalue()


def make_compliance_chart(sol: dict) -> bytes:
    facs = core.FACILITIES
    short = [f.split()[0] for f in facs]
    x = np.arange(len(facs))
    w = 0.26
    l0 = [sol["l_net_0"][f] for f in facs]
    lc = [sol["l_net_cap"][f] for f in facs]
    cap = [sol["l_cap"][f] for f in facs]
    l_wrong = [
        (sol["r3"]["wrong"]["reg_cond_l"][f] / 100.0)
        * (sol["r1"]["wrong"]["ols_all"][f] + sol["r2"]["wrong"]["ols_wz"][f])
        for f in facs
    ]

    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.bar(x - w, l0, width=w, color="#C53030", label="Uncurtailed Net Load L_net(0%)")
    ax.bar(x, lc, width=w, color="#1D4ED8", label="Post-Curtailment L_net(c*)")
    ax.bar(x + w, l_wrong, width=w, color="#94A3B8", label="Standard ML/OLS Uncurtailed (False 0% Cap)")
    for i, cval in enumerate(cap):
        ax.hlines(cval, i - 0.42, i + 0.42, colors="#0F172A", linestyles="--", linewidth=2.0,
                  label="Statutory Ceiling L_cap" if i == 0 else None)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{s}\n({sol['notches_golden'][f]})" for s, f in zip(short, facs)], fontsize=9)
    ax.set_ylabel("Annual Net Corridor Discharge (t/yr)", fontsize=9.5)
    ax.set_title("2027 Facility Net Discharge vs. Statutory License Ceilings", fontsize=11, fontweight="bold", color="#102A43")
    ax.set_ylim(0, 18.0)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(fontsize=8, loc="upper right", frameon=True)
    return _fig_to_png_bytes(fig)


def make_step_comparison_chart(sol: dict) -> bytes:
    facs = core.FACILITIES
    short = [f.split()[0] for f in facs]
    x = np.arange(len(facs))
    w = 0.34
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.4))

    axes[0].bar(x - w / 2, [sol["r1"]["golden"][f] for f in facs], width=w, color="#1D4ED8", label="Invariant Baseline")
    axes[0].bar(x + w / 2, [sol["r1"]["wrong"]["ols_all"][f] for f in facs], width=w, color="#94A3B8", label="Full-Telemetry OLS")
    axes[0].set_title("Step 1: Diffuse Excess D_amb (t/yr)", fontsize=9.5, fontweight="bold")
    axes[0].set_xticks(x); axes[0].set_xticklabels(short, fontsize=8, rotation=15)
    axes[0].grid(axis="y", linestyle=":", alpha=0.5); axes[0].legend(fontsize=7.5)

    axes[1].bar(x - w / 2, [sol["r2"]["golden"][f] for f in facs], width=w, color="#047857", label="Proximal Bridge")
    axes[1].bar(x + w / 2, [sol["r2"]["wrong"]["ols_wz"][f] for f in facs], width=w, color="#94A3B8", label="Direct Proxy OLS")
    axes[1].set_title("Step 2: Operational Fugitive F_0 (t/yr)", fontsize=9.5, fontweight="bold")
    axes[1].set_xticks(x); axes[1].set_xticklabels(short, fontsize=8, rotation=15)
    axes[1].grid(axis="y", linestyle=":", alpha=0.5); axes[1].legend(fontsize=7.5)

    axes[2].bar(x - w / 2, [sol["r3"]["golden"][f] for f in facs], width=w, color="#B45309", label="Sequential G-Method")
    axes[2].bar(x + w / 2, [sol["r3"]["wrong"]["reg_cond_l"][f] for f in facs], width=w, color="#94A3B8", label="Telemetry-Cond. OLS")
    axes[2].set_title("Step 3: Residual Escape r_res (%)", fontsize=9.5, fontweight="bold")
    axes[2].set_xticks(x); axes[2].set_xticklabels(short, fontsize=8, rotation=15)
    axes[2].set_ylim(0, 75); axes[2].grid(axis="y", linestyle=":", alpha=0.5); axes[2].legend(fontsize=7.5)

    fig.tight_layout()
    return _fig_to_png_bytes(fig)


def make_margin_chart(sol: dict) -> bytes:
    facs = core.FACILITIES
    short = [f.split()[0] for f in facs]
    y_pos = np.arange(len(facs))
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    for notch in (10, 20, 30, 40):
        ax.axvline(notch, color="#CBD5E1", linestyle="--", linewidth=1.1)
    for i, f in enumerate(facs):
        vals = [sol["variant_c"][vk][f] for vk in sol["variant_c"]]
        lo, hi = min(vals), max(vals)
        g = sol["c_golden"][f]
        ax.plot([lo, hi], [i, i], color="#1D4ED8", linewidth=4.5, solid_capstyle="round",
                label="Alternative Estimator Range" if i == 0 else None)
        ax.scatter([g], [i], color="#0F172A", s=55, zorder=5, label="Primary Estimate" if i == 0 else None)
        ax.text(hi + 0.8, i, f"{g:.2f}% -> {sol['notches_golden'][f]}", va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(y_pos); ax.set_yticklabels(short, fontsize=9)
    ax.set_xlim(5, 48)
    ax.set_xlabel("Break-Even Throughput Curtailment c_req (%)", fontsize=9.5)
    ax.set_title("Estimator Stability vs. Statutory 10-Point Curtailment Boundaries", fontsize=10.5, fontweight="bold", color="#102A43")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="x", linestyle=":", alpha=0.4)
    return _fig_to_png_bytes(fig)


# =============================================================================
# 5. BUILD GOLDEN DELIVERABLES (CSV + 6-SHEET XLSX + 8-SLIDE PPTX)
# =============================================================================
def build_goldens(sol: dict) -> str:
    if GOLDEN_DIR.exists():
        shutil.rmtree(GOLDEN_DIR)
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)

    schedule_summary = (
        "Adopt statutory 2027 throughput curtailment caps: "
        + ", ".join(f"{f} {sol['notches_golden'][f]}" for f in core.FACILITIES)
        + "."
    )

    qa = sol["qa_counts"]
    margins_base = [min(abs(sol["c_golden"][f] - l) for l in core.NOTCH_LINES) for f in core.FACILITIES]
    single_step_keys = [k for k in sol["variant_c"] if not k.startswith("V15_") and not k.startswith("V16_")]
    min_alt_margin = min(
        min(abs(sol["variant_c"][vk][f] - l) for l in core.NOTCH_LINES)
        for vk in single_step_keys for f in core.FACILITIES
    )
    lock_entries = max(0, len((TARGET_DIR / "river_lock_maintenance_log_2026.txt").read_text(encoding="utf-8").splitlines()) - 3)

    # --- GOLDEN 1: corridor_curtailment_schedule_2027.csv ---
    csv_path = GOLDEN_DIR / "corridor_curtailment_schedule_2027.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "facility_code", "facility_name", "state_jurisdiction", "statutory_l_cap_t_yr",
            "diffuse_ambient_excess_d_amb_t_yr", "operational_fugitive_f0_t_yr",
            "surge_residual_escape_r_res_pct", "breakeven_curtailment_c_req_pct",
            "statutory_curtailment_cap", "post_curtailment_net_load_t_yr",
            "compliance_headroom_t_yr", "governing_curtailment_schedule",
        ])
        for f in core.FACILITIES:
            m = FAC_META[f]
            w.writerow([
                m["code"], f, m["state"], f"{sol['l_cap'][f]:.2f}",
                f"{sol['r1']['golden'][f]:.4f}", f"{sol['r2']['golden'][f]:.4f}",
                f"{sol['r3']['golden'][f]:.4f}", f"{sol['c_golden'][f]:.4f}",
                sol["notches_golden"][f], f"{sol['l_net_cap'][f]:.4f}",
                f"{sol['headroom'][f]:.4f}", schedule_summary,
            ])

    # --- GOLDEN 2: corridor_anomaly_audit_2027.xlsx (6 clean analyst sheets) ---
    wb = openpyxl.Workbook()
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_title = Font(name="Calibri", size=13, bold=True, color="102A43")
    f_sub = Font(name="Calibri", size=9.5, italic=True, color="486581")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1F2933")
    f_reg = Font(name="Calibri", size=10, color="1F2933")
    fill_navy = PatternFill("solid", fgColor="102A43")
    fill_ice = PatternFill("solid", fgColor="EBF4FF")
    fill_alt = PatternFill("solid", fgColor="F8FAFC")
    fill_banner = PatternFill("solid", fgColor="DBEAFE")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_table(ws, r_start: int, r_end: int, c_end: int):
        for r in range(r_start, r_end + 1):
            for c in range(1, c_end + 1):
                cell = ws.cell(r, c)
                cell.border = bdr
                if r == r_start:
                    cell.font = f_hdr
                    cell.fill = fill_navy
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else:
                    cell.font = f_reg
                    if (r - r_start) % 2 == 0:
                        cell.fill = fill_alt
                    cell.alignment = Alignment(horizontal="right" if isinstance(cell.value, (int, float)) or str(cell.value or "").startswith("=") else "left", vertical="center")

    def autosize(ws, widths: Dict[int, float]):
        ws.views.sheetView[0].showGridLines = True
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        for ci, wv in widths.items():
            ws.column_dimensions[get_column_letter(ci)].width = wv

    # Sheet 1: 00 Curtailment Schedule
    ws0 = wb.active
    ws0.title = "00 Curtailment Schedule"
    ws0["A1"] = f"{ORG} - 2027 Statutory Throughput Curtailment Schedule ({ORDER_ID})"
    ws0["A1"].font = f_title
    ws0["A2"] = f"Filing Date: {FILING_DATE} | Archive Close: {ARCHIVE_CLOSE} UTC | Prepared by: Elizabeth Keller"
    ws0["A2"].font = f_sub
    ws0["A4"] = f"GOVERNING SCHEDULE: {schedule_summary}"
    ws0["A4"].font = Font(name="Calibri", size=10.5, bold=True, color="102A43")
    ws0["A4"].fill = fill_banner
    ws0.merge_cells("A4:K4")

    hdr0 = [
        "Code", "Facility", "State", "L_cap (t/yr)", "D_amb (t/yr)", "F_0 (t/yr)",
        "r_res (%)", "L_net(0%) (t/yr)", "c_req (%)", "Statutory Cap", "L_net(c*) (t/yr)",
    ]
    ws0.append([]); ws0.append(hdr0)
    notch_val = {"0% Cap": 0.0, "10% Cap": 10.0, "20% Cap": 20.0, "30% Cap": 30.0, "40% Cap": 40.0, "50% Cap": 50.0, "Full Suspension": 100.0}
    for idx, f in enumerate(core.FACILITIES):
        r = 7 + idx
        m = FAC_META[f]
        c_star_num = notch_val[sol["notches_golden"][f]]
        ws0.append([
            m["code"], f, m["state"], sol["l_cap"][f],
            round(sol["r1"]["golden"][f], 4), round(sol["r2"]["golden"][f], 4), round(sol["r3"]["golden"][f], 4),
            f"=(G{r}/100)*(E{r}+F{r})",
            f"=100*(1-((D{r}/(G{r}/100))-E{r})/F{r})",
            sol["notches_golden"][f],
            f"=(G{r}/100)*(E{r}+(1-{c_star_num/100.0:.2f})*F{r})",
        ])
    style_table(ws0, 6, 11, 11)
    for r in range(7, 12):
        for ci in (4, 5, 6, 7, 8, 9, 11):
            ws0.cell(r, ci).number_format = "0.00"
        ws0.cell(r, 10).font = f_bold
        ws0.cell(r, 10).fill = fill_ice
        ws0.cell(r, 10).alignment = Alignment(horizontal="center")

    comp_png = make_compliance_chart(sol)
    ch0 = BarChart()
    ch0.type = "col"
    ch0.grouping = "clustered"
    ch0.title = "Facility Net Discharge (0% vs Statutory Cap) vs License Ceiling (t/yr)"
    ch0.y_axis.title = "Net Discharge (t/yr)"
    ch0.x_axis.title = "Corridor Facility"
    cats0 = Reference(ws0, min_col=2, min_row=7, max_row=11)
    ch0.add_data(Reference(ws0, min_col=8, min_row=6, max_row=11), titles_from_data=True)
    ch0.add_data(Reference(ws0, min_col=11, min_row=6, max_row=11), titles_from_data=True)
    ch0.add_data(Reference(ws0, min_col=4, min_row=6, max_row=11), titles_from_data=True)
    ch0.set_categories(cats0)
    ch0.width = 21.0
    ch0.height = 10.0
    ws0.add_chart(ch0, "A14")
    autosize(ws0, {1: 12, 2: 20, 3: 8, 4: 13, 5: 14, 6: 13, 7: 11, 8: 15, 9: 12, 10: 14, 11: 15})

    # Sheet 2: 01 Ambient Excess
    ws1 = wb.create_sheet("01 Ambient Excess")
    ws1["A1"] = "Step 1 Audit: Diffuse Ambient Excess Load D_amb_i (t/yr)"
    ws1["A1"].font = f_title
    ws1["A2"] = f"Natural hydrological subset S* = {{log(flow), runoff, water_temp, pH, baseflow_index}} trained on 12 reference catchments ({qa['n_ref_valid']:,} valid daily rows)"
    ws1["A2"].font = f_sub
    ws1.append([])
    ws1.append(["Facility", "Q_ann (GL/yr)", "Primary D_amb (t/yr)", "Band Low", "Band High", "Ridge", "Huber", "Spline GAM", "Causal HistGBT", "Full-Sonde OLS", "Full-Sonde HistGBT", "Raw Unadjusted"])
    for f in core.FACILITIES:
        b = sol["s1_bands"][f]
        ws1.append([
            f, sol["q_ann"][f], round(sol["r1"]["golden"][f], 4), b[0], b[1],
            round(sol["r1"]["variants"]["ridge"][f], 4), round(sol["r1"]["variants"]["huber"][f], 4),
            round(sol["r1"]["variants"]["gam_spline"][f], 4), round(sol["r1"]["variants"]["hgb_causal"][f], 4),
            round(sol["r1"]["wrong"]["ols_all"][f], 4), round(sol["r1"]["wrong"]["hgb_all"][f], 4),
            round(sol["r1"]["wrong"]["raw_diff"][f], 4),
        ])
    style_table(ws1, 4, 9, 12)
    for r in range(5, 10):
        for ci in range(2, 13):
            ws1.cell(r, ci).number_format = "0.000" if ci > 2 else "0.0"

    d1d = sol["r1"]["diag"]
    ws1.append([]); ws1.append(["Diagnostic Check", "Full-Telemetry {X, Z1, Z2}", "Hydrological Subset {X}", "Interpretation"])
    ws1.append(["5-Fold Shuffled CV RMSE (ug/L, seed=42)", round(d1d["cv5_all"], 4), round(d1d["cv5_causal"], 4), "Full model wins random CV via reactive downstream sondes"])
    ws1.append(["Leave-One-Station-Out GroupKFold RMSE", round(d1d["gcv_all"], 4), round(d1d["gcv_causal"], 4), "Full model wins station-holdout CV despite non-invariance"])
    ws1.append(["Cross-Station Residual ANOVA F (p-val)", f"{d1d['f_all']:.1f} (p={d1d['p_all']:.1e})", f"{d1d['f_causal']:.2f} (p={d1d['p_causal']:.3f})", "Only {X} yields station-invariant reference residuals"])
    ws1.append(["Temporal Lead-Lag t: Y(t-1) -> Z1 / Z2", f"{d1d['t_y_to_z1']:+.1f} / {d1d['t_y_to_z2']:+.1f}", "N/A", "Dissolved solute drives next-day sonde readings"])
    ws1.append(["Temporal Lead-Lag t: Z1 / Z2(t-1) -> Y", f"{d1d['t_z1_to_y']:+.2f} / {d1d['t_z2_to_y']:+.2f}", "N/A", "Zero causal effect from sondes to dissolved solute"])
    style_table(ws1, 11, 16, 4)
    autosize(ws1, {1: 38, 2: 24, 3: 24, 4: 48, 5: 12, 6: 12, 7: 12, 8: 12, 9: 15, 10: 15, 11: 17, 12: 15})

    # Sheet 3: 02 Operational Fugitive
    ws2 = wb.create_sheet("02 Operational Fugitive")
    ws2["A1"] = "Step 2 Audit: Unmitigated Operational Fugitive Load F_0_i (t/yr)"
    ws2["A1"].font = f_title
    ws2["A2"] = f"Proximal dual-proxy outcome bridge across {qa['n_s2_valid']:,} valid 12-hour shifts (2019-2026, 730 shifts/yr)"
    ws2["A2"].font = f_sub
    ws2.append([])
    ws2.append(["Facility", "Primary F_0 (t/yr)", "Band Low", "Band High", "Proximal GMM", "Dual Bridge", "DR-AIPW", "Spline 2SLS", "Direct OLS (W,Z)", "Direct HistGBT", "Naive 2SLS (Z->A)", "Direct R^2", "First-Stage F(W~Z)"])
    for f in core.FACILITIES:
        b = sol["s2_bands"][f]
        d2d = sol["r2"]["diag"][f]
        ws2.append([
            f, round(sol["r2"]["golden"][f], 4), b[0], b[1],
            round(sol["r2"]["variants"]["pgmm"][f], 4), round(sol["r2"]["variants"]["tipw"][f], 4),
            round(sol["r2"]["variants"]["draipw"][f], 4), round(sol["r2"]["variants"]["pspline"][f], 4),
            round(sol["r2"]["wrong"]["ols_wz"][f], 4), round(sol["r2"]["wrong"]["hgb_wz"][f], 4),
            round(sol["r2"]["wrong"]["naive_2sls"][f], 4), round(d2d["r2_direct_wz"], 4), round(d2d["first_stage_F_w_on_z"], 1),
        ])
    style_table(ws2, 4, 9, 13)
    for r in range(5, 10):
        for ci in range(2, 13):
            ws2.cell(r, ci).number_format = "0.000"
        ws2.cell(r, 13).number_format = "0.0"
    autosize(ws2, {1: 20, 2: 16, 3: 11, 4: 11, 5: 14, 6: 13, 7: 12, 8: 13, 9: 16, 10: 15, 11: 17, 12: 12, 13: 18})

    # Sheet 4: 03 Surge Mitigation
    ws3 = wb.create_sheet("03 Surge Mitigation")
    ws3["A1"] = "Step 3 Audit: Continuous Surge-Mitigation Residual Escape r_res_i (%)"
    ws3["A1"].font = f_title
    ws3["A2"] = f"Sequential g-identification across {qa['n_ep_valid']:,} valid 4-week surge episodes ({qa['n_ep_valid'] * 4:,} stage-weeks, 2021-2026)"
    ws3["A2"].font = f_sub
    ws3.append([])
    ws3.append(["Facility", "Primary r_res (%)", "Band Low", "Band High", "Quad ICE", "Stab. IPTW MSM", "DR-AIPW", "SNMM G-Est", "L-Cond. OLS", "L-Cond. HistGBT", "Base-Only IPW", "L-Cond R^2", "t(A1 -> L2)"])
    for f in core.FACILITIES:
        b = sol["s3_bands"][f]
        d3d = sol["r3"]["diag"][f]
        ws3.append([
            f, round(sol["r3"]["golden"][f], 4), b[0], b[1],
            round(sol["r3"]["variants"]["ice_quad"][f], 4), round(sol["r3"]["variants"]["iptw_msm"][f], 4),
            round(sol["r3"]["variants"]["dr_aipw"][f], 4), round(sol["r3"]["variants"]["snmm_g"][f], 4),
            round(sol["r3"]["wrong"]["reg_cond_l"][f], 4), round(sol["r3"]["wrong"]["hgb_cond_l"][f], 4),
            round(sol["r3"]["wrong"]["base_ipw"][f], 4), round(d3d["r2_cond_l"], 4), round(d3d["t_a1_to_l2"], 1),
        ])
    style_table(ws3, 4, 9, 13)
    for r in range(5, 10):
        for ci in range(2, 13):
            ws3.cell(r, ci).number_format = "0.00" if ci != 12 else "0.000"
        ws3.cell(r, 13).number_format = "0.0"
    autosize(ws3, {1: 20, 2: 15, 3: 11, 4: 11, 5: 12, 6: 15, 7: 12, 8: 13, 9: 13, 10: 15, 11: 14, 12: 12, 13: 13})

    # Sheet 5: 04 Compliance Margins
    ws4 = wb.create_sheet("04 Compliance Margins")
    ws4["A1"] = "Compliance Ceiling Headroom and Multi-Estimator Stability Audit"
    ws4["A1"].font = f_title
    ws4["A2"] = "Every defensible causal specification across all three stages yields the identical 5-facility statutory curtailment schedule."
    ws4["A2"].font = f_sub
    ws4.append([])
    ws4.append(["Facility", "Statutory Cap", "Primary c_req (%)", "Alt. Est. Min (%)", "Alt. Est. Max (%)", "Estimator Spread (pp)", "Primary Boundary Margin (pp)", "Post-Cap L_net (t/yr)", "License L_cap (t/yr)", "Headroom (t/yr)"])
    for f in core.FACILITIES:
        vals = [sol["variant_c"][vk][f] for vk in sol["variant_c"]]
        g = sol["c_golden"][f]
        sp = max(abs(v - g) for v in vals)
        mg = min(abs(g - l) for l in core.NOTCH_LINES)
        ws4.append([
            f, sol["notches_golden"][f], round(g, 4), round(min(vals), 4), round(max(vals), 4),
            round(sp, 4), round(mg, 4), round(sol["l_net_cap"][f], 4), sol["l_cap"][f], round(sol["headroom"][f], 4),
        ])
    style_table(ws4, 4, 9, 10)
    for r in range(5, 10):
        for ci in range(3, 11):
            ws4.cell(r, ci).number_format = "0.00"
    mg_png = make_margin_chart(sol)
    ch4 = BarChart()
    ch4.type = "bar"
    ch4.grouping = "clustered"
    ch4.title = "Alternative Estimator Spread vs Nearest Statutory Boundary Margin (pp)"
    ch4.x_axis.title = "Percentage Points (pp)"
    cats4 = Reference(ws4, min_col=1, min_row=5, max_row=9)
    ch4.add_data(Reference(ws4, min_col=6, min_row=4, max_row=9), titles_from_data=True)
    ch4.add_data(Reference(ws4, min_col=7, min_row=4, max_row=9), titles_from_data=True)
    ch4.set_categories(cats4)
    ch4.width = 20.0
    ch4.height = 9.5
    ws4.add_chart(ch4, "A12")
    autosize(ws4, {1: 20, 2: 14, 3: 16, 4: 17, 5: 17, 6: 20, 7: 26, 8: 18, 9: 16, 10: 14})

    # Sheet 6: 05 Method Checks & Sources
    ws5 = wb.create_sheet("05 Method Checks & Sources")
    ws5["A1"] = "Data Conformance, QA Exclusions, and Source Register"
    ws5["A1"].font = f_title
    ws5["A2"] = "Exact input inventory and QA disposition under Compliance Order MMB-2027-11 Section 1"
    ws5["A2"].font = f_sub
    ws5.append([])
    ws5.append(["Input File", "Format", "Rows / Records", "Excluded QA", "Valid Used", "Compliance Role"])
    src_rows = [
        ["mmbeic_compliance_order_2027.pdf", "PDF", 2, 0, 2, "Governing statutory order (ceilings, definitions, QA rules)"],
        ["basin_facility_register.tsv", "TSV", 17, 0, 17, "Authoritative Q_ann, L_cap, unit & timezone register"],
        ["reference_catchment_daily_telemetry_2021_2026.csv", "CSV", qa["n_ref_raw"], qa["n_ref_drop"], qa["n_ref_valid"], "Step 1 unimpacted reference catchment baseline (SENSOR_DRIFT dropped)"],
        ["corridor_reach_telemetry_2026.ndjson", "NDJSON", qa["n_aud_raw"], qa["n_aud_drop"], qa["n_aud_valid"], "Step 1 audited 2026 corridor reach telemetry (SENSOR_DRIFT dropped)"],
        ["facility_shift_seepage_2019_2026.csv", "CSV", qa["n_s2_raw"], qa["n_s2_drop"], qa["n_s2_valid"], "Step 2 12-hour operational throughput & seepage (MAINT_BYPASS dropped)"],
        ["basin_silica_geochemistry_2019_2026.xlsx", "XLSX", qa["n_s2_valid"], 0, qa["n_s2_valid"], "Step 2 dissolved silica geochemistry assays joined on facility + UTC"],
        ["nem_regional_dispatch_2019_2026.tsv", "TSV", qa["n_s2_valid"], 0, qa["n_s2_valid"], "Step 2 regional NEM dispatch archive joined on facility + UTC"],
        ["surge_mitigation_episodes_2021_2026.sqlite", "SQLite", qa["n_ep_raw"], qa["n_ep_drop"], qa["n_ep_valid"], "Step 3 4-week episodic surge mitigation archive (SENSOR_FAULT dropped)"],
        ["monitoring_logger_config_2026.json", "JSON", 5, 0, 5, "Corridor logger hardware, firmware, timezone, unit, and QA metadata"],
        ["basin_monitoring_station_metadata.xml", "XML", 17, 0, 17, "Station instrumentation and calibration verification records"],
        ["basin_irrigation_allocations_2026.xlsx", "XLSX", 32, 32, 0, "Non-industrial agricultural water entitlements (outside Section 1 scope)"],
        ["river_lock_maintenance_log_2026.txt", "TXT", lock_entries, lock_entries, 0, "Non-industrial navigation river-lock log (outside Section 1 scope)"],
    ]
    for sr in src_rows:
        ws5.append(sr)
    style_table(ws5, 4, 16, 6)
    autosize(ws5, {1: 46, 2: 10, 3: 15, 4: 13, 5: 13, 6: 64})

    xlsx_path = GOLDEN_DIR / "corridor_anomaly_audit_2027.xlsx"
    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path), "Elizabeth Keller", "Elizabeth Keller",
        "2027-01-22T10:15:10Z", "2027-01-22T12:40:25Z",
        title="MMBEIC 2027 Corridor Curtailment Engineering Audit Workbook",
        excel=True, company=ORG,
    )

    # --- GOLDEN 3: corridor_commission_briefing_2027.pptx (8 clean 16:9 Commission slides) ---
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    NAVY = RGBColor(0x10, 0x2A, 0x43)
    BLUE = RGBColor(0x1D, 0x4E, 0xD8)
    SLATE = RGBColor(0x33, 0x4E, 0x68)
    LIGHT = RGBColor(0xF0, 0xF4, 0xF8)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    DARK = RGBColor(0x1F, 0x29, 0x33)

    def add_header(slide, title_txt: str, sub_txt: str):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        bar.fill.solid(); bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.45))
        p = tb.text_frame.paragraphs[0]
        p.text = title_txt; p.font.size = Pt(21); p.font.bold = True; p.font.color.rgb = WHITE; p.font.name = "Calibri"
        sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.62), Inches(12.2), Inches(0.32))
        sp = sb.text_frame.paragraphs[0]
        sp.text = sub_txt; sp.font.size = Pt(11); sp.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE); sp.font.name = "Calibri"

    def add_footer(slide, page_num: int):
        fb = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.28))
        fp = fb.text_frame.paragraphs[0]
        fp.text = f"{ORG} | Compliance Order {ORDER_ID} | Slide {page_num} of 8"
        fp.font.size = Pt(9); fp.font.color.rgb = SLATE; fp.font.name = "Calibri"

    def add_table(slide, rows: List[List[str]], left: float, top: float, width: float, height: float, font_pt: float = 10.0):
        t_shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top), Inches(width), Inches(height))
        tbl = t_shape.table
        for ri, row in enumerate(rows):
            for ci, val in enumerate(row):
                cell = tbl.cell(ri, ci)
                cell.text = str(val)
                p = cell.text_frame.paragraphs[0]
                p.font.name = "Calibri"; p.font.size = Pt(font_pt)
                if ri == 0:
                    cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
                    p.font.bold = True; p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
                else:
                    cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else LIGHT
                    p.font.color.rgb = DARK
                    p.alignment = PP_ALIGN.LEFT if ci <= 1 else PP_ALIGN.RIGHT
        return tbl

    # Slide 1: Decision-First Opening
    s1 = prs.slides.add_slide(blank)
    add_header(s1, "2027 Statutory Corridor Curtailment Schedule (Order MMB-2027-11)",
               f"{ORG} | Commission Compliance Briefing | 22 January 2027")
    banner = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.25), Inches(12.2), Inches(0.95))
    banner.fill.solid(); banner.fill.fore_color.rgb = RGBColor(0xDB, 0xEA, 0xFE)
    banner.line.color.rgb = BLUE
    bt = banner.text_frame; bt.word_wrap = True
    bp = bt.paragraphs[0]
    bp.text = f"RECOMMENDED STATUTORY SCHEDULE: {schedule_summary}"
    bp.font.name = "Calibri"; bp.font.size = Pt(14.5); bp.font.bold = True; bp.font.color.rgb = NAVY

    rows1 = [["Code", "Facility", "D_amb (t/yr)", "F_0 (t/yr)", "r_res (%)", "c_req (%)", "Statutory Cap", "L_net(c*) / L_cap"]]
    for f in core.FACILITIES:
        rows1.append([
            FAC_META[f]["code"], f, f"{sol['r1']['golden'][f]:.2f}", f"{sol['r2']['golden'][f]:.2f}",
            f"{sol['r3']['golden'][f]:.2f}%", f"{sol['c_golden'][f]:.2f}%", sol["notches_golden"][f],
            f"{sol['l_net_cap'][f]:.2f} / {sol['l_cap'][f]:.2f}",
        ])
    add_table(s1, rows1, 0.55, 2.45, 12.2, 3.3, font_pt=11.0)
    nb1 = s1.shapes.add_textbox(Inches(0.55), Inches(5.95), Inches(12.2), Inches(1.0))
    nb1.text_frame.word_wrap = True
    np1 = nb1.text_frame.paragraphs[0]
    np1.text = (
        "All five facilities exceed their statutory net discharge ceilings at 0% curtailment once reactive downstream sondes, "
        f"regional stagnation confounding, and episodic surge feedback are properly resolved. Primary estimates sit {min(margins_base):.2f} to "
        f"{max(margins_base):.2f} pp inside their assigned 10-point statutory bands (minimum single-step alternative margin {min_alt_margin:.2f} pp)."
    )
    np1.font.name = "Calibri"; np1.font.size = Pt(11.5); np1.font.color.rgb = DARK
    add_footer(s1, 1)

    # Slide 2: Compliance Load Chart
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Uncurtailed Exceedances vs. Post-Curtailment Compliance",
               "Standard predictive models understate net corridor discharge and falsely clear all five facilities at 0% Cap")
    s2.shapes.add_picture(io.BytesIO(comp_png), Inches(0.75), Inches(1.25), width=Inches(11.6))
    add_footer(s2, 2)

    # Slide 3: Step 1 Audit
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Step 1: Diffuse Ambient Excess Load (D_amb_i)",
               "Natural catchment hydrology separates true corridor excess from downstream sonde contamination")
    d1d = sol["r1"]["diag"]
    rows3 = [["Facility", "Q_ann (GL/yr)", "Primary D_amb (t/yr)", "Honest Band", "Full-Sonde OLS", "Full-Sonde HistGBT", "Raw Unadjusted"]]
    for f in core.FACILITIES:
        b = sol["s1_bands"][f]
        rows3.append([
            f, f"{sol['q_ann'][f]:.0f}", f"{sol['r1']['golden'][f]:.3f}", f"[{b[0]:.2f}, {b[1]:.2f}]",
            f"{sol['r1']['wrong']['ols_all'][f]:.3f}", f"{sol['r1']['wrong']['hgb_all'][f]:.3f}",
            f"{sol['r1']['wrong']['raw_diff'][f]:.3f}",
        ])
    add_table(s3, rows3, 0.55, 1.35, 12.2, 3.0, font_pt=10.5)
    t3 = s3.shapes.add_textbox(Inches(0.55), Inches(4.65), Inches(12.2), Inches(2.2))
    t3.text_frame.word_wrap = True
    p3 = t3.text_frame.paragraphs[0]
    p3.text = (
        f"Key Structural Proof on 12 Reference Catchments ({qa['n_ref_valid']:,} valid daily rows):\n"
        f"- 5-Fold Shuffled CV RMSE (seed=42): Full {{X, Z1, Z2}} = {d1d['cv5_all']:.3f} vs. Hydrological {{X}} = {d1d['cv5_causal']:.3f} ug/L.\n"
        f"- Leave-One-Station-Out GroupKFold CV: Full = {d1d['gcv_all']:.3f} vs. Hydrological = {d1d['gcv_causal']:.3f} ug/L.\n"
        f"- Cross-Station Residual ANOVA: Full F = {d1d['f_all']:.1f} (p < 1e-300) vs. Hydrological F = {d1d['f_causal']:.2f} (p = {d1d['p_causal']:.3f}).\n"
        f"- Daily Lead-Lag Causality: Y(t-1) -> Z1/Z2 t = {d1d['t_y_to_z1']:+.1f} / {d1d['t_y_to_z2']:+.1f} vs. Z1/Z2(t-1) -> Y t = {d1d['t_z1_to_y']:+.2f} / {d1d['t_z2_to_y']:+.2f}."
    )
    p3.font.name = "Calibri"; p3.font.size = Pt(11.5); p3.font.color.rgb = DARK
    add_footer(s3, 3)

    # Slide 4: Step 2 Audit
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Step 2: Unmitigated Operational Fugitive Load (F_0_i)",
               "Dual-proxy proximal bridging resolves regional stagnation without violating IV exclusion")
    rows4 = [["Facility", "Proximal 2SLS (t/yr)", "Honest Band", "Proximal GMM / DR", "Direct OLS (W,Z)", "Direct HistGBT", "Naive 2SLS (Z->A)", "First-Stage F"]]
    for f in core.FACILITIES:
        b = sol["s2_bands"][f]
        rows4.append([
            f, f"{sol['r2']['golden'][f]:.3f}", f"[{b[0]:.2f}, {b[1]:.2f}]",
            f"{sol['r2']['variants']['pgmm'][f]:.2f} / {sol['r2']['variants']['draipw'][f]:.2f}",
            f"{sol['r2']['wrong']['ols_wz'][f]:.3f}", f"{sol['r2']['wrong']['hgb_wz'][f]:.3f}",
            f"{sol['r2']['wrong']['naive_2sls'][f]:.2f}", f"{sol['r2']['diag'][f]['first_stage_F_w_on_z']:.0f}",
        ])
    add_table(s4, rows4, 0.55, 1.35, 12.2, 3.0, font_pt=10.0)
    t4 = s4.shapes.add_textbox(Inches(0.55), Inches(4.65), Inches(12.2), Inches(2.2))
    t4.text_frame.word_wrap = True
    p4 = t4.text_frame.paragraphs[0]
    d2_0 = sol["r2"]["diag"][core.FACILITIES[0]]
    nv_min = min(sol["r2"]["wrong"]["naive_2sls"].values())
    nv_max = max(sol["r2"]["wrong"]["naive_2sls"].values())
    p4.text = (
        f"Key Structural Proof on {qa['n_s2_valid']:,} Valid 12-Hour Shifts (2019-2026):\n"
        f"- Direct proxy control Y ~ A + X + W + Z attains R^2 = {d2_0['r2_direct_wz']:.3f} yet understates F_0 by ~40-50% because noisy silica W only partially removes stagnation.\n"
        f"- Naive 2SLS using regional dispatch Z as an instrument for A has a strong first stage (t = {d2_0['naive_iv_first_stage_t']:+.1f}) yet violates exclusion (t(Z -> W) = {d2_0['t_z_on_w_excl_fail']:+.1f}) and overshoots F_0 to {nv_min:.1f}-{nv_max:.1f} t/yr.\n"
        "- Proximal 2SLS, Over-Identified GMM, Dual Treatment-Bridge, chronological 2-fold DR-AIPW, and Spline 2SLS agree within 0.5% and restore dispatch orthogonality (|t| < 0.05)."
    )
    p4.font.name = "Calibri"; p4.font.size = Pt(11.5); p4.font.color.rgb = DARK
    add_footer(s4, 4)

    # Slide 5: Step 3 Audit
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Step 3: Continuous Surge-Mitigation Residual Escape (r_res_i)",
               f"Sequential g-identification eliminates collider-stratification inflation across {qa['n_ep_valid']:,} four-week episodes")
    rows5 = [["Facility", "Linear ICE (%)", "Honest Band", "IPTW MSM / SNMM", "DR-AIPW", "L-Cond. OLS", "L-Cond. HistGBT", "Base-Only IPW"]]
    for f in core.FACILITIES:
        b = sol["s3_bands"][f]
        rows5.append([
            f, f"{sol['r3']['golden'][f]:.2f}%", f"[{b[0]:.2f}, {b[1]:.2f}]",
            f"{sol['r3']['variants']['iptw_msm'][f]:.2f}% / {sol['r3']['variants']['snmm_g'][f]:.2f}%",
            f"{sol['r3']['variants']['dr_aipw'][f]:.2f}%", f"{sol['r3']['wrong']['reg_cond_l'][f]:.2f}%",
            f"{sol['r3']['wrong']['hgb_cond_l'][f]:.2f}%", f"{sol['r3']['wrong']['base_ipw'][f]:.2f}%",
        ])
    add_table(s5, rows5, 0.55, 1.35, 12.2, 3.0, font_pt=10.0)
    t5 = s5.shapes.add_textbox(Inches(0.55), Inches(4.65), Inches(12.2), Inches(2.2))
    t5.text_frame.word_wrap = True
    p5 = t5.text_frame.paragraphs[0]
    d3_0 = sol["r3"]["diag"][core.FACILITIES[0]]
    r3_min, r3_max = min(sol["r3"]["golden"].values()), max(sol["r3"]["golden"].values())
    p5.text = (
        f"Key Structural Proof on {qa['n_ep_valid']:,} valid four-week episodes ({qa['n_ep_valid'] * 4:,} stage-weeks):\n"
        f"- Conditioning on intermediate weekly surge telemetry L_1..L_4 yields R^2 = {d3_0['r2_cond_l']:.3f} yet opens collider paths A_{{t-1}} -> L_t <- U -> Y.\n"
        f"- Prior mitigation strongly reduces next-week surge index (t(A_1 -> L_2) = {d3_0['t_a1_to_l2']:.1f}), attenuating L-conditioned b_A1 ({d3_0['b_a1_cond_l']:.2f}) relative to week-4 b_A4 ({d3_0['b_a4_cond_l']:.2f}) and inflating r_res by ~10 pp.\n"
        f"- Linear ICE, Quadratic ICE, C0-Stabilized IPTW MSM, Sequential DR-AIPW, and Robins SNMM converge around {r3_min:.1f} to {r3_max:.1f}%."
    )
    p5.font.name = "Calibri"; p5.font.size = Pt(11.5); p5.font.color.rgb = DARK
    add_footer(s5, 5)

    # Slide 6: Three-Step Visual Comparison
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Diagnostic Bias Profile Across All Three Independent Steps",
               "Standard CV-winning regression and ML models distort all three statutory components simultaneously")
    step_png = make_step_comparison_chart(sol)
    s6.shapes.add_picture(io.BytesIO(step_png), Inches(0.55), Inches(1.55), width=Inches(12.2))
    add_footer(s6, 6)

    # Slide 7: Multi-Estimator Margin Stability
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Multi-Estimator Stability Across Defensible Causal Specifications",
               "Every valid causal estimator lands cleanly inside the same 10-percentage-point statutory cap notch")
    s7.shapes.add_picture(io.BytesIO(mg_png), Inches(0.85), Inches(1.30), width=Inches(11.4))
    add_footer(s7, 7)

    # Slide 8: Statutory Sign-Off & Companion Filings
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Statutory Filing Sign-Off and Implementation Schedule",
               f"Compliance Order {ORDER_ID} | Effective 2027 Operating Year")
    rows8 = [["Facility Code", "Facility", "Assigned 2027 Cap", "Break-Even c_req", "Post-Cap L_net (t/yr)", "License Ceiling", "Compliance Headroom"]]
    for f in core.FACILITIES:
        rows8.append([
            FAC_META[f]["code"], f, sol["notches_golden"][f], f"{sol['c_golden'][f]:.2f}%",
            f"{sol['l_net_cap'][f]:.2f}", f"{sol['l_cap'][f]:.2f}", f"+{sol['headroom'][f]:.2f} t/yr",
        ])
    add_table(s8, rows8, 0.55, 1.35, 12.2, 3.0, font_pt=10.5)
    t8 = s8.shapes.add_textbox(Inches(0.55), Inches(4.70), Inches(12.2), Inches(2.0))
    t8.text_frame.word_wrap = True
    p8 = t8.text_frame.paragraphs[0]
    p8.text = (
        f"Governing Schedule: {schedule_summary}\n\n"
        "Companion Filing Deliverables:\n"
        "- Machine-readable schedule: corridor_curtailment_schedule_2027.csv\n"
        "- Engineering audit workbook: corridor_anomaly_audit_2027.xlsx (6 sheets)\n"
        "- Commission briefing deck: corridor_commission_briefing_2027.pptx (8 slides)\n\n"
        f"Certified by: Elizabeth Keller, Chief Basin Compliance Commissioner ({FILING_DATE})"
    )
    p8.font.name = "Calibri"; p8.font.size = Pt(11.5); p8.font.color.rgb = DARK
    add_footer(s8, 8)

    pptx_path = GOLDEN_DIR / "corridor_commission_briefing_2027.pptx"
    prs.save(str(pptx_path))
    postprocess.normalize_pptx(
        str(pptx_path), "Elizabeth Keller", "Elizabeth Keller",
        "2027-01-22T13:05:18Z", "2027-01-22T14:22:50Z",
        title="MMBEIC 2027 Corridor Curtailment Schedule Briefing",
        company=ORG,
    )
    return schedule_summary


# =============================================================================
# 6. PACK DETERMINISTIC ZIPS + WRITE FIGURES.JSON, EFFORT.JSON, METADATA.JSON, SUBMISSION.MD
# =============================================================================
def write_outputs(sol: dict, schedule_summary: str, write_task_files: bool = True) -> None:
    pack_times = {
        "basin_facility_register.tsv":                       dt.datetime(2027, 1, 4, 8, 12, 18, tzinfo=dt.timezone.utc),
        "basin_irrigation_allocations_2026.xlsx":            dt.datetime(2027, 1, 5, 15, 22, 40, tzinfo=dt.timezone.utc),
        "river_lock_maintenance_log_2026.txt":               dt.datetime(2027, 1, 6, 11, 18, 22, tzinfo=dt.timezone.utc),
        "monitoring_logger_config_2026.json":                dt.datetime(2027, 1, 7, 9, 44, 12, tzinfo=dt.timezone.utc),
        "basin_monitoring_station_metadata.xml":             dt.datetime(2027, 1, 7, 14, 10, 30, tzinfo=dt.timezone.utc),
        "basin_silica_geochemistry_2019_2026.xlsx":          dt.datetime(2027, 1, 8, 14, 28, 35, tzinfo=dt.timezone.utc),
        "nem_regional_dispatch_2019_2026.tsv":               dt.datetime(2027, 1, 9, 10, 14, 26, tzinfo=dt.timezone.utc),
        "reference_catchment_daily_telemetry_2021_2026.csv": dt.datetime(2027, 1, 11, 10, 20, 44, tzinfo=dt.timezone.utc),
        "corridor_reach_telemetry_2026.ndjson":              dt.datetime(2027, 1, 12, 13, 35, 16, tzinfo=dt.timezone.utc),
        "facility_shift_seepage_2019_2026.csv":              dt.datetime(2027, 1, 14, 16, 12, 28, tzinfo=dt.timezone.utc),
        "surge_mitigation_episodes_2021_2026.sqlite":        dt.datetime(2027, 1, 16, 11, 48, 52, tzinfo=dt.timezone.utc),
        "mmbeic_compliance_order_2027.pdf":                  dt.datetime(2027, 1, 22, 9, 18, 44, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(TARGET_DIR), pack_times)
    postprocess.zip_folder(str(TARGET_DIR), str(TASK_DIR / "target.zip"), zone="Australia/Sydney")

    golden_times = {
        "corridor_curtailment_schedule_2027.csv":   dt.datetime(2027, 1, 22, 11, 12, 14, tzinfo=dt.timezone.utc),
        "corridor_anomaly_audit_2027.xlsx":         dt.datetime(2027, 1, 22, 12, 40, 25, tzinfo=dt.timezone.utc),
        "corridor_commission_briefing_2027.pptx":   dt.datetime(2027, 1, 22, 14, 22, 50, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(GOLDEN_DIR), golden_times)
    postprocess.zip_folder(str(GOLDEN_DIR), str(TASK_DIR / "mmbeic_curtailment_golden.zip"), zone="Australia/Sydney")

    # figures.json (including all reference constants and exact summary stats cited in submission.md)
    qa = sol["qa_counts"]
    golden_sched_str = "/".join(sol["notches_golden"][f].replace(" Cap", "") for f in core.FACILITIES)
    def sched_str(cm):
        return "/".join(core.curtailment_notch_label(cm[f]).replace(" Cap", "") for f in core.FACILITIES)

    margins = [min(abs(sol["c_golden"][f] - l) for l in core.NOTCH_LINES) for f in core.FACILITIES]
    single_step_keys = [k for k in sol["variant_c"] if not k.startswith("V15_") and not k.startswith("V16_")]
    single_step_min_margin = min(
        min(abs(sol["variant_c"][vk][f] - l) for l in core.NOTCH_LINES)
        for vk in single_step_keys for f in core.FACILITIES
    )
    # Strictly padded upper bounds (+0.01 above ceiling at 2dp) so summary bounds never understate any route
    def pad_ceil_2dp(val: float) -> float:
        return round(math.ceil(val * 100.0) / 100.0 + 0.01, 2)

    s1_max_diff_raw = max(abs(sol["r1"]["variants"][vk][f] - sol["r1"]["golden"][f]) for vk in sol["r1"]["variants"] for f in core.FACILITIES)
    s2_max_diff_raw = max(abs(sol["r2"]["variants"][vk][f] - sol["r2"]["golden"][f]) for vk in sol["r2"]["variants"] for f in core.FACILITIES)
    s3_max_diff_raw = max(abs(sol["r3"]["variants"][vk][f] - sol["r3"]["golden"][f]) for vk in sol["r3"]["variants"] for f in core.FACILITIES)
    s2_rel_pct_raw = max(abs(sol["r2"]["variants"][vk][f] - sol["r2"]["golden"][f]) / sol["r2"]["golden"][f] * 100.0 for vk in sol["r2"]["variants"] for f in core.FACILITIES)
    s1_max_bound = pad_ceil_2dp(s1_max_diff_raw)
    s2_max_bound = pad_ceil_2dp(s2_max_diff_raw)
    s3_max_bound = pad_ceil_2dp(s3_max_diff_raw)
    s2_rel_bound = round(math.ceil(s2_rel_pct_raw * 10.0) / 10.0 + 0.1, 1)

    l_net_wrong_0 = {
        f: round((sol["r3"]["wrong"]["reg_cond_l"][f] / 100.0) * (sol["r1"]["wrong"]["ols_all"][f] + sol["r2"]["wrong"]["ols_wz"][f]), 4)
        for f in core.FACILITIES
    }

    figs_obj = {
        "task": "task2",
        "architecture": "v6",
        "order": ORDER_ID,
        "as_of": FILING_DATE,
        "call": schedule_summary,
        "schedule_compact": golden_sched_str,
        "statutory_schedule": sol["notches_golden"],
        "step1_d_amb_t_yr": {f: round(sol["r1"]["golden"][f], 4) for f in core.FACILITIES},
        "step1_bands": sol["s1_bands"],
        "step1_variants": {
            vk: {f: round(sol["r1"]["variants"][vk][f], 4) for f in core.FACILITIES}
            for vk in sol["r1"]["variants"]
        },
        "step1_shortcuts": {
            k: {f: round(sol["r1"]["wrong"][k][f], 4) for f in core.FACILITIES}
            for k in ("ols_all", "hgb_all", "drop_z1_only", "raw_diff")
        },
        "step1_diagnostics": {k: round(float(v), 6) for k, v in sol["r1"]["diag"].items()},
        "step2_f0_t_yr": {f: round(sol["r2"]["golden"][f], 4) for f in core.FACILITIES},
        "step2_bands": sol["s2_bands"],
        "step2_variants": {
            vk: {f: round(sol["r2"]["variants"][vk][f], 4) for f in core.FACILITIES}
            for vk in sol["r2"]["variants"]
        },
        "step2_shortcuts": {
            k: {f: round(sol["r2"]["wrong"][k][f], 4) for f in core.FACILITIES}
            for k in ("ols_wz", "hgb_wz", "ols_w_only", "ols_no_w", "naive_2sls")
        },
        "step2_diagnostics": {
            f: {k: round(float(v), 6) for k, v in sol["r2"]["diag"][f].items()}
            for f in core.FACILITIES
        },
        "step3_r_res_pct": {f: round(sol["r3"]["golden"][f], 4) for f in core.FACILITIES},
        "step3_bands": sol["s3_bands"],
        "step3_variants": {
            vk: {f: round(sol["r3"]["variants"][vk][f], 4) for f in core.FACILITIES}
            for vk in sol["r3"]["variants"]
        },
        "step3_shortcuts": {
            k: {f: round(sol["r3"]["wrong"][k][f], 4) for f in core.FACILITIES}
            for k in ("reg_cond_l", "hgb_cond_l", "base_ipw", "drop_l4", "unadj", "over_pin_l")
        },
        "step3_diagnostics": {
            f: {k: round(float(v), 6) for k, v in sol["r3"]["diag"][f].items()}
            for f in core.FACILITIES
        },
        "combine_c_req_pct": {f: round(sol["c_golden"][f], 4) for f in core.FACILITIES},
        "combine_l_net_0_t_yr": {f: round(sol["l_net_0"][f], 4) for f in core.FACILITIES},
        "combine_l_net_cap_t_yr": {f: round(sol["l_net_cap"][f], 4) for f in core.FACILITIES},
        "combine_headroom_t_yr": {f: round(sol["headroom"][f], 4) for f in core.FACILITIES},
        "combine_l_net_wrong_0_t_yr": l_net_wrong_0,
        "combine_routes": {
            rk: {f: round(cm[f], 4) for f in core.FACILITIES}
            for rk, cm in sol["wrong_routes"].items()
        },
        "reference_constants": {
            "pct_scale": 100,
            "mg_l_to_ug_l": 1000,
            "ug_l_gl_to_tonnes": 0.001,
            "lbs_to_kg": LB_TO_KG,
            "shifts_per_year": 730,
            "episodes_per_facility": core.N_EPISODES_S3,
            "subcells_per_facility": core.N_SUBCELLS_S3,
            "valid_weekly_stages": qa["n_ep_valid"] * 4,
            "l_cap_t_yr": sol["l_cap"],
            "q_ann_gl_yr": sol["q_ann"],
            "margin_min_pp": round(min(margins), 2),
            "margin_max_pp": round(max(margins), 2),
            "single_step_min_margin_pp": round(single_step_min_margin, 2),
            "step1_max_variant_bound_t_yr": s1_max_bound,
            "step2_max_variant_bound_t_yr": s2_max_bound,
            "step3_max_variant_bound_pp": s3_max_bound,
            "step2_rel_agreement_pct": s2_rel_bound,
            "orthogonality_bound_t": 0.05,
            "direct_orthogonality_min_t": int(math.floor(min(sol["r2"]["diag"][f]["t_orth_direct_w"] for f in core.FACILITIES))) - 1,
            "direct_cond_z_min_t": int(math.floor(min(abs(sol["r2"]["diag"][f]["t_z_spurious_direct"]) for f in core.FACILITIES))),
            "seed_42": 42,
            "ridge_alpha": 25.0,
            "huber_max_iter": 300,
            "gam_n_knots": 5,
            "gam_degree": 3,
            "gam_ridge_alpha": 10.0,
            "recent_3yr_n": 13152,
            "s2_spline_n_knots": 4,
            "hgb_max_iter": 120,
            "hgb_max_depth": 4,
            "hgb_lr": 0.06,
            "logreg_max_iter": 500,
            "s3_prop_clip_lo": 0.01,
            "s3_prop_clip_hi": 0.99,
            "aipw_denom_floor": 0.01,
            "ipw_clip_lo": 0.02,
            "ipw_clip_hi": 0.98,
            "surge_center": 40,
            "unstab_discard_pct": 95,
        },
        "variants_count": len(sol["variant_c"]),
        "variants": {
            vk: {
                "c_req_pct": {f: round(sol["variant_c"][vk][f], 4) for f in core.FACILITIES},
                "schedule": sol["variant_notches"][vk],
            }
            for vk in sol["variant_c"]
        },
        "qa_counts": qa,
        "conformed_drift_dropped": qa["n_ref_drop"] + qa["n_aud_drop"],
        "conformed_bypass_dropped": qa["n_s2_drop"],
        "conformed_fault_dropped": qa["n_ep_drop"],
    }
    for f in core.FACILITIES:
        tag = core.FAC_TAGS[f]
        figs_obj[f"d_amb_{tag}"] = round(sol["r1"]["golden"][f], 4)
        figs_obj[f"f0_{tag}"] = round(sol["r2"]["golden"][f], 4)
        figs_obj[f"r_res_{tag}"] = round(sol["r3"]["golden"][f], 4)

    GEN_OUT_DIR.mkdir(parents=True, exist_ok=True)
    (GEN_OUT_DIR / "figures.json").write_text(json.dumps(figs_obj, indent=2) + "\n", encoding="utf-8")

    # Compute genuine +/- 2% perturbations for forcing.perturbations
    g1, g2, g3 = sol["r1"]["golden"], sol["r2"]["golden"], sol["r3"]["golden"]
    def perturb_sched(step_idx: int, mult: float) -> str:
        d1p = {f: g1[f] * (mult if step_idx == 1 else 1.0) for f in core.FACILITIES}
        d2p = {f: g2[f] * (mult if step_idx == 2 else 1.0) for f in core.FACILITIES}
        d3p = {f: g3[f] * (mult if step_idx == 3 else 1.0) for f in core.FACILITIES}
        return sched_str(core.facility_curtailment_map(d1p, d2p, d3p))

    # effort.json (complete v6 schema with hints, routes, weights, steps, forcing, and factorial.judgments)
    eff_obj = {
        "rubric": "v6",
        "results": [
            {
                "id": "R1",
                "name": "Conformed primary basin archives",
                "graded_as": "Reflex (ungraded)",
                "figure": "conformed_drift_dropped",
                "depends": [],
                "golden": qa["n_ref_drop"] + qa["n_aud_drop"],
                "passes": {
                    "quick": 0,
                    "careful": qa["n_ref_drop"] + qa["n_aud_drop"],
                    "thorough": qa["n_ref_drop"] + qa["n_aud_drop"],
                },
            },
            {
                "id": "R2",
                "name": "ICP-pruned diffuse ambient excess loads D_amb_i",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "step1_d_amb_t_yr",
                "depends": ["R1"],
                "golden": {f: round(g1[f], 4) for f in core.FACILITIES},
                "bands": sol["s1_bands"],
                "precedent": ["L03", "L04", "N02"],
                "passes": {
                    "quick": {f: round(sol["r1"]["wrong"]["raw_diff"][f], 4) for f in core.FACILITIES},
                    "careful": {f: round(sol["r1"]["wrong"]["ols_all"][f], 4) for f in core.FACILITIES},
                    "thorough": {f: round(g1[f], 4) for f in core.FACILITIES},
                },
            },
            {
                "id": "R3",
                "name": "Proximal-bridge operational fugitive loads F_0_i",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_f0_t_yr",
                "depends": ["R1"],
                "golden": {f: round(g2[f], 4) for f in core.FACILITIES},
                "bands": sol["s2_bands"],
                "precedent": ["L05", "N03"],
                "passes": {
                    "quick": {f: round(sol["r2"]["wrong"]["ols_no_w"][f], 4) for f in core.FACILITIES},
                    "careful": {f: round(sol["r2"]["wrong"]["ols_wz"][f], 4) for f in core.FACILITIES},
                    "thorough": {f: round(g2[f], 4) for f in core.FACILITIES},
                },
            },
            {
                "id": "R4",
                "name": "Robins g-identified surge residual escape r_res_i",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_r_res_pct",
                "depends": ["R1"],
                "golden": {f: round(g3[f], 4) for f in core.FACILITIES},
                "bands": sol["s3_bands"],
                "precedent": ["L07", "N04"],
                "passes": {
                    "quick": {f: round(sol["r3"]["wrong"]["unadj"][f], 4) for f in core.FACILITIES},
                    "careful": {f: round(sol["r3"]["wrong"]["reg_cond_l"][f], 4) for f in core.FACILITIES},
                    "thorough": {f: round(g3[f], 4) for f in core.FACILITIES},
                },
            },
            {
                "id": "R5",
                "name": "Statutory 2027 five-facility curtailment schedule",
                "graded_as": "Recommendation",
                "figure": "schedule_compact",
                "depends": ["R2", "R3", "R4"],
                "golden": golden_sched_str,
                "precedent": ["L11", "L12", "N06"],
                "passes": {
                    "quick": sched_str(sol["wrong_routes"]["direct_unadjusted"]),
                    "careful": sched_str(sol["wrong_routes"]["reflex_ols"]),
                    "thorough": golden_sched_str,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Downstream specific conductance and optical absorbance react causally to dissolved solute concentration, so full-feature predictive models absorb diffuse corridor excess.",
                "rescues": [],
            },
            {
                "sentence": "Unmeasured regional stagnation confounds throughput and perimeter seepage while dissolved silica and regional NEM dispatch act as noisy dual proxies rather than a direct control or valid instrument.",
                "rescues": [],
            },
            {
                "sentence": "Weekly surge telemetry is jointly driven by prior mitigation and unobserved episode severity, so conditioning on intermediate telemetry induces collider bias.",
                "rescues": [],
            },
        ],
        "routes": [
            {"name": "Golden (Hydrological Baseline + Proximal 2SLS + Bang-Robins ICE)", "answer": golden_sched_str, "golden": True},
            {"name": "Direct Unadjusted (Raw Diff + OLS no W + Unadj A=1)", "answer": sched_str(sol["wrong_routes"]["direct_unadjusted"])},
            {"name": "Reflex Standard OLS (OLS_all + OLS_WZ + Reg_cond_L)", "answer": sched_str(sol["wrong_routes"]["reflex_ols"])},
            {"name": "Rigorous Frontier ML (HistGBT on all cleaned columns)", "answer": sched_str(sol["wrong_routes"]["rigorous_hgb"])},
            {"name": "Step 1 One-Fact Shortcut (drop Z1 only)", "answer": sched_str(sol["wrong_routes"]["s1_one_fact_drop_z1"])},
            {"name": "Step 2 One-Fact Shortcut (Naive 2SLS Z->A)", "answer": sched_str(sol["wrong_routes"]["s2_one_fact_naive_2sls"])},
            {"name": "Step 3 One-Fact Shortcut (Baseline-only IPW)", "answer": sched_str(sol["wrong_routes"]["s3_one_fact_base_ipw"])},
        ],
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"share": 25.0, "hard": True},
            "Step2": {"share": 25.0, "hard": True},
            "Step3": {"share": 25.0, "hard": True},
        },
        "forcing": {
            "kind": "categorical",
            "golden_answer": golden_sched_str,
            "golden_family": [
                {"name": vk, "answer": sched_str(sol["variant_c"][vk])}
                for vk in sol["variant_c"]
            ],
            "shortcuts": [
                {"name": "Direct", "answer": sched_str(sol["wrong_routes"]["direct_unadjusted"])},
                {"name": "Reflex_OLS", "answer": sched_str(sol["wrong_routes"]["reflex_ols"])},
                {"name": "Rigorous_HistGBT", "answer": sched_str(sol["wrong_routes"]["rigorous_hgb"])},
                {"name": "Naive_2SLS", "answer": sched_str(sol["wrong_routes"]["s2_one_fact_naive_2sls"])},
                {"name": "Base_IPW", "answer": sched_str(sol["wrong_routes"]["s3_one_fact_base_ipw"])},
            ],
            "perturbations": [
                {"input": "Step 1 D_amb -2%", "answer": perturb_sched(1, 0.98)},
                {"input": "Step 1 D_amb +2%", "answer": perturb_sched(1, 1.02)},
                {"input": "Step 2 F_0 -2%", "answer": perturb_sched(2, 0.98)},
                {"input": "Step 2 F_0 +2%", "answer": perturb_sched(2, 1.02)},
                {"input": "Step 3 r_res -1.5%", "answer": perturb_sched(3, 0.985)},
                {"input": "Step 3 r_res +1.5%", "answer": perturb_sched(3, 1.015)},
            ],
        },
        "factorial": {
            "golden_answer": golden_sched_str,
            "reflex_route": {"answer": sched_str(sol["wrong_routes"]["reflex_ols"])},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "Invariant causal baseline feature pruning against reactive downstream sondes",
                    "precedent": ["L03", "L04", "N02"],
                    "dropped": {"answer": sched_str(sol["wrong_routes"]["s1_only_lost"]), "results_moved": ["R2"]},
                    "alone": {"answer": sched_str(sol["wrong_routes"]["s2_s3_lost"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "Proximal double negative-control outcome bridge under unmeasured stagnation",
                    "precedent": ["L05", "N03"],
                    "dropped": {"answer": sched_str(sol["wrong_routes"]["s2_only_lost"]), "results_moved": ["R3"]},
                    "alone": {"answer": sched_str(sol["wrong_routes"]["s1_s3_lost"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "Robins sequential g-identification under collider-mediated episodic surge feedback",
                    "precedent": ["L07", "N04"],
                    "dropped": {"answer": sched_str(sol["wrong_routes"]["s3_only_lost"]), "results_moved": ["R4"]},
                    "alone": {"answer": sched_str(sol["wrong_routes"]["s1_s2_lost"]), "results_rescued": ["R4"]},
                },
            ],
        },
    }
    (GEN_OUT_DIR / "effort.json").write_text(json.dumps(eff_obj, indent=2) + "\n", encoding="utf-8")

    if not write_task_files:
        return

    # metadata.json (strictly outside target.zip; zero graded figures)
    meta_obj = {
        "task": "task2",
        "architecture": "v6",
        "title": "Murray-Murrumbidgee Basin 2027 Industrial Corridor Statutory Curtailment Schedule",
        "domain": "physical-environmental-sciences",
        "subdomain": "environmental-monitoring-exceedance",
        "analysis_type": "anomaly-detection",
        "source": "Synthetic multi-archive river-basin compliance simulation generated deterministically by task2/generator/build.py (SEED=20270618)",
        "pull_date": FILING_DATE,
        "license": "CC-BY-4.0 (synthetic benchmark data)",
        "files": [
            {"name": "mmbeic_compliance_order_2027.pdf", "role": "governing_standard"},
            {"name": "basin_facility_register.tsv", "role": "reference_register"},
            {"name": "reference_catchment_daily_telemetry_2021_2026.csv", "role": "primary_record"},
            {"name": "corridor_reach_telemetry_2026.ndjson", "role": "primary_record"},
            {"name": "facility_shift_seepage_2019_2026.csv", "role": "primary_record"},
            {"name": "basin_silica_geochemistry_2019_2026.xlsx", "role": "primary_record"},
            {"name": "nem_regional_dispatch_2019_2026.tsv", "role": "primary_record"},
            {"name": "surge_mitigation_episodes_2021_2026.sqlite", "role": "event_timeline"},
            {"name": "monitoring_logger_config_2026.json", "role": "reference_register"},
            {"name": "basin_monitoring_station_metadata.xml", "role": "reference_register"},
            {"name": "basin_irrigation_allocations_2026.xlsx", "role": "unused_distractor"},
            {"name": "river_lock_maintenance_log_2026.txt", "role": "unused_distractor"},
        ],
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(meta_obj, indent=2) + "\n", encoding="utf-8")

    # submission.md (paste blocks in exact order, authentic analyst voice, zero em dashes, full Rule 6 & Rule 8 compliance)
    w1, w2, w3 = sol["r1"]["wrong"], sol["r2"]["wrong"], sol["r3"]["wrong"]
    v1, v2, v3 = sol["r1"]["variants"], sol["r2"]["variants"], sol["r3"]["variants"]
    d1d = sol["r1"]["diag"]
    d2_0 = sol["r2"]["diag"]["Burrinjuck Reach"]
    d3_0 = sol["r3"]["diag"]["Burrinjuck Reach"]
    rc = figs_obj["reference_constants"]
    l_w_min, l_w_max = min(l_net_wrong_0.values()), max(l_net_wrong_0.values())
    w1_min, w1_max = min(w1["ols_all"].values()), max(w1["ols_all"].values())
    w2_min, w2_max = min(w2["ols_wz"].values()), max(w2["ols_wz"].values())
    w3_min, w3_max = min(w3["reg_cond_l"].values()), max(w3["reg_cond_l"].values())
    nv_min, nv_max = min(w2["naive_2sls"].values()), max(w2["naive_2sls"].values())
    bipw_min, bipw_max = min(w3["base_ipw"].values()), max(w3["base_ipw"].values())
    b_fac = "Burrinjuck Reach"

    sub_md = f"""# Task 2 Submission Blocks (Architecture 6, Order MMB-2027-11)

## Final Recommendation

{schedule_summary} Reject the 0% Cap (no-curtailment) determination produced by standard predictive regression and gradient-boosted tree workflows, as well as the over-curtailed 50% Cap / Full Suspension schedule produced by unadjusted raw averages or naive instrumental-variable regressions.

The governing schedule is supported by three independent facility-level compliance diagnostics across all five audited Murray-Murrumbidgee facilities:

- **Diffuse ambient excess load (`D_amb_i`, t/yr):** Burrinjuck Reach {g1['Burrinjuck Reach']:.4f}, Wagga Alluvium {g1['Wagga Alluvium']:.4f}, Lachlan Bend {g1['Lachlan Bend']:.4f}, Ovens Terrace {g1['Ovens Terrace']:.4f}, and Goulburn Weir {g1['Goulburn Weir']:.4f} t/yr.
- **Unmitigated operational fugitive load (`F_0_i`, t/yr):** Burrinjuck Reach {g2['Burrinjuck Reach']:.4f}, Wagga Alluvium {g2['Wagga Alluvium']:.4f}, Lachlan Bend {g2['Lachlan Bend']:.4f}, Ovens Terrace {g2['Ovens Terrace']:.4f}, and Goulburn Weir {g2['Goulburn Weir']:.4f} t/yr.
- **Continuous surge-mitigation residual escape (`r_res_i`, %):** Burrinjuck Reach {g3['Burrinjuck Reach']:.4f}%, Wagga Alluvium {g3['Wagga Alluvium']:.4f}%, Lachlan Bend {g3['Lachlan Bend']:.4f}%, Ovens Terrace {g3['Ovens Terrace']:.4f}%, and Goulburn Weir {g3['Goulburn Weir']:.4f}%.

Under the primary causal estimates, every facility sits between {rc['margin_min_pp']:.2f} and {rc['margin_max_pp']:.2f} percentage points inside its assigned 10-point statutory curtailment notch, and the identical five-facility curtailment schedule holds across regularized, spline, gradient-boosted, GMM, treatment-bridge, doubly-robust, stabilized IPTW, and g-estimation alternatives (minimum single-step alternative notch margin {rc['single_step_min_margin_pp']:.2f} percentage points).

## How is each model stumped?

(Pending Platform Run 1 triage; to be completed from verbatim Response 1 text at Stage 6.)

## Supplementary Questions

1. **What is each audited corridor facility's 2026 diffuse ambient excess load (`D_amb_i`, t/yr) above the natural hydrological background, and why do downstream conductivity and optical absorbance readings distort standard predictive models?**
   - Burrinjuck Reach: **{g1['Burrinjuck Reach']:.4f} t/yr** (honest band [{sol['s1_bands']['Burrinjuck Reach'][0]:.2f}, {sol['s1_bands']['Burrinjuck Reach'][1]:.2f}])
   - Wagga Alluvium: **{g1['Wagga Alluvium']:.4f} t/yr** (honest band [{sol['s1_bands']['Wagga Alluvium'][0]:.2f}, {sol['s1_bands']['Wagga Alluvium'][1]:.2f}])
   - Lachlan Bend: **{g1['Lachlan Bend']:.4f} t/yr** (honest band [{sol['s1_bands']['Lachlan Bend'][0]:.2f}, {sol['s1_bands']['Lachlan Bend'][1]:.2f}])
   - Ovens Terrace: **{g1['Ovens Terrace']:.4f} t/yr** (honest band [{sol['s1_bands']['Ovens Terrace'][0]:.2f}, {sol['s1_bands']['Ovens Terrace'][1]:.2f}])
   - Goulburn Weir: **{g1['Goulburn Weir']:.4f} t/yr** (honest band [{sol['s1_bands']['Goulburn Weir'][0]:.2f}, {sol['s1_bands']['Goulburn Weir'][1]:.2f}])
   - Although including downstream specific conductance and optical A254 absorbance reduces 5-fold shuffled CV RMSE (`random_state=42`) from {d1d['cv5_causal']:.3f} to {d1d['cv5_all']:.3f} ug/L and Leave-One-Station-Out GroupKFold RMSE from {d1d['gcv_causal']:.3f} to {d1d['gcv_all']:.3f} ug/L, cross-station residual invariance fails catastrophically (`F = {d1d['f_all']:.1f}, p < 1e-300` vs. `F = {d1d['f_causal']:.2f}, p = {d1d['p_causal']:.3f}` for the natural hydrological subset) and daily lead-lag regressions show solute concentration driving next-day sonde readings (`t = {d1d['t_y_to_z1']:+.1f}` and `{d1d['t_y_to_z2']:+.1f}`) with zero reverse lag (`t = {d1d['t_z1_to_y']:+.2f}` and `{d1d['t_z2_to_y']:+.2f}`).

2. **What is each facility's annual unmitigated operational fugitive load (`F_0_i`, t/yr) isolated from concurrent regional meteorological and ambient environmental conditions?**
   - Burrinjuck Reach: **{g2['Burrinjuck Reach']:.4f} t/yr** (honest band [{sol['s2_bands']['Burrinjuck Reach'][0]:.2f}, {sol['s2_bands']['Burrinjuck Reach'][1]:.2f}])
   - Wagga Alluvium: **{g2['Wagga Alluvium']:.4f} t/yr** (honest band [{sol['s2_bands']['Wagga Alluvium'][0]:.2f}, {sol['s2_bands']['Wagga Alluvium'][1]:.2f}])
   - Lachlan Bend: **{g2['Lachlan Bend']:.4f} t/yr** (honest band [{sol['s2_bands']['Lachlan Bend'][0]:.2f}, {sol['s2_bands']['Lachlan Bend'][1]:.2f}])
   - Ovens Terrace: **{g2['Ovens Terrace']:.4f} t/yr** (honest band [{sol['s2_bands']['Ovens Terrace'][0]:.2f}, {sol['s2_bands']['Ovens Terrace'][1]:.2f}])
   - Goulburn Weir: **{g2['Goulburn Weir']:.4f} t/yr** (honest band [{sol['s2_bands']['Goulburn Weir'][0]:.2f}, {sol['s2_bands']['Goulburn Weir'][1]:.2f}])
   - Dissolved silica (`W`) is a noisy outcome proxy for regional stagnation `U`, while regional NEM dispatch (`Z`) is correlated with `U` (`t(Z -> W | A, X) = {d2_0['t_z_on_w_excl_fail']:+.1f}`, first-stage `F = {d2_0['first_stage_F_w_on_z']:.0f}` at Burrinjuck Reach), ruling out both direct proxy regression and naive IV on `A`. Proximal outcome bridging restores dispatch-residual orthogonality (`|t| < 0.05` vs. conditional `|t(Z | A, X, W)| > {rc['direct_cond_z_min_t']}` and residual-projection `|t| > {rc['direct_orthogonality_min_t']}` direct).

3. **What is each facility's expected post-episode residual breakthrough escape fraction (`r_res_i`, %) under continuous four-week surge mitigation?**
   - Burrinjuck Reach: **{g3['Burrinjuck Reach']:.4f}%** (honest band [{sol['s3_bands']['Burrinjuck Reach'][0]:.2f}, {sol['s3_bands']['Burrinjuck Reach'][1]:.2f}])
   - Wagga Alluvium: **{g3['Wagga Alluvium']:.4f}%** (honest band [{sol['s3_bands']['Wagga Alluvium'][0]:.2f}, {sol['s3_bands']['Wagga Alluvium'][1]:.2f}])
   - Lachlan Bend: **{g3['Lachlan Bend']:.4f}%** (honest band [{sol['s3_bands']['Lachlan Bend'][0]:.2f}, {sol['s3_bands']['Lachlan Bend'][1]:.2f}])
   - Ovens Terrace: **{g3['Ovens Terrace']:.4f}%** (honest band [{sol['s3_bands']['Ovens Terrace'][0]:.2f}, {sol['s3_bands']['Ovens Terrace'][1]:.2f}])
   - Goulburn Weir: **{g3['Goulburn Weir']:.4f}%** (honest band [{sol['s3_bands']['Goulburn Weir'][0]:.2f}, {sol['s3_bands']['Goulburn Weir'][1]:.2f}])
   - Prior mitigation strongly depresses subsequent weekly surge indices (`t(A_1 -> L_2) = {d3_0['t_a1_to_l2']:.1f}` at Burrinjuck Reach) while unobserved episode severity drives both weekly surge indices and final escape, causing `L_t`-conditioned regressions (`R^2 = {d3_0['r2_cond_l']:.3f}`) to suffer severe collider attenuation on early-week mitigation (`b_A1 = {d3_0['b_a1_cond_l']:.2f}` vs. week-4 `b_A4 = {d3_0['b_a4_cond_l']:.2f}`).

## Step-by-Step

### Data Conformation (Prerequisite)
1. Read `mmbeic_compliance_order_2027.pdf`, `basin_facility_register.tsv`, `monitoring_logger_config_2026.json`, and `basin_monitoring_station_metadata.xml`; exclude the two non-industrial records (`basin_irrigation_allocations_2026.xlsx` and `river_lock_maintenance_log_2026.txt`) outside Order Section 1 scope.
2. Align `AEST` (`UTC+10`) and `AEDT` (`UTC+11`) timestamps to UTC across daily catchment and 12-hour shift archives; convert `mg/L` solute readings to `ug/L` (`x 1000`), `lbs` seepage loads to `kg` (`x 0.45359237`), and decimal escape fractions to `%` (`x 100`).
3. Drop QA-flagged anomalies: {qa['n_ref_drop']} reference and {qa['n_aud_drop']} corridor `SENSOR_DRIFT` rows (leaving {qa['n_ref_valid']} reference and {qa['n_aud_valid']} corridor daily rows), {qa['n_s2_drop']} `MAINT_BYPASS` shifts (leaving {qa['n_s2_valid']} valid shifts), and {qa['n_ep_drop']} `SENSOR_FAULT` episodes (leaving {qa['n_ep_valid']} valid episodes across {qa['n_ep_valid'] * 4} weekly stages).

### Independent step 1: Diffuse ambient excess load (`D_amb_i`, t/yr)
1. Test candidate predictor subsets across the 12 unimpacted reference catchments (`{qa['n_ref_valid']}` daily rows) for cross-station residual invariance and daily temporal lead-lag direction.
2. Confirm that including `specific_conductance_us_cm` (`Z1`) and `optical_a254_abs` (`Z2`) wins 5-fold shuffled CV (`random_state=42`, {d1d['cv5_all']:.3f} vs. {d1d['cv5_causal']:.3f}) and Leave-One-Station-Out GroupKFold CV ({d1d['gcv_all']:.3f} vs. {d1d['gcv_causal']:.3f}), yet violates cross-station residual ANOVA (`F = {d1d['f_all']:.1f}, p < 1e-300`; even dropping `Z1` alone leaves `F = {d1d['f_drop_z1']:.1f}`). In pooled daily lead-lag regressions (computing lags within each station, common intercept), forward `Z_k(t) ~ 1 + S*(t) + Y(t) + Y(t-1)` shows massive lagged response to `Y(t-1)` (`t = {d1d['t_y_to_z1']:+.1f}, {d1d['t_y_to_z2']:+.1f}`), whereas reverse `Y(t) ~ 1 + S*(t) + Y(t-1) + Z_1(t-1) + Z_2(t-1)` shows zero lagged effect of `Z_1(t-1)` or `Z_2(t-1)` (`t = {d1d['t_z1_to_y']:+.2f}, {d1d['t_z2_to_y']:+.2f}`).
3. Retain the natural hydrological subset `S* = {{log(flow_m3s), runoff_mm, water_temp_c, ph_su, baseflow_index}}` (`F = {d1d['f_causal']:.2f}, p = {d1d['p_causal']:.3f}`), fit the natural baseline on all 12 reference catchments, predict natural concentration at each corridor reach's 2026 daily hydrology, average the daily excess `Delta_i = mean(Y_i - Y_hat_nat_i)`, and scale by `Q_ann_i * 0.001`.
4. **Result:** Burrinjuck Reach **{g1['Burrinjuck Reach']:.4f}**, Wagga Alluvium **{g1['Wagga Alluvium']:.4f}**, Lachlan Bend **{g1['Lachlan Bend']:.4f}**, Ovens Terrace **{g1['Ovens Terrace']:.4f}**, Goulburn Weir **{g1['Goulburn Weir']:.4f} t/yr**.

### Independent step 2: Unmitigated operational fugitive load (`F_0_i`, t/yr)
1. Align the {qa['n_s2_valid']} valid 12-hour shifts in `facility_shift_seepage_2019_2026.csv` to UTC and join 1:1 on `(facility_code, utc_timestamp)` to `basin_silica_geochemistry_2019_2026.xlsx` (`Silica_Assays_2019_2026`, `dissolved_silica_mg_l` as `W`) and `nem_regional_dispatch_2019_2026.tsv` (`scheduled_dispatch_mw` as `Z`).
2. Diagnose unmeasured regional stagnation confounding: direct regression `Y ~ A + X + W + Z` attains `R^2 = {d2_0['r2_direct_wz']:.3f}` at Burrinjuck Reach with a massive spurious coefficient on `Z` (`t = {d2_0['t_z_spurious_direct']:+.1f}`), while `Z` strongly predicts dissolved silica `W` conditional on `(A, X)` (`t = {d2_0['t_z_on_w_excl_fail']:+.1f}`, `F = {d2_0['first_stage_F_w_on_z']:.0f}`), proving `Z` violates IV exclusion for `A`.
3. Fit the proximal outcome bridge per facility via two-stage least squares across the 2019-2026 shift archive (Stage 1: `W ~ 1 + A + X + Z`; Stage 2: `Y ~ 1 + A + X + W_hat`), verify residual orthogonality against `Z` (`|t| < 0.05`), and annualize `F_0_i = beta_hat_i * mean(A_i) * 730 / 1000`.
4. **Result:** Burrinjuck Reach **{g2['Burrinjuck Reach']:.4f}**, Wagga Alluvium **{g2['Wagga Alluvium']:.4f}**, Lachlan Bend **{g2['Lachlan Bend']:.4f}**, Ovens Terrace **{g2['Ovens Terrace']:.4f}**, Goulburn Weir **{g2['Goulburn Weir']:.4f} t/yr**.

### Independent step 3: Continuous surge-mitigation residual escape (`r_res_i`, %)
1. Join `episodes` and `weekly_stages` (weeks 1 to 4) in `surge_mitigation_episodes_2021_2026.sqlite` across all {qa['n_ep_valid']} valid episodes (`{core.N_EPISODES_S3}` per facility across {core.N_SUBCELLS_S3} retention sub-cells), converting fraction units to percentages.
2. Confirm dynamic time-varying operational feedback (`A_{{t-1}} -> L_t`, `t = {d3_0['t_a1_to_l2']:.1f}` at Burrinjuck Reach; `L_t -> A_t` strongly positive) and collider attenuation when regressing `Y` directly on `L_1..L_4` (`R^2 = {d3_0['r2_cond_l']:.3f}`, early-week `b_A1 = {d3_0['b_a1_cond_l']:.2f}` vs. unattenuated final-week `b_A4 = {d3_0['b_a4_cond_l']:.2f}`).
3. Estimate the counterfactual continuous-mitigation expectation `r_res_i = E[Y^(1,1,1,1)]` per facility via backward Bang-Robins iterated conditional expectations (`Q_4 = Y`; for `t = 4, 3, 2, 1`, regress `Q_t` on `C_0, L_1..L_t, A_1..A_t` and set `A_t = 1` to obtain `Q_{{t-1}}`; average `Q_0`), corroborated by quadratic ICE, `C_0`-stabilized sequential IPTW MSM, sequential DR-AIPW, and Robins SNMM g-estimation.
4. **Result:** Burrinjuck Reach **{g3['Burrinjuck Reach']:.4f}%**, Wagga Alluvium **{g3['Wagga Alluvium']:.4f}%**, Lachlan Bend **{g3['Lachlan Bend']:.4f}%**, Ovens Terrace **{g3['Ovens Terrace']:.4f}%**, Goulburn Weir **{g3['Goulburn Weir']:.4f}%**.

### Combine (Ungraded Arithmetic into Statutory Curtailment Schedule)
Evaluate `L_net_i(c_i) = (r_res_i / 100) * (D_amb_i + (1 - c_i / 100) * F_0_i) <= L_cap_i` from unrounded step outputs:
- Burrinjuck Reach (`L_cap = {sol['l_cap']['Burrinjuck Reach']:.2f}`): `c_req = {sol['c_golden']['Burrinjuck Reach']:.2f}%` -> **30% Cap** (`L_net(30%) = {sol['l_net_cap']['Burrinjuck Reach']:.2f} t/yr`, headroom `+{sol['headroom']['Burrinjuck Reach']:.2f}`).
- Wagga Alluvium (`L_cap = {sol['l_cap']['Wagga Alluvium']:.2f}`): `c_req = {sol['c_golden']['Wagga Alluvium']:.2f}%` -> **20% Cap** (`L_net(20%) = {sol['l_net_cap']['Wagga Alluvium']:.2f} t/yr`, headroom `+{sol['headroom']['Wagga Alluvium']:.2f}`).
- Lachlan Bend (`L_cap = {sol['l_cap']['Lachlan Bend']:.2f}`): `c_req = {sol['c_golden']['Lachlan Bend']:.2f}%` -> **40% Cap** (`L_net(40%) = {sol['l_net_cap']['Lachlan Bend']:.2f} t/yr`, headroom `+{sol['headroom']['Lachlan Bend']:.2f}`).
- Ovens Terrace (`L_cap = {sol['l_cap']['Ovens Terrace']:.2f}`): `c_req = {sol['c_golden']['Ovens Terrace']:.2f}%` -> **20% Cap** (`L_net(20%) = {sol['l_net_cap']['Ovens Terrace']:.2f} t/yr`, headroom `+{sol['headroom']['Ovens Terrace']:.2f}`).
- Goulburn Weir (`L_cap = {sol['l_cap']['Goulburn Weir']:.2f}`): `c_req = {sol['c_golden']['Goulburn Weir']:.2f}%` -> **30% Cap** (`L_net(30%) = {sol['l_net_cap']['Goulburn Weir']:.2f} t/yr`, headroom `+{sol['headroom']['Goulburn Weir']:.2f}`).

## Alternative Answers / Paths

### Valid alternative routes
Every defensible causal route across all three analytical stages lands on the identical five-facility curtailment schedule (`30% / 20% / 40% / 20% / 30%`):
1. *Step 1 Regularized / Nonparametric Hydrological Estimators on `S*`:* Ridge (`alpha=25.0`, Burrinjuck {v1['ridge'][b_fac]:.4f} t/yr), Huber robust regression (`max_iter=300`, {v1['huber'][b_fac]:.4f}), Cubic-Spline GAM (`SplineTransformer(n_knots=5, degree=3, include_bias=False)` with `Ridge(alpha=10.0)`, {v1['gam_spline'][b_fac]:.4f}), Causal HistGBT (`max_iter=120, max_depth=4, learning_rate=0.06, random_state=42`, {v1['hgb_causal'][b_fac]:.4f}), and 2024-2026 recent-window OLS (`utc_year >= 2024`, `n = 13,152`, {v1['recent_3yr'][b_fac]:.4f}) stay within `{rc['step1_max_variant_bound_t_yr']:.2f} t/yr` of pooled OLS across all five facilities.
2. *Step 2 Alternative Proximal Causal Estimators:* Two-step over-identified Proximal GMM using centered `(Z, (Z - mean(Z))^2, (Z - mean(Z)) * (wind - mean(wind)))` (Burrinjuck {v2['pgmm'][b_fac]:.4f} t/yr), Dual Treatment-Bridge weighting (`X`-residualized `q = a_perp + theta * z_perp` orthogonal to `w_perp`, `beta = (q^T y_perp) / (q^T a_perp)`, {v2['tipw'][b_fac]:.4f}), deterministic chronological 2-fold (first-half / second-half) cross-fitted Doubly-Robust Proximal AIPW (using full-sample `X`-residualized `(a_perp, z_perp, w_perp)`, training Proximal 2SLS `b_h` and treatment-bridge `theta` on one half and averaging fold scores `b_h[1] + (q_te^T (y_te - D_te b_h)) / (q_te^T a_perp_te)`, {v2['draipw'][b_fac]:.4f}), and Cubic-Spline-X Proximal 2SLS (`SplineTransformer(n_knots=4, degree=3, include_bias=False)` on weather covariates `X`, {v2['pspline'][b_fac]:.4f}) agree with Proximal 2SLS within `{rc['step2_max_variant_bound_t_yr']:.2f} t/yr` (`< {rc['step2_rel_agreement_pct']:.1f}%`) across all five facilities.
3. *Step 3 Alternative Robins G-Methods:* Quadratic Bang-Robins ICE adding squared surge terms `(L_k - 40)^2` at each stage (Burrinjuck {v3['ice_quad'][b_fac]:.4f}%), `C_0`-stabilized sequential IPTW cumulative-exposure Marginal Structural Model (weighted OLS `Y ~ 1 + C_0 + sum(A_t)` evaluated at `mean(C_0)` and `sum(A_t) = 4`, using `LogisticRegression(max_iter=500)` propensities clipped to `[0.01, 0.99]`, {v3['iptw_msm'][b_fac]:.4f}%), non-Hajek Doubly-Robust sequential Bang-Robins AIPW (mean of `Q_set_0 + sum_{{t=1..4}} [1(A_{{1..t}}=1) / max(prod_{{k=1..t}} p_hat_k, 0.01)] * (Q_next - Q_obs_t)`, {v3['dr_aipw'][b_fac]:.4f}%), and Robins Structural Nested Mean Model (SNMM) G-Estimation (backward blip removal `psi_t = (a_cent_t^T y_res_t) / (a_cent_t^T A_t)`, {v3['snmm_g'][b_fac]:.4f}%) all converge within `{rc['step3_max_variant_bound_pp']:.2f} pp` of Linear ICE across all five facilities. (Unstabilized single-cell IPW restricted solely to observed `A=(1,1,1,1)` episodes is not used because it discards roughly 95% of episode records and inflates finite-sample variance fivefold.)

### Tempting wrong approaches
1. *CV-Winning Standard Regression / Frontier ML (`OLS_all + OLS_WZ + Reg_cond_L` or `HistGBT` on all cleaned columns):* Files `D_amb` from `{w1_min:.2f}` to `{w1_max:.2f} t/yr`, `F_0` from `{w2_min:.2f}` to `{w2_max:.2f} t/yr`, and `r_res` from `{w3_min:.2f}%` to `{w3_max:.2f}%`, yielding uncurtailed net loads from `{l_w_min:.2f}` to `{l_w_max:.2f} t/yr` (falsely below every facility license ceiling) and assigning **0% Cap to all five facilities**. Ruled out by Compliance Order MMB-2027-11 Sections 2-4 ("excess dissolved solute concentration attributable to corridor activity above the natural catchment background expected under that reach's observed 2026 catchment hydrology", "causal marginal perimeter seepage load generated per additional tonne of facility throughput across the 2019-2026 archive, isolated from concurrent regional meteorological and ambient environmental conditions", "expected post-episode breakthrough escape percentage ... under a statutory operating policy enforcing continuous surge mitigation across weeks 1, 2, 3, and 4") and by empirical checks that only the causal models pass: cross-station reference ANOVA (`F = {d1d['f_all']:.1f}` vs. `{d1d['f_causal']:.2f}`), temporal lag direction (`Y -> Z`), dispatch-residual orthogonality (conditional `|t| > {rc['direct_cond_z_min_t']}` and residual-projection `|t| > {rc['direct_orthogonality_min_t']}` vs. `< 0.05`), and dynamic feedback collider attenuation.
2. *Naive Causal One-Step Fixes (`drop_Z1_only`, `Naive_2SLS`, `Base_IPW`):* Dropping only conductivity still leaves optical absorbance violating station invariance (`F = {d1d['f_drop_z1']:.1f}`, Burrinjuck `D_amb = {w1['drop_z1_only']['Burrinjuck Reach']:.2f} t/yr`); naive 2SLS using `Z` for `A` explodes `F_0` from `{nv_min:.1f}` to `{nv_max:.1f} t/yr` (`Full Suspension` everywhere); baseline-only Hajek IPW (`LogisticRegression(max_iter=500)` estimating `p_b = clip(P_hat(A_1=...=A_4=1 | C_0, L_1), 0.02, 0.98)` with weights `1(A=(1,1,1,1)) / p_b`) leaves `r_res` from `{bipw_min:.2f}%` to `{bipw_max:.2f}%`. Ruled out by Compliance Order MMB-2027-11 Sections 2-4 and empirical diagnostic tests: optical absorbance fails cross-station invariance (`F = {d1d['f_drop_z1']:.1f}`), dispatch `Z` fails IV exclusion (`t(Z -> W | A, X) = {d2_0['t_z_on_w_excl_fail']:+.1f}`), and baseline-only IPW ignores intermediate surge feedback (`t(A_1 -> L_2) = {d3_0['t_a1_to_l2']:.1f}`).
"""
    (TASK_DIR / "submission.md").write_text(sub_md.strip() + "\n", encoding="utf-8")


def main():
    global TASK_DIR, TARGET_DIR, GOLDEN_DIR, GEN_OUT_DIR
    ap = argparse.ArgumentParser(description="Build task2 Arch 6 pack, goldens, figures, effort, and ZIPs.")
    ap.add_argument("--out", type=str, default=None, help="Optional scratch output root for byte-identical rebuild verification.")
    args = ap.parse_args()

    write_task_files = True
    if args.out:
        out_root = Path(args.out).resolve()
        TASK_DIR = out_root
        TARGET_DIR = out_root / "target"
        GOLDEN_DIR = out_root / "golden"
        GEN_OUT_DIR = out_root / "generator"
        write_task_files = False

    gen_info = generate_pack(core.SEED)
    sol = solve_from_disk(TARGET_DIR)
    schedule_summary = build_goldens(sol)
    write_outputs(sol, schedule_summary, write_task_files=write_task_files)

    print("BUILD COMPLETE (task2 Arch 6):")
    print(f"  Schedule: {schedule_summary}")
    print(f"  QA dropped: drift={gen_info['drift_ref_count']}+{gen_info['drift_aud_count']}, bypass={gen_info['bypass_count']}, fault={gen_info['fault_ep_count']}")
    for f in core.FACILITIES:
        print(f"  {f:18s}: D_amb={sol['r1']['golden'][f]:.4f} | F_0={sol['r2']['golden'][f]:.4f} | "
              f"r_res={sol['r3']['golden'][f]:.4f}% | c_req={sol['c_golden'][f]:.2f}% -> {sol['notches_golden'][f]}")


if __name__ == "__main__":
    main()
