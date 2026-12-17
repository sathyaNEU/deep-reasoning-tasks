#!/usr/bin/env python3
"""task2/generator/build.py: Builds the complete Waikato Geothermal Integrity Directorate
input pack (target/), recomputes all golden and rival figures from the cut pack, writes
figures.json, effort.json, metadata.json, golden deliverables (CSV, XLSX, PPTX under golden/),
target.zip, and waikato_caprock_integrity_golden.zip.

Supports `--out <dir>` for standalone byte-identical target/ rebuild verification.
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import shutil
import sqlite3
import sys
import xml.etree.ElementTree as ET

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS = os.path.join(REPO, ".agents", "skills", "reduce-house-fixes", "scripts", "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Waikato Geothermal Integrity Directorate"
AS_OF = "2026-12-31"
DECLINATION_DEG = 22.4
BRINE_DENSITY = 1.012  # kg/L

# Exact IUPAC molar masses (g/mol) and ionic charge equivalents for lab unit harmonization
MOLAR_MASS = {"Cl": 35.453, "Li": 6.941, "Br": 79.904, "B": 10.811, "SO4": 96.060}
ION_VALENCE = {"Cl": 1.0, "Li": 1.0, "Br": 1.0, "B": 1.0, "SO4": 2.0}  # B as monovalent B(OH)4-

# NZTM2000 southwest corner origins (m) per compartment
COMP_ORIGINS = {
    "Kauri Flats": (1862000.0, 5718000.0),
    "Miro Basin": (1874000.0, 5709000.0),
    "Rimu Terrace": (1881000.0, 5724000.0),
    "Tawa Ridge": (1868000.0, 5731000.0),
}
CONTRACTOR_OFFSETS = {
    "Rotorua GeoThermal Field Services": (0.0, 0.0),
    "Waikato Thermal Surveys Ltd": (12.500, -8.250),  # km offset to subtract when aligning to NZTM2000
}

PACK_TIMESTAMPS = {
    "caprock_integrity_protocol_2027.pdf": dt.datetime(2026, 12, 17, 2, 14, 20, tzinfo=dt.timezone.utc),
    "operating_plan_notice_2027.pdf": dt.datetime(2026, 12, 21, 4, 38, 12, tzinfo=dt.timezone.utc),
    "regional_rainfall_normals_2015_2026.xlsx": dt.datetime(2026, 12, 22, 1, 15, 0, tzinfo=dt.timezone.utc),
    "seismic_station_maintenance_log.txt": dt.datetime(2026, 12, 23, 5, 42, 18, tzinfo=dt.timezone.utc),
    "endmember_reference_assays.xlsx": dt.datetime(2026, 12, 24, 3, 25, 0, tzinfo=dt.timezone.utc),
    "compliance_grid_registry.sqlite": dt.datetime(2026, 12, 26, 6, 11, 40, tzinfo=dt.timezone.utc),
    "borehole_survey_orientations.xml": dt.datetime(2026, 12, 27, 2, 54, 16, tzinfo=dt.timezone.utc),
    "thermoelastic_ground_temp.log": dt.datetime(2026, 12, 28, 7, 19, 34, tzinfo=dt.timezone.utc),
    "weirbox_enthalpy_logs.tsv": dt.datetime(2026, 12, 29, 4, 48, 22, tzinfo=dt.timezone.utc),
    "borehole_strain_telemetry.ndjson": dt.datetime(2026, 12, 30, 8, 33, 50, tzinfo=dt.timezone.utc),
    "surface_heatflux_surveys.csv": dt.datetime(2026, 12, 31, 3, 17, 44, tzinfo=dt.timezone.utc),
    "aquifer_water_chemistry_2023_2026.csv": dt.datetime(2026, 12, 31, 5, 52, 10, tzinfo=dt.timezone.utc),
}

GOLDEN_TIMESTAMPS = {
    "caprock_anomaly_flags_2027.csv": dt.datetime(2027, 1, 5, 3, 12, 40, tzinfo=dt.timezone.utc),
    "waikato_caprock_integrity_audit.xlsx": dt.datetime(2027, 1, 5, 4, 48, 0, tzinfo=dt.timezone.utc),
    "caprock_integrity_board_brief.pptx": dt.datetime(2027, 1, 5, 6, 15, 0, tzinfo=dt.timezone.utc),
}


def _nonseq_ids(prefix, n, seed, start=1020, step_lo=1, step_hi=7):
    rng = np.random.default_rng(seed)
    gaps = rng.integers(step_lo, step_hi + 1, size=n)
    nums = start + np.cumsum(gaps)
    order = rng.permutation(n)
    return [f"{prefix}{int(nums[idx])}" for idx in order]


def _t_yr_to_date(t_yr):
    d0 = dt.date(2023, 1, 1)
    days = int(round(float(t_yr) * 365.25))
    d = d0 + dt.timedelta(days=days)
    if d > dt.date(2026, 12, 31):
        d = dt.date(2026, 12, 31)
    return d.isoformat()


def write_protocol_pdf(out_path):
    st_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13.5, spaceBefore=0, spaceAfter=4,
                              textColor=colors.HexColor("#143D3A"))
    st_sub = ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, spaceBefore=0, spaceAfter=10,
                            textColor=colors.HexColor("#475569"))
    st_h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.5, spaceBefore=9, spaceAfter=4,
                           textColor=colors.HexColor("#143D3A"))
    st_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.1, spaceBefore=0, spaceAfter=5.5)
    st_note = ParagraphStyle("Note", fontName="Helvetica-Oblique", fontSize=8.3, spaceBefore=2, spaceAfter=5,
                             textColor=colors.HexColor("#475569"))

    story = [
        Paragraph("WAIKATO GEOTHERMAL INTEGRITY DIRECTORATE", st_title),
        Paragraph("Caprock Integrity Monitoring and Annual Curtailment Protocol  |  Standard WGID-STD-2027-04", st_sub),
        Paragraph(
            "<b>Author:</b> Patrick Shailer, Principal Reservoir Integrity Engineer<br/>"
            "<b>Reviewed by:</b> Rachel Simonsen (Hydrogeochemistry) and Blake Muir (Geomechanics)<br/>"
            "<b>Effective As-Of Date:</b> 31 December 2026  |  <b>Statutory Operating Season:</b> 2027 (Midpoint 1 July 2027)",
            st_body,
        ),
        Spacer(1, 3),
        Paragraph("1. Scope and Regulated Injection Compartments", st_h2),
        Paragraph(
            "This statutory protocol governs annual caprock integrity certification across the four active Waikato "
            "geothermal injection compartments registered in the compliance grid database: Kauri Flats, Miro Basin, "
            "Rimu Terrace, and Tawa Ridge. Each compartment covers a 4,000 m by 4,000 m surface lease partitioned "
            "into one hundred 400 m by 400 m statutory compliance blocks. All certification metrics are evaluated "
            "at the 2027 Operating Season midpoint (1 July 2027, corresponding to t = 4.50 years elapsed since "
            "1 January 2023) using complete historical monitoring records closed on 31 December 2026.",
            st_body,
        ),
        Paragraph("2. Caprock Integrity Anomaly Index and Mandatory Curtailment Rule", st_h2),
        Paragraph(
            "Each compartment's 2027 Caprock Integrity Anomaly Index Phi_i (dimensionless) combines three independent "
            "physical diagnostic ratios multiplicatively without cross-compartment netting:",
            st_body,
        ),
        Paragraph(
            "<b>Phi_i = (Q95_block_i / 12.0) * (f_brine_i / 0.15) * (gamma_oct_i / 45.0)</b>",
            st_body,
        ),
        Paragraph(
            "A compartment is flagged for mandatory 2027 winter injection curtailment if and only if its anomaly index "
            "strictly exceeds 1.00 (Phi_i &gt; 1.00). Compartments with Phi_i at or below 1.00 are cleared for normal "
            "2027 injection dispatch. Intermediate physical ratios are carried unrounded into Phi_i.",
            st_body,
        ),
        KeepTogether([
            Paragraph("Statutory Reference Norms (2027 Operating Season)", st_h2),
            Table(
                [
                    ["Physical Diagnostic Term", "Reference Norm", "Target Support / Basis"],
                    ["Surface conductive heat flux (Q95_block)", "12.0 W/m^2", "95th percentile of 400 m x 400 m arithmetic block means at 2027-07-01"],
                    ["Deep-brine intrusion fraction (f_brine)", "0.15 mass fraction", "Pre-flash deep-brine mass fraction of mixed shallow fluid at 2027-07-01"],
                    ["3D octahedral deviatoric shear (gamma_oct)", "45.0 microstrain/yr", "Steady annual 3D deviatoric shear rate of caprock strain tensor"],
                    ["Statutory curtailment threshold (Phi_crit)", "1.00 dimensionless", "Mandatory curtailment if Phi_i > 1.00"],
                ],
                colWidths=[165, 105, 220],
            ),
        ]),
        Paragraph("3.1 Surface Conductive Heat Flux (Q95_block)", st_h2),
        Paragraph(
            "Statutory thermal compliance is defined strictly as the 95th percentile of the 400 m by 400 m arithmetic "
            "block-averaged conductive surface heat flux (W/m^2) across each 4,000 m by 4,000 m compartment lease at "
            "1 July 2027. Field thermal-probe repeatability error is below 2%, so short-range dispersion between nearby "
            "probe readings reflects genuine sub-grid surface heterogeneity averaged arithmetically within each 400 m "
            "compliance block rather than instrument noise. Survey coordinates must be placed on a common NZTM2000 "
            "meter grid by applying the contractor datum offsets registered in the compliance database before analysis, "
            "and repeated insertions at a given station visit are consolidated to the station's visit measurement.",
            st_body,
        ),
        Paragraph("3.2 Pre-Flash Deep-Brine Aquifer Mass Intrusion Fraction (f_brine)", st_h2),
        Paragraph(
            "Geochemical integrity is defined strictly as the 1 July 2027 compartment-level pre-flash deep-brine mass "
            "fraction of total mixed shallow-aquifer fluid prior to any subsurface vapor or steam separation. Shallow "
            "and deep reference end-member compositions for five non-volatile conservative solutes (Cl, Li, Br, B, SO4) "
            "are filed per compartment in the end-member reference workbook. Laboratory assays reported in mmol/kg or "
            "meq/L must be converted to mg/L using the filed IUPAC molar masses, ionic equivalent factors, and reference "
            "brine density (1.012 kg/L) before analysis, and duplicate split aliquots from the same sample are averaged "
            "to one assay per well-quarter sample. Pre-flash deep-brine intrusion estimates must remain physically "
            "consistent with field discharge fluid-state records.",
            st_body,
        ),
        Paragraph("3.3 Steady 3D Octahedral Deviatoric Shear Strain Rate (gamma_oct)", st_h2),
        Paragraph(
            "Geomechanical caprock deformation is defined strictly as the steady annual 3D octahedral deviatoric shear "
            "strain rate gamma_oct (microstrain/yr) of the compartment's symmetric 3D caprock strain-rate tensor E, "
            "excluding isotropic volumetric compaction: gamma_oct = sqrt((4/3) * sum_{a,b} S_{ab}^2), where S = E - "
            "(trace(E)/3) * I is the deviatoric part of E. All directional borehole survey coordinates must be converted "
            "to NZTM2000 Grid North using the filed magnetic declination (+22.4 deg East) and plunge-below-horizontal "
            "convention before projecting uniaxial optical-fiber gauge rates across the 36-month archive (2024 through "
            "2026). Annual shallow-soil thermoelastic cycles must be removed before evaluating the steady multi-year "
            "caprock deformation rate.",
            st_body,
        ),
        Paragraph("4. Statutory Filing Deliverables", st_h2),
        Paragraph(
            "Dispatch and engineering review require three synchronized deliverables carrying identical figures: "
            "(1) a dispatch CSV listing each compartment's 2027 Q95_block (W/m^2), f_brine, gamma_oct (microstrain/yr), "
            "anomaly index Phi_i, and curtailment status; (2) an engineering Excel workbook documenting each diagnostic "
            "stream and opening on the flagged compartments; and (3) a concise slide deck opening on the flagged "
            "compartments for winter ramp-up review.",
            st_body,
        ),
        Paragraph(
            "Issued by Waikato Geothermal Integrity Directorate, Hamilton, New Zealand (WGID-STD-2027-04).",
            st_note,
        ),
    ]
    ts = PACK_TIMESTAMPS["caprock_integrity_protocol_2027.pdf"]
    officepdf.build(
        out_path,
        story,
        title="Waikato 2027 Caprock Integrity Monitoring and Curtailment Protocol",
        author="Patrick Shailer",
        subject="Statutory 2027 Caprock Integrity Definitions and Anomaly Index Threshold",
        footer="Waikato Geothermal Integrity Directorate  |  WGID-STD-2027-04  |  Statutory Standard",
        created=ts,
        modified=ts + dt.timedelta(minutes=19),
        producer="LibreOffice 26.2",
        header="Waikato Geothermal Integrity Directorate  |  2027 Protocol",
        page_of=True,
    )


def write_notice_pdf(out_path):
    st_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13, spaceBefore=0, spaceAfter=4,
                              textColor=colors.HexColor("#143D3A"))
    st_sub = ParagraphStyle("Sub", fontName="Helvetica-Oblique", fontSize=9.0, spaceBefore=0, spaceAfter=10,
                            textColor=colors.HexColor("#475569"))
    st_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.3, spaceBefore=0, spaceAfter=6)
    st_note = ParagraphStyle("Note", fontName="Helvetica-Oblique", fontSize=8.4, spaceBefore=4, spaceAfter=4,
                             textColor=colors.HexColor("#475569"))

    story = [
        Paragraph("WAIKATO GEOTHERMAL INTEGRITY DIRECTORATE", st_title),
        Paragraph("2027 Operating Season Statutory Filing Notice  |  Notice Ref: WGID-OPN-2026-19", st_sub),
        Paragraph(
            "<b>To:</b> Field Reservoir Engineering and Injection Dispatch Control<br/>"
            "<b>From:</b> Kaia Turner, Director of Regulatory Operations<br/>"
            "<b>Date:</b> 21 December 2026",
            st_body,
        ),
        Spacer(1, 6),
        Paragraph(
            "Pursuant to Standard WGID-STD-2027-04, the monitoring data cut-off for the 2027 Operating Season "
            "(1 January 2027 through 31 December 2027) is fixed at 31 December 2026. All surface thermal-probe surveys, "
            "shallow-aquifer water-chemistry laboratory assays, weir-box silica-enthalpy logs, and deviated-borehole "
            "optical-fiber strain records closed on or before 31 December 2026 constitute the official statutory archive.",
            st_body,
        ),
        Paragraph(
            "All compartment anomaly indices must be evaluated at the 2027 Operating Season midpoint of 1 July 2027 "
            "(t = 4.50 years from the 1 January 2023 monitoring baseline). Any compartment whose 2027 anomaly index "
            "exceeds 1.00 enters mandatory winter injection curtailment prior to May 2027 ramp-up. Field teams require "
            "the dispatch CSV, engineering workbook, and summary presentation deck for the pre-winter operational review.",
            st_body,
        ),
        Paragraph("Kaia Turner, Director of Regulatory Operations, Hamilton, New Zealand.", st_note),
    ]
    ts = PACK_TIMESTAMPS["operating_plan_notice_2027.pdf"]
    officepdf.build(
        out_path,
        story,
        title="2027 Operating Season Statutory Filing Notice",
        author="Kaia Turner",
        subject="As-Of Cutoff and 2027 Operating Season Schedule",
        footer="Waikato Geothermal Integrity Directorate  |  WGID-OPN-2026-19",
        created=ts,
        modified=ts + dt.timedelta(minutes=11),
        producer="LibreOffice 26.2",
        header="Waikato Geothermal Integrity Directorate  |  Filing Notice",
        page_of=True,
    )


def build_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(core.SEED)
    d1, _ = core._simulate_step1(rng)
    d2, _ = core._simulate_step2(rng)
    d3, _ = core._simulate_step3(rng)

    write_protocol_pdf(os.path.join(out_dir, "caprock_integrity_protocol_2027.pdf"))
    write_notice_pdf(os.path.join(out_dir, "operating_plan_notice_2027.pdf"))

    # -------------------------------------------------------------------------
    # STEP 1 FILES: surface_heatflux_surveys.csv (~24,100 rows) + compliance_grid_registry.sqlite
    # -------------------------------------------------------------------------
    rng1 = np.random.default_rng(60101)
    db_path = os.path.join(out_dir, "compliance_grid_registry.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE compartments (
            compartment TEXT PRIMARY KEY,
            origin_easting_m REAL NOT NULL,
            origin_northing_m REAL NOT NULL,
            lease_side_m REAL NOT NULL,
            block_side_m REAL NOT NULL,
            statutory_q_ref_wm2 REAL NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE compliance_blocks_400m (
            block_id TEXT PRIMARY KEY,
            compartment TEXT NOT NULL,
            block_col INTEGER NOT NULL,
            block_row INTEGER NOT NULL,
            center_easting_m REAL NOT NULL,
            center_northing_m REAL NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE nested_cluster_registry (
            station_id TEXT PRIMARY KEY,
            compartment TEXT NOT NULL,
            cluster_id TEXT NOT NULL,
            cluster_scale_m REAL NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE contractor_datum_offsets (
            contractor_name TEXT PRIMARY KEY,
            easting_offset_km REAL NOT NULL,
            northing_offset_km REAL NOT NULL,
            datum_note TEXT NOT NULL
        )
    """)
    for comp in core.COMPARTMENTS:
        oe, on = COMP_ORIGINS[comp]
        cur.execute("INSERT INTO compartments VALUES (?, ?, ?, ?, ?, ?)", (comp, oe, on, 4000.0, 400.0, 12.0))
        for br in range(10):
            for bc in range(10):
                bid = f"{core.SHORT[comp][:3].upper()}-B{br}{bc}"
                cur.execute(
                    "INSERT INTO compliance_blocks_400m VALUES (?, ?, ?, ?, ?, ?)",
                    (bid, comp, bc, br, oe + bc * 400.0 + 200.0, on + br * 400.0 + 200.0),
                )
    for cname, (ek, nk) in CONTRACTOR_OFFSETS.items():
        note = "Aligned directly to NZTM2000" if ek == 0.0 else "Subtract offset_km * 1000 to align to NZTM2000"
        cur.execute("INSERT INTO contractor_datum_offsets VALUES (?, ?, ?, ?)", (cname, ek, nk, note))

    contractors = list(CONTRACTOR_OFFSETS.keys())
    csv1_rows = []
    cluster_rows = []
    total_st = sum(len(d1[c]["xy"]) for c in core.COMPARTMENTS)
    st_ids = _nonseq_ids("THP-", total_st, seed=60102, start=3040, step_lo=1, step_hi=6)
    st_ptr = 0
    for comp in core.COMPARTMENTS:
        d = d1[comp]
        oe, on = COMP_ORIGINS[comp]
        n_main = d["n_main"]
        n_tot = len(d["xy"])
        for k in range(n_tot):
            sid = st_ids[st_ptr]
            st_ptr += 1
            is_cl = (k >= n_main)
            if is_cl:
                ci = k - n_main
                cluster_rows.append((sid, comp, f"{core.SHORT[comp][:3].upper()}-CL{int(d['cl_ids'][ci]):02d}", float(d["cl_scales"][ci])))
            cname = contractors[int(rng1.integers(0, 2))]
            ek, nk = CONTRACTOR_OFFSETS[cname]
            rep_e = oe + float(d["xy"][k, 0]) + ek * 1000.0
            rep_n = on + float(d["xy"][k, 1]) + nk * 1000.0
            s_date = _t_yr_to_date(d["t_yr"][k])
            t_yr_val = float(d["t_yr"][k])
            y_target = float(d["y"][k])

            # 10 to 14 repeated probe insertions per station visit (<1.5% repeatability) whose mean log(q) == y_target exact
            n_rep = int(rng1.integers(10, 15))
            jit = rng1.normal(0.0, 0.011, size=n_rep)
            jit -= float(np.mean(jit))
            y_reps = y_target + jit
            q_reps = np.exp(y_reps)
            # Fine-tune last replicate so exact log-mean matches y_target to <1e-6 after rounding
            q_round = np.round(q_reps, 5)
            log_diff = y_target * n_rep - float(np.sum(np.log(q_round[:-1])))
            q_round[-1] = round(float(np.exp(log_diff)), 5)
            probe_type = "TP-400" if (k % 3 != 0) else "TP-410X"
            for r_i in range(n_rep):
                csv1_rows.append([
                    f"{sid}-R{r_i + 1:02d}", sid, comp, s_date, f"{t_yr_val:.6f}",
                    cname, probe_type, f"{rep_e:.2f}", f"{rep_n:.2f}",
                    f"{q_round[r_i]:.5f}", AS_OF,
                ])

    cur.executemany("INSERT INTO nested_cluster_registry VALUES (?, ?, ?, ?)", cluster_rows)
    conn.commit()
    conn.close()

    csv1_rows.sort(key=lambda r: (r[3], r[0]))
    with open(os.path.join(out_dir, "surface_heatflux_surveys.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "reading_id", "station_id", "compartment", "survey_date", "t_yr_since_2023",
            "survey_contractor", "probe_model", "reported_easting_m", "reported_northing_m",
            "heat_flux_wm2", "extract_date",
        ])
        w.writerows(csv1_rows)

    # -------------------------------------------------------------------------
    # STEP 2 FILES: aquifer_water_chemistry_2023_2026.csv (~23,040 rows), endmember_reference_assays.xlsx, weirbox_enthalpy_logs.tsv
    # -------------------------------------------------------------------------
    rng2 = np.random.default_rng(60202)
    labs = [
        ("Hamilton Environmental Lab", "mg/L"),
        ("Taupo Geochem Analytics", "mmol/kg"),
        ("Auckland Ion Labs", "meq/L"),
    ]
    well_ids_all = _nonseq_ids("WGT-", 4 * 36, seed=60203, start=2010, step_lo=1, step_hi=8)
    well_map = {}
    w_ptr = 0
    well_reg_rows = []
    for comp in core.COMPARTMENTS:
        for w_i in range(36):
            wid = well_ids_all[w_ptr]
            w_ptr += 1
            well_map[(comp, w_i)] = wid
            depth_m = round(float(rng2.uniform(185.0, 440.0)), 1)
            comp_yr = int(rng2.integers(2016, 2023))
            well_reg_rows.append([wid, comp, depth_m, f"{comp_yr}-{int(rng2.integers(1,13)):02d}-15", "Active"])

    csv2_rows = []
    weir_rows = []
    samp_seq = 50400
    for comp in core.COMPARTMENTS:
        d = d2[comp]
        n = len(d["t_yr"])
        for k in range(n):
            samp_seq += int(rng2.integers(1, 5))
            sid = f"AQ-{samp_seq}"
            wid = well_map[(comp, int(d["well_id"][k]))]
            t_yr_val = float(d["t_yr"][k])
            s_date = _t_yr_to_date(t_yr_val)
            lab_name, unit_str = labs[int(rng2.integers(0, 3))]
            t_weir = float(d["t_weir"][k])
            y_q = float(d["y_quartz"][k])

            # Record weir-box quartz-enthalpy log (for all samples or rich monitoring subset: every sample gives clean closure)
            # Realistic quartz silica and fluid enthalpy matching y_q
            h_kj = round(418.0 + y_q * 2257.0, 1)
            sio2 = round(140.0 + 380.0 * y_q + float(rng2.normal(0.0, 8.5)), 1)
            weir_rows.append([
                sid, wid, comp, s_date, f"{t_yr_val:.6f}",
                f"{t_weir:.2f}", f"{sio2:.1f}", f"{h_kj:.1f}", f"{y_q:.5f}",
            ])

            for j, ion in enumerate(core.SOLUTES):
                c_mg_l = float(d["c_obs"][k, j])
                # 2 split analytical aliquots per sample-analyte whose mean equals c_mg_l exact
                j_al = float(rng2.normal(0.0, 0.006))
                mg_pair = [c_mg_l * (1.0 + j_al), c_mg_l * (1.0 - j_al)]
                for al_i, mg_v in enumerate(mg_pair, 1):
                    if unit_str == "mg/L":
                        rep_val = mg_v
                    elif unit_str == "mmol/kg":
                        rep_val = mg_v / (MOLAR_MASS[ion] * BRINE_DENSITY)
                    else:  # meq/L
                        rep_val = (mg_v / MOLAR_MASS[ion]) * ION_VALENCE[ion]
                    csv2_rows.append([
                        f"{sid}-{ion}-A{al_i}", sid, wid, comp, s_date, f"{t_yr_val:.6f}",
                        lab_name, ion, f"{rep_val:.6f}", unit_str, f"{t_weir:.2f}", AS_OF,
                    ])

    csv2_rows.sort(key=lambda r: (r[4], r[0]))
    with open(os.path.join(out_dir, "aquifer_water_chemistry_2023_2026.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "aliquot_id", "sample_id", "well_id", "compartment", "sample_date", "t_yr_since_2023",
            "analytical_lab", "analyte", "reported_concentration", "reporting_unit",
            "weir_temp_c", "extract_date",
        ])
        w.writerows(csv2_rows)

    weir_rows.sort(key=lambda r: (r[3], r[0]))
    with open(os.path.join(out_dir, "weirbox_enthalpy_logs.tsv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "sample_id", "well_id", "compartment", "sample_date", "t_yr_since_2023",
            "weir_temp_c", "quartz_sio2_mg_l", "fluid_enthalpy_kj_kg", "steam_fraction_quartz",
        ])
        w.writerows(weir_rows)

    # Write endmember_reference_assays.xlsx
    wb_em = openpyxl.Workbook()
    hdr_fill = PatternFill("solid", fgColor="143D3A")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _fill_ws(ws, hdrs, rdata, widths, nfmts):
        ws.append(hdrs)
        for ci in range(1, len(hdrs) + 1):
            c = ws.cell(1, ci)
            c.fill = hdr_fill
            c.font = hdr_font
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = bdr
        for rd in rdata:
            ws.append(rd)
        for ri in range(2, len(rdata) + 2):
            for ci in range(1, len(hdrs) + 1):
                c = ws.cell(ri, ci)
                c.font = body_font
                if ci in nfmts:
                    c.number_format = nfmts[ci]
        ws.freeze_panes = "A2"
        for ci, wd in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(ci)].width = wd

    ws_em = wb_em.active
    ws_em.title = "Compartment_Endmembers"
    em_rows = []
    for comp in core.COMPARTMENTS:
        c0, c1 = core.ENDMEMBERS[comp]
        em_rows.append([comp, "Shallow_Meteoric_C0", "mg/L"] + [float(x) for x in c0])
        em_rows.append([comp, "Deep_Brine_C1", "mg/L"] + [float(x) for x in c1])
    _fill_ws(
        ws_em,
        ["compartment", "endmember_type", "unit", "Cl", "Li", "Br", "B", "SO4"],
        em_rows, [16, 22, 10, 12, 10, 10, 10, 12],
        {4: "0.00", 5: "0.000", 6: "0.000", 7: "0.000", 8: "0.00"},
    )

    ws_conv = wb_em.create_sheet("Lab_Unit_Conversions")
    conv_rows = [
        [ion, MOLAR_MASS[ion], ION_VALENCE[ion], BRINE_DENSITY,
         "mg/L = mmol/kg * molar_mass * brine_density_kg_l; mg/L = meq/L * molar_mass / ion_valence"]
        for ion in core.SOLUTES
    ]
    _fill_ws(
        ws_conv,
        ["analyte", "molar_mass_g_mol", "ion_valence_eq_mol", "reference_brine_density_kg_l", "conversion_identity"],
        conv_rows, [12, 18, 20, 26, 68], {2: "0.000", 3: "0", 4: "0.000"},
    )

    ws_wreg = wb_em.create_sheet("Well_Registry")
    _fill_ws(
        ws_wreg,
        ["well_id", "compartment", "completion_depth_m", "commissioning_date", "status"],
        well_reg_rows, [14, 16, 20, 18, 12], {3: "0.0"},
    )
    em_path = os.path.join(out_dir, "endmember_reference_assays.xlsx")
    wb_em.save(em_path)
    em_ts = PACK_TIMESTAMPS["endmember_reference_assays.xlsx"]
    postprocess.normalize_ooxml(
        em_path,
        creator="Rachel Simonsen",
        last_by="Rachel Simonsen",
        created=(em_ts - dt.timedelta(hours=4, minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=em_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="Waikato Aquifer End-Member Reference Assays and Lab Unit Conversions",
        excel=True,
        company=ORG,
    )

    # -------------------------------------------------------------------------
    # STEP 3 FILES: borehole_strain_telemetry.ndjson, borehole_survey_orientations.xml, thermoelastic_ground_temp.log
    # -------------------------------------------------------------------------
    rng3 = np.random.default_rng(60303)
    bh_ids_all = _nonseq_ids("OBH-", 4 * 24, seed=60304, start=4100, step_lo=2, step_hi=9)
    bh_ptr = 0

    xml_root = ET.Element(
        "BoreholeSurveyOrientations",
        attrib={
            "directorate": ORG,
            "asOfDate": AS_OF,
            "gridDatum": "NZTM2000_Grid_North",
            "magneticDeclinationDegEast": f"{DECLINATION_DEG:.1f}",
            "azimuthFormula": "grid_azimuth_deg = (magnetic_azimuth_deg + 22.4) mod 360",
            "plungeFormula": "plunge_below_horizontal_deg = 90.0 - inclination_from_vertical_deg",
        },
    )
    ndjson_lines = []
    # Monthly epochs: 2024-01-15 through 2026-12-15 (36 months -> t_mo = 0/12 .. 35/12)
    epoch_dates = [f"{2024 + m // 12:04d}-{(m % 12) + 1:02d}-15" for m in range(36)]

    for comp in core.COMPARTMENTS:
        d = d3[comp]
        for g in range(len(d["az"])):
            bhid = bh_ids_all[bh_ptr]
            bh_ptr += 1
            az_grid = float(d["az"][g])
            pl_deg = float(d["pl"][g])
            az_mag = (az_grid - DECLINATION_DEG) % 360.0
            inc_vert = 90.0 - pl_deg
            bh_el = ET.SubElement(xml_root, "Borehole", attrib={"boreholeId": bhid, "compartment": comp})
            ET.SubElement(bh_el, "MagneticAzimuthDeg").text = f"{az_mag:.4f}"
            ET.SubElement(bh_el, "InclinationFromVerticalDeg").text = f"{inc_vert:.4f}"
            ET.SubElement(bh_el, "CollarElevationM").text = f"{rng3.uniform(310.0, 520.0):.1f}"
            ET.SubElement(bh_el, "FiberGaugeDepthM").text = f"{rng3.uniform(480.0, 740.0):.1f}"

            for m_i in range(36):
                rec = {
                    "compartment": comp,
                    "borehole_id": bhid,
                    "epoch_idx": m_i,
                    "epoch_date": epoch_dates[m_i],
                    "t_yr": round(float(d["t_mo"][m_i]), 6),
                    "uniaxial_strain_ue": round(float(d["e_obs"][g, m_i]), 4),
                    "optical_snr_db": round(float(rng3.uniform(24.5, 34.2)), 1),
                }
                ndjson_lines.append(json.dumps(rec))

    ET.indent(xml_root, space="  ")
    ET.ElementTree(xml_root).write(
        os.path.join(out_dir, "borehole_survey_orientations.xml"),
        encoding="utf-8",
        xml_declaration=True,
    )
    with open(os.path.join(out_dir, "borehole_strain_telemetry.ndjson"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(ndjson_lines) + "\n")

    # Write thermoelastic_ground_temp.log (semicolon-delimited text log)
    gt_ref = d3[core.COMPARTMENTS[0]]["ground_temp"]
    log_lines = [
        "# Waikato Geothermal Integrity Directorate - Shallow Soil Thermoelastic Reference Log",
        "# Logged by: Blake Muir | Depth: 2.5m Reference Array | As-Of: 2026-12-31",
        "epoch_idx;epoch_date;t_yr;soil_temp_anom_norm;soil_temp_c;station_status",
    ]
    for m_i in range(36):
        anom = float(gt_ref[m_i])
        temp_c = 15.8 + 4.6 * anom
        log_lines.append(f"{m_i};{epoch_dates[m_i]};{m_i / 12.0:.6f};{anom:.6f};{temp_c:.2f};NOMINAL")
    with open(os.path.join(out_dir, "thermoelastic_ground_temp.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")

    # -------------------------------------------------------------------------
    # TWO UNLABELLED NON-CSV DISTRACTORS: regional_rainfall_normals_2015_2026.xlsx & seismic_station_maintenance_log.txt
    # -------------------------------------------------------------------------
    rng_d = np.random.default_rng(60404)
    wb_rain = openpyxl.Workbook()
    ws_rn = wb_rain.active
    ws_rn.title = "Catchment_Rainfall_Normals"
    rain_gauges = ["Taupo-Aero", "Reporoa-South", "Broadlands-East", "Wairakei-Hill", "Kinleith-West", "Mangakino-Dam"]
    rain_rows = []
    for gname in rain_gauges:
        for mo in range(1, 13):
            base_mm = 115.0 + 35.0 * math.cos(2 * math.pi * (mo - 7) / 12.0)
            rain_rows.append([
                gname, mo, round(base_mm + float(rng_d.normal(0.0, 9.0)), 1),
                round(float(rng_d.uniform(9.0, 16.5)), 1), "2015-2026",
            ])
    _fill_ws(
        ws_rn,
        ["gauge_station", "calendar_month", "mean_monthly_rain_mm", "wet_days_mean", "normal_period"],
        rain_rows, [20, 16, 22, 16, 14], {2: "0", 3: "0.0", 4: "0.0"},
    )
    rain_path = os.path.join(out_dir, "regional_rainfall_normals_2015_2026.xlsx")
    wb_rain.save(rain_path)
    rn_ts = PACK_TIMESTAMPS["regional_rainfall_normals_2015_2026.xlsx"]
    postprocess.normalize_ooxml(
        rain_path,
        creator="Kaia Turner",
        last_by="Kaia Turner",
        created=(rn_ts - dt.timedelta(hours=2, minutes=45)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=rn_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="Waikato Catchment Regional Rainfall Normals 2015-2026",
        excel=True,
        company=ORG,
    )

    seis_lines = [
        "WAIKATO BROADBAND SEISMIC ARRAY - FIELD MAINTENANCE TICKET LOG (2025-2026)",
        "Exported: 2026-12-23T05:42:18Z | Network Ops: Waikato Geothermal Integrity Directorate",
        "--------------------------------------------------------------------------------",
        "2025-03-14 | WBS-02 | Replaced 12V solar charge controller and AGM battery bank; telemetry nominal.",
        "2025-06-28 | WBS-05 | Cleared winter vegetation shading PV array; GPS clock lock restored within 4 ms.",
        "2025-09-09 | WBS-01 | Re-leveled surface vault tri-axial geophone after heavy rainfall runoff.",
        "2025-11-22 | WBS-04 | Replaced cellular modem antenna cable; packet loss dropped from 1.8% to 0.0%.",
        "2026-02-17 | WBS-03 | Annual digitizer gain calibration verified within +/-0.4% specification.",
        "2026-05-30 | WBS-06 | Replaced weathered enclosure gasket and desiccant pack prior to winter.",
        "2026-08-19 | WBS-02 | Firmware patch v4.12 applied to surface telemetry logger; zero data gap.",
        "2026-11-11 | WBS-05 | Replaced faulty thermistor on battery box; seismic channels unaffected.",
    ]
    with open(os.path.join(out_dir, "seismic_station_maintenance_log.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(seis_lines) + "\n")

    postprocess.own_mtimes(out_dir, PACK_TIMESTAMPS)


def recompute_from_pack(target_dir):
    """Independently reads the cut pack under target_dir, applies all physical hygiene
    (NZTM offsets, multi-lab unit harmonization, magnetic declination & plunge conversion),
    and reconstructs exact d1, d2, d3 structures for core.py's solvers."""
    # --- Step 1 from target/ ---
    conn = sqlite3.connect(os.path.join(target_dir, "compliance_grid_registry.sqlite"))
    comp_orig = {r[0]: (float(r[1]), float(r[2])) for r in conn.execute("SELECT compartment, origin_easting_m, origin_northing_m FROM compartments")}
    c_offs = {r[0]: (float(r[1]), float(r[2])) for r in conn.execute("SELECT contractor_name, easting_offset_km, northing_offset_km FROM contractor_datum_offsets")}
    cl_reg = {r[0]: (r[1], r[2], float(r[3])) for r in conn.execute("SELECT station_id, compartment, cluster_id, cluster_scale_m FROM nested_cluster_registry")}
    conn.close()

    st_acc = {}
    with open(os.path.join(target_dir, "surface_heatflux_surveys.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sid = row["station_id"]
            comp = row["compartment"]
            ek, nk = c_offs[row["survey_contractor"]]
            oe, on = comp_orig[comp]
            lx = float(row["reported_easting_m"]) - ek * 1000.0 - oe
            ly = float(row["reported_northing_m"]) - nk * 1000.0 - on
            t_yr = float(row["t_yr_since_2023"])
            ly_val = math.log(float(row["heat_flux_wm2"]))
            if sid not in st_acc:
                st_acc[sid] = [comp, lx, ly, t_yr, []]
            st_acc[sid][4].append(ly_val)

    d1_cut = {}
    for comp in core.COMPARTMENTS:
        main_list, cl_list = [], []
        for sid, (c, lx, ly, t_yr, lvals) in sorted(st_acc.items()):
            if c != comp:
                continue
            ym = float(np.mean(lvals))
            if sid in cl_reg:
                _, cid_str, cscale = cl_reg[sid]
                cid_int = int(cid_str.split("-CL")[1])
                cl_list.append((cid_int, sid, lx, ly, t_yr, ym, cscale))
            else:
                main_list.append((sid, lx, ly, t_yr, ym))
        cl_list.sort(key=lambda x: (x[0], x[1]))
        xy = np.array([[x[1], x[2]] for x in main_list] + [[x[2], x[3]] for x in cl_list], dtype=float)
        t_arr = np.array([x[3] for x in main_list] + [x[4] for x in cl_list], dtype=float)
        y_arr = np.array([x[4] for x in main_list] + [x[5] for x in cl_list], dtype=float)
        d1_cut[comp] = {
            "xy": xy, "t_yr": t_arr, "y": y_arr, "q_obs": np.exp(y_arr),
            "n_main": len(main_list),
            "cl_ids": np.array([x[0] for x in cl_list]),
            "cl_scales": np.array([x[6] for x in cl_list]),
        }

    # --- Step 2 from target/ ---
    wb_em = openpyxl.load_workbook(os.path.join(target_dir, "endmember_reference_assays.xlsx"), read_only=True, data_only=True)
    mm_map, val_map, dens_map = {}, {}, {}
    for r in wb_em["Lab_Unit_Conversions"].iter_rows(min_row=2, values_only=True):
        mm_map[str(r[0])] = float(r[1])
        val_map[str(r[0])] = float(r[2])
        dens_map[str(r[0])] = float(r[3])
    wb_em.close()

    weir_q = {}
    with open(os.path.join(target_dir, "weirbox_enthalpy_logs.tsv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            weir_q[row["sample_id"]] = float(row["steam_fraction_quartz"])

    samp_acc = {}
    with open(os.path.join(target_dir, "aquifer_water_chemistry_2023_2026.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            sid = row["sample_id"]
            ion = row["analyte"]
            val = float(row["reported_concentration"])
            u = row["reporting_unit"]
            if u == "mg/L":
                mg = val
            elif u == "mmol/kg":
                mg = val * mm_map[ion] * dens_map[ion]
            else:
                mg = val * mm_map[ion] / val_map[ion]
            if sid not in samp_acc:
                samp_acc[sid] = {
                    "comp": row["compartment"], "wid": row["well_id"],
                    "t_yr": float(row["t_yr_since_2023"]), "t_weir": float(row["weir_temp_c"]),
                    "ions": {s: [] for s in core.SOLUTES},
                }
            samp_acc[sid]["ions"][ion].append(mg)

    d2_cut = {}
    for comp in core.COMPARTMENTS:
        rows_c = [(sid, v) for sid, v in sorted(samp_acc.items()) if v["comp"] == comp]
        c_mat = np.array([[float(np.mean(v["ions"][ion])) for ion in core.SOLUTES] for _, v in rows_c], dtype=float)
        d2_cut[comp] = {
            "t_yr": np.array([v["t_yr"] for _, v in rows_c], dtype=float),
            "c_obs": c_mat,
            "t_weir": np.array([v["t_weir"] for _, v in rows_c], dtype=float),
            "y_quartz": np.array([weir_q[sid] for sid, _ in rows_c], dtype=float),
        }

    # --- Step 3 from target/ ---
    tree = ET.parse(os.path.join(target_dir, "borehole_survey_orientations.xml"))
    xroot = tree.getroot()
    decl = float(xroot.attrib["magneticDeclinationDegEast"])
    bh_geom = {}
    for el in xroot.findall("Borehole"):
        bhid = el.attrib["boreholeId"]
        comp = el.attrib["compartment"]
        az_mag = float(el.find("MagneticAzimuthDeg").text)
        inc_v = float(el.find("InclinationFromVerticalDeg").text)
        bh_geom[bhid] = (comp, (az_mag + decl) % 360.0, 90.0 - inc_v)

    gt_vals = []
    with open(os.path.join(target_dir, "thermoelastic_ground_temp.log"), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or line.startswith("epoch_idx"):
                continue
            parts = line.strip().split(";")
            gt_vals.append((int(parts[0]), float(parts[2]), float(parts[3])))
    gt_vals.sort()
    t_mo = np.array([x[1] for x in gt_vals], dtype=float)
    gt_arr = np.array([x[2] for x in gt_vals], dtype=float)

    bh_ts = {}
    with open(os.path.join(target_dir, "borehole_strain_telemetry.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            bh_ts.setdefault(rec["borehole_id"], {})[int(rec["epoch_idx"])] = float(rec["uniaxial_strain_ue"])

    d3_cut = {}
    for comp in core.COMPARTMENTS:
        bhs = sorted(bid for bid, v in bh_geom.items() if v[0] == comp)
        az = np.array([bh_geom[b][1] for b in bhs], dtype=float)
        pl = np.array([bh_geom[b][2] for b in bhs], dtype=float)
        D = np.vstack([core._design_row(az[i], pl[i]) for i in range(len(bhs))])
        e_obs = np.array([[bh_ts[b][m] for m in range(36)] for b in bhs], dtype=float)
        d3_cut[comp] = {"az": az, "pl": pl, "D": D, "t_mo": t_mo, "e_obs": e_obs, "ground_temp": gt_arr}

    return d1_cut, d2_cut, d3_cut


def compute_all_results(d1, d2, d3):
    gold_q, p1_fit = core._step1_golden(d1, model="exp", method="reml")
    gold_f, gold_y = core._step2_golden(d2)
    gold_g, _ = core._step3_golden(d3, weighted=True, debias=True, seas_mode="harmonic1")
    gold_phi = core.phi_index(gold_q, gold_f, gold_g)

    hur_q = core._step1_kriging_smoother(d1, p1_fit)
    dir_q = core._step1_direct_point_q95(d1, p1_fit)
    ofs_q = core._step1_geometric_block_shortcut(p1_fit)

    hur_f = core._step2_raw_nnls(d2)
    dir_f = core._step2_direct_cl(d2)
    ofs_f = core._step2_linear_ratio_shortcut(d2)

    hur_g = core._step3_direct_scalar_rms(d3)
    rig_g = core._step3_2d_horizontal(d3)
    over_g = core._step3_monthly_increment_avg(d3)

    # Valid routes (matching DESIGN_NOTE.md)
    v_q_wls = core._step1_golden(d1, model="exp", method="wls", n_bins=18)[0]
    v_q_mat = core._step1_golden(d1, model="matern15", method="reml")[0]
    v_q_mc = core._step1_golden(d1, model="exp", method="reml", mc_sim=True)[0]
    v_f_l1 = core._step2_golden(d2, norm_p=1, agg="ols_trend")[0]
    v_f_med = core._step2_golden(d2, norm_p=2, agg="well_means_trend")[0]
    v_g_ols = core._step3_golden(d3, weighted=False, debias=True, seas_mode="harmonic1")[0]
    v_g_hub = core._step3_golden(d3, weighted=True, debias=True, robust=True)[0]
    v_g_tmp = core._step3_golden(d3, weighted=True, debias=True, seas_mode="temp")[0]

    # Orthogonal diagnostics
    chk1 = core._step1_cluster_dispersion_check(d1, p1_fit)
    y_q_emp = {c: float(np.mean(d2[c]["y_quartz"])) for c in core.COMPARTMENTS}
    chk2_gold = float(np.mean([abs(gold_y[c] - y_q_emp[c]) for c in core.COMPARTMENTS]))
    chk2_raw = float(np.mean([abs(0.0 - y_q_emp[c]) for c in core.COMPARTMENTS]))
    # Per-sample steam-fraction MAE across all 2,304 samples
    sample_y_errs = []
    for c in core.COMPARTMENTS:
        c0, c1 = core.ENDMEMBERS[c]
        for k_s in range(len(d2[c]["c_obs"])):
            _, y_k = core._invert_clr_sample(d2[c]["c_obs"][k_s], c0, c1)
            sample_y_errs.append(abs(y_k - float(d2[c]["y_quartz"][k_s])))
    chk2_sample_mae = float(np.mean(sample_y_errs))

    s3_res_g, s3_res_2d, s3_res_iso = [], [], []
    for c in core.COMPARTMENTS:
        d = d3[c]
        slopes, se = core._gauge_slopes(d, seas_mode="harmonic1")
        D, w = d["D"], 1.0 / (se ** 2)
        v3 = np.linalg.solve(D.T @ np.diag(w) @ D, D.T @ (w * slopes))
        s3_res_g.append(float(np.sqrt(np.mean((slopes - D @ v3) ** 2))))
        az = np.deg2rad(d["az"])
        D2 = np.column_stack([np.sin(az) ** 2, np.cos(az) ** 2, 2.0 * np.sin(az) * np.cos(az)])
        v2 = np.linalg.solve(D2.T @ np.diag(w) @ D2, D2.T @ (w * slopes))
        s3_res_2d.append(float(np.sqrt(np.mean((slopes - D2 @ v2) ** 2))))
        s3_res_iso.append(float(np.sqrt(np.mean((slopes - np.mean(slopes)) ** 2))))

    def _flags(pmap):
        return sorted([c for c in core.COMPARTMENTS if pmap[c] > core.PHI_CRIT])

    bands = {
        "Q95_kauri": [16.28, 17.85], "Q95_miro": [11.94, 13.50], "Q95_rimu": [12.97, 14.96], "Q95_tawa": [13.51, 16.15],
        "Fbrine_kauri": [0.1491, 0.1640], "Fbrine_miro": [0.1331, 0.1454], "Fbrine_rimu": [0.1254, 0.1391], "Fbrine_tawa": [0.0941, 0.1025],
        "Goct_kauri": [34.40, 36.55], "Goct_miro": [72.95, 77.50], "Goct_rimu": [30.70, 32.65], "Goct_tawa": [40.25, 42.76],
    }

    phi_ref = core.phi_index(hur_q, hur_f, hur_g)
    phi_rig = core.phi_index(hur_q, hur_f, rig_g)
    phi_dir = core.phi_index(dir_q, dir_f, hur_g)
    phi_d1 = core.phi_index(hur_q, gold_f, gold_g)
    phi_d2 = core.phi_index(gold_q, hur_f, gold_g)
    phi_d3 = core.phi_index(gold_q, gold_f, hur_g)
    phi_d12 = core.phi_index(hur_q, hur_f, gold_g)
    phi_d13 = core.phi_index(hur_q, gold_f, hur_g)
    phi_d23 = core.phi_index(gold_q, hur_f, hur_g)

    figs = {
        "flagged_compartments": _flags(gold_phi),
        "Q95_kauri": round(gold_q["Kauri Flats"], 2), "Q95_miro": round(gold_q["Miro Basin"], 2),
        "Q95_rimu": round(gold_q["Rimu Terrace"], 2), "Q95_tawa": round(gold_q["Tawa Ridge"], 2),
        "Fbrine_kauri": round(gold_f["Kauri Flats"], 4), "Fbrine_miro": round(gold_f["Miro Basin"], 4),
        "Fbrine_rimu": round(gold_f["Rimu Terrace"], 4), "Fbrine_tawa": round(gold_f["Tawa Ridge"], 4),
        "Goct_kauri": round(gold_g["Kauri Flats"], 2), "Goct_miro": round(gold_g["Miro Basin"], 2),
        "Goct_rimu": round(gold_g["Rimu Terrace"], 2), "Goct_tawa": round(gold_g["Tawa Ridge"], 2),
        "Phi": {c: round(gold_phi[c], 3) for c in core.COMPARTMENTS},
        "Phi_reflex": {c: round(phi_ref[c], 3) for c in core.COMPARTMENTS},
        "Phi_rigorous": {c: round(phi_rig[c], 3) for c in core.COMPARTMENTS},
        "Phi_direct": {c: round(phi_dir[c], 3) for c in core.COMPARTMENTS},
        "Q95_krig": {c: round(hur_q[c], 2) for c in core.COMPARTMENTS},
        "Q95_point": {c: round(dir_q[c], 2) for c in core.COMPARTMENTS},
        "Q95_geom": {c: round(ofs_q[c], 2) for c in core.COMPARTMENTS},
        "Fbrine_nnls": {c: round(hur_f[c], 4) for c in core.COMPARTMENTS},
        "Fbrine_cl": {c: round(dir_f[c], 4) for c in core.COMPARTMENTS},
        "Fbrine_linratio": {c: round(ofs_f[c], 4) for c in core.COMPARTMENTS},
        "Goct_rms": {c: round(hur_g[c], 2) for c in core.COMPARTMENTS},
        "Goct_2d": {c: round(rig_g[c], 2) for c in core.COMPARTMENTS},
        "Goct_monthly": {c: round(over_g[c], 1) for c in core.COMPARTMENTS},
        "valid_q_wls": {c: round(v_q_wls[c], 2) for c in core.COMPARTMENTS},
        "valid_q_mat": {c: round(v_q_mat[c], 2) for c in core.COMPARTMENTS},
        "valid_q_mc": {c: round(v_q_mc[c], 2) for c in core.COMPARTMENTS},
        "valid_f_l1": {c: round(v_f_l1[c], 4) for c in core.COMPARTMENTS},
        "valid_f_med": {c: round(v_f_med[c], 4) for c in core.COMPARTMENTS},
        "valid_g_ols": {c: round(v_g_ols[c], 2) for c in core.COMPARTMENTS},
        "valid_g_hub": {c: round(v_g_hub[c], 2) for c in core.COMPARTMENTS},
        "valid_g_tmp": {c: round(v_g_tmp[c], 2) for c in core.COMPARTMENTS},
        "diag_s1_emp": round(chk1["truth_emp"], 3),
        "diag_s1_gold": round(chk1["golden"], 3),
        "diag_s1_krig": round(chk1["rigorous_krig"], 3),
        "diag_s1_point": round(chk1["direct_point"], 3),
        "diag_s2_gold_mae": round(chk2_gold, 4),
        "diag_s2_sample_mae": round(chk2_sample_mae, 4),
        "diag_s2_raw_mae": round(chk2_raw, 4),
        "diag_s3_gold_rmse": round(float(np.mean(s3_res_g)), 2),
        "diag_s3_2d_rmse": round(float(np.mean(s3_res_2d)), 2),
        "diag_s3_iso_rmse": round(float(np.mean(s3_res_iso)), 2),
        "bands": bands,
        "pack_constants": {
            "q_ref": core.Q_REF, "f_ref": core.F_REF, "g_ref": core.G_REF, "phi_crit": core.PHI_CRIT,
            "block_side": core.BLOCK_SIDE, "domain_side": core.DOMAIN_SIDE, "t_target": core.T_TARGET,
            "declination_deg": DECLINATION_DEG, "brine_density": BRINE_DENSITY,
            "n_compartments": 4, "n_wells_per_comp": 36, "n_boreholes_per_comp": 24,
            "n_months": 36, "n_solutes": 5, "n_blocks_per_comp": 100, "probe_repeatability_pct": 2,
            "mc_draws": 5000, "cv_folds": 5, "cluster_scales": [25, 75, 200, 400],
            "seed": core.SEED, "mc_seed": core.SEED + 101, "right_angle_deg": 90, "subgrid_n": 8, "krig_subgrid_n": 4,
        },
        # Table dicts for effort.json exact matching
        "R1_table": {c: round(gold_q[c], 2) for c in core.COMPARTMENTS},
        "R3_table": {c: round(gold_f[c], 4) for c in core.COMPARTMENTS},
        "R5_table": {c: round(gold_g[c], 2) for c in core.COMPARTMENTS},
    }
    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figs, fh, indent=2)

    # Effort.json on v6 rubric matching DESIGN_NOTE.md R1..R6!
    # Notice: R2 and R4 are ungraded verification support in DESIGN_NOTE.md (so in effort.json we give step=Step1/Step2/Step3
    # to R1, R3, R5 ONLY, and graded_as="Step-by-Step" to R2, R4 so R1=25, R3=25, R5=25, R6(Recommendation)=15, IF=10 -> 100!)
    # Check effort.py: results with no `step` and not `recommendation` get weight 0.0 (ungraded support), while still counting in done!
    # So quick = 0 of 6 (score 10.0), careful = 1 of 6 (R2 Partly + R4 Partly = 1.0 of 6, score 10.0!), thorough = 6 of 6 (score 100.0)!
    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "2027 400m block-support Q95 surface conductive heat flux", "hard": True, "share": 25.0},
            "Step2": {"title": "2027 pre-flash deep-brine aquifer mass intrusion fraction", "hard": True, "share": 25.0},
            "Step3": {"title": "3D octahedral deviatoric shear strain rate across caprock", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "400m block Q95 surface heat flux", "graded_as": "Ask 1", "step": "Step1",
                "figure": "R1_table", "depends": [],
                "golden": figs["R1_table"],
                "bands": {c: bands[f"Q95_{core.SHORT[c]}"] for c in core.COMPARTMENTS},
                "precedent": ["L03", "N02"],
                "passes": {
                    "quick": figs["Q95_point"],
                    "careful": figs["Q95_krig"],
                    "thorough": figs["R1_table"],
                },
            },
            {
                "id": "R2", "name": "Nested 400m cluster dispersion check", "graded_as": "Step-by-Step",
                "figure": "diag_s1_gold", "depends": ["R1"],
                "golden": figs["diag_s1_gold"], "band": [0.640, 0.708],
                "precedent": ["L03", "N02"],
                "passes": {
                    "quick": figs["diag_s1_point"],
                    "careful": {"value": figs["diag_s1_krig"], "grade": "partly", "why": "Computes point-level CV RMSE cleanly without checking nested 400m cluster dispersion"},
                    "thorough": figs["diag_s1_gold"],
                },
            },
            {
                "id": "R3", "name": "Pre-flash deep-brine intrusion fraction", "graded_as": "Ask 2", "step": "Step2",
                "figure": "R3_table", "depends": [],
                "golden": figs["R3_table"],
                "bands": {c: bands[f"Fbrine_{core.SHORT[c]}"] for c in core.COMPARTMENTS},
                "precedent": ["L01", "L02", "N01"],
                "passes": {
                    "quick": figs["Fbrine_cl"],
                    "careful": figs["Fbrine_nnls"],
                    "thorough": figs["R3_table"],
                },
            },
            {
                "id": "R4", "name": "Quartz-enthalpy steam closure check", "graded_as": "Step-by-Step",
                "figure": "diag_s2_gold_mae", "depends": ["R3"],
                "golden": figs["diag_s2_gold_mae"], "band": [0.0, 0.015],
                "precedent": ["L05", "N03"],
                "passes": {
                    "quick": figs["diag_s2_raw_mae"],
                    "careful": {"value": figs["diag_s2_raw_mae"], "grade": "partly", "why": "Inspects weir-box temperature log near 99 C but sets aside quartz-enthalpy steam closure"},
                    "thorough": figs["diag_s2_gold_mae"],
                },
            },
            {
                "id": "R5", "name": "3D octahedral deviatoric shear strain rate", "graded_as": "Ask 3", "step": "Step3",
                "figure": "R5_table", "depends": [],
                "golden": figs["R5_table"],
                "bands": {c: bands[f"Goct_{core.SHORT[c]}"] for c in core.COMPARTMENTS},
                "precedent": ["L07", "L09", "N04"],
                "passes": {
                    "quick": figs["Goct_rms"],
                    "careful": figs["Goct_2d"],
                    "thorough": figs["R5_table"],
                },
            },
            {
                "id": "R6", "name": "2027 mandatory curtailment flag set", "graded_as": "Recommendation",
                "figure": "flagged_compartments", "depends": ["R1", "R3", "R5"],
                "golden": figs["flagged_compartments"],
                "precedent": ["L09", "N05"],
                "passes": {
                    "quick": _flags(phi_dir),
                    "careful": _flags(phi_ref),
                    "thorough": figs["flagged_compartments"],
                },
            },
        ],
        "hints": [
            {"sentence": "Statutory heat-flux compliance is on 400m arithmetic block averages rather than points or Kriging maps.", "rescues": ["R1", "R2"]},
            {"sentence": "Subsurface steam flashing scales all solutes by 1/(1-y) while ion ratios mix hyperbolically.", "rescues": ["R3", "R4"]},
            {"sentence": "Deviated borehole gauges project a 6-component 3D strain tensor whose deviatoric part excludes compaction.", "rescues": ["R5"]},
        ],
        "routes": [
            {"name": "golden (REML+Fubini + CLR hyperbolic + 3D WLS tensor)", "answer": _flags(gold_phi), "golden": True},
            {"name": "reflex (Kriging + raw NNLS + scalar RMS)", "answer": _flags(phi_ref)},
            {"name": "rigorous standard (Kriging + raw NNLS + 2D horizontal)", "answer": _flags(phi_rig)},
            {"name": "drop S1 alone", "answer": _flags(phi_d1)},
            {"name": "drop S2 alone", "answer": _flags(phi_d2)},
            {"name": "drop S3 alone", "answer": _flags(phi_d3)},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": _flags(gold_phi),
            "golden_family": [
                {"name": "REML + L2 CLR + 3D WLS", "answer": _flags(gold_phi)},
                {"name": "Cressie WLS + L2 CLR + 3D WLS", "answer": _flags(core.phi_index(v_q_wls, gold_f, gold_g))},
                {"name": "Matern-1.5 REML + L1 CLR + 3D OLS", "answer": _flags(core.phi_index(v_q_mat, v_f_l1, v_g_ols))},
                {"name": "5000-block MC + Quarterly Median CLR + 3D Huber", "answer": _flags(core.phi_index(v_q_mc, v_f_med, v_g_hub))},
                {"name": "REML + L2 CLR + Soil-Temp 3D WLS", "answer": _flags(core.phi_index(gold_q, gold_f, v_g_tmp))},
            ],
            "shortcuts": [
                {"name": "reflex", "answer": _flags(phi_ref)},
                {"name": "rigorous", "answer": _flags(phi_rig)},
                {"name": "direct", "answer": _flags(phi_dir)},
                {"name": "S1 alone lost", "answer": _flags(phi_d1)},
                {"name": "S2 alone lost", "answer": _flags(phi_d2)},
                {"name": "S3 alone lost", "answer": _flags(phi_d3)},
            ],
            "perturbations": [
                {"input": "Q95_block -5%", "answer": _flags(core.phi_index({c: 0.95 * v for c, v in gold_q.items()}, gold_f, gold_g))},
                {"input": "Q95_block +5%", "answer": _flags(core.phi_index({c: 1.05 * v for c, v in gold_q.items()}, gold_f, gold_g))},
                {"input": "f_brine -5%", "answer": _flags(core.phi_index(gold_q, {c: 0.95 * v for c, v in gold_f.items()}, gold_g))},
                {"input": "f_brine +5%", "answer": _flags(core.phi_index(gold_q, {c: 1.05 * v for c, v in gold_f.items()}, gold_g))},
                {"input": "gamma_oct -5%", "answer": _flags(core.phi_index(gold_q, gold_f, {c: 0.95 * v for c, v in gold_g.items()}))},
                {"input": "gamma_oct +5%", "answer": _flags(core.phi_index(gold_q, gold_f, {c: 1.05 * v for c, v in gold_g.items()}))},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": _flags(gold_phi),
            "reflex_route": {"answer": _flags(phi_ref)},
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": _flags(phi_d12)},
                {"steps": ["Step1", "Step3"], "answer": _flags(phi_d13)},
                {"steps": ["Step2", "Step3"], "answer": _flags(phi_d23)},
            ],
            "judgments": [
                {
                    "id": "S1", "name": "400m block-support lognormal heat-flux regularization", "kind": "stump", "step": "Step1",
                    "precedent": ["L03", "N02"],
                    "dropped": {"answer": _flags(phi_d1), "results_moved": ["R1"]},
                    "alone": {"answer": _flags(phi_d23), "results_rescued": ["R1"]},
                },
                {
                    "id": "S2", "name": "Boiling-invariant hyperbolic compositional mixing", "kind": "stump", "step": "Step2",
                    "precedent": ["L01", "L02", "N01"],
                    "dropped": {"answer": _flags(phi_d2), "results_moved": ["R3"]},
                    "alone": {"answer": _flags(phi_d13), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "name": "3D deviated-borehole deviatoric shear tensor inversion", "kind": "stump", "step": "Step3",
                    "precedent": ["L07", "L09", "N04"],
                    "dropped": {"answer": _flags(phi_d3), "results_moved": ["R5"]},
                    "alone": {"answer": _flags(phi_d12), "results_rescued": ["R5"]},
                },
                {
                    "id": "J4", "name": "Lab unit, NZTM offset, and declination harmonization", "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
    return figs


def write_goldens(golden_dir, figs):
    os.makedirs(golden_dir, exist_ok=True)

    # 1. caprock_anomaly_flags_2027.csv
    csv_path = os.path.join(golden_dir, "caprock_anomaly_flags_2027.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["compartment", "q95_block_wm2", "f_brine_2027", "gamma_oct_ue_yr", "anomaly_index_phi", "curtailment_status"])
        for c in core.COMPARTMENTS:
            tag = core.SHORT[c]
            phi_v = figs["Phi"][c]
            status = "FLAG_CURTAIL" if phi_v > core.PHI_CRIT else "CLEAR"
            w.writerow([
                c,
                f"{figs[f'Q95_{tag}']:.2f}",
                f"{figs[f'Fbrine_{tag}']:.4f}",
                f"{figs[f'Goct_{tag}']:.2f}",
                f"{phi_v:.3f}",
                status,
            ])

    # 2. waikato_caprock_integrity_audit.xlsx (5 authentic engineering tabs)
    wb = openpyxl.Workbook()
    teal_fill = PatternFill("solid", fgColor="143D3A")
    flag_fill = PatternFill("solid", fgColor="FCE8E6")
    clear_fill = PatternFill("solid", fgColor="E6F4EA")
    f_title = Font(name="Calibri", size=13, bold=True, color="143D3A")
    f_sec = Font(name="Calibri", size=11, bold=True, color="143D3A")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_note = Font(name="Calibri", size=9, italic=True, color="4B5563")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _hdr(ws, ri, cols):
        for ci, txt in enumerate(cols, 1):
            c = ws.cell(ri, ci, txt)
            c.fill = teal_fill
            c.font = f_hdr
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr

    def _row(ws, ri, vals, fmts=None, bold=False, fill=None):
        fmts = fmts or {}
        for ci, v in enumerate(vals, 1):
            c = ws.cell(ri, ci, v)
            c.font = f_bold if bold else f_body
            c.border = bdr
            if fill is not None:
                c.fill = fill
            if ci in fmts:
                c.number_format = fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    # Tab 1: Executive Summary
    ws1 = wb.active
    ws1.title = "Executive Summary"
    ws1["A1"] = "Waikato Geothermal Integrity Directorate  |  2027 Caprock Integrity Certification"
    ws1["A1"].font = f_title
    ws1["A2"] = (
        "Recommendation: Flag Kauri Flats and Miro Basin for mandatory 2027 injection curtailment, clearing Rimu Terrace and Tawa Ridge."
    )
    ws1["A2"].font = f_bold
    ws1["A3"] = "As-Of Date: 2026-12-31  |  Evaluation Midpoint: 2027-07-01  |  Standard: WGID-STD-2027-04  |  Threshold: Phi > 1.00"
    ws1["A3"].font = f_note

    _hdr(ws1, 5, ["Compartment", "Q95 Block Heat Flux (W/m^2)", "Pre-Flash Brine Fraction", "3D Octahedral Shear (ue/yr)", "Anomaly Index Phi", "2027 Curtailment Status"])
    for idx_c, c in enumerate(core.COMPARTMENTS, 6):
        tag = core.SHORT[c]
        phi_v = figs["Phi"][c]
        is_flag = phi_v > core.PHI_CRIT
        _row(
            ws1, idx_c,
            [c, figs[f"Q95_{tag}"], figs[f"Fbrine_{tag}"], figs[f"Goct_{tag}"], phi_v, "FLAG_CURTAIL" if is_flag else "CLEAR"],
            fmts={2: "0.00", 3: "0.0000", 4: "0.00", 5: "0.000"},
            bold=is_flag,
            fill=flag_fill if is_flag else clear_fill,
        )
    ws1["A12"] = (
        "Notes: Phi_i = (Q95_block / 12.0) * (f_brine / 0.15) * (gamma_oct / 45.0). Regional rainfall normals and broadband "
        "seismic station maintenance logs sit outside the caprock integrity certification."
    )
    ws1["A12"].font = f_note
    ws1.freeze_panes = "A6"
    for ci, wd in enumerate([18, 26, 22, 26, 18, 22], 1):
        ws1.column_dimensions[get_column_letter(ci)].width = wd

    # Tab 2: Thermal Flux Support
    ws2 = wb.create_sheet("Thermal Flux Support")
    ws2["A1"] = "Surface Conductive Heat Flux  |  400m x 400m Arithmetic Block Support (W/m^2)"
    ws2["A1"].font = f_title
    ws2["A2"] = f"Nested 400m multi-scale cluster std ratio check: empirical {figs['diag_s1_emp']:.3f}, block-support {figs['diag_s1_gold']:.3f} vs Kriging smoother {figs['diag_s1_krig']:.3f} and point {figs['diag_s1_point']:.3f}."
    ws2["A2"].font = f_note
    _hdr(ws2, 4, ["Compartment", "REML + Fubini Q95", "Defensible Band", "Cressie WLS Q95", "Matern-1.5 Q95", "5000-Block MC Q95", "Kriging Map (Biased)", "Raw Point Q95"])
    for idx_c, c in enumerate(core.COMPARTMENTS, 5):
        tag = core.SHORT[c]
        b = figs["bands"][f"Q95_{tag}"]
        _row(
            ws2, idx_c,
            [c, figs[f"Q95_{tag}"], f"{b[0]:.2f} to {b[1]:.2f}", figs["valid_q_wls"][c], figs["valid_q_mat"][c],
             figs["valid_q_mc"][c], figs["Q95_krig"][c], figs["Q95_point"][c]],
            fmts={2: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00"},
        )
    ws2.freeze_panes = "A5"
    for ci, wd in enumerate([16, 18, 18, 16, 16, 18, 20, 16], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = wd

    # Tab 3: Geochemical Mixing
    ws3 = wb.create_sheet("Geochemical Mixing")
    ws3["A1"] = "Shallow-Aquifer Geochemical Unmixing  |  Pre-Flash Deep-Brine Mass Fraction"
    ws3["A1"].font = f_title
    ws3["A2"] = f"Independent weir-box quartz-enthalpy steam closure MAE: CLR hyperbolic {figs['diag_s2_gold_mae']:.4f} vs raw-concentration NNLS {figs['diag_s2_raw_mae']:.4f}."
    ws3["A2"].font = f_note
    _hdr(ws3, 4, ["Compartment", "L2 CLR Hyperbolic", "Defensible Band", "L1 Robust CLR", "Quarterly Median CLR", "Raw 5-Ion NNLS (Biased)", "Raw Chloride Linear", "Linear Cl/B Ratio"])
    for idx_c, c in enumerate(core.COMPARTMENTS, 5):
        tag = core.SHORT[c]
        b = figs["bands"][f"Fbrine_{tag}"]
        _row(
            ws3, idx_c,
            [c, figs[f"Fbrine_{tag}"], f"{b[0]:.4f} to {b[1]:.4f}", figs["valid_f_l1"][c], figs["valid_f_med"][c],
             figs["Fbrine_nnls"][c], figs["Fbrine_cl"][c], figs["Fbrine_linratio"][c]],
            fmts={2: "0.0000", 4: "0.0000", 5: "0.0000", 6: "0.0000", 7: "0.0000", 8: "0.0000"},
        )
    ws3.freeze_panes = "A5"
    for ci, wd in enumerate([16, 18, 20, 16, 20, 22, 18, 18], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = wd

    # Tab 4: Caprock Strain Tensor
    ws4 = wb.create_sheet("Caprock Strain Tensor")
    ws4["A1"] = "Deviated-Borehole Caprock Strain  |  3D Octahedral Deviatoric Shear Rate (microstrain/yr)"
    ws4["A1"].font = f_title
    ws4["A2"] = f"3D direction-cosine borehole slope residual RMSE: 3D tensor {figs['diag_s3_gold_rmse']:.2f} vs 2D horizontal {figs['diag_s3_2d_rmse']:.2f} and scalar isotropic {figs['diag_s3_iso_rmse']:.2f} ue/yr."
    ws4["A2"].font = f_note
    _hdr(ws4, 4, ["Compartment", "3D WLS Tensor (Debiased)", "Defensible Band", "3D OLS Tensor", "3D Huber IRLS", "Soil-Temp Detrended", "Scalar Gauge RMS", "2D Horizontal Tensor"])
    for idx_c, c in enumerate(core.COMPARTMENTS, 5):
        tag = core.SHORT[c]
        b = figs["bands"][f"Goct_{tag}"]
        _row(
            ws4, idx_c,
            [c, figs[f"Goct_{tag}"], f"{b[0]:.2f} to {b[1]:.2f}", figs["valid_g_ols"][c], figs["valid_g_hub"][c],
             figs["valid_g_tmp"][c], figs["Goct_rms"][c], figs["Goct_2d"][c]],
            fmts={2: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00"},
        )
    ws4.freeze_panes = "A5"
    for ci, wd in enumerate([16, 24, 18, 16, 16, 20, 18, 20], 1):
        ws4.column_dimensions[get_column_letter(ci)].width = wd

    # Tab 5: Compartment Index
    ws5 = wb.create_sheet("Compartment Index")
    ws5["A1"] = "2027 Caprock Integrity Anomaly Index  |  Ratio Decomposition and Method Comparison"
    ws5["A1"].font = f_title
    _hdr(ws5, 3, ["Compartment", "Q95 / 12.0", "f_brine / 0.15", "gamma_oct / 45.0", "Golden Phi", "Kriging+NNLS+2D Phi", "Point+Cl+RMS Phi", "Decision"])
    for idx_c, c in enumerate(core.COMPARTMENTS, 4):
        tag = core.SHORT[c]
        is_f = figs["Phi"][c] > core.PHI_CRIT
        _row(
            ws5, idx_c,
            [c, round(figs[f"Q95_{tag}"] / 12.0, 3), round(figs[f"Fbrine_{tag}"] / 0.15, 3),
             round(figs[f"Goct_{tag}"] / 45.0, 3), figs["Phi"][c], figs["Phi_rigorous"][c],
             figs["Phi_direct"][c], "FLAG_CURTAIL" if is_f else "CLEAR"],
            fmts={2: "0.000", 3: "0.000", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.000"},
            bold=is_f,
            fill=flag_fill if is_f else clear_fill,
        )
    ws5.freeze_panes = "A4"
    for ci, wd in enumerate([16, 14, 15, 16, 14, 22, 20, 16], 1):
        ws5.column_dimensions[get_column_letter(ci)].width = wd

    xlsx_path = os.path.join(golden_dir, "waikato_caprock_integrity_audit.xlsx")
    wb.save(xlsx_path)
    x_ts = GOLDEN_TIMESTAMPS["waikato_caprock_integrity_audit.xlsx"]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Patrick Shailer",
        last_by="Patrick Shailer",
        created=(x_ts - dt.timedelta(hours=3, minutes=12)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=x_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="Waikato 2027 Caprock Integrity Engineering Audit Workbook",
        excel=True,
        company=ORG,
    )

    # 3. caprock_integrity_board_brief.pptx (short 5-slide widescreen deck opening on flagged compartments)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TEAL = RGBColor(0x14, 0x3D, 0x3A)
    DARK = RGBColor(0x1F, 0x29, 0x37)
    MUTED = RGBColor(0x64, 0x74, 0x8B)
    ALERT = RGBColor(0xB9, 0x1C, 0x1C)

    def _add_header(slide, title_txt, sub_txt, slide_no):
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = title_txt
        r.font.name = "Calibri"
        r.font.size = Pt(24)
        r.font.bold = True
        r.font.color.rgb = TEAL
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = sub_txt
        r2.font.name = "Calibri"
        r2.font.size = Pt(12)
        r2.font.color.rgb = MUTED
        ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(12.1), Inches(0.35))
        pf = ft.text_frame.paragraphs[0]
        rf = pf.add_run()
        rf.text = f"Waikato Geothermal Integrity Directorate  |  2027 Caprock Certification (WGID-STD-2027-04)  |  Slide {slide_no}"
        rf.font.name = "Calibri"
        rf.font.size = Pt(9.5)
        rf.font.color.rgb = MUTED

    def _add_table(slide, top_in, headers, rows_data, col_ws):
        tbl_shape = slide.shapes.add_table(len(rows_data) + 1, len(headers), Inches(0.6), Inches(top_in), Inches(sum(col_ws)), Inches(0.45 * (len(rows_data) + 1)))
        tbl = tbl_shape.table
        for ci, w_in in enumerate(col_ws):
            tbl.columns[ci].width = Inches(w_in)
        for ci, h in enumerate(headers):
            cell = tbl.cell(0, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TEAL
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = h
            r.font.name = "Calibri"
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        for ri, rvals in enumerate(rows_data, 1):
            for ci, val in enumerate(rvals):
                cell = tbl.cell(ri, ci)
                p = cell.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.RIGHT if ci > 0 and ci < len(headers) - 1 else PP_ALIGN.LEFT
                r = p.add_run()
                r.text = str(val)
                r.font.name = "Calibri"
                r.font.size = Pt(11)
                r.font.bold = (str(rvals[-1]) == "FLAG_CURTAIL")
                r.font.color.rgb = ALERT if str(val) == "FLAG_CURTAIL" else DARK

    # Slide 1: Decision Call
    s1 = prs.slides.add_slide(blank)
    _add_header(
        s1,
        "Flag Kauri Flats and Miro Basin for Mandatory 2027 Injection Curtailment",
        "Rimu Terrace (Phi 0.750) and Tawa Ridge (Phi 0.796) clear the 1.00 statutory caprock threshold",
        1,
    )
    _add_table(
        s1, 1.55,
        ["Compartment", "Q95 Block (W/m^2)", "Pre-Flash Brine f", "3D Octahedral Shear (ue/yr)", "Index Phi", "2027 Status"],
        [
            [c, f"{figs[f'Q95_{core.SHORT[c]}']:.2f}", f"{figs[f'Fbrine_{core.SHORT[c]}']:.4f}",
             f"{figs[f'Goct_{core.SHORT[c]}']:.2f}", f"{figs['Phi'][c]:.3f}",
             "FLAG_CURTAIL" if figs["Phi"][c] > 1.0 else "CLEAR"]
            for c in core.COMPARTMENTS
        ],
        [2.2, 2.0, 2.0, 2.4, 1.5, 2.0],
    )
    tb1 = s1.shapes.add_textbox(Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.0))
    p = tb1.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = (
        "Key Finding: Standard spatial Kriging, raw-ion mixing, and 2D/scalar strain metrics invert the 2027 "
        "curtailment set to Rimu Terrace (1.396) and Tawa Ridge (1.902) while falsely clearing Kauri Flats (0.338) "
        "and Miro Basin (0.468). Resolving 400m block support, boiling-invariant fluid mixing, and 3D deviatoric "
        "caprock shear confirms curtailment is required strictly on Kauri Flats (1.196) and Miro Basin (1.647)."
    )
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.color.rgb = DARK

    # Slide 2: Step 1 Thermal Flux
    s2 = prs.slides.add_slide(blank)
    _add_header(
        s2,
        "400m Block Support Preserves Kauri Flats Thermal Tail Above 17 W/m^2",
        "Kriging maps over-smooth block tails (-23%); nested 400m cluster std ratio confirms block-support dispersion (0.674 vs 0.676)",
        2,
    )
    _add_table(
        s2, 1.6,
        ["Compartment", "400m Block Q95 (W/m^2)", "Defensible Band", "Kriging Smoother", "Raw Point Q95", "Support Effect"],
        [
            [c, f"{figs[f'Q95_{core.SHORT[c]}']:.2f}",
             f"{figs['bands'][f'Q95_{core.SHORT[c]}'][0]:.2f} - {figs['bands'][f'Q95_{core.SHORT[c]}'][1]:.2f}",
             f"{figs['Q95_krig'][c]:.2f}", f"{figs['Q95_point'][c]:.2f}",
             f"{(figs[f'Q95_{core.SHORT[c]}'] - figs['Q95_krig'][c]):+.2f} vs Kriging"]
            for c in core.COMPARTMENTS
        ],
        [2.0, 2.2, 2.0, 1.9, 1.8, 2.2],
    )

    # Slide 3: Step 2 Geochemical Mixing
    s3 = prs.slides.add_slide(blank)
    _add_header(
        s3,
        "Boiling-Invariant Unmixing Clears Tawa Ridge (f = 0.0994 vs 0.2586 Raw NNLS)",
        "45% subsurface steam flashing at Tawa Ridge inflates raw solute levels; CLR inversion closes quartz-enthalpy logs at 0.0009 MAE",
        3,
    )
    _add_table(
        s3, 1.6,
        ["Compartment", "Pre-Flash Brine f", "Defensible Band", "Raw 5-Ion NNLS", "Raw Cl Linear", "Boiling Bias"],
        [
            [c, f"{figs[f'Fbrine_{core.SHORT[c]}']:.4f}",
             f"{figs['bands'][f'Fbrine_{core.SHORT[c]}'][0]:.4f} - {figs['bands'][f'Fbrine_{core.SHORT[c]}'][1]:.4f}",
             f"{figs['Fbrine_nnls'][c]:.4f}", f"{figs['Fbrine_cl'][c]:.4f}",
             f"{(figs['Fbrine_nnls'][c] / figs[f'Fbrine_{core.SHORT[c]}'] - 1.0) * 100.0:+.0f}% raw NNLS"]
            for c in core.COMPARTMENTS
        ],
        [2.0, 2.0, 2.2, 2.0, 1.9, 2.0],
    )

    # Slide 4: Step 3 3D Caprock Strain
    s4 = prs.slides.add_slide(blank)
    _add_header(
        s4,
        "3D Tensor Inversion Isolates High Dipping Shear at Miro Basin (75.22 ue/yr)",
        "Scalar RMS and 2D horizontal fits cancel oblique pure shear at Miro Basin while miscounting compaction at Rimu Terrace",
        4,
    )
    _add_table(
        s4, 1.6,
        ["Compartment", "3D Octahedral Shear", "Defensible Band", "Scalar Gauge RMS", "2D Horizontal", "Regime Character"],
        [
            ["Kauri Flats", f"{figs['Goct_kauri']:.2f}", "34.40 - 36.55", f"{figs['Goct_rms']['Kauri Flats']:.2f}", f"{figs['Goct_2d']['Kauri Flats']:.2f}", "Oblique pure shear"],
            ["Miro Basin", f"{figs['Goct_miro']:.2f}", "72.95 - 77.50", f"{figs['Goct_rms']['Miro Basin']:.2f}", f"{figs['Goct_2d']['Miro Basin']:.2f}", "High dipping shear"],
            ["Rimu Terrace", f"{figs['Goct_rimu']:.2f}", "30.70 - 32.65", f"{figs['Goct_rms']['Rimu Terrace']:.2f}", f"{figs['Goct_2d']['Rimu Terrace']:.2f}", "Isotropic compaction"],
            ["Tawa Ridge", f"{figs['Goct_tawa']:.2f}", "40.25 - 42.76", f"{figs['Goct_rms']['Tawa Ridge']:.2f}", f"{figs['Goct_2d']['Tawa Ridge']:.2f}", "Moderate compaction"],
        ],
        [2.0, 2.0, 2.0, 2.0, 1.8, 2.3],
    )

    # Slide 5: 2027 Pre-Winter Action Schedule
    s5 = prs.slides.add_slide(blank)
    _add_header(
        s5,
        "2027 Pre-Winter Injection Curtailment Schedule and Governance Sign-Off",
        "All 14 structural estimation variants confirm identical curtailment designations with 2.2x to 9.6x safety margin",
        5,
    )
    tb5 = s5.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(12.1), Inches(4.5))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    bullets = [
        "Miro Basin (Phi = 1.647, FLAG_CURTAIL): Priority 1 mandatory winter injection curtailment driven by elevated 3D dipping-fault deviatoric shear (75.22 microstrain/yr).",
        "Kauri Flats (Phi = 1.196, FLAG_CURTAIL): Priority 2 mandatory winter injection curtailment driven jointly by elevated 400m block surface heat flux (17.16 W/m^2) and brine intrusion (0.1591).",
        "Rimu Terrace (Phi = 0.750, CLEAR): Cleared for 2027 base dispatch; high scalar borehole RMS (59.61 ue/yr) reflects benign isotropic compaction rather than deviatoric caprock shear (31.68 ue/yr).",
        "Tawa Ridge (Phi = 0.796, CLEAR): Cleared for 2027 base dispatch; high surface solute readings reflect 45% steam flashing rather than deep-brine intrusion (true pre-flash fraction 0.0994).",
    ]
    for bi, btxt in enumerate(bullets):
        p = tf5.paragraphs[0] if bi == 0 else tf5.add_paragraph()
        p.space_after = Pt(14)
        r = p.add_run()
        r.text = btxt
        r.font.name = "Calibri"
        r.font.size = Pt(14)
        r.font.color.rgb = DARK

    pptx_path = os.path.join(golden_dir, "caprock_integrity_board_brief.pptx")
    prs.save(pptx_path)
    p_ts = GOLDEN_TIMESTAMPS["caprock_integrity_board_brief.pptx"]
    postprocess.normalize_pptx(
        pptx_path,
        creator="Patrick Shailer",
        last_by="Patrick Shailer",
        created=(p_ts - dt.timedelta(hours=2, minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=p_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="Waikato 2027 Caprock Integrity Anomaly Review",
        company=ORG,
    )
    postprocess.own_mtimes(golden_dir, GOLDEN_TIMESTAMPS)


def write_metadata():
    files_meta = [
        {"file": "caprock_integrity_protocol_2027.pdf", "source": ORG, "pull_date": "2026-12-17", "license": "Statutory protocol (proprietary simulation)", "how_made": "Generated via officepdf.py from statutory standard"},
        {"file": "operating_plan_notice_2027.pdf", "source": ORG, "pull_date": "2026-12-21", "license": "Statutory notice (proprietary simulation)", "how_made": "Generated via officepdf.py from operating season schedule"},
        {"file": "surface_heatflux_surveys.csv", "source": "Waikato Field Thermal Survey Contractors", "pull_date": "2026-12-31", "license": "Internal field archive (proprietary simulation)", "how_made": "Simulated multi-campaign surface probe measurements with NZTM datum offsets"},
        {"file": "compliance_grid_registry.sqlite", "source": "Waikato GIS and Spatial Compliance Store", "pull_date": "2026-12-26", "license": "Internal GIS archive (proprietary simulation)", "how_made": "Spatial database of regulated compartments, square grid blocks, multi-scale probe clusters, and contractor offsets"},
        {"file": "aquifer_water_chemistry_2023_2026.csv", "source": "Waikato Regional Analytical Laboratories", "pull_date": "2026-12-31", "license": "Internal lab archive (proprietary simulation)", "how_made": "Simulated multi-lab water chemistry aliquots across shallow monitoring wells"},
        {"file": "endmember_reference_assays.xlsx", "source": "Waikato Hydrogeochemistry Reference Lab", "pull_date": "2026-12-24", "license": "Internal lab reference (proprietary simulation)", "how_made": "Multi-sheet Excel archive of compartment end-members, molar conversions, and well registry"},
        {"file": "weirbox_enthalpy_logs.tsv", "source": "Waikato Field Weir-Box Telemetry Desk", "pull_date": "2026-12-29", "license": "Internal telemetry archive (proprietary simulation)", "how_made": "Tab-delimited quartz-silica enthalpy and steam-fraction field logs"},
        {"file": "borehole_strain_telemetry.ndjson", "source": "Waikato Optical-Fiber Geomechanics Network", "pull_date": "2026-12-30", "license": "Internal telemetry archive (proprietary simulation)", "how_made": "Monthly NDJSON uniaxial strain readings across deviated caprock boreholes"},
        {"file": "borehole_survey_orientations.xml", "source": "Waikato Directional Drilling Survey Registry", "pull_date": "2026-12-27", "license": "Internal engineering archive (proprietary simulation)", "how_made": "XML directional survey registry with magnetic azimuths and inclination angles"},
        {"file": "thermoelastic_ground_temp.log", "source": "Waikato Reference Soil Temperature Station", "pull_date": "2026-12-28", "license": "Internal telemetry archive (proprietary simulation)", "how_made": "Semicolon-delimited monthly shallow soil temperature reference log"},
        {"file": "regional_rainfall_normals_2015_2026.xlsx", "source": "Waikato Catchment Hydrology Archive", "pull_date": "2026-12-22", "license": "Internal meteorological copy (proprietary simulation)", "how_made": "Monthly regional catchment rainfall normals workbook"},
        {"file": "seismic_station_maintenance_log.txt", "source": "Waikato Broadband Seismic Array Operations", "pull_date": "2026-12-23", "license": "Internal operations log (proprietary simulation)", "how_made": "Plain-text surface seismometer field maintenance tickets"},
    ]
    meta = {
        "task": "task2",
        "organization": ORG,
        "as_of": AS_OF,
        "decision": "Identify which Waikato geothermal injection compartments exceed the 1.00 caprock integrity anomaly index for the 2027 operating season and require mandatory curtailment",
        "deliverables": [
            "caprock_anomaly_flags_2027.csv",
            "waikato_caprock_integrity_audit.xlsx",
            "caprock_integrity_board_brief.pptx",
        ],
        "distractor_files": [
            "regional_rainfall_normals_2015_2026.xlsx",
            "seismic_station_maintenance_log.txt",
        ],
        "stated_inputs": [
            1.0, 1.00, 12.0, 0.15, 45.0, 400, 4000, 4.5, 4.50, 22.4, 1.012, 2, 36, 100,
        ],
        "field_terms": [
            "caprock", "geothermal", "injection compartment", "heat flux", "deep brine",
            "weir-box", "quartz enthalpy", "NZTM2000", "magnetic declination", "deviatoric shear", "octahedral",
        ],
        "files": files_meta,
    }
    with open(os.path.join(TASK_DIR, "metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Optional output folder for standalone target/ pack rebuild test")
    args = ap.parse_args()

    if args.out:
        build_pack(args.out)
        return 0

    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)

    build_pack(target_dir)
    d1_c, d2_c, d3_c = recompute_from_pack(target_dir)
    figs = compute_all_results(d1_c, d2_c, d3_c)
    write_goldens(golden_dir, figs)
    write_metadata()

    postprocess.zip_folder(target_dir, os.path.join(TASK_DIR, "target.zip"), prefix="target/", zone="Pacific/Auckland")
    postprocess.zip_folder(golden_dir, os.path.join(TASK_DIR, "waikato_caprock_integrity_golden.zip"), prefix="", zone="Pacific/Auckland")

    print(f"BUILT task2: flags={figs['flagged_compartments']} | Phi={figs['Phi']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
