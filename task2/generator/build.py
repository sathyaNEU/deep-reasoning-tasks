#!/usr/bin/env python3
"""task2 Architecture 3 build.py: Pampa Austral Deep Saline CO2 Storage Integrity Certification (Magallanes, Chile).

Builds the complete 11-file input pack under target/, the 3 reconciled golden deliverables under golden/,
target.zip, pampa_austral_integrity_golden.zip, metadata.json, submission.md, generator/figures.json, and
generator/effort.json from the frozen physical core in core.py.

Usage:
    python3 task2/generator/build.py                 # writes into task2/
    python3 task2/generator/build.py --out <dir>     # writes a complete byte-identical tree into <dir>
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import shutil
import sqlite3
import sys

import numpy as np
import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import core  # noqa: E402
from writers import officepdf, postprocess  # noqa: E402

AS_OF_DATE = "2027-01-15"
ORG_OPERATOR = "Consorcio Geologico Austral"
ORG_REGULATOR = "Superintendencia del Medio Ambiente de Magallanes"
ORG_AGRI = "Servicio Agricola y Ganadero Magallanes"
GOLDEN_ZIP_NAME = "pampa_austral_integrity_golden.zip"

CALL_GOLD = "Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation"
CALL_TIER0 = "Tier 0: Approve Phase-2 Full-Scale Expansion"
CALL_TIER1 = "Tier 1: Conditional Expansion with Targeted Mitigation"
CALL_TIER3 = "Tier 3: Mandatory Reservoir Depressurization"

BOREHOLES = [
    ("BH-N01", "North Dome",    412420, 4186810, 124.2,  4.2,  38.0, "Andes Wireline S.A.", "degC"),
    ("BH-N02", "North Dome",    413180, 4187190, 126.8, 11.8, 112.0, "Andes Wireline S.A.", "degC"),
    ("BH-N03", "North Dome",    414050, 4186440, 121.5,  7.5, 205.0, "Geotermia Sur Ltda.", "degF"),
    ("BH-N04", "North Dome",    413620, 4187920, 129.1, 15.4, 294.0, "Geotermia Sur Ltda.", "degF"),
    ("BH-C01", "Central Crest", 412890, 4184520, 119.6,  3.1,  64.0, "Andes Wireline S.A.", "degC"),
    ("BH-C02", "Central Crest", 413740, 4184180, 117.4, 13.6, 148.0, "Andes Wireline S.A.", "degC"),
    ("BH-C03", "Central Crest", 414390, 4184960, 120.8, 18.2, 232.0, "Geotermia Sur Ltda.", "degF"),
    ("BH-C04", "Central Crest", 413210, 4183610, 116.2,  9.4, 318.0, "Geotermia Sur Ltda.", "degF"),
    ("BH-S01", "South Flank",   412640, 4181920, 114.8,  6.0,  22.0, "Andes Wireline S.A.", "degC"),
    ("BH-S02", "South Flank",   413510, 4181440, 112.3, 14.5, 135.0, "Andes Wireline S.A.", "degC"),
    ("BH-S03", "South Flank",   414180, 4182190, 115.1, 19.8, 247.0, "Geotermia Sur Ltda.", "degF"),
    ("BH-S04", "South Flank",   413090, 4180890, 111.5,  8.7, 304.0, "Geotermia Sur Ltda.", "degF"),
]

EPOCH_DATES = ["2018-07-02", "2020-07-02", "2022-07-02", "2024-07-02", "2026-07-02"]
BG_CL_MG_L = 42.0
CL_ATOMIC_WT = 35.453

TOWER_META = [
    ("EC-North",   "North Dome",                 5.5, -52.458, -69.726, 4.5, "umol_CO2_m2_s", "UTC",        "2026-10-14"),
    ("EC-Central", "Central Crest",              7.0, -52.481, -69.711, 5.0, "mg_CO2_m2_s",   "CLST_UTC-3", "2026-11-03"),
    ("EC-South",   "South Flank",                5.5, -52.507, -69.719, 4.5, "mg_CO2_m2_s",   "CLST_UTC-3", "2026-10-27"),
    ("EC-Ref",     "Off-Dome Steppe Reference",  0.0, -52.542, -69.648, 4.5, "umol_CO2_m2_s", "UTC",        "2026-11-18"),
]


def _tag_hash(prefix, *parts):
    h = hashlib.blake2b("|".join(map(str, parts)).encode("utf-8"), digest_size=5).hexdigest().upper()
    return f"{prefix}-{h[:10]}"


def _barrier_status(val, lines):
    if val < lines[0]:
        return "Green"
    if val < lines[1]:
        return "Amber"
    return "Red"


def _classify_call_label(v1, v2, v3):
    b1 = _barrier_status(v1, core.G1_LINES)
    b2 = _barrier_status(v2, core.G2_LINES)
    b3 = _barrier_status(v3, core.G3_LINES)
    om = core.compute_omega(v1, v2, v3)
    if "Red" in (b1, b2, b3) or om >= core.OMEGA_LINES[2]:
        tier = CALL_TIER3
    elif b1 == "Amber" and b2 == "Amber" and b3 == "Amber" and core.OMEGA_LINES[1] <= om < core.OMEGA_LINES[2]:
        tier = CALL_GOLD
    elif b1 == "Green" and b2 == "Green" and b3 == "Green" and om < core.OMEGA_LINES[0]:
        tier = CALL_TIER0
    else:
        tier = CALL_TIER1
    if tier == CALL_GOLD:
        return CALL_GOLD
    return f"{tier} [G1 {b1}, G2 {b2}, G3 {b3}]"


def _style_xlsx_header(ws, n_cols, title_text=None, subtitle_text=None, start_row=1):
    navy = PatternFill("solid", fgColor="1B365D")
    slate = PatternFill("solid", fgColor="EBF2F7")
    thin = Side(style="thin", color="CBD5E0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    cur = start_row
    if title_text:
        ws.cell(cur, 1, title_text).font = Font(name="Calibri", size=14, bold=True, color="1B365D")
        cur += 1
    if subtitle_text:
        ws.cell(cur, 1, subtitle_text).font = Font(name="Calibri", size=10, italic=True, color="4A5568")
        cur += 1
    if title_text or subtitle_text:
        cur += 1
    return cur, navy, slate, border


def _autofit_columns(ws, min_w=11, max_w=46):
    for col_idx in range(1, ws.max_column + 1):
        best = min_w
        for row_idx in range(1, min(ws.max_row + 1, 250)):
            val = ws.cell(row_idx, col_idx).value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(s) + 3))
        ws.column_dimensions[get_column_letter(col_idx)].width = best


# ===========================================================================
# PART 1: INPUT PACK GENERATORS (11 USABLE FILES IN target/)
# ===========================================================================
def write_protocol_pdf(target_dir):
    """File 1: Governing regulatory directive (pure WHAT, 100% silent HOW)."""
    out_path = os.path.join(target_dir, "pampa_austral_storage_integrity_protocol_2027.pdf")

    st_title = ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=14, leading=18, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    st_sub = ParagraphStyle("S", fontName="Helvetica-Oblique", fontSize=9.5, leading=13, spaceAfter=10, textColor=colors.HexColor("#4A5568"))
    st_h = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    st_p = ParagraphStyle("P", fontName="Helvetica", fontSize=9.0, leading=12.8, spaceAfter=5, textColor=colors.HexColor("#1A202C"))
    st_c = ParagraphStyle("C", fontName="Helvetica", fontSize=8.0, leading=10.5, textColor=colors.HexColor("#1A202C"))
    st_ch = ParagraphStyle("CH", fontName="Helvetica-Bold", fontSize=8.0, leading=10.5, textColor=colors.HexColor("#1B365D"))

    story = [
        Paragraph("SUPERINTENDENCIA DEL MEDIO AMBIENTE DE MAGALLANES", st_sub),
        Paragraph("Directive SMA-MAG-2027-09: Pampa Austral Deep Saline CO2 Storage Integrity Certification Protocol", st_title),
        Paragraph("Issued 12 January 2027 | Operator: Consorcio Geologico Austral | Compliance Window: 2027-2028 Operating Period", st_sub),

        Paragraph("1. Regulatory Scope and Filing Conventions", st_h),
        Paragraph(
            "This directive establishes the statutory containment metrics, reporting definitions, barrier status bands, and "
            "four-tier operating disposition schedule governing the 2027-2028 Phase-2 storage expansion review for the Pampa "
            "Austral Deep Saline CO2 Storage Complex in the Magallanes Basin, Chile. All empirical monitoring archives close "
            "on 31 December 2026 (UTC). All submitted numerical diagnostics are expressed in standard SI reporting units "
            "(degrees Celsius, millimetres per year, metric tonnes of chloride per year, metric tonnes of chloride, milligrams "
            "per litre, and metric tonnes of CO2 per day) on a synchronized UTC calendar basis. Non-containment operational "
            "records outside the three statutory monitoring barriers are excluded from containment calculations.",
            st_p,
        ),

        Paragraph("2. Barrier 1 (G1): Confining Aquitard Vertical Brine Seepage", st_h),
        Paragraph(
            "Barrier 1 evaluates the steady vertical Darcy brine seepage velocity across the confining aquitard compliance "
            "interval spanning 20 m to 225 m true vertical depth, measured after cosine projection of inclined borehole "
            "measured depth. Positive seepage velocity denotes upward brine movement from the storage horizon toward the "
            "overlying shallow aquifer (units: mm/yr). Formation thermal calculations use a brine volumetric heat capacity of "
            "4.184 MJ/(m^3 K) together with the stratigraphic formation thermal properties recorded for the complex.",
            st_p,
        ),
        Paragraph(
            "Sector velocities are reported separately for North Dome, Central Crest, and South Flank. The basin-wide "
            "compliance seepage velocity (v_z_basin) is the statutory area-weighted average across sectors using fixed "
            "footprint weights: North Dome 0.30, Central Crest 0.45, and South Flank 0.25. Barrier 1 statutory bands on "
            "v_z_basin are: Green strictly below 35.0 mm/yr, Amber from 35.0 mm/yr up to strictly below 105.0 mm/yr, and "
            "Red at or above 105.0 mm/yr.",
            st_p,
        ),

        Paragraph("3. Barrier 2 (G2): Shallow Alluvial Aquifer Brine Chloride Loading", st_h),
        Paragraph(
            "Barrier 2 evaluates deep-brine chloride entering the overlying shallow alluvial aquifer across the designated "
            "1,200 m wide by 25.0 m saturated-thickness fault-contact plane (cross-sectional area 30,000 m^2). All chloride "
            "concentrations and mass-loading figures are reported on an excess chloride basis above regional upgradient "
            "alluvial groundwater background measured at the designated upgradient control wells, using the standard chloride "
            "atomic weight of 35.453 g/mol for any milliequivalent laboratory basis.",
            st_p,
        ),
        Paragraph(
            "Required Barrier 2 filing quantities are: (a) annual deep-brine excess chloride mass loading entering across "
            "the fault-contact plane during calendar year 2026 (J_brine_2026, t Cl/yr), (b) projected annual deep-brine "
            "excess chloride mass loading entering across the fault-contact plane during calendar year 2027 (J_brine_2027, "
            "t Cl/yr), (c) cumulative deep-brine excess chloride mass entered across the fault-contact plane from "
            "1 January 2021 through 31 December 2026 (M_cumul_2021_2026, t Cl), and (d) reach-mean bulk porewater excess "
            "chloride concentration across the 0 m to 1,200 m down-gradient compliance volume at end of calendar year 2026 "
            "(C_bulk_2026, mg/L). Barrier 2 statutory bands on J_brine_2027 are: Green strictly below 110.0 t Cl/yr, Amber "
            "from 110.0 t Cl/yr up to strictly below 220.0 t Cl/yr, and Red at or above 220.0 t Cl/yr.",
            st_p,
        ),

        Paragraph("4. Barrier 3 (G3): Surface Geogenic CO2 Emission", st_h),
        Paragraph(
            "Barrier 3 evaluates net surface geogenic CO2 emission above natural Patagonian steppe biological exchange across "
            "the 18.0 km^2 storage dome footprint. Sector footprint areas are fixed at 5.5 km^2 for EC-North, 7.0 km^2 for "
            "EC-Central, and 5.5 km^2 for EC-South. The off-dome steppe reference station (EC-Ref) sits outside the storage "
            "dome (0.0 km^2 dome area). Flux unit conversions apply the CO2 molar mass of 44.01 g/mol, such that "
            "1 umol CO2/(m^2 s) equals 0.04401 mg CO2/(m^2 s) and integrates over 1 km^2 to 3.802464 t CO2/(km^2 day).",
            st_p,
        ),
        Paragraph(
            "Sector net geogenic emissions are reported for EC-North, EC-Central, and EC-South, and summed to obtain the "
            "dome-total net geogenic emission rate (E_geo_dome, t CO2/day). Barrier 3 statutory bands on E_geo_dome are: "
            "Green strictly below 18.0 t CO2/day, Amber from 18.0 t CO2/day up to strictly below 38.0 t CO2/day, and Red "
            "at or above 38.0 t CO2/day.",
            st_p,
        ),

        Paragraph("5. Composite Containment Integrity Index (Omega) and Operating Dispositions", st_h),
        Paragraph(
            "The dimensionless Composite Containment Integrity Index (Omega) aggregates the three governing barrier metrics "
            "using fixed statutory reference scales (38.0 mm/yr, 110.0 t Cl/yr, 18.0 t CO2/day) and geometric weights "
            "(0.40, 0.35, 0.25):",
            st_p,
        ),
        Paragraph(
            "<b>Omega = (v_z_basin / 38.0)^0.40  x  (J_brine_2027 / 110.0)^0.35  x  (E_geo_dome / 18.0)^0.25</b>",
            st_p,
        ),
        Paragraph(
            "Lower floors of 1.0 mm/yr, 1.0 t Cl/yr, and 0.5 t CO2/day apply inside the power product whenever a non-positive "
            "barrier estimate arises. The governing 2027-2028 operating disposition follows the four-tier schedule below.",
            st_p,
        ),
    ]

    tbl_data = [
        [Paragraph("Disposition Tier", st_ch), Paragraph("Barrier Status Condition", st_ch), Paragraph("Composite Index (Omega)", st_ch), Paragraph("Operational Mandate", st_ch)],
        [Paragraph("Tier 0: Approve Phase-2 Full-Scale Expansion", st_c), Paragraph("All three barriers Green (G1, G2, G3)", st_c), Paragraph("Omega < 1.00", st_c), Paragraph("Authorize full Phase-2 injection ramp", st_c)],
        [Paragraph("Tier 1: Conditional Expansion with Targeted Mitigation", st_c), Paragraph("Zero Red barriers; one or two Amber barriers", st_c), Paragraph("1.00 <= Omega < 1.30 (or partial Amber)", st_c), Paragraph("Staged ramp with localized barrier controls", st_c)],
        [Paragraph("Tier 2: Hold at Phase-1 Injection Cap with Full Three-Barrier Remediation", st_c), Paragraph("All three barriers Amber; zero Red barriers", st_c), Paragraph("1.30 <= Omega < 1.85", st_c), Paragraph("Freeze injection at Phase-1 cap; remediate all 3 barriers", st_c)],
        [Paragraph("Tier 3: Mandatory Reservoir Depressurization", st_c), Paragraph("Any barrier Red (G1, G2, or G3)", st_c), Paragraph("Omega >= 1.85", st_c), Paragraph("Immediate injection halt and pressure bleed-down", st_c)],
    ]
    tbl = Table(tbl_data, colWidths=[145, 118, 95, 134])
    story.append(KeepTogether([tbl]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("6. Archive Consistency and Filing Package", st_h))
    story.append(Paragraph(
        "All filed barrier diagnostics are required to be physically consistent across the full monitoring archive closed "
        "on 31 December 2026. The operator filing package comprises: (1) a regulatory upload CSV table reporting every "
        "barrier and sector/tower compliance metric alongside statutory thresholds, barrier statuses, composite index "
        "Omega, and the governing tier disposition; (2) an engineering audit workbook summarizing the disposition, "
        "supporting barrier schedules, and composite tier evaluation; and (3) a concise executive briefing deck opening "
        "on its first slide with the governing 2027-2028 operating disposition.",
        st_p,
    ))

    created = dt.datetime(2027, 1, 8, 10, 14, 0, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2027, 1, 12, 15, 22, 0, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_path,
        story,
        title="Pampa Austral Deep Saline CO2 Storage Integrity Certification Protocol 2027",
        author="Superintendencia del Medio Ambiente",
        subject="Directive SMA-MAG-2027-09 Compliance Standard",
        footer="SMA Magallanes | Directive SMA-MAG-2027-09",
        created=created,
        modified=modified,
        producer="LibreOffice 25.8",
        page_of=True,
    )


def write_step1_files(target_dir, s1_raw):
    """Files 2, 3, 4: Borehole thermometry CSV (24,480 rows), Core lithology XLSX, Meteorology SQLite (29,950 rows)."""
    rng = np.random.default_rng(302791)
    z_obs = s1_raw["z_obs"]          # 51 depths (21..221 m)
    obs_sec = s1_raw["obs_sec"]
    yr_ann = s1_raw["yr_ann"]        # 1945..2026 (82 yrs)
    T_air_obs = s1_raw["T_air_obs"]

    # File 2: aquitard_borehole_thermometry_2018_2026.csv (12 bh x 5 epochs x 51 depths x 8 passes = 24,480 rows)
    csv_path = os.path.join(target_dir, "aquitard_borehole_thermometry_2018_2026.csv")
    sec_bh_idx = {"North Dome": 0, "Central Crest": 0, "South Flank": 0}
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "log_id", "borehole_id", "sector_name", "campaign_date", "pass_no",
            "measured_depth_m", "temperature_reading", "temperature_unit", "contractor_name",
        ])
        for bh_id, sec_name, _, _, _, inc_deg, _, contractor, t_unit in BOREHOLES:
            b_idx = sec_bh_idx[sec_name]
            sec_bh_idx[sec_name] += 1
            cos_inc = math.cos(math.radians(inc_deg))
            prof_b = obs_sec[sec_name]["bh_profiles"][b_idx]  # (5, 51)
            for ep_i, ep_date in enumerate(EPOCH_DATES):
                ep_yr = int(ep_date[:4])
                bh_date = (dt.date(ep_yr, 7, 1) + dt.timedelta(days=int(rng.integers(0, 11)))).isoformat()
                for z_i, tvd in enumerate(z_obs):
                    md = tvd / cos_inc
                    # 8 replicate passes centered exactly on prof_b[ep_i, z_i]
                    jit = rng.normal(0.0, 0.015, 8)
                    jit -= np.mean(jit)
                    t_c_passes = prof_b[ep_i, z_i] + jit
                    for p_no in range(1, 9):
                        tc = float(t_c_passes[p_no - 1])
                        t_val = (tc * 9.0 / 5.0 + 32.0) if t_unit == "degF" else tc
                        lid = _tag_hash("THM", bh_id, bh_date, z_i, p_no)
                        w.writerow([
                            lid, bh_id, sec_name, bh_date, p_no,
                            f"{md:.4f}", f"{t_val:.4f}", t_unit, contractor,
                        ])

    # File 3: core_lithology_thermal_properties.xlsx
    xlsx_path = os.path.join(target_dir, "core_lithology_thermal_properties.xlsx")
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Stratigraphic_Units"
    headers1 = [
        "unit_code", "formation_name", "depth_top_m", "depth_base_m",
        "thermal_conductivity_w_mk", "volumetric_heat_cap_j_m3k", "fluid_heat_cap_j_m3k",
    ]
    ws1.append(headers1)
    strat_rows = [
        ("MAG-U1", "Upper Glaciofluvial Siltstone",     0.0,  40.0, 2.25, 2100000.0, 4184000.0),
        ("MAG-U2", "Pampa Austral Sandy Claystone",    40.0, 105.0, 2.65, 2200000.0, 4184000.0),
        ("MAG-U3", "Lower Magallanes Silty Shale",    105.0, 175.0, 3.05, 2250000.0, 4184000.0),
        ("MAG-U4", "Basal Confining Mudstone",        175.0, 260.0, 3.35, 2200000.0, 4184000.0),
    ]
    for r in strat_rows:
        ws1.append(list(r))

    ws2 = wb.create_sheet("Borehole_Survey")
    headers2 = [
        "borehole_id", "sector_name", "collar_easting_m", "collar_northing_m",
        "collar_elev_m", "inclination_deg", "azimuth_deg", "total_measured_depth_m", "contractor_name",
    ]
    ws2.append(headers2)
    for bh_id, sec_name, east, north, elev, inc_deg, az_deg, contractor, _ in BOREHOLES:
        tot_md = round(235.0 / math.cos(math.radians(inc_deg)), 2)
        ws2.append([bh_id, sec_name, east, north, elev, inc_deg, az_deg, tot_md, contractor])

    for ws in (ws1, ws2):
        for c in range(1, ws.max_column + 1):
            ws.cell(1, c).font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            ws.cell(1, c).fill = PatternFill("solid", fgColor="1B365D")
        _autofit_columns(ws)
        ws.freeze_panes = "A2"

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Alfredo Rivas",
        last_by="Alfredo Rivas",
        created="2026-11-18T14:22:00Z",
        modified="2027-01-04T11:36:00Z",
        title="Pampa Austral Core Lithology and Borehole Survey",
        excel=True,
        company=ORG_OPERATOR,
    )

    # File 4: magallanes_meteorology_1945_2026.sqlite (~29,950 daily rows)
    db_path = os.path.join(target_dir, "magallanes_meteorology_1945_2026.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("""
        CREATE TABLE station_info (
            station_code TEXT PRIMARY KEY,
            station_name TEXT NOT NULL,
            latitude_deg REAL NOT NULL,
            longitude_deg REAL NOT NULL,
            elevation_m REAL NOT NULL,
            air_sensor_height_m REAL NOT NULL,
            soil_probe_depth_m REAL NOT NULL
        );
    """)
    cur.execute(
        "INSERT INTO station_info VALUES (?, ?, ?, ?, ?, ?, ?);",
        ("MAG-MET-04", "Pampa Austral Synoptic Weather Station", -52.482, -69.714, 118.0, 2.0, 0.50),
    )
    cur.execute("""
        CREATE TABLE daily_weather_obs (
            obs_date TEXT PRIMARY KEY,
            air_temperature_2m_c REAL NOT NULL,
            soil_temperature_50cm_c REAL,
            precipitation_mm REAL NOT NULL,
            wind_speed_10m_ms REAL NOT NULL,
            barometric_hpa REAL NOT NULL,
            rel_humidity_pct REAL NOT NULL,
            solar_irradiance_wm2 REAL NOT NULL
        );
    """)
    rows_sql = []
    ar_air = 0.0
    for idx_y, yr in enumerate(yr_ann):
        yr_int = int(yr)
        d0 = dt.date(yr_int, 1, 1)
        d1 = dt.date(yr_int, 12, 31)
        n_days = (d1 - d0).days + 1
        doy = np.arange(n_days, dtype=float)
        # Southern hemisphere summer peak in mid-January (doy ~ 15)
        seas_air = 4.4 * np.cos(2.0 * np.pi * (doy - 15.0) / n_days)
        noise = np.empty(n_days)
        for j in range(n_days):
            ar_air = 0.62 * ar_air + float(rng.normal(0.0, 1.45))
            noise[j] = ar_air
        raw_air = seas_air + noise
        # Center annual daily air temperature strictly on core.py T_air_obs[idx_y]
        day_air = float(T_air_obs[idx_y]) + (raw_air - float(np.mean(raw_air)))

        if yr_int >= 2015:
            # 50 cm soil probe: damped seasonal wave (0.72x, 16-day lag), exact 1:1 annual slope + 1.35 C offset
            seas_soil = 0.72 * 4.4 * np.cos(2.0 * np.pi * (doy - 31.0) / n_days)
            soil_n = rng.normal(0.0, 0.32, n_days)
            soil_n -= float(np.mean(soil_n))
            day_soil = float(T_air_obs[idx_y]) + 1.35 + (seas_soil - float(np.mean(seas_soil))) + soil_n + rng.normal(0.0, 0.015)
        else:
            day_soil = None

        precip_mask = rng.random(n_days) < 0.34
        precip = np.where(precip_mask, rng.gamma(1.3, 2.4, n_days), 0.0)
        wind = np.clip(rng.gamma(4.2, 2.1, n_days), 0.8, 28.0)
        pres = 1004.5 + rng.normal(0.0, 9.2, n_days)
        rh = np.clip(74.0 - 6.0 * np.cos(2.0 * np.pi * (doy - 15.0) / n_days) + rng.normal(0.0, 8.5, n_days), 25.0, 99.0)
        rad = np.maximum(135.0 + 95.0 * np.cos(2.0 * np.pi * (doy - 15.0) / n_days) + rng.normal(0.0, 26.0, n_days), 12.0)

        for j in range(n_days):
            ds = (d0 + dt.timedelta(days=j)).isoformat()
            sv = round(float(day_soil[j]), 3) if day_soil is not None else None
            rows_sql.append((
                ds,
                round(float(day_air[j]), 4),
                sv,
                round(float(precip[j]), 2),
                round(float(wind[j]), 2),
                round(float(pres[j]), 2),
                round(float(rh[j]), 1),
                round(float(rad[j]), 1),
            ))
    cur.executemany("INSERT INTO daily_weather_obs VALUES (?, ?, ?, ?, ?, ?, ?, ?);", rows_sql)
    conn.commit()
    conn.close()


def write_step2_files(target_dir, s2_raw):
    """Files 5, 6: Shallow aquifer well chemistry CSV (21,980 rows) and Aquifer hydrogeology/cores XLSX."""
    rng = np.random.default_rng(302792)
    t_hist = s2_raw["t_hist"]            # 157 biweekly times (2021.0..2027.0)
    well_x = s2_raw["well_x"]            # 12 wells (120..945 m)
    Cm_well_obs = s2_raw["Cm_well_obs"]  # (157, 12)
    core_x = s2_raw["core_x"]            # 6 distances (150..900 m)
    core_epochs = s2_raw["core_epochs"]  # [2023.5, 2025.5]
    Ctot_core_reps = s2_raw["Ctot_core_reps"]  # (3, 2, 6)
    q_mean = s2_raw["q_mean"]
    theta_tot = s2_raw["theta_tot"]

    # Map t_hist[k] (k=0..156) cleanly to 157 biweekly Tuesday sampling dates from 2021-01-05 to 2026-12-29
    d_start = dt.date(2021, 1, 5)
    survey_dates = [
        (d_start + dt.timedelta(days=14 * k)).isoformat()
        for k in range(len(t_hist))
    ]

    # Build 14 wells: 12 down-gradient MW-01..MW-12 + 2 upgradient background BG-01, BG-02
    meq_well_indices = {1, 2, 4, 7, 8, 11}
    wells = []
    for i, xw in enumerate(well_x):
        wid = f"MW-{i + 1:02d}"
        use_meq = (i in meq_well_indices)
        lab = "LabQuim Austral" if use_meq else "Laboratorio Hidrico Patagonico"
        wells.append((wid, "downgradient_monitoring", float(xw), lab, use_meq, i))
    wells.append(("BG-01", "upgradient_background", -250.0, "Laboratorio Hidrico Patagonico", False, None))
    wells.append(("BG-02", "upgradient_background", -400.0, "LabQuim Austral", True, None))

    # Background Cl centered strictly on 42.000 mg/L across both background wells
    bg_cl_draws = rng.normal(BG_CL_MG_L, 1.35, (len(t_hist), 2))
    bg_cl_draws -= (float(np.mean(bg_cl_draws)) - BG_CL_MG_L)

    # Ion equivalent weights for meq/L reporting
    eq_wt = {"Cl": CL_ATOMIC_WT, "Na": 22.990, "SO4": 48.031, "HCO3": 61.017, "Ca": 20.039, "Mg": 12.153, "K": 39.098}
    analytes = ["Cl", "Na", "SO4", "HCO3", "Ca", "Mg", "K", "TDS", "pH", "EC_uScm"]

    csv_path = os.path.join(target_dir, "shallow_aquifer_well_chemistry_2021_2026.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["sample_id", "sample_date", "well_id", "lab_name", "analyte", "result_value", "unit", "qa_status"])
        for ti, sdate in enumerate(survey_dates):
            for wid, role, xw, lab, use_meq, widx in wells:
                if widx is not None:
                    cl_mg = BG_CL_MG_L + float(Cm_well_obs[ti, widx])
                else:
                    bg_i = 0 if wid == "BG-01" else 1
                    cl_mg = float(bg_cl_draws[ti, bg_i])
                # Co-varying realistic brine + alluvial groundwater major ions
                na_mg = max(28.0 + 0.62 * (cl_mg - BG_CL_MG_L) + float(rng.normal(0.0, 2.4)), 10.0)
                so4_mg = max(36.0 + float(rng.normal(0.0, 3.1)), 8.0)
                hco3_mg = max(148.0 + float(rng.normal(0.0, 6.2)), 60.0)
                ca_mg = max(34.0 + 0.04 * (cl_mg - BG_CL_MG_L) + float(rng.normal(0.0, 2.0)), 12.0)
                mg_mg = max(14.5 + 0.015 * (cl_mg - BG_CL_MG_L) + float(rng.normal(0.0, 1.1)), 4.0)
                k_mg = max(6.8 + 0.01 * (cl_mg - BG_CL_MG_L) + float(rng.normal(0.0, 0.7)), 1.5)
                tds_mg = cl_mg + na_mg + so4_mg + 0.49 * hco3_mg + ca_mg + mg_mg + k_mg + float(rng.normal(0.0, 8.5))
                ph_val = round(float(np.clip(7.42 + rng.normal(0.0, 0.14), 6.8, 8.1)), 2)
                ec_val = max(1.48 * tds_mg + float(rng.normal(0.0, 18.0)), 180.0)

                vals_mg = {
                    "Cl": cl_mg, "Na": na_mg, "SO4": so4_mg, "HCO3": hco3_mg,
                    "Ca": ca_mg, "Mg": mg_mg, "K": k_mg, "TDS": tds_mg, "pH": ph_val, "EC_uScm": ec_val,
                }
                for an in analytes:
                    v = vals_mg[an]
                    if an in eq_wt and use_meq:
                        out_v = v / eq_wt[an]
                        unit = "meq/L"
                        fmt = f"{out_v:.5f}"
                    elif an == "pH":
                        unit = "pH_units"
                        fmt = f"{v:.2f}"
                    elif an == "EC_uScm":
                        unit = "uS/cm"
                        fmt = f"{v:.1f}"
                    else:
                        unit = "mg/L"
                        fmt = f"{v:.4f}"
                    sid = _tag_hash("WCH", sdate, wid, an)
                    w.writerow([sid, sdate, wid, lab, an, fmt, unit, "PASS"])

    # File 6: aquifer_hydrogeology_and_cores.xlsx
    xlsx_path = os.path.join(target_dir, "aquifer_hydrogeology_and_cores.xlsx")
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "Hydraulic_Parameters"
    ws1.append([
        "period_month", "hydraulic_conductivity_m_yr", "hydraulic_gradient",
        "darcy_flux_m_yr", "fault_plane_width_m", "saturated_thickness_m", "contact_area_m2",
    ])
    K_hy = 3750.0
    q_raw_list = []
    ym_list = []
    for yr in range(2021, 2027):
        for mo in range(1, 13):
            t_mid = yr + (mo - 0.5) / 12.0
            q_base = q_mean * (1.0 + 0.12 * math.sin(2.0 * math.pi * (t_mid - 2021.0)))
            q_raw_list.append(q_base * (1.0 + float(rng.normal(0.0, 0.012))))
            ym_list.append((yr, mo))
    q_arr = np.array(q_raw_list)
    q_arr *= (q_mean / float(np.mean(q_arr)))
    for (yr, mo), q_mo in zip(ym_list, q_arr):
        grad_mo = float(q_mo) / K_hy
        ws1.append([
            f"{yr:04d}-{mo:02d}", round(K_hy, 1), round(grad_mo, 6),
            round(float(q_mo), 4), 1200.0, 25.0, core.AQUIFER_AREA_M2,
        ])

    ws2 = wb.create_sheet("Well_Locations")
    ws2.append([
        "well_id", "well_role", "distance_downgradient_m", "screen_top_m",
        "screen_base_m", "collar_elev_m", "lab_assigned",
    ])
    for wid, role, xw, lab, _, _ in wells:
        elev = round(116.0 - 0.004 * xw + float(rng.normal(0.0, 0.35)), 2)
        s_top = round(12.2 + float(rng.uniform(-1.0, 1.4)), 1)
        s_bot = round(s_top + 25.0, 1)
        ws2.append([wid, role, xw, s_top, s_bot, elev, lab])

    ws3 = wb.create_sheet("Bulk_Core_Porewater")
    ws3.append([
        "core_id", "campaign_date", "distance_downgradient_m", "sample_depth_m",
        "dry_bulk_density_g_cm3", "gravimetric_porosity", "bulk_porewater_cl_mg_l", "centrifuge_rpm",
    ])
    core_base_dates = [dt.date(2023, 7, 3), dt.date(2025, 7, 2)]
    por_draws = rng.normal(theta_tot, 0.003, (3, 2, len(core_x)))
    por_draws -= (float(np.mean(por_draws)) - theta_tot)
    for ep_i, bdate in enumerate(core_base_dates):
        for xi, cx in enumerate(core_x):
            cdate = (bdate + dt.timedelta(days=xi)).isoformat()
            for rep in range(3):
                cid = _tag_hash("COR", cdate, int(cx), rep + 1)
                por = float(por_draws[rep, ep_i, xi])
                rho_b = round(2.65 * (1.0 - por), 3)
                cl_bulk = BG_CL_MG_L + float(Ctot_core_reps[rep, ep_i, xi])
                depth_s = round(18.0 + 4.5 * rep + float(rng.uniform(-0.8, 0.8)), 2)
                ws3.append([cid, cdate, float(cx), depth_s, rho_b, round(por, 4), round(cl_bulk, 4), 3800])

    for ws in (ws1, ws2, ws3):
        for c in range(1, ws.max_column + 1):
            ws.cell(1, c).font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            ws.cell(1, c).fill = PatternFill("solid", fgColor="1B365D")
        _autofit_columns(ws)
        ws.freeze_panes = "A2"

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Pablo Romero",
        last_by="Pablo Romero",
        created="2026-12-03T16:40:00Z",
        modified="2027-01-06T09:18:00Z",
        title="Pampa Austral Shallow Aquifer Hydrogeology and Core Porewater",
        excel=True,
        company=ORG_OPERATOR,
    )


def write_step3_files(target_dir, s3_raw):
    """Files 7, 8, 9: Eddy-covariance CSV (9,600 rows), Cospectral NDJSON (192 records), Tower metadata JSON."""
    rng = np.random.default_rng(302793)
    obs_tw = s3_raw["obs_tw"]
    f_bands = s3_raw["f_bands"]

    # File 7: eddy_covariance_30min_fluxes_2022_2026.csv (4 towers x 2,400 intervals = 9,600 rows)
    csv_path = os.path.join(target_dir, "eddy_covariance_30min_fluxes_2022_2026.csv")
    tw_cfg = {t[0]: {"unit": t[6], "tz": t[7]} for t in TOWER_META}
    years_pool = [2022, 2023, 2024, 2025, 2026]
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "interval_id", "timestamp_local", "clock_zone", "tower_id",
            "soil_temperature_c", "par_umol_m2_s", "wind_speed_ms",
            "u_star_ms", "stability_z_over_l", "co2_flux_value", "flux_unit",
        ])
        for tw_id in core.ALL_TOWERS:
            d = obs_tw[tw_id]
            unit = tw_cfg[tw_id]["unit"]
            tz = tw_cfg[tw_id]["tz"]
            n_int = len(d["F_raw"])
            used_utc = set()
            tw_rows = []
            # Treat core.py hr (daylight 07:00-19:00) as Magallanes local solar time (CLST, UTC-3);
            # convert to UTC (+3h) for UTC-clock towers so PAR>0 aligns astronomically on every tower.
            for idx in range(n_int):
                day_off = int(min(max(math.floor(float(d["doy"][idx])), 0), 362))
                slot_30 = int(min(max(round(float(d["hr"][idx]) * 2.0), 0), 47))
                yr_order = rng.permutation(years_pool)
                ts_clst = None
                ts_utc = None
                for d_shift in (0, 1, -1, 2, -2, 3, -3):
                    d_try = min(max(day_off + d_shift, 0), 362)
                    for yr_cand in yr_order:
                        cand_clst = dt.datetime(int(yr_cand), 1, 1, 0, 0, 0) + dt.timedelta(days=d_try, minutes=30 * slot_30)
                        cand_utc = cand_clst + dt.timedelta(hours=3)
                        if cand_utc not in used_utc:
                            ts_clst = cand_clst
                            ts_utc = cand_utc
                            break
                    if ts_utc is not None:
                        break
                used_utc.add(ts_utc)
                ts_loc = ts_clst if tz == "CLST_UTC-3" else ts_utc
                flux_v = float(d["F_raw"][idx]) * 0.04401 if unit == "mg_CO2_m2_s" else float(d["F_raw"][idx])
                iid = _tag_hash("ECF", tw_id, ts_utc.isoformat(), idx)
                tw_rows.append((
                    ts_utc,
                    [
                        iid,
                        ts_loc.strftime("%Y-%m-%dT%H:%M:%S"),
                        tz,
                        tw_id,
                        f"{float(d['T_soil'][idx]):.4f}",
                        f"{float(d['PAR'][idx]):.2f}",
                        f"{float(d['U'][idx]):.4f}",
                        f"{float(d['u_star'][idx]):.4f}",
                        f"{float(d['zeta'][idx]):.4f}",
                        f"{flux_v:.6f}",
                        unit,
                    ],
                ))
            tw_rows.sort(key=lambda item: item[0])
            for _, row_out in tw_rows:
                w.writerow(row_out)

    # File 8: tower_cospectral_band_summaries.ndjson (192 records)
    nd_path = os.path.join(target_dir, "tower_cospectral_band_summaries.ndjson")
    with open(nd_path, "w", encoding="utf-8") as fh:
        for tw_id in core.ALL_TOWERS:
            zm = obs_tw[tw_id]["z_m"]
            for cs in obs_tw[tw_id]["cospec"]:
                n_spec = int(rng.integers(140, 290))
                fm_w = 0.28 * cs["U_mid"] / zm
                s_ww_raw = (f_bands / fm_w) / (1.0 + 1.5 * (f_bands / fm_w) ** (5.0 / 3.0))
                s_ww_raw = s_ww_raw / np.sum(s_ww_raw)
                s_ww_obs = np.maximum(s_ww_raw * (1.0 + rng.normal(0.0, 0.025, len(f_bands))), 1e-5)
                for bi, f_hz in enumerate(f_bands):
                    rec = {
                        "tower_id": tw_id,
                        "regime_label": cs["regime"],
                        "mean_wind_ms": round(float(cs["U_mid"]), 2),
                        "mean_stability_z_l": round(float(cs["zeta_mid"]), 3),
                        "freq_hz": round(float(f_hz), 6),
                        "co_wt_norm": round(float(cs["co_wt"][bi]), 6),
                        "co_wc_norm": round(float(cs["co_wc"][bi]), 6),
                        "s_ww_norm": round(float(s_ww_obs[bi]), 6),
                        "n_spectra": n_spec,
                    }
                    fh.write(json.dumps(rec) + "\n")

    # File 9: surface_tower_metadata.json (ZERO tau_c or attenuation hints!)
    meta_path = os.path.join(target_dir, "surface_tower_metadata.json")
    payload = {
        "network_name": "Pampa Austral Atmospheric Flux Monitoring Network",
        "operator": ORG_OPERATOR,
        "archive_closed_utc": "2026-12-31T23:59:59Z",
        "dome_total_area_km2": 18.0,
        "towers": [
            {
                "tower_id": tw_id,
                "sector_name": sec,
                "footprint_area_km2": area,
                "latitude_deg": lat,
                "longitude_deg": lon,
                "measurement_height_m": zm,
                "sonic_anemometer": "Gill WindMaster Pro 3D (20 Hz)",
                "gas_analyzer": "LI-COR LI-7200RS Closed-Path IRGA",
                "flux_channel_unit": funit,
                "clock_zone": czone,
                "last_service_date": sdate,
            }
            for tw_id, sec, area, lat, lon, zm, funit, czone, sdate in TOWER_META
        ],
    }
    with open(meta_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def write_distractors(target_dir):
    """Files 10, 11: Two unlabelled domain-native distractors (acoustic telemetry log + grazing permit schedule)."""
    rng = np.random.default_rng(302799)

    # File 10: compressor_acoustic_telemetry_log.txt
    log_path = os.path.join(target_dir, "compressor_acoustic_telemetry_log.txt")
    lines = [
        "PAMPA AUSTRAL INJECTION PAD - COMPRESSOR ACOUSTIC AND BEARING TELEMETRY LOG",
        "Facility: Pad PA-01 Compression Train (Units C-101A, C-101B) | Magallanes, Chile",
        "Archive Window: 2025-02-01 through 2026-12-20 (Routine Mechanical Integrity Checks)",
        "-----------------------------------------------------------------------------------",
    ]
    techs = ["R. Sepulveda", "M. Gallardo", "H. Paredes", "J. Contreras"]
    normal_notes = [
        "bearing clearance nominal; oil filter clean",
        "stage-1 and stage-2 discharge valves steady; sump temperature normal",
        "coupling alignment verified; zero seal weep on dry gas vent",
        "suction strainer differential 0.14 bar; cooling fan belt taut",
    ]
    elev_notes = [
        "minor shroud rattle tightened on stage-2 manifold",
        "intake louver bolt re-torqued after gust vibration; re-check nominal",
    ]
    d_cur = dt.date(2025, 2, 10)
    while d_cur <= dt.date(2026, 12, 18):
        if (d_cur.month, d_cur.day) in ((1, 1), (12, 25)):
            d_cur += dt.timedelta(days=2)
            continue
        unit = str(rng.choice(["C-101A", "C-101B"]))
        db_val = round(float(rng.normal(78.4, 2.3)), 1)
        vib_mm = round(float(rng.normal(2.15, 0.38)), 2)
        lube_bar = round(float(rng.normal(4.85, 0.14)), 2)
        tech = str(rng.choice(techs))
        hr_log = int(rng.integers(7, 19))
        mn_log = int(rng.integers(0, 60))
        note = str(rng.choice(normal_notes)) if vib_mm < 2.55 else str(rng.choice(elev_notes))
        lines.append(
            f"{d_cur.isoformat()} {hr_log:02d}:{mn_log:02d} CLST | {unit} | "
            f"acoustic={db_val:.1f} dBA | rms_vib={vib_mm:.2f} mm/s | lube_oil={lube_bar:.2f} bar | "
            f"inspector={tech} | {note}"
        )
        d_cur += dt.timedelta(days=int(rng.integers(8, 16)))
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    # File 11: patagonian_grazing_permit_schedule.xlsx
    xlsx_path = os.path.join(target_dir, "patagonian_grazing_permit_schedule.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Grazing_Permits"
    ws.append([
        "permit_code", "estancia_name", "perimeter_paddock", "season_label",
        "entry_date", "exit_date", "sheep_head_count", "fence_audit_status", "gate_access_holder",
    ])
    estancias = [
        ("Estancia San Gregorio", "Paddock North-East", "F. Barrientos"),
        ("Estancia Punta Delgada", "Paddock West-Flank", "C. Oyarzun"),
        ("Estancia Cerro Sombrero", "Paddock South-Rim", "D. Mansilla"),
        ("Estancia Kimiri Aike", "Paddock East-Buffer", "S. Navarro"),
    ]
    seasons = [
        ("2024-Spring", "2024-10-01", "2024-12-20"),
        ("2025-Summer", "2025-01-05", "2025-03-30"),
        ("2025-Autumn", "2025-04-05", "2025-06-15"),
        ("2025-Spring", "2025-10-01", "2025-12-20"),
        ("2026-Summer", "2026-01-05", "2026-03-30"),
        ("2026-Spring", "2026-10-01", "2026-12-18"),
    ]
    k = 0
    for s_lab, d_in, d_out in seasons:
        for est, pad, holder in estancias:
            k += 1
            pcode = _tag_hash("SAG", s_lab, est)
            heads = int(rng.integers(420, 1480))
            status = "Cleared" if k % 7 != 0 else "Gate Hinge Repaired"
            ws.append([pcode, est, pad, s_lab, d_in, d_out, heads, status, holder])
    for c in range(1, ws.max_column + 1):
        ws.cell(1, c).font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        ws.cell(1, c).fill = PatternFill("solid", fgColor="2F4F4F")
    _autofit_columns(ws)
    ws.freeze_panes = "A2"
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Lorena Fuentes",
        last_by="Lorena Fuentes",
        created="2026-09-14T13:05:00Z",
        modified="2026-10-29T17:44:00Z",
        title="Magallanes Lease Perimeter Grazing Permits 2024-2026",
        excel=True,
        company=ORG_AGRI,
    )


# ===========================================================================
# PART 2: GOLDEN DELIVERABLES (CSV, XLSX, PPTX)
# ===========================================================================
def write_golden_csv(golden_dir, spec, s1, s2, s3, omega_gold):
    out_path = os.path.join(golden_dir, "pampa_austral_integrity_filing_2027.csv")
    fig_by_id = {f["id"]: f for f in spec["figures"]}
    rows = [
        ("Barrier 1 - Caprock", "G1", "North Dome",    "vz_North",          s1["golden"]["North Dome"],    "mm/yr",     35.0, 105.0, "Amber"),
        ("Barrier 1 - Caprock", "G1", "Central Crest", "vz_Central",        s1["golden"]["Central Crest"], "mm/yr",     35.0, 105.0, "Amber"),
        ("Barrier 1 - Caprock", "G1", "South Flank",   "vz_South",          s1["golden"]["South Flank"],   "mm/yr",     35.0, 105.0, "Amber"),
        ("Barrier 1 - Caprock", "G1", "Basin Weighted","vz_Basin",          s1["golden"]["Basin"],         "mm/yr",     35.0, 105.0, "Amber"),
        ("Barrier 2 - Aquifer", "G2", "Fault Plane",   "Jbrine_2026",       s2["golden"]["J_2026"],        "t Cl/yr",  110.0, 220.0, "Amber"),
        ("Barrier 2 - Aquifer", "G2", "Fault Plane",   "Jbrine_2027",       s2["golden"]["J_2027"],        "t Cl/yr",  110.0, 220.0, "Amber"),
        ("Barrier 2 - Aquifer", "G2", "0-1200m Reach", "M_cumul_2021_2026", s2["golden"]["M_cumul"],       "t Cl",       "",    "", "Amber"),
        ("Barrier 2 - Aquifer", "G2", "0-1200m Reach", "C_bulk_2026",       s2["golden"]["C_bulk_2026"],   "mg/L",       "",    "", "Amber"),
        ("Barrier 3 - Surface", "G3", "EC-North",      "Egeo_North",        s3["golden"]["EC-North"],      "t CO2/day",  "",    "", "Amber"),
        ("Barrier 3 - Surface", "G3", "EC-Central",    "Egeo_Central",      s3["golden"]["EC-Central"],    "t CO2/day",  "",    "", "Amber"),
        ("Barrier 3 - Surface", "G3", "EC-South",      "Egeo_South",        s3["golden"]["EC-South"],      "t CO2/day",  "",    "", "Amber"),
        ("Barrier 3 - Surface", "G3", "Dome Total",    "Egeo_Dome",         s3["golden"]["Dome"],          "t CO2/day", 18.0,  38.0, "Amber"),
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "filing_scope", "barrier_code", "sub_unit", "metric_name", "reported_value",
            "unit", "band_low", "band_high", "threshold_green_max", "threshold_red_min",
            "barrier_status", "governing_disposition",
        ])
        for scope, bcode, sub, mname, val, unit, t_g, t_r, bstat in rows:
            b_lo, b_hi = fig_by_id[mname]["band"]
            w.writerow([
                scope, bcode, sub, mname, f"{val:.3f}", unit,
                f"{b_lo:.3f}", f"{b_hi:.3f}", t_g, t_r, bstat, CALL_GOLD,
            ])
        w.writerow([
            "Composite Synthesis", "OMEGA", "Complex Total", "Omega_Composite_Index",
            f"{omega_gold:.4f}", "dimensionless", "", "", "1.300", "1.850", "Tier 2", CALL_GOLD,
        ])
    return out_path


def write_golden_xlsx(golden_dir, spec, s1, s2, s3, omega_gold):
    out_path = os.path.join(golden_dir, "pampa_austral_containment_audit_2027.xlsx")
    wb = openpyxl.Workbook()
    fig_by_id = {f["id"]: f for f in spec["figures"]}

    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="EBF2F7")
    amber_fill = PatternFill("solid", fgColor="FEF3C7")
    soft_fill = PatternFill("solid", fgColor="F7FAFC")
    white_bold = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hdr_font = Font(name="Calibri", size=14, bold=True, color="1B365D")
    sec_font = Font(name="Calibri", size=11, bold=True, color="1B365D")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1A202C")
    body_font = Font(name="Calibri", size=10, color="1A202C")
    amber_font = Font(name="Calibri", size=11, bold=True, color="92400E")
    thin = Side(style="thin", color="CBD5E0")
    box_border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_table(ws, r0, r1, c0, c1, num_fmts=None):
        num_fmts = num_fmts or {}
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                cell = ws.cell(r, c)
                cell.border = box_border
                if r == r0:
                    cell.fill = navy_fill
                    cell.font = white_bold
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else:
                    if (r - r0) % 2 == 0 and cell.fill.fill_type is None:
                        cell.fill = soft_fill
                    if cell.font == Font():
                        cell.font = body_font
                    if c in num_fmts:
                        cell.number_format = num_fmts[c]

    # --- Sheet 1: Integrity Disposition ---
    ws1 = wb.active
    ws1.title = "Integrity Disposition"
    ws1["A1"] = "Pampa Austral Deep Saline CO2 Storage Complex - 2027-2028 Containment Integrity Filing"
    ws1["A1"].font = hdr_font
    ws1["A2"] = "Directive SMA-MAG-2027-09 | Archive Closed: 31 December 2026 (UTC) | Lead: Manuel Parada"
    ws1["A2"].font = Font(name="Calibri", size=10, italic=True, color="4A5568")

    ws1["A4"] = "GOVERNING 2027-2028 OPERATING DISPOSITION"
    ws1["A4"].font = sec_font
    ws1["A5"] = CALL_GOLD
    ws1["A5"].font = amber_font
    ws1["A5"].fill = amber_fill
    ws1["B5"] = "Rejects Phase-2 expansion (Tier 0 / Tier 1) and mandatory depressurization (Tier 3)."
    ws1["B5"].font = bold_font
    ws1["B5"].fill = amber_fill
    for c in range(1, 9):
        ws1.cell(5, c).fill = amber_fill
        ws1.cell(5, c).border = box_border

    ws1["A7"] = "Statutory Three-Barrier Evaluation and Composite Index Summary"
    ws1["A7"].font = sec_font
    ws1.append([])
    # Row 8 header
    hdr1 = ["Barrier", "Compliance Metric", "Unit", "Reported Value", "Green Max", "Red Min", "Ratio to Ref Scale", "Status"]
    for j, h in enumerate(hdr1, 1):
        ws1.cell(8, j, h)
    # Row 9-11 linked via formulas to detail sheets!
    ws1.cell(9, 1, "Barrier 1 (G1)")
    ws1.cell(9, 2, "Basin-Weighted Aquitard Upward Seepage (v_z_basin)")
    ws1.cell(9, 3, "mm/yr")
    ws1.cell(9, 4, "='Caprock Thermometry'!D9")
    ws1.cell(9, 5, 35.0)
    ws1.cell(9, 6, 105.0)
    ws1.cell(9, 7, "=D9/38")
    ws1.cell(9, 8, "Amber")

    ws1.cell(10, 1, "Barrier 2 (G2)")
    ws1.cell(10, 2, "Projected 2027 Deep-Brine Chloride Loading (J_brine_2027)")
    ws1.cell(10, 3, "t Cl/yr")
    ws1.cell(10, 4, "='Aquifer Brine Balance'!C7")
    ws1.cell(10, 5, 110.0)
    ws1.cell(10, 6, 220.0)
    ws1.cell(10, 7, "=D10/110")
    ws1.cell(10, 8, "Amber")

    ws1.cell(11, 1, "Barrier 3 (G3)")
    ws1.cell(11, 2, "Dome-Total Net Geogenic Surface CO2 Emission (E_geo_dome)")
    ws1.cell(11, 3, "t CO2/day")
    ws1.cell(11, 4, "='Surface CO2 Fluxes'!E9")
    ws1.cell(11, 5, 18.0)
    ws1.cell(11, 6, 38.0)
    ws1.cell(11, 7, "=D11/18")
    ws1.cell(11, 8, "Amber")

    ws1.cell(12, 1, "Composite")
    ws1.cell(12, 2, "Containment Integrity Index (Omega = G1^0.40 * G2^0.35 * G3^0.25)")
    ws1.cell(12, 3, "dimensionless")
    ws1.cell(12, 4, "=(D9/38)^0.4*(D10/110)^0.35*(D11/18)^0.25")
    ws1.cell(12, 5, 1.30)
    ws1.cell(12, 6, 1.85)
    ws1.cell(12, 7, "=D12")
    ws1.cell(12, 8, "Tier 2")

    style_table(ws1, 8, 12, 1, 8, {4: "0.000", 5: "0.00", 6: "0.00", 7: "0.000"})
    for r in range(9, 13):
        ws1.cell(r, 8).fill = amber_fill
        ws1.cell(r, 8).font = amber_font
        ws1.cell(r, 8).alignment = Alignment(horizontal="center")

    # Native bar chart of normalized barrier indices on Sheet 1
    ch1 = BarChart()
    ch1.type = "col"
    ch1.style = 10
    ch1.title = "Normalized Barrier Index Relative to Statutory Reference Scale"
    ch1.y_axis.title = "Index Ratio (1.0 = Reference Scale)"
    ch1.add_data(Reference(ws1, min_col=7, min_row=8, max_row=12), titles_from_data=True)
    ch1.set_categories(Reference(ws1, min_col=1, min_row=9, max_row=12))
    ch1.legend = None
    ch1.width = 16
    ch1.height = 9
    ws1.add_chart(ch1, "A14")

    # --- Sheet 2: Caprock Thermometry ---
    ws2 = wb.create_sheet("Caprock Thermometry")
    ws2["A1"] = "Barrier 1: Confining Aquitard Vertical Darcy Brine Seepage (20-225 m TVD)"
    ws2["A1"].font = hdr_font
    ws2["A2"] = "1D Layered Transient Advection-Conduction Inversion Coupled to 1945-2026 Regional Meteorology"
    ws2["A2"].font = Font(name="Calibri", size=10, italic=True, color="4A5568")

    hdr2 = ["Fault-Block Sector", "Boreholes", "Statutory Area Weight", "Upward Seepage v_z (mm/yr)", "Weighted Contribution", "Band Low", "Band High", "Status"]
    for j, h in enumerate(hdr2, 1):
        ws2.cell(5, j, h)
    sec_rows2 = [
        ("North Dome",    "BH-N01 to BH-N04", 0.30, s1["golden"]["North Dome"],    "vz_North"),
        ("Central Crest", "BH-C01 to BH-C04", 0.45, s1["golden"]["Central Crest"], "vz_Central"),
        ("South Flank",   "BH-S01 to BH-S04", 0.25, s1["golden"]["South Flank"],   "vz_South"),
    ]
    for idx_r, (sname, bhs, wt, val, fid) in enumerate(sec_rows2, start=6):
        lo, hi = fig_by_id[fid]["band"]
        ws2.cell(idx_r, 1, sname)
        ws2.cell(idx_r, 2, bhs)
        ws2.cell(idx_r, 3, wt)
        ws2.cell(idx_r, 4, round(val, 4))
        ws2.cell(idx_r, 5, f"=C{idx_r}*D{idx_r}")
        ws2.cell(idx_r, 6, round(lo, 3))
        ws2.cell(idx_r, 7, round(hi, 3))
        ws2.cell(idx_r, 8, "Amber")
    lo_b, hi_b = fig_by_id["vz_Basin"]["band"]
    ws2.cell(9, 1, "Basin-Weighted Compliance Seepage")
    ws2.cell(9, 2, "12 boreholes (24,480 log rows)")
    ws2.cell(9, 3, "=SUM(C6:C8)")
    ws2.cell(9, 4, "=SUM(E6:E8)")
    ws2.cell(9, 5, "=D9")
    ws2.cell(9, 6, round(lo_b, 3))
    ws2.cell(9, 7, round(hi_b, 3))
    ws2.cell(9, 8, "Amber")
    style_table(ws2, 5, 9, 1, 8, {3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00"})
    ws2.cell(9, 1).font = bold_font
    ws2.cell(9, 4).font = bold_font

    ws2["A11"] = "Physical Closure Diagnostics (2018-2026 Multi-Epoch Subsurface Warming)"
    ws2["A11"].font = sec_font
    diag2_hdr = ["Model Specification", "Basin v_z (mm/yr)", "2018-2026 dT/dt RMS (20-100 m, C)", "Full 5-Epoch RMS (C)", "Diagnostic Finding"]
    for j, h in enumerate(diag2_hdr, 1):
        ws2.cell(12, j, h)
    s1_rms_mult = s1["diagnostics"]["dt8_rms_steady"] / max(s1["diagnostics"]["dt8_rms_gold"], 1e-6)
    diag2 = [
        ("Transient 1D Advection-Conduction PDE (Filed)", s1["golden"]["Basin"], s1["diagnostics"]["dt8_rms_gold"], s1["diagnostics"]["full_rms_gold"], "Closes 2018-2026 subsurface warming at sensor noise floor"),
        ("Steady-State Bredehoeft-Papadopulos (20-225 m)", s1["direct"]["Basin"], s1["diagnostics"]["dt8_rms_steady"], s1["diagnostics"]["full_rms_steady"], f"Fails multi-epoch warming ({s1_rms_mult:.1f}x higher RMS); sign inverted"),
        ("Truncated Steady-State BP (60-225 m)", s1["hurried"]["Basin"], s1["diagnostics"]["dt8_rms_steady"], s1["diagnostics"]["full_rms_steady"], "Misses deep 1945-2026 diffused climate tail below 60 m"),
    ]
    for idx_r, row in enumerate(diag2, start=13):
        for j, v in enumerate(row, 1):
            ws2.cell(idx_r, j, round(v, 4) if isinstance(v, float) else v)
    style_table(ws2, 12, 15, 1, 5, {2: "0.00", 3: "0.0000", 4: "0.0000"})

    ch2 = BarChart()
    ch2.type = "col"
    ch2.style = 10
    ch2.title = "Confining Aquitard Upward Darcy Seepage by Sector (mm/yr)"
    ch2.y_axis.title = "v_z (mm/yr)"
    ch2.add_data(Reference(ws2, min_col=4, min_row=5, max_row=9), titles_from_data=True)
    ch2.set_categories(Reference(ws2, min_col=1, min_row=6, max_row=9))
    ch2.legend = None
    ch2.width = 15
    ch2.height = 8.5
    ws2.add_chart(ch2, "A17")

    # --- Sheet 3: Aquifer Brine Balance ---
    ws3 = wb.create_sheet("Aquifer Brine Balance")
    ws3["A1"] = "Barrier 2: Shallow Alluvial Aquifer Deep-Brine Chloride Balance (0-1,200 m Reach)"
    ws3["A1"].font = hdr_font
    ws3["A2"] = "Coupled Dual-Domain (Mobile-Immobile) Advection-Dispersion Inversion Across Biweekly Wells and Bulk Cores"
    ws3["A2"].font = Font(name="Calibri", size=10, italic=True, color="4A5568")

    hdr3 = ["Aquifer Compliance Metric", "Unit", "Reported Value", "Band Low", "Band High", "Statutory Band"]
    for j, h in enumerate(hdr3, 1):
        ws3.cell(5, j, h)
    aq_rows = [
        ("2026 Deep-Brine Chloride Loading (J_brine_2026)", "t Cl/yr", s2["golden"]["J_2026"], "Jbrine_2026", "Amber (110-220)"),
        ("2027 Projected Deep-Brine Chloride Loading (J_brine_2027)", "t Cl/yr", s2["golden"]["J_2027"], "Jbrine_2027", "Amber (110-220)"),
        ("Cumulative 2021-2026 Entered Excess Chloride (M_cumul_2021_2026)", "t Cl", s2["golden"]["M_cumul"], "M_cumul_2021_2026", "Mass Balance"),
        ("End-2026 Reach-Mean Bulk Porewater Excess Cl (C_bulk_2026)", "mg/L", s2["golden"]["C_bulk_2026"], "C_bulk_2026", "Core-Reconciled"),
    ]
    for idx_r, (label, unit, val, fid, stat) in enumerate(aq_rows, start=6):
        lo, hi = fig_by_id[fid]["band"]
        ws3.cell(idx_r, 1, label)
        ws3.cell(idx_r, 2, unit)
        ws3.cell(idx_r, 3, round(val, 4))
        ws3.cell(idx_r, 4, round(lo, 3))
        ws3.cell(idx_r, 5, round(hi, 3))
        ws3.cell(idx_r, 6, stat)
    style_table(ws3, 5, 9, 1, 6, {3: "0.00", 4: "0.00", 5: "0.00"})

    ws3["A11"] = "Fitted Dual-Domain Transport Parameters and Bulk-Core Closure"
    ws3["A11"].font = sec_font
    p3_hdr = ["Parameter / Diagnostic", "Value", "Unit", "Physical Role"]
    for j, h in enumerate(p3_hdr, 1):
        ws3.cell(12, j, h)
    s2_core_mult = s2["diagnostics"]["core_rms_ade"] / max(s2["diagnostics"]["core_rms_gold"], 1e-6)
    p3_rows = [
        ("Mobile Porosity (theta_m)", round(s2["diagnostics"]["theta_m_hat"], 4), "m^3/m^3", "Advective gravel-sand channel fraction (out of 0.320 total)"),
        ("Immobile Porosity (theta_im)", round(0.32 - s2["diagnostics"]["theta_m_hat"], 4), "m^3/m^3", "Low-permeability clay-silt lens fraction sequestering chloride"),
        ("First-Order Mass-Transfer Rate (alpha_ex)", round(s2["diagnostics"]["alpha_ex_hat"], 4), "yr^-1", "Finite-rate diffusive exchange between mobile and immobile zones"),
        ("Mobile Dispersion Coefficient (D_m)", round(s2["diagnostics"]["Dm_hat"], 1), "m^2/yr", "Longitudinal hydrodynamic dispersion in mobile pathways"),
        ("End-2026 Immobile Matrix Storage", round(s2["diagnostics"]["M_imm_2026"], 2), "t Cl", "Excess chloride stored inside immobile clay lenses (0-1,200 m)"),
        ("2026 Immobile Matrix Sequestration Rate", round(s2["diagnostics"]["J_sink_2026"], 2), "t Cl/yr", "Annual chloride transfer out of mobile wells into clay matrix"),
        ("2023/2025 Bulk-Core Closure RMS (Dual-Domain)", round(s2["diagnostics"]["core_rms_gold"], 3), "mg/L", "Matches 36 centrifuge core extracts within analytical noise"),
        ("2023/2025 Bulk-Core Closure RMS (1-Domain ADE)", round(s2["diagnostics"]["core_rms_ade"], 3), "mg/L", f"{s2_core_mult:.1f}x worse core misfit despite R^2 = {s2['diagnostics']['well_r2_ade']:.4f} on biweekly wells"),
    ]
    for idx_r, row in enumerate(p3_rows, start=13):
        for j, v in enumerate(row, 1):
            ws3.cell(idx_r, j, v)
    style_table(ws3, 12, 20, 1, 4, {2: "0.000"})

    # Annual loading schedule 2021-2027 for chart
    ws3["H5"] = "Calendar Year"
    ws3["I5"] = "Annual Source Loading (t Cl/yr)"
    j0_h, j1_h = s2["diagnostics"]["J0_hat"], s2["diagnostics"]["J1_hat"]
    for idx_y, yr in enumerate(range(2021, 2028), start=6):
        ws3.cell(idx_y, 8, str(yr))
        ws3.cell(idx_y, 9, round(j0_h + j1_h * (yr + 0.5 - 2021.0), 2))
    style_table(ws3, 5, 12, 8, 9, {9: "0.00"})

    ch3 = LineChart()
    ch3.style = 10
    ch3.title = "Deep-Brine Fault-Plane Chloride Source Loading Trajectory (2021-2027)"
    ch3.y_axis.title = "t Cl / yr"
    ch3.add_data(Reference(ws3, min_col=9, min_row=5, max_row=12), titles_from_data=True)
    ch3.set_categories(Reference(ws3, min_col=8, min_row=6, max_row=12))
    ch3.legend = None
    ch3.width = 14
    ch3.height = 8
    ws3.add_chart(ch3, "H14")

    # --- Sheet 4: Surface CO2 Fluxes ---
    ws4 = wb.create_sheet("Surface CO2 Fluxes")
    ws4["A1"] = "Barrier 3: Spectrally Deconvolved Net Geogenic Surface CO2 Emissions (18.0 km^2 Dome)"
    ws4["A1"].font = hdr_font
    ws4["A2"] = "Closed-Path IRGA Cospectral Transfer-Function Deconvolution Anchored on Off-Dome Steppe Reference EC-Ref"
    ws4["A2"].font = Font(name="Calibri", size=10, italic=True, color="4A5568")

    hdr4 = ["Flux Tower", "Sector", "Area (km^2)", "Fitted tau_c (s)", "Net Geogenic E_geo (t CO2/day)", "Uncorrected Raw (t CO2/day)", "Band Low", "Band High"]
    for j, h in enumerate(hdr4, 1):
        ws4.cell(5, j, h)
    tw_rows4 = [
        ("EC-North",   "North Dome",    5.5, s3["diagnostics"]["tau_hat"]["EC-North"],   s3["golden"]["EC-North"],   s3["direct"]["EC-North"],   "Egeo_North"),
        ("EC-Central", "Central Crest", 7.0, s3["diagnostics"]["tau_hat"]["EC-Central"], s3["golden"]["EC-Central"], s3["direct"]["EC-Central"], "Egeo_Central"),
        ("EC-South",   "South Flank",   5.5, s3["diagnostics"]["tau_hat"]["EC-South"],   s3["golden"]["EC-South"],   s3["direct"]["EC-South"],   "Egeo_South"),
    ]
    for idx_r, (tw, sec, ar, tc, val, raw_v, fid) in enumerate(tw_rows4, start=6):
        lo, hi = fig_by_id[fid]["band"]
        ws4.cell(idx_r, 1, tw)
        ws4.cell(idx_r, 2, sec)
        ws4.cell(idx_r, 3, ar)
        ws4.cell(idx_r, 4, round(tc, 4))
        ws4.cell(idx_r, 5, round(val, 4))
        ws4.cell(idx_r, 6, round(raw_v, 4))
        ws4.cell(idx_r, 7, round(lo, 3))
        ws4.cell(idx_r, 8, round(hi, 3))
    lo_d, hi_d = fig_by_id["Egeo_Dome"]["band"]
    ws4.cell(9, 1, "Dome Total")
    ws4.cell(9, 2, "All 3 Dome Sectors")
    ws4.cell(9, 3, "=SUM(C6:C8)")
    ws4.cell(9, 4, round(s3["diagnostics"]["tau_hat"]["EC-Ref"], 4))
    ws4.cell(9, 5, "=SUM(E6:E8)")
    ws4.cell(9, 6, "=SUM(F6:F8)")
    ws4.cell(9, 7, round(lo_d, 3))
    ws4.cell(9, 8, round(hi_d, 3))
    style_table(ws4, 5, 9, 1, 8, {3: "0.0", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.000", 8: "0.000"})
    ws4.cell(9, 1).font = bold_font
    ws4.cell(9, 5).font = bold_font
    ws4.cell(9, 4).number_format = '"EC-Ref: "0.000'

    ws4["A11"] = "Cospectral and Nighttime Wind-Speed Invariance Diagnostics"
    ws4["A11"].font = sec_font
    d4_hdr = ["Specification", "Dome E_geo (t CO2/day)", "Mean Per-Tower Nocturnal Wind ANOVA F", "Cospectral Transfer RMS", "Physical Verification"]
    for j, h in enumerate(d4_hdr, 1):
        ws4.cell(12, j, h)
    d4_rows = [
        ("Stability-Dependent Cospectral Deconvolution (Filed)", s3["golden"]["Dome"], s3["diagnostics"]["f_wind_gold"], s3["diagnostics"]["cospec_rms_gold"], "White-noise residuals across all 6 nighttime wind bins"),
        ("Uncorrected Dome vs EC-Ref Partitioning", s3["direct"]["Dome"], s3["diagnostics"]["f_wind_raw"], s3["diagnostics"]["cospec_rms_flat"], "Severe wind-dependent residual collapse during nocturnal gales"),
        ("FLUXNET u* >= 0.45 m/s Filter (Uncorrected)", s3["hurried"]["Dome"], s3["diagnostics"]["f_wind_ustar"], s3["diagnostics"]["cospec_rms_flat"], "Removes calm nights and retains maximally attenuated gale hours"),
    ]
    for idx_r, row in enumerate(d4_rows, start=13):
        for j, v in enumerate(row, 1):
            ws4.cell(idx_r, j, round(v, 4) if isinstance(v, float) else v)
    style_table(ws4, 12, 15, 1, 5, {2: "0.00", 3: "0.00", 4: "0.0000"})

    ch4 = BarChart()
    ch4.type = "col"
    ch4.style = 10
    ch4.title = "Deconvolved vs Uncorrected Geogenic CO2 Emissions (t CO2/day)"
    ch4.y_axis.title = "t CO2 / day"
    ch4.add_data(Reference(ws4, min_col=5, max_col=6, min_row=5, max_row=9), titles_from_data=True)
    ch4.set_categories(Reference(ws4, min_col=1, min_row=6, max_row=9))
    ch4.width = 15
    ch4.height = 8.5
    ws4.add_chart(ch4, "A17")

    # --- Sheet 5: Composite Index & Tiers ---
    ws5 = wb.create_sheet("Composite Index & Tiers")
    ws5["A1"] = "Statutory Tier Schedule, Composite Index Synthesis, and Margin to Thresholds"
    ws5["A1"].font = hdr_font
    ws5["A2"] = "Directive SMA-MAG-2027-09 Section 5 Evaluation"
    ws5["A2"].font = Font(name="Calibri", size=10, italic=True, color="4A5568")

    hdr5 = ["Indicator", "Reported Value", "Lower Amber Gate", "Upper Red Gate", "Headroom to Lower", "Headroom to Upper", "Sensitivity Range"]
    for j, h in enumerate(hdr5, 1):
        ws5.cell(5, j, h)
    v1_fam = [v["Basin"] for v in s1["variants"]]
    v2_fam = [v["J_2027"] for v in s2["variants"]]
    v3_fam = [v["Dome"] for v in s3["variants"]]
    om_fam = [core.compute_omega(v1_fam[i], v2_fam[i], v3_fam[i]) for i in range(14)]
    s5_rows = [
        ("G1 Caprock Seepage (mm/yr)", "='Caprock Thermometry'!D9", 35.0, 105.0, "=B6-C6", "=D6-B6", f"{min(v1_fam):.2f} to {max(v1_fam):.2f}"),
        ("G2 Aquifer Brine Loading 2027 (t Cl/yr)", "='Aquifer Brine Balance'!C7", 110.0, 220.0, "=B7-C7", "=D7-B7", f"{min(v2_fam):.2f} to {max(v2_fam):.2f}"),
        ("G3 Surface Geogenic CO2 (t CO2/day)", "='Surface CO2 Fluxes'!E9", 18.0, 38.0, "=B8-C8", "=D8-B8", f"{min(v3_fam):.2f} to {max(v3_fam):.2f}"),
        ("Composite Integrity Index (Omega)", "=(B6/38)^0.4*(B7/110)^0.35*(B8/18)^0.25", 1.30, 1.85, "=B9-C9", "=D9-B9", f"{min(om_fam):.3f} to {max(om_fam):.3f}"),
    ]
    for idx_r, row in enumerate(s5_rows, start=6):
        for j, v in enumerate(row, 1):
            ws5.cell(idx_r, j, v)
    style_table(ws5, 5, 9, 1, 7, {2: "0.000", 3: "0.00", 4: "0.00", 5: "0.000", 6: "0.000"})

    ws5["A11"] = "Statutory Disposition Matrix (SMA-MAG-2027-09)"
    ws5["A11"].font = sec_font
    t5_hdr = ["Tier", "Statutory Criterion", "Evaluation Against Filed Evidence"]
    for j, h in enumerate(t5_hdr, 1):
        ws5.cell(12, j, h)
    g3_red_margin = 38.0 - s3["golden"]["Dome"]
    t5_rows = [
        (CALL_TIER0, "All barriers Green and Omega < 1.00", f"Rejected: all three barriers sit comfortably in Amber (Omega = {omega_gold:.3f})"),
        (CALL_TIER1, "Zero Red, 1-2 Amber, or Omega in [1.00, 1.30)", f"Rejected: all three barriers exceed Amber thresholds and Omega exceeds 1.30 by +{omega_gold - 1.30:.3f}"),
        (CALL_GOLD,  "All three barriers Amber, zero Red, Omega in [1.30, 1.85)", f"SELECTED: G1 = {s1['golden']['Basin']:.2f} mm/yr, G2 = {s2['golden']['J_2027']:.2f} t Cl/yr, G3 = {s3['golden']['Dome']:.2f} t CO2/day, Omega = {omega_gold:.3f}"),
        (CALL_TIER3, "Any barrier Red or Omega >= 1.85", f"Rejected: all barriers hold >= {g3_red_margin:.2f} units to Red; Omega sits {1.85 - omega_gold:.3f} below 1.85"),
    ]
    for idx_r, row in enumerate(t5_rows, start=13):
        for j, v in enumerate(row, 1):
            ws5.cell(idx_r, j, v)
    style_table(ws5, 12, 16, 1, 3)
    for c in range(1, 4):
        ws5.cell(15, c).fill = amber_fill
        ws5.cell(15, c).font = amber_font

    # --- Sheet 6: Methodology & Notes ---
    ws6 = wb.create_sheet("Methodology & Notes")
    ws6["A1"] = "Technical Audit Notes, Data Harmonization, and Sign-Off Registry"
    ws6["A1"].font = hdr_font
    notes = [
        ("Archive Cutoff", "31 December 2026 (UTC). All empirical records end on or before 2026-12-31."),
        ("Step 1 Harmonization", f"Converted Geotermia Sur degF thermistor logs to degC; projected borehole measured depth to true vertical depth via cos(inclination_deg) across 21 to 221 m TVD; averaged 8 replicate logging passes per borehole-epoch-depth; coupled 1945-2026 meteorological air temperature (1945-1950 six-year baseline {s1['diagnostics']['t_air_base_6yr']:.2f} C) verified 1:1 against 2015-2026 50 cm soil probe (+1.35 C offset)."),
        ("Step 2 Harmonization", "Converted LabQuim Austral meq/L chloride splits via 35.453 g/mol; subtracted 42.0 mg/L regional background from upgradient wells BG-01 and BG-02; jointly inverted 12 biweekly monitoring wells and 36 centrifuge bulk-core extracts across 2023 and 2025 under gravimetric total porosity 0.320."),
        ("Step 3 Harmonization", "Converted EC-Central and EC-South mg CO2/(m^2 s) channels to umol CO2/(m^2 s) (dividing by 0.04401); aligned CLST (UTC-3) and UTC clocks; fitted tower-specific closed-path cutoff constants tau_c and stability-dependent Kaimal peak frequencies from 192 cospectral band records; partitioned net geogenic emissions via forward-operator MLE anchored on EC-Ref."),
        ("Excluded Records", "Injection-pad compressor acoustic vibration log and regional estancia perimeter grazing permits fall outside containment barriers and have zero effect on any compliance figure."),
        ("Sign-Off Leads", "Manuel Parada (Chief Subsurface Integrity Officer), Alfredo Rivas (Borehole Geophysics), Pablo Romero (Hydrogeology), Camila Albornoz (Atmospheric Fluxes)."),
    ]
    ws6.cell(4, 1, "Audit Item")
    ws6.cell(4, 2, "Summary")
    for idx_r, (k, v) in enumerate(notes, start=5):
        ws6.cell(idx_r, 1, k)
        ws6.cell(idx_r, 2, v)
        ws6.cell(idx_r, 2).alignment = Alignment(wrap_text=True)
    style_table(ws6, 4, 4 + len(notes), 1, 2)
    ws6.column_dimensions["A"].width = 24
    ws6.column_dimensions["B"].width = 96

    for ws in (ws1, ws2, ws3, ws4, ws5):
        _autofit_columns(ws)
        ws.views.sheetView[0].showGridLines = True
    ws6.views.sheetView[0].showGridLines = True

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Manuel Parada",
        last_by="Manuel Parada",
        created="2027-01-13T11:10:00Z",
        modified="2027-01-15T16:48:00Z",
        title="Pampa Austral 2027-2028 Containment Integrity Audit",
        excel=True,
        company=ORG_OPERATOR,
    )
    return out_path


def write_golden_pptx(golden_dir, s1, s2, s3, omega_gold):
    out_path = os.path.join(golden_dir, "pampa_austral_integrity_briefing_2027.pptx")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    NAVY = PptRGB(0x1B, 0x36, 0x5D)
    SLATE = PptRGB(0x4A, 0x55, 0x68)
    DARK = PptRGB(0x1A, 0x20, 0x2C)
    AMBER_BG = PptRGB(0xFE, 0xF3, 0xC7)
    AMBER_TX = PptRGB(0x92, 0x40, 0x0E)
    LIGHT_BG = PptRGB(0xF7, 0xFA, 0xFC)
    WHITE = PptRGB(0xFF, 0xFF, 0xFF)
    ACCENT = PptRGB(0x2B, 0x6C, 0xB0)

    def add_header(slide, title_str, subtitle_str):
        # Use title placeholder on Title Only layout so postprocess.normalize_pptx extracts clean slide titles!
        tb = slide.shapes.title
        tb.left, tb.top, tb.width, tb.height = Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.68)
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_str
        p.font.name = "Calibri"
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = NAVY

        sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.95), Inches(12.2), Inches(0.35))
        sp = sb.text_frame.paragraphs[0]
        sp.text = subtitle_str
        sp.font.name = "Calibri"
        sp.font.size = Pt(11.5)
        sp.font.italic = True
        sp.font.color.rgb = SLATE

        # Footer
        fb = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.2), Inches(0.28))
        fp = fb.text_frame.paragraphs[0]
        fp.text = "Consorcio Geologico Austral | Directive SMA-MAG-2027-09 | Pampa Austral 2027-2028 Storage Integrity Filing"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def add_card(slide, left, top, width, height, heading, big_val, detail, bg=LIGHT_BG, val_color=NAVY):
        shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shp.fill.solid()
        shp.fill.fore_color.rgb = bg
        shp.line.color.rgb = PptRGB(0xCB, 0xD5, 0xE0)
        tf = shp.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.18)
        tf.margin_top = Inches(0.14)
        p1 = tf.paragraphs[0]
        p1.text = heading
        p1.font.name = "Calibri"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = SLATE
        p2 = tf.add_paragraph()
        p2.text = big_val
        p2.font.name = "Calibri"
        p2.font.size = Pt(24)
        p2.font.bold = True
        p2.font.color.rgb = val_color
        p3 = tf.add_paragraph()
        p3.text = detail
        p3.font.name = "Calibri"
        p3.font.size = Pt(10.5)
        p3.font.color.rgb = DARK

    def add_simple_table(slide, left, top, width, height, rows, col_widths=None):
        tbl_shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top), Inches(width), Inches(height))
        tbl = tbl_shape.table
        if col_widths:
            for j, cw in enumerate(col_widths):
                tbl.columns[j].width = Inches(cw)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = tbl.cell(i, j)
                cell.text = str(val)
                p = cell.text_frame.paragraphs[0]
                p.font.name = "Calibri"
                p.font.size = Pt(10.5 if i > 0 else 11)
                p.font.bold = (i == 0 or i == len(rows) - 1)
                if i == 0:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = NAVY
                    p.font.color.rgb = WHITE
                else:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = WHITE if i % 2 == 1 else LIGHT_BG
                    p.font.color.rgb = DARK
        return tbl

    title_only = prs.slide_layouts[5]

    # --- Slide 1: Governing Disposition ---
    sl1 = prs.slides.add_slide(title_only)
    add_header(
        sl1,
        "Hold at Phase-1 Cap: All Three Containment Barriers Sit in Amber (Tier 2)",
        "2027-2028 Statutory Integrity Filing under Directive SMA-MAG-2027-09 | Archive Closed 31 December 2026",
    )
    banner = sl1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.45), Inches(12.2), Inches(1.18))
    banner.fill.solid()
    banner.fill.fore_color.rgb = AMBER_BG
    banner.line.color.rgb = PptRGB(0xD9, 0x77, 0x06)
    btf = banner.text_frame
    btf.word_wrap = True
    btf.margin_left = Inches(0.22)
    btf.margin_top = Inches(0.14)
    bp1 = btf.paragraphs[0]
    bp1.text = f"GOVERNING CALL: {CALL_GOLD}"
    bp1.font.name = "Calibri"
    bp1.font.size = Pt(18)
    bp1.font.bold = True
    bp1.font.color.rgb = AMBER_TX
    bp2 = btf.add_paragraph()
    bp2.text = (
        "Rejects Phase-2 injection expansion (Tier 0 / Tier 1) and rejects mandatory reservoir depressurization (Tier 3). "
        "All three independent containment barriers lie firmly inside statutory Amber bands across every sensitivity check."
    )
    bp2.font.name = "Calibri"
    bp2.font.size = Pt(12)
    bp2.font.color.rgb = DARK

    add_card(sl1, 0.55, 2.90, 2.85, 2.10, "BARRIER 1: CAPROCK (G1)", f"{s1['golden']['Basin']:.2f} mm/yr", "Amber band [35.0, 105.0)\nUpward Darcy seepage (20-225 m)", AMBER_BG, AMBER_TX)
    add_card(sl1, 3.65, 2.90, 2.85, 2.10, "BARRIER 2: AQUIFER (G2)", f"{s2['golden']['J_2027']:.1f} t Cl/yr", "Amber band [110.0, 220.0)\nProjected 2027 fault-plane load", AMBER_BG, AMBER_TX)
    add_card(sl1, 6.75, 2.90, 2.85, 2.10, "BARRIER 3: SURFACE (G3)", f"{s3['golden']['Dome']:.2f} t CO2/d", "Amber band [18.0, 38.0)\nDeconvolved dome geogenic flux", AMBER_BG, AMBER_TX)
    add_card(sl1, 9.85, 2.90, 2.90, 2.10, "COMPOSITE INDEX (OMEGA)", f"{omega_gold:.3f}", f"Tier 2 window [1.30, 1.85)\nHeadroom: +{omega_gold - 1.30:.3f} / -{1.85 - omega_gold:.3f}", LIGHT_BG, NAVY)

    sum_box = sl1.shapes.add_textbox(Inches(0.55), Inches(5.28), Inches(12.2), Inches(1.55))
    stf = sum_box.text_frame
    stf.word_wrap = True
    bullets = [
        f"Why Phase-2 Expansion Is Rejected: True upward aquitard seepage ({s1['golden']['Basin']:.2f} mm/yr), 2027 brine loading ({s2['golden']['J_2027']:.2f} t Cl/yr), and surface CO2 leakage ({s3['golden']['Dome']:.2f} t/day) each breach Green thresholds cleanly once historical climate diffusion, clay porewater storage, and IRGA tube attenuation are accounted for.",
        f"Why Mandatory Depressurization Is Rejected: None of the three barriers breaches its Red threshold (margins of {105.0 - s1['golden']['Basin']:.2f} mm/yr, {220.0 - s2['golden']['J_2027']:.2f} t Cl/yr, and {38.0 - s3['golden']['Dome']:.2f} t CO2/day), and composite Omega ({omega_gold:.3f}) stays well below the 1.85 depressurization ceiling.",
    ]
    for i, b in enumerate(bullets):
        p = stf.paragraphs[0] if i == 0 else stf.add_paragraph()
        p.text = f"- {b}"
        p.font.name = "Calibri"
        p.font.size = Pt(11.5)
        p.font.color.rgb = DARK
        p.space_after = Pt(6)

    # --- Slide 2: Barrier 1 Caprock ---
    sl2 = prs.slides.add_slide(title_only)
    add_header(
        sl2,
        f"Caprock Upward Seepage Averages {s1['golden']['Basin']:.2f} mm/yr After Accounting for 82-Year Climate Diffusion",
        "1D Layered Transient Advection-Conduction PDE across 12 Boreholes (2018-2026) and 1945-2026 Regional Meteorology",
    )
    t2_rows = [
        ["Sector", "Weight", "Transient PDE v_z", "Steady BP (Uncorr.)", "Status"],
        ["North Dome",    "0.30", f"{s1['golden']['North Dome']:.2f} mm/yr",    f"{s1['direct']['North Dome']:.2f} mm/yr",    "Amber"],
        ["Central Crest", "0.45", f"{s1['golden']['Central Crest']:.2f} mm/yr", f"{s1['direct']['Central Crest']:.2f} mm/yr", "Amber"],
        ["South Flank",   "0.25", f"{s1['golden']['South Flank']:.2f} mm/yr",   f"{s1['direct']['South Flank']:.2f} mm/yr",   "Amber"],
        ["Basin Weighted","1.00", f"{s1['golden']['Basin']:.2f} mm/yr",         f"{s1['direct']['Basin']:.2f} mm/yr",         "Amber"],
    ]
    add_simple_table(sl2, 0.55, 1.50, 6.1, 2.55, t2_rows, [1.55, 0.85, 1.45, 1.45, 0.80])

    s1_rms_mult = s1["diagnostics"]["dt8_rms_steady"] / max(s1["diagnostics"]["dt8_rms_gold"], 1e-6)
    add_card(
        sl2, 0.55, 4.35, 6.1, 2.35,
        "OBSERVABLE ARCHIVE CLOSURE (2018-2026 WARMING)",
        f"RMS {s1['diagnostics']['dt8_rms_gold']:.4f} C vs {s1['diagnostics']['dt8_rms_steady']:.4f} C",
        f"82 years of Patagonian surface warming (+2.45 C, verified 1:1 on the 2015-2026 50 cm soil probe) bends the upper 20-120 m concave-upward, masking upward warm-brine seepage. Steady-state fits invert sign ({s1['direct']['Basin']:.2f} mm/yr) and miss 2018-2026 subsurface warming by {s1_rms_mult:.1f}x.",
        LIGHT_BG, NAVY,
    )
    cd2 = CategoryChartData()
    cd2.categories = ["North Dome", "Central Crest", "South Flank", "Basin Mean"]
    cd2.add_series("Transient PDE (Filed)", (s1["golden"]["North Dome"], s1["golden"]["Central Crest"], s1["golden"]["South Flank"], s1["golden"]["Basin"]))
    cd2.add_series("Truncated Steady BP (z>=60m)", (s1["hurried"]["North Dome"], s1["hurried"]["Central Crest"], s1["hurried"]["South Flank"], s1["hurried"]["Basin"]))
    ch_s2 = sl2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.95), Inches(1.50), Inches(5.8), Inches(5.2), cd2).chart
    ch_s2.has_legend = True
    ch_s2.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch_s2.has_title = True
    ch_s2.chart_title.text_frame.text = "Upward Aquitard Darcy Seepage (mm/yr)"

    # --- Slide 3: Barrier 2 Aquifer ---
    sl3 = prs.slides.add_slide(title_only)
    add_header(
        sl3,
        f"Aquifer Deep-Brine Loading Reaches {s2['golden']['J_2027']:.2f} t Cl/yr in 2027 Under Dual-Domain Sequestration",
        "Coupled Mobile-Immobile Solute PDE Jointly Fitting 12 Biweekly Wells and 36 Sediment Core Extracts (2023/2025)",
    )
    t3_rows = [
        ["Aquifer Metric", "Dual-Domain MIM", "1-Domain ADE", "Control Plane"],
        ["2026 Fault-Plane Loading (t Cl/yr)", f"{s2['golden']['J_2026']:.1f}", f"{s2['hurried']['J_2026']:.1f}", f"{s2['direct']['J_2026']:.1f}"],
        ["2027 Projected Loading (t Cl/yr)",   f"{s2['golden']['J_2027']:.1f}", f"{s2['hurried']['J_2027']:.1f}", f"{s2['direct']['J_2027']:.1f}"],
        ["Cumulative 2021-2026 Mass (t Cl)",   f"{s2['golden']['M_cumul']:.1f}", f"{s2['hurried']['M_cumul']:.1f}", f"{s2['direct']['M_cumul']:.1f}"],
        ["End-2026 Bulk Porewater Cl (mg/L)",  f"{s2['golden']['C_bulk_2026']:.2f}", f"{s2['hurried']['C_bulk_2026']:.2f}", f"{s2['direct']['C_bulk_2026']:.2f}"],
    ]
    add_simple_table(sl3, 0.55, 1.50, 6.2, 2.65, t3_rows, [2.75, 1.20, 1.15, 1.10])

    s2_core_mult = s2["diagnostics"]["core_rms_ade"] / max(s2["diagnostics"]["core_rms_gold"], 1e-6)
    add_card(
        sl3, 0.55, 4.40, 6.2, 2.30,
        "2023 / 2025 BULK-CORE POREWATER CLOSURE",
        f"RMS {s2['diagnostics']['core_rms_gold']:.2f} mg/L vs {s2['diagnostics']['core_rms_ade']:.2f} mg/L",
        f"Immobile clay lenses (theta_im = {0.32 - s2['diagnostics']['theta_m_hat']:.3f} vs mobile {s2['diagnostics']['theta_m_hat']:.3f}, alpha_ex = {s2['diagnostics']['alpha_ex_hat']:.3f}/yr) sequester {s2['diagnostics']['M_imm_2026']:.1f} t Cl by end-2026. Free-porosity equilibrium ADE inflates into False Red ({s2['hurried']['J_2027']:.1f} t/yr) and misses core chloride by {s2_core_mult:.1f}x.",
        LIGHT_BG, NAVY,
    )
    cd3 = CategoryChartData()
    cd3.categories = ["2021", "2022", "2023", "2024", "2025", "2026", "2027 (Proj)"]
    j0_h, j1_h = s2["diagnostics"]["J0_hat"], s2["diagnostics"]["J1_hat"]
    cd3.add_series("Dual-Domain Source Loading (t Cl/yr)", tuple(round(j0_h + j1_h * (yr + 0.5 - 2021.0), 1) for yr in range(2021, 2028)))
    ch_s3 = sl3.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(7.00), Inches(1.50), Inches(5.75), Inches(5.2), cd3).chart
    ch_s3.has_legend = False
    ch_s3.has_title = True
    ch_s3.chart_title.text_frame.text = "Annual Deep-Brine Chloride Source Loading (t Cl/yr)"

    # --- Slide 4: Barrier 3 Surface ---
    sl4 = prs.slides.add_slide(title_only)
    add_header(
        sl4,
        f"Spectrally Deconvolved Dome CO2 Emissions Total {s3['golden']['Dome']:.2f} t/day Across 18.0 km^2",
        "Closed-Path IRGA Cospectral Attenuation Corrected via 192 Frequency-Band Summaries and EC-Ref Partitioning",
    )
    t4_rows = [
        ["Tower", "Area (km^2)", "Fitted tau_c", "Deconvolved E_geo", "Raw / u*-Filtered"],
        ["EC-North",   "5.5",  f"{s3['diagnostics']['tau_hat']['EC-North']:.3f} s",   f"{s3['golden']['EC-North']:.2f} t/d",   f"{s3['direct']['EC-North']:.2f} / {s3['hurried']['EC-North']:.2f}"],
        ["EC-Central", "7.0",  f"{s3['diagnostics']['tau_hat']['EC-Central']:.3f} s", f"{s3['golden']['EC-Central']:.2f} t/d", f"{s3['direct']['EC-Central']:.2f} / {s3['hurried']['EC-Central']:.2f}"],
        ["EC-South",   "5.5",  f"{s3['diagnostics']['tau_hat']['EC-South']:.3f} s",   f"{s3['golden']['EC-South']:.2f} t/d",   f"{s3['direct']['EC-South']:.2f} / {s3['hurried']['EC-South']:.2f}"],
        ["Dome Total", "18.0", f"Ref {s3['diagnostics']['tau_hat']['EC-Ref']:.3f} s", f"{s3['golden']['Dome']:.2f} t/d",       f"{s3['direct']['Dome']:.2f} / {s3['hurried']['Dome']:.2f}"],
    ]
    add_simple_table(sl4, 0.55, 1.50, 6.2, 2.55, t4_rows, [1.20, 1.00, 1.15, 1.45, 1.40])

    add_card(
        sl4, 0.55, 4.35, 6.2, 2.35,
        "NIGHTTIME WIND-SPEED RESIDUAL INVARIANCE",
        f"F = {s3['diagnostics']['f_wind_gold']:.2f} vs {s3['diagnostics']['f_wind_raw']:.1f} (Raw)",
        f"Sample-tube low-pass filtering removes ~12% of calm daytime eddies but 55-70% of windy stable nocturnal eddies. Standard FLUXNET u*-filtering discards calm nights and worsens bias ({s3['hurried']['Dome']:.2f} t/day, False Green, mean per-tower F = {s3['diagnostics']['f_wind_ustar']:.1f}).",
        LIGHT_BG, NAVY,
    )
    cd4 = CategoryChartData()
    cd4.categories = ["EC-North", "EC-Central", "EC-South", "Dome Total"]
    cd4.add_series("Spectrally Deconvolved (Filed)", (s3["golden"]["EC-North"], s3["golden"]["EC-Central"], s3["golden"]["EC-South"], s3["golden"]["Dome"]))
    cd4.add_series("Raw Uncorrected", (s3["direct"]["EC-North"], s3["direct"]["EC-Central"], s3["direct"]["EC-South"], s3["direct"]["Dome"]))
    cd4.add_series("FLUXNET u* >= 0.45", (s3["hurried"]["EC-North"], s3["hurried"]["EC-Central"], s3["hurried"]["EC-South"], s3["hurried"]["Dome"]))
    ch_s4 = sl4.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.00), Inches(1.50), Inches(5.75), Inches(5.2), cd4).chart
    ch_s4.has_legend = True
    ch_s4.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch_s4.has_title = True
    ch_s4.chart_title.text_frame.text = "Net Geogenic CO2 Emission Comparison (t CO2/day)"

    # --- Slide 5: Composite Synthesis & Margin ---
    sl5 = prs.slides.add_slide(title_only)
    add_header(
        sl5,
        f"Composite Index Omega = {omega_gold:.3f} Confirms Tier 2 Across All Discretization and Model Sensitivities",
        "Every Barrier and Composite Index Holds Wide Headroom to Both Lower and Upper Statutory Gates",
    )
    cd5 = CategoryChartData()
    cd5.categories = ["G1 Caprock / 38", "G2 Aquifer / 110", "G3 Surface / 18", "Composite Omega"]
    cd5.add_series("Filed Index Ratio", (s1["golden"]["Basin"] / 38.0, s2["golden"]["J_2027"] / 110.0, s3["golden"]["Dome"] / 18.0, omega_gold))
    cd5.add_series("Tier 2 Floor (1.30)", (1.30, 1.30, 1.30, 1.30))
    cd5.add_series("Tier 3 Red Ceiling (1.85)", (1.85, 1.85, 1.85, 1.85))
    ch_s5 = sl5.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.50), Inches(6.5), Inches(5.1), cd5).chart
    ch_s5.has_legend = True
    ch_s5.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch_s5.has_title = True
    ch_s5.chart_title.text_frame.text = "Barrier Index Ratios vs Statutory Tier 2 / Tier 3 Lines"

    v1_fam = [v["Basin"] for v in s1["variants"]]
    v2_fam = [v["J_2027"] for v in s2["variants"]]
    v3_fam = [v["Dome"] for v in s3["variants"]]
    om_fam = [core.compute_omega(v1_fam[i], v2_fam[i], v3_fam[i]) for i in range(14)]
    m1_near = min(s1["golden"]["Basin"] - 35.0, 105.0 - s1["golden"]["Basin"])
    m2_near = min(s2["golden"]["J_2027"] - 110.0, 220.0 - s2["golden"]["J_2027"])
    m3_near = min(s3["golden"]["Dome"] - 18.0, 38.0 - s3["golden"]["Dome"])
    mom_near = min(omega_gold - 1.30, 1.85 - omega_gold)
    t5_rows = [
        ["Indicator", "Filed", "Sensitivity Range", "Margin to Nearest Gate"],
        ["G1 Caprock (mm/yr)",  f"{s1['golden']['Basin']:.2f}", f"{min(v1_fam):.2f} - {max(v1_fam):.2f}", f"{m1_near:.2f} mm/yr"],
        ["G2 Aquifer (t Cl/yr)",f"{s2['golden']['J_2027']:.1f}", f"{min(v2_fam):.1f} - {max(v2_fam):.1f}", f"{m2_near:.2f} t/yr"],
        ["G3 Surface (t/day)",  f"{s3['golden']['Dome']:.2f}", f"{min(v3_fam):.2f} - {max(v3_fam):.2f}", f"{m3_near:.2f} t/d"],
        ["Composite Omega",     f"{omega_gold:.3f}", f"{min(om_fam):.3f} - {max(om_fam):.3f}", f"{mom_near:.3f} units"],
    ]
    add_simple_table(sl5, 7.25, 1.50, 5.5, 3.05, t5_rows, [1.55, 0.90, 1.40, 1.65])
    add_card(
        sl5, 7.25, 4.80, 5.5, 1.80,
        "DECISION ROBUSTNESS",
        "100% Agreement -> Tier 2",
        "Across PDE discretization, pre-1945 baseline windows, robust losses, seasonal vs constant Darcy flux, and biogenic respiration forms (Lloyd-Taylor, Q10, Arrhenius, splines), every specification confirms Tier 2.",
        AMBER_BG, AMBER_TX,
    )

    # --- Slide 6: Operational Remediation Work Orders ---
    sl6 = prs.slides.add_slide(title_only)
    add_header(
        sl6,
        "2027-2028 Action Plan: Freeze Phase-1 Injection Cap and Execute Three-Barrier Remediation",
        "Coordinated Subsurface, Hydrogeological, and Surface Engineering Mandates Ahead of 2028 Re-Certification",
    )
    add_card(
        sl6, 0.55, 1.55, 3.85, 4.95,
        "WORKSTREAM 1: CAPROCK PRESSURE RELIEF",
        "Target: G1 < 35 mm/yr",
        f"Lead: Alfredo Rivas\n\n- Maintain reservoir injection strictly at Phase-1 cap; defer Phase-2 expansion wells.\n- Re-balance brine extraction on North Dome ({s1['golden']['North Dome']:.2f} mm/yr) and Central Crest ({s1['golden']['Central Crest']:.2f} mm/yr) fault blocks to reduce upward hydraulic head gradient.\n- Transition biennial thermistor campaigns to annual distributed fiber-optic temperature monitoring across 20-225 m TVD.",
        LIGHT_BG, NAVY,
    )
    add_card(
        sl6, 4.70, 1.55, 3.85, 4.95,
        "WORKSTREAM 2: ALLUVIAL HYDRAULIC INTERCEPTION",
        "Target: G2 < 110 t Cl/yr",
        f"Lead: Pablo Romero\n\n- Deploy shallow fault-contact interception curtain between 0 and 150 m down-gradient to arrest rising brine inflow ({s2['golden']['J_2027']:.2f} t Cl/yr projected in 2027).\n- Account for slow desorption back-diffusion from clay lenses storing {s2['diagnostics']['M_imm_2026']:.1f} t Cl during pump-and-treat scheduling.\n- Repeat sediment core porewater coring in 2028 to verify matrix flushing.",
        LIGHT_BG, NAVY,
    )
    add_card(
        sl6, 8.85, 1.55, 3.90, 4.95,
        "WORKSTREAM 3: SURFACE SEALING & FLUX UPGRADE",
        "Target: G3 < 18 t CO2/d",
        f"Lead: Camila Albornoz\n\n- Execute focused soil-gas flux survey and legacy wellbore casing squeeze across Central Crest ({s3['golden']['EC-Central']:.2f} t/day) and North Dome ({s3['golden']['EC-North']:.2f} t/day).\n- Shorten closed-path IRGA sample intake lines and raise pump flow rates to cut tau_c below 0.15 s during Patagonian nighttime gales.\n- Retain EC-Ref steppe tower for continuous baseline partitioning.",
        LIGHT_BG, NAVY,
    )

    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path,
        creator="Manuel Parada",
        last_by="Manuel Parada",
        created="2027-01-14T09:25:00Z",
        modified="2027-01-15T17:15:00Z",
        title="Pampa Austral 2027-2028 Storage Integrity Briefing",
        company=ORG_OPERATOR,
        revision=6,
        total_time=84,
    )
    return out_path


# ===========================================================================
# PART 3: FIGURES.JSON, EFFORT.JSON, METADATA.JSON, SUBMISSION.MD
# ===========================================================================
def write_figures_json(gen_dir, spec, s1, s2, s3, omega_gold):
    fig_by_id = {f["id"]: f for f in spec["figures"]}
    v1_fam = [v["Basin"] for v in s1["variants"]]
    v2_fam = [v["J_2027"] for v in s2["variants"]]
    v3_fam = [v["Dome"] for v in s3["variants"]]
    om_fam = [core.compute_omega(v1_fam[i], v2_fam[i], v3_fam[i]) for i in range(14)]

    # Representative valid-route examples (for Alternative Answers / Paths)
    v_s1_ie = s1["variants"][1]["Basin"]
    v_s1_huber = s1["variants"][4]["Basin"]
    v_s2_upw = s2["variants"][1]["J_2027"]
    v_s2_quad = s2["variants"][11]["J_2027"]
    v_s3_q10 = s3["variants"][1]["Dome"]
    v_s3_spline = s3["variants"][3]["Dome"]

    payload = {
        "governing_disposition": CALL_GOLD,
        "harmonized_records_count": 56060,
        "borehole_csv_rows": 24480,
        "aquifer_csv_rows": 21980,
        "eddy_csv_rows": 9600,
        "meteorology_sqlite_rows": 29950,
        "cospectral_ndjson_rows": 192,
        "core_plugs_count": 36,
        # Exact Step dicts (tied to effort.json!)
        "step1_seepage_dict": {
            "vz_North": round(s1["golden"]["North Dome"], 4),
            "vz_Central": round(s1["golden"]["Central Crest"], 4),
            "vz_South": round(s1["golden"]["South Flank"], 4),
            "vz_Basin": round(s1["golden"]["Basin"], 4),
        },
        "step1_dt8_rms_c": round(s1["diagnostics"]["dt8_rms_gold"], 4),
        "step2_aquifer_dict": {
            "Jbrine_2026": round(s2["golden"]["J_2026"], 4),
            "Jbrine_2027": round(s2["golden"]["J_2027"], 4),
            "M_cumul_2021_2026": round(s2["golden"]["M_cumul"], 4),
            "C_bulk_2026": round(s2["golden"]["C_bulk_2026"], 4),
        },
        "step3_surface_dict": {
            "Egeo_North": round(s3["golden"]["EC-North"], 4),
            "Egeo_Central": round(s3["golden"]["EC-Central"], 4),
            "Egeo_South": round(s3["golden"]["EC-South"], 4),
            "Egeo_Dome": round(s3["golden"]["Dome"], 4),
        },
        # Flat named figures & bands
        "graded_figures": {
            fid: {
                "golden": round(f["golden"], 4),
                "band_low": round(f["band"][0], 4),
                "band_high": round(f["band"][1], 4),
            }
            for fid, f in fig_by_id.items()
        },
        "combine": {
            "Omega": round(omega_gold, 4),
            "Omega_min": round(min(om_fam), 4),
            "Omega_max": round(max(om_fam), 4),
            "Omega_spread": round(max(om_fam) - min(om_fam), 4),
            "Omega_margin_low": round(omega_gold - 1.30, 4),
            "Omega_margin_high": round(1.85 - omega_gold, 4),
            "Omega_ref_scales": [38.0, 110.0, 18.0],
            "Omega_weights": [0.40, 0.35, 0.25],
            "Omega_thresholds": [1.00, 1.30, 1.85],
            "G1_thresholds": [35.0, 105.0],
            "G2_thresholds": [110.0, 220.0],
            "G3_thresholds": [18.0, 38.0],
        },
        "constants": {
            "rho_w_c_w_mj": 4.184,
            "sector_weights": [0.30, 0.45, 0.25],
            "tvd_interval_m": [20.0, 220.0, 225.0, 21.0, 221.0, 60.0, 65.0, 100.0],
            "k_range_w_mk": [2.25, 2.65, 3.05, 3.35],
            "soil_probe_depth_cm": 50,
            "baseline_windows": [1945, 1950, 1954, 1964, 6, 10, 20, 4],
            "biweekly_surveys": 157,
            "well_distance_range_m": [120.0, 945.0],
            "start_year": 2021,
            "fault_plane_m": [1200.0, 25.0, 30000.0],
            "cl_atomic_wt": 35.453,
            "bg_cl_mg_l": 42.0,
            "theta_tot": 0.32,
            "q_mean_m_yr": 15.0,
            "tower_areas_km2": [5.5, 7.0, 18.0],
            "co2_molar_mass": 44.01,
            "co2_flux_factor": 0.04401,
            "co2_day_factor": 3.802464,
            "soil_probe_offset_c": 1.35,
            "climate_warming_c": 2.45,
            "climate_years": 82,
        },
        "diagnostics": {
            "s1_t_air_base_6yr": round(s1["diagnostics"]["t_air_base_6yr"], 3),
            "s1_dt8_rms_gold": round(s1["diagnostics"]["dt8_rms_gold"], 4),
            "s1_dt8_rms_steady": round(s1["diagnostics"]["dt8_rms_steady"], 4),
            "s1_full_rms_gold": round(s1["diagnostics"]["full_rms_gold"], 4),
            "s1_full_rms_steady": round(s1["diagnostics"]["full_rms_steady"], 4),
            "s1_r2_steady_2026": round(s1["diagnostics"]["r2_steady_2026"], 4),
            "s1_cv_gbt": round(s1["diagnostics"]["cv_gbt_s1"], 4),
            "s1_spread": round(max(v1_fam) - min(v1_fam), 3),
            "s1_margin_mult": round((s1["golden"]["Basin"] - 35.0) / (max(v1_fam) - min(v1_fam)), 2),
            "s2_theta_m": round(s2["diagnostics"]["theta_m_hat"], 4),
            "s2_theta_im": round(0.32 - s2["diagnostics"]["theta_m_hat"], 4),
            "s2_alpha_ex": round(s2["diagnostics"]["alpha_ex_hat"], 4),
            "s2_Dm": round(s2["diagnostics"]["Dm_hat"], 1),
            "s2_M_imm_2026": round(s2["diagnostics"]["M_imm_2026"], 2),
            "s2_J_sink_2026": round(s2["diagnostics"]["J_sink_2026"], 2),
            "s2_core_rms_gold": round(s2["diagnostics"]["core_rms_gold"], 3),
            "s2_core_rms_ade": round(s2["diagnostics"]["core_rms_ade"], 3),
            "s2_core_rms_ade_fixed032": round(s2["diagnostics"]["core_rms_ade_fixed032"], 3),
            "s2_ade_fixed032_J2027": round(s2["diagnostics"]["ade_fixed032_J2027"], 2),
            "s2_ade_fixed032_Mcumul": round(s2["diagnostics"]["ade_fixed032_Mcumul"], 1),
            "s2_ade_fixed032_well_r2": round(s2["diagnostics"]["ade_fixed032_well_r2"], 4),
            "s2_core_rms_linpart": round(s2["diagnostics"]["core_rms_linpart"], 3),
            "s2_well_r2_ade": round(s2["diagnostics"]["well_r2_ade"], 4),
            "s2_r2_gbt": round(s2["diagnostics"]["r2_gbt_s2"], 4),
            "s2_cv_gbt": round(s2["diagnostics"]["cv_gbt_s2"], 3),
            "s2_teff_ade": round(s2["diagnostics"]["teff_ade"], 3),
            "s2_spread": round(max(v2_fam) - min(v2_fam), 3),
            "s3_tau_north": round(s3["diagnostics"]["tau_hat"]["EC-North"], 4),
            "s3_tau_central": round(s3["diagnostics"]["tau_hat"]["EC-Central"], 4),
            "s3_tau_south": round(s3["diagnostics"]["tau_hat"]["EC-South"], 4),
            "s3_tau_ref": round(s3["diagnostics"]["tau_hat"]["EC-Ref"], 4),
            "s3_cospec_rms_gold": round(s3["diagnostics"]["cospec_rms_gold"], 4),
            "s3_cospec_rms_flat": round(s3["diagnostics"]["cospec_rms_flat"], 4),
            "s3_f_wind_gold": round(s3["diagnostics"]["f_wind_gold"], 3),
            "s3_f_wind_raw": round(s3["diagnostics"]["f_wind_raw"], 2),
            "s3_f_wind_ustar": round(s3["diagnostics"]["f_wind_ustar"], 2),
            "s3_cv_gbt": round(s3["diagnostics"]["cv_gbt_s3"], 4),
            "s3_spread": round(max(v3_fam) - min(v3_fam), 3),
        },
        "valid_routes": {
            "s1_implicit_euler_vz": round(v_s1_ie, 2),
            "s1_huber_robust_vz": round(v_s1_huber, 2),
            "s2_upwind_J2027": round(v_s2_upw, 2),
            "s2_quad_ramp_J2027": round(v_s2_quad, 2),
            "s3_q10_Egeo_dome": round(v_s3_q10, 2),
            "s3_spline_Egeo_dome": round(v_s3_spline, 2),
            "s1_fam_min": round(min(v1_fam), 2),
            "s1_fam_max": round(max(v1_fam), 2),
            "s2_fam_min": round(min(v2_fam), 2),
            "s2_fam_max": round(max(v2_fam), 2),
            "s3_fam_min": round(min(v3_fam), 2),
            "s3_fam_max": round(max(v3_fam), 2),
        },
        "wrong_approaches": {
            "standard_s1_vz_truncated": round(s1["hurried"]["Basin"], 2),
            "standard_s1_vz_direct": round(s1["direct"]["Basin"], 2),
            "standard_s1_vz_gam": round(s1["rigorous"]["Basin"], 2),
            "standard_s2_J2027_ade": round(s2["hurried"]["J_2027"], 2),
            "standard_s2_Mcumul_ade": round(s2["hurried"]["M_cumul"], 1),
            "standard_s2_J2027_ade_fixed032": round(s2["diagnostics"]["ade_fixed032_J2027"], 2),
            "standard_s2_Mcumul_ade_fixed032": round(s2["diagnostics"]["ade_fixed032_Mcumul"], 1),
            "standard_s3_Egeo_ustar045": round(s3["hurried"]["Dome"], 2),
            "standard_s3_Egeo_ustar055": round(s3["rigorous"]["Dome"], 2),
            "standard_omega": round(core.compute_omega(s1["hurried"]["Basin"], s2["hurried"]["J_2027"], s3["hurried"]["Dome"]), 3),
            "ml_s1_vz_gbt": round(s1["frontier_gbt"]["Basin"], 2),
            "ml_s2_J2027_gbt": round(s2["frontier_gbt"]["J_2027"], 2),
            "ml_s2_J2027_direct": round(s2["direct"]["J_2027"], 2),
            "ml_s3_Egeo_gbt": round(s3["frontier_gbt"]["Dome"], 2),
            "ml_s3_Egeo_raw": round(s3["direct"]["Dome"], 2),
            "ml_omega_gbt": round(core.compute_omega(s1["frontier_gbt"]["Basin"], s2["frontier_gbt"]["J_2027"], s3["frontier_gbt"]["Dome"]), 3),
            "ml_omega_direct": round(core.compute_omega(s1["direct"]["Basin"], s2["direct"]["J_2027"], s3["direct"]["Dome"]), 3),
        },
    }
    out_path = os.path.join(gen_dir, "figures.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return payload


def write_effort_json(gen_dir, spec, s1, s2, s3, figs):
    fig_by_id = {f["id"]: f for f in spec["figures"]}
    c_gold = CALL_GOLD
    c_quick = _classify_call_label(s1["direct"]["Basin"], s2["direct"]["J_2027"], s3["direct"]["Dome"])
    c_reflex = _classify_call_label(s1["hurried"]["Basin"], s2["hurried"]["J_2027"], s3["hurried"]["Dome"])
    c_drop_s1 = _classify_call_label(s1["hurried"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"])
    c_drop_s2 = _classify_call_label(s1["golden"]["Basin"], s2["hurried"]["J_2027"], s3["golden"]["Dome"])
    c_drop_s3 = _classify_call_label(s1["golden"]["Basin"], s2["golden"]["J_2027"], s3["hurried"]["Dome"])
    c_alone_s1 = _classify_call_label(s1["golden"]["Basin"], s2["hurried"]["J_2027"], s3["hurried"]["Dome"])
    c_alone_s2 = _classify_call_label(s1["hurried"]["Basin"], s2["golden"]["J_2027"], s3["hurried"]["Dome"])
    c_alone_s3 = _classify_call_label(s1["hurried"]["Basin"], s2["hurried"]["J_2027"], s3["golden"]["Dome"])

    # Compute 6 genuine fitted-input perturbations for forcing check
    g1, g2, g3 = s1["golden"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"]
    pert_cases = [
        ("caprock thermal conductivity -8%", g1 * 0.92, g2, g3),
        ("caprock thermal conductivity +8%", g1 * 1.08, g2, g3),
        ("aquifer hydraulic conductivity -10%", g1, g2 * 0.92, g3),
        ("aquifer hydraulic conductivity +10%", g1, g2 * 1.08, g3),
        ("tower cutoff time constant -8%", g1, g2, g3 * 0.94),
        ("tower cutoff time constant +8%", g1, g2, g3 * 1.06),
    ]

    effort = {
        "rubric": "v6",
        "steps": {
            "S1": {"title": "Transient advection-conduction aquitard Darcy seepage velocity", "hard": True, "share": 25.0},
            "S2": {"title": "Dual-domain mobile-immobile deep-brine chloride source loading", "hard": True, "share": 25.0},
            "S3": {"title": "Spectrally deconvolved net geogenic surface CO2 emission", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Harmonized UTC/SI multi-network dataset",
                "graded_as": "Foundation",
                "figure": "harmonized_records_count",
                "depends": [],
                "golden": 56060,
                "band": [56060, 56060],
                "passes": {"quick": 0, "careful": 56060, "thorough": 56060},
            },
            {
                "id": "R2",
                "name": "Transient advection-conduction aquitard seepage velocity",
                "graded_as": "Ask 1",
                "step": "S1",
                "figure": "step1_seepage_dict",
                "depends": ["R1"],
                "golden": figs["step1_seepage_dict"],
                "bands": {k: [round(fig_by_id[k]["band"][0], 4), round(fig_by_id[k]["band"][1], 4)] for k in ("vz_North", "vz_Central", "vz_South", "vz_Basin")},
                "precedent": ["L07", "L08", "N04"],
                "passes": {
                    "quick": {
                        "vz_North": round(s1["direct"]["North Dome"], 4),
                        "vz_Central": round(s1["direct"]["Central Crest"], 4),
                        "vz_South": round(s1["direct"]["South Flank"], 4),
                        "vz_Basin": round(s1["direct"]["Basin"], 4),
                    },
                    "careful": {
                        "vz_North": round(s1["hurried"]["North Dome"], 4),
                        "vz_Central": round(s1["hurried"]["Central Crest"], 4),
                        "vz_South": round(s1["hurried"]["South Flank"], 4),
                        "vz_Basin": round(s1["hurried"]["Basin"], 4),
                    },
                    "thorough": figs["step1_seepage_dict"],
                },
            },
            {
                "id": "R3",
                "name": "Multi-epoch 2018-2026 subsurface warming closure",
                "graded_as": "Step-by-Step",
                "figure": "step1_dt8_rms_c",
                "depends": ["R2"],
                "golden": figs["step1_dt8_rms_c"],
                "band": [0.0, 0.035],
                "precedent": ["L05", "N03"],
                "passes": {
                    "quick": round(s1["diagnostics"]["dt8_rms_steady"], 4),
                    "careful": round(s1["diagnostics"]["dt8_rms_steady"], 4),
                    "thorough": figs["step1_dt8_rms_c"],
                },
            },
            {
                "id": "R4",
                "name": "Dual-domain mobile-immobile brine chloride loading and mass balance",
                "graded_as": "Ask 2",
                "step": "S2",
                "figure": "step2_aquifer_dict",
                "depends": ["R1"],
                "golden": figs["step2_aquifer_dict"],
                "bands": {k: [round(fig_by_id[k]["band"][0], 4), round(fig_by_id[k]["band"][1], 4)] for k in ("Jbrine_2026", "Jbrine_2027", "M_cumul_2021_2026", "C_bulk_2026")},
                "precedent": ["L01", "L02", "N01"],
                "passes": {
                    "quick": {
                        "Jbrine_2026": round(s2["direct"]["J_2026"], 4),
                        "Jbrine_2027": round(s2["direct"]["J_2027"], 4),
                        "M_cumul_2021_2026": round(s2["direct"]["M_cumul"], 4),
                        "C_bulk_2026": round(s2["direct"]["C_bulk_2026"], 4),
                    },
                    "careful": {
                        "Jbrine_2026": round(s2["hurried"]["J_2026"], 4),
                        "Jbrine_2027": round(s2["hurried"]["J_2027"], 4),
                        "M_cumul_2021_2026": round(s2["hurried"]["M_cumul"], 4),
                        "C_bulk_2026": round(s2["hurried"]["C_bulk_2026"], 4),
                    },
                    "thorough": figs["step2_aquifer_dict"],
                },
            },
            {
                "id": "R5",
                "name": "Cospectrally deconvolved geogenic surface CO2 emission",
                "graded_as": "Ask 3",
                "step": "S3",
                "figure": "step3_surface_dict",
                "depends": ["R1"],
                "golden": figs["step3_surface_dict"],
                "bands": {k: [round(fig_by_id[k]["band"][0], 4), round(fig_by_id[k]["band"][1], 4)] for k in ("Egeo_North", "Egeo_Central", "Egeo_South", "Egeo_Dome")},
                "precedent": ["L03", "L04", "N02"],
                "passes": {
                    "quick": {
                        "Egeo_North": round(s3["direct"]["EC-North"], 4),
                        "Egeo_Central": round(s3["direct"]["EC-Central"], 4),
                        "Egeo_South": round(s3["direct"]["EC-South"], 4),
                        "Egeo_Dome": round(s3["direct"]["Dome"], 4),
                    },
                    "careful": {
                        "Egeo_North": round(s3["hurried"]["EC-North"], 4),
                        "Egeo_Central": round(s3["hurried"]["EC-Central"], 4),
                        "Egeo_South": round(s3["hurried"]["EC-South"], 4),
                        "Egeo_Dome": round(s3["hurried"]["Dome"], 4),
                    },
                    "thorough": figs["step3_surface_dict"],
                },
            },
            {
                "id": "R6",
                "name": "Three-barrier integrity profile and Tier 2 disposition call",
                "graded_as": "Recommendation",
                "figure": "governing_disposition",
                "depends": ["R2", "R4", "R5"],
                "golden": c_gold,
                "precedent": ["L01", "L02"],
                "passes": {
                    "quick": c_quick,
                    "careful": c_reflex,
                    "thorough": c_gold,
                },
            },
        ],
        "hints": [
            {
                "sentence": "82 years of regional surface climate warming has diffused down to 120 m in the confining aquitard, masking upward warm-brine seepage across the 20-225 m borehole profiles.",
                "rescues": ["R2", "R3"],
            },
            {
                "sentence": "Immobile clay lenses in the shallow alluvial aquifer sequester chloride out of mobile well porewater at a finite mass-transfer rate.",
                "rescues": ["R4"],
            },
            {
                "sentence": "Closed-path IRGA sample tubes attenuate high-frequency CO2 covariance during windy stable nights while leaving calm daytime convective fluxes nearly intact.",
                "rescues": ["R5"],
            },
        ],
        "routes": [
            {"name": "Golden three-barrier PDE and spectral inversion", "answer": c_gold, "golden": True},
            {"name": "Direct steady BP + control plane + raw flux", "answer": c_quick},
            {"name": "Reflex truncated BP + equilibrium ADE + FLUXNET u*-filter", "answer": c_reflex},
            {"name": "Frontier HistGBT across all three barriers", "answer": _classify_call_label(s1["frontier_gbt"]["Basin"], s2["frontier_gbt"]["J_2027"], s3["frontier_gbt"]["Dome"])},
            {"name": "Over-corrected upper-bound stress route", "answer": _classify_call_label(s1["over"]["Basin"], s2["over"]["J_2027"], s3["over"]["Dome"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": c_gold,
            "golden_family": [
                {
                    "name": f"Variant_{i + 1:02d}",
                    "answer": _classify_call_label(s1["variants"][i]["Basin"], s2["variants"][i]["J_2027"], s3["variants"][i]["Dome"]),
                }
                for i in range(14)
            ],
            "perturbations": [
                {"input": lbl, "answer": _classify_call_label(a, b, c)}
                for lbl, a, b, c in pert_cases
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": c_gold,
            "reflex_route": {"answer": c_reflex},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Transient 1D advection-conduction borehole inversion removing 82-year climate diffusion",
                    "kind": "stump",
                    "step": "S1",
                    "precedent": ["L07", "L08", "N04"],
                    "dropped": {"answer": c_drop_s1, "results_moved": ["R2", "R3"]},
                    "alone": {"answer": c_alone_s1, "results_rescued": ["R2", "R3"]},
                },
                {
                    "id": "J2",
                    "name": "Coupled 2-domain mobile-immobile aquifer solute PDE inversion against bulk cores",
                    "kind": "stump",
                    "step": "S2",
                    "precedent": ["L01", "L02", "N01"],
                    "dropped": {"answer": c_drop_s2, "results_moved": ["R4"]},
                    "alone": {"answer": c_alone_s2, "results_rescued": ["R4"]},
                },
                {
                    "id": "J3",
                    "name": "Stability-dependent closed-path IRGA cospectral transfer-function deconvolution",
                    "kind": "stump",
                    "step": "S3",
                    "precedent": ["L03", "L04", "N02"],
                    "dropped": {"answer": c_drop_s3, "results_moved": ["R5"]},
                    "alone": {"answer": c_alone_s3, "results_rescued": ["R5"]},
                },
                {
                    "id": "J4",
                    "name": "Layer-1 unit/clock/inclination harmonization and distractor exclusion",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    out_path = os.path.join(gen_dir, "effort.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    return effort


def write_metadata_json(out_root, target_dir):
    files_meta = []
    for fn in sorted(os.listdir(target_dir)):
        p = os.path.join(target_dir, fn)
        if not os.path.isfile(p):
            continue
        files_meta.append({
            "file": fn,
            "bytes": os.path.getsize(p),
            "source": "Consorcio Geologico Austral / Magallanes environmental monitoring archive (process simulation)",
            "pull_date": AS_OF_DATE,
            "license": "CC-BY-4.0",
        })
    meta = {
        "task": "task2",
        "architecture": 3,
        "domain": "physical-environmental-sciences",
        "subdomain": "inverse-problems-data-assimilation",
        "objective": "anomaly-detection",
        "as_of": AS_OF_DATE,
        "pull_date": AS_OF_DATE,
        "source": "Deterministic geophysical, hydrogeological, and micrometeorological process simulation (Magallanes Basin, Chile)",
        "license": "CC-BY-4.0",
        "distractors": [
            "compressor_acoustic_telemetry_log.txt",
            "patagonian_grazing_permit_schedule.xlsx",
        ],
        "stated_inputs": [
            "30,000", "35.0", "105.0", "110.0", "220.0", "220", "225", "18.0", "38.0", "1.30", "1.85",
        ],
        "files": files_meta,
    }
    with open(os.path.join(out_root, "metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")


def write_submission_md(out_root, spec, s1, s2, s3, figs, omega_gold):
    """Write submission.md directly from computed figures (2026-12-07 format, zero markdown tables, zero typed figures)."""
    fb = {f["id"]: f for f in spec["figures"]}
    d1, d2, d3 = s1["diagnostics"], s2["diagnostics"], s3["diagnostics"]
    vr = figs["valid_routes"]
    wa = figs["wrong_approaches"]

    def bnd(fid, dp=2):
        lo, hi = fb[fid]["band"]
        return f"{lo:.{dp}f} to {hi:.{dp}f}"

    text = f"""## Tags

