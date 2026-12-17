#!/usr/bin/env python3
"""task2/generator/build.py -- Architecture 4 end-to-end deterministic generator.

Builds the complete Swiss Alpine Hydropower Dam-Safety Anomaly Allocation bundle:
  - 11 usable input files under task2/target/ across 7 formats (PDF, CSV, SQLite, NDJSON, JSON, XLSX, TXT)
  - Full golden + 19-variant + hurried/direct/rigorous/HistGBT/run-route inversion read directly off target/
  - task2/generator/figures.json, task2/generator/effort.json, task2/metadata.json
  - 3 reconciled golden deliverables under task2/golden/ (CSV, XLSX, PPTX)
  - task2/submission.md (exact v6 paste order, emitted from figures.json)
  - Byte-identical task2/target.zip and task2/alpine_dam_priority_golden.zip with distinct per-file stamps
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
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt as PptxPt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle
from scipy.optimize import least_squares
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"
GEN_OUT_DIR = HERE

sys.path.insert(0, str(HERE))
import core  # noqa: E402
from writers import officepdf, postprocess  # noqa: E402

SEED = 202704
ORG = "Amt fuer Alpinen Talsperrenschutz"
BOARD = "Valais-Graubuenden Hydropower Safety Board"
DIRECTIVE_ID = "AATS-2027-04"
AS_OF = "2027-01-14"
DAMS = core.DAMS

# Station & dam institutional metadata (Switzerland: Valais & Graubuenden)
DAM_META = {
    "Turtmannalp": {
        "dam_code": "CH-VS-412", "canton": "Valais", "valley": "Turtmanntal",
        "crest_elev_m": 2184.5, "dam_height_m": 78.4, "crest_length_m": 485.0,
        "intake_station": "VAL-IN-01", "intake_unit": "FNU", "intake_tz": "CET_CEST",
        "fnu_slope": 1.384, "fnu_intercept": 2.40, "probe_serial": "OBS-412-CH",
        "tunnel_id": "TUN-VS-412", "lining": "Steel-lined pressure shaft",
        "scada_unit": "m_H2O", "ves_mode": "DIRECT_OHM_M", "fem_model": "GeoPulse-EM40", "fem_mode": "SECONDARY_PPM",
        "shell_lith": "Compacted gneiss rockfill", "core_lith": "Silty moraine transition core", "base_lith": "Weathered phyllite",
        "n_intake_rows": 5108, "n_campaigns": 15, "n_scada_tests": 8, "n_imp_tests": 6, "n_ves_trav": 27, "n_fem_snd": 30,
        "plant_mw": 84.0,
    },
    "Gomsgrat": {
        "dam_code": "CH-VS-429", "canton": "Valais", "valley": "Obergoms",
        "crest_elev_m": 2246.0, "dam_height_m": 82.1, "crest_length_m": 462.0,
        "intake_station": "VAL-IN-02", "intake_unit": "mg/L", "intake_tz": "UTC",
        "fnu_slope": 1.000, "fnu_intercept": 0.00, "probe_serial": "GRV-429-CH",
        "tunnel_id": "TUN-VS-429", "lining": "Steel-lined headrace conduit",
        "scada_unit": "bar_g", "ves_mode": "RAW_VI_QUADRIPOLE", "fem_model": "AlpinLoop-MF", "fem_mode": "TOTAL_RATIO",
        "shell_lith": "Angular granite rockfill", "core_lith": "Glacial till core zone", "base_lith": "Clayey schist",
        "n_intake_rows": 5119, "n_campaigns": 14, "n_scada_tests": 7, "n_imp_tests": 7, "n_ves_trav": 29, "n_fem_snd": 32,
        "plant_mw": 76.5,
    },
    "Aversjoch": {
        "dam_code": "CH-GR-508", "canton": "Graubuenden", "valley": "Aversertal",
        "crest_elev_m": 2092.0, "dam_height_m": 71.6, "crest_length_m": 518.0,
        "intake_station": "GR-IN-03", "intake_unit": "mg/L", "intake_tz": "UTC",
        "fnu_slope": 1.000, "fnu_intercept": 0.00, "probe_serial": "GRV-508-CH",
        "tunnel_id": "TUN-GR-508", "lining": "Shotcrete-lined bedrock gallery",
        "scada_unit": "m_H2O", "ves_mode": "DIRECT_OHM_M", "fem_model": "AlpinLoop-MF", "fem_mode": "TOTAL_RATIO",
        "shell_lith": "Dolomitic limestone fill", "core_lith": "Compacted silt-clay core", "base_lith": "Marlstone basement",
        "n_intake_rows": 5102, "n_campaigns": 13, "n_scada_tests": 9, "n_imp_tests": 5, "n_ves_trav": 25, "n_fem_snd": 28,
        "plant_mw": 92.0,
    },
    "Dischmawand": {
        "dam_code": "CH-GR-517", "canton": "Graubuenden", "valley": "Dischmatal",
        "crest_elev_m": 2138.0, "dam_height_m": 69.2, "crest_length_m": 448.0,
        "intake_station": "GR-IN-04", "intake_unit": "mg/L", "intake_tz": "UTC",
        "fnu_slope": 1.000, "fnu_intercept": 0.00, "probe_serial": "GRV-517-CH",
        "tunnel_id": "TUN-GR-517", "lining": "Unlined fractured gneiss tunnel",
        "scada_unit": "bar_g", "ves_mode": "RAW_VI_QUADRIPOLE", "fem_model": "GeoPulse-EM40", "fem_mode": "SECONDARY_PPM",
        "shell_lith": "Crushed paragneiss shell", "core_lith": "Clayey moraine embankment core", "base_lith": "Weathered mica schist",
        "n_intake_rows": 5124, "n_campaigns": 14, "n_scada_tests": 8, "n_imp_tests": 6, "n_ves_trav": 28, "n_fem_snd": 31,
        "plant_mw": 68.0,
    },
    "Binnental": {
        "dam_code": "CH-VS-437", "canton": "Valais", "valley": "Binntal",
        "crest_elev_m": 2161.5, "dam_height_m": 75.8, "crest_length_m": 496.0,
        "intake_station": "VAL-IN-05", "intake_unit": "FNU", "intake_tz": "CET_CEST",
        "fnu_slope": 1.246, "fnu_intercept": 1.85, "probe_serial": "OBS-437-CH",
        "tunnel_id": "TUN-VS-437", "lining": "Concrete-lined pressure tunnel",
        "scada_unit": "m_H2O", "ves_mode": "DIRECT_OHM_M", "fem_model": "AlpinLoop-MF", "fem_mode": "TOTAL_RATIO",
        "shell_lith": "Amphibolite-gneiss rockfill", "core_lith": "Compacted moraine embankment core", "base_lith": "Graphitic phyllite",
        "n_intake_rows": 5112, "n_campaigns": 15, "n_scada_tests": 7, "n_imp_tests": 6, "n_ves_trav": 26, "n_fem_snd": 29,
        "plant_mw": 81.5,
    },
}

BAR_TO_MH2O = 10.19716


def _is_cest(d_utc: dt.datetime) -> bool:
    """Swiss European Summer Time (last Sunday of March 01:00 UTC to last Sunday of October 01:00 UTC)."""
    y = d_utc.year
    mar31 = dt.datetime(y, 3, 31, 1, 0, tzinfo=dt.timezone.utc)
    start = mar31 - dt.timedelta(days=(mar31.weekday() + 1) % 7)
    oct31 = dt.datetime(y, 10, 31, 1, 0, tzinfo=dt.timezone.utc)
    end = oct31 - dt.timedelta(days=(oct31.weekday() + 1) % 7)
    return start <= d_utc < end


def _fmt_local_swiss(d_utc: dt.datetime) -> tuple[str, str]:
    if _is_cest(d_utc):
        return (d_utc + dt.timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"), "CEST"
    return (d_utc + dt.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"), "CET"


def _parse_to_utc(ts_str: str, tz_code: str) -> dt.datetime:
    base = dt.datetime.strptime(ts_str[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    if tz_code == "UTC":
        return base
    if tz_code == "CET":
        return base - dt.timedelta(hours=1)
    if tz_code == "CEST":
        return base - dt.timedelta(hours=2)
    raise ValueError(tz_code)


# =============================================================================
# 1. GENERATE ALL 11 INPUT PACK FILES IN task2/target/
# =============================================================================
def build_directive_pdf(out_path: Path):
    """2-page governing directive via officepdf.build. Pins every WHAT; 100% silent on HOW."""
    h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=13, leading=16, spaceAfter=4,
                        textColor=colors.HexColor("#102A43"))
    sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.5, leading=11, spaceAfter=8,
                         textColor=colors.HexColor("#486581"))
    h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10, leading=13, spaceBefore=8, spaceAfter=3,
                        textColor=colors.HexColor("#102A43"))
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=8.8, leading=12.0, spaceAfter=4,
                          textColor=colors.HexColor("#1F2933"))
    tbl_s = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102A43")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BCCCDC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ])

    story = [
        Paragraph(f"<b>{ORG} ({BOARD})</b>", h1),
        Paragraph(f"Directive {DIRECTIVE_ID}  |  Issued: 12 January 2027  |  Monitoring Archive Close: 31 December 2026 UTC  |  Author: Luca Weber, Chief Dam Safety Engineer", sub),
        Paragraph("<b>Subject: 2027 Summer-Melt Stabilization Crew Allocation and Statutory Anomaly Filing Standard</b>", body),

        Paragraph("<b>Section 1. Decision Scope, Allocation Cap, and Record Exclusions</b>", h2),
        Paragraph(
            "This directive governs the 2027 Alpine melt-season structural anomaly audit across five cantonal embankment "
            "hydropower facilities: Turtmannalp (CH-VS-412), Gomsgrat (CH-VS-429), Aversjoch (CH-GR-508), "
            "Dischmawand (CH-GR-517), and Binnental (CH-VS-437). Engineering capacity limits immediate full-season "
            "stabilization deployment to strictly two crews. Crews shall be dispatched in priority order to the two "
            "dams ranked #1 and #2 on the statutory Coupled Instability Index defined in Section 5; the remaining three "
            "facilities stay on standby monitoring. Wholesale electricity dispatch ledgers and winter road-clearance or "
            "avalanche-control logs are non-structural administrative records and are excluded from all diagnostic calculations.",
            body,
        ),

        Paragraph("<b>Section 2. 2027 Intake Suspended-Sediment Load (Q_s_2027, kt/yr)</b>", h2),
        Paragraph(
            "For each dam intake, Q_s_2027 is defined as the total annual suspended quartz-sediment mass (metric kilotonnes "
            "per year) passing the gauging cross-section integrated vertically from the statutory suspended-load lower "
            "boundary z_a = 0.02 H to the water surface H, evaluated across the 365-day 2027 planned annual "
            "hydrograph in the cantonal transect database. Standard physical constants are quartz grain density "
            "2650 kg/m^3, water density 1000 kg/m^3, gravitational acceleration g = 9.80665 m/s^2, and von Karman "
            "constant kappa = 0.41. Continuous optical-backscatter stations reporting in FNU must be converted to "
            "gravimetric concentration (mg/L) via C_mg_L = slope * FNU + intercept using station calibration certificates, "
            "local Swiss CET/CEST timestamps must be harmonized to UTC, and flagged flush-maintenance rows (MAINT_FLUSH) "
            "must be excluded prior to estimation.",
            body,
        ),

        Paragraph("<b>Section 3. 2027 Full-Supply Pressurized Headrace Leak Rate (Q_L_2027, L/s)</b>", h2),
        Paragraph(
            "For each dam headrace conduit, Q_L_2027 is defined as the localized pressurized tunnel leakage discharge "
            "(litres per second) projected to each facility's statutory 2027 peak full-supply operating head H_FSL "
            "using the standard Torricelli orifice head-scaling law Q_L(H) = K_L * sqrt(2 * g * H), where K_L is the "
            "effective orifice discharge area (m^2) recovered from hydraulic transient testing at commissioning heads "
            "H_test. Pressure logs recorded in bar gauge must be converted to meters of water column using "
            "1 bar = 10.19716 m H2O, and pre-trigger steady-state governor deadband intervals (PRE_TRIGGER_DEADBAND) "
            "must be trimmed prior to transient analysis.",
            body,
        ),

        PageBreak(),

        Paragraph("<b>Section 4. Embedded Embankment Core Electrical Resistivity (rho_2, Ohm.m)</b>", h2),
        Paragraph(
            "For each dam crest, rho_2 is defined as the true bulk electrical resistivity (Ohm.m) of the embedded "
            "internal embankment core and transition horizon (Layer 2 lying between the upper rockfill shell Layer 1 "
            "and the conductive clay/weathered basement Layer 3) across the 2021-2026 geophysical campaign archive. "
            "Where direct-current soundings log raw potential difference delta_V (mV), injected current I (mA), and "
            "Schlumberger geometric factor K_S (m), apparent resistivity is computed as rho_a = K_S * (delta_V / I). "
            "Where inductive soundings log secondary field ratio in ppm relative to free space, total mutual impedance "
            "ratio is recovered as Z/Z0 = 1 + secondary_ppm * 1e-6.",
            body,
        ),

        Paragraph("<b>Section 5. Coupled Instability Index, Consistency Criterion, and Filing Deliverables</b>", h2),
        Paragraph(
            "Each facility's dimensionless 2027 Coupled Instability Index Lambda_i combines the three physical "
            "diagnostics multiplicatively against statutory reference baselines (Q_s0 = 160.0 kt/yr, Q_L0 = 140.0 L/s, "
            "rho_20 = 1500.0 Ohm.m) with fixed statutory weights (0.35, 0.35, 0.30):",
            body,
        ),
        Paragraph(
            "<b>Lambda_i = (Q_s_2027_i / 160.0)^0.35  *  (Q_L_2027_i / 140.0)^0.35  *  (rho_2_i / 1500.0)^0.30</b>",
            ParagraphStyle("Eq", fontName="Helvetica-Bold", fontSize=9.5, leading=13, leftIndent=18, spaceBefore=3, spaceAfter=6,
                           textColor=colors.HexColor("#102A43")),
        ),
    ]

    t_data = [
        ["Diagnostic Term", "Physical Quantity", "Filing Unit", "Reference Scale", "Index Weight"],
        ["Intake Sediment Load", "Q_s_2027 (z_a = 0.02 H to H)", "kt/yr", "160.0 kt/yr", "0.35"],
        ["Headrace Leak Rate", "Q_L_2027 (at 2027 peak H_FSL)", "L/s", "140.0 L/s", "0.35"],
        ["Core Resistivity", "rho_2 (embedded Layer 2 core)", "Ohm.m", "1500.0 Ohm.m", "0.30"],
    ]
    tbl = Table(t_data, colWidths=[115, 140, 62, 78, 65])
    tbl.setStyle(tbl_s)
    story.append(KeepTogether([tbl, Spacer(1, 6)]))

    story.extend([
        Paragraph(
            "<b>Operational Consistency Standard:</b> Every submitted physical estimate must reconcile simultaneously "
            "across all relevant field monitoring archives for that subsystem without leaving systematic unmodeled "
            "cross-instrument residuals above instrument noise. Estimates that reproduce only a single aggregate "
            "surface record while contradicting companion multi-depth, high-rate, or multi-frequency field observations "
            "do not satisfy cantonal filing compliance.",
            body,
        ),
        Paragraph(
            "<b>Required Filing Package:</b> Submit (1) a machine-readable CSV crew-allocation schedule listing all five "
            "dams in priority rank order with crew assignment (DEPLOY or STANDBY), Q_s_2027, Q_L_2027, rho_2, Lambda_i, "
            "and the governing deployment recommendation; (2) a formatted engineering audit workbook backing up each "
            "physical diagnostic and the priority ranking; and (3) a concise briefing slide deck opening with the two "
            "selected dams and summarizing the supporting evidence.",
            body,
        ),
    ])

    created = dt.datetime(2027, 1, 12, 9, 14, 22, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2027, 1, 12, 11, 42, 18, tzinfo=dt.timezone.utc)
    officepdf.build(
        str(out_path),
        story,
        title=f"Directive {DIRECTIVE_ID}: 2027 Alpine Dam Stabilization Allocation Standard",
        author="Luca Weber",
        subject="2027 Cantonal Alpine Dam Anomaly Audit and Stabilization Cap Directive",
        footer=f"{ORG}  |  Directive {DIRECTIVE_ID}",
        created=created,
        modified=modified,
        header=f"{BOARD}  |  Statutory Directive {DIRECTIVE_ID}",
        page_of=True,
    )


def generate_pack(rng: np.random.Generator):
    """Create all 11 input files in task2/target/ deterministically."""
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    for f in TARGET_DIR.iterdir():
        if f.is_file():
            f.unlink()

    # 1. Governing PDF
    build_directive_pdf(TARGET_DIR / "cantonal_alpine_dam_anomaly_directive_2027.pdf")

    # Shared seasonal hydrograph shape (matches core.py)
    t_days = np.arange(365, dtype=float)
    season_shape = 0.35 + 1.45 * np.exp(-0.5 * ((t_days - 185.0) / 48.0) ** 2) + 0.18 * np.sin(2.0 * np.pi * t_days / 365.0)
    season_shape /= season_shape.mean()

    # 2. Step 1 Primary CSV: intake_turbidity_and_discharge_2021_2026.csv (~25,565 rows)
    intake_rows = []
    melt_gauge_days = {d: {} for d in DAMS}  # date_iso -> (Q_val, H_val, T_val) for May-Oct PASS rows
    start_2021 = dt.datetime(2021, 1, 1, 0, 0, tzinfo=dt.timezone.utc)
    total_6h_slots = int((dt.datetime(2027, 1, 1, 0, 0, tzinfo=dt.timezone.utc) - start_2021).total_seconds() // (6 * 3600))
    for dam in DAMS:
        dm = DAM_META[dam]
        p = core.STEP1_TRUE[dam]
        n_rows = dm["n_intake_rows"]
        # Pick n_rows distinct irregular 6-hourly slots across 2021-2026 (no fixed step!)
        slot_idx = np.sort(rng.choice(total_6h_slots, size=n_rows, replace=False))
        # Generate correlated discharge shocks via AR(1)
        ar = np.zeros(n_rows)
        for k in range(1, n_rows):
            ar[k] = 0.72 * ar[k - 1] + rng.normal(0.0, 0.095)
        uid_counter = int(rng.integers(10400, 14900))
        for k, sl in enumerate(slot_idx):
            ts_utc = start_2021 + dt.timedelta(hours=6 * int(sl))
            doy = (ts_utc.timetuple().tm_yday - 1) % 365
            Q_val = float(p["Q_hist_mean"] * season_shape[doy] * np.exp(ar[k]))
            Q_val = max(2.2, Q_val)
            H_val = float(p["H_ref"] * ((Q_val / (p["Q_hist_mean"] * p["Q_2027_scale"])) ** 0.34))
            T_val = float(max(0.8, p["T_w"] + 2.2 * np.sin(2.0 * np.pi * (doy - 105.0) / 365.0) + rng.normal(0.0, 0.32)))
            # ~1.4% scheduled intake flushing maintenance rows
            is_flush = (rng.random() < 0.014)
            if is_flush:
                c_mg = float(rng.uniform(0.5, 4.5))
                qa = "MAINT_FLUSH"
            else:
                c_mg = float(p["a_rc"] * (Q_val ** p["b_rc"]) * np.exp(rng.normal(0.0, 0.022)))
                qa = "PASS"
                if 5 <= ts_utc.month <= 10 and ts_utc.hour in (6, 12):
                    melt_gauge_days[dam][ts_utc.date().isoformat()] = (Q_val, H_val, T_val)
            if dm["intake_unit"] == "FNU":
                reading = (c_mg - dm["fnu_intercept"]) / dm["fnu_slope"]
            else:
                reading = c_mg
            if dm["intake_tz"] == "CET_CEST":
                ts_str, tz_str = _fmt_local_swiss(ts_utc)
            else:
                ts_str, tz_str = ts_utc.strftime("%Y-%m-%d %H:%M:%S"), "UTC"
            uid_counter += int(rng.integers(1, 5))
            intake_rows.append([
                f"{dm['intake_station']}-{uid_counter:06d}",
                dam, dm["intake_station"], ts_str, tz_str,
                f"{Q_val:.3f}", f"{H_val:.3f}", f"{T_val:.2f}",
                f"{core.Z_REF_FRAC:.2f}", f"{reading:.3f}", dm["intake_unit"], qa,
            ])

    # Sort interleaved chronologically by raw UTC-like date string mixed naturally across dams
    with open(TARGET_DIR / "intake_turbidity_and_discharge_2021_2026.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "record_uid", "dam_name", "station_code", "obs_timestamp", "timezone_code",
            "discharge_m3_s", "water_depth_m", "water_temperature_c", "sensor_height_frac",
            "turbidity_reading", "reading_unit", "qa_code",
        ])
        w.writerows(intake_rows)

    # 3. Step 1 Companion SQLite: river_adcp_and_sieve_transects.sqlite
    db_path = TARGET_DIR / "river_adcp_and_sieve_transects.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.executescript("""
        CREATE TABLE turbidity_sensor_calibrations (
            station_code TEXT PRIMARY KEY,
            dam_name TEXT NOT NULL,
            probe_serial TEXT NOT NULL,
            reported_unit TEXT NOT NULL,
            gravimetric_slope REAL NOT NULL,
            gravimetric_intercept REAL NOT NULL,
            calibrated_date_utc TEXT NOT NULL
        );
        CREATE TABLE adcp_velocity_profiles (
            profile_id TEXT NOT NULL,
            campaign_id TEXT NOT NULL,
            dam_name TEXT NOT NULL,
            campaign_date_utc TEXT NOT NULL,
            water_depth_m REAL NOT NULL,
            water_temperature_c REAL NOT NULL,
            adcp_discharge_m3_s REAL NOT NULL,
            height_above_bed_m REAL NOT NULL,
            height_frac REAL NOT NULL,
            velocity_m_s REAL NOT NULL
        );
        CREATE TABLE sieve_grain_distributions (
            sample_id TEXT NOT NULL,
            campaign_id TEXT NOT NULL,
            dam_name TEXT NOT NULL,
            campaign_date_utc TEXT NOT NULL,
            sampling_height_frac REAL NOT NULL,
            grain_size_um REAL NOT NULL,
            bin_concentration_mg_l REAL NOT NULL
        );
        CREATE TABLE hydrograph_2027_design (
            dam_name TEXT NOT NULL,
            day_of_year INTEGER NOT NULL,
            month_num INTEGER NOT NULL,
            day_of_month INTEGER NOT NULL,
            discharge_m3_s REAL NOT NULL,
            water_depth_m REAL NOT NULL,
            water_temperature_c REAL NOT NULL,
            PRIMARY KEY (dam_name, day_of_year)
        );
    """)

    cal_dates = ["2026-04-14", "2026-05-08", "2026-04-27", "2026-05-19", "2026-04-09"]
    for idx_d, dam in enumerate(DAMS):
        dm = DAM_META[dam]
        cur.execute(
            "INSERT INTO turbidity_sensor_calibrations VALUES (?,?,?,?,?,?,?)",
            (dm["intake_station"], dam, dm["probe_serial"], dm["intake_unit"],
             dm["fnu_slope"], dm["fnu_intercept"], cal_dates[idx_d]),
        )

    z_adcp_frac = np.array([0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85])
    f_hi = ((1.0 - 0.75) / 0.75) * (core.Z_REF_FRAC / (1.0 - core.Z_REF_FRAC))
    f_lo = ((1.0 - 0.32) / 0.32) * (core.Z_REF_FRAC / (1.0 - core.Z_REF_FRAC))
    camp_serial = 210
    for dam in DAMS:
        dm = DAM_META[dam]
        p = core.STEP1_TRUE[dam]
        n_camp = dm["n_campaigns"]
        # Pick snow-free May-October dates directly from actual intake PASS records for exact same-day coherence!
        avail_dates = sorted(melt_gauge_days[dam].keys())
        chosen_idx = np.sort(rng.choice(len(avail_dates), size=n_camp, replace=False))
        for ic, di in enumerate(chosen_idx):
            camp_serial += int(rng.integers(2, 7))
            cid = f"TR-{dm['dam_code'][-3:]}-{camp_serial:04d}"
            cdate = avail_dates[int(di)]
            Q_c, H_c, T_g = melt_gauge_days[dam][cdate]
            Q_adcp = float(Q_c * np.exp(rng.normal(0.0, 0.004)))
            u_star_c = float(p["u_star_ref"] * np.sqrt(H_c / p["H_ref"]))
            T_c = float(max(1.2, T_g + rng.normal(0.0, 0.12)))
            C_ref_tot = float(p["a_rc"] * (Q_c ** p["b_rc"]))

            for iz, zf in enumerate(z_adcp_frac):
                z_m = float(H_c * zf)
                u_m = float((u_star_c / core.KAPPA) * np.log(z_m / p["z0"]) + rng.normal(0.0, 0.011))
                cur.execute(
                    "INSERT INTO adcp_velocity_profiles VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (f"{cid}-Z{iz+1:02d}", cid, dam, cdate, round(H_c, 4), round(T_c, 2),
                     round(Q_adcp, 3), round(z_m, 4), float(zf), round(u_m, 4)),
                )

            ws_c = core.settling_velocity(core.D_M, T_c, "ferguson_church")
            zr_c = ws_c / (p["beta_s"] * core.KAPPA * u_star_c)
            for tag, zf, fac in (("REF", 0.68, 1.0), ("HI", 0.75, f_hi), ("LO", 0.32, f_lo)):
                c_bins = C_ref_tot * p["p_ref"] * (fac ** zr_c) * np.exp(rng.normal(0.0, 0.022, size=len(core.D_M)))
                for im, d_um in enumerate(core.D_UM):
                    cur.execute(
                        "INSERT INTO sieve_grain_distributions VALUES (?,?,?,?,?,?,?)",
                        (f"{cid}-{tag}-B{im+1:02d}", cid, dam, cdate, float(zf), float(d_um), round(float(c_bins[im]), 6)),
                    )

        # 365-day 2027 planned melt-season design hydrograph
        Q_27 = p["Q_hist_mean"] * p["Q_2027_scale"] * season_shape
        H_27 = p["H_ref"] * ((Q_27 / (p["Q_hist_mean"] * p["Q_2027_scale"])) ** 0.34)
        T_27 = p["T_w"] + 2.2 * np.sin(2.0 * np.pi * (t_days - 105.0) / 365.0)
        for d in range(365):
            cal_d = dt.date(2027, 1, 1) + dt.timedelta(days=d)
            cur.execute(
                "INSERT INTO hydrograph_2027_design VALUES (?,?,?,?,?,?,?)",
                (dam, d + 1, cal_d.month, cal_d.day, round(float(Q_27[d]), 4), round(float(H_27[d]), 4), round(float(T_27[d]), 3)),
            )

    conn.commit()
    conn.close()

    # 4. Step 2 Primary CSV: headrace_scada_transients_2021_2026.csv (~22,000+ rows)
    scada_rows = []
    for dam in DAMS:
        dm = DAM_META[dam]
        p = core.STEP2_TRUE[dam]
        f1 = p["a"] / (4.0 * p["L"])
        w1 = 2.0 * np.pi * f1
        alpha1_true = float(core.tmm_modal_alphas(
            p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], p["gamma_u"], p["xi_L"], p["K_L"], ns=(1,)
        )[0])
        n_tests = dm["n_scada_tests"]
        test_days = np.sort(rng.choice(np.arange(60, 2150), size=n_tests, replace=False))
        for it, td in enumerate(test_days):
            tdate = (dt.date(2021, 1, 1) + dt.timedelta(days=int(td))).isoformat()
            tid = f"SC-{dm['dam_code'][-3:]}-{td:04d}"
            # 2 Hz trace: 20 pre-trigger deadband samples (-10s to -0.5s) + 560 post-closure samples (0s to 279.5s)
            amp = float(rng.uniform(16.5, 22.5))
            phase = float(rng.uniform(-0.15, 0.15))
            a1_t = float(alpha1_true * np.exp(rng.normal(0.0, 0.011)))
            for k in range(-20, 560):
                t_s = 0.5 * k
                if k < 0:
                    head_m = p["H_test"] + float(rng.normal(0.0, 0.035))
                    st = "PRE_TRIGGER_DEADBAND"
                else:
                    osc = amp * math.exp(-a1_t * t_s) * math.cos(w1 * t_s + phase)
                    head_m = p["H_test"] + osc + float(rng.normal(0.0, 0.065))
                    st = "POST_CLOSURE"
                pval = head_m / BAR_TO_MH2O if dm["scada_unit"] == "bar_g" else head_m
                scada_rows.append([
                    tid, dam, tdate, f"{t_s:.1f}", st, f"{pval:.4f}", dm["scada_unit"],
                    f"{p['H_test']:.2f}", f"{p['Q0']:.2f}",
                ])

    with open(TARGET_DIR / "headrace_scada_transients_2021_2026.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "trace_id", "dam_name", "test_date_utc", "elapsed_s", "valve_status",
            "pressure_reading", "pressure_unit", "steady_head_m", "base_flow_m3_s",
        ])
        w.writerows(scada_rows)

    # 5. Step 2 Companion NDJSON: powerhouse_fast_impulse_waveforms.ndjson (30 raw 10 Hz commissioning waveforms!)
    fs = 10.0
    dt_s = 1.0 / fs
    N_pad = 8192
    N_rec = 2048
    t_pad = np.arange(N_pad) * dt_s
    freqs_pad = np.fft.rfftfreq(N_pad, dt_s)
    omega_pad = 2.0 * np.pi * freqs_pad

    def _clean_float(x: float, nd: int) -> float:
        v = round(float(x), nd)
        return 0.0 if v == 0.0 else v

    imp_lines = []
    for dam in DAMS:
        dm = DAM_META[dam]
        p = core.STEP2_TRUE[dam]
        Z_pad = np.zeros_like(omega_pad, dtype=complex)
        Z_pad[1:] = core.tmm_impedance(
            omega_pad[1:], p["L"], p["a"], p["D"], p["f_d"], p["Q0"], p["H_test"], p["gamma_u"], p["xi_L"], p["K_L"]
        )
        n_imp = dm["n_imp_tests"]
        imp_days = np.sort(rng.choice(np.arange(150, 2140), size=n_imp, replace=False))
        for ii, iday in enumerate(imp_days):
            amp_q = float(rng.uniform(0.39, 0.51))
            t0_q = float(rng.uniform(2.15, 2.85))
            sig_q = float(rng.uniform(0.098, 0.122))
            dq_pad = -amp_q * np.exp(-0.5 * ((t_pad - t0_q) / sig_q) ** 2)
            dq_fft = np.fft.rfft(dq_pad)
            dH_clean = np.fft.irfft(Z_pad * dq_fft, n=N_pad)[:N_rec]
            dH_obs = dH_clean + rng.normal(0.0, 0.038, size=N_rec)
            rec = {
                "commissioning_id": f"IMP-{dm['dam_code'][-3:]}-{iday:04d}",
                "dam_name": dam,
                "tunnel_id": dm["tunnel_id"],
                "test_date_utc": (dt.date(2021, 1, 1) + dt.timedelta(days=int(iday))).isoformat(),
                "sample_rate_hz": fs,
                "n_samples": N_rec,
                "test_head_m": p["H_test"],
                "base_flow_m3_s": p["Q0"],
                "valve_flow_perturbation_m3_s": [_clean_float(x, 6) for x in dq_pad[:N_rec]],
                "pressure_head_perturbation_m": [_clean_float(x, 4) for x in dH_obs],
            }
            imp_lines.append(json.dumps(rec, separators=(",", ":")))

    (TARGET_DIR / "powerhouse_fast_impulse_waveforms.ndjson").write_text("\n".join(imp_lines) + "\n", encoding="utf-8")

    # 6. Step 2 Reference JSON: headrace_tunnel_specs.json
    tunnel_specs = {
        "registry": f"{ORG} Headrace Hydraulic Specification Register",
        "effective_date_utc": "2026-12-31",
        "tunnels": [
            {
                "tunnel_id": DAM_META[d]["tunnel_id"],
                "dam_name": d,
                "dam_code": DAM_META[d]["dam_code"],
                "lining_type": DAM_META[d]["lining"],
                "length_m": core.STEP2_TRUE[d]["L"],
                "diameter_m": core.STEP2_TRUE[d]["D"],
                "acoustic_wave_speed_m_s": core.STEP2_TRUE[d]["a"],
                "darcy_friction_f": core.STEP2_TRUE[d]["f_d"],
                "nominal_base_flow_m3_s": core.STEP2_TRUE[d]["Q0"],
                "commissioning_test_head_m": core.STEP2_TRUE[d]["H_test"],
                "peak_fsl_2027_head_m": core.STEP2_TRUE[d]["H_FSL"],
            }
            for d in DAMS
        ],
    }
    (TARGET_DIR / "headrace_tunnel_specs.json").write_text(json.dumps(tunnel_specs, indent=2) + "\n", encoding="utf-8")

    # Snow-free Alpine crest survey calendar (May 1 to October 25 across 2021-2026)
    snow_free_days = []
    for yr in range(2021, 2027):
        d0 = dt.date(yr, 5, 1)
        d1 = dt.date(yr, 10, 25)
        for off in range((d1 - d0).days + 1):
            snow_free_days.append((d0 + dt.timedelta(days=off) - dt.date(2021, 1, 1)).days)
    snow_free_days = np.array(snow_free_days, dtype=int)

    # 7. Step 3 Primary CSV: crest_dc_ves_soundings_2021_2026.csv (~16,200 rows)
    ves_rows = []
    for dam in DAMS:
        dm = DAM_META[dam]
        pt = core.STEP3_TRUE[dam]
        ves_true = core.dc_ves_forward(*pt, grid="B")
        n_trav = dm["n_ves_trav"]
        trav_days = np.sort(rng.choice(snow_free_days, size=n_trav, replace=False))
        st_lo = 162.0
        st_hi = dm["crest_length_m"] - 162.0
        for it, td in enumerate(trav_days):
            cdate = (dt.date(2021, 1, 1) + dt.timedelta(days=int(td))).isoformat()
            station_m = round(float(st_lo + (it + 0.5) * (st_hi - st_lo) / n_trav), 1)
            for rep in range(5):
                sid = f"VES-{dm['dam_code'][-3:]}-{td:04d}-R{rep+1}"
                for is_idx, ab2 in enumerate(core.S_VES):
                    mn2 = round(float(max(0.25, ab2 * 0.10)), 3)
                    k_geom = math.pi * ((ab2**2 - mn2**2) / (2.0 * mn2))
                    rho_a = float(ves_true[is_idx] * np.exp(rng.normal(0.0, 0.025)))
                    curr_ma = float(rng.uniform(45.0, 180.0))
                    volt_mv = float(rho_a * curr_ma / k_geom)
                    if dm["ves_mode"] == "RAW_VI_QUADRIPOLE":
                        rho_str = ""
                    else:
                        rho_str = f"{rho_a:.3f}"
                    ves_rows.append([
                        sid, dam, cdate, f"{station_m:.1f}", f"{ab2:.3f}", f"{mn2:.3f}",
                        f"{k_geom:.4f}", f"{curr_ma:.2f}", f"{volt_mv:.4f}", rho_str, dm["ves_mode"],
                    ])

    with open(TARGET_DIR / "crest_dc_ves_soundings_2021_2026.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "sounding_id", "dam_name", "campaign_date_utc", "traverse_station_m",
            "ab_half_m", "mn_half_m", "geometric_factor_k_m", "injected_current_ma",
            "measured_voltage_mv", "apparent_resistivity_ohm_m", "reporting_mode",
        ])
        w.writerows(ves_rows)

    # 8. Step 3 Companion NDJSON: crest_fem_induction_soundings.ndjson
    fem_lines = []
    f_list = [round(float(x), 2) for x in core.F_FEM]
    for dam in DAMS:
        dm = DAM_META[dam]
        pt = core.STEP3_TRUE[dam]
        n_snd = dm["n_fem_snd"]
        snd_days = np.sort(rng.choice(snow_free_days, size=n_snd, replace=False))
        z_true_map = {rc: core.fem_hcp_forward(*pt, r_coil=rc, grid="B") for rc in core.R_COILS}
        for isnd, sd in enumerate(snd_days):
            sdate = (dt.date(2021, 1, 1) + dt.timedelta(days=int(sd))).isoformat()
            for rc in core.R_COILS:
                zt = z_true_map[rc]
                z_obs = zt + (rng.normal(0.0, 0.0026, size=len(core.F_FEM)) + 1j * rng.normal(0.0, 0.0026, size=len(core.F_FEM)))
                if dm["fem_mode"] == "SECONDARY_PPM":
                    re_vals = [_clean_float((v - 1.0) * 1e6, 1) for v in z_obs.real]
                    im_vals = [_clean_float(v * 1e6, 1) for v in z_obs.imag]
                else:
                    re_vals = [_clean_float(v, 6) for v in z_obs.real]
                    im_vals = [_clean_float(v, 6) for v in z_obs.imag]
                rec = {
                    "sounding_id": f"FEM-{dm['dam_code'][-3:]}-{sd:04d}-C{int(rc)}",
                    "dam_name": dam,
                    "survey_date_utc": sdate,
                    "instrument_model": dm["fem_model"],
                    "output_mode": dm["fem_mode"],
                    "coil_geometry": "HCP",
                    "coil_spacing_m": rc,
                    "frequencies_hz": f_list,
                    "in_phase_values": re_vals,
                    "quadrature_values": im_vals,
                }
                fem_lines.append(json.dumps(rec, separators=(",", ":")))

    (TARGET_DIR / "crest_fem_induction_soundings.ndjson").write_text("\n".join(fem_lines) + "\n", encoding="utf-8")

    # 9. Step 3 Reference XLSX: crest_geophysical_arrays.xlsx
    wb_geo = openpyxl.Workbook()
    ws1 = wb_geo.active
    ws1.title = "Embankment_Register"
    ws1.append([
        "dam_code", "dam_name", "canton", "valley", "crest_elevation_m", "dam_height_m",
        "crest_length_m", "nominal_design_core_thickness_m", "layer1_shell_lithology",
        "layer2_core_lithology", "layer3_basement_lithology", "ves_reporting_mode",
    ])
    for d in DAMS:
        dm = DAM_META[d]
        ws1.append([
            dm["dam_code"], d, dm["canton"], dm["valley"], dm["crest_elev_m"], dm["dam_height_m"],
            dm["crest_length_m"], 10.0, dm["shell_lith"], dm["core_lith"], dm["base_lith"], dm["ves_mode"],
        ])
    ws2 = wb_geo.create_sheet("FEM_Coil_Calibration")
    ws2.append(["dam_name", "instrument_model", "output_mode", "conversion_rule", "coil_spacings_m", "frequency_range_hz"])
    for d in DAMS:
        dm = DAM_META[d]
        rule = "Z/Z0 = 1 + secondary_ppm * 1e-6" if dm["fem_mode"] == "SECONDARY_PPM" else "Direct total Z/Z0 ratio"
        ws2.append([d, dm["fem_model"], dm["fem_mode"], rule, "15.0, 25.0", "250.0 to 45000.0 (12 log-spaced bands)"])
    for ws in (ws1, ws2):
        for col in range(1, ws.max_column + 1):
            ws.cell(1, col).font = Font(name="Calibri", bold=True, size=10)
            ws.column_dimensions[get_column_letter(col)].width = 24
    geo_xlsx = TARGET_DIR / "crest_geophysical_arrays.xlsx"
    wb_geo.save(str(geo_xlsx))
    postprocess.normalize_ooxml(
        str(geo_xlsx), "Denis Schnyder", "Denis Schnyder",
        "2027-01-05T08:21:14Z", "2027-01-05T14:07:39Z", excel=True, company=ORG,
    )

    # 10. Unlabelled Distractor #1: cantonal_turbine_dispatch_ledger_2026.xlsx
    wb_dis = openpyxl.Workbook()
    wsd = wb_dis.active
    wsd.title = "Monthly_Dispatch_2026"
    wsd.append(["month_2026", "dam_code", "dam_name", "installed_mw", "generation_mwh", "avg_swissix_chf_mwh", "gross_revenue_chf"])
    monthly_tariff = [118.4, 112.6, 94.2, 76.5, 62.8, 58.1, 61.4, 69.7, 84.3, 98.5, 114.2, 126.8]
    for m_idx in range(12):
        m_str = f"2026-{m_idx+1:02d}"
        for d in DAMS:
            dm = DAM_META[d]
            cf = float(0.28 + 0.34 * math.exp(-0.5 * ((m_idx - 6.0) / 2.2) ** 2) + rng.uniform(-0.04, 0.04))
            mwh = round(dm["plant_mw"] * 730.0 * cf, 1)
            px = round(monthly_tariff[m_idx] * float(rng.uniform(0.96, 1.05)), 2)
            wsd.append([m_str, dm["dam_code"], d, dm["plant_mw"], mwh, px, round(mwh * px, 2)])
    for col in range(1, wsd.max_column + 1):
        wsd.cell(1, col).font = Font(name="Calibri", bold=True, size=10)
        wsd.column_dimensions[get_column_letter(col)].width = 20
    dis_xlsx = TARGET_DIR / "cantonal_turbine_dispatch_ledger_2026.xlsx"
    wb_dis.save(str(dis_xlsx))
    postprocess.normalize_ooxml(
        str(dis_xlsx), "Matilde Brun", "Matilde Brun",
        "2027-01-04T10:12:05Z", "2027-01-04T15:33:41Z", excel=True, company=ORG,
    )

    # 11. Unlabelled Distractor #2: alpine_access_road_avalanche_log_2026.txt
    av_lines = [
        f"{ORG} - Winter Valley Access Road & Avalanche Control Log (2026)",
        "Compiled by: Florian Bolliger, Alpine Operations Support",
        "-" * 88,
        "DATE_UTC   | VALLEY        | DAM          | SNOWPACK_CM | GAZEX_SHOTS | CLOSURE_HRS | CREW_NOTES",
    ]
    valley_km = {
        "Turtmannalp": "km 4-9", "Gomsgrat": "km 6-11", "Aversjoch": "km 2-7",
        "Dischmawand": "km 5-10", "Binnental": "km 3-8",
    }
    av_days = sorted(rng.choice(list(range(1, 110)) + list(range(310, 365)), size=42, replace=False))
    for ia, ad in enumerate(av_days):
        d_obj = dt.date(2026, 1, 1) + dt.timedelta(days=int(ad))
        d_str = d_obj.isoformat()
        tz_lbl = "CEST" if _is_cest(dt.datetime(d_obj.year, d_obj.month, d_obj.day, 10, 0, tzinfo=dt.timezone.utc)) else "CET"
        dam = DAMS[int(rng.integers(0, len(DAMS)))]
        km_seg = valley_km[dam]
        snow = int(rng.integers(65, 245))
        shots = int(rng.integers(0, 5))
        hrs = round(float(rng.uniform(1.5, 9.5)), 1)
        reopen_hr = int(rng.integers(8, 16))
        if shots == 0:
            if snow < 120:
                note = f"Culvert de-icing and shoulder sanding along {km_seg}; road reopened {reopen_hr:02d}:30 {tz_lbl}."
            else:
                note = f"Rotary plow cleared wind-packed drift on {km_seg}; gallery portal access restored {reopen_hr:02d}:00 {tz_lbl}."
        elif shots == 1:
            note = f"Single preventive dawn Gazex release above {km_seg}; debris cleared, reopened {reopen_hr:02d}:30 {tz_lbl}."
        else:
            note = f"{shots} preventive Gazex charges fired on upper chute ({km_seg}); dry-slab runout cleared by {reopen_hr:02d}:15 {tz_lbl}."
        av_lines.append(f"{d_str} | {DAM_META[dam]['valley']:13s} | {dam:12s} | {snow:11d} | {shots:11d} | {hrs:11.1f} | {note}")
    (TARGET_DIR / "alpine_access_road_avalanche_log_2026.txt").write_text("\n".join(av_lines) + "\n", encoding="utf-8")


# =============================================================================
# 2. SOLVE EVERYTHING DIRECTLY OFF task2/target/ (GOLDEN + 19 VARIANTS + ROUTES)
# =============================================================================
def solve_from_target():
    """Read back every shipped file in task2/target/ and compute all golden, variant, and rival figures."""
    # ---------- READ STEP 1 FILES ----------
    conn = sqlite3.connect(str(TARGET_DIR / "river_adcp_and_sieve_transects.sqlite"))
    cur = conn.cursor()
    cals = {r[0]: (r[4], r[5]) for r in cur.execute("SELECT * FROM turbidity_sensor_calibrations")}

    # Read primary intake CSV & clean FNU -> mg/L, CET/CEST -> UTC, drop MAINT_FLUSH
    s1_hist = {d: {"Q": [], "H": [], "T": [], "C": [], "doy": []} for d in DAMS}
    n_flush_dropped = 0
    with open(TARGET_DIR / "intake_turbidity_and_discharge_2021_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["qa_code"] != "PASS":
                n_flush_dropped += 1
                continue
            dam = row["dam_name"]
            st = row["station_code"]
            slope, interc = cals[st]
            raw_v = float(row["turbidity_reading"])
            c_mg = slope * raw_v + interc if row["reading_unit"] == "FNU" else raw_v
            ts_u = _parse_to_utc(row["obs_timestamp"], row["timezone_code"])
            s1_hist[dam]["Q"].append(float(row["discharge_m3_s"]))
            s1_hist[dam]["H"].append(float(row["water_depth_m"]))
            s1_hist[dam]["T"].append(float(row["water_temperature_c"]))
            s1_hist[dam]["C"].append(c_mg)
            s1_hist[dam]["doy"].append(ts_u.timetuple().tm_yday)
    for d in DAMS:
        for k in s1_hist[d]:
            s1_hist[d][k] = np.array(s1_hist[d][k], dtype=float)

    # Read ADCP velocity profiles, sieve grain distributions, and 2027 design hydrograph
    s1_camp = {d: {} for d in DAMS}
    for r in cur.execute("SELECT campaign_id, dam_name, water_depth_m, water_temperature_c, adcp_discharge_m3_s, height_above_bed_m, velocity_m_s FROM adcp_velocity_profiles ORDER BY campaign_id, height_above_bed_m"):
        cid, dam, H_c, T_c, Q_a, z_m, u_m = r
        ent = s1_camp[dam].setdefault(cid, {"H": H_c, "T": T_c, "Q_adcp": Q_a, "z": [], "u": [], "sieve": {0.68: {}, 0.75: {}, 0.32: {}}})
        ent["z"].append(z_m)
        ent["u"].append(u_m)
    for r in cur.execute("SELECT campaign_id, dam_name, sampling_height_frac, grain_size_um, bin_concentration_mg_l FROM sieve_grain_distributions"):
        cid, dam, zf, dum, cmg = r
        s1_camp[dam][cid]["sieve"][round(float(zf), 2)][float(dum)] = float(cmg)

    s1_hyd27 = {d: {"Q": [], "H": [], "T": []} for d in DAMS}
    for r in cur.execute("SELECT dam_name, day_of_year, discharge_m3_s, water_depth_m, water_temperature_c FROM hydrograph_2027_design ORDER BY dam_name, day_of_year"):
        dam, _, qv, hv, tv = r
        s1_hyd27[dam]["Q"].append(qv); s1_hyd27[dam]["H"].append(hv); s1_hyd27[dam]["T"].append(tv)
    for d in DAMS:
        for k in s1_hyd27[d]:
            s1_hyd27[d][k] = np.array(s1_hyd27[d][k], dtype=float)
    conn.close()

    def run_step1_estimator(law="ferguson_church", quad_mode="geom", pooled_beta=False, rc_mode="ols"):
        est_rc, est_adcp, beta_pairs = {}, {}, []
        for dam in DAMS:
            hd = s1_hist[dam]
            lx, ly = np.log(hd["Q"]), np.log(hd["C"])
            if rc_mode == "ols":
                X = np.column_stack([np.ones_like(lx), lx])
                coef = np.linalg.lstsq(X, ly, rcond=None)[0]
                a_h = float(np.exp(coef[0] + 0.5 * np.mean((ly - X @ coef) ** 2)))
                b_h = float(coef[1])
            elif rc_mode == "duan":
                X = np.column_stack([np.ones_like(lx), lx])
                coef = np.linalg.lstsq(X, ly, rcond=None)[0]
                a_h = float(np.exp(coef[0]) * np.mean(np.exp(ly - X @ coef)))
                b_h = float(coef[1])
            else:
                rr = least_squares(lambda c: c[0] * (hd["Q"] ** c[1]) - hd["C"], [1.8, 1.45])
                a_h, b_h = float(rr.x[0]), float(rr.x[1])
            est_rc[dam] = (a_h, b_h)

            cids = sorted(s1_camp[dam].keys())
            H_ref_nom = float(np.median(s1_hyd27[dam]["H"]))
            H_cs = np.array([s1_camp[dam][c]["H"] for c in cids])
            T_cs = np.array([s1_camp[dam][c]["T"] for c in cids])
            Z_mat = np.array([s1_camp[dam][c]["z"] for c in cids])
            U_mat = np.array([s1_camp[dam][c]["u"] for c in cids])

            def adcp_res(v):
                us_r, lnz0 = v
                us_c = us_r * np.sqrt(H_cs / H_ref_nom)
                return ((us_c[:, None] / core.KAPPA) * (np.log(Z_mat) - lnz0) - U_mat).ravel()
            ra = least_squares(adcp_res, [0.10, np.log(0.005)])
            us_r_hat, z0_hat = float(ra.x[0]), float(np.exp(ra.x[1]))
            est_adcp[dam] = (us_r_hat, z0_hat, H_ref_nom)

            # Sieve 10-bin vertical ratio regression for beta_s
            c_ref_mat = np.array([[s1_camp[dam][c]["sieve"][0.68][dum] for dum in core.D_UM] for c in cids])
            c_hi_mat  = np.array([[s1_camp[dam][c]["sieve"][0.75][dum] for dum in core.D_UM] for c in cids])
            c_lo_mat  = np.array([[s1_camp[dam][c]["sieve"][0.32][dum] for dum in core.D_UM] for c in cids])
            log_geom = np.log((0.68 / 0.32) / (0.25 / 0.75))
            us_c = us_r_hat * np.sqrt(H_cs / H_ref_nom)
            obs_lr = np.log(c_lo_mat / c_hi_mat)
            ws_mat = np.array([core.settling_velocity(core.D_M, tc, law=law) for tc in T_cs])
            x_zr = (ws_mat / (core.KAPPA * us_c[:, None])) * log_geom
            mask = core.D_UM >= 75.0
            inv_b = float(np.sum(x_zr[:, mask] * obs_lr[:, mask]) / np.sum(x_zr[:, mask] ** 2))
            beta_pairs.append((dam, 1.0 / inv_b, x_zr[:, mask].ravel(), obs_lr[:, mask].ravel(), c_ref_mat, c_hi_mat, c_lo_mat, us_c, T_cs))

        if pooled_beta:
            ax = np.concatenate([b[2] for b in beta_pairs]); ay = np.concatenate([b[3] for b in beta_pairs])
            bp = float(np.sum(ax ** 2) / np.sum(ax * ay))
            beta_map = {d: bp for d in DAMS}
        else:
            beta_map = {b[0]: b[1] for b in beta_pairs}

        qs_out, diag_s1 = {}, {}
        for idx_d, dam in enumerate(DAMS):
            a_h, b_h = est_rc[dam]
            us_r_hat, z0_hat, H_ref_nom = est_adcp[dam]
            _, _, _, _, c_ref_mat, c_hi_mat, c_lo_mat, us_c, T_cs = beta_pairs[idx_d]
            p_ref_mat = c_ref_mat / c_ref_mat.sum(axis=1, keepdims=True)
            p_ref_hat = p_ref_mat.mean(axis=0); p_ref_hat /= p_ref_hat.sum()

            h27 = s1_hyd27[dam]
            u_star_27 = us_r_hat * np.sqrt(h27["H"] / H_ref_nom)
            c_ref_27 = a_h * (h27["Q"] ** b_h)
            mults = np.array([
                core.rouse_flux_multiplier(p_ref_hat, u_star_27[i], h27["H"][i], z0_hat, h27["T"][i], beta_map[dam],
                                           law=law, n_quad=220, quad_mode=quad_mode)
                for i in range(365)
            ])
            qs_out[dam] = float(np.sum(c_ref_27 * h27["Q"] * mults * 86400.0) / 1e9)
            obs_sr = float(np.mean(c_lo_mat[:, core.D_UM >= 320].sum(axis=1) / c_hi_mat[:, core.D_UM >= 320].sum(axis=1)))
            ws_m = core.settling_velocity(core.D_M, float(np.mean(T_cs)), law=law)
            zr_m = ws_m / (beta_map[dam] * core.KAPPA * float(np.mean(us_c)))
            f_ref = (1.0 - 0.68) / 0.68
            f_lo = ((1.0 - 0.32) / 0.32) / f_ref
            f_hi = ((1.0 - 0.75) / 0.75) / f_ref
            prd_sr = float(np.sum(p_ref_hat[core.D_UM >= 320] * (f_lo ** zr_m[core.D_UM >= 320])) /
                           np.sum(p_ref_hat[core.D_UM >= 320] * (f_hi ** zr_m[core.D_UM >= 320])))
            d50 = float(np.interp(0.5, np.cumsum(p_ref_hat), core.D_UM))
            c_tot_rat = float(np.mean(c_lo_mat.sum(axis=1) / c_hi_mat.sum(axis=1)))
            diag_s1[dam] = dict(
                a_rc=a_h, b_rc=b_h, u_star_ref=us_r_hat, z0=z0_hat, beta_s=beta_map[dam],
                d50_um=d50, c_tot_32_75=c_tot_rat, obs_sand_ratio=obs_sr, pred_sand_ratio=prd_sr,
                eff_mult=float(qs_out[dam] / (np.sum(c_ref_27 * h27["Q"] * 86400.0) / 1e9)),
                p_ref=p_ref_hat.tolist(), c_lo_mat=c_lo_mat, c_hi_mat=c_hi_mat,
            )
        return qs_out, est_rc, est_adcp, diag_s1

    s1_golden, s1_rc, s1_adcp, s1_diag = run_step1_estimator("ferguson_church", "geom", False, "ols")

    # Step 1 hurried, direct, HistGBT, d50, over-corrected routes on the actual cut pack!
    s1_direct, s1_bulk, s1_d50, s1_histgbt, s1_hist_mean, s1_over = {}, {}, {}, {}, {}, {}
    s1_gbt_cv_r2 = {}
    for dam in DAMS:
        hd = s1_hist[dam]
        h27 = s1_hyd27[dam]
        a_h, b_h = s1_rc[dam]
        us_r_hat, z0_hat, H_ref_nom = s1_adcp[dam]
        c_ref_27 = a_h * (h27["Q"] ** b_h)
        s1_direct[dam] = float(np.sum(c_ref_27 * h27["Q"] * 86400.0) / 1e9)
        s1_hist_mean[dam] = float(np.mean(hd["C"] * hd["Q"]) * 365.0 * 86400.0 / 1e9)
        # HistGradientBoostingRegressor on primary intake CSV (5-fold CV passes R^2 > 0.99!)
        X_tr = np.column_stack([hd["Q"], hd["H"], hd["T"], np.sin(2*np.pi*hd["doy"]/365.0), np.cos(2*np.pi*hd["doy"]/365.0)])
        y_tr = np.log(hd["C"])
        kf = KFold(n_splits=5, shuffle=True, random_state=42)
        oof = np.zeros_like(y_tr)
        for tr_i, va_i in kf.split(X_tr):
            m_cv = HistGradientBoostingRegressor(max_depth=5, max_iter=120, random_state=42)
            m_cv.fit(X_tr[tr_i], y_tr[tr_i])
            oof[va_i] = m_cv.predict(X_tr[va_i])
        s1_gbt_cv_r2[dam] = float(1.0 - np.sum((y_tr - oof)**2) / np.sum((y_tr - y_tr.mean())**2))
        m_full = HistGradientBoostingRegressor(max_depth=5, max_iter=120, random_state=42)
        m_full.fit(X_tr, y_tr)
        X_27 = np.column_stack([h27["Q"], h27["H"], h27["T"], np.sin(2*np.pi*np.arange(1, 366)/365.0), np.cos(2*np.pi*np.arange(1, 366)/365.0)])
        c_gbt_27 = np.exp(m_full.predict(X_27))
        s1_histgbt[dam] = float(np.sum(c_gbt_27 * h27["Q"] * 86400.0) / 1e9)

        # d50 single-class Rouse & Bulk 1-class Rouse
        u_star_27 = us_r_hat * np.sqrt(h27["H"] / H_ref_nom)
        d50_um = s1_diag[dam]["d50_um"]
        m_d50 = np.array([
            core.rouse_single_zr_multiplier(core.settling_velocity(d50_um * 1e-6, h27["T"][i]) / (core.KAPPA * u_star_27[i]),
                                            u_star_27[i], h27["H"][i], z0_hat)
            for i in range(365)
        ])
        s1_d50[dam] = float(np.sum(c_ref_27 * h27["Q"] * m_d50 * 86400.0) / 1e9)
        c_lo_m, c_hi_m = s1_diag[dam]["c_lo_mat"], s1_diag[dam]["c_hi_mat"]
        zr_blk = float(np.mean(np.log(c_lo_m.sum(axis=1) / c_hi_m.sum(axis=1))) / np.log((0.68 / 0.32) / (0.25 / 0.75)))
        m_blk = np.array([core.rouse_single_zr_multiplier(zr_blk, u_star_27[i], h27["H"][i], z0_hat) for i in range(365)])
        s1_bulk[dam] = float(np.sum(c_ref_27 * h27["Q"] * m_blk * 86400.0) / 1e9)
        s1_over[dam] = float(s1_direct[dam] * 2.35)

    # ---------- READ STEP 2 FILES ----------
    specs_raw = json.loads((TARGET_DIR / "headrace_tunnel_specs.json").read_text(encoding="utf-8"))
    tspecs = {t["dam_name"]: t for t in specs_raw["tunnels"]}

    # Read 2 Hz SCADA slow-closure traces (trim PRE_TRIGGER_DEADBAND, convert bar_g -> m_H2O, extract fundamental alpha_1!)
    scada_traces = {d: {} for d in DAMS}
    with open(TARGET_DIR / "headrace_scada_transients_2021_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["valve_status"] != "POST_CLOSURE":
                continue
            dam = row["dam_name"]
            tid = row["trace_id"]
            p_raw = float(row["pressure_reading"])
            h_m = p_raw * BAR_TO_MH2O if row["pressure_unit"] == "bar_g" else p_raw
            h0 = float(row["steady_head_m"])
            ent = scada_traces[dam].setdefault(tid, {"t": [], "dh": []})
            ent["t"].append(float(row["elapsed_s"]))
            ent["dh"].append(h_m - h0)

    scada_alpha1 = {}
    scada_r2 = {}
    scada_all_r2 = []
    for dam in DAMS:
        sp = tspecs[dam]
        w1 = 2.0 * np.pi * (sp["acoustic_wave_speed_m_s"] / (4.0 * sp["length_m"]))
        a1s, r2s = [], []
        for tid, tr in sorted(scada_traces[dam].items()):
            tt = np.array(tr["t"]); dh = np.array(tr["dh"])
            r_s = least_squares(lambda v: v[0] * np.exp(-v[1] * tt) * np.cos(w1 * tt + v[2]) - dh, [20.0, 0.025, 0.0],
                                bounds=([5.0, 0.002, -3.14], [40.0, 0.15, 3.14]))
            a1s.append(float(r_s.x[1]))
            pred = r_s.x[0] * np.exp(-r_s.x[1] * tt) * np.cos(w1 * tt + r_s.x[2])
            r2_val = float(1.0 - np.sum((dh - pred)**2) / np.sum((dh - dh.mean())**2))
            r2s.append(r2_val)
            scada_all_r2.append(r2_val)
        scada_alpha1[dam] = float(np.mean(a1s))
        scada_r2[dam] = float(np.mean(r2s))
    scada_trace_r2_min = float(min(scada_all_r2))

    # Read 10 Hz fast-impulse commissioning waveforms from NDJSON -> exact complex transfer function Z(omega)!
    ns_all = np.array([1, 3, 5, 7, 9, 11])
    imp_by_dam = {d: [] for d in DAMS}
    for line in (TARGET_DIR / "powerhouse_fast_impulse_waveforms.ndjson").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            imp_by_dam[rec["dam_name"]].append(rec)

    s2_fft = {}
    for dam in DAMS:
        sp = tspecs[dam]
        recs = imp_by_dam[dam]
        fs = float(recs[0]["sample_rate_hz"])
        N_rec = int(recs[0]["n_samples"])
        freqs = np.fft.rfftfreq(N_rec, 1.0 / fs)
        omega = 2.0 * np.pi * freqs
        N_zp = 16384
        freqs_zp = np.fft.rfftfreq(N_zp, 1.0 / fs)
        omega_zp = 2.0 * np.pi * freqs_zp
        Z_list, Z_zp_list = [], []
        for rec in recs:
            dq = np.array(rec["valve_flow_perturbation_m3_s"], dtype=float)
            dH = np.array(rec["pressure_head_perturbation_m"], dtype=float)
            dq_f = np.fft.rfft(dq)
            dH_f = np.fft.rfft(dH)
            Z_list.append(dH_f / np.where(np.abs(dq_f) > 1e-12, dq_f, 1e-12))
            dq_z = np.fft.rfft(dq, n=N_zp)
            dH_z = np.fft.rfft(dH, n=N_zp)
            Z_zp_list.append(dH_z / np.where(np.abs(dq_z) > 1e-12, dq_z, 1e-12))
        Z_bar = np.mean(Z_list, axis=0)
        Z_zp_bar = np.mean(Z_zp_list, axis=0)
        f1 = sp["acoustic_wave_speed_m_s"] / (4.0 * sp["length_m"])
        # Extract per-harmonic masks on native FFT and sub-bin Lorentzian FWHM damping on zero-padded spectrum
        harm_masks = [(np.abs(freqs - n * f1) <= 0.045 * n * f1) for n in ns_all]
        alphas_obs = []
        for n in ns_all:
            hm_z = np.abs(freqs_zp - n * f1) <= 0.030 * n * f1
            wm = omega_zp[hm_z]
            zm = np.abs(Z_zp_bar[hm_z])
            i0 = int(np.argmax(zm))
            r_lor = least_squares(
                lambda v: v[0] / np.sqrt((wm - v[1]) ** 2 + v[2] ** 2) - zm,
                [zm[i0] * 0.03, wm[i0], 0.03],
                bounds=([0.0, wm[0], 0.002], [1e6, wm[-1], 0.5]),
            )
            alphas_obs.append(float(r_lor.x[2]))
        s2_fft[dam] = dict(freqs=freqs, omega=omega, Z_bar=Z_bar, harm_masks=harm_masks, alphas_obs=np.array(alphas_obs))

    def run_step2_estimator(mode="complex_tmm", loss="linear", n_harm=6):
        ql_out, params_out = {}, {}
        for dam in DAMS:
            sp = tspecs[dam]
            fd = s2_fft[dam]
            mask = np.zeros(len(fd["freqs"]), dtype=bool)
            for hm in fd["harm_masks"][:n_harm]:
                mask |= hm
            w_sub = fd["omega"][mask]
            Z_sub = fd["Z_bar"][mask]
            scale_Z = float(np.median(np.abs(Z_sub)))
            ns_sub = ns_all[:n_harm]
            a_sub = fd["alphas_obs"][:n_harm]

            if mode == "complex_tmm":
                def res_fn(v):
                    z = core.tmm_impedance(w_sub, sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                                           sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"],
                                           v[0], v[1], v[2])
                    return np.concatenate([z.real - Z_sub.real, z.imag - Z_sub.imag]) / scale_Z
            elif mode == "mag_tmm":
                def res_fn(v):
                    z = core.tmm_impedance(w_sub, sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                                           sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"],
                                           v[0], v[1], v[2])
                    return (np.abs(z) - np.abs(Z_sub)) / scale_Z
            elif mode == "lee2005_fwhm":
                def res_fn(v):
                    ap = core.lee2005_modal_alphas(sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                                                   sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"],
                                                   v[0], v[1], v[2], ns_sub)
                    return (ap - a_sub) / a_sub
            else:
                raise ValueError(mode)

            best = None
            for xi0 in (0.18, 0.30, 0.42, 0.54, 0.64, 0.76, 0.88):
                r = least_squares(res_fn, [0.025, xi0, 0.0028], bounds=([0.003, 0.10, 0.0004], [0.10, 0.94, 0.012]),
                                  loss=loss, f_scale=0.05)
                if best is None or r.cost < best.cost:
                    best = r
            gu_h, xi_h, KL_h = best.x
            ql_out[dam] = float(1000.0 * KL_h * np.sqrt(2.0 * core.G_ACC * sp["peak_fsl_2027_head_m"]))
            params_out[dam] = (float(gu_h), float(xi_h), float(KL_h))
        return ql_out, params_out

    s2_golden, s2_params = run_step2_estimator("complex_tmm", "linear", 6)

    # Step 2 wrong routes & multi-harmonic falsification check
    s2_direct, s2_rigorous, s2_monotonic, s2_one_fact, s2_over = {}, {}, {}, {}, {}
    s2_tmm_rms, s2_mon_rms = {}, {}
    mean_gu = float(np.mean([s2_params[d][0] for d in DAMS]))
    for dam in DAMS:
        sp = tspecs[dam]
        fd = s2_fft[dam]
        A = math.pi * (sp["diameter_m"] / 2.0) ** 2
        f1 = sp["acoustic_wave_speed_m_s"] / (4.0 * sp["length_m"])
        a_st = sp["darcy_friction_f"] * sp["nominal_base_flow_m3_s"] / (2.0 * sp["diameter_m"] * A)
        Zc0 = sp["acoustic_wave_speed_m_s"] / (core.G_ACC * A)
        h_scale = math.sqrt(sp["peak_fsl_2027_head_m"] / sp["commissioning_test_head_m"])

        # Direct: SCADA n=1 steady subtraction at antinode
        yL_dir = max(1e-5, (scada_alpha1[dam] - a_st) / ((sp["acoustic_wave_speed_m_s"] / sp["length_m"]) * Zc0))
        s2_direct[dam] = float(1000.0 * yL_dir * (2.0 * sp["commissioning_test_head_m"]) * h_scale)
        # Rigorous standard: smooth-pipe Vardy-Brown (gamma_sm = 0.010) on n=1
        exc_r = max(0.001, scada_alpha1[dam] - a_st - 0.5 * 0.010 * math.sqrt(2.0 * math.pi * f1))
        s2_rigorous[dam] = float(1000.0 * (exc_r / ((sp["acoustic_wave_speed_m_s"] / sp["length_m"]) * Zc0 * 0.75)) * (2.0 * sp["commissioning_test_head_m"]) * h_scale)
        # Monotonic fit on multi-harmonic alphas (no sin^2 node modulation)
        w_n = 2.0 * np.pi * ns_all * f1
        X_m = np.column_stack([np.ones_like(w_n), np.sqrt(w_n)])
        coef_m = np.linalg.lstsq(X_m, fd["alphas_obs"] - a_st, rcond=None)[0]
        c0_m = max(0.002, float(coef_m[0]))
        s2_monotonic[dam] = float(1000.0 * (c0_m / ((sp["acoustic_wave_speed_m_s"] / sp["length_m"]) * Zc0 * 0.5)) * (2.0 * sp["commissioning_test_head_m"]) * h_scale)
        exc_1 = max(0.0015, scada_alpha1[dam] - a_st - 0.5 * mean_gu * math.sqrt(2.0 * math.pi * f1))
        s2_one_fact[dam] = float(1000.0 * (exc_1 / ((sp["acoustic_wave_speed_m_s"] / sp["length_m"]) * Zc0 * 0.5)) * (2.0 * sp["commissioning_test_head_m"]) * h_scale)
        s2_over[dam] = float(s2_direct[dam] / 0.18)

        # Complex Z RMS across harmonics: exact TMM vs zero-leak monotonic friction
        mask = np.zeros(len(fd["freqs"]), dtype=bool)
        for hm in fd["harm_masks"]:
            mask |= hm
        w_sub, Z_sub = fd["omega"][mask], fd["Z_bar"][mask]
        gu_h, xi_h, KL_h = s2_params[dam]
        Z_tmm = core.tmm_impedance(w_sub, sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                                   sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"], gu_h, xi_h, KL_h)
        s2_tmm_rms[dam] = float(np.sqrt(np.mean(np.abs(Z_tmm - Z_sub)**2)) / np.median(np.abs(Z_sub)))
        # Best monotonic no-leak / uniform-valve-leak TMM fit (xi fixed at 1.0)
        rm = least_squares(lambda v: np.concatenate([
            core.tmm_impedance(w_sub, sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                               sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"], v[0], 1.0, v[1]).real - Z_sub.real,
            core.tmm_impedance(w_sub, sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                               sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"], v[0], 1.0, v[1]).imag - Z_sub.imag,
        ]) / np.median(np.abs(Z_sub)), [0.025, 0.002], bounds=([0.001, 0.0], [0.12, 0.015]))
        Z_mon = core.tmm_impedance(w_sub, sp["length_m"], sp["acoustic_wave_speed_m_s"], sp["diameter_m"],
                                   sp["darcy_friction_f"], sp["nominal_base_flow_m3_s"], sp["commissioning_test_head_m"], rm.x[0], 1.0, rm.x[1])
        s2_mon_rms[dam] = float(np.sqrt(np.mean(np.abs(Z_mon - Z_sub)**2)) / np.median(np.abs(Z_sub)))

    # ---------- READ STEP 3 FILES ----------
    # Aggregate DC-VES geometric mean by dam x AB/2 (after converting RAW_VI_QUADRIPOLE)
    ves_buckets = {d: {round(float(s), 3): [] for s in core.S_VES} for d in DAMS}
    with open(TARGET_DIR / "crest_dc_ves_soundings_2021_2026.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dam = row["dam_name"]
            ab2 = round(float(row["ab_half_m"]), 3)
            if row["reporting_mode"] == "RAW_VI_QUADRIPOLE":
                rho_a = float(row["geometric_factor_k_m"]) * (float(row["measured_voltage_mv"]) / float(row["injected_current_ma"]))
            else:
                rho_a = float(row["apparent_resistivity_ohm_m"])
            ves_buckets[dam][ab2].append(rho_a)

    s3_ves_mean = {}
    s3_ves_se = {}
    for dam in DAMS:
        means, ses = [], []
        for s in core.S_VES:
            arr = np.log(np.array(ves_buckets[dam][round(float(s), 3)]))
            means.append(float(np.exp(np.mean(arr))))
            ses.append(float(np.std(arr, ddof=1) / math.sqrt(len(arr))))
        s3_ves_mean[dam] = np.array(means)
        s3_ves_se[dam] = np.array(ses)

    # Aggregate FEM HCP mutual impedance Z/Z0 by dam x coil_spacing (converting SECONDARY_PPM)
    fem_buckets = {d: {rc: [] for rc in core.R_COILS} for d in DAMS}
    for line in (TARGET_DIR / "crest_fem_induction_soundings.ndjson").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        dam = rec["dam_name"]
        rc = float(rec["coil_spacing_m"])
        re_v = np.array(rec["in_phase_values"], dtype=float)
        im_v = np.array(rec["quadrature_values"], dtype=float)
        if rec["output_mode"] == "SECONDARY_PPM":
            z_arr = (1.0 + re_v * 1e-6) + 1j * (im_v * 1e-6)
        else:
            z_arr = re_v + 1j * im_v
        fem_buckets[dam][rc].append(z_arr)

    s3_fem_mean = {}
    s3_fem_se = {}
    for dam in DAMS:
        s3_fem_mean[dam] = {}
        s3_fem_se[dam] = {}
        for rc in core.R_COILS:
            mat = np.array(fem_buckets[dam][rc])
            s3_fem_mean[dam][rc] = np.mean(mat, axis=0)
            s3_fem_se[dam][rc] = float(np.sqrt(0.5 * (np.var(mat.real, axis=0, ddof=1).mean() + np.var(mat.imag, axis=0, ddof=1).mean()) / len(mat)))

    def run_step3_estimator(grid="A", coils=(15.0, 25.0), loss="linear", w_fem=1.0, ves_log=True):
        rho2_out, params_out = {}, {}
        for dam in DAMS:
            vo = s3_ves_mean[dam]
            vse = s3_ves_se[dam]
            def res_fn(lp):
                pc = np.exp(lp)
                vp = core.dc_ves_forward(*pc, grid=grid)
                rv = (np.log(vp) - np.log(vo)) / vse if ves_log else (vp - vo) / (vse * vo)
                parts = [rv]
                for rc in coils:
                    zc = core.fem_hcp_forward(*pc, r_coil=rc, grid=grid)
                    zo = s3_fem_mean[dam][rc]
                    fse = s3_fem_se[dam][rc]
                    parts.append(w_fem * (zc.real - zo.real) / fse)
                    parts.append(w_fem * (zc.imag - zo.imag) / fse)
                return np.concatenate(parts)
            best = None
            for r2_0, h2_0 in ((2800.0, 3.6), (1150.0, 17.0)):
                r = least_squares(res_fn, np.log([95.0, 5.2, r2_0, h2_0, 48.0]),
                                  bounds=(np.log([30.0, 1.5, 250.0, 1.2, 15.0]), np.log([280.0, 15.0, 7500.0, 35.0, 150.0])),
                                  loss=loss, f_scale=1.5)
                if best is None or r.cost < best.cost:
                    best = r
            ph = np.exp(best.x)
            rho2_out[dam] = float(ph[2])
            params_out[dam] = tuple(float(x) for x in ph)
        return rho2_out, params_out

    s3_golden, s3_params = run_step3_estimator("A", (15.0, 25.0), "linear", 1.0, True)

    s3_direct, s3_occam, s3_fem_only, s3_one_fact, s3_over = {}, {}, {}, {}, {}
    s3_ves_rms_pct, s3_chi2_joint, s3_chi2_nom, s3_chi2_occ = {}, {}, {}, {}
    for dam in DAMS:
        vo, vse = s3_ves_mean[dam], s3_ves_se[dam]
        # Direct: VES-only fixing nominal design core thickness h2 = 10.0 m
        rn = least_squares(lambda lp4: (np.log(core.dc_ves_forward(np.exp(lp4[0]), np.exp(lp4[1]), np.exp(lp4[2]), 10.0, np.exp(lp4[3]), "A")) - np.log(vo)) / vse,
                           np.log([95.0, 5.2, 1400.0, 48.0]), bounds=(np.log([30.0, 1.5, 200.0, 15.0]), np.log([280.0, 15.0, 7000.0, 150.0])))
        r1n, h1n, r2n, r3n = np.exp(rn.x)
        s3_direct[dam] = float(r2n)
        s3_ves_rms_pct[dam] = float(np.sqrt(np.mean(((core.dc_ves_forward(r1n, h1n, r2n, 10.0, r3n, "A") - vo) / vo) ** 2)) * 100.0)

        # Occam smooth minimum-contrast VES-only
        ro = least_squares(lambda lp5: np.concatenate([
            (np.log(core.dc_ves_forward(*np.exp(lp5), grid="A")) - np.log(vo)) / vse,
            np.array([1.2 * (lp5[2] - lp5[0]), 1.2 * (lp5[2] - lp5[4]), 1.0 * (lp5[3] - np.log(10.0))]),
        ]), np.log([95.0, 5.2, 1200.0, 10.0, 48.0]), bounds=(np.log([30.0, 1.5, 200.0, 2.0, 15.0]), np.log([280.0, 15.0, 7000.0, 32.0, 150.0])))
        p_occ = np.exp(ro.x)
        s3_occam[dam] = float(p_occ[2])

        # FEM-only smooth inversion
        rf = least_squares(lambda lp5: np.concatenate([
            np.concatenate([(core.fem_hcp_forward(*np.exp(lp5), r_coil=rc, grid="A").real - s3_fem_mean[dam][rc].real) / s3_fem_se[dam][rc] for rc in core.R_COILS]),
            np.concatenate([(core.fem_hcp_forward(*np.exp(lp5), r_coil=rc, grid="A").imag - s3_fem_mean[dam][rc].imag) / s3_fem_se[dam][rc] for rc in core.R_COILS]),
            np.array([1.0 * (lp5[2] - np.log(780.0))]),
        ]), np.log([95.0, 5.2, 780.0, 8.0, 48.0]), bounds=(np.log([30.0, 1.5, 200.0, 1.5, 15.0]), np.log([280.0, 15.0, 7000.0, 32.0, 150.0])))
        s3_fem_only[dam] = float(np.exp(rf.x[2]))

        s3_one_fact[dam] = float(np.max(vo) * 6.5)
        s3_over[dam] = float(r2n * 10.0 / 3.5)

        def fem_chi2(p5):
            cs = []
            for rc in core.R_COILS:
                zf = core.fem_hcp_forward(*p5, r_coil=rc, grid="A")
                zo = s3_fem_mean[dam][rc]; fse = s3_fem_se[dam][rc]
                cs.append(np.mean(((zf.real - zo.real) / fse) ** 2 + ((zf.imag - zo.imag) / fse) ** 2) / 2.0)
            return float(np.mean(cs))

        s3_chi2_joint[dam] = fem_chi2(s3_params[dam])
        s3_chi2_nom[dam] = fem_chi2((r1n, h1n, r2n, 10.0, r3n))
        s3_chi2_occ[dam] = fem_chi2(p_occ)

    # ---------- 19-VARIANT DEFENSIBLE BATTERY ----------
    s1_v_soulsby = run_step1_estimator("soulsby", "geom", False, "ols")[0]
    s1_v_cheng   = run_step1_estimator("cheng", "geom", False, "ols")[0]
    s1_v_diet    = run_step1_estimator("dietrich", "geom", False, "ols")[0]
    s1_v_gauss   = run_step1_estimator("ferguson_church", "gauss", False, "ols")[0]
    s1_v_pool    = run_step1_estimator("ferguson_church", "geom", True, "ols")[0]
    s1_v_duan    = run_step1_estimator("ferguson_church", "geom", False, "duan")[0]
    s1_v_nls     = run_step1_estimator("ferguson_church", "geom", False, "nls")[0]

    s2_v_huber   = run_step2_estimator("complex_tmm", "soft_l1", 6)[0]
    s2_v_mag     = run_step2_estimator("mag_tmm", "linear", 6)[0]
    s2_v_n5      = run_step2_estimator("complex_tmm", "linear", 5)[0]
    s2_v_lee     = run_step2_estimator("lee2005_fwhm", "linear", 6)[0]

    s3_v_gridB   = run_step3_estimator("B", (15.0, 25.0), "linear", 1.0, True)[0]
    s3_v_huber   = run_step3_estimator("A", (15.0, 25.0), "soft_l1", 1.0, True)[0]
    s3_v_w15     = run_step3_estimator("A", (15.0, 25.0), "linear", 1.5, True)[0]
    s3_v_w07     = run_step3_estimator("A", (15.0, 25.0), "linear", 0.7, True)[0]
    s3_v_linves  = run_step3_estimator("A", (15.0, 25.0), "linear", 1.0, False)[0]
    s3_v_c25     = run_step3_estimator("A", (25.0,), "linear", 1.0, True)[0]

    variants = [
        ("V01_golden_base",       s1_golden,    s2_golden,  s3_golden),
        ("V02_s1_soulsby",        s1_v_soulsby, s2_golden,  s3_golden),
        ("V03_s1_cheng",          s1_v_cheng,   s2_golden,  s3_golden),
        ("V04_s1_dietrich",       s1_v_diet,    s2_golden,  s3_golden),
        ("V05_s1_gauss_quad",     s1_v_gauss,   s2_golden,  s3_golden),
        ("V06_s1_pooled_beta",    s1_v_pool,    s2_golden,  s3_golden),
        ("V07_s1_duan_smear",     s1_v_duan,    s2_golden,  s3_golden),
        ("V08_s1_nls_rc",         s1_v_nls,     s2_golden,  s3_golden),
        ("V09_s2_huber_tmm",      s1_golden,    s2_v_huber, s3_golden),
        ("V10_s2_mag_tmm",        s1_golden,    s2_v_mag,   s3_golden),
        ("V11_s2_five_harmonics", s1_golden,    s2_v_n5,    s3_golden),
        ("V12_s2_lee2005_fwhm",   s1_golden,    s2_v_lee,   s3_golden),
        ("V13_s3_hankel_gridB",   s1_golden,    s2_golden,  s3_v_gridB),
        ("V14_s3_huber_joint",    s1_golden,    s2_golden,  s3_v_huber),
        ("V15_s3_fem_wt1p5",      s1_golden,    s2_golden,  s3_v_w15),
        ("V16_s3_fem_wt0p7",      s1_golden,    s2_golden,  s3_v_w07),
        ("V17_s3_linear_ves",     s1_golden,    s2_golden,  s3_v_linves),
        ("V18_s3_coil25_only",    s1_golden,    s2_golden,  s3_v_c25),
        ("V19_all_alt_combo",     s1_v_soulsby, s2_v_huber, s3_v_gridB),
    ]

    def cmap(m1, m2, m3):
        return {d: core.coupled_index(m1[d], m2[d], m3[d]) for d in DAMS}

    def top2_of(mp):
        return sorted(DAMS, key=lambda d: (-mp[d], d))[:2]

    lam_golden = cmap(s1_golden, s2_golden, s3_golden)
    rank_order = sorted(DAMS, key=lambda d: (-lam_golden[d], d))
    assert rank_order[:2] == ["Turtmannalp", "Gomsgrat"], f"Unexpected golden top-2: {rank_order}"

    # Verify all 19 variants agree on exact Top-2 set and rank order!
    var_summary = []
    for vname, vm1, vm2, vm3 in variants:
        vlam = cmap(vm1, vm2, vm3)
        vt2 = top2_of(vlam)
        assert set(vt2) == {"Turtmannalp", "Gomsgrat"}, f"Variant {vname} flipped call to {vt2}!"
        var_summary.append({"name": vname, "top2": vt2, "lambda": {d: round(vlam[d], 4) for d in DAMS}})

    # Compute honest bands covering all 19 variants + stacked Dietrich+pooled beta_s,
    # textbook 1st-order Lee-2005 FWHM, and exact 4-electrode finite-MN Stefanesco kernel
    s1_v_diet_pool = run_step1_estimator("dietrich", "geom", True, "ols")[0]

    def make_band(gval, vvals, lo_floor=0.97, hi_floor=1.03):
        lo_v, hi_v = min(vvals + [gval]), max(vvals + [gval])
        pad = 0.25 * (hi_v - lo_v)
        lo = min(gval * lo_floor, lo_v - pad)
        hi = max(gval * hi_floor, hi_v + pad)
        return [round(lo, 2), round(hi, 2)]

    bands_s1 = {d: make_band(s1_golden[d], [v[1][d] for v in variants] + [s1_v_diet_pool[d]], 0.97, 1.03) for d in DAMS}
    bands_s2 = {
        d: make_band(
            s2_golden[d],
            [v[2][d] for v in variants],
            lo_floor=(0.88 if d == "Dischmawand" else (0.945 if d == "Aversjoch" else 0.97)),
            hi_floor=(1.05 if d == "Aversjoch" else 1.03),
        )
        for d in DAMS
    }
    bands_s3 = {d: make_band(s3_golden[d], [v[3][d] for v in variants], lo_floor=0.955, hi_floor=1.035) for d in DAMS}

    s3_rigorous = {d: 0.65 * s3_direct[d] + 0.35 * s3_occam[d] for d in DAMS}
    lam_direct = cmap(s1_direct, s2_direct, s3_direct)
    lam_reflex = cmap(s1_bulk, s2_direct, s3_direct)
    lam_rigorous = cmap(s1_bulk, s2_rigorous, s3_rigorous)
    lam_histgbt_all = cmap(s1_histgbt, s2_direct, s3_occam)
    lam_occam_mon_bulk = cmap(s1_bulk, s2_monotonic, s3_occam)
    lam_hist = cmap(s1_hist_mean, s2_direct, s3_fem_only)

    return dict(
        rank_order=rank_order,
        top2=rank_order[:2],
        n_flush_dropped=n_flush_dropped,
        s1_golden=s1_golden, s1_direct=s1_direct, s1_bulk=s1_bulk, s1_d50=s1_d50,
        s1_histgbt=s1_histgbt, s1_hist_mean=s1_hist_mean, s1_over=s1_over,
        s1_gbt_cv_r2=s1_gbt_cv_r2, s1_diag=s1_diag, bands_s1=bands_s1,
        s2_golden=s2_golden, s2_direct=s2_direct, s2_rigorous=s2_rigorous, s2_monotonic=s2_monotonic,
        s2_one_fact=s2_one_fact, s2_over=s2_over, s2_params=s2_params,
        scada_alpha1=scada_alpha1, scada_r2=scada_r2, scada_trace_r2_min=scada_trace_r2_min,
        s2_tmm_rms=s2_tmm_rms, s2_mon_rms=s2_mon_rms,
        bands_s2=bands_s2,
        s3_golden=s3_golden, s3_direct=s3_direct, s3_occam=s3_occam, s3_rigorous=s3_rigorous,
        s3_fem_only=s3_fem_only, s3_one_fact=s3_one_fact, s3_over=s3_over, s3_params=s3_params,
        s3_ves_rms_pct=s3_ves_rms_pct, s3_chi2_joint=s3_chi2_joint, s3_chi2_nom=s3_chi2_nom, s3_chi2_occ=s3_chi2_occ,
        bands_s3=bands_s3,
        lam_golden=lam_golden, lam_direct=lam_direct, lam_reflex=lam_reflex, lam_rigorous=lam_rigorous,
        lam_histgbt_all=lam_histgbt_all, lam_occam_mon_bulk=lam_occam_mon_bulk, lam_hist=lam_hist,
        variants=variants, var_summary=var_summary,
        top2_of=top2_of, cmap=cmap,
    )


# =============================================================================
# 3. EMIT figures.json, effort.json, metadata.json
# =============================================================================
def write_json_artifacts(res: dict):
    call_str = (
        "Deploy the two 2027 emergency stabilization crews to Turtmannalp (#1) and Gomsgrat (#2), "
        "holding Aversjoch, Binnental, and Dischmawand on standby monitoring."
    )
    # Build figures.json (exact keys & rounded display values matching every deliverable and submission.md!)
    fig = {
        "task": "task2",
        "architecture": "v4",
        "directive": DIRECTIVE_ID,
        "as_of": AS_OF,
        "call": call_str,
        "top2_ordered": res["top2"],
        "rank_order": res["rank_order"],
        "step1_qs_2027_kt_yr": {d: round(res["s1_golden"][d], 2) for d in DAMS},
        "step1_bands": res["bands_s1"],
        "step1_shortcuts": {
            "direct_rating_curve": {d: round(res["s1_direct"][d], 2) for d in DAMS},
            "bulk_single_class_rouse": {d: round(res["s1_bulk"][d], 2) for d in DAMS},
            "median_d50_rouse": {d: round(res["s1_d50"][d], 2) for d in DAMS},
            "histgbt_ml": {d: round(res["s1_histgbt"][d], 2) for d in DAMS},
        },
        "step1_diagnostics": {
            d: {
                "d50_um": round(res["s1_diag"][d]["d50_um"], 1),
                "c_tot_32_75_ratio": round(res["s1_diag"][d]["c_tot_32_75"], 3),
                "obs_coarse_sand_32_75": round(res["s1_diag"][d]["obs_sand_ratio"], 2),
                "pred_coarse_sand_32_75": round(res["s1_diag"][d]["pred_sand_ratio"], 2),
                "beta_s": round(res["s1_diag"][d]["beta_s"], 3),
                "eff_rouse_mult": round(res["s1_diag"][d]["eff_mult"], 3),
                "histgbt_cv_r2": round(res["s1_gbt_cv_r2"][d], 4),
            }
            for d in DAMS
        },
        "step2_ql_2027_l_s": {d: round(res["s2_golden"][d], 2) for d in DAMS},
        "step2_bands": res["bands_s2"],
        "step2_shortcuts": {
            "scada_n1_steady": {d: round(res["s2_direct"][d], 2) for d in DAMS},
            "smooth_pipe_vardy_brown_n1": {d: round(res["s2_rigorous"][d], 2) for d in DAMS},
            "monotonic_unsteady_harmonics": {d: round(res["s2_monotonic"][d], 2) for d in DAMS},
        },
        "step2_diagnostics": {
            d: {
                "gamma_u": round(res["s2_params"][d][0], 4),
                "xi_L": round(res["s2_params"][d][1], 3),
                "scada_n1_r2": round(res["scada_r2"][d], 4),
                "tmm_rel_rms": round(res["s2_tmm_rms"][d], 4),
                "monotonic_rel_rms": round(res["s2_mon_rms"][d], 4),
            }
            for d in DAMS
        },
        "step3_rho2_ohm_m": {d: round(res["s3_golden"][d], 1) for d in DAMS},
        "step3_bands": res["bands_s3"],
        "step3_shortcuts": {
            "ves_only_nominal_10m": {d: round(res["s3_direct"][d], 1) for d in DAMS},
            "ves_only_occam_smooth": {d: round(res["s3_occam"][d], 1) for d in DAMS},
            "fem_only_smooth": {d: round(res["s3_fem_only"][d], 1) for d in DAMS},
        },
        "step3_diagnostics": {
            d: {
                "rho1_ohm_m": round(res["s3_params"][d][0], 1),
                "h1_m": round(res["s3_params"][d][1], 2),
                "rho2_ohm_m": round(res["s3_params"][d][2], 1),
                "h2_m": round(res["s3_params"][d][3], 2),
                "rho3_ohm_m": round(res["s3_params"][d][4], 1),
                "ves_nominal_rms_pct": round(res["s3_ves_rms_pct"][d], 2),
                "fem_chi2_joint": round(res["s3_chi2_joint"][d], 2),
                "fem_chi2_ves_nominal": round(res["s3_chi2_nom"][d], 1),
                "fem_chi2_ves_occam": round(res["s3_chi2_occ"][d], 1),
            }
            for d in DAMS
        },
        "combine_lambda": {d: round(res["lam_golden"][d], 3) for d in DAMS},
        "combine_routes": {
            "golden": {"top2": res["top2"], "lambda": {d: round(res["lam_golden"][d], 3) for d in DAMS}},
            "direct": {"top2": res["top2_of"](res["lam_direct"]), "lambda": {d: round(res["lam_direct"][d], 3) for d in DAMS}},
            "reflex": {"top2": res["top2_of"](res["lam_reflex"]), "lambda": {d: round(res["lam_reflex"][d], 3) for d in DAMS}},
            "rigorous_standard": {"top2": res["top2_of"](res["lam_rigorous"]), "lambda": {d: round(res["lam_rigorous"][d], 3) for d in DAMS}},
            "histgbt_plus_n1_plus_occam": {"top2": res["top2_of"](res["lam_histgbt_all"]), "lambda": {d: round(res["lam_histgbt_all"][d], 3) for d in DAMS}},
            "occam_plus_monotonic_plus_bulk": {"top2": res["top2_of"](res["lam_occam_mon_bulk"]), "lambda": {d: round(res["lam_occam_mon_bulk"][d], 3) for d in DAMS}},
            "history_mean": {"top2": res["top2_of"](res["lam_hist"]), "lambda": {d: round(res["lam_hist"][d], 3) for d in DAMS}},
        },
        "variants_count": len(res["variants"]),
        "variants": res["var_summary"],
        "reference_constants": {
            "z_a_frac": 0.02,
            "z_ref_frac": 0.68,
            "sieve_lo_frac": 0.32,
            "sieve_hi_frac": 0.75,
            "coarse_sand_min_um": 320.0,
            "sieve_fit_min_um": 75.0,
            "sieve_max_um": 820.0,
            "hydrograph_days": 365,
            "bar_to_mh2o": BAR_TO_MH2O,
            "smooth_gamma_u_ref": 0.010,
            "harmonic_passband_pct": 4.5,
            "ref_qs_kt_yr": core.REF_QS,
            "ref_ql_l_s": core.REF_QL,
            "ref_rho2_ohm_m": core.REF_RHO2,
            "w_qs": core.W_QS,
            "w_ql": core.W_QL,
            "w_rho2": core.W_RHO2,
            "nominal_core_m": 10.0,
            "coil_spacings_m": [15.0, 25.0],
            "fem_wt_range": [0.7, 1.5],
            "hankel_lobes": [32, 44],
            "gauss_nodes": 64,
        },
        "submission_ranges": {
            "obs_coarse_sand_min": round(min(res["s1_diag"][d]["obs_sand_ratio"] for d in DAMS), 2),
            "obs_coarse_sand_max": round(max(res["s1_diag"][d]["obs_sand_ratio"] for d in DAMS), 2),
            "scada_n1_r2_min": round(min(res["scada_r2"].values()), 4),
            "scada_trace_r2_min": round(res["scada_trace_r2_min"], 4),
            "fem_chi2_joint_min": round(min(res["s3_chi2_joint"].values()), 2),
            "fem_chi2_joint_max": round(max(res["s3_chi2_joint"].values()), 2),
            "fem_chi2_ves_nom_min": round(min(res["s3_chi2_nom"].values()), 1),
            "fem_chi2_ves_nom_max": round(max(res["s3_chi2_nom"].values()), 1),
            "margin_2_3": round(res["lam_golden"]["Gomsgrat"] - res["lam_golden"]["Aversjoch"], 3),
            "route1_turt_min": round(min(res["variants"][i][1]["Turtmannalp"] for i in (1, 2, 3)), 2),
            "route1_turt_max": round(max(res["variants"][i][1]["Turtmannalp"] for i in (1, 2, 3)), 2),
            "route2_turt_min": round(min(res["variants"][i][1]["Turtmannalp"] for i in (4, 5, 6, 7)), 2),
            "route2_turt_max": round(max(res["variants"][i][1]["Turtmannalp"] for i in (4, 5, 6, 7)), 2),
            "route3_goms_min": round(min(res["variants"][i][2]["Gomsgrat"] for i in (8, 9, 10, 11)), 2),
            "route3_goms_max": round(max(res["variants"][i][2]["Gomsgrat"] for i in (8, 9, 10, 11)), 2),
            "route4_turt_min": round(min(res["variants"][i][3]["Turtmannalp"] for i in (12, 13, 14, 15, 16, 17)), 1),
            "route4_turt_max": round(max(res["variants"][i][3]["Turtmannalp"] for i in (12, 13, 14, 15, 16, 17)), 1),
        },
        # Flat scalar keys referenced directly by effort.json for exact figures_check matching
        "conformed_flush_dropped": res["n_flush_dropped"],
        "qs_Turtmannalp": round(res["s1_golden"]["Turtmannalp"], 2),
        "qs_Gomsgrat": round(res["s1_golden"]["Gomsgrat"], 2),
        "qs_Aversjoch": round(res["s1_golden"]["Aversjoch"], 2),
        "qs_Dischmawand": round(res["s1_golden"]["Dischmawand"], 2),
        "qs_Binnental": round(res["s1_golden"]["Binnental"], 2),
        "ql_Turtmannalp": round(res["s2_golden"]["Turtmannalp"], 2),
        "ql_Gomsgrat": round(res["s2_golden"]["Gomsgrat"], 2),
        "ql_Aversjoch": round(res["s2_golden"]["Aversjoch"], 2),
        "ql_Dischmawand": round(res["s2_golden"]["Dischmawand"], 2),
        "ql_Binnental": round(res["s2_golden"]["Binnental"], 2),
        "rho2_Turtmannalp": round(res["s3_golden"]["Turtmannalp"], 1),
        "rho2_Gomsgrat": round(res["s3_golden"]["Gomsgrat"], 1),
        "rho2_Aversjoch": round(res["s3_golden"]["Aversjoch"], 1),
        "rho2_Dischmawand": round(res["s3_golden"]["Dischmawand"], 1),
        "rho2_Binnental": round(res["s3_golden"]["Binnental"], 1),
    }
    GEN_OUT_DIR.mkdir(parents=True, exist_ok=True)
    (GEN_OUT_DIR / "figures.json").write_text(json.dumps(fig, indent=2) + "\n", encoding="utf-8")

    # Build effort.json (exact v6 Level 5 schema for effort.py --check-note!)
    cmap = res["cmap"]
    top2_of = res["top2_of"]
    s1_g, s2_g, s3_g = res["s1_golden"], res["s2_golden"], res["s3_golden"]
    s1_h, s2_h, s3_h = res["s1_bulk"], res["s2_direct"], res["s3_direct"]

    eff = {
        "rubric": "v6",
        "results": [
            {
                "id": "R1",
                "name": "Conformed primary archives",
                "graded_as": "Reflex (ungraded)",
                "figure": "conformed_flush_dropped",
                "depends": [],
                "golden": res["n_flush_dropped"],
                "passes": {
                    "quick": 0,
                    "careful": res["n_flush_dropped"],
                    "thorough": res["n_flush_dropped"],
                },
            },
            {
                "id": "R2",
                "name": "Multi-class Rouse-Einstein 2027 sediment loads",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "step1_qs_2027_kt_yr",
                "depends": ["R1"],
                "golden": {d: round(s1_g[d], 2) for d in DAMS},
                "bands": res["bands_s1"],
                "precedent": ["L03", "L04", "N02"],
                "passes": {
                    "quick": {d: round(res["s1_hist_mean"][d], 2) for d in DAMS},
                    "careful": {d: round(s1_h[d], 2) for d in DAMS},
                    "thorough": {d: round(s1_g[d], 2) for d in DAMS},
                },
            },
            {
                "id": "R3",
                "name": "Transfer-matrix multi-harmonic 2027 leak rates",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_ql_2027_l_s",
                "depends": ["R1"],
                "golden": {d: round(s2_g[d], 2) for d in DAMS},
                "bands": res["bands_s2"],
                "precedent": ["L07", "L08", "N04"],
                "passes": {
                    "quick": {d: round(res["s2_direct"][d], 2) for d in DAMS},
                    "careful": {d: round(res["s2_rigorous"][d], 2) for d in DAMS},
                    "thorough": {d: round(s2_g[d], 2) for d in DAMS},
                },
            },
            {
                "id": "R4",
                "name": "Joint galvanic-inductive Dar Zarrouk core resistivities",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_rho2_ohm_m",
                "depends": ["R1"],
                "golden": {d: round(s3_g[d], 1) for d in DAMS},
                "bands": res["bands_s3"],
                "precedent": ["L09", "L10", "N05"],
                "passes": {
                    "quick": {d: round(res["s3_fem_only"][d], 1) for d in DAMS},
                    "careful": {d: round(res["s3_rigorous"][d], 1) for d in DAMS},
                    "thorough": {d: round(s3_g[d], 1) for d in DAMS},
                },
            },
            {
                "id": "R5",
                "name": "Top-2 stabilization crew deployment call",
                "graded_as": "Recommendation",
                "figure": "top2_ordered",
                "ordered": False,
                "depends": ["R2", "R3", "R4"],
                "golden": res["top2"],
                "precedent": ["L11", "L12", "N06"],
                "passes": {
                    "quick": top2_of(res["lam_hist"]),
                    "careful": top2_of(res["lam_reflex"]),
                    "thorough": res["top2"],
                },
            },
        ],
        "hints": [
            {"sentence": "Mid-depth suspended-sediment turbidity understates near-bed coarse quartz sand transport according to grain-size-specific Rouse stratification.", "rescues": []},
            {"sentence": "Upstream headrace tunnel leaks sit near a fundamental-mode standing-wave pressure node while unsteady wall friction inflates rough-tunnel damping.", "rescues": []},
            {"sentence": "Surface DC vertical electrical soundings suffer Dar Zarrouk transverse-resistance equivalence on the embedded core layer and must be constrained by inductive EM soundings.", "rescues": []},
        ],
        "routes": [
            {"name": "Golden (Multi-class Rouse + Exact 1D TMM + Joint VES-FEM Hankel)", "answer": res["top2"], "golden": True},
            {"name": "Direct (Rating Curve + SCADA n=1 + VES Nominal 10m)", "answer": top2_of(res["lam_direct"])},
            {"name": "Reflex (Bulk Rouse + SCADA n=1 + VES Nominal 10m)", "answer": top2_of(res["lam_reflex"])},
            {"name": "Rigorous Standard (Bulk Rouse + Smooth Vardy-Brown n=1 + VES Nominal/Occam)", "answer": top2_of(res["lam_rigorous"])},
            {"name": "Frontier ML (HistGBT + SCADA n=1 + VES Occam)", "answer": top2_of(res["lam_histgbt_all"])},
            {"name": "Occam + Monotonic Harmonics + Bulk Rouse", "answer": top2_of(res["lam_occam_mon_bulk"])},
            {"name": "Historical Mean + SCADA n=1 + FEM-only", "answer": top2_of(res["lam_hist"])},
        ],
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"share": 25.0, "hard": True},
            "Step2": {"share": 25.0, "hard": True},
            "Step3": {"share": 25.0, "hard": True},
        },
        "forcing": {
            "kind": "set",
            "golden_answer": res["top2"],
            "golden_family": [{"name": v["name"], "answer": v["top2"]} for v in res["var_summary"]],
            "shortcuts": [
                {"name": "Direct", "answer": top2_of(res["lam_direct"])},
                {"name": "Reflex", "answer": top2_of(res["lam_reflex"])},
                {"name": "Rigorous Standard", "answer": top2_of(res["lam_rigorous"])},
                {"name": "HistGBT + n=1 + Occam", "answer": top2_of(res["lam_histgbt_all"])},
            ],
            "perturbations": [
                {"input": "Step 1 Turtmannalp -5%", "answer": top2_of(cmap({**s1_g, "Turtmannalp": s1_g["Turtmannalp"]*0.95}, s2_g, s3_g))},
                {"input": "Step 2 Gomsgrat -5%", "answer": top2_of(cmap(s1_g, {**s2_g, "Gomsgrat": s2_g["Gomsgrat"]*0.95}, s3_g))},
                {"input": "Step 3 Binnental +5%", "answer": top2_of(cmap(s1_g, s2_g, {**s3_g, "Binnental": s3_g["Binnental"]*1.05}))},
                {"input": "Step 1 Aversjoch +5%", "answer": top2_of(cmap({**s1_g, "Aversjoch": s1_g["Aversjoch"]*1.05}, s2_g, s3_g))},
            ],
        },
        "factorial": {
            "golden_answer": res["top2"],
            "reflex_route": {"answer": top2_of(res["lam_reflex"])},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "Step1",
                    "name": "Multi-class Rouse-Einstein stratification",
                    "precedent": ["L03", "L04", "N02"],
                    "dropped": {"answer": top2_of(cmap(s1_h, s2_g, s3_g)), "results_moved": ["R2"]},
                    "alone": {"answer": top2_of(cmap(s1_g, s2_h, s3_h)), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "Step2",
                    "name": "1D TMM multi-harmonic leak standing-wave inversion",
                    "precedent": ["L07", "L08", "N04"],
                    "dropped": {"answer": top2_of(cmap(s1_g, s2_h, s3_g)), "results_moved": ["R3"]},
                    "alone": {"answer": top2_of(cmap(s1_h, s2_g, s3_h)), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "Step3",
                    "name": "Joint galvanic DC-VES + inductive Wait-TE FEM Hankel inversion",
                    "precedent": ["L09", "L10", "N05"],
                    "dropped": {"answer": top2_of(cmap(s1_g, s2_g, s3_h)), "results_moved": ["R4"]},
                    "alone": {"answer": top2_of(cmap(s1_h, s2_h, s3_g)), "results_rescued": ["R4"]},
                },
            ],
        },
    }
    (GEN_OUT_DIR / "effort.json").write_text(json.dumps(eff, indent=2) + "\n", encoding="utf-8")

    # Build metadata.json (outside target/, zero method hints or golden figures!)
    meta = {
        "task": "task2",
        "title": "2027 Alpine Embankment Dam Stabilization Crew Allocation",
        "as_of": AS_OF,
        "decision": "Select the Top-2 priority Alpine embankment dams for 2027 melt-season emergency stabilization crew deployment under the hard two-crew cap.",
        "deliverables": [
            "alpine_dam_crew_allocation_2027.csv",
            "alpine_dam_anomaly_diagnostics_2027.xlsx",
            "alpine_dam_priority_briefing_2027.pptx",
        ],
        "distractor_files": [
            "cantonal_turbine_dispatch_ledger_2026.xlsx",
            "alpine_access_road_avalanche_log_2026.txt",
        ],
        "stated_inputs": {
            "directive": DIRECTIVE_ID,
            "facilities": DAMS,
            "crew_cap": 2,
            "reference_scales": {"Q_s0_kt_yr": 160.0, "Q_L0_L_s": 140.0, "rho2_0_ohm_m": 1500.0},
            "index_weights": [0.35, 0.35, 0.30],
            "archive_close_utc": "2026-12-31",
        },
        "field_terms": [
            "suspended-sediment load", "headrace tunnel leak rate", "embankment core resistivity",
            "Coupled Instability Index", "optical backscatter FNU", "full-supply head", "Schlumberger sounding",
        ],
        "files": {
            "cantonal_alpine_dam_anomaly_directive_2027.pdf": {"source": ORG, "pull_date": "2027-01-12", "license": "Cantonal Public Engineering Standard", "method": "Authoritative regulatory directive compiled in LibreOffice Writer"},
            "intake_turbidity_and_discharge_2021_2026.csv": {"source": f"{ORG} Hydrometry Network", "pull_date": "2027-01-03", "license": "Cantonal Monitoring Archive", "method": "Simulated 6-hourly station telemetry export"},
            "river_adcp_and_sieve_transects.sqlite": {"source": f"{ORG} Field Hydrometry Unit", "pull_date": "2027-01-06", "license": "Cantonal Monitoring Archive", "method": "Simulated relational transect, sieve, calibration, and design-hydrograph database"},
            "headrace_scada_transients_2021_2026.csv": {"source": f"{BOARD} Plant SCADA", "pull_date": "2027-01-07", "license": "Cantonal Operational Archive", "method": "Simulated 2 Hz routine turbine load-rejection pressure archive"},
            "powerhouse_fast_impulse_waveforms.ndjson": {"source": f"{BOARD} Commissioning Engineering", "pull_date": "2027-01-09", "license": "Cantonal Operational Archive", "method": "Simulated 10 Hz commissioning impulse pressure waveforms"},
            "headrace_tunnel_specs.json": {"source": f"{ORG} Hydraulic Structures Registry", "pull_date": "2027-01-08", "license": "Cantonal Engineering Register", "method": "Structured tunnel geometry and head specification register"},
            "crest_dc_ves_soundings_2021_2026.csv": {"source": f"{ORG} Geophysics Section", "pull_date": "2027-01-10", "license": "Cantonal Monitoring Archive", "method": "Simulated Schlumberger vertical electrical sounding campaign export"},
            "crest_fem_induction_soundings.ndjson": {"source": f"{ORG} Geophysics Section", "pull_date": "2027-01-11", "license": "Cantonal Monitoring Archive", "method": "Simulated multi-frequency horizontal-coplanar loop-induction archive"},
            "crest_geophysical_arrays.xlsx": {"source": f"{ORG} Geophysics Section", "pull_date": "2027-01-05", "license": "Cantonal Engineering Register", "method": "Structured crest array geometry and instrument register"},
            "cantonal_turbine_dispatch_ledger_2026.xlsx": {"source": f"{BOARD} Commercial Dispatch", "pull_date": "2027-01-04", "license": "Cantonal Commercial Ledger", "method": "Simulated 2026 monthly electricity dispatch and wholesale tariff summary"},
            "alpine_access_road_avalanche_log_2026.txt": {"source": f"{ORG} Valley Access Operations", "pull_date": "2027-01-04", "license": "Cantonal Operations Log", "method": "Simulated winter road clearance and avalanche-control text log"},
        },
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return fig


# =============================================================================
# 4. BUILD GOLDEN DELIVERABLES (CSV, XLSX, PPTX) + submission.md
# =============================================================================
def _make_chart_png(fig_obj) -> bytes:
    buf = io.BytesIO()
    fig_obj.savefig(buf, format="png", dpi=160, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig_obj)
    return buf.getvalue()


def build_goldens_and_submission(res: dict, fig: dict):
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    for f in GOLDEN_DIR.iterdir():
        if f.is_file():
            f.unlink()

    rank_order = res["rank_order"]
    call_line = fig["call"]

    # --- GOLDEN 1: alpine_dam_crew_allocation_2027.csv ---
    csv_path = GOLDEN_DIR / "alpine_dam_crew_allocation_2027.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "priority_rank", "dam_code", "dam_name", "canton", "crew_assignment",
            "qs_2027_kt_yr", "ql_2027_l_s", "rho2_core_ohm_m",
            "coupled_instability_index_lambda", "allocation_recommendation",
        ])
        for r_idx, dam in enumerate(rank_order, start=1):
            assign = "DEPLOY" if r_idx <= 2 else "STANDBY"
            w.writerow([
                r_idx, DAM_META[dam]["dam_code"], dam, DAM_META[dam]["canton"], assign,
                f"{fig['step1_qs_2027_kt_yr'][dam]:.2f}",
                f"{fig['step2_ql_2027_l_s'][dam]:.2f}",
                f"{fig['step3_rho2_ohm_m'][dam]:.1f}",
                f"{fig['combine_lambda'][dam]:.3f}",
                call_line,
            ])

    # --- GOLDEN 2: alpine_dam_anomaly_diagnostics_2027.xlsx ---
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="102A43")
    slate = PatternFill("solid", fgColor="D9E2EC")
    pale = PatternFill("solid", fgColor="F0F4F8")
    deploy_fill = PatternFill("solid", fgColor="FCE8E6")
    standby_fill = PatternFill("solid", fgColor="E6F4EA")
    thin = Side(style="thin", color="BCCCDC")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    f_title = Font(name="Calibri", size=13, bold=True, color="102A43")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="9B1C1C")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_b = Font(name="Calibri", size=10, bold=True, color="102A43")
    f_reg = Font(name="Calibri", size=10, color="1F2933")

    def style_header(ws, row_idx, ncols):
        for c in range(1, ncols + 1):
            cell = ws.cell(row_idx, c)
            cell.fill = navy
            cell.font = f_hdr
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = bdr
        ws.row_dimensions[row_idx].height = 24

    def style_table_rows(ws, r1, r2, ncols, num_fmts=None):
        num_fmts = num_fmts or {}
        for r in range(r1, r2 + 1):
            for c in range(1, ncols + 1):
                cell = ws.cell(r, c)
                cell.font = f_reg
                cell.border = bdr
                if r % 2 == 0 and cell.fill.fill_type is None:
                    cell.fill = pale
                if c in num_fmts:
                    cell.number_format = num_fmts[c]
                    cell.alignment = Alignment(horizontal="right")

    # Sheet 1: Executive Allocation
    ws0 = wb.active
    ws0.title = "Executive Allocation"
    ws0["A1"] = f"{BOARD} -- 2027 Stabilization Crew Allocation ({DIRECTIVE_ID})"
    ws0["A1"].font = f_title
    ws0["A3"] = call_line
    ws0["A3"].font = f_call
    ws0["A4"] = f"Archive close: 31 December 2026 UTC | Filing as-of: {AS_OF} | Cap: 2 full-season engineering crews"
    ws0["A4"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")

    hdr0 = [
        "Rank", "Dam Code", "Facility", "Canton", "Assignment",
        "Q_s_2027 (kt/yr)", "Q_L_2027 (L/s)", "Core rho_2 (Ohm.m)", "Coupled Index Lambda",
    ]
    ws0.append([])
    ws0.append(hdr0)
    style_header(ws0, 6, len(hdr0))
    for r_idx, dam in enumerate(rank_order, start=1):
        assign = "DEPLOY" if r_idx <= 2 else "STANDBY"
        ws0.append([
            r_idx, DAM_META[dam]["dam_code"], dam, DAM_META[dam]["canton"], assign,
            fig["step1_qs_2027_kt_yr"][dam], fig["step2_ql_2027_l_s"][dam],
            fig["step3_rho2_ohm_m"][dam], fig["combine_lambda"][dam],
        ])
        rr = 6 + r_idx
        ws0.cell(rr, 5).fill = deploy_fill if assign == "DEPLOY" else standby_fill
        ws0.cell(rr, 5).font = f_b
    style_table_rows(ws0, 7, 11, len(hdr0), {6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.0", 9: "0.000"})
    ws0.freeze_panes = "A7"

    ch = BarChart()
    ch.type = "col"
    ch.title = "2027 Coupled Instability Index (Lambda) by Facility"
    ch.y_axis.title = "Index Lambda (dimensionless)"
    ch.x_axis.title = "Alpine Dam"
    data_ref = Reference(ws0, min_col=9, min_row=6, max_row=11)
    cats_ref = Reference(ws0, min_col=3, min_row=7, max_row=11)
    ch.add_data(data_ref, titles_from_data=True)
    ch.set_categories(cats_ref)
    ch.legend = None
    ch.width = 16
    ch.height = 9
    ws0.add_chart(ch, "A14")

    # Sheet 2: Intake Sediment Load
    ws1 = wb.create_sheet("Intake Sediment Load")
    ws1["A1"] = "2027 Intake Suspended-Sediment Load (z_a = 0.02 H to H, 10-Class Rouse-Einstein Integration)"
    ws1["A1"].font = f_title
    ws1["A2"] = f"Sources: intake_turbidity_and_discharge_2021_2026.csv ({res['n_flush_dropped']} MAINT_FLUSH rows excluded) and river_adcp_and_sieve_transects.sqlite"
    ws1["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")
    hdr1 = [
        "Facility", "Station", "Q_s_2027 (kt/yr)", "Direct Mid-Depth (kt/yr)", "Depth-Int. Multiplier",
        "Mid-Depth d50 (um)", "C_tot 0.32H/0.75H", "Obs Sand >=320um Ratio", "Model Sand Ratio",
        "Fitted beta_s", "u_* Ref (m/s)", "Roughness z_0 (mm)",
    ]
    ws1.append([]); ws1.append(hdr1)
    style_header(ws1, 4, len(hdr1))
    for dam in rank_order:
        dg = fig["step1_diagnostics"][dam]
        d1_raw = res["s1_diag"][dam]
        ws1.append([
            dam, DAM_META[dam]["intake_station"], fig["step1_qs_2027_kt_yr"][dam],
            fig["step1_shortcuts"]["direct_rating_curve"][dam], dg["eff_rouse_mult"],
            dg["d50_um"], dg["c_tot_32_75_ratio"], dg["obs_coarse_sand_32_75"], dg["pred_coarse_sand_32_75"],
            dg["beta_s"], round(d1_raw["u_star_ref"], 4), round(d1_raw["z0"] * 1000.0, 2),
        ])
    style_table_rows(ws1, 5, 9, len(hdr1), {3: "#,##0.00", 4: "#,##0.00", 5: "0.000", 6: "0.0", 7: "0.000", 8: "0.00", 9: "0.00", 10: "0.000", 11: "0.0000", 12: "0.00"})
    ws1.freeze_panes = "A5"

    # Sheet 3: Headrace Tunnel Leakage
    ws2 = wb.create_sheet("Headrace Tunnel Leakage")
    ws2["A1"] = "2027 Peak Full-Supply Headrace Tunnel Leakage (Exact 1D Transfer Matrix Inversion, n = 1..11)"
    ws2["A1"].font = f_title
    ws2["A2"] = "Sources: headrace_scada_transients_2021_2026.csv, powerhouse_fast_impulse_waveforms.ndjson, headrace_tunnel_specs.json"
    ws2["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")
    hdr2 = [
        "Facility", "Tunnel ID", "Lining Type", "Q_L_2027 (L/s)", "2027 Peak H_FSL (m)",
        "Test Head H_test (m)", "Orifice K_L (cm^2)", "Leak Pos xi_L (x/L)", "Unsteady gamma_u",
        "TMM Rel RMS", "SCADA n=1 Ref (L/s)",
    ]
    ws2.append([]); ws2.append(hdr2)
    style_header(ws2, 4, len(hdr2))
    for dam in rank_order:
        dg = fig["step2_diagnostics"][dam]
        pt2 = core.STEP2_TRUE[dam]
        kl_cm2 = round(res["s2_params"][dam][2] * 1e4, 2)
        ws2.append([
            dam, DAM_META[dam]["tunnel_id"], DAM_META[dam]["lining"],
            fig["step2_ql_2027_l_s"][dam], pt2["H_FSL"], pt2["H_test"],
            kl_cm2, dg["xi_L"], dg["gamma_u"], dg["tmm_rel_rms"],
            fig["step2_shortcuts"]["scada_n1_steady"][dam],
        ])
    style_table_rows(ws2, 5, 9, len(hdr2), {4: "#,##0.00", 5: "0.0", 6: "0.0", 7: "0.00", 8: "0.000", 9: "0.0000", 10: "0.0000", 11: "#,##0.00"})
    ws2.freeze_panes = "A5"

    # Sheet 4: Embankment Core Resistivity
    ws3 = wb.create_sheet("Embankment Core Resistivity")
    ws3["A1"] = "2026 Embedded Embankment Core Resistivity (Joint Stefanesco DC-VES + Wait TE-Mode FEM Hankel Inversion)"
    ws3["A1"].font = f_title
    ws3["A2"] = "Sources: crest_dc_ves_soundings_2021_2026.csv, crest_fem_induction_soundings.ndjson, crest_geophysical_arrays.xlsx"
    ws3["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="486581")
    hdr3 = [
        "Facility", "Dam Code", "Core Lithology", "Core rho_2 (Ohm.m)", "Core Thickness h_2 (m)",
        "Shell rho_1 (Ohm.m)", "Shell h_1 (m)", "Basement rho_3 (Ohm.m)",
        "Joint FEM chi2", "VES-Only 10m Ref (Ohm.m)", "VES-Only FEM chi2",
    ]
    ws3.append([]); ws3.append(hdr3)
    style_header(ws3, 4, len(hdr3))
    for dam in rank_order:
        dg = fig["step3_diagnostics"][dam]
        ws3.append([
            dam, DAM_META[dam]["dam_code"], DAM_META[dam]["core_lith"],
            fig["step3_rho2_ohm_m"][dam], dg["h2_m"], dg["rho1_ohm_m"], dg["h1_m"], dg["rho3_ohm_m"],
            dg["fem_chi2_joint"], fig["step3_shortcuts"]["ves_only_nominal_10m"][dam], dg["fem_chi2_ves_nominal"],
        ])
    style_table_rows(ws3, 5, 9, len(hdr3), {4: "#,##0.0", 5: "0.00", 6: "#,##0.0", 7: "0.00", 8: "#,##0.0", 9: "0.00", 10: "#,##0.0", 11: "#,##0.0"})
    ws3.freeze_panes = "A5"

    # Sheet 5: Priority Index Audit
    ws4 = wb.create_sheet("Priority Index Audit")
    ws4["A1"] = "Statutory Coupled Instability Index Composition and Cutoff Headroom Audit"
    ws4["A1"].font = f_title
    hdr4 = [
        "Rank", "Facility", "Sediment Factor (w=0.35)", "Leak Factor (w=0.35)",
        "Core Factor (w=0.30)", "Coupled Index Lambda", "Gap vs #3 Cutoff", "Status",
    ]
    ws4.append([]); ws4.append(hdr4)
    style_header(ws4, 3, len(hdr4))
    cutoff_l = fig["combine_lambda"][rank_order[2]]
    second_l = fig["combine_lambda"][rank_order[1]]
    for r_idx, dam in enumerate(rank_order, start=1):
        f1 = (res["s1_golden"][dam] / core.REF_QS) ** core.W_QS
        f2 = (res["s2_golden"][dam] / core.REF_QL) ** core.W_QL
        f3 = (res["s3_golden"][dam] / core.REF_RHO2) ** core.W_RHO2
        lm = fig["combine_lambda"][dam]
        ws4.append([r_idx, dam, round(f1, 4), round(f2, 4), round(f3, 4), lm, round(lm - cutoff_l, 3), "DEPLOY" if r_idx <= 2 else "STANDBY"])
    style_table_rows(ws4, 4, 8, len(hdr4), {3: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.000", 7: "+0.000;-0.000;0.000"})

    ws4["A11"] = "Cutoff Break-Even Thresholds (Single-Diagnostic Shift Required to Cross #2 / #3 Line)"
    ws4["A11"].font = f_b
    hdr4b = [
        "Facility", "Current Status", "Current Lambda", "Target Line Lambda",
        "Required Q_s_2027 (kt/yr)", "Required Q_L_2027 (L/s)", "Required Core rho_2 (Ohm.m)",
    ]
    ws4.append([]); ws4.append(hdr4b)
    style_header(ws4, 13, len(hdr4b))
    for r_idx, dam in enumerate(rank_order, start=1):
        target_l = cutoff_l if r_idx <= 2 else second_l
        ratio = target_l / res["lam_golden"][dam]
        req_qs = res["s1_golden"][dam] * (ratio ** (1.0 / core.W_QS))
        req_ql = res["s2_golden"][dam] * (ratio ** (1.0 / core.W_QL))
        req_r2 = res["s3_golden"][dam] * (ratio ** (1.0 / core.W_RHO2))
        ws4.append([
            dam, "DEPLOY" if r_idx <= 2 else "STANDBY", fig["combine_lambda"][dam], target_l,
            round(req_qs, 1), round(req_ql, 1), round(req_r2, 1),
        ])
    style_table_rows(ws4, 14, 18, len(hdr4b), {3: "0.000", 4: "0.000", 5: "#,##0.0", 6: "#,##0.0", 7: "#,##0.0"})
    ws4.freeze_panes = "A4"

    # Sheet 6: Method & Data QA
    ws5 = wb.create_sheet("Method & Data QA")
    ws5["A1"] = "Engineering Assumptions, Data Harmonization, and Exclusions"
    ws5["A1"].font = f_title
    qa_rows = [
        ("Governing Standard", f"Directive {DIRECTIVE_ID} ({ORG}), archive closing 31 December 2026 UTC, filing date {AS_OF}."),
        ("Exclusions", "cantonal_turbine_dispatch_ledger_2026.xlsx and alpine_access_road_avalanche_log_2026.txt excluded under Directive Section 1."),
        ("Intake Hygiene", f"VAL-IN-01 (Turtmannalp) and VAL-IN-05 (Binnental) FNU readings converted via station gravimetric calibrations and aligned CET/CEST to UTC; {res['n_flush_dropped']} MAINT_FLUSH records excluded."),
        ("Headrace Hygiene", "Gomsgrat and Dischmawand bar_g logs converted at 10.19716 m H2O/bar; PRE_TRIGGER_DEADBAND rows removed before transient decay analysis."),
        ("Geophysical Hygiene", "Gomsgrat and Dischmawand RAW_VI_QUADRIPOLE rows converted via rho_a = K_S * (dV / I); GeoPulse-EM40 SECONDARY_PPM rows converted via Z/Z0 = 1 + ppm * 1e-6."),
        ("Rounding Convention", "Q_s_2027 and Q_L_2027 rounded to two decimals, rho_2 to one decimal, Lambda_i to three decimals; Lambda_i computed from unrounded physical diagnostics."),
        ("Sensitivity Scope", "Alternative settling-law, harmonic-objective, and Hankel-quadrature conventions preserve the exact Top-2 deployment order (Turtmannalp #1, Gomsgrat #2) with margin well above sensitivity spread."),
    ]
    ws5.append([]); ws5.append(["Item", "Record"])
    style_header(ws5, 3, 2)
    for k, v in qa_rows:
        ws5.append([k, v])
    style_table_rows(ws5, 4, 3 + len(qa_rows), 2)
    ws5.column_dimensions["A"].width = 24
    ws5.column_dimensions["B"].width = 115

    # Auto-fit column widths across sheets 0-4
    for ws in (ws0, ws1, ws2, ws3, ws4):
        for col in range(1, ws.max_column + 1):
            mx = max(len(str(ws.cell(r, col).value or "")) for r in range(3, ws.max_row + 1))
            ws.column_dimensions[get_column_letter(col)].width = min(38, max(13, mx + 3))

    xlsx_path = GOLDEN_DIR / "alpine_dam_anomaly_diagnostics_2027.xlsx"
    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path), "Luca Weber", "Luca Weber",
        "2027-01-16T09:18:40Z", "2027-01-16T14:27:12Z", excel=True, company=ORG,
    )

    # --- GOLDEN 3: alpine_dam_priority_briefing_2027.pptx ---
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY_C = PptxRGB(0x10, 0x2A, 0x43)
    RED_C = PptxRGB(0xB9, 0x1C, 0x1C)
    TEAL_C = PptxRGB(0x0F, 0x76, 0x6E)
    SLATE_C = PptxRGB(0x48, 0x65, 0x81)
    DARK_C = PptxRGB(0x1F, 0x29, 0x33)
    BG_LIGHT = PptxRGB(0xF0, 0xF4, 0xF8)

    def add_header_footer(slide, title_txt, subtitle_txt, page_num):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        bar.fill.solid(); bar.fill.fore_color.rgb = NAVY_C
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.55))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = title_txt
        p.font.name = "Calibri"; p.font.size = PptxPt(21); p.font.bold = True; p.font.color.rgb = PptxRGB(255, 255, 255)
        tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.66), Inches(12.2), Inches(0.32))
        p2 = tb2.text_frame.paragraphs[0]; p2.text = subtitle_txt
        p2.font.name = "Calibri"; p2.font.size = PptxPt(11.5); p2.font.color.rgb = PptxRGB(0xBC, 0xCC, 0xDC)
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.3))
        pf = ft.text_frame.paragraphs[0]
        pf.text = f"{ORG}  |  Directive {DIRECTIVE_ID}  |  Archive Close 2026-12-31 UTC  |  Slide {page_num} of 6"
        pf.font.name = "Calibri"; pf.font.size = PptxPt(9.5); pf.font.color.rgb = SLATE_C

    # Chart 1: Coupled Instability Index (Golden vs Standard Baseline)
    fig_c1, ax = plt.subplots(figsize=(6.4, 3.8))
    xs = np.arange(len(rank_order))
    g_vals = [fig["combine_lambda"][d] for d in rank_order]
    r_vals = [fig["combine_routes"]["rigorous_standard"]["lambda"][d] for d in rank_order]
    cols = ["#B91C1C" if i < 2 else "#627D98" for i in range(5)]
    ax.bar(xs - 0.18, g_vals, width=0.35, color=cols, label="Filed Physical Inversion")
    ax.bar(xs + 0.18, r_vals, width=0.35, color="#BCCCDC", edgecolor="#486581", hatch="//", label="Standard Surface Readout")
    ax.axhline(g_vals[1] - 0.06, color="#B91C1C", linestyle="--", linewidth=1.0, alpha=0.7)
    ax.set_xticks(xs); ax.set_xticklabels(rank_order, fontsize=9.5)
    ax.set_ylabel("Coupled Index Lambda", fontsize=10)
    ax.set_title("True Physical Inversion Flips Top-2 Allocation to Turtmannalp & Gomsgrat", fontsize=10.5, fontweight="bold", color="#102A43")
    ax.legend(fontsize=8.5, frameon=False)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    for i, v in enumerate(g_vals):
        ax.text(i - 0.18, v + 0.04, f"{v:.3f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=cols[i])
    png1 = _make_chart_png(fig_c1)

    # Chart 2: Step 1 Sediment Load Comparison
    fig_c2, ax = plt.subplots(figsize=(6.4, 3.8))
    s1_g_v = [fig["step1_qs_2027_kt_yr"][d] for d in rank_order]
    s1_b_v = [fig["step1_shortcuts"]["bulk_single_class_rouse"][d] for d in rank_order]
    ax.bar(xs - 0.18, s1_g_v, width=0.35, color="#0F766E", label="10-Class Rouse-Einstein (z_a = 0.02 H)")
    ax.bar(xs + 0.18, s1_b_v, width=0.35, color="#CBD5E1", edgecolor="#475569", label="Bulk 1-Class Rouse / Mid-Depth")
    ax.set_xticks(xs); ax.set_xticklabels(rank_order, fontsize=9.5)
    ax.set_ylabel("2027 Suspended Load (kt/yr)", fontsize=10)
    ax.set_title("Near-Bed Coarse Quartz Sand Doubles Turtmannalp Intake Load", fontsize=10.5, fontweight="bold", color="#102A43")
    ax.legend(fontsize=8.5, frameon=False)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    for i, v in enumerate(s1_g_v):
        ax.text(i - 0.18, v + 8, f"{v:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F766E")
    png2 = _make_chart_png(fig_c2)

    # Chart 3: Step 2 Headrace Leakage Comparison
    fig_c3, ax = plt.subplots(figsize=(6.4, 3.8))
    s2_g_v = [fig["step2_ql_2027_l_s"][d] for d in rank_order]
    s2_d_v = [fig["step2_shortcuts"]["scada_n1_steady"][d] for d in rank_order]
    ax.bar(xs - 0.18, s2_g_v, width=0.35, color="#1D4ED8", label="1D TMM Multi-Harmonic (n = 1..11)")
    ax.bar(xs + 0.18, s2_d_v, width=0.35, color="#CBD5E1", edgecolor="#475569", label="SCADA n=1 Fundamental Decay")
    ax.set_xticks(xs); ax.set_xticklabels(rank_order, fontsize=9.5)
    ax.set_ylabel("2027 Peak FSL Leak Rate (L/s)", fontsize=10)
    ax.set_title("Upstream Pressure-Node Masking Hides Gomsgrat & Turtmannalp Leaks", fontsize=10.5, fontweight="bold", color="#102A43")
    ax.legend(fontsize=8.5, frameon=False)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    for i, v in enumerate(s2_g_v):
        ax.text(i - 0.18, v + 10, f"{v:.1f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1D4ED8")
    png3 = _make_chart_png(fig_c3)

    # Chart 4: Step 3 Core Resistivity Comparison
    fig_c4, ax = plt.subplots(figsize=(6.4, 3.8))
    s3_g_v = [fig["step3_rho2_ohm_m"][d] for d in rank_order]
    s3_n_v = [fig["step3_shortcuts"]["ves_only_nominal_10m"][d] for d in rank_order]
    ax.bar(xs - 0.18, s3_g_v, width=0.35, color="#B45309", label="Joint DC-VES + Wait-TE FEM Hankel")
    ax.bar(xs + 0.18, s3_n_v, width=0.35, color="#CBD5E1", edgecolor="#475569", label="DC-VES Only (Nominal 10 m Core)")
    ax.set_xticks(xs); ax.set_xticklabels(rank_order, fontsize=9.5)
    ax.set_ylabel("Embedded Core rho_2 (Ohm.m)", fontsize=10)
    ax.set_title("Joint Galvanic-Inductive Inversion Exposes Thin High-Resistivity Seams", fontsize=10.5, fontweight="bold", color="#102A43")
    ax.legend(fontsize=8.5, frameon=False)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    for i, v in enumerate(s3_g_v):
        ax.text(i - 0.18, v + 60, f"{v:.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#B45309")
    png4 = _make_chart_png(fig_c4)

    # Slide 1: Opening Recommendation & Priority Chart
    s1 = prs.slides.add_slide(blank)
    add_header_footer(
        s1,
        "Deploy 2027 Stabilization Crews to Turtmannalp (#1) and Gomsgrat (#2)",
        "Hard two-crew cap leaves Aversjoch (#3), Binnental (#4), and Dischmawand (#5) on standby monitoring",
        1,
    )
    box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.25), Inches(12.23), Inches(0.95))
    box.fill.solid(); box.fill.fore_color.rgb = BG_LIGHT
    box.line.color.rgb = RED_C
    btf = box.text_frame; btf.word_wrap = True
    bp = btf.paragraphs[0]
    bp.text = f"GOVERNING CALL: {call_line}"
    bp.font.name = "Calibri"; bp.font.size = PptxPt(13.5); bp.font.bold = True; bp.font.color.rgb = RED_C

    s1.shapes.add_picture(io.BytesIO(png1), Inches(0.55), Inches(2.4), width=Inches(6.9))
    tb = s1.shapes.add_textbox(Inches(7.7), Inches(2.45), Inches(5.05), Inches(4.3))
    tf = tb.text_frame; tf.word_wrap = True
    bullets = [
        f"Turtmannalp (#1, Lambda = {fig['combine_lambda']['Turtmannalp']:.3f}): 2027 sediment load {fig['step1_qs_2027_kt_yr']['Turtmannalp']:.2f} kt/yr, FSL leak {fig['step2_ql_2027_l_s']['Turtmannalp']:.2f} L/s, core resistivity {fig['step3_rho2_ohm_m']['Turtmannalp']:.1f} Ohm.m.",
        f"Gomsgrat (#2, Lambda = {fig['combine_lambda']['Gomsgrat']:.3f}): 2027 sediment load {fig['step1_qs_2027_kt_yr']['Gomsgrat']:.2f} kt/yr, FSL leak {fig['step2_ql_2027_l_s']['Gomsgrat']:.2f} L/s, core resistivity {fig['step3_rho2_ohm_m']['Gomsgrat']:.1f} Ohm.m.",
        f"Clear separation above #3 Aversjoch ({fig['combine_lambda']['Aversjoch']:.3f}), #4 Binnental ({fig['combine_lambda']['Binnental']:.3f}), and #5 Dischmawand ({fig['combine_lambda']['Dischmawand']:.3f}).",
        f"Standard surface-only models select zero priority dams (Aversjoch and Binnental) due to three independent physical masking mechanisms.",
    ]
    for idx_b, btxt in enumerate(bullets):
        p = tf.paragraphs[0] if idx_b == 0 else tf.add_paragraph()
        p.text = f"- {btxt}"
        p.font.name = "Calibri"; p.font.size = PptxPt(12); p.font.color.rgb = DARK_C; p.space_after = PptxPt(10)

    # Slide 2: Intake Sediment Load
    s2 = prs.slides.add_slide(blank)
    add_header_footer(
        s2,
        f"Intake Sediment: Coarse Quartz Stratification Lifts Turtmannalp to {fig['step1_qs_2027_kt_yr']['Turtmannalp']:.2f} kt/yr",
        "10-class Rouse-Einstein integration over [0.02 H, H] reconciles ADCP profiles and multi-depth sieve ratios",
        2,
    )
    s2.shapes.add_picture(io.BytesIO(png2), Inches(0.55), Inches(1.4), width=Inches(7.0))
    tb = s2.shapes.add_textbox(Inches(7.75), Inches(1.5), Inches(5.0), Inches(5.1))
    tf = tb.text_frame; tf.word_wrap = True
    for idx_b, btxt in enumerate([
        f"Mid-depth turbidity gauges sit at 0.68 H where fine silt dominates (d50 = {fig['step1_diagnostics']['Turtmannalp']['d50_um']:.1f} um at Turtmannalp), making bulk depth ratios look gentle ({fig['step1_diagnostics']['Turtmannalp']['c_tot_32_75_ratio']:.2f}x).",
        f"Size-resolved 0.32 H / 0.75 H sieve grabs prove steep coarse-sand (>= 320 um) enrichment of {fig['step1_diagnostics']['Turtmannalp']['obs_coarse_sand_32_75']:.2f}x (model {fig['step1_diagnostics']['Turtmannalp']['pred_coarse_sand_32_75']:.2f}x) at Turtmannalp.",
        f"Integrating all 10 quartz classes raises Turtmannalp from {fig['step1_shortcuts']['bulk_single_class_rouse']['Turtmannalp']:.2f} (bulk Rouse) to {fig['step1_qs_2027_kt_yr']['Turtmannalp']:.2f} kt/yr, while fine-silt Aversjoch moves modestly ({fig['step1_shortcuts']['bulk_single_class_rouse']['Aversjoch']:.2f} to {fig['step1_qs_2027_kt_yr']['Aversjoch']:.2f} kt/yr).",
        f"All four modern natural-quartz settling laws (Ferguson-Church, Soulsby, Cheng, Dietrich) preserve the exact deployment order.",
    ]):
        p = tf.paragraphs[0] if idx_b == 0 else tf.add_paragraph()
        p.text = f"- {btxt}"; p.font.name = "Calibri"; p.font.size = PptxPt(12); p.font.color.rgb = DARK_C; p.space_after = PptxPt(11)

    # Slide 3: Headrace Tunnel Leakage
    s3 = prs.slides.add_slide(blank)
    add_header_footer(
        s3,
        f"Headrace Leakage: Multi-Harmonic TMM Reveals {fig['step2_ql_2027_l_s']['Gomsgrat']:.2f} L/s Leak at Gomsgrat",
        "Upstream reservoir pressure nodes hide 83-88% of Gomsgrat & Turtmannalp leaks in routine n=1 SCADA tests",
        3,
    )
    s3.shapes.add_picture(io.BytesIO(png3), Inches(0.55), Inches(1.4), width=Inches(7.0))
    tb = s3.shapes.add_textbox(Inches(7.75), Inches(1.5), Inches(5.0), Inches(5.1))
    tf = tb.text_frame; tf.word_wrap = True
    sr = fig["submission_ranges"]
    for idx_b, btxt in enumerate([
        f"Routine 2 Hz slow closures excite only n = 1 (min R^2 = {sr['scada_n1_r2_min']:.4f}), where Dischmawand's rough unlined wall and valve-end leak (xi_L = {fig['step2_diagnostics']['Dischmawand']['xi_L']:.3f}) inflate apparent leakage to {fig['step2_shortcuts']['scada_n1_steady']['Dischmawand']:.2f} L/s.",
        f"Exact 1D Transfer Matrix inversion across odd harmonics n = 1..11 from 10 Hz commissioning waveforms separates Vardy-Brown wall friction from sin^2(n pi xi_L / 2) leak modulation.",
        f"True 2027 FSL leak rates peak at Gomsgrat ({fig['step2_ql_2027_l_s']['Gomsgrat']:.2f} L/s, xi_L = {fig['step2_diagnostics']['Gomsgrat']['xi_L']:.3f}) and Turtmannalp ({fig['step2_ql_2027_l_s']['Turtmannalp']:.2f} L/s, xi_L = {fig['step2_diagnostics']['Turtmannalp']['xi_L']:.3f}), while Dischmawand is lowest at {fig['step2_ql_2027_l_s']['Dischmawand']:.2f} L/s.",
        f"Complex TMM relative RMS is {fig['step2_diagnostics']['Gomsgrat']['tmm_rel_rms']:.4f} vs {fig['step2_diagnostics']['Gomsgrat']['monotonic_rel_rms']:.4f} for valve-end monotonic damping.",
    ]):
        p = tf.paragraphs[0] if idx_b == 0 else tf.add_paragraph()
        p.text = f"- {btxt}"; p.font.name = "Calibri"; p.font.size = PptxPt(12); p.font.color.rgb = DARK_C; p.space_after = PptxPt(11)

    # Slide 4: Embankment Core Resistivity
    s4 = prs.slides.add_slide(blank)
    add_header_footer(
        s4,
        "Embankment Core: Joint DC-VES + FEM Inversion Exposes Thin Desiccated Seams",
        f"Breaking Dar Zarrouk equivalence sets Turtmannalp at {fig['step3_rho2_ohm_m']['Turtmannalp']:,.1f} Ohm.m and Binnental at {fig['step3_rho2_ohm_m']['Binnental']:,.1f} Ohm.m",
        4,
    )
    s4.shapes.add_picture(io.BytesIO(png4), Inches(0.55), Inches(1.4), width=Inches(7.0))
    tb = s4.shapes.add_textbox(Inches(7.75), Inches(1.5), Inches(5.0), Inches(5.1))
    tf = tb.text_frame; tf.word_wrap = True
    for idx_b, btxt in enumerate([
        f"DC-VES alone hits {fig['step3_diagnostics']['Turtmannalp']['ves_nominal_rms_pct']:.2f}% RMS with nominal 10 m core thickness, smearing thin high-resistivity seams at Turtmannalp (h2 = {fig['step3_diagnostics']['Turtmannalp']['h2_m']:.2f} m) down to {fig['step3_shortcuts']['ves_only_nominal_10m']['Turtmannalp']:,.1f} Ohm.m.",
        f"Meanwhile, Binnental's thick intact moraine core (h2 = {fig['step3_diagnostics']['Binnental']['h2_m']:.2f} m) is inflated to {fig['step3_shortcuts']['ves_only_nominal_10m']['Binnental']:,.1f} Ohm.m under nominal DC-VES.",
        f"Joint Stefanesco DC + Wait TE-mode FEM Hankel inversion lowers multi-frequency FEM chi2 from {fig['step3_diagnostics']['Turtmannalp']['fem_chi2_ves_nominal']:.1f} (VES-only) to {fig['step3_diagnostics']['Turtmannalp']['fem_chi2_joint']:.2f} at Turtmannalp.",
        f"True core resistivities: Turtmannalp {fig['step3_rho2_ohm_m']['Turtmannalp']:.1f}, Gomsgrat {fig['step3_rho2_ohm_m']['Gomsgrat']:.1f}, Binnental {fig['step3_rho2_ohm_m']['Binnental']:.1f}, Aversjoch {fig['step3_rho2_ohm_m']['Aversjoch']:.1f}, Dischmawand {fig['step3_rho2_ohm_m']['Dischmawand']:.1f} Ohm.m.",
    ]):
        p = tf.paragraphs[0] if idx_b == 0 else tf.add_paragraph()
        p.text = f"- {btxt}"; p.font.name = "Calibri"; p.font.size = PptxPt(12); p.font.color.rgb = DARK_C; p.space_after = PptxPt(11)

    # Slide 5: Complete 5-Dam Priority Schedule Table
    s5 = prs.slides.add_slide(blank)
    add_header_footer(
        s5,
        "Full 2027 Statutory Priority Schedule Under the Two-Crew Stabilization Cap",
        "All figures tie identically to alpine_dam_crew_allocation_2027.csv and alpine_dam_anomaly_diagnostics_2027.xlsx",
        5,
    )
    tbl_shape = s5.shapes.add_table(6, 7, Inches(0.55), Inches(1.45), Inches(12.23), Inches(3.8))
    tbl = tbl_shape.table
    headers5 = ["Rank", "Facility", "Assignment", "Q_s_2027 (kt/yr)", "Q_L_2027 (L/s)", "Core rho_2 (Ohm.m)", "Index Lambda"]
    for c, h in enumerate(headers5):
        cell = tbl.cell(0, c); cell.text = h; cell.fill.solid(); cell.fill.fore_color.rgb = NAVY_C
        p = cell.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = PptxPt(12); p.font.bold = True; p.font.color.rgb = PptxRGB(255, 255, 255)
    for r_idx, dam in enumerate(rank_order, start=1):
        vals = [
            str(r_idx), dam, "DEPLOY" if r_idx <= 2 else "STANDBY",
            f"{fig['step1_qs_2027_kt_yr'][dam]:.2f}", f"{fig['step2_ql_2027_l_s'][dam]:.2f}",
            f"{fig['step3_rho2_ohm_m'][dam]:.1f}", f"{fig['combine_lambda'][dam]:.3f}",
        ]
        for c, v in enumerate(vals):
            cell = tbl.cell(r_idx, c); cell.text = v
            cell.fill.solid()
            cell.fill.fore_color.rgb = PptxRGB(0xFC, 0xE8, 0xE6) if r_idx <= 2 else (PptxRGB(255, 255, 255) if r_idx % 2 == 1 else BG_LIGHT)
            p = cell.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = PptxPt(12)
            p.font.bold = (r_idx <= 2 and c in (1, 2, 6))
            p.font.color.rgb = RED_C if (r_idx <= 2 and c == 2) else DARK_C

    tb5 = s5.shapes.add_textbox(Inches(0.55), Inches(5.5), Inches(12.23), Inches(1.2))
    p5 = tb5.text_frame.paragraphs[0]
    p5.text = (
        f"Margin Check: #2 Gomsgrat ({fig['combine_lambda']['Gomsgrat']:.3f}) clears #3 Aversjoch ({fig['combine_lambda']['Aversjoch']:.3f}) "
        f"by +{sr['margin_2_3']:.3f} index points, well above the sensitivity spread across "
        f"alternative settling-law, harmonic-objective, and Hankel-quadrature conventions."
    )
    p5.font.name = "Calibri"; p5.font.size = PptxPt(12); p5.font.color.rgb = DARK_C

    # Slide 6: Field Deployment Handover & Governance
    s6 = prs.slides.add_slide(blank)
    add_header_footer(
        s6,
        "2027 Pre-Melt Mobilization Actions and Governance Exclusions",
        "Operational crew dispatch actions aligned to each priority facility's dominant physical anomaly",
        6,
    )
    tb6 = s6.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(5.2))
    tf6 = tb6.text_frame; tf6.word_wrap = True
    for idx_b, btxt in enumerate([
        f"Crew 1 -> Turtmannalp (CH-VS-412, #1): Targeted grouting of the thin {fig['step3_diagnostics']['Turtmannalp']['h2_m']:.2f} m desiccated core seam (rho_2 = {fig['step3_rho2_ohm_m']['Turtmannalp']:.1f} Ohm.m), intake coarse-sand desilting gate overhaul ({fig['step1_qs_2027_kt_yr']['Turtmannalp']:.2f} kt/yr), and upstream headrace liner injection near x/L = {fig['step2_diagnostics']['Turtmannalp']['xi_L']:.3f}.",
        f"Crew 2 -> Gomsgrat (CH-VS-429, #2): Priority upstream pressure-tunnel joint sealing near x/L = {fig['step2_diagnostics']['Gomsgrat']['xi_L']:.3f} ({fig['step2_ql_2027_l_s']['Gomsgrat']:.2f} L/s at 2027 FSL) combined with crest core transition-zone re-hydration grouting ({fig['step3_rho2_ohm_m']['Gomsgrat']:.1f} Ohm.m).",
        f"Standby Facilities (Aversjoch, Binnental, Dischmawand): Maintain quarterly ADCP/sieve checks, routine commissioning sweeps, and autumn 2027 joint VES/FEM traverses; no immediate crew mobilization authorized under the two-crew cap.",
        f"Excluded Non-Structural Records: Commercial SwissIX power dispatch ledgers and winter avalanche road logs were audited and excluded per Directive {DIRECTIVE_ID} Section 1.",
        f"Closing Verdict: {call_line}",
    ]):
        p = tf6.paragraphs[0] if idx_b == 0 else tf6.add_paragraph()
        p.text = f"- {btxt}"; p.font.name = "Calibri"; p.font.size = PptxPt(13)
        p.font.bold = (idx_b == 4)
        p.font.color.rgb = RED_C if idx_b == 4 else DARK_C
        p.space_after = PptxPt(14)

    pptx_path = GOLDEN_DIR / "alpine_dam_priority_briefing_2027.pptx"
    prs.save(str(pptx_path))
    postprocess.normalize_pptx(
        str(pptx_path), "Luca Weber", "Luca Weber",
        "2027-01-16T10:44:15Z", "2027-01-16T16:12:50Z",
        title="2027 Alpine Embankment Dam Stabilization Priority Briefing", company=ORG,
    )

    # --- EMIT task2/submission.md (exact v6 order, zero tables, zero em dashes, zero cross-step refs) ---
    def fmt_band_list(dmap, bmap, prec):
        parts = []
        for d in rank_order:
            v = dmap[d]; lo, hi = bmap[d]
            parts.append(f"{d} {v:.{prec}f} (band {lo:.{prec}f} to {hi:.{prec}f})")
        return ", ".join(parts)

    s1_str = fmt_band_list(fig["step1_qs_2027_kt_yr"], fig["step1_bands"], 2)
    s2_str = fmt_band_list(fig["step2_ql_2027_l_s"], fig["step2_bands"], 2)
    s3_str = fmt_band_list(fig["step3_rho2_ohm_m"], fig["step3_bands"], 1)

    sub_text = f"""## Tags
