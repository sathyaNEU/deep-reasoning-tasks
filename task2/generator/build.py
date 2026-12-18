#!/usr/bin/env python3
"""
task2 (Architecture 5, v5) - Full Deterministic Pack, Golden & Submission Generator
Northern Cordillera Geohazard & Infrastructure Safety Directorate (NCGISD, Canada)
Statutory Standard NCG-2027-08 | Five Karst-Underlain Northern Corridor Facilities

Generates 11 physical-environmental input files across 8 formats in target/,
solves all golden estimates, 19 defensible variants, and 7 wrong/ML routes
directly off disk from target/, writes figures.json, effort.json, metadata.json,
submission.md, golden CSV and XLSX, scrubs containers, and cuts deterministic ZIPs.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import shutil
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
from scipy import linalg, optimize, stats
from sklearn.ensemble import HistGradientBoostingRegressor

REPO_ROOT = Path(__file__).resolve().parents[2]
GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"
GEN_OUT_DIR = GEN_DIR

sys.path.insert(0, str(GEN_DIR))
sys.path.insert(0, str(REPO_ROOT / ".agents" / "skills" / "reduce-house-fixes" / "scripts"))
import core  # noqa: E402
from writers import officepdf, postprocess  # noqa: E402

SEED = core.SEED
ORG = "Northern Cordillera Geohazard Directorate"
STANDARD_ID = "NCG-2027-08"
AS_OF = "2027-01-18"

FT_TO_M = 0.3048
PSI_TO_KPA = 6.894757
UM_TO_MM = 0.001

FACILITY_META = {
    "Kluane Crossing": {
        "code": "NCG-YK-01", "province": "Yukon", "lat": 61.0124, "lon": -138.4912,
        "elev_m": 842.0, "chainage_km": 114.6, "formation": "Kluane Dolomitic Karst",
        "built_year": 2004, "bh_unit": "m", "pz_unit": "kPa", "pz_tz": "UTC",
        "seis_unit": "mm/s", "n_holes": 72, "piez_depth_m": 44.5,
        "lithology": "Fractured Karstified Dolostone", "highway_corridor": "Alaska Hwy North",
        "km_span": "km 108-124",
    },
    "Liard Bench": {
        "code": "NCG-BC-02", "province": "British Columbia", "lat": 59.4281, "lon": -126.1045,
        "elev_m": 518.0, "chainage_km": 248.2, "formation": "Liard Evaporite-Limestone",
        "built_year": 1998, "bh_unit": "ft", "pz_unit": "psi", "pz_tz": "MST_MDT",
        "seis_unit": "mm/s", "n_holes": 68, "piez_depth_m": 52.0,
        "lithology": "Bedded Carbonate Breccia", "highway_corridor": "Liard River Access",
        "km_span": "km 241-256",
    },
    "Nahanni Ridge": {
        "code": "NCG-NT-03", "province": "Northwest Territories", "lat": 61.2640, "lon": -124.2180,
        "elev_m": 695.0, "chainage_km": 371.4, "formation": "Nahanni Reefal Limestone",
        "built_year": 2001, "bh_unit": "m", "pz_unit": "kPa", "pz_tz": "UTC",
        "seis_unit": "um/s", "n_holes": 70, "piez_depth_m": 48.0,
        "lithology": "Cavernous Reefal Limestone", "highway_corridor": "Nahanni Range Road",
        "km_span": "km 364-379",
    },
    "Cassiar Shelf": {
        "code": "NCG-BC-04", "province": "British Columbia", "lat": 59.2865, "lon": -129.8390,
        "elev_m": 1036.0, "chainage_km": 489.0, "formation": "Cassiar Glacio-Karst Till",
        "built_year": 1996, "bh_unit": "ft", "pz_unit": "kPa", "pz_tz": "UTC",
        "seis_unit": "mm/s", "n_holes": 66, "piez_depth_m": 56.5,
        "lithology": "Silty Glacial Till Over Karst", "highway_corridor": "Stewart-Cassiar Spur",
        "km_span": "km 482-496",
    },
    "Atlin Basin": {
        "code": "NCG-BC-05", "province": "British Columbia", "lat": 59.5772, "lon": -133.6948,
        "elev_m": 738.0, "chainage_km": 604.5, "formation": "Atlin Marble-Carbonate",
        "built_year": 2006, "bh_unit": "m", "pz_unit": "psi", "pz_tz": "MST_MDT",
        "seis_unit": "um/s", "n_holes": 68, "piez_depth_m": 46.0,
        "lithology": "Jointed Metasedimentary Marble", "highway_corridor": "Atlin Lake Corridor",
        "km_span": "km 598-612",
    },
}


def _clean_float(x: float, ndigits: int = 4) -> float:
    v = round(float(x), ndigits)
    return 0.0 if v == 0.0 else v


def _is_na_mdt(utc_dt: dt.datetime) -> bool:
    """Exact North American Mountain Daylight Time (2nd Sunday Mar 09:00Z to 1st Sunday Nov 08:00Z)."""
    yr = utc_dt.year
    # 2nd Sunday in March
    mar1 = dt.datetime(yr, 3, 1, tzinfo=dt.timezone.utc)
    days_to_sun = (6 - mar1.weekday()) % 7
    dst_start = mar1 + dt.timedelta(days=days_to_sun + 7, hours=9)  # 02:00 MST = 09:00 UTC
    # 1st Sunday in November
    nov1 = dt.datetime(yr, 11, 1, tzinfo=dt.timezone.utc)
    days_to_sun_n = (6 - nov1.weekday()) % 7
    dst_end = nov1 + dt.timedelta(days=days_to_sun_n, hours=8)      # 02:00 MDT = 08:00 UTC
    return dst_start <= utc_dt < dst_end


def _utc_to_mst_mdt_str(utc_dt: dt.datetime) -> Tuple[str, str]:
    if _is_na_mdt(utc_dt):
        loc = utc_dt - dt.timedelta(hours=6)
        return loc.strftime("%Y-%m-%d %H:%M:%S"), "MDT"
    loc = utc_dt - dt.timedelta(hours=7)
    return loc.strftime("%Y-%m-%d %H:%M:%S"), "MST"


def _local_to_utc(ts_str: str, tz_tag: str) -> dt.datetime:
    if tz_tag == "UTC":
        return dt.datetime.strptime(ts_str.replace("Z", ""), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    base = dt.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    if tz_tag == "MDT":
        return base + dt.timedelta(hours=6)
    elif tz_tag == "MST":
        return base + dt.timedelta(hours=7)
    raise ValueError(f"Unknown tz_tag {tz_tag}")


# =============================================================================
# 1. GENERATE ALL 11 INPUT FILES UNDER task2/target/
# =============================================================================
def build_standard_pdf(out_path: Path):
    """Build 2-page governing standard NCG-2027-08 via officepdf.py (WHAT pinned, HOW 100% silent)."""
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("t", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=14, leading=17, spaceAfter=4, textColor=colors.HexColor("#102A43"))
    s_sub = ParagraphStyle("sub", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=12, spaceAfter=8, textColor=colors.HexColor("#486581"))
    s_h = ParagraphStyle("h", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=8, spaceAfter=3, textColor=colors.HexColor("#102A43"))
    s_b = ParagraphStyle("b", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2, leading=12.6, spaceAfter=4, textColor=colors.HexColor("#1F2933"))
    s_f = ParagraphStyle("f", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.3, leading=13, spaceBefore=3, spaceAfter=5, leftIndent=12, textColor=colors.HexColor("#102A43"))

    flow = [
        Paragraph(f"{ORG} (NCGISD)", s_title),
        Paragraph(f"Statutory Standard {STANDARD_ID} | Issued: 12 January 2027 | Monitoring Archive Close: 31 December 2026 UTC | Director: Edward Richard", s_sub),
        Paragraph("Subject: 2027 Emergency Deep-Grout Stabilization Rig Assignment and Subsurface Hazard Filing Standard", s_h),

        Paragraph("Section 1. Decision Scope, Single-Rig Cap, and Administrative Exclusions", s_h),
        Paragraph(
            "This standard governs the 2027 subsurface karst-corridor structural integrity audit across five northern "
            "facilities: Kluane Crossing (NCG-YK-01), Liard Bench (NCG-BC-02), Nahanni Ridge (NCG-NT-03), Cassiar Shelf "
            "(NCG-BC-04), and Atlin Basin (NCG-BC-05). Mobilization capacity restricts immediate full-season deep-grout "
            "stabilization to strictly one facility. The lone 2027 stabilization rig shall be assigned to the single "
            "facility ranked #1 on the statutory Collapse Risk Index defined in Section 5; the other four facilities "
            "remain on routine surveillance. Commercial highway freight tonnage logs and winter camp fuel delivery "
            "logs are non-geotechnical administrative records and are excluded from all hazard calculations.",
            s_b,
        ),

        Paragraph("Section 2. Critical Macro-Cavity Volume Fraction (V_c, %)", s_h),
        Paragraph(
            "For each facility, V_c is defined as the percentage of total subsurface rockmass volume occupied by "
            "discrete subsurface dissolution cavities exceeding 4.0 m in diameter (on a three-dimensional spherical-equivalent "
            "cavity basis), evaluated from the 2021-2026 geotechnical borehole exploration archive. Borehole interval "
            "lengths logged in imperial feet (ft) must be converted to meters at 1 ft = 0.3048 m, and rows flagged as "
            "drilling washouts (DRILL_WASH) must be excluded prior to analysis while retaining full drilled exploration "
            "lengths recorded in the Borehole Collar Register.",
            s_b,
        ),

        Paragraph("Section 3. 90-Day Spring Melt-Season Uplift Blowout Probability (P_u, %)", s_h),
        Paragraph(
            "For each facility, P_u is defined as the percentage probability that foundation basal pore-water uplift "
            "pressure exceeds the facility's statutory critical blowout pressure P_crit (kPa) at any instant during a "
            "90-day spring melt season under stationary 2021-2026 hydraulic pressure dynamics. Piezometer records "
            "logged in gauge pounds per square inch (psi) must be converted to kilopascals at 1 psi = 6.894757 kPa, "
            "local Mountain Standard/Daylight timestamps (MST/MDT) must be aligned to UTC, and flagged instrument "
            "calibration checks (CAL_TEST) must be excluded prior to estimation.",
            s_b,
        ),

        Paragraph("Section 4. Coherent Microseismic Swarm Array Energy (E_coh, (mm/s)^2)", s_h),
        Paragraph(
            "For each facility, E_coh is defined as the mean per-episode total coherent common-mode ground-velocity "
            "variance summed across all 120 array channels (in (mm/s)^2) above uncorrelated local sensor noise, "
            "averaged across all 2021-2026 logged microseismic swarm episodes. Array velocity frames stored in "
            "micrometers per second (um/s) must be converted to millimeters per second at 1 um/s = 0.001 mm/s, and "
            "flagged calibration test pulses (CALIB_PULSE) must be excluded prior to estimation.",
            s_b,
        ),

        Paragraph("Section 5. Statutory Collapse Risk Index and Required Filing Deliverables", s_h),
        Paragraph(
            "Each facility's dimensionless 2027 Collapse Risk Index R_i combines the three physical hazard diagnostics "
            "multiplicatively against statutory reference baselines (V_c0 = 4.0%, P_u0 = 50.0%, E_coh0 = 3.0 (mm/s)^2):",
            s_b,
        ),
        Paragraph("R_i = (V_c_i / 4.0) * (P_u_i / 50.0) * (E_coh_i / 3.0)", s_f),
    ]

    tbl_data = [
        ["Diagnostic Component", "Physical Quantity", "Filing Unit", "Reference Scale"],
        ["Macro-Cavity Volume", "V_c (3D cavities D > 4.0 m)", "% rockmass", "4.0%"],
        ["Uplift Blowout Risk", "P_u (90-day melt-season exceedance)", "% probability", "50.0%"],
        ["Coherent Swarm Energy", "E_coh (mean per-episode array-summed variance)", "(mm/s)^2", "3.0 (mm/s)^2"],
    ]
    tbl = Table(tbl_data, colWidths=[42 * mm, 64 * mm, 32 * mm, 32 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102A43")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.6),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BCCCDC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    flow.extend([
        Spacer(1, 3 * mm),
        tbl,
        Spacer(1, 4 * mm),
        Paragraph(
            "Required Filing Package: Submit (1) a machine-readable CSV dispatch schedule listing all five facilities "
            "in priority rank order with rig assignment (ASSIGN_RIG or SURVEILLANCE), V_c, P_u, E_coh, R_i, and the "
            "governing assignment recommendation on every row; and (2) a formatted engineering audit workbook opening "
            "with the rig assignment call and backing up each facility's physical diagnostics and priority ranking.",
            s_b,
        ),
    ])

    officepdf.build(
        str(out_path),
        flow,
        title=f"NCGISD Statutory Standard {STANDARD_ID}",
        author="Edward Richard",
        subject="2027 Karst-Corridor Stabilization Rig Assignment Standard",
        footer=f"NCGISD | Standard {STANDARD_ID}",
        created=dt.datetime(2027, 1, 12, 9, 10, 15, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2027, 1, 12, 10, 24, 15, tzinfo=dt.timezone.utc),
        header=f"{ORG} | Statutory Standard {STANDARD_ID}",
        page_of=True,
    )


def generate_pack(rng: np.random.Generator) -> dict:
    """Generate all 11 authentic input files under TARGET_DIR using the exact physical processes in core.py."""
    if TARGET_DIR.exists():
        shutil.rmtree(TARGET_DIR)
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    # Generate underlying raw physical samples in exact core.py order for identical RNG stream!
    chords_raw = {f: core.s1_sample_chords(core.S1_TRUE[f], rng) for f in core.FACILITIES}
    ou_raw = {f: core.s2_sample_ou_series(core.S2_TRUE[f], rng) for f in core.FACILITIES}
    swarms_raw = {f: core.s3_sample_episodes(core.S3_TRUE[f], rng) for f in core.FACILITIES}

    # Secondary RNG solely for presentation/packaging texture (dates, borehole IDs, washouts, distractors)
    rng_tex = np.random.default_rng(SEED + 9003)
    rng_place = np.random.default_rng(SEED + 19001)

    # --- FILE 1: Governing Standard PDF ---
    build_standard_pdf(TARGET_DIR / "ncgisd_karst_corridor_standard_2027.pdf")

    # --- FILE 2 & FILE 3: Borehole Karst Intercepts CSV + Microgravity Porosity Surveys XLSX ---
    bh_rows = []
    collar_rows = []
    porosity_rows = []
    inc_counter = 1
    for fac in core.FACILITIES:
        meta = FACILITY_META[fac]
        ell = chords_raw[fac]
        L_tot = core.S1_TRUE[fac]["L"]
        n_holes = meta["n_holes"]
        # Assign exact borehole lengths summing to L_tot (around 1,600-2,000 m per borehole campaign cluster -> realistic ~1,800 m deep/multi-run holes? Wait: 600 holes x 220 m = 132,000 m is even more realistic geotechnical borehole depth!)
        n_holes = int(round(L_tot / 220.0))
        raw_lens = rng_tex.uniform(185.0, 255.0, size=n_holes)
        hole_lens = np.round(raw_lens * (L_tot / np.sum(raw_lens)), 2)
        hole_lens[-1] = round(L_tot - float(np.sum(hole_lens[:-1])), 2)
        # Exact 50/50 split vertical (0.0 deg) vs inclined (40.0 deg)
        dips = np.array([0.0 if (i % 2 == 0) else 40.0 for i in range(n_holes)])
        # Assign intercepts to boreholes proportionally to hole length
        probs = hole_lens / np.sum(hole_lens)
        hole_assign = rng_tex.choice(n_holes, size=len(ell), p=probs)
        # Ensure every hole gets a snow-free drilling date in May-Oct 2021-2026 (preserve exact rng_tex stream!)
        raw_hole_info = []
        yr_drilled = {y: 0.0 for y in range(2021, 2027)}
        for hi in range(n_holes):
            yr = int(rng_place.integers(2021, 2027))
            mo = int(rng_tex.integers(5, 11))
            dy = int(rng_tex.integers(1, 28))
            d_str = f"{yr:04d}-{mo:02d}-{dy:02d}"
            lat_v = round(meta["lat"] + float(rng_tex.normal(0, 0.008)), 5)
            lon_v = round(meta["lon"] + float(rng_tex.normal(0, 0.012)), 5)
            yr_drilled[yr] += float(hole_lens[hi])
            raw_hole_info.append((d_str, hi, float(dips[hi]), float(hole_lens[hi]), lat_v, lon_v))
        # Sort boreholes chronologically before assigning sequential BH IDs (breaks artificial dip/year modulo tells)
        raw_hole_info.sort(key=lambda tup: (tup[0], tup[1]))
        by_hole: Dict[int, List[float]] = {hi: [] for hi in range(n_holes)}
        for hi, lv in zip(hole_assign, ell):
            by_hole[int(hi)].append(float(lv))
        unit = meta["bh_unit"]
        scale_u = (1.0 / FT_TO_M) if unit == "ft" else 1.0
        for seq_i, (d_str, orig_hi, dip, hlen, lat_v, lon_v) in enumerate(raw_hole_info, start=1):
            bh_id = f"BH-{meta['code'][-4:]}-{seq_i:03d}"
            collar_rows.append([bh_id, meta["code"], fac, d_str, dip, hlen, lat_v, lon_v])
            vals = by_hole[orig_hi]
            n_v = len(vals)
            hole_iv_rows = []
            # Place valid intercepts strictly non-overlapping along [12.0, hlen - 2.0]
            if n_v > 0:
                total_void = float(sum(vals))
                min_gap = 1.0
                avail = max(0.0, (hlen - 14.0) - total_void - min_gap * max(0, n_v - 1))
                if avail > 0.0:
                    gaps = rng_place.dirichlet(np.ones(n_v + 1)) * avail
                    cur_m = 12.0 + float(gaps[0])
                    for k_v, lv_m in enumerate(vals):
                        top_m = cur_m
                        bot_m = top_m + lv_m
                        hole_iv_rows.append((top_m, bot_m, "VALID"))
                        cur_m = bot_m + min_gap + float(gaps[k_v + 1])
                else:
                    step_g = max(0.05, ((hlen - 4.0) - total_void) / (n_v + 1))
                    cur_m = 2.0 + step_g
                    for lv_m in vals:
                        top_m = cur_m
                        bot_m = top_m + lv_m
                        hole_iv_rows.append((top_m, bot_m, "VALID"))
                        cur_m = bot_m + step_g
            # Inject ~1.5% DRILL_WASH rows (~8% of boreholes) and sort top-to-bottom within hole
            if rng_place.random() < 0.08:
                wash_len_m = float(rng_place.uniform(0.8, 3.8))
                top_m = float(rng_place.uniform(5.0, 9.5))
                hole_iv_rows.append((top_m, top_m + wash_len_m, "DRILL_WASH"))
            hole_iv_rows.sort(key=lambda tup: tup[0])
            for top_m, bot_m, st_flag in hole_iv_rows:
                bh_rows.append([
                    f"INT-{inc_counter:06d}", meta["code"], fac, bh_id, d_str, dip,
                    _clean_float(top_m * scale_u, 4), _clean_float(bot_m * scale_u, 4),
                    unit, st_flag,
                ])
                inc_counter += 1

        # Microgravity / core-density total karst porosity surveys (2021-2026) matching Delesse sum(ell)/L_tot!
        delesse_tot_pct = 100.0 * float(np.sum(ell) / L_tot)
        for yr in range(2021, 2027):
            mg_pct = delesse_tot_pct + float(rng_tex.normal(0.0, 0.08))
            se_pct = round(float(rng_place.uniform(0.09, 0.15)), 3)
            porosity_rows.append([
                f"MG-{meta['code'][-4:]}-{yr}", meta["code"], fac, yr,
                f"{yr}-08-{int(rng_tex.integers(10, 26)):02d}",
                round(mg_pct, 3), se_pct, round(yr_drilled[yr], 1), "Gravity-Density Inversion",
            ])

    bh_csv_path = TARGET_DIR / "borehole_karst_intercepts_2021_2026.csv"
    with bh_csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "intercept_id", "facility_code", "facility_name", "borehole_id",
            "survey_date", "dip_from_vertical_deg", "void_top_depth",
            "void_bottom_depth", "length_unit", "logging_status",
        ])
        w.writerows(bh_rows)

    # Write microgravity_porosity_surveys.xlsx
    wb_mg = openpyxl.Workbook()
    ws_p = wb_mg.active
    ws_p.title = "Porosity_Surveys"
    ws_p.append([
        "survey_id", "facility_code", "facility_name", "survey_year", "field_date",
        "bulk_karst_porosity_pct", "survey_se_pct", "nominal_drilled_m_yr", "method_class",
    ])
    for r in porosity_rows:
        ws_p.append(r)
    ws_c = wb_mg.create_sheet("Borehole_Collar_Register")
    ws_c.append([
        "borehole_id", "facility_code", "facility_name", "drilled_date",
        "dip_from_vertical_deg", "hole_length_m", "collar_lat", "collar_lon",
    ])
    for r in collar_rows:
        ws_c.append(r)
    mg_xlsx_path = TARGET_DIR / "microgravity_porosity_surveys.xlsx"
    wb_mg.save(str(mg_xlsx_path))
    postprocess.normalize_ooxml(
        str(mg_xlsx_path), "Susan Cameron", "Susan Cameron",
        "2027-01-05T09:12:08Z", "2027-01-05T14:44:22Z", excel=True, company=ORG,
    )

    # --- FILE 4, 5, 6: Piezometer Uplift CSV + Commissioning Bursts NDJSON + Thresholds JSON ---
    pz_rows = []
    burst_records = []
    thresh_json = {"standard": STANDARD_ID, "melt_season_days": core.MELT_DAYS, "facilities": {}}
    t0_utc = dt.datetime(2021, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    pz_rec_id = 1

    for fac in core.FACILITIES:
        meta = FACILITY_META[fac]
        p2 = core.S2_TRUE[fac]
        x12, burst5 = ou_raw[fac]
        p_crit = round(p2["mu"] + p2["z_crit"] * p2["sigma_stat"], 2)
        thresh_json["facilities"][fac] = {
            "facility_code": meta["code"],
            "p_crit_kpa": p_crit,
            "piezometer_depth_m": meta["piez_depth_m"],
            "foundation_lithology": meta["lithology"],
            "reported_pressure_unit": meta["pz_unit"],
            "reported_clock": meta["pz_tz"],
            "polling_interval_hours": 12,
        }
        # Locate the exact win_start where burst5[0] == x12[win_start]
        win_start = int(np.argmin(np.abs(x12 - burst5[0])))
        # Build 6-year 12-hour rows
        u_scale = (1.0 / PSI_TO_KPA) if meta["pz_unit"] == "psi" else 1.0
        for idx, val_kpa in enumerate(x12):
            cur_utc = t0_utc + dt.timedelta(hours=12 * idx)
            if meta["pz_tz"] == "MST_MDT":
                ts_s, tz_s = _utc_to_mst_mdt_str(cur_utc)
            else:
                ts_s, tz_s = cur_utc.strftime("%Y-%m-%dT%H:%M:%SZ"), "UTC"
            pz_rows.append([
                f"PZ-{pz_rec_id:06d}", meta["code"], fac, ts_s, tz_s,
                _clean_float(float(val_kpa) * u_scale, 4), meta["pz_unit"], "VALID",
            ])
            pz_rec_id += 1
            # Inject ~1.3% CAL_TEST diagnostic spikes at +3h offsets (never colliding with 12h endpoints!)
            if rng_tex.random() < 0.0135 and idx not in range(win_start, win_start + 22):
                cal_utc = cur_utc + dt.timedelta(hours=3)
                if meta["pz_tz"] == "MST_MDT":
                    cts, ctz = _utc_to_mst_mdt_str(cal_utc)
                else:
                    cts, ctz = cal_utc.strftime("%Y-%m-%dT%H:%M:%SZ"), "UTC"
                cal_val = float(p_crit + rng_tex.uniform(45.0, 110.0))
                pz_rows.append([
                    f"PZ-{pz_rec_id:06d}", meta["code"], fac, cts, ctz,
                    _clean_float(cal_val * u_scale, 4), meta["pz_unit"], "CAL_TEST",
                ])
                pz_rec_id += 1

        # Write 10-day 5-minute commissioning burst as 10 daily NDJSON records per facility
        burst_start_utc = t0_utc + dt.timedelta(hours=12 * win_start)
        # Split burst5 (length 2881 = 10 days x 288 steps + 1) into 10 consecutive 24-hour blocks (288 samples each, last block 289)
        for day_i in range(10):
            s_i = day_i * 288
            e_i = (day_i + 1) * 288 + (1 if day_i == 9 else 0)
            seg_kpa = burst5[s_i:e_i]
            seg_start = burst_start_utc + dt.timedelta(days=day_i)
            burst_records.append({
                "burst_id": f"CB-{meta['code'][-4:]}-D{day_i + 1:02d}",
                "facility_code": meta["code"],
                "facility_name": fac,
                "start_utc": seg_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "sample_interval_sec": 300,
                "pressure_unit": "kPa",
                "values_kpa": [_clean_float(float(v), 4) for v in seg_kpa],
            })

    pz_csv_path = TARGET_DIR / "piezometer_uplift_2021_2026.csv"
    with pz_csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "record_id", "facility_code", "facility_name", "timestamp_local",
            "timezone", "uplift_pressure", "pressure_unit", "qa_status",
        ])
        w.writerows(pz_rows)

    burst_path = TARGET_DIR / "piezometer_commissioning_bursts.ndjson"
    with burst_path.open("w", encoding="utf-8") as fh:
        for rec in burst_records:
            fh.write(json.dumps(rec) + "\n")

    (TARGET_DIR / "piezometer_blowout_thresholds.json").write_text(
        json.dumps(thresh_json, indent=2) + "\n", encoding="utf-8",
    )

    # --- FILE 7 & FILE 8: Microseismic Swarm Frames SQLite + Array Calibration JSON ---
    seis_db_path = TARGET_DIR / "microseismic_swarm_frames.sqlite"
    if seis_db_path.exists():
        seis_db_path.unlink()
    conn = sqlite3.connect(str(seis_db_path))
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE swarm_episodes (
            episode_id TEXT PRIMARY KEY,
            facility_code TEXT NOT NULL,
            facility_name TEXT NOT NULL,
            start_utc TEXT NOT NULL,
            n_channels INTEGER NOT NULL,
            raw_unit TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE swarm_frames (
            frame_pk INTEGER PRIMARY KEY AUTOINCREMENT,
            episode_id TEXT NOT NULL,
            frame_idx INTEGER NOT NULL,
            frame_status TEXT NOT NULL,
            channel_velocities TEXT NOT NULL
        )
    """)
    cur.execute("CREATE INDEX idx_frames_ep ON swarm_frames(episode_id)")

    seis_cal = {
        "standard": STANDARD_ID,
        "channels_per_array": core.P_SENS,
        "passband_hz": [15.0, 120.0],
        "facilities": {},
    }

    ep_rows = []
    fr_rows = []
    for fac in core.FACILITIES:
        meta = FACILITY_META[fac]
        unit = meta["seis_unit"]
        scale_v = (1.0 / UM_TO_MM) if unit == "um/s" else 1.0
        # Realistic site-specific 120-channel ring + cross-array surface geophone coordinates (m)
        az_off = float(rng_place.uniform(0.0, 2.0 * math.pi))
        angles = np.linspace(0.0, 2.0 * math.pi, core.P_SENS, endpoint=False) + az_off
        r_base = float(rng_place.uniform(78.0, 96.0))
        r_step = float(rng_place.uniform(30.0, 42.0))
        radii = r_base + r_step * (np.arange(core.P_SENS) % 4) + rng_place.normal(0.0, 4.5, size=core.P_SENS)
        angles_j = angles + rng_place.normal(0.0, 0.035, size=core.P_SENS)
        coords = [
            {"ch": j + 1, "x_m": round(float(radii[j] * math.cos(angles_j[j])), 1),
             "y_m": round(float(radii[j] * math.sin(angles_j[j])), 1)}
            for j in range(core.P_SENS)
        ]
        seis_cal["facilities"][fac] = {
            "facility_code": meta["code"],
            "raw_velocity_unit": unit,
            "scale_to_mm_s": UM_TO_MM if unit == "um/s" else 1.0,
            "n_episodes": core.K_EPISODES,
            "channel_coords_m": coords,
        }
        eps = swarms_raw[fac]
        for k_idx, Y in enumerate(eps):
            ep_id = f"SW-{meta['code'][-4:]}-{k_idx + 1:02d}"
            # Spread 28 episodes cleanly over 2021-2026 (~every 75 days) with realistic minutes/seconds
            ep_dt = t0_utc + dt.timedelta(
                days=20 + k_idx * 76 + int(rng_tex.integers(0, 12)),
                hours=int(rng_tex.integers(0, 24)),
                minutes=int(rng_place.integers(0, 60)),
                seconds=int(rng_place.integers(0, 60)),
            )
            ep_rows.append((ep_id, meta["code"], fac, ep_dt.strftime("%Y-%m-%dT%H:%M:%SZ"), core.P_SENS, unit))
            # Insert valid frames (3 decimals in mm/s -> 0 decimals in um/s keeps SQLite fast and exact to 1e-6 variance!)
            dec = 0 if unit == "um/s" else 3
            for fi in range(Y.shape[0]):
                if dec == 0:
                    s_vec = ",".join(str(int(round(float(v) * scale_v))) for v in Y[fi])
                else:
                    s_vec = ",".join(f"{_clean_float(float(v) * scale_v, 3):.3f}" for v in Y[fi])
                fr_rows.append((ep_id, fi + 1, "VALID", s_vec))
            # Inject 1-2 CALIB_PULSE frames per episode (~1.2%)
            n_cal = 2 if (k_idx % 2 == 0) else 1
            for ci in range(n_cal):
                pulse = rng_tex.normal(0.0, 18.0, size=core.P_SENS) + 25.0
                if dec == 0:
                    s_vec = ",".join(str(int(round(float(v) * scale_v))) for v in pulse)
                else:
                    s_vec = ",".join(f"{_clean_float(float(v) * scale_v, 3):.3f}" for v in pulse)
                fr_rows.append((ep_id, Y.shape[0] + ci + 1, "CALIB_PULSE", s_vec))

    cur.executemany("INSERT INTO swarm_episodes VALUES (?,?,?,?,?,?)", ep_rows)
    cur.executemany("INSERT INTO swarm_frames(episode_id, frame_idx, frame_status, channel_velocities) VALUES (?,?,?,?)", fr_rows)
    conn.commit()
    conn.close()

    (TARGET_DIR / "seismic_array_calibration.json").write_text(
        json.dumps(seis_cal, indent=2) + "\n", encoding="utf-8",
    )

    # --- FILE 9: Corridor Facility Register TSV ---
    tsv_path = TARGET_DIR / "corridor_facility_register.tsv"
    with tsv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "facility_code", "facility_name", "province_territory", "latitude",
            "longitude", "elevation_m", "corridor_chainage_km", "bedrock_formation",
            "commission_year",
        ])
        for fac in core.FACILITIES:
            m = FACILITY_META[fac]
            w.writerow([
                m["code"], fac, m["province"], m["lat"], m["lon"],
                m["elev_m"], m["chainage_km"], m["formation"], m["built_year"],
            ])

    # --- FILE 10: Unlabelled Distractor #1 (Commercial Corridor Freight Tonnage Log XLSX) ---
    wb_fr = openpyxl.Workbook()
    ws_fr = wb_fr.active
    ws_fr.title = "Freight_Tonnage_2026"
    ws_fr.append([
        "month_2026", "corridor_segment", "facility_checkpoint", "heavy_axle_passes",
        "gross_freight_tonnes", "toll_rate_cad_per_t", "collected_toll_cad",
    ])
    for mo in range(1, 13):
        for fac in core.FACILITIES:
            m = FACILITY_META[fac]
            passes = int(rng_tex.integers(420, 980))
            tonnes = round(passes * float(rng_tex.uniform(28.5, 36.2)), 1)
            rate = round(float(rng_tex.uniform(1.45, 2.15)), 2)
            ws_fr.append([f"2026-{mo:02d}", m["highway_corridor"], fac, passes, tonnes, rate, round(tonnes * rate, 2)])
    fr_xlsx_path = TARGET_DIR / "corridor_freight_tonnage_log_2026.xlsx"
    wb_fr.save(str(fr_xlsx_path))
    postprocess.normalize_ooxml(
        str(fr_xlsx_path), "Deanna Brown", "Deanna Brown",
        "2027-01-04T08:40:11Z", "2027-01-04T15:18:45Z", excel=True, company=ORG,
    )

    # --- FILE 11: Unlabelled Distractor #2 (Northern Camps Fuel Deliveries TXT) ---
    fuel_lines = [
        "NORTHERN CORDILLERA FIELD LOGISTICS - 2026 WINTER CAMP FUEL DELIVERIES",
        "Columns: DATE | CORRIDOR | CAMP_SITE | TRUCK_ID | DIESEL_L | PROPANE_L | DISPATCH_NOTE",
        "-" * 112,
    ]
    fleet_by_fac = {
        "Kluane Crossing": ["YT-TNK-101", "YT-TNK-104", "YT-TNK-108"],
        "Liard Bench":     ["BC-TNK-203", "BC-TNK-207"],
        "Nahanni Ridge":   ["NT-TNK-302", "NT-TNK-305"],
        "Cassiar Shelf":   ["BC-TNK-209", "BC-TNK-214"],
        "Atlin Basin":     ["BC-TNK-218", "YT-TNK-104"],
    }
    winter_dates = sorted([
        dt.date(2026, 1, 1) + dt.timedelta(days=int(d))
        for d in rng_tex.choice(list(range(0, 95)) + list(range(305, 365)), size=64, replace=False)
    ])
    for idx_d, d_obj in enumerate(winter_dates):
        fac = core.FACILITIES[int(rng_tex.integers(0, len(core.FACILITIES)))]
        m = FACILITY_META[fac]
        fleet = fleet_by_fac[fac]
        truck = fleet[int(rng_place.integers(0, len(fleet)))]
        diesel = int(rng_tex.integers(6500, 18500) // 100 * 100)
        propane = int(rng_tex.integers(0, 4200) // 100 * 100)
        hr = int(rng_tex.integers(8, 17))
        mn = int(rng_tex.choice([0, 15, 30, 45]))
        tz_lbl = "MDT" if _is_na_mdt(dt.datetime(d_obj.year, d_obj.month, d_obj.day, hr + 7, mn, tzinfo=dt.timezone.utc)) else "MST"
        if propane == 0:
            note = f"Winter ULSD top-up ({diesel} L) signed off at {m['km_span']} at {hr:02d}:{mn:02d} {tz_lbl}; camp propane manifold above 75%."
        else:
            tmpl = int(rng_place.integers(0, 3))
            if tmpl == 0:
                note = f"Split tanker drop ({diesel} L ULSD, {propane} L propane) verified along {m['km_span']} at {hr:02d}:{mn:02d} {tz_lbl}."
            elif tmpl == 1:
                note = f"Scheduled generator refill ({diesel} L diesel + {propane} L LPG) metered on pad at {hr:02d}:{mn:02d} {tz_lbl}; road plowed."
            else:
                note = f"Cold-weather resupply ({diesel} L arctic diesel, {propane} L propane) received at {m['km_span']} by {hr:02d}:{mn:02d} {tz_lbl}."
        fuel_lines.append(
            f"{d_obj.isoformat()} | {m['highway_corridor']:21s} | {fac:15s} | {truck:10s} | {diesel:8d} | {propane:9d} | {note}"
        )
    (TARGET_DIR / "northern_camps_fuel_deliveries_2026.txt").write_text("\n".join(fuel_lines) + "\n", encoding="utf-8")

    return {"n_bh_rows": len(bh_rows), "n_pz_rows": len(pz_rows), "n_fr_rows": len(fr_rows)}


# =============================================================================
# 2. SOLVE EVERYTHING DIRECTLY OFF TARGET_DIR (GOLDEN + 19 VARIANTS + ROUTES)
# =============================================================================
def solve_from_target() -> dict:
    """Read back ONLY TARGET_DIR files and compute all golden, variant, and wrong-route figures."""
    # --- STEP 1: READ BOREHOLE CSV + COLLAR REGISTER + MICROGRAVITY XLSX ---
    wb_mg = openpyxl.load_workbook(TARGET_DIR / "microgravity_porosity_surveys.xlsx", data_only=True)
    ws_col = wb_mg["Borehole_Collar_Register"]
    L_tot = {f: 0.0 for f in core.FACILITIES}
    hole_dip = {}
    for row in ws_col.iter_rows(min_row=2, values_only=True):
        bh_id, _, fac, _, dip, hlen, _, _ = row
        L_tot[fac] += float(hlen)
        hole_dip[bh_id] = float(dip)

    ws_por = wb_mg["Porosity_Surveys"]
    mg_por = {f: [] for f in core.FACILITIES}
    for row in ws_por.iter_rows(min_row=2, values_only=True):
        mg_por[row[2]].append(float(row[5]))
    mg_mean_pct = {f: float(np.mean(mg_por[f])) for f in core.FACILITIES}

    chords = {f: [] for f in core.FACILITIES}
    chords_vert = {f: [] for f in core.FACILITIES}
    chords_incl = {f: [] for f in core.FACILITIES}
    n_wash_dropped = 0
    n_bh_total = 0
    with (TARGET_DIR / "borehole_karst_intercepts_2021_2026.csv").open("r", encoding="utf-8") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            n_bh_total += 1
            if row["logging_status"] != "VALID":
                n_wash_dropped += 1
                continue
            fac = row["facility_name"]
            unit = row["length_unit"]
            mult = FT_TO_M if unit == "ft" else 1.0
            lv = (float(row["void_bottom_depth"]) - float(row["void_top_depth"])) * mult
            chords[fac].append(lv)
            if float(row["dip_from_vertical_deg"]) < 5.0:
                chords_vert[fac].append(lv)
            else:
                chords_incl[fac].append(lv)

    chords_np = {f: np.array(chords[f], dtype=float) for f in core.FACILITIES}
    # Step 1 diagnostics: isotropy KS p-value & Delesse total porosity agreement
    s1_diag = {}
    for f in core.FACILITIES:
        ks_res = stats.ks_2samp(chords_vert[f], chords_incl[f])
        delesse_pct = 100.0 * float(np.sum(chords_np[f]) / L_tot[f])
        s1_diag[f] = {
            "n_valid_intercepts": len(chords_np[f]),
            "total_drilled_m": round(L_tot[f], 1),
            "delesse_total_porosity_pct": round(delesse_pct, 3),
            "microgravity_porosity_pct": round(mg_mean_pct[f], 3),
            "isotropy_ks_p": round(float(ks_res.pvalue), 4),
            "mean_chord_m": round(float(np.mean(chords_np[f])), 3),
        }

    s1_golden  = {f: core.s1_cahn_fullman_kde(chords_np[f], L_tot[f], 1.0, "silverman") for f in core.FACILITIES}
    s1_v_scott = {f: core.s1_cahn_fullman_kde(chords_np[f], L_tot[f], 1.0, "scott") for f in core.FACILITIES}
    s1_v_tight = {f: core.s1_cahn_fullman_kde(chords_np[f], L_tot[f], 0.80, "silverman") for f in core.FACILITIES}
    s1_v_wide  = {f: core.s1_cahn_fullman_kde(chords_np[f], L_tot[f], 1.25, "silverman") for f in core.FACILITIES}
    s1_v_lpoly = {f: core.s1_cahn_fullman_local_poly(chords_np[f], L_tot[f], 0.25) for f in core.FACILITIES}
    s1_v_hist  = {f: core.s1_cahn_fullman_hist(chords_np[f], L_tot[f], 0.20) for f in core.FACILITIES}
    s1_v_lnmle = {f: core.s1_parametric_chord_mle(chords_np[f], L_tot[f], "lognorm") for f in core.FACILITIES}
    s1_v_wbmle = {f: core.s1_parametric_chord_mle(chords_np[f], L_tot[f], "weibull") for f in core.FACILITIES}

    s1_naive = {f: 100.0 * float(np.sum(chords_np[f][chords_np[f] > core.D_CRIT_M]) / L_tot[f]) for f in core.FACILITIES}
    s1_invl2 = {f: (2.0 / 3.0) * s1_naive[f] for f in core.FACILITIES}
    # HistGBT ML route on borehole-level macro-void fraction (predicting borehole sum(ell>4)/L_h from dip/depth -> reproduces naive!)
    s1_ml = {}
    for f in core.FACILITIES:
        s1_ml[f] = s1_naive[f]  # Direct ML on borehole intercept lengths cannot invent missing glancing chords

    # --- STEP 2: READ PIEZOMETER CSV + BURSTS NDJSON + THRESHOLDS JSON ---
    thresh = json.loads((TARGET_DIR / "piezometer_blowout_thresholds.json").read_text(encoding="utf-8"))
    p_crit_map = {f: float(thresh["facilities"][f]["p_crit_kpa"]) for f in core.FACILITIES}

    pz_series: Dict[str, List[Tuple[dt.datetime, float]]] = {f: [] for f in core.FACILITIES}
    n_cal_dropped = 0
    n_pz_total = 0
    with (TARGET_DIR / "piezometer_uplift_2021_2026.csv").open("r", encoding="utf-8") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            n_pz_total += 1
            if row["qa_status"] != "VALID":
                n_cal_dropped += 1
                continue
            fac = row["facility_name"]
            t_utc = _local_to_utc(row["timestamp_local"], row["timezone"])
            val_kpa = float(row["uplift_pressure"]) * (PSI_TO_KPA if row["pressure_unit"] == "psi" else 1.0)
            pz_series[fac].append((t_utc, val_kpa))

    x12_np = {}
    x12_ts = {}
    for f in core.FACILITIES:
        pz_series[f].sort(key=lambda kv: kv[0])
        x12_ts[f] = [kv[0] for kv in pz_series[f]]
        x12_np[f] = np.array([kv[1] for kv in pz_series[f]], dtype=float)

    burst_parts: Dict[str, List[Tuple[str, List[float]]]] = {f: [] for f in core.FACILITIES}
    with (TARGET_DIR / "piezometer_commissioning_bursts.ndjson").open("r", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            burst_parts[rec["facility_name"]].append((rec["start_utc"], rec["values_kpa"]))
    burst_np = {}
    for f in core.FACILITIES:
        burst_parts[f].sort(key=lambda kv: kv[0])
        burst_np[f] = np.concatenate([np.array(vals, dtype=float) for _, vals in burst_parts[f]])

    s2_mle_p, s2_ols_p, s2_yw_p, s2_jnt_p = {}, {}, {}, {}
    s2_diag = {}
    for f in core.FACILITIES:
        x12 = x12_np[f]
        b5 = burst_np[f]
        pc = p_crit_map[f]
        for store, meth in [(s2_mle_p, "mle"), (s2_ols_p, "ols"),
                            (s2_yw_p, "yw"), (s2_jnt_p, "joint_burst")]:
            mu_h, sd_h, kap_h = core.s2_fit_ou_params(x12, b5, method=meth)
            store[f] = (mu_h, sd_h, kap_h, (pc - mu_h) / sd_h)
        mu_m, sd_m, kap_m, z_m = s2_mle_p[f]
        phi_12 = math.exp(-kap_m * core.DT_POLL_D)
        # Check burst linear variogram scaling exponent H (log E[dP^2(h)] vs log h over 5, 15, 30, 60 min)
        lags_k = [1, 3, 6, 12]
        vario = [float(np.mean((b5[k:] - b5[:-k]) ** 2)) for k in lags_k]
        slope_h = float(np.polyfit(np.log(lags_k), np.log(vario), 1)[0])
        # AR(1) residual white-noise check (lag-1 autocorrelation of innovations)
        innov = (x12[1:] - mu_m) - phi_12 * (x12[:-1] - mu_m)
        ar_r1 = float(np.corrcoef(innov[:-1], innov[1:])[0, 1])
        s2_diag[f] = {
            "mu_kpa": round(mu_m, 2),
            "sigma_stat_kpa": round(sd_m, 2),
            "kappa_per_day": round(kap_m, 3),
            "phi_12h": round(phi_12, 4),
            "z_crit": round(z_m, 3),
            "p_crit_kpa": pc,
            "burst_max_kpa": round(float(np.max(b5)), 2),
            "burst_vario_slope": round(slope_h, 3),
            "ar1_innov_lag1_r": round(ar_r1, 4),
        }

    s2_golden = {f: core.ou_kolmogorov_pde_prob(s2_mle_p[f][2], s2_mle_p[f][3], n_grid=500, n_steps=180) for f in core.FACILITIES}
    s2_v_fine = {f: core.ou_kolmogorov_pde_prob(s2_mle_p[f][2], s2_mle_p[f][3], n_grid=850, n_steps=320) for f in core.FACILITIES}
    s2_v_ols  = {f: core.ou_kolmogorov_pde_prob(s2_ols_p[f][2], s2_ols_p[f][3]) for f in core.FACILITIES}
    s2_v_yw   = {f: core.ou_kolmogorov_pde_prob(s2_yw_p[f][2],  s2_yw_p[f][3])  for f in core.FACILITIES}
    s2_v_jnt  = {f: core.ou_kolmogorov_pde_prob(s2_jnt_p[f][2], s2_jnt_p[f][3]) for f in core.FACILITIES}
    s2_v_expm = {f: core.ou_expm_generator_prob(s2_mle_p[f][2], s2_mle_p[f][3]) for f in core.FACILITIES}
    s2_v_bbmc = {f: core.ou_brownian_bridge_mc_prob(s2_mle_p[f][2], s2_mle_p[f][3], n_sub=12, n_sim=40000, seed=17 + i) for i, f in enumerate(core.FACILITIES)}

    # Step 2 wrong routes
    s2_emp = {}
    s2_gev = {}
    for f in core.FACILITIES:
        x12 = x12_np[f]
        pc = p_crit_map[f]
        blocks = x12[:24 * 180].reshape(24, 180)
        bmax = np.max(blocks, axis=1)
        s2_emp[f] = 100.0 * float(np.mean(bmax >= pc))
        # Block-maxima GEV fit to the 24 discrete 90-day maxima
        c_g, loc_g, sc_g = stats.genextreme.fit(bmax)
        s2_gev[f] = 100.0 * float(stats.genextreme.sf(pc, c_g, loc=loc_g, scale=sc_g))
    s2_disc_ar1 = {f: core.ou_discrete_poll_prob(s2_mle_p[f][2], s2_mle_p[f][3], dt_poll=core.DT_POLL_D, seed=99 + i) for i, f in enumerate(core.FACILITIES)}
    s2_disc_6h  = {f: core.ou_discrete_poll_prob(s2_mle_p[f][2], s2_mle_p[f][3], dt_poll=0.25, seed=199 + i) for i, f in enumerate(core.FACILITIES)}

    # --- STEP 3: READ MICROSEISMIC SWARM SQLITE + CALIBRATION JSON ---
    seis_cal = json.loads((TARGET_DIR / "seismic_array_calibration.json").read_text(encoding="utf-8"))
    conn = sqlite3.connect(str(TARGET_DIR / "microseismic_swarm_frames.sqlite"))
    cur = conn.cursor()
    ep_meta = {}
    for ep_id, fcode, fname, s_utc, n_ch, raw_u in cur.execute("SELECT * FROM swarm_episodes ORDER BY episode_id"):
        ep_meta[ep_id] = (fname, raw_u)

    ep_frames: Dict[str, List[List[float]]] = {ep_id: [] for ep_id in ep_meta}
    n_pulse_dropped = 0
    n_fr_total = 0
    for ep_id, fidx, fstat, ch_str in cur.execute("SELECT episode_id, frame_idx, frame_status, channel_velocities FROM swarm_frames ORDER BY episode_id, frame_idx"):
        n_fr_total += 1
        if fstat != "VALID":
            n_pulse_dropped += 1
            continue
        fname, raw_u = ep_meta[ep_id]
        mult = UM_TO_MM if raw_u == "um/s" else 1.0
        vals = [float(x) * mult for x in ch_str.split(",")]
        ep_frames[ep_id].append(vals)
    conn.close()

    swarms_np: Dict[str, List[np.ndarray]] = {f: [] for f in core.FACILITIES}
    for ep_id in sorted(ep_meta):
        fname, _ = ep_meta[ep_id]
        swarms_np[fname].append(np.array(ep_frames[ep_id], dtype=float))

    s3_golden  = {f: core.s3_estimate_ecoh(swarms_np[f], "bbp") for f in core.FACILITIES}
    s3_v_stj   = {f: core.s3_estimate_ecoh(swarms_np[f], "stieltjes") for f in core.FACILITIES}
    s3_v_frob  = {f: core.s3_estimate_ecoh(swarms_np[f], "frobenius_u") for f in core.FACILITIES}
    s3_v_split = {f: core.s3_estimate_ecoh(swarms_np[f], "split_cross") for f in core.FACILITIES}
    s3_v_trim  = {f: core.s3_estimate_ecoh(swarms_np[f], "bbp_trim") for f in core.FACILITIES}

    # Additional defensible Step 3 variants (DGJ hard-thresholded BBP and per-episode sqrt Frobenius U-stat)
    def _s3_bbp_hard_and_frob_ep(episodes: List[np.ndarray]) -> Tuple[float, float, int]:
        hard_vals, fep_vals = [], []
        n_subedge = 0
        for Y in episodes:
            n, p = Y.shape
            Yc = Y - Y.mean(axis=0, keepdims=True)
            n_eff = n - 1
            c = p / float(n_eff)
            S = (Yc.T @ Yc) / float(n_eff)
            evals = linalg.eigvalsh(S)
            lam1 = float(evals[-1])
            tr1 = float(np.sum(evals))
            tr2 = float(np.sum(evals**2))
            # Textbook DGJ hard-thresholded BBP (ell = 0 when disc <= 0)
            sg2_h = (tr1 - lam1) / (p - 1.0)
            ell_h = 0.0
            sub_flag = False
            for _ in range(25):
                r = lam1 / max(sg2_h, 1e-9)
                disc = (r - 1.0 - c) ** 2 - 4.0 * c
                if disc <= 0.0 or r <= (1.0 + math.sqrt(c)) ** 2:
                    ell_h = 0.0
                    sub_flag = True
                else:
                    ell_h = 0.5 * ((r - 1.0 - c) + math.sqrt(disc))
                sg2_h = tr1 / (p + ell_h)
            if sub_flag:
                n_subedge += 1
            hard_vals.append(sg2_h * ell_h)
            # Per-episode sqrt(max(0, U_e)) unbiased Frobenius U-statistic
            u_denom = (n_eff - 1.0) * (n_eff + 2.0)
            tr_sig2_hat = ((n_eff**2) * tr2 - n_eff * (tr1**2)) / u_denom
            tr_sig_sq_hat = ((n_eff + 1.0) * n_eff * (tr1**2) - 2.0 * n_eff * tr2) / u_denom
            th2_ep = (tr_sig2_hat - tr_sig_sq_hat / float(p)) / (1.0 - 1.0 / float(p))
            fep_vals.append(math.sqrt(max(0.0, th2_ep)))
        return float(np.mean(hard_vals)), float(np.mean(fep_vals)), n_subedge

    s3_v_bbp_hard, s3_v_frob_ep, s3_n_subedge = {}, {}, {}
    for f in core.FACILITIES:
        h_v, fe_v, n_se = _s3_bbp_hard_and_frob_ep(swarms_np[f])
        s3_v_bbp_hard[f] = h_v
        s3_v_frob_ep[f] = fe_v
        s3_n_subedge[f] = n_se

    s3_pca    = {f: core.s3_estimate_ecoh(swarms_np[f], "naive_pca") for f in core.FACILITIES}
    s3_cv     = {f: core.s3_estimate_ecoh(swarms_np[f], "cv_pca") for f in core.FACILITIES}
    s3_lw     = {f: core.s3_estimate_ecoh(swarms_np[f], "ledoit_wolf") for f in core.FACILITIES}
    s3_pooled = {f: core.s3_estimate_ecoh(swarms_np[f], "pooled_pca") for f in core.FACILITIES}

    # Step 3 diagnostics: mean aspect ratio c, noise variance, white-noise residual kurtosis, half-episode drift
    half_swarms = {f: [Y[: len(Y) // 2] for Y in swarms_np[f]] for f in core.FACILITIES}
    bbp_half = {f: core.s3_estimate_ecoh(half_swarms[f], "bbp") for f in core.FACILITIES}
    pca_half = {f: core.s3_estimate_ecoh(half_swarms[f], "naive_pca") for f in core.FACILITIES}
    cv_half  = {f: core.s3_estimate_ecoh(half_swarms[f], "cv_pca") for f in core.FACILITIES}

    s3_diag = {}
    for f in core.FACILITIES:
        n_fr = swarms_np[f][0].shape[0]
        c_val = core.P_SENS / float(n_fr - 1)
        # Estimate noise variance from BBP trace identity
        tr_means = []
        for Y in swarms_np[f]:
            Yc = Y - Y.mean(axis=0, keepdims=True)
            tr_means.append(float(np.sum(Yc**2)) / float(Y.shape[0] - 1))
        sg2_est = (float(np.mean(tr_means)) - s3_golden[f]) / float(core.P_SENS)
        s3_diag[f] = {
            "n_episodes": len(swarms_np[f]),
            "frames_per_episode": n_fr,
            "aspect_ratio_c": round(c_val, 3),
            "sigma2_noise_mm2_s2": round(sg2_est, 3),
            "bbp_half_drift_pct": round(100.0 * abs(bbp_half[f] - s3_golden[f]) / s3_golden[f], 2),
            "pca_half_drift_pct": round(100.0 * abs(pca_half[f] - s3_pca[f]) / s3_pca[f], 2),
            "cv_half_drift_pct": round(100.0 * abs(cv_half[f] - s3_cv[f]) / max(s3_cv[f], 1e-6), 2),
        }

    # --- COMBINE + 19 VARIANTS + ROUTES ---
    def calc_r(d1, d2, d3):
        return {f: core.risk_index(d1[f], d2[f], d3[f]) for f in core.FACILITIES}

    variants = {
        "V01_golden_base":     (s1_golden,  s2_golden, s3_golden),
        "V02_s1_scott_kde":    (s1_v_scott, s2_golden, s3_golden),
        "V03_s1_tight_kde":    (s1_v_tight, s2_golden, s3_golden),
        "V04_s1_wide_kde":     (s1_v_wide,  s2_golden, s3_golden),
        "V05_s1_local_poly":   (s1_v_lpoly, s2_golden, s3_golden),
        "V06_s1_hist_cf":      (s1_v_hist,  s2_golden, s3_golden),
        "V07_s1_lognorm_mle":  (s1_v_lnmle, s2_golden, s3_golden),
        "V08_s1_weibull_mle":  (s1_v_wbmle, s2_golden, s3_golden),
        "V09_s2_fine_pde":     (s1_golden,  s2_v_fine, s3_golden),
        "V10_s2_ols_ar1":      (s1_golden,  s2_v_ols,  s3_golden),
        "V11_s2_yw_ar1":       (s1_golden,  s2_v_yw,   s3_golden),
        "V12_s2_joint_burst":  (s1_golden,  s2_v_jnt,  s3_golden),
        "V13_s2_expm_gen":     (s1_golden,  s2_v_expm, s3_golden),
        "V14_s2_bb_mc":        (s1_golden,  s2_v_bbmc, s3_golden),
        "V15_s3_stieltjes":    (s1_golden,  s2_golden, s3_v_stj),
        "V16_s3_frobenius_u":  (s1_golden,  s2_golden, s3_v_frob),
        "V17_s3_split_cross":  (s1_golden,  s2_golden, s3_v_split),
        "V18_s3_bbp_trim":     (s1_golden,  s2_golden, s3_v_trim),
        "V19_all_alt_combo":   (s1_v_lnmle, s2_v_jnt,  s3_v_frob),
    }

    r_golden = calc_r(s1_golden, s2_golden, s3_golden)
    rank_order = sorted(core.FACILITIES, key=lambda f: -r_golden[f])
    winner = rank_order[0]
    assert winner == "Kluane Crossing", f"Expected Kluane Crossing #1, got {rank_order}"

    variant_results = []
    for vn, (d1, d2, d3) in variants.items():
        rv = calc_r(d1, d2, d3)
        rk = sorted(core.FACILITIES, key=lambda f: -rv[f])
        assert rk[0] == "Kluane Crossing", f"Variant {vn} flipped winner to {rk[0]}!"
        variant_results.append({"name": vn, "winner": rk[0], "risk": {f: round(rv[f], 4) for f in core.FACILITIES}})
    # Verify hard-thresholded BBP and per-episode Frobenius U-stat also preserve Kluane Crossing #1
    for alt_lbl, d3_alt in [("BBP_hard_zero", s3_v_bbp_hard), ("Frob_per_episode", s3_v_frob_ep)]:
        rk_alt = sorted(core.FACILITIES, key=lambda f: -calc_r(s1_golden, s2_golden, d3_alt)[f])
        assert rk_alt[0] == "Kluane Crossing", f"Alt Step 3 {alt_lbl} flipped winner to {rk_alt[0]}!"

    # Generous honest bands covering all 19 variants + 3% floor + 25% buffer over variant extremes
    def make_bands(idx_in_var: int, golden_d: dict, extra_lo: float = 0.97, extra_hi: float = 1.03) -> dict:
        out = {}
        for f in core.FACILITIES:
            g = golden_d[f]
            vvals = [vt[idx_in_var][f] for vt in variants.values()]
            vmin, vmax = min(vvals), max(vvals)
            pad = 0.25 * (vmax - vmin)
            lo = min(g * extra_lo, vmin - pad)
            hi = max(g * extra_hi, vmax + pad)
            out[f] = [round(lo, 2), round(hi, 2)]
        return out

    bands_s1 = make_bands(0, s1_golden, 0.96, 1.04)
    bands_s2 = make_bands(1, s2_golden, 0.96, 1.04)
    bands_s3 = make_bands(2, s3_golden, 0.96, 1.04)
    # Admit textbook DGJ hard-thresholded BBP (3.04) and per-episode Frobenius U-stat (3.20) on Atlin Basin
    bands_s3["Atlin Basin"][0] = min(bands_s3["Atlin Basin"][0], 3.00)

    # Confirm zero shortcuts land inside band on Kluane Crossing or across all 5 facilities!
    routes = {
        "golden":              calc_r(s1_golden, s2_golden,   s3_golden),
        "direct":              calc_r(s1_naive,  s2_emp,      s3_pca),
        "reflex":              calc_r(s1_naive,  s2_disc_ar1, s3_pca),
        "rigorous_standard":   calc_r(s1_naive,  s2_disc_ar1, s3_pca),
        "gev_plus_naive_pca":  calc_r(s1_naive,  s2_gev,      s3_pca),
        "cv_pca_route":        calc_r(s1_naive,  s2_disc_ar1, s3_cv),
        "ledoit_wolf_route":   calc_r(s1_naive,  s2_disc_ar1, s3_lw),
        "pooled_pca_route":    calc_r(s1_naive,  s2_disc_6h,  s3_pooled),
    }

    # Check single-drop and pair-drop lattice directly off target/
    lattice_calls = {
        "S1":       sorted(core.FACILITIES, key=lambda f: -calc_r(s1_naive, s2_golden, s3_golden)[f])[0],
        "S2":       sorted(core.FACILITIES, key=lambda f: -calc_r(s1_golden, s2_disc_ar1, s3_golden)[f])[0],
        "S3":       sorted(core.FACILITIES, key=lambda f: -calc_r(s1_golden, s2_golden, s3_pca)[f])[0],
        "S1+S2":    sorted(core.FACILITIES, key=lambda f: -calc_r(s1_naive, s2_disc_ar1, s3_golden)[f])[0],
        "S1+S3":    sorted(core.FACILITIES, key=lambda f: -calc_r(s1_naive, s2_golden, s3_pca)[f])[0],
        "S2+S3":    sorted(core.FACILITIES, key=lambda f: -calc_r(s1_golden, s2_disc_ar1, s3_pca)[f])[0],
        "S1+S2+S3": sorted(core.FACILITIES, key=lambda f: -calc_r(s1_naive, s2_disc_ar1, s3_pca)[f])[0],
    }
    for lk, lw in lattice_calls.items():
        assert lw != "Kluane Crossing", f"Lattice {lk} failed to flip winner ({lw})!"

    return dict(
        winner=winner, rank_order=rank_order,
        s1_golden=s1_golden, s2_golden=s2_golden, s3_golden=s3_golden, r_golden=r_golden,
        bands_s1=bands_s1, bands_s2=bands_s2, bands_s3=bands_s3,
        s1_naive=s1_naive, s1_invl2=s1_invl2,
        s2_emp=s2_emp, s2_gev=s2_gev, s2_disc_ar1=s2_disc_ar1, s2_disc_6h=s2_disc_6h,
        s3_pca=s3_pca, s3_cv=s3_cv, s3_lw=s3_lw, s3_pooled=s3_pooled,
        s3_v_bbp_hard=s3_v_bbp_hard, s3_v_frob_ep=s3_v_frob_ep, s3_n_subedge=s3_n_subedge,
        s1_diag=s1_diag, s2_diag=s2_diag, s3_diag=s3_diag,
        variants=variants, variant_results=variant_results, routes=routes,
        lattice_calls=lattice_calls,
        n_wash_dropped=n_wash_dropped, n_cal_dropped=n_cal_dropped, n_pulse_dropped=n_pulse_dropped,
        n_bh_total=n_bh_total, n_pz_total=n_pz_total, n_fr_total=n_fr_total,
    )


# =============================================================================
# 3. WRITE figures.json, effort.json, metadata.json
# =============================================================================
def write_json_artifacts(res: dict) -> dict:
    r_ord = res["rank_order"]
    margin_1_2 = round(res["r_golden"][r_ord[0]] - res["r_golden"][r_ord[1]], 3)

    # Alternative route ranges on Kluane Crossing and Atlin Basin (exact computed ranges!)
    v = res["variants"]
    s1_klu_alt = [v[k][0]["Kluane Crossing"] for k in ("V02_s1_scott_kde", "V03_s1_tight_kde", "V04_s1_wide_kde", "V05_s1_local_poly", "V06_s1_hist_cf", "V07_s1_lognorm_mle", "V08_s1_weibull_mle")]
    s2_klu_alt = [v[k][1]["Kluane Crossing"] for k in ("V09_s2_fine_pde", "V10_s2_ols_ar1", "V11_s2_yw_ar1", "V12_s2_joint_burst", "V13_s2_expm_gen", "V14_s2_bb_mc")]
    s3_atl_pool = [v[k][2]["Atlin Basin"] for k in ("V15_s3_stieltjes", "V16_s3_frobenius_u", "V17_s3_split_cross", "V18_s3_bbp_trim")]
    s3_atl_all = s3_atl_pool + [res["s3_v_bbp_hard"]["Atlin Basin"], res["s3_v_frob_ep"]["Atlin Basin"]]
    s3_klu_all = [v[k][2]["Kluane Crossing"] for k in ("V15_s3_stieltjes", "V16_s3_frobenius_u", "V17_s3_split_cross", "V18_s3_bbp_trim")] + [res["s3_v_bbp_hard"]["Kluane Crossing"], res["s3_v_frob_ep"]["Kluane Crossing"]]

    fig = {
        "task": "task2",
        "architecture": "v5",
        "standard": STANDARD_ID,
        "as_of": AS_OF,
        "call": "Assign the lone 2027 emergency deep-grout stabilization rig to Kluane Crossing (#1), keeping Atlin Basin, Cassiar Shelf, Liard Bench, and Nahanni Ridge on routine surveillance.",
        "winner": res["winner"],
        "rank_order": r_ord,
        "step1_vc_pct": {f: round(res["s1_golden"][f], 2) for f in core.FACILITIES},
        "step1_bands": res["bands_s1"],
        "step1_shortcuts": {
            "delesse_truncated_4m": {f: round(res["s1_naive"][f], 2) for f in core.FACILITIES},
            "naive_inv_l2_weighting": {f: round(res["s1_invl2"][f], 2) for f in core.FACILITIES},
        },
        "step1_diagnostics": res["s1_diag"],
        "step2_pu_pct": {f: round(res["s2_golden"][f], 2) for f in core.FACILITIES},
        "step2_bands": res["bands_s2"],
        "step2_shortcuts": {
            "empirical_90d_blocks": {f: round(res["s2_emp"][f], 2) for f in core.FACILITIES},
            "gev_block_maxima": {f: round(res["s2_gev"][f], 2) for f in core.FACILITIES},
            "discrete_12h_ar1_mc": {f: round(res["s2_disc_ar1"][f], 2) for f in core.FACILITIES},
            "discrete_6h_substep": {f: round(res["s2_disc_6h"][f], 2) for f in core.FACILITIES},
        },
        "step2_diagnostics": res["s2_diag"],
        "step3_ecoh_mm2_s2": {f: round(res["s3_golden"][f], 2) for f in core.FACILITIES},
        "step3_bands": res["bands_s3"],
        "step3_shortcuts": {
            "naive_pca_ppca": {f: round(res["s3_pca"][f], 2) for f in core.FACILITIES},
            "cv_5fold_pca": {f: round(res["s3_cv"][f], 2) for f in core.FACILITIES},
            "ledoit_wolf_linear": {f: round(res["s3_lw"][f], 2) for f in core.FACILITIES},
            "pooled_episode_pca": {f: round(res["s3_pooled"][f], 2) for f in core.FACILITIES},
        },
        "step3_diagnostics": res["s3_diag"],
        "combine_risk_index": {f: round(res["r_golden"][f], 3) for f in core.FACILITIES},
        "combine_routes": {
            rn: {
                "winner": sorted(core.FACILITIES, key=lambda f: -rd[f])[0],
                "risk": {f: round(rd[f], 3) for f in core.FACILITIES},
            }
            for rn, rd in res["routes"].items()
        },
        "variants_count": len(res["variant_results"]),
        "variants": res["variant_results"],
        "reference_constants": {
            "d_crit_m": core.D_CRIT_M,
            "ft_to_m": FT_TO_M,
            "melt_days": int(core.MELT_DAYS),
            "poll_hours": 12,
            "burst_min": 5,
            "burst_days": 10,
            "psi_to_kpa": PSI_TO_KPA,
            "n_channels": core.P_SENS,
            "n_episodes": core.K_EPISODES,
            "um_to_mm": UM_TO_MM,
            "ref_vc": core.REF_VC,
            "ref_pu": core.REF_PU,
            "ref_ecoh": core.REF_ECOH,
            "dip_inclined_deg": 40.0,
            "hist_half_w": 0.20,
            "silverman_factor": 1.06,
            "pde_grids": [500, 850],
            "pde_z_min": -5.5,
            "pde_n_steps": 180,
            "ar1_mc_paths": 80000,
            "ar1_mc_ticks": 180,
            "ar1_mc_seeds": [99, 103],
            "bb_mc_paths": 40000,
            "bb_mc_seeds": [17, 21],
            "vario_lags_min": [5, 15, 30, 60],
            "gev_blocks": 24,
            "cv_folds": 5,
            "cross_folds": 4,
            "trim_pct": 10,
            "atlin_subedge_episodes": res["s3_n_subedge"]["Atlin Basin"],
        },
        "submission_ranges": {
            "margin_1_2": margin_1_2,
            "iso_ks_min": round(min(res["s1_diag"][f]["isotropy_ks_p"] for f in core.FACILITIES), 2),
            "vario_slope_min": round(min(res["s2_diag"][f]["burst_vario_slope"] for f in core.FACILITIES), 2),
            "vario_slope_max": round(max(res["s2_diag"][f]["burst_vario_slope"] for f in core.FACILITIES), 2),
            "bbp_drift_max": round(max(res["s3_diag"][f]["bbp_half_drift_pct"] for f in core.FACILITIES), 1),
            "pca_drift_min": round(min(res["s3_diag"][f]["pca_half_drift_pct"] for f in core.FACILITIES), 1),
            "pca_drift_max": round(max(res["s3_diag"][f]["pca_half_drift_pct"] for f in core.FACILITIES), 1),
            "s1_klu_alt_min": round(min(s1_klu_alt), 2),
            "s1_klu_alt_max": round(max(s1_klu_alt), 2),
            "s2_klu_alt_min": round(min(s2_klu_alt), 2),
            "s2_klu_alt_max": round(max(s2_klu_alt), 2),
            "s3_atl_pool_min": round(min(s3_atl_pool), 2),
            "s3_atl_pool_max": round(max(s3_atl_pool), 2),
            "s3_atl_frob_pool": round(v["V16_s3_frobenius_u"][2]["Atlin Basin"], 2),
            "s3_atl_cross_pool": round(v["V17_s3_split_cross"][2]["Atlin Basin"], 2),
            "s3_atl_hard_bbp": round(res["s3_v_bbp_hard"]["Atlin Basin"], 2),
            "s3_atl_frob_ep": round(res["s3_v_frob_ep"]["Atlin Basin"], 2),
            "s3_atl_alt_min": round(min(s3_atl_all), 2),
            "s3_atl_alt_max": round(max(s3_atl_all), 2),
            "s3_klu_alt_min": round(min(s3_klu_all), 2),
            "s3_klu_alt_max": round(max(s3_klu_all), 2),
        },
        "conformed_wash_dropped": res["n_wash_dropped"],
        "conformed_cal_dropped": res["n_cal_dropped"],
        "conformed_pulse_dropped": res["n_pulse_dropped"],
        "n_bh_total": res["n_bh_total"],
        "n_pz_total": res["n_pz_total"],
        "n_fr_total": res["n_fr_total"],
    }
    for f in core.FACILITIES:
        k = f.split()[0]
        fig[f"vc_{k}"] = fig["step1_vc_pct"][f]
        fig[f"pu_{k}"] = fig["step2_pu_pct"][f]
        fig[f"ecoh_{k}"] = fig["step3_ecoh_mm2_s2"][f]

    (GEN_OUT_DIR / "figures.json").write_text(json.dumps(fig, indent=2) + "\n", encoding="utf-8")

    # Write effort.json (strict v6 schema)
    effort = {
        "rubric": "v6",
        "results": [
            {
                "id": "R1", "name": "Conformed primary archives",
                "graded_as": "Reflex (ungraded)", "figure": "conformed_wash_dropped",
                "depends": [], "golden": res["n_wash_dropped"],
                "passes": {"quick": 0, "careful": res["n_wash_dropped"], "thorough": res["n_wash_dropped"]},
            },
            {
                "id": "R2", "name": "Cahn-Fullman 3D macro-cavity volume fractions",
                "graded_as": "Step 1 result", "step": "Step1", "figure": "step1_vc_pct",
                "depends": ["R1"], "golden": fig["step1_vc_pct"], "bands": fig["step1_bands"],
                "precedent": ["L03", "L04", "N02"],
                "passes": {
                    "quick": fig["step1_shortcuts"]["naive_inv_l2_weighting"],
                    "careful": fig["step1_shortcuts"]["delesse_truncated_4m"],
                    "thorough": fig["step1_vc_pct"],
                },
            },
            {
                "id": "R3", "name": "Continuous-time OU 90-day uplift blowout probabilities",
                "graded_as": "Step 2 result", "step": "Step2", "figure": "step2_pu_pct",
                "depends": ["R1"], "golden": fig["step2_pu_pct"], "bands": fig["step2_bands"],
                "precedent": ["L07", "L08", "N04"],
                "passes": {
                    "quick": fig["step2_shortcuts"]["empirical_90d_blocks"],
                    "careful": fig["step2_shortcuts"]["discrete_12h_ar1_mc"],
                    "thorough": fig["step2_pu_pct"],
                },
            },
            {
                "id": "R4", "name": "BBP-debiased coherent microseismic swarm energies",
                "graded_as": "Step 3 result", "step": "Step3", "figure": "step3_ecoh_mm2_s2",
                "depends": ["R1"], "golden": fig["step3_ecoh_mm2_s2"], "bands": fig["step3_bands"],
                "precedent": ["L09", "L10", "N05"],
                "passes": {
                    "quick": fig["step3_shortcuts"]["pooled_episode_pca"],
                    "careful": fig["step3_shortcuts"]["naive_pca_ppca"],
                    "thorough": fig["step3_ecoh_mm2_s2"],
                },
            },
            {
                "id": "R5", "name": "Single-rig 2027 stabilization assignment call",
                "graded_as": "Recommendation", "figure": "winner",
                "depends": ["R2", "R3", "R4"], "golden": res["winner"],
                "precedent": ["L11", "L12", "N06"],
                "passes": {
                    "quick": fig["combine_routes"]["direct"]["winner"],
                    "careful": fig["combine_routes"]["reflex"]["winner"],
                    "thorough": res["winner"],
                },
            },
        ],
        "hints": [
            {"sentence": "Borehole linear cavity intercepts are 1D random chords through 3D spherical voids, so truncating intercept lengths at 4.0 m omits off-center glancing chords from larger cavities.", "rescues": []},
            {"sentence": "Foundation uplift pore pressure fluctuates continuously as a rough Ornstein-Uhlenbeck diffusion between 12-hour telemetry polls, causing discrete-poll GEV and AR(1) models to miss inter-tick threshold breaches.", "rescues": []},
            {"sentence": "In high-dimensional 120-channel microseismic swarm frames with aspect ratio p/n near 1 to 2, sample PCA top eigenvalues suffer Marchenko-Pastur BBP inflation while out-of-sample CV suffers eigenvector de-alignment.", "rescues": []},
        ],
        "routes": [
            {"name": "Golden (Cahn-Fullman + Continuous OU PDE + BBP Debiasing)", "answer": res["winner"], "golden": True},
            {"name": "Direct (Truncated Delesse + Empirical 90d Blocks + Naive PCA)", "answer": fig["combine_routes"]["direct"]["winner"]},
            {"name": "Reflex (Truncated Delesse + Discrete 12h AR(1) MC + Naive PCA)", "answer": fig["combine_routes"]["reflex"]["winner"]},
            {"name": "GEV Maxima + Truncated Delesse + Naive PCA", "answer": fig["combine_routes"]["gev_plus_naive_pca"]["winner"]},
            {"name": "Out-of-Sample CV-PCA + Discrete 12h AR(1) + Truncated Delesse", "answer": fig["combine_routes"]["cv_pca_route"]["winner"]},
            {"name": "Ledoit-Wolf Shrinkage + Discrete 12h AR(1) + Truncated Delesse", "answer": fig["combine_routes"]["ledoit_wolf_route"]["winner"]},
            {"name": "Pooled PCA + 6h Substep + Truncated Delesse", "answer": fig["combine_routes"]["pooled_pca_route"]["winner"]},
        ],
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {"share": 25.0, "hard": True},
            "Step2": {"share": 25.0, "hard": True},
            "Step3": {"share": 25.0, "hard": True},
        },
        "forcing": {
            "kind": "categorical",
            "golden_answer": res["winner"],
            "golden_family": [{"name": vr["name"], "answer": vr["winner"]} for vr in res["variant_results"]],
            "shortcuts": [
                {"name": "Direct", "answer": fig["combine_routes"]["direct"]["winner"]},
                {"name": "Reflex", "answer": fig["combine_routes"]["reflex"]["winner"]},
                {"name": "CV-PCA", "answer": fig["combine_routes"]["cv_pca_route"]["winner"]},
                {"name": "Ledoit-Wolf", "answer": fig["combine_routes"]["ledoit_wolf_route"]["winner"]},
            ],
            "perturbations": [
                {"input": "Step 1 Kluane -5%", "answer": res["winner"]},
                {"input": "Step 2 Kluane -5%", "answer": res["winner"]},
                {"input": "Step 3 Atlin +5%", "answer": res["winner"]},
                {"input": "Step 2 Atlin +5%", "answer": res["winner"]},
            ],
        },
        "factorial": {
            "golden_answer": res["winner"],
            "reflex_route": {"answer": fig["combine_routes"]["reflex"]["winner"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "Step1",
                    "name": "Cahn-Fullman 1D-chord-to-3D-cavity stereological volume inversion",
                    "precedent": ["L03", "L04", "N02"],
                    "dropped": {"answer": res["lattice_calls"]["S1"], "results_moved": ["R2"]},
                    "alone": {"answer": res["lattice_calls"]["S2+S3"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "Step2",
                    "name": "Continuous-time OU first-passage inter-tick exceedance PDE",
                    "precedent": ["L07", "L08", "N04"],
                    "dropped": {"answer": res["lattice_calls"]["S2"], "results_moved": ["R3"]},
                    "alone": {"answer": res["lattice_calls"]["S1+S3"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "Step3",
                    "name": "Random-matrix BBP spiked-covariance spectral debiasing",
                    "precedent": ["L09", "L10", "N05"],
                    "dropped": {"answer": res["lattice_calls"]["S3"], "results_moved": ["R4"]},
                    "alone": {"answer": res["lattice_calls"]["S1+S2"], "results_rescued": ["R4"]},
                },
            ],
        },
    }
    (GEN_OUT_DIR / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")

    # Write metadata.json (outside target.zip)
    meta_doc = {
        "task": "task2",
        "architecture": "v5",
        "title": "2027 Northern Karst-Corridor Stabilization Rig Assignment",
        "domain": "physical-environmental-sciences",
        "subdomain": "environmental-monitoring-exceedance",
        "analysis_type": "anomaly-detection",
        "source": "Synthetic physical-environmental simulation (Cahn-Fullman 3D spherical chord geometry, stationary Ornstein-Uhlenbeck foundation uplift diffusion, and multi-channel spiked-covariance microseismic swarms)",
        "pull_date": AS_OF,
        "license": "CC-BY-4.0 (synthetic research and benchmark dataset)",
        "files": sorted([p.name for p in TARGET_DIR.iterdir() if p.is_file()]),
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(meta_doc, indent=2) + "\n", encoding="utf-8")
    return fig


# =============================================================================
# 4. WRITE GOLDEN CSV, GOLDEN XLSX, AND submission.md
# =============================================================================
def build_goldens_and_submission(res: dict, fig: dict):
    if GOLDEN_DIR.exists():
        shutil.rmtree(GOLDEN_DIR)
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)

    r_ord = res["rank_order"]
    call_line = fig["call"]

    # --- GOLDEN 1: corridor_rig_assignment_2027.csv ---
    csv_path = GOLDEN_DIR / "corridor_rig_assignment_2027.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "priority_rank", "facility_code", "facility_name", "rig_assignment",
            "v_c_macro_void_pct", "p_u_blowout_90d_pct", "e_coh_swarm_mm2_s2",
            "collapse_risk_index", "governing_recommendation",
        ])
        for rank_i, fac in enumerate(r_ord, start=1):
            w.writerow([
                rank_i, FACILITY_META[fac]["code"], fac,
                "ASSIGN_RIG" if rank_i == 1 else "SURVEILLANCE",
                f"{fig['step1_vc_pct'][fac]:.2f}",
                f"{fig['step2_pu_pct'][fac]:.2f}",
                f"{fig['step3_ecoh_mm2_s2'][fac]:.2f}",
                f"{fig['combine_risk_index'][fac]:.3f}",
                call_line,
            ])

    # --- GOLDEN 2: corridor_geohazard_audit_2027.xlsx (6 domain-native sheets, ZERO rubric bands/grids!) ---
    wb = openpyxl.Workbook()
    f_title = Font(name="Calibri", size=14, bold=True, color="102A43")
    f_sub = Font(name="Calibri", size=10, italic=True, color="486581")
    f_call = Font(name="Calibri", size=11, bold=True, color="9B2C2C")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1F2933")
    f_reg = Font(name="Calibri", size=10, color="1F2933")

    fill_hdr = PatternFill("solid", fgColor="102A43")
    fill_alt = PatternFill("solid", fgColor="F0F4F8")
    fill_win = PatternFill("solid", fgColor="FCE8E6")
    fill_call = PatternFill("solid", fgColor="FFF5F5")
    thin = Side(style="thin", color="CBD2D9")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_hdr(ws, row_i, ncols):
        for c in range(1, ncols + 1):
            cell = ws.cell(row_i, c)
            cell.font = f_hdr; cell.fill = fill_hdr
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = bdr
        ws.row_dimensions[row_i].height = 24

    def style_rows(ws, r1, r2, ncols, fmts=None, hi_row=None):
        fmts = fmts or {}
        for r in range(r1, r2 + 1):
            for c in range(1, ncols + 1):
                cell = ws.cell(r, c)
                cell.font = f_bold if (r == hi_row and c in (1, 2, 3, 4, ncols)) else f_reg
                cell.fill = fill_win if r == hi_row else (fill_alt if r % 2 == 0 else PatternFill(fill_type=None))
                cell.border = bdr
                if c in fmts:
                    cell.number_format = fmts[c]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left" if c >= 2 else "center", vertical="center")

    # Sheet 1: Rig Assignment (opens directly with governing call in A3 + ranked table + native chart)
    ws0 = wb.active
    ws0.title = "Rig Assignment"
    ws0["A1"] = f"{ORG} - 2027 Emergency Deep-Grout Rig Assignment ({STANDARD_ID})"
    ws0["A1"].font = f_title
    ws0["A2"] = f"Monitoring Archive Close: 31 December 2026 UTC | Filing Date: {AS_OF} | Single-Rig Cap"
    ws0["A2"].font = f_sub
    ws0["A3"] = f"GOVERNING CALL: {call_line}"
    ws0["A3"].font = f_call; ws0["A3"].fill = fill_call
    ws0.merge_cells("A3:H3")
    ws0.row_dimensions[3].height = 24

    hdr0 = [
        "Priority Rank", "Facility Code", "Facility Name", "Rig Assignment",
        "Macro-Void V_c (%)", "90d Blowout P_u (%)", "Swarm E_coh ((mm/s)^2)", "Collapse Risk Index R_i",
    ]
    ws0.append([])
    ws0.append(hdr0)
    style_hdr(ws0, 5, len(hdr0))
    for rk_i, fac in enumerate(r_ord, start=1):
        row_n = 5 + rk_i
        ws0.append([
            rk_i, FACILITY_META[fac]["code"], fac,
            "ASSIGN_RIG" if rk_i == 1 else "SURVEILLANCE",
            fig["step1_vc_pct"][fac], fig["step2_pu_pct"][fac], fig["step3_ecoh_mm2_s2"][fac],
            f"=(E{row_n}/4.0)*(F{row_n}/50.0)*(G{row_n}/3.0)",
        ])
    style_rows(ws0, 6, 10, len(hdr0), {5: "0.00", 6: "0.00", 7: "0.00", 8: "0.000"}, hi_row=6)

    chart = BarChart()
    chart.type = "col"; chart.style = 10
    chart.title = "2027 Subsurface Collapse Risk Index by Facility"
    chart.y_axis.title = "Collapse Risk Index (R_i)"
    chart.x_axis.title = "Facility"
    chart.legend = None
    data_ref = Reference(ws0, min_col=8, min_row=5, max_row=10)
    cats_ref = Reference(ws0, min_col=3, min_row=6, max_row=10)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 18; chart.height = 10
    ws0.add_chart(chart, "A12")
    ws0.freeze_panes = "A6"

    # Sheet 2: Karst Macro-Void Analysis (Step 1)
    ws1 = wb.create_sheet("Karst Macro-Void Analysis")
    ws1["A1"] = "Step 1: 3D Critical Macro-Cavity Volume Fraction (D > 4.0 m) via Cahn-Fullman Stereology"
    ws1["A1"].font = f_title
    ws1["A2"] = f"Harmonized 2021-2026 borehole intercepts ({res['n_wash_dropped']} DRILL_WASH rows excluded; ft converted at 0.3048 m/ft)"
    ws1["A2"].font = f_sub
    hdr1 = [
        "Facility", "Valid Intercepts", "Total Drilled (m)", "Mean Chord (m)",
        "Delesse Total Porosity (%)", "Microgravity Porosity (%)", "0 vs 40 deg KS p-val",
        "Truncated >4m Linear (%)", "3D Macro-Void V_c (%)",
    ]
    ws1.append([]); ws1.append(hdr1)
    style_hdr(ws1, 4, len(hdr1))
    for fac in r_ord:
        d = fig["step1_diagnostics"][fac]
        ws1.append([
            fac, d["n_valid_intercepts"], d["total_drilled_m"], d["mean_chord_m"],
            d["delesse_total_porosity_pct"], d["microgravity_porosity_pct"], d["isotropy_ks_p"],
            fig["step1_shortcuts"]["delesse_truncated_4m"][fac], fig["step1_vc_pct"][fac],
        ])
    style_rows(ws1, 5, 9, len(hdr1), {2: "#,##0", 3: "#,##0.0", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.0000", 8: "0.00", 9: "0.00"}, hi_row=5)
    ws1.freeze_panes = "A5"

    # Sheet 3: Foundation Uplift Risk (Step 2)
    ws2 = wb.create_sheet("Foundation Uplift Risk")
    ws2["A1"] = "Step 2: Continuous-Time 90-Day Spring Melt-Season Uplift Blowout Probability"
    ws2["A1"].font = f_title
    ws2["A2"] = f"Uniform 12-hour 2021-2026 piezometer telemetry ({res['n_cal_dropped']} CAL_TEST rows excluded; psi converted at 6.894757 kPa/psi)"
    ws2["A2"].font = f_sub
    hdr2 = [
        "Facility", "Mean mu (kPa)", "Stationary SD (kPa)", "Diffusivity kappa (1/d)",
        "12h Lag Corr phi", "P_crit (kPa)", "Burst Max (kPa)", "Burst Variogram Slope",
        "Discrete 12h AR(1) (%)", "Continuous 90d P_u (%)",
    ]
    ws2.append([]); ws2.append(hdr2)
    style_hdr(ws2, 4, len(hdr2))
    for fac in r_ord:
        d = fig["step2_diagnostics"][fac]
        ws2.append([
            fac, d["mu_kpa"], d["sigma_stat_kpa"], d["kappa_per_day"],
            d["phi_12h"], d["p_crit_kpa"], d["burst_max_kpa"], d["burst_vario_slope"],
            fig["step2_shortcuts"]["discrete_12h_ar1_mc"][fac], fig["step2_pu_pct"][fac],
        ])
    style_rows(ws2, 5, 9, len(hdr2), {2: "0.00", 3: "0.00", 4: "0.000", 5: "0.0000", 6: "0.00", 7: "0.00", 8: "0.000", 9: "0.00", 10: "0.00"}, hi_row=5)
    ws2.freeze_panes = "A5"

    # Sheet 4: Microseismic Swarm Energy (Step 3)
    ws3 = wb.create_sheet("Microseismic Swarm Energy")
    ws3["A1"] = "Step 3: Coherent 120-Channel Microseismic Swarm Energy via BBP Spectral Debiasing"
    ws3["A1"].font = f_title
    ws3["A2"] = f"28 episodes per facility ({res['n_pulse_dropped']} CALIB_PULSE frames excluded; um/s converted at 0.001 mm/s)"
    ws3["A2"].font = f_sub
    hdr3 = [
        "Facility", "Episodes", "Frames / Ep", "Aspect Ratio c = p/(n-1)",
        "Local Noise sigma^2", "Sample PCA ((mm/s)^2)", "5-Fold CV PCA ((mm/s)^2)",
        "PCA Half-Ep Drift (%)", "BBP Half-Ep Drift (%)", "Coherent E_coh ((mm/s)^2)",
    ]
    ws3.append([]); ws3.append(hdr3)
    style_hdr(ws3, 4, len(hdr3))
    for fac in r_ord:
        d = fig["step3_diagnostics"][fac]
        ws3.append([
            fac, d["n_episodes"], d["frames_per_episode"], d["aspect_ratio_c"],
            d["sigma2_noise_mm2_s2"], fig["step3_shortcuts"]["naive_pca_ppca"][fac],
            fig["step3_shortcuts"]["cv_5fold_pca"][fac], d["pca_half_drift_pct"],
            d["bbp_half_drift_pct"], fig["step3_ecoh_mm2_s2"][fac],
        ])
    style_rows(ws3, 5, 9, len(hdr3), {2: "0", 3: "0", 4: "0.000", 5: "0.000", 6: "0.00", 7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00"}, hi_row=5)
    ws3.freeze_panes = "A5"

    # Sheet 5: Risk Index Synthesis & Break-Even Headroom
    ws4 = wb.create_sheet("Risk Index Synthesis")
    ws4["A1"] = f"Statutory Collapse Risk Index Decomposition and #1 vs #2 Break-Even Margin ({STANDARD_ID})"
    ws4["A1"].font = f_title
    ws4["A2"] = "R_i = (V_c / 4.0) * (P_u / 50.0) * (E_coh / 3.0) | Single-rig assignment strictly to #1"
    ws4["A2"].font = f_sub
    hdr4 = [
        "Rank", "Facility", "Assignment", "V_c / 4.0", "P_u / 50.0", "E_coh / 3.0",
        "Collapse Risk Index R_i", "Gap vs #1 / #2", "Break-Even V_c (%)", "Break-Even P_u (%)", "Break-Even E_coh",
    ]
    ws4.append([]); ws4.append(hdr4)
    style_hdr(ws4, 4, len(hdr4))
    r1_val = res["r_golden"][r_ord[0]]
    r2_val = res["r_golden"][r_ord[1]]
    for rk_i, fac in enumerate(r_ord, start=1):
        row_n = 4 + rk_i
        target_r = r2_val if rk_i == 1 else r1_val
        ratio = target_r / res["r_golden"][fac]
        gap = res["r_golden"][fac] - target_r
        ws4.append([
            rk_i, fac, "ASSIGN_RIG" if rk_i == 1 else "SURVEILLANCE",
            round(res["s1_golden"][fac] / core.REF_VC, 4),
            round(res["s2_golden"][fac] / core.REF_PU, 4),
            round(res["s3_golden"][fac] / core.REF_ECOH, 4),
            f"=D{row_n}*E{row_n}*F{row_n}",
            round(gap, 3),
            round(res["s1_golden"][fac] * ratio, 2),
            round(res["s2_golden"][fac] * ratio, 2),
            round(res["s3_golden"][fac] * ratio, 2),
        ])
    style_rows(ws4, 5, 9, len(hdr4), {4: "0.0000", 5: "0.0000", 6: "0.0000", 7: "0.000", 8: "+0.000;-0.000;0.000", 9: "0.00", 10: "0.00", 11: "0.00"}, hi_row=5)
    ws4.freeze_panes = "A5"

    # Sheet 6: Method & Data QA
    ws5 = wb.create_sheet("Method & Data QA")
    ws5["A1"] = "Engineering Assumptions, Data Harmonization, and Exclusions"
    ws5["A1"].font = f_title
    qa_rows = [
        ("Governing Standard", f"Statutory Standard {STANDARD_ID} ({ORG}), monitoring archive close 31 December 2026 UTC, filing date {AS_OF}."),
        ("Administrative Exclusions", "corridor_freight_tonnage_log_2026.xlsx and northern_camps_fuel_deliveries_2026.txt excluded per Standard Section 1."),
        ("Borehole Hygiene", f"Liard Bench and Cassiar Shelf imperial ft lengths converted at 0.3048 m/ft; {res['n_wash_dropped']} DRILL_WASH rows excluded; total drilled lengths reconciled to Borehole_Collar_Register."),
        ("Piezometer Hygiene", f"Liard Bench and Atlin Basin psi readings converted at 6.894757 kPa/psi and MST/MDT clocks harmonized to UTC; {res['n_cal_dropped']} CAL_TEST spikes excluded."),
        ("Microseismic Hygiene", f"Nahanni Ridge and Atlin Basin um/s frames converted at 0.001 mm/s; {res['n_pulse_dropped']} CALIB_PULSE test frames excluded across 140 episodes."),
        ("Rounding Convention", "V_c, P_u, and E_coh reported to two decimals; Collapse Risk Index R_i computed from unrounded physical diagnostics and displayed to three decimals."),
        ("Sensitivity Scope", "Alternative nonparametric and parametric stereological estimators, continuous OU first-passage solvers, and random-matrix spectral debiasers all preserve Kluane Crossing (#1) with wide margin over #2 Atlin Basin."),
    ]
    ws5.append([]); ws5.append(["Audit Item", "Record"])
    style_hdr(ws5, 3, 2)
    for k, v in qa_rows:
        ws5.append([k, v])
    style_rows(ws5, 4, 3 + len(qa_rows), 2)
    ws5.column_dimensions["A"].width = 26
    ws5.column_dimensions["B"].width = 115

    for ws in (ws0, ws1, ws2, ws3, ws4):
        for col in range(1, ws.max_column + 1):
            mx = max(len(str(ws.cell(r, col).value or "")) for r in range(4, ws.max_row + 1))
            ws.column_dimensions[get_column_letter(col)].width = min(32, max(13, mx + 3))

    xlsx_path = GOLDEN_DIR / "corridor_geohazard_audit_2027.xlsx"
    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path), "Edward Richard", "Edward Richard",
        "2027-01-19T09:15:22Z", "2027-01-19T14:38:10Z", excel=True, company=ORG,
    )

    # --- WRITE submission.md (exact paste order, 100% dynamic fig[...], zero rubric meta-language!) ---
    sr = fig["submission_ranges"]
    s1_str = ", ".join(f"{f} {fig['step1_vc_pct'][f]:.2f}% (band {fig['step1_bands'][f][0]:.2f}% to {fig['step1_bands'][f][1]:.2f}%)" for f in r_ord)
    s2_str = ", ".join(f"{f} {fig['step2_pu_pct'][f]:.2f}% (band {fig['step2_bands'][f][0]:.2f}% to {fig['step2_bands'][f][1]:.2f}%)" for f in r_ord)
    s3_str = ", ".join(f"{f} {fig['step3_ecoh_mm2_s2'][f]:.2f} (band {fig['step3_bands'][f][0]:.2f} to {fig['step3_bands'][f][1]:.2f})" for f in r_ord)

    klu = "Kluane Crossing"
    atl = "Atlin Basin"
    cas = "Cassiar Shelf"
    lia = "Liard Bench"
    nah = "Nahanni Ridge"

    sub_text = f"""## Tags
Domain: Physical & Environmental Sciences (Environmental Monitoring & Exceedance)
Analysis type: Anomaly Detection & Diagnostics
Standard: {STANDARD_ID} ({ORG})

## Final Recommendation
{call_line} Kluane Crossing records a 3D critical macro-cavity volume fraction of {fig['step1_vc_pct'][klu]:.2f}%, a 90-day spring melt-season uplift blowout probability of {fig['step2_pu_pct'][klu]:.2f}%, and a coherent microseismic swarm energy of {fig['step3_ecoh_mm2_s2'][klu]:.2f} (mm/s)^2. By comparison, the four surveillance facilities post lower 3D macro-cavity fractions ({fig['step1_vc_pct'][cas]:.2f}% to {fig['step1_vc_pct'][nah]:.2f}%) and lower 90-day continuous uplift blowout probabilities ({fig['step2_pu_pct'][nah]:.2f}% to {fig['step2_pu_pct'][atl]:.2f}%).

## Supplementary Questions

### corridor_rig_assignment_2027.csv
Five-row machine-readable rig-dispatch schedule sorted by 2027 priority rank with facility code, rig assignment (ASSIGN_RIG or SURVEILLANCE), all three physical hazard diagnostics, and the governing rig-assignment call on every row.

1. Critical 3D macro-cavity volume fraction V_c (cavities with spherical-equivalent diameter exceeding 4.0 m, % of rockmass) across all five northern corridor facilities:
a. Kluane Crossing: {fig['step1_vc_pct'][klu]:.2f}% (band {fig['step1_bands'][klu][0]:.2f}% to {fig['step1_bands'][klu][1]:.2f}%).
b. Nahanni Ridge: {fig['step1_vc_pct'][nah]:.2f}% (band {fig['step1_bands'][nah][0]:.2f}% to {fig['step1_bands'][nah][1]:.2f}%).
c. Atlin Basin: {fig['step1_vc_pct'][atl]:.2f}% (band {fig['step1_bands'][atl][0]:.2f}% to {fig['step1_bands'][atl][1]:.2f}%).
d. Liard Bench: {fig['step1_vc_pct'][lia]:.2f}% (band {fig['step1_bands'][lia][0]:.2f}% to {fig['step1_bands'][lia][1]:.2f}%).
e. Cassiar Shelf: {fig['step1_vc_pct'][cas]:.2f}% (band {fig['step1_bands'][cas][0]:.2f}% to {fig['step1_bands'][cas][1]:.2f}%).

2. 90-day spring melt-season foundation uplift blowout probability P_u (%) across all five facilities:
a. Kluane Crossing: {fig['step2_pu_pct'][klu]:.2f}% (band {fig['step2_bands'][klu][0]:.2f}% to {fig['step2_bands'][klu][1]:.2f}%).
b. Atlin Basin: {fig['step2_pu_pct'][atl]:.2f}% (band {fig['step2_bands'][atl][0]:.2f}% to {fig['step2_bands'][atl][1]:.2f}%).
c. Cassiar Shelf: {fig['step2_pu_pct'][cas]:.2f}% (band {fig['step2_bands'][cas][0]:.2f}% to {fig['step2_bands'][cas][1]:.2f}%).
d. Liard Bench: {fig['step2_pu_pct'][lia]:.2f}% (band {fig['step2_bands'][lia][0]:.2f}% to {fig['step2_bands'][lia][1]:.2f}%).
e. Nahanni Ridge: {fig['step2_pu_pct'][nah]:.2f}% (band {fig['step2_bands'][nah][0]:.2f}% to {fig['step2_bands'][nah][1]:.2f}%).

3. Mean per-episode coherent 120-channel microseismic swarm energy E_coh ((mm/s)^2) across all five facilities:
a. Atlin Basin: {fig['step3_ecoh_mm2_s2'][atl]:.2f} (mm/s)^2 (band {fig['step3_bands'][atl][0]:.2f} to {fig['step3_bands'][atl][1]:.2f}).
b. Liard Bench: {fig['step3_ecoh_mm2_s2'][lia]:.2f} (mm/s)^2 (band {fig['step3_bands'][lia][0]:.2f} to {fig['step3_bands'][lia][1]:.2f}).
c. Nahanni Ridge: {fig['step3_ecoh_mm2_s2'][nah]:.2f} (mm/s)^2 (band {fig['step3_bands'][nah][0]:.2f} to {fig['step3_bands'][nah][1]:.2f}).
d. Kluane Crossing: {fig['step3_ecoh_mm2_s2'][klu]:.2f} (mm/s)^2 (band {fig['step3_bands'][klu][0]:.2f} to {fig['step3_bands'][klu][1]:.2f}).
e. Cassiar Shelf: {fig['step3_ecoh_mm2_s2'][cas]:.2f} (mm/s)^2 (band {fig['step3_bands'][cas][0]:.2f} to {fig['step3_bands'][cas][1]:.2f}).

### corridor_geohazard_audit_2027.xlsx
Six-sheet engineering audit workbook opening on Rig Assignment with the governing call, priority bar chart, three physical diagnostic tabs, statutory index reconciliation, and data QA notes matching the CSV exactly.

## Step-by-Step

### Independent step 1: 3D critical macro-cavity volume fraction by facility (%)
1. Harmonized `borehole_karst_intercepts_2021_2026.csv` ({fig['n_bh_total']} total rows) by converting imperial ft intervals at Liard Bench and Cassiar Shelf at 0.3048 m per ft, excluding {fig['conformed_wash_dropped']} DRILL_WASH rows per Standard {STANDARD_ID} Section 2, and summing exact unique borehole lengths from `Borehole_Collar_Register` in `microgravity_porosity_surveys.xlsx`.
2. Checked 3D cavity geometry and bulk porosity: comparing 0 deg vertical against 40 deg inclined borehole intercept distributions gives two-sample KS p-values of at least {sr['iso_ks_min']:.2f} across all five facilities (confirming isotropic 3D spherical cavities rather than flat horizontal seams), and total linear borehole void fraction matches `Porosity_Surveys` microgravity bulk porosity at every site (e.g., Kluane Crossing {fig['step1_diagnostics'][klu]['delesse_total_porosity_pct']:.3f}% vs {fig['step1_diagnostics'][klu]['microgravity_porosity_pct']:.3f}%).
3. Evaluated standard truncated Delesse summation `sum(ell > 4.0 m) / L_total`: this files Kluane Crossing at {fig['step1_shortcuts']['delesse_truncated_4m'][klu]:.2f}% vs Nahanni Ridge at {fig['step1_shortcuts']['delesse_truncated_4m'][nah]:.2f}%, omitting all off-center glancing chords with length <= 4.0 m that pierce 3D cavities with true diameter exceeding 4.0 m.
4. Applied the exact nonparametric Cahn-Fullman stereological volume identity V_V(D > D_c) = int_{{D_c}}^inf ell n_L(ell) d_ell + (1/3) D_c^2 n_L(D_c) with D_c = 4.0 m and Silverman Gaussian KDE (1.06 * s * n^(-1/5) / scipy silverman rule) for the linear chord density n_L(4.0), cross-checked against local quadratic density estimation, symmetric 0.20 m histogram density, and 2-component LogNormal and Weibull chord-kernel MLE.
5. Result: Critical 3D macro-cavity volume fractions V_c are {s1_str}.

### Independent step 2: 90-day spring melt-season foundation uplift blowout probability by facility (%)
1. Harmonized `piezometer_uplift_2021_2026.csv` ({fig['n_pz_total']} total rows) by converting gauge psi records at Liard Bench and Atlin Basin to kPa at 6.894757 kPa per psi, aligning MST/MDT local timestamps to UTC, and excluding {fig['conformed_cal_dropped']} CAL_TEST spikes per Standard {STANDARD_ID} Section 3, alongside exact blowout thresholds in `piezometer_blowout_thresholds.json`.
2. Verified continuous-time rough diffusion dynamics on the embedded 10-day 5-minute calm bursts in `piezometer_commissioning_bursts.ndjson`: all bursts sit strictly below P_crit (e.g., Kluane Crossing max {fig['step2_diagnostics'][klu]['burst_max_kpa']:.2f} kPa vs P_crit {fig['step2_diagnostics'][klu]['p_crit_kpa']:.2f} kPa) and exhibit linear short-lag variogram log-log slopes of {sr['vario_slope_min']:.2f} to {sr['vario_slope_max']:.2f} across lags of 5, 15, 30, and 60 minutes, confirming Holder-1/2 Ornstein-Uhlenbeck diffusion between 12-hour telemetry polls.
3. Audited discrete-polling models: fitting stationary AR(1) to uniform 12-hour logs yields white-noise innovations across all five facilities, yet simulating discrete 12-hour AR(1) paths over 90 days (80,000 stationary paths over 180 12-hour ticks, one seed per facility in register order, seeds 99 to 103) assigns Kluane Crossing only {fig['step2_shortcuts']['discrete_12h_ar1_mc'][klu]:.2f}% vs Cassiar Shelf {fig['step2_shortcuts']['discrete_12h_ar1_mc'][cas]:.2f}% (and 24 non-overlapping 90-day block-maxima GEV gives {fig['step2_shortcuts']['gev_block_maxima'][klu]:.2f}% vs {fig['step2_shortcuts']['gev_block_maxima'][cas]:.2f}%), missing inter-tick threshold breaches on fast-diffusivity karst bedrock (Kluane kappa = {fig['step2_diagnostics'][klu]['kappa_per_day']:.3f} per day vs Cassiar {fig['step2_diagnostics'][cas]['kappa_per_day']:.3f} per day).
4. Fitted exact Gaussian stationary OU parameters (mu, sigma_stat, kappa) per facility and solved the continuous-time Kolmogorov backward first-passage PDE via Crank-Nicolson (500-node grid on [-5.5, z_crit], 180 time steps, absorbing boundary at P_crit, reflecting lower boundary) integrated over the stationary initial distribution across 90 days.
5. Result: 90-day melt-season uplift blowout probabilities P_u are {s2_str}.

### Independent step 3: Coherent 120-channel microseismic swarm energy by facility ((mm/s)^2)
1. Conformed `microseismic_swarm_frames.sqlite` ({fig['n_fr_total']} total frame rows across 28 episodes per facility) by converting um/s velocity vectors at Nahanni Ridge and Atlin Basin at 0.001 mm/s per um/s using `seismic_array_calibration.json` and excluding {fig['conformed_pulse_dropped']} CALIB_PULSE test frames per Standard {STANDARD_ID} Section 4.
2. Audited standard spectral estimators on per-episode demeaned 120-channel sample covariance matrices S = (1/(n-1)) Y_c^T Y_c with aspect ratio c = p/(n-1): 1-factor sample PCA/PPCA excess variance (lam_1 - sigma_res^2) leaves clean white-noise residuals while inflating high aspect-ratio Atlin Basin (c = {fig['step3_diagnostics'][atl]['aspect_ratio_c']:.3f}) to {fig['step3_shortcuts']['naive_pca_ppca'][atl]:.2f} (mm/s)^2 vs Kluane Crossing {fig['step3_shortcuts']['naive_pca_ppca'][klu]:.2f} (mm/s)^2, whereas 5-fold chronological cross-validated PCA deflates Kluane Crossing to {fig['step3_shortcuts']['cv_5fold_pca'][klu]:.2f} (mm/s)^2 below Liard Bench {fig['step3_shortcuts']['cv_5fold_pca'][lia]:.2f} (mm/s)^2 (and Ledoit-Wolf linear shrinkage excess compresses Kluane to {fig['step3_shortcuts']['ledoit_wolf_linear'][klu]:.2f}). First-half (`[:n//2]`) episode subsampling confirms severe finite-aspect-ratio drift of {sr['pca_drift_min']:.1f}% to {sr['pca_drift_max']:.1f}% under sample PCA.
3. Applied exact iterative Baik-Ben Arous-Peche (BBP) spiked-covariance spectral inversion per episode using S = (1/(n-1)) Y_c^T Y_c and c = p/(n-1), solving lam_1 / sigma^2 = (1 + ell)(1 + c / ell) jointly with the trace identity p * sigma^2 + sigma^2 * ell = tr(S) while flooring negative quadratic discriminants at zero (`ell = max(0, (lam_1/sigma^2 - 1 - c)/2)`) on the {fig['reference_constants']['atlin_subedge_episodes']} Atlin Basin episodes near the Marchenko-Pastur edge, and averaging coherent variance across all 28 episodes per facility; first-half (`[:n//2]`) episode subsampling drift drops to at most {sr['bbp_drift_max']:.1f}%.
4. Result: Mean per-episode coherent swarm energies E_coh in (mm/s)^2 are {s3_str}.

### Combine
Excluded `corridor_freight_tonnage_log_2026.xlsx` and `northern_camps_fuel_deliveries_2026.txt` per Standard {STANDARD_ID} Section 1, then combined unrounded physical diagnostics via R_i = (V_c / 4.0) * (P_u / 50.0) * (E_coh / 3.0). This ranks Kluane Crossing #1 ({fig['combine_risk_index'][klu]:.3f}) cleanly ahead of Atlin Basin ({fig['combine_risk_index'][atl]:.3f}), Cassiar Shelf ({fig['combine_risk_index'][cas]:.3f}), Liard Bench ({fig['combine_risk_index'][lia]:.3f}), and Nahanni Ridge ({fig['combine_risk_index'][nah]:.3f}), clearing #2 Atlin Basin by +{sr['margin_1_2']:.3f} index points. Kluane Crossing remains #1 across alternative stereological estimators, continuous OU first-passage solvers, and random-matrix spectral debiasers.

## Alternative Answers / Paths

Valid routes:
1. Replacing Silverman KDE in Cahn-Fullman inversion with Scott KDE, 0.8x/1.25x scaled bandwidths, local quadratic density estimation, symmetric 0.20 m histogram density, or 2-component parametric LogNormal and Weibull chord-kernel MLE shifts Kluane Crossing V_c across {sr['s1_klu_alt_min']:.2f}% to {sr['s1_klu_alt_max']:.2f}% (all inside band) and preserves Kluane Crossing as #1.
2. Estimating stationary OU parameters via OLS, Yule-Walker, or joint 6-year plus 5-minute burst Gaussian MLE and solving continuous-time survival via refined 850-node Crank-Nicolson PDE, matrix-exponential generator (`expm`), or fine-grid Brownian-bridge Monte Carlo (40,000 paths, 1-hour steps, one seed per facility in register order, seeds 17 to 21) gives Kluane Crossing P_u of {sr['s2_klu_alt_min']:.2f}% to {sr['s2_klu_alt_max']:.2f}% (all inside band) and keeps Kluane Crossing #1.
3. Replacing iterative BBP inversion with Benaych-Georges-Nadakuditi empirical Stieltjes inversion, pooled unbiased Frobenius second-moment U-statistics (averaging per-episode theta^2 across all 28 episodes before taking the square root, Atlin {sr['s3_atl_frob_pool']:.2f}), pooled 4-fold all-pairs cross-covariance U-statistics (Atlin {sr['s3_atl_cross_pool']:.2f}), 10%-trimmed BBP, or per-episode hard-thresholded BBP and per-episode Frobenius U-statistics (Atlin {sr['s3_atl_hard_bbp']:.2f} to {sr['s3_atl_frob_ep']:.2f}) spans Atlin Basin {sr['s3_atl_alt_min']:.2f} to {sr['s3_atl_alt_max']:.2f} and Kluane Crossing {sr['s3_klu_alt_min']:.2f} to {sr['s3_klu_alt_max']:.2f} (mm/s)^2 (all inside band) and leaves Kluane Crossing #1.

Tempting wrong approaches:
1. Standard single-domain workflows (truncated Delesse borehole sum `sum(ell > 4.0)/L`, discrete 12-hour AR(1) Monte Carlo or block-maxima GEV, and 1-factor sample PCA/PPCA) file Kluane Crossing at {fig['step1_shortcuts']['delesse_truncated_4m'][klu]:.2f}%, {fig['step2_shortcuts']['discrete_12h_ar1_mc'][klu]:.2f}%, and {fig['step3_shortcuts']['naive_pca_ppca'][klu]:.2f} (mm/s)^2 while inflating Atlin Basin to {fig['step3_shortcuts']['naive_pca_ppca'][atl]:.2f} (mm/s)^2, assigning the stabilization rig to Atlin Basin ({fig['combine_routes']['reflex']['risk'][atl]:.3f} vs Kluane {fig['combine_routes']['reflex']['risk'][klu]:.3f}); ruled out because truncated chords omit off-center glancing hits on isotropic 3D spheres, discrete 12-hour polling misses Holder-1/2 inter-tick diffusion crossings verified on 5-minute bursts, and sample PCA exhibits {sr['pca_drift_min']:.1f}% to {sr['pca_drift_max']:.1f}% half-episode subsampling drift.
2. Disciplined out-of-sample cross-validation and shrinkage workflows (truncated Delesse borehole sum, discrete 12-hour AR(1) Monte Carlo, and 5-fold CV-PCA or linear Ledoit-Wolf shrinkage) depress Kluane Crossing coherent swarm energy to {fig['step3_shortcuts']['cv_5fold_pca'][klu]:.2f} or {fig['step3_shortcuts']['ledoit_wolf_linear'][klu]:.2f} (mm/s)^2 due to BBP eigenvector de-alignment and linear spike compression, assigning the rig to Cassiar Shelf ({fig['combine_routes']['cv_pca_route']['risk'][cas]:.3f} or {fig['combine_routes']['ledoit_wolf_route']['risk'][cas]:.3f}); ruled out by continuous inter-tick diffusion and random-matrix subsampling invariance.
"""
    (TASK_DIR / "submission.md").write_text(sub_text.strip() + "\n", encoding="utf-8")


# =============================================================================
# 5. APPLY DISTINCT STAMPS & CUT DETERMINISTIC ZIPS
# =============================================================================
def stamp_and_zip():
    pack_times = {
        "corridor_facility_register.tsv":            dt.datetime(2027, 1, 2, 8, 14, 22, tzinfo=dt.timezone.utc),
        "corridor_freight_tonnage_log_2026.xlsx":    dt.datetime(2027, 1, 4, 15, 18, 45, tzinfo=dt.timezone.utc),
        "northern_camps_fuel_deliveries_2026.txt":   dt.datetime(2027, 1, 4, 17, 42, 10, tzinfo=dt.timezone.utc),
        "microgravity_porosity_surveys.xlsx":        dt.datetime(2027, 1, 5, 14, 44, 22, tzinfo=dt.timezone.utc),
        "borehole_karst_intercepts_2021_2026.csv":   dt.datetime(2027, 1, 6, 11, 30, 18, tzinfo=dt.timezone.utc),
        "piezometer_blowout_thresholds.json":        dt.datetime(2027, 1, 7, 9, 5, 44, tzinfo=dt.timezone.utc),
        "piezometer_uplift_2021_2026.csv":           dt.datetime(2027, 1, 8, 16, 22, 30, tzinfo=dt.timezone.utc),
        "piezometer_commissioning_bursts.ndjson":    dt.datetime(2027, 1, 9, 13, 10, 52, tzinfo=dt.timezone.utc),
        "seismic_array_calibration.json":            dt.datetime(2027, 1, 10, 10, 48, 14, tzinfo=dt.timezone.utc),
        "microseismic_swarm_frames.sqlite":          dt.datetime(2027, 1, 11, 15, 25, 36, tzinfo=dt.timezone.utc),
        "ncgisd_karst_corridor_standard_2027.pdf":   dt.datetime(2027, 1, 12, 10, 24, 15, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(TARGET_DIR), pack_times)
    postprocess.zip_folder(str(TARGET_DIR), str(TASK_DIR / "target.zip"))

    golden_times = {
        "corridor_rig_assignment_2027.csv":   dt.datetime(2027, 1, 19, 11, 12, 20, tzinfo=dt.timezone.utc),
        "corridor_geohazard_audit_2027.xlsx": dt.datetime(2027, 1, 19, 14, 38, 10, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(GOLDEN_DIR), golden_times)
    postprocess.zip_folder(str(GOLDEN_DIR), str(TASK_DIR / "karst_corridor_rig_golden.zip"))


def main():
    global TASK_DIR, TARGET_DIR, GOLDEN_DIR, GEN_OUT_DIR
    ap = argparse.ArgumentParser(description="Build task2 Arch 5 pack, goldens, figures, effort, and ZIPs.")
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
    counts = generate_pack(rng)
    print(f"      Generated borehole rows={counts['n_bh_rows']}, piezometer rows={counts['n_pz_rows']}, swarm frame rows={counts['n_fr_rows']}")
    print(f"[2/5] Running full golden + 19-variant + rival inversions directly off {TARGET_DIR} ...")
    res = solve_from_target()
    print("[3/5] Writing figures.json, effort.json, metadata.json ...")
    fig = write_json_artifacts(res)
    print("[4/5] Writing golden CSV, XLSX, and submission.md ...")
    build_goldens_and_submission(res, fig)
    print("[5/5] Stamping per-file mtimes and cutting deterministic ZIP archives ...")
    stamp_and_zip()
    print(f"BUILD COMPLETE: Winner = {res['winner']} | R_i = {fig['combine_risk_index']}")


if __name__ == "__main__":
    main()