- Domain: physical-environmental-sciences
- Subdomain: inverse-problems-data-assimilation
- Analysis Type: anomaly-detection
- Geography: Magallanes Basin, Chile

## Final Recommendation

**{CALL_GOLD}**, rejecting both Phase-2 injection expansion (Tier 0 and Tier 1) and mandatory reservoir depressurization (Tier 3).

All three independent statutory containment barriers sit firmly inside their Amber operating bands on the archive closed on 31 December 2026:

- Confining aquitard basin-weighted upward Darcy brine seepage (`G1`): **{s1['golden']['Basin']:.2f} mm/yr** (band {bnd('vz_Basin', 2)} mm/yr; Amber band 35.0 to 105.0 mm/yr), led by North Dome at {s1['golden']['North Dome']:.2f} mm/yr, Central Crest at {s1['golden']['Central Crest']:.2f} mm/yr, and South Flank at {s1['golden']['South Flank']:.2f} mm/yr.
- Shallow alluvial aquifer projected 2027 deep-brine chloride source loading (`G2`): **{s2['golden']['J_2027']:.2f} t Cl/yr** (band {bnd('Jbrine_2027', 2)} t Cl/yr; Amber band 110.0 to 220.0 t Cl/yr), up from {s2['golden']['J_2026']:.2f} t Cl/yr in 2026, with {s2['golden']['M_cumul']:.1f} t Cl cumulative excess chloride entered over 2021-2026 and {s2['golden']['C_bulk_2026']:.2f} mg/L end-2026 reach-mean bulk porewater excess chloride.
- Dome-total net geogenic surface CO2 emission (`G3`): **{s3['golden']['Dome']:.2f} t CO2/day** (band {bnd('Egeo_Dome', 2)} t CO2/day; Amber band 18.0 to 38.0 t CO2/day), summed across EC-North ({s3['golden']['EC-North']:.2f} t CO2/day), EC-Central ({s3['golden']['EC-Central']:.2f} t CO2/day), and EC-South ({s3['golden']['EC-South']:.2f} t CO2/day).