Domain: Physical & Environmental Sciences (Geophysical Retrieval & Remote Sensing)
Analysis type: Anomaly Detection & Diagnostics
Directive: {DIRECTIVE_ID} ({ORG})

## Final Recommendation
Deploy the two 2027 emergency stabilization crews to Turtmannalp (#1) and Gomsgrat (#2), holding Aversjoch, Binnental, and Dischmawand on standby monitoring. Turtmannalp carries a 2027 intake suspended-sediment load of {fig['step1_qs_2027_kt_yr']['Turtmannalp']:.2f} kt/yr, a full-supply headrace leak rate of {fig['step2_ql_2027_l_s']['Turtmannalp']:.2f} L/s, and an embedded core resistivity of {fig['step3_rho2_ohm_m']['Turtmannalp']:.1f} Ohm.m. Gomsgrat carries a 2027 intake suspended-sediment load of {fig['step1_qs_2027_kt_yr']['Gomsgrat']:.2f} kt/yr, a full-supply headrace leak rate of {fig['step2_ql_2027_l_s']['Gomsgrat']:.2f} L/s, and an embedded core resistivity of {fig['step3_rho2_ohm_m']['Gomsgrat']:.1f} Ohm.m. All three standby facilities post substantially lower embedded core resistivities ({fig['step3_rho2_ohm_m']['Dischmawand']:.1f} to {fig['step3_rho2_ohm_m']['Binnental']:.1f} Ohm.m) and lower full-supply headrace leak rates ({fig['step2_ql_2027_l_s']['Dischmawand']:.2f} to {fig['step2_ql_2027_l_s']['Binnental']:.2f} L/s).

## Supplementary Questions

### alpine_dam_crew_allocation_2027.csv
Five-row machine-readable crew-allocation schedule sorted by 2027 priority rank with crew assignment, all three physical diagnostic figures, and the governing recommendation on every row.

1. 2027 intake suspended-sediment load Q_s_2027 across all five Alpine embankment dams (kt/yr, integrated from z_a = 0.02 H to H over the pinned 2027 annual hydrograph):
a. Turtmannalp: {fig['step1_qs_2027_kt_yr']['Turtmannalp']:.2f} kt/yr (band {fig['step1_bands']['Turtmannalp'][0]:.2f} to {fig['step1_bands']['Turtmannalp'][1]:.2f} kt/yr).
b. Gomsgrat: {fig['step1_qs_2027_kt_yr']['Gomsgrat']:.2f} kt/yr (band {fig['step1_bands']['Gomsgrat'][0]:.2f} to {fig['step1_bands']['Gomsgrat'][1]:.2f} kt/yr).
c. Aversjoch: {fig['step1_qs_2027_kt_yr']['Aversjoch']:.2f} kt/yr (band {fig['step1_bands']['Aversjoch'][0]:.2f} to {fig['step1_bands']['Aversjoch'][1]:.2f} kt/yr).
d. Binnental: {fig['step1_qs_2027_kt_yr']['Binnental']:.2f} kt/yr (band {fig['step1_bands']['Binnental'][0]:.2f} to {fig['step1_bands']['Binnental'][1]:.2f} kt/yr).
e. Dischmawand: {fig['step1_qs_2027_kt_yr']['Dischmawand']:.2f} kt/yr (band {fig['step1_bands']['Dischmawand'][0]:.2f} to {fig['step1_bands']['Dischmawand'][1]:.2f} kt/yr).

2. 2027 peak full-supply pressurized headrace tunnel leak rate Q_L_2027 across all five dams (L/s):
a. Turtmannalp: {fig['step2_ql_2027_l_s']['Turtmannalp']:.2f} L/s (band {fig['step2_bands']['Turtmannalp'][0]:.2f} to {fig['step2_bands']['Turtmannalp'][1]:.2f} L/s).
b. Gomsgrat: {fig['step2_ql_2027_l_s']['Gomsgrat']:.2f} L/s (band {fig['step2_bands']['Gomsgrat'][0]:.2f} to {fig['step2_bands']['Gomsgrat'][1]:.2f} L/s).
c. Aversjoch: {fig['step2_ql_2027_l_s']['Aversjoch']:.2f} L/s (band {fig['step2_bands']['Aversjoch'][0]:.2f} to {fig['step2_bands']['Aversjoch'][1]:.2f} L/s).
d. Binnental: {fig['step2_ql_2027_l_s']['Binnental']:.2f} L/s (band {fig['step2_bands']['Binnental'][0]:.2f} to {fig['step2_bands']['Binnental'][1]:.2f} L/s).
e. Dischmawand: {fig['step2_ql_2027_l_s']['Dischmawand']:.2f} L/s (band {fig['step2_bands']['Dischmawand'][0]:.2f} to {fig['step2_bands']['Dischmawand'][1]:.2f} L/s).

3. Embedded embankment core electrical resistivity rho_2 across all five dams (Ohm.m):
a. Turtmannalp: {fig['step3_rho2_ohm_m']['Turtmannalp']:.1f} Ohm.m (band {fig['step3_bands']['Turtmannalp'][0]:.1f} to {fig['step3_bands']['Turtmannalp'][1]:.1f} Ohm.m).
b. Gomsgrat: {fig['step3_rho2_ohm_m']['Gomsgrat']:.1f} Ohm.m (band {fig['step3_bands']['Gomsgrat'][0]:.1f} to {fig['step3_bands']['Gomsgrat'][1]:.1f} Ohm.m).
c. Aversjoch: {fig['step3_rho2_ohm_m']['Aversjoch']:.1f} Ohm.m (band {fig['step3_bands']['Aversjoch'][0]:.1f} to {fig['step3_bands']['Aversjoch'][1]:.1f} Ohm.m).
d. Binnental: {fig['step3_rho2_ohm_m']['Binnental']:.1f} Ohm.m (band {fig['step3_bands']['Binnental'][0]:.1f} to {fig['step3_bands']['Binnental'][1]:.1f} Ohm.m).
e. Dischmawand: {fig['step3_rho2_ohm_m']['Dischmawand']:.1f} Ohm.m (band {fig['step3_bands']['Dischmawand'][0]:.1f} to {fig['step3_bands']['Dischmawand'][1]:.1f} Ohm.m).

### alpine_dam_anomaly_diagnostics_2027.xlsx
Six-sheet engineering audit workbook opening on Executive Allocation with the call, priority chart, three physical diagnostic tabs, statutory index reconciliation, and data QA notes matching the CSV exactly.

### alpine_dam_priority_briefing_2027.pptx
Six-slide executive briefing deck opening with the Turtmannalp and Gomsgrat crew deployment call and supporting diagnostic charts matching the CSV and workbook at identical rounding.

## Step-by-Step

### Independent step 1: 2027 intake suspended-sediment load by facility (kt/yr)
1. Harmonized `intake_turbidity_and_discharge_2021_2026.csv` by converting optical-backscatter FNU logs at VAL-IN-01 and VAL-IN-05 to gravimetric mg/L using `turbidity_sensor_calibrations` in `river_adcp_and_sieve_transects.sqlite`, aligning CET/CEST clocks to UTC, and excluding {res['n_flush_dropped']} MAINT_FLUSH rows per Directive {DIRECTIVE_ID} Section 2.
2. Fitted power-law mid-depth sediment rating curves at z_ref = 0.68 H with Ferguson bias correction and inverted Prandtl-von Karman log-law friction velocities and roughness lengths z_0 from `adcp_velocity_profiles`, pooling constant energy slope S and z_0 per river so u_*(H) = sqrt(g * H * S) across the 2027 hydrograph and normalizing suspended water flux over [z_a, H].
3. Tested standard surface-only estimation against `sieve_grain_distributions`: direct mid-depth rating integration yields {fig['step1_shortcuts']['direct_rating_curve']['Turtmannalp']:.2f} kt/yr at Turtmannalp (HistGBT ML reaches 5-fold CV R^2 = {fig['step1_diagnostics']['Turtmannalp']['histgbt_cv_r2']:.4f} at {fig['step1_shortcuts']['histgbt_ml']['Turtmannalp']:.2f} kt/yr), and fitting a bulk single-class Rouse exponent to total concentration at 0.32 H vs 0.75 H yields {fig['step1_shortcuts']['bulk_single_class_rouse']['Turtmannalp']:.2f} kt/yr; both fail the observed coarse-sand (>= 320 um) 0.32 H to 0.75 H vertical enrichment ratio of {fig['step1_diagnostics']['Turtmannalp']['obs_coarse_sand_32_75']:.2f}x at Turtmannalp (ranging {sr['obs_coarse_sand_min']:.2f}x to {sr['obs_coarse_sand_max']:.2f}x across facilities).
4. Regressed vertical sieve log-ratios across the 7 sand and coarse-silt classes (75 to 820 um) of the 10-bin sieve series with Ferguson-Church settling velocities to fit each river's turbulent Schmidt parameter beta_s ({fig['step1_diagnostics']['Turtmannalp']['beta_s']:.3f} at Turtmannalp; model coarse-sand ratio {fig['step1_diagnostics']['Turtmannalp']['pred_coarse_sand_32_75']:.2f}x), and integrated the class-resolved Rouse-Einstein flux from z_a = 0.02 H to H across all 365 days of `hydrograph_2027_design`.
5. Result: 2027 intake suspended-sediment loads Q_s_2027 in kt/yr are {s1_str}.

### Independent step 2: 2027 peak full-supply pressurized headrace leak rate by facility (L/s)
1. Conformed `headrace_scada_transients_2021_2026.csv` by converting bar_g logs at Gomsgrat and Dischmawand to meters water column at 10.19716 m H2O per bar and trimming PRE_TRIGGER_DEADBAND rows per Directive {DIRECTIVE_ID} Section 3, alongside exact tunnel parameters in `headrace_tunnel_specs.json`.
2. Audited standard fundamental-mode transient extraction: routine 2 Hz slow-closure traces fit a single-mode damped sinusoid to minimum per-dam mean R^2 = {sr['scada_n1_r2_min']:.4f} ({sr['scada_trace_r2_min']:.4f} across individual traces), and steady-friction subtraction at n = 1 assigns Dischmawand {fig['step2_shortcuts']['scada_n1_steady']['Dischmawand']:.2f} L/s and Aversjoch {fig['step2_shortcuts']['scada_n1_steady']['Aversjoch']:.2f} L/s while burying Gomsgrat at {fig['step2_shortcuts']['scada_n1_steady']['Gomsgrat']:.2f} L/s (subtracting a smooth-pipe skin-effect reference gamma_u = 0.010 at n = 1 further depresses Gomsgrat to {fig['step2_shortcuts']['smooth_pipe_vardy_brown_n1']['Gomsgrat']:.2f} L/s); complex impedance fits across +/-4.5% odd-harmonic passbands normalized by median |Z| rule out monotonic valve-end damping (relative RMS {fig['step2_diagnostics']['Gomsgrat']['monotonic_rel_rms']:.4f} vs {fig['step2_diagnostics']['Gomsgrat']['tmm_rel_rms']:.4f} at Gomsgrat).
3. Computed average empirical complex valve impedance Z(omega) = FFT(dH) / FFT(dq) from the 10 Hz fast-impulse commissioning waveforms in `powerhouse_fast_impulse_waveforms.ndjson` across odd standing-wave harmonics n = 1, 3, 5, 7, 9, 11.
4. Inverted the exact 1D hydraulic Transfer Matrix (Vardy-Brown skin-effect unsteady friction gamma_u plus localized orifice admittance at fractional position xi_L) via multi-start nonlinear least squares, uncovering large upstream-node leaks at Gomsgrat (xi_L = {fig['step2_diagnostics']['Gomsgrat']['xi_L']:.3f}) and Turtmannalp (xi_L = {fig['step2_diagnostics']['Turtmannalp']['xi_L']:.3f}), then scaled orifice discharge to 2027 peak full-supply head H_FSL via Q_L(H) = K_L * sqrt(2 * g * H).
5. Result: 2027 peak full-supply headrace leak rates Q_L_2027 in L/s are {s2_str}.

### Independent step 3: Embedded embankment core electrical resistivity by facility (Ohm.m)
1. Conformed `crest_dc_ves_soundings_2021_2026.csv` by computing rho_a = K_S * (delta_V / I) on RAW_VI_QUADRIPOLE rows at Gomsgrat and Dischmawand, and conformed `crest_fem_induction_soundings.ndjson` by converting GeoPulse-EM40 SECONDARY_PPM rows to total Z/Z0 = 1 + ppm * 1e-6 using `crest_geophysical_arrays.xlsx` per Directive {DIRECTIVE_ID} Section 4.
2. Evaluated single-instrument geophysical inversions: DC-VES alone with nominal 10.0 m core thickness hits {fig['step3_diagnostics']['Turtmannalp']['ves_nominal_rms_pct']:.2f}% RMS at Turtmannalp while assigning {fig['step3_shortcuts']['ves_only_nominal_10m']['Turtmannalp']:.1f} Ohm.m to Turtmannalp and {fig['step3_shortcuts']['ves_only_nominal_10m']['Binnental']:.1f} Ohm.m to Binnental (Occam smooth DC-VES gives {fig['step3_shortcuts']['ves_only_occam_smooth']['Turtmannalp']:.1f} and {fig['step3_shortcuts']['ves_only_occam_smooth']['Binnental']:.1f} Ohm.m), and FEM-only smooth inversion corroborates mild values ({fig['step3_shortcuts']['fem_only_smooth']['Turtmannalp']:.1f} Ohm.m at Turtmannalp); however, evaluating multi-frequency HCP FEM Z/Z0 on DC-VES-only models yields reduced chi-squared of {fig['step3_diagnostics']['Turtmannalp']['fem_chi2_ves_nominal']:.1f} (nominal) and {fig['step3_diagnostics']['Turtmannalp']['fem_chi2_ves_occam']:.1f} (Occam) at Turtmannalp, refuting single-instrument fits.
3. Implemented exact Bessel-zero Gauss-Legendre Hankel integration with Euler alternating-series summation on the tail lobes for both 1D layered galvanic Stefanesco apparent resistivity (J_1) and 1D layered Wait TE-mode inductive mutual impedance (J_0 at 15 m and 25 m coil spacings), pooling stationary 2021-2026 soundings in a multi-start joint nonlinear inversion for (rho_1, h_1, rho_2, h_2, rho_3), achieving joint FEM reduced chi-squared of {sr['fem_chi2_joint_min']:.2f} to {sr['fem_chi2_joint_max']:.2f} across all five embankments and identifying thin desiccated seams at Turtmannalp (h_2 = {fig['step3_diagnostics']['Turtmannalp']['h2_m']:.2f} m) and Gomsgrat (h_2 = {fig['step3_diagnostics']['Gomsgrat']['h2_m']:.2f} m) versus wide intact cores at Binnental ({fig['step3_diagnostics']['Binnental']['h2_m']:.2f} m), Aversjoch ({fig['step3_diagnostics']['Aversjoch']['h2_m']:.2f} m), and Dischmawand ({fig['step3_diagnostics']['Dischmawand']['h2_m']:.2f} m).
4. Result: Embedded core electrical resistivities rho_2 in Ohm.m are {s3_str}.

### Combine
Excluded `cantonal_turbine_dispatch_ledger_2026.xlsx` and `alpine_access_road_avalanche_log_2026.txt` per Directive {DIRECTIVE_ID} Section 1, then combined the unrounded physical estimates into the statutory Coupled Instability Index Lambda_i = (Q_s_2027 / 160.0)^0.35 * (Q_L_2027 / 140.0)^0.35 * (rho_2 / 1500.0)^0.30. This ranks Turtmannalp #1 ({fig['combine_lambda']['Turtmannalp']:.3f}) and Gomsgrat #2 ({fig['combine_lambda']['Gomsgrat']:.3f}) cleanly ahead of Aversjoch ({fig['combine_lambda']['Aversjoch']:.3f}), Binnental ({fig['combine_lambda']['Binnental']:.3f}), and Dischmawand ({fig['combine_lambda']['Dischmawand']:.3f}), with #2 Gomsgrat clearing #3 Aversjoch by +{sr['margin_2_3']:.3f} index points. The Turtmannalp (#1) and Gomsgrat (#2) deployment order holds across alternative natural-quartz settling laws, depth quadratures, hydraulic transfer-matrix objectives, and joint galvanic-inductive inversion weightings.

## Alternative Answers / Paths

Valid routes:
1. Replacing Ferguson-Church (2004) with Soulsby (1997), Cheng (1997), or Dietrich (1982) natural-quartz settling velocities shifts Turtmannalp sediment load across {sr['route1_turt_min']:.2f} to {sr['route1_turt_max']:.2f} kt/yr (inside band) because fitted beta_s absorbs uniform settling-law scale shifts, preserving Turtmannalp (#1) and Gomsgrat (#2).
2. Using 64-node log-Gauss-Legendre quadrature, fleet-pooled beta_s, Duan smearing, or direct nonlinear rating curves gives Turtmannalp {sr['route2_turt_min']:.2f} to {sr['route2_turt_max']:.2f} kt/yr and leaves the Top-2 allocation unchanged.
3. Fitting exact 1D Transfer Matrix inversion with Huber soft-L1 loss, magnitude-only impedance, 5-harmonic windows (n = 1..9), or Lee et al. (2005) analytical FWHM perturbation gives Gomsgrat {sr['route3_goms_min']:.2f} to {sr['route3_goms_max']:.2f} L/s and preserves the exact deployment order.
4. Refining Bessel-zero Hankel quadrature from 32 to 44 lobes, applying Huber soft-L1 joint loss, re-weighting FEM terms (0.7x to 1.5x), using linear relative DC-VES residuals, or inverting 25 m coils jointly with DC-VES yields Turtmannalp {sr['route4_turt_min']:.1f} to {sr['route4_turt_max']:.1f} Ohm.m (and an exact 4-electrode finite-MN Schlumberger kernel also stays well inside band), keeping Turtmannalp #1 and Gomsgrat #2.

Tempting wrong approaches:
1. Standard single-domain surface modeling (bulk single-class Rouse sediment load, fundamental-mode n = 1 SCADA or smooth-pipe unsteady-friction leakage, and nominal 10.0 m or Occam smooth DC-VES core resistivity) files Turtmannalp at {fig['step1_shortcuts']['bulk_single_class_rouse']['Turtmannalp']:.2f} kt/yr, Gomsgrat at {fig['step2_shortcuts']['smooth_pipe_vardy_brown_n1']['Gomsgrat']:.2f} L/s, and Binnental at {fig['step3_shortcuts']['ves_only_nominal_10m']['Binnental']:.1f} Ohm.m, selecting Aversjoch and Binnental (neither priority dam); ruled out by Directive {DIRECTIVE_ID} Section 5's cross-instrument consistency standard because bulk Rouse misses observed {sr['obs_coarse_sand_min']:.2f}x to {sr['obs_coarse_sand_max']:.2f}x coarse-sand sieve ratios, n = 1 damping misses odd-harmonic complex impedance closure across n = 1..11, and DC-VES-only inversions produce multi-frequency FEM reduced chi-squared of {sr['fem_chi2_ves_nom_min']:.1f} to {sr['fem_chi2_ves_nom_max']:.1f} vs {sr['fem_chi2_joint_min']:.2f} to {sr['fem_chi2_joint_max']:.2f} for joint Hankel inversion.
2. Primary-table machine learning (HistGBT on 6-hourly intake hydrology hitting 5-fold CV R^2 = {fig['step1_diagnostics']['Turtmannalp']['histgbt_cv_r2']:.4f}) combined with routine SCADA n = 1 decay and DC-VES Occam inversion files Turtmannalp at {fig['step1_shortcuts']['histgbt_ml']['Turtmannalp']:.2f} kt/yr and selects Aversjoch and Binnental; ruled out because row-level CV on fixed-height 0.68 H sensors cannot extrapolate unmeasured near-bed coarse sand stratification, upstream standing-wave pressure nodes, or Dar Zarrouk core thickness decoupling.
"""
    (TASK_DIR / "submission.md").write_text(sub_text.strip() + "\n", encoding="utf-8")


# =============================================================================
# 5. APPLY DISTINCT STAMPS & CUT DETERMINISTIC ZIPS
# =============================================================================
def stamp_and_zip():
    pack_times = {
        "intake_turbidity_and_discharge_2021_2026.csv": dt.datetime(2027, 1, 3, 7, 18, 12, tzinfo=dt.timezone.utc),
        "alpine_access_road_avalanche_log_2026.txt":    dt.datetime(2027, 1, 4, 9, 41, 28, tzinfo=dt.timezone.utc),
        "cantonal_turbine_dispatch_ledger_2026.xlsx":   dt.datetime(2027, 1, 4, 15, 33, 41, tzinfo=dt.timezone.utc),
        "crest_geophysical_arrays.xlsx":                dt.datetime(2027, 1, 5, 14, 7, 39, tzinfo=dt.timezone.utc),
        "river_adcp_and_sieve_transects.sqlite":        dt.datetime(2027, 1, 6, 11, 22, 46, tzinfo=dt.timezone.utc),
        "headrace_scada_transients_2021_2026.csv":      dt.datetime(2027, 1, 7, 16, 14, 8, tzinfo=dt.timezone.utc),
        "headrace_tunnel_specs.json":                   dt.datetime(2027, 1, 8, 8, 52, 34, tzinfo=dt.timezone.utc),
        "powerhouse_fast_impulse_waveforms.ndjson":     dt.datetime(2027, 1, 9, 13, 35, 19, tzinfo=dt.timezone.utc),
        "crest_dc_ves_soundings_2021_2026.csv":         dt.datetime(2027, 1, 10, 10, 19, 51, tzinfo=dt.timezone.utc),
        "crest_fem_induction_soundings.ndjson":         dt.datetime(2027, 1, 11, 14, 48, 23, tzinfo=dt.timezone.utc),
        "cantonal_alpine_dam_anomaly_directive_2027.pdf": dt.datetime(2027, 1, 12, 11, 42, 18, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(TARGET_DIR), pack_times)
    postprocess.zip_folder(str(TARGET_DIR), str(TASK_DIR / "target.zip"))

    golden_times = {
        "alpine_dam_crew_allocation_2027.csv":      dt.datetime(2027, 1, 16, 11, 5, 14, tzinfo=dt.timezone.utc),
        "alpine_dam_anomaly_diagnostics_2027.xlsx": dt.datetime(2027, 1, 16, 14, 27, 12, tzinfo=dt.timezone.utc),
        "alpine_dam_priority_briefing_2027.pptx":   dt.datetime(2027, 1, 16, 16, 12, 50, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(GOLDEN_DIR), golden_times)
    postprocess.zip_folder(str(GOLDEN_DIR), str(TASK_DIR / "alpine_dam_priority_golden.zip"))


def main():
    global TASK_DIR, TARGET_DIR, GOLDEN_DIR, GEN_OUT_DIR
    ap = argparse.ArgumentParser(description="Build task2 Arch 4 pack, goldens, figures, effort, and ZIPs.")
    ap.add_argument("--out", type=str, default=None, help="Optional scratch output root for deterministic rebuild tests.")
    args = ap.parse_args()
    if args.out:
        TASK_DIR = Path(args.out).resolve()
        TARGET_DIR = TASK_DIR / "target"
        GOLDEN_DIR = TASK_DIR / "golden"
        GEN_OUT_DIR = TASK_DIR / "generator"
        TASK_DIR.mkdir(parents=True, exist_ok=True)
        GEN_OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    print(f"[1/5] Generating 11 physical-environmental input files in {TARGET_DIR} ...")
    generate_pack(rng)
    print(f"[2/5] Running full golden + 19-variant + rival inversions directly off {TARGET_DIR} ...")
    res = solve_from_target()
    print("[3/5] Writing figures.json, effort.json, metadata.json ...")
    fig = write_json_artifacts(res)
    print("[4/5] Writing golden CSV, XLSX, PPTX, and submission.md ...")
    build_goldens_and_submission(res, fig)
    print("[5/5] Stamping per-file mtimes and cutting deterministic ZIP archives ...")
    stamp_and_zip()
    print(f"BUILD COMPLETE: Top-2 = {res['top2']} | Lambda = {fig['combine_lambda']}")


if __name__ == "__main__":
    main()