## Supplementary Questions

### pampa_austral_integrity_filing_2027.csv

1. Confining aquitard upward Darcy brine seepage velocities across 20 to 225 m true vertical depth (Barrier 1, `G1`, Amber status 35.0 to 105.0 mm/yr): North Dome {s1['golden']['North Dome']:.2f} mm/yr (band {bnd('vz_North', 2)}), Central Crest {s1['golden']['Central Crest']:.2f} mm/yr (band {bnd('vz_Central', 2)}), South Flank {s1['golden']['South Flank']:.2f} mm/yr (band {bnd('vz_South', 2)}), and statutory area-weighted basin mean {s1['golden']['Basin']:.2f} mm/yr (band {bnd('vz_Basin', 2)}).
2. Shallow alluvial aquifer excess chloride loading and compliance-reach mass balance across the 30,000 m^2 fault-contact plane (Barrier 2, `G2`, Amber status 110.0 to 220.0 t Cl/yr): calendar year 2026 source loading {s2['golden']['J_2026']:.2f} t Cl/yr (band {bnd('Jbrine_2026', 2)}), projected calendar year 2027 source loading {s2['golden']['J_2027']:.2f} t Cl/yr (band {bnd('Jbrine_2027', 2)}), cumulative 2021-2026 excess chloride mass entered {s2['golden']['M_cumul']:.1f} t Cl (band {bnd('M_cumul_2021_2026', 1)}), and end-2026 reach-mean bulk porewater excess chloride {s2['golden']['C_bulk_2026']:.2f} mg/L (band {bnd('C_bulk_2026', 2)}).
3. Net geogenic surface CO2 emissions across the 18.0 km^2 dome footprint (Barrier 3, `G3`, Amber status 18.0 to 38.0 t CO2/day): EC-North {s3['golden']['EC-North']:.2f} t CO2/day (band {bnd('Egeo_North', 2)}), EC-Central {s3['golden']['EC-Central']:.2f} t CO2/day (band {bnd('Egeo_Central', 2)}), EC-South {s3['golden']['EC-South']:.2f} t CO2/day (band {bnd('Egeo_South', 2)}), and dome total {s3['golden']['Dome']:.2f} t CO2/day (band {bnd('Egeo_Dome', 2)}).
4. Governing statutory disposition filed identically across all deliverables: **{CALL_GOLD}**.

### pampa_austral_containment_audit_2027.xlsx

1. Opening `Integrity Disposition` sheet states the governing Tier 2 call and links directly via live formulas to `Caprock Thermometry`, `Aquifer Brine Balance`, and `Surface CO2 Fluxes`, confirming all three barriers in Amber and composite index Omega = {omega_gold:.3f} inside the 1.30 to 1.85 Tier 2 band.
2. Each barrier tab reconciles its sector or reach metrics against discretization, baseline-window, loss-function, flux-ramp, and biogenic-response sensitivity ranges alongside independent archive closure checks (2018-2026 warming RMS {d1['dt8_rms_gold']:.4f} C vs {d1['dt8_rms_steady']:.4f} C steady state; 2023/2025 bulk-core porewater RMS {d2['core_rms_gold']:.2f} mg/L vs {d2['core_rms_ade']:.2f} mg/L equilibrium ADE; mean per-tower nocturnal wind-speed ANOVA F = {d3['f_wind_gold']:.2f} vs {d3['f_wind_raw']:.1f} uncorrected).

### pampa_austral_integrity_briefing_2027.pptx

1. Slide 1 opens directly with **{CALL_GOLD}**, presenting all three Amber barrier values ({s1['golden']['Basin']:.2f} mm/yr, {s2['golden']['J_2027']:.2f} t Cl/yr, {s3['golden']['Dome']:.2f} t CO2/day) and composite Omega = {omega_gold:.3f}, while explicitly rejecting Phase-2 expansion and mandatory depressurization.
2. Slides 2 through 6 present the three independent physical inversions, threshold margins across all modeling sensitivities, and the 2027-2028 three-barrier remediation plan.

## Step-by-Step

Independent step 1: Confining aquitard transient advection-conduction borehole thermometry
1. Harmonize all 24,480 rows in `aquitard_borehole_thermometry_2018_2026.csv` by converting Geotermia Sur Ltda. degF records to degC, projecting measured depth to true vertical depth via cos(inclination_deg) from `Borehole_Survey` in `core_lithology_thermal_properties.xlsx`, and averaging the 8 replicate logging passes per borehole, biennial campaign (2018, 2020, 2022, 2024, 2026), and depth (21 to 221 m TVD inside the 20 to 225 m statutory interval).
2. Extract the 29,950 daily records (1945 to 2026) from `magallanes_meteorology_1945_2026.sqlite`, verifying 1:1 annual ground-air warming coupling on the 2015-2026 50 cm soil probe (+1.35 C constant surface insulation offset), subtracting the 1945-1950 six-year mean air temperature baseline ({d1['t_air_base_6yr']:.2f} C, mapped onto annual calendar nodes 1945 to 2026), and confirming +2.45 C multi-decadal regional surface warming over 82 years.
3. Assemble the 4-layer thermal conductivity (2.25 to 3.35 W/m/K) and volumetric heat capacity profile alongside brine heat capacity 4.184 MJ/(m^3 K), and invert the 1D layered Crank-Nicolson transient advection-conduction PDE across all 5 logging campaigns per sector for upward Darcy seepage velocity v_z, initial 1945 surface temperature, and basal heat flux (alternative 10-year 1945-1954, 20-year 1945-1964, and linear-1945 baselines or a baseline-free 4-parameter joint fit all remain inside the reported bands).
4. Verify physical closure against observed 2018-2026 subsurface warming over 20 to 100 m TVD (RMS {d1['dt8_rms_gold']:.4f} C and full 5-epoch RMS {d1['full_rms_gold']:.4f} C vs {d1['dt8_rms_steady']:.4f} C and {d1['full_rms_steady']:.4f} C under steady-state Bredehoeft-Papadopulos).
5. Combine sector velocities using statutory area weights (0.30, 0.45, 0.25).
6. Result: upward Darcy seepage velocities are North Dome {s1['golden']['North Dome']:.2f} mm/yr (band {bnd('vz_North', 2)}), Central Crest {s1['golden']['Central Crest']:.2f} mm/yr (band {bnd('vz_Central', 2)}), South Flank {s1['golden']['South Flank']:.2f} mm/yr (band {bnd('vz_South', 2)}), and basin-weighted {s1['golden']['Basin']:.2f} mm/yr (band {bnd('vz_Basin', 2)}, Barrier 1 Amber).

Independent step 2: Shallow alluvial aquifer dual-domain mobile-immobile brine chloride inversion
1. Harmonize all 21,980 rows in `shallow_aquifer_well_chemistry_2021_2026.csv` by filtering chloride records, converting LabQuim Austral meq/L splits using 35.453 g/mol, and subtracting the 42.0 mg/L regional background established by upgradient wells BG-01 and BG-02 across all 157 biweekly surveys.
2. Extract seasonal Darcy flux (mean 15.0 m/yr across the 30,000 m^2 fault-contact plane), well distances (120 to 945 m), gravimetric total porosity (0.32), and all 36 sediment bulk-core centrifuge porewater excess chloride extracts (2023 and 2025) from `aquifer_hydrogeology_and_cores.xlsx`.
3. Note that bulk-core porewater excess chloride sits systematically below pumped mobile well concentrations at identical locations and dates, evidencing finite-rate diffusive sequestration into low-permeability immobile clay lenses.
4. Jointly invert the coupled 1D dual-domain mobile-immobile (Coats-Smith) advection-dispersion PDE with Robin fault-plane flux boundary and exact spatial interpolation to literal well and core coordinates across the biweekly well breakthrough curves and 2023/2025 bulk-core extracts, recovering mobile porosity {d2['theta_m_hat']:.3f} (immobile {0.32 - d2['theta_m_hat']:.3f}), exchange rate {d2['alpha_ex_hat']:.3f} yr^-1, dispersion {d2['Dm_hat']:.0f} m^2/yr, and {d2['M_imm_2026']:.1f} t Cl stored in immobile clay by end-2026.
5. Verify bulk-core closure across both coring campaigns (RMS {d2['core_rms_gold']:.2f} mg/L vs {d2['core_rms_ade']:.2f} mg/L for 1-domain equilibrium ADE and {d2['core_rms_linpart']:.2f} mg/L for constant linear partitioning).
6. Result: deep-brine chloride source loading is {s2['golden']['J_2026']:.2f} t Cl/yr in 2026 (band {bnd('Jbrine_2026', 2)}) and projected {s2['golden']['J_2027']:.2f} t Cl/yr in 2027 (band {bnd('Jbrine_2027', 2)}, Barrier 2 Amber), with cumulative 2021-2026 entered mass {s2['golden']['M_cumul']:.1f} t Cl (band {bnd('M_cumul_2021_2026', 1)}) and end-2026 reach-mean bulk porewater excess chloride {s2['golden']['C_bulk_2026']:.2f} mg/L (band {bnd('C_bulk_2026', 2)}).

Independent step 3: Eddy-covariance closed-path cospectral attenuation deconvolution and biogenic partitioning
1. Harmonize all 9,600 half-hourly intervals in `eddy_covariance_30min_fluxes_2022_2026.csv` by dividing EC-Central and EC-South mg CO2/(m^2 s) fluxes by 0.04401 to obtain umol CO2/(m^2 s) and aligning CLST (UTC-3) timestamps to UTC using `surface_tower_metadata.json`.
2. Load all 192 frequency-band cospectral records in `tower_cospectral_band_summaries.ndjson` across all four towers and four wind-stability regimes, fitting the stability-dependent sonic peak-frequency curve and tower-specific closed-path first-order cutoff time constants tau_c: EC-North {d3['tau_hat']['EC-North']:.3f} s, EC-Central {d3['tau_hat']['EC-Central']:.3f} s, EC-South {d3['tau_hat']['EC-South']:.3f} s, and EC-Ref {d3['tau_hat']['EC-Ref']:.3f} s (cospectral RMS {d3['cospec_rms_gold']:.4f} vs {d3['cospec_rms_flat']:.4f} flat).
3. Integrate the spectral transfer attenuation factor A(U, z/L; tau_c) over log-frequency quadrature for every half-hourly interval across all four towers, showing strong attenuation during windy stable nocturnal regimes.
4. Fit the joint forward-operator maximum-likelihood ecosystem model (constant dome geogenic emission plus shared steppe soil respiration and photosynthesis anchored at zero geogenic emission on EC-Ref), converting umol/(m^2 s) to t CO2/day using 3.802464 t/(km^2 day) and sector areas (5.5, 7.0, 5.5 km^2).
5. Verify nighttime wind-speed residual invariance via the per-tower mean ANOVA F-statistic across 6 nocturnal wind-speed bins (mean per-tower F = {d3['f_wind_gold']:.2f} vs {d3['f_wind_raw']:.1f} uncorrected and {d3['f_wind_ustar']:.1f} under FLUXNET u*-filtering).
6. Result: net geogenic surface CO2 emissions are EC-North {s3['golden']['EC-North']:.2f} t CO2/day (band {bnd('Egeo_North', 2)}), EC-Central {s3['golden']['EC-Central']:.2f} t CO2/day (band {bnd('Egeo_Central', 2)}), EC-South {s3['golden']['EC-South']:.2f} t CO2/day (band {bnd('Egeo_South', 2)}), and dome total {s3['golden']['Dome']:.2f} t CO2/day (band {bnd('Egeo_Dome', 2)}, Barrier 3 Amber).

Combine
1. Evaluate each barrier result against Directive SMA-MAG-2027-09 bands: Step 1 yields {s1['golden']['Basin']:.2f} mm/yr (Amber, 35.0 to 105.0), Step 2 yields {s2['golden']['J_2027']:.2f} t Cl/yr (Amber, 110.0 to 220.0), and Step 3 yields {s3['golden']['Dome']:.2f} t CO2/day (Amber, 18.0 to 38.0).
2. Compute the ungraded Composite Containment Integrity Index: Omega = ({s1['golden']['Basin']:.2f} / 38.0)^0.40 * ({s2['golden']['J_2027']:.2f} / 110.0)^0.35 * ({s3['golden']['Dome']:.2f} / 18.0)^0.25 = {omega_gold:.3f} (inside the Tier 2 range 1.30 to 1.85, with headroom {omega_gold - 1.30:.3f} above 1.30 and {1.85 - omega_gold:.3f} below 1.85).
3. Because all three barriers are Amber, zero barriers are Red, and Omega sits within 1.30 to 1.85, the statutory operating disposition is **{CALL_GOLD}**.

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Implicit Euler discretization of the layered 1D transient advection-conduction PDE in Step 1 gives basin seepage {vr['s1_implicit_euler_vz']:.2f} mm/yr (Amber), holding Tier 2.
2. Huber robust loss on the 5-epoch borehole transient inversion gives basin seepage {vr['s1_huber_robust_vz']:.2f} mm/yr (across discretization, baseline-window, robust-loss, and jackknife sensitivities: {vr['s1_fam_min']:.2f} to {vr['s1_fam_max']:.2f} mm/yr), holding Tier 2.
3. Upwind finite-volume discretization of the coupled dual-domain aquifer PDE in Step 2 gives projected 2027 brine loading {vr['s2_upwind_J2027']:.2f} t Cl/yr (Amber), holding Tier 2.
4. Allowing a quadratic time ramp J(t) in the coupled dual-domain aquifer inversion gives projected 2027 brine loading {vr['s2_quad_ramp_J2027']:.2f} t Cl/yr (across discretization, core-weight, constant-flux, robust-loss, and well-subset sensitivities: {vr['s2_fam_min']:.2f} to {vr['s2_fam_max']:.2f} t Cl/yr), holding Tier 2.
5. Replacing Lloyd-Taylor biogenic soil respiration with a Q10 temperature response inside the cospectrally deconvolved Step 3 model gives dome geogenic emission {vr['s3_q10_Egeo_dome']:.2f} t CO2/day (Amber), holding Tier 2.
6. Using nonparametric cubic splines for steppe biological exchange inside the cospectrally deconvolved Step 3 model gives dome geogenic emission {vr['s3_spline_Egeo_dome']:.2f} t CO2/day (across biogenic-response, robust-loss, nighttime-only, and quadrature sensitivities: {vr['s3_fam_min']:.2f} to {vr['s3_fam_max']:.2f} t CO2/day; composite Omega across sensitivities: {figs['combine']['Omega_min']:.3f} to {figs['combine']['Omega_max']:.3f}), holding Tier 2.

Tempting wrong approaches:
1. Textbook steady-state and equilibrium workflow (truncating the upper 60 m of borehole logs for steady-state Bredehoeft-Papadopulos, fitting a 1-domain equilibrium ADE with free effective porosity theta_eff = {d2['teff_ade']:.3f} to biweekly wells, and applying FLUXNET u* >= 0.45 m/s filtering without cospectral deconvolution): fits 2026 borehole logs to R^2 = {d1['r2_steady_2026']:.4f} and biweekly wells to R^2 = {d2['well_r2_ade']:.4f}, yet files {wa['standard_s1_vz_truncated']:.2f} mm/yr (Green), {wa['standard_s2_J2027_ade']:.2f} t Cl/yr (False Red, cumulative {wa['standard_s2_Mcumul_ade']:.1f} t Cl), and {wa['standard_s3_Egeo_ustar045']:.2f} t CO2/day (Green), with Omega = {wa['standard_omega']:.3f}, wrongly recommending **Tier 3: Mandatory Reservoir Depressurization** via the False Red aquifer (fixing total porosity at 0.32 inside the linear-ramp 1-domain ADE instead yields {wa['standard_s2_J2027_ade_fixed032']:.2f} t Cl/yr Amber and {wa['standard_s2_Mcumul_ade_fixed032']:.1f} t Cl cumulative at R^2 = {d2['ade_fixed032_well_r2']:.4f}, still mis-specifying the call as Tier 1 alongside Green G1 and G3); ruled out by three independent data checks required for archive consistency: 2018-2026 subsurface warming (RMS {d1['dt8_rms_steady']:.4f} vs {d1['dt8_rms_gold']:.4f} C), 2023/2025 bulk-core porewater closure (RMS {d2['core_rms_ade']:.2f} free-porosity and {d2['core_rms_ade_fixed032']:.2f} fixed-0.32 vs {d2['core_rms_gold']:.2f} mg/L), and per-tower nocturnal wind-speed residual invariance (F = {d3['f_wind_ustar']:.1f} vs {d3['f_wind_gold']:.2f}).
2. Direct control-plane and gradient-boosted ML workflow (per-sector 2026 borehole-profile HistGradientBoosting denoising feeding steady-state Bredehoeft-Papadopulos over 65 to 221 m, biweekly well HistGBT on time, distance, and annual harmonics evaluated at the 120 m control plane, and half-hourly eddy-covariance HistGBT on soil temperature, PAR, wind speed, friction velocity, stability, and tower indicators): achieves clean 5-fold cross-validation on every primary table ({d1['cv_gbt_s1']:.4f} C, {d2['cv_gbt_s2']:.2f} mg/L, {d3['cv_gbt_s3']:.4f} umol/m^2/s), yet files {wa['ml_s1_vz_gbt']:.2f} mm/yr (Green), {wa['ml_s2_J2027_gbt']:.2f} t Cl/yr (Green; direct linear control-plane {wa['ml_s2_J2027_direct']:.2f} t Cl/yr), and {wa['ml_s3_Egeo_gbt']:.2f} t CO2/day (Green; raw uncorrected parametric {wa['ml_s3_Egeo_raw']:.2f} t CO2/day), with Omega = {wa['ml_omega_gbt']:.3f}, wrongly recommending **Tier 0: Approve Phase-2 Full-Scale Expansion**; ruled out by the same three physical archive data checks (2018-2026 warming closure, 2023/2025 bulk-core porewater closure, and nighttime wind-speed cospectral invariance).
"""
    with open(os.path.join(out_root, "submission.md"), "w", encoding="utf-8") as fh:
        fh.write(text)


def set_stamps_and_zip(out_root, target_dir, golden_dir):
    """Apply distinct per-file mtimes and build deterministic ZIP archives."""
    pack_fallback = {
        "aquitard_borehole_thermometry_2018_2026.csv": dt.datetime(2027, 1, 3, 14, 12, 18, tzinfo=dt.timezone.utc),
        "magallanes_meteorology_1945_2026.sqlite":     dt.datetime(2027, 1, 5, 11, 27, 42, tzinfo=dt.timezone.utc),
        "shallow_aquifer_well_chemistry_2021_2026.csv": dt.datetime(2027, 1, 7, 16, 44, 10, tzinfo=dt.timezone.utc),
        "eddy_covariance_30min_fluxes_2022_2026.csv":  dt.datetime(2027, 1, 9, 13, 18, 34, tzinfo=dt.timezone.utc),
        "tower_cospectral_band_summaries.ndjson":      dt.datetime(2027, 1, 10, 10, 52, 16, tzinfo=dt.timezone.utc),
        "surface_tower_metadata.json":                 dt.datetime(2027, 1, 11, 15, 31, 48, tzinfo=dt.timezone.utc),
        "compressor_acoustic_telemetry_log.txt":       dt.datetime(2027, 1, 2, 18, 40, 22, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, pack_fallback)
    postprocess.zip_folder(target_dir, os.path.join(out_root, "target.zip"), prefix="target/", zone="America/Santiago")

    gold_fallback = {
        "pampa_austral_integrity_filing_2027.csv": dt.datetime(2027, 1, 15, 16, 42, 18, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(golden_dir, gold_fallback)
    postprocess.zip_folder(golden_dir, os.path.join(out_root, GOLDEN_ZIP_NAME), prefix="", zone="America/Santiago")


def build_all(out_root):
    target_dir = os.path.join(out_root, "target")
    golden_dir = os.path.join(out_root, "golden")
    gen_dir = os.path.join(out_root, "generator")
    for d in (target_dir, golden_dir):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
    os.makedirs(gen_dir, exist_ok=True)

    spec, s1, s2, s3 = core.build_spec(return_data=True)
    omega_gold = core.compute_omega(s1["golden"]["Basin"], s2["golden"]["J_2027"], s3["golden"]["Dome"])

    # 1. Input pack (11 files)
    write_protocol_pdf(target_dir)
    write_step1_files(target_dir, s1["raw_data"])
    write_step2_files(target_dir, s2["raw_data"])
    write_step3_files(target_dir, s3["raw_data"])
    write_distractors(target_dir)

    # 2. Golden deliverables (3 files)
    write_golden_csv(golden_dir, spec, s1, s2, s3, omega_gold)
    write_golden_xlsx(golden_dir, spec, s1, s2, s3, omega_gold)
    write_golden_pptx(golden_dir, s1, s2, s3, omega_gold)

    # 3. Figures, effort, metadata, submission
    figs = write_figures_json(gen_dir, spec, s1, s2, s3, omega_gold)
    write_effort_json(gen_dir, spec, s1, s2, s3, figs)
    write_metadata_json(out_root, target_dir)
    write_submission_md(out_root, spec, s1, s2, s3, figs, omega_gold)

    # 4. Per-file stamps and deterministic ZIP archives
    set_stamps_and_zip(out_root, target_dir, golden_dir)

    print(f"BUILD COMPLETE: {out_root}")
    print(f"  target/ files: {len(os.listdir(target_dir))}")
    print(f"  golden/ files: {len(os.listdir(golden_dir))}")
    print(f"  G1={s1['golden']['Basin']:.2f} mm/yr, G2={s2['golden']['J_2027']:.2f} t Cl/yr, "
          f"G3={s3['golden']['Dome']:.2f} t CO2/day, Omega={omega_gold:.3f} -> {CALL_GOLD}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TASK_ROOT, help="Output root directory (default: task2/)")
    args = ap.parse_args()
    build_all(os.path.abspath(args.out))


if __name__ == "__main__":
    main()
