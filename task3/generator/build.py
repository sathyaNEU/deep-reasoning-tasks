#!/usr/bin/env python3
"""task3/generator/build.py -- Architecture 2 (v2) deterministic pack, golden, figures.json, effort.json, and zip builder.

Imports the frozen mathematical core from task3/generator/core.py and generates:
  - 12 authentic input files under target/ spanning 8 formats (pdf, csv, tsv, sqlite, jsonl, xlsx, json, log)
  - 2 golden deliverables under golden/ (q3_2027_sla_tier_schedule.csv, alderbrook_q3_2027_forecast_certification.xlsx)
  - generator/figures.json, generator/effort.json, metadata.json
  - target.zip and golden.zip with distinct per-file timestamps (zone America/Los_Angeles)

Usage:
  python3 task3/generator/build.py                # full build into task3/
  python3 task3/generator/build.py --out <dir>    # target pack only into <dir> (for byte-identical rebuild gate)
"""
import argparse
import csv
import datetime as dt
import itertools
import json
import math
import os
import shutil
import sqlite3
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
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

ORG = "Alderbrook Statistical Computing Lab"
TZ_PT = ZoneInfo("America/Los_Angeles")
AS_OF_DATE = "2027-06-30"
TIER_LABELS = {0: "Tier 1 (Standard)", 1: "Tier 2 (Buffered)", 2: "Tier 3 (Dedicated-Failover)"}
CLASS_LABELS = {0: "Benign", 1: "Minor", 2: "Major", 3: "Critical"}
EPOCHS = ("2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2")
EPOCH_DATE_SPANS = {
    "2024-H1": (dt.date(2024, 1, 2), dt.date(2024, 6, 28)),
    "2024-H2": (dt.date(2024, 7, 1), dt.date(2024, 12, 30)),
    "2025-H1": (dt.date(2025, 1, 2), dt.date(2025, 6, 29)),
    "2025-H2": (dt.date(2025, 7, 1), dt.date(2025, 12, 30)),
    "2026-H1": (dt.date(2026, 1, 2), dt.date(2026, 6, 29)),
    "2026-H2": (dt.date(2026, 7, 1), dt.date(2026, 12, 30)),
}

# 9 staging pipelines (all governed by authentic MAR(1,1) dynamics so R5 footprint holds across all units)
STAGING_S1_PARAMS = {
    "Canary-Edge":   {"status": "staging", "phi": 0.34, "psi": 0.71, "sigma": 0.51, "nu": 2.80, "tau": 3.70, "base": 11.4},
    "Drift-Replay":  {"status": "staging", "phi": 0.52, "psi": 0.62, "sigma": 0.44, "nu": 2.90, "tau": 3.45, "base": 14.2},
    "Atlas-Grid":    {"status": "staging", "phi": 0.28, "psi": 0.74, "sigma": 0.55, "nu": 2.70, "tau": 3.90, "base": 16.8},
    "Kestrel-Queue": {"status": "staging", "phi": 0.61, "psi": 0.49, "sigma": 0.62, "nu": 2.85, "tau": 3.55, "base": 10.6},
    "Vortex-Ingest": {"status": "staging", "phi": 0.41, "psi": 0.66, "sigma": 0.49, "nu": 2.75, "tau": 3.65, "base": 13.1},
    "Boreal-Eval":   {"status": "staging", "phi": 0.30, "psi": 0.73, "sigma": 0.53, "nu": 2.68, "tau": 3.80, "base": 15.5},
    "Nimbus-Sim":    {"status": "staging", "phi": 0.57, "psi": 0.54, "sigma": 0.59, "nu": 2.95, "tau": 3.40, "base": 12.7},
    "Cedar-Stage":   {"status": "staging", "phi": 0.38, "psi": 0.69, "sigma": 0.47, "nu": 2.82, "tau": 3.50, "base": 14.9},
    "Rainier-Bench": {"status": "staging", "phi": 0.48, "psi": 0.60, "sigma": 0.52, "nu": 2.78, "tau": 3.60, "base": 11.9},
}
PROD_BASE_LEVELS = {"Pulse-Nowcast": 12.8, "Strata-Batch": 15.4, "Sentinel-Stream": 10.9}
PIPE_STEP_SCALE = {
    "Pulse-Nowcast": 1.04, "Strata-Batch": 0.96, "Sentinel-Stream": 1.12,
    "Canary-Edge": 0.88, "Drift-Replay": 1.07, "Atlas-Grid": 0.91,
    "Kestrel-Queue": 1.15, "Vortex-Ingest": 0.83, "Boreal-Eval": 1.02,
    "Nimbus-Sim": 0.94, "Cedar-Stage": 1.09, "Rainier-Bench": 0.87,
}
# Sub-1e-3 realistic jitter on the final 2 origin days so no artificial .xx0000 trailing zeros appear
ORIGIN_JITTER = {
    "Pulse-Nowcast": (0.000317, -0.000284),
    "Strata-Batch": (-0.000241, 0.000358),
    "Sentinel-Stream": (0.000293, -0.000312),
}

# 2 staging pipelines in Step 2 (also governed by genuine 2-component compound-Poisson severity for R5 footprint)
STAGING_S2_PARAMS = {
    "Canary-Edge": {
        "p2": 0.28, "m1": 0.38, "s1": 0.17, "m2": 6.10, "s2": 1.65,
        "d": 2.10, "lam_lo": 6.2, "lam_hi": 11.0, "n_shifts": 4000,
    },
    "Drift-Replay": {
        "p2": 0.48, "m1": 0.50, "s1": 0.22, "m2": 8.40, "s2": 1.50,
        "d": 7.20, "lam_lo": 5.6, "lam_hi": 10.4, "n_shifts": 4000,
    },
}

# 1 staging pipeline in Step 3 (also governed by genuine 8D rotated 4D-invariant + 4D-spurious DGP for R5 footprint)
STAGING_S3_PARAMS = {
    "Canary-Edge": {
        "pi_envs": [
            np.array([0.56, 0.24, 0.14, 0.06]),
            np.array([0.53, 0.25, 0.15, 0.07]),
            np.array([0.50, 0.25, 0.16, 0.09]),
            np.array([0.48, 0.25, 0.17, 0.10]),
            np.array([0.45, 0.25, 0.19, 0.11]),
            np.array([0.43, 0.25, 0.20, 0.12]),
        ],
        "pi_2027": np.array([0.34, 0.23, 0.25, 0.18]),
        "delta_2027": np.array([-2.10, -0.85, 0.60, -0.50]),
        "V_q3": 390.0,
        "q_seed": 3199,
        "sep_inv": 1.08,
        "sep_spu": 1.02,
        "temp": 0.41,
        "logit_bias": np.array([0.36, 0.08, -0.18, -0.44]),
    },
}

SCHEDULE_WINDOWS = [
    ("2022-01-01", "2022-12-31", 0.00, 2.50, "pool-legacy-a"),
    ("2023-01-01", "2023-12-31", 0.85, 2.50, "pool-legacy-b"),
    ("2024-01-01", "2024-12-31", 1.70, 1.00, "pool-v3-std"),
    ("2025-01-01", "2026-06-30", 2.45, 1.00, "pool-v3-ext"),
    ("2026-07-01", "2027-09-30", 3.10, 1.00, "pool-v4-prod"),
]


def tier_idx(exposure_usdk):
    return int(sum(1 for cut in core.TIER_LINES if exposure_usdk >= cut))


def utc_dt(iso_z):
    return dt.datetime.strptime(iso_z, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def generate_world():
    """Draw the exact frozen Arch 2 core arrays (matching core.py RNG seeds and loop order) plus breadth cohorts."""
    rng1 = np.random.default_rng(202701)
    rng2 = np.random.default_rng(202702)
    rng3 = np.random.default_rng(202703)

    # Step 1: exact 2000-day series per production pipeline + 2 forecast-origin days (2027-06-29, 2027-06-30)
    s1_series = {}
    for m in core.PIPELINES:
        p = core.S1_PARAMS[m]
        y_hist = core.simulate_mar11(p["phi"], p["psi"], p["sigma"], p["nu"], p["T"], rng1)
        j1, j2 = ORIGIN_JITTER[m]
        s1_series[m] = np.concatenate([y_hist, np.array([p["y_tm1"] + j1, p["y_t"] + j2], dtype=float)])

    rng1_stg = np.random.default_rng(202711)
    for m, sp in STAGING_S1_PARAMS.items():
        s1_series[m] = core.simulate_mar11(sp["phi"], sp["psi"], sp["sigma"], sp["nu"], 2002, rng1_stg)

    # Step 2: exact compound-Poisson shift settlement totals + shift arrival rates from core.py
    s2_data = {}
    for m in core.PIPELINES:
        S, lams = core.s2_simulate_shifts(core.S2_PARAMS[m], rng2)
        s2_data[m] = {"S": S, "lams": lams, "d": core.S2_PARAMS[m]["d"]}

    rng2_stg = np.random.default_rng(202722)
    for m, prm in STAGING_S2_PARAMS.items():
        S, lams = core.s2_simulate_shifts(prm, rng2_stg)
        s2_data[m] = {"S": S, "lams": lams, "d": prm["d"]}

    # Step 3: exact 6-environment 8D rotated labeled benchmarks + unlabeled Q3 2027 shadow stream from core.py
    s3_data = {}
    for m in core.PIPELINES:
        s3_data[m] = core.s3_simulate_pipeline(core.S3_PARAMS[m], rng3)

    rng3_stg = np.random.default_rng(202733)
    for m, prm in STAGING_S3_PARAMS.items():
        s3_data[m] = core.s3_simulate_pipeline(prm, rng3_stg, n_env=800, n_t=1500)

    return s1_series, s2_data, s3_data


def baseline_and_divisor(pipeline_id, pt_date_str):
    base0 = PROD_BASE_LEVELS.get(pipeline_id, STAGING_S1_PARAMS.get(pipeline_id, {}).get("base", 12.0))
    sc = PIPE_STEP_SCALE.get(pipeline_id, 1.0)
    for s_dt, e_dt, offset, div, _ in SCHEDULE_WINDOWS:
        if s_dt <= pt_date_str <= e_dt:
            return round(base0 + offset * sc, 4), div
    raise ValueError((pipeline_id, pt_date_str))


def write_policy_pdf(path):
    """Write alderbrook_q3_2027_release_policy.pdf via officepdf.build (pure business WHAT, zero method hints)."""
    title_st = ParagraphStyle("TitleSt", fontName="Helvetica-Bold", fontSize=14, spaceAfter=6, textColor=colors.HexColor("#1B365D"))
    sub_st = ParagraphStyle("SubSt", fontName="Helvetica", fontSize=9.2, spaceAfter=10, textColor=colors.HexColor("#4A5568"))
    h1_st = ParagraphStyle("H1St", fontName="Helvetica-Bold", fontSize=10.8, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    body_st = ParagraphStyle("BodySt", fontName="Helvetica", fontSize=9.2, spaceAfter=5, leading=13)
    note_st = ParagraphStyle("NoteSt", fontName="Helvetica-Oblique", fontSize=8.4, spaceAfter=4, textColor=colors.HexColor("#4A5568"))

    story = [
        Paragraph("Alderbrook Statistical Computing Lab", title_st),
        Paragraph("Q3 2027 Probabilistic Inference Platform SLA Provisioning Policy (Document Policy-OPS-2027-04)", sub_st),
        Paragraph(
            "<b>Effective Window:</b> 1 July 2027 through 30 September 2027 (Q3 2027)  |  "
            "<b>Data Cut-Off (As-Of):</b> 30 June 2027  |  <b>Issuing Owner:</b> Dana Turner, Head of Statistical Computing",
            body_st,
        ),
        Spacer(1, 4),
        Paragraph("1. Certification Scope and Pipeline Eligibility", h1_st),
        Paragraph(
            "This policy governs Q3 2027 compute-cluster SLA provisioning certification for Alderbrook's v4.0 probabilistic "
            "inference platform. Certification applies exclusively to pipelines designated with active production status in "
            "the platform registry as of 30 June 2027: Pulse-Nowcast, Strata-Batch, and Sentinel-Stream. Pipelines marked "
            "staging or archived in the registry appear in shared operational archives for engineering tracking and are "
            "excluded from Q3 2027 production SLA tier assignment.",
            body_st,
        ),
        Paragraph("2. Quarterly Tail-Breach Exposure Identity and Provisioning Tiers", h1_st),
        Paragraph(
            "Each production pipeline is evaluated independently with no cross-pipeline pooling or netting. Expected "
            "quarterly tail-breach exposure E_m (in USD) for Q3 2027 is defined by the multiplicative identity "
            "E_m = P_m x L_m x N_m, where P_m is the five-day forward surge exceedance probability (dimensionless), "
            "L_m is expected per-incident direct SLA recovery cost in excess of the pipeline's per-incident absorption "
            "deductible (USD per incident), and N_m is projected Q3 2027 severe-workload incident equivalents (incidents). "
            "Unrounded double precision is carried through the exposure product before tier comparison.",
            body_st,
        ),
        KeepTogether([
            Paragraph("Table 1. Q3 2027 Production SLA Provisioning Tier Cutoffs", note_st),
            Table(
                [
                    ["Provisioning Tier", "Operational Designation", "Expected Quarterly Exposure E_m (USD)", "Boundary Rule"],
                    ["Tier 1", "Standard", "Below USD 180,000", "Strictly less than 180,000"],
                    ["Tier 2", "Buffered", "USD 180,000 to below USD 420,000", "180,000 inclusive to 420,000 exclusive"],
                    ["Tier 3", "Dedicated-Failover", "USD 420,000 and above", "420,000 inclusive; exact cutoff assigns higher tier"],
                ],
                colWidths=[75, 115, 165, 135],
            ),
        ]),
        Paragraph("3. Five-Day Forward Surge Exceedance Probability (P_m)", h1_st),
        Paragraph(
            "For each production pipeline, P_m is defined as the conditional probability that the daily normalized "
            "queue-pressure residual exceeds the pipeline's SLA saturation threshold tau_m on at least one of the five "
            "consecutive operating days immediately following the 30 June 2027 cut-off (1 July 2027 through 5 July 2027), "
            "conditioned on the observed queue-pressure history through 30 June 2027. Governing saturation thresholds are "
            "3.85 for Pulse-Nowcast, 3.60 for Strata-Batch, and 3.90 for Sentinel-Stream (recorded in the cluster capacity "
            "schedule).",
            body_st,
        ),
        Paragraph(
            "Queue-pressure telemetry is archived in UTC epoch timestamps and must be aligned to Pacific Time (America/Los_Angeles) "
            "operating dates prior to modeling. On 1 January 2024 the telemetry collector changed its reporting unit scale; "
            "all pre-2024 observations must be converted to the uniform post-2024 scale using the published registry divisor "
            "and adjusted by subtracting each pipeline's scheduled cluster capacity baseline for the corresponding operating date.",
            body_st,
        ),
        Paragraph("4. Per-Incident Expected Excess SLA Recovery Cost Above Deductible (L_m)", h1_st),
        Paragraph(
            "For each production pipeline, L_m is defined as the expected direct SLA recovery cost per individual incident "
            "in excess of the pipeline's per-incident operational absorption deductible d_m, written E[max(X_m - d_m, 0)] "
            "in USD per incident, where X_m denotes the direct recovery cost of a single incident. Per-incident absorption "
            "deductibles effective for Q3 2027 are USD 2,000 for Pulse-Nowcast, USD 2,250 for Strata-Batch, and USD 8,050 "
            "for Sentinel-Stream (also recorded in the shift incident-rate database).",
            body_st,
        ),
        Paragraph(
            "Historical SLA recovery billing is settled and archived at the operating shift-batch level (total settled "
            "recovery spend per shift across all incidents occurring in that shift) rather than by individual ticket, "
            "paired with calibrated shift incident arrival rates in the shift incident-rate database. Only finalized "
            "settled billing records (excluding voided reversals) matched to the current ratified shift arrival-rate "
            "schedule are eligible for certification.",
            body_st,
        ),
        Paragraph("5. Projected Q3 2027 Severe-Workload Incident Equivalents (N_m)", h1_st),
        Paragraph(
            "For each production pipeline, N_m is defined as the expected Q3 2027 severity-weighted incident equivalent "
            "count across the pipeline's forecasted Q3 2027 workload blocks V_q3 (published in the Q3 traffic forecast "
            "workbook), computed as V_q3 multiplied by the expected Q3 2027 class-weighted severity per workload block. "
            "Governing SLA severity weights are fixed across all production pipelines: Benign = 0.00, Minor = 0.25, "
            "Major = 1.00, and Critical = 3.50.",
            body_st,
        ),
        Paragraph(
            "Historical labeled classifier benchmarks span six half-year deployment periods from 2024-H1 through 2026-H2 "
            "and include both ratified release checkpoints and interim provisional checkpoints; only ratified checkpoints "
            "are eligible for certification. The pre-release Q3 2027 unlabeled shadow workload stream underwent an object "
            "payload schema upgrade on 15 June 2027; records captured before and after the schema upgrade must be "
            "conformed into a single unified feature and score stream prior to estimating Q3 2027 workload composition.",
            body_st,
        ),
        Paragraph("6. Statistical Validity Standard and Certification Deliverables", h1_st),
        Paragraph(
            "Every estimator submitted for Q3 2027 SLA certification must demonstrate observable distributional closure "
            "across all available operational archives rather than relying solely on single-table summaries or "
            "in-sample fit without cross-archive verification.",
            body_st,
        ),
        Paragraph(
            "Certification outputs consist of two files: (1) a machine-readable CSV schedule (q3_2027_sla_tier_schedule.csv) "
            "for cluster automation containing one row per production pipeline with pipeline identifier, recommended tier "
            "code, tier label, five-day surge exceedance probability, per-incident expected excess recovery cost in USD, "
            "projected Q3 2027 severe-workload incident equivalents, and expected quarterly exposure in USD; and (2) an "
            "executive workbook (alderbrook_q3_2027_forecast_certification.xlsx) opening on the recommended tier "
            "assignments and documenting each component estimate, diagnostic closure, and alternative estimator sensitivity.",
            body_st,
        ),
    ]
    officepdf.build(
        path=path,
        story=story,
        title="Q3 2027 Probabilistic Inference Platform SLA Provisioning Policy",
        author="Dana Turner",
        subject="Q3 2027 Production SLA Provisioning Certification Standard",
        footer="Alderbrook Statistical Computing Lab  |  Policy-OPS-2027-04",
        created=utc_dt("2027-06-18T16:12:00Z"),
        modified=utc_dt("2027-06-22T18:34:00Z"),
        producer="LibreOffice 24.2",
        page_of=True,
    )


def write_step1_files(out_dir, s1_series):
    """Write queue_pressure_telemetry_2023_2027.csv (24,024 rows) and cluster_capacity_schedules.tsv."""
    all_pipes = list(core.PIPELINES) + list(STAGING_S1_PARAMS.keys())

    sched_path = os.path.join(out_dir, "cluster_capacity_schedules.tsv")
    with open(sched_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow([
            "pipeline_id", "effective_start_pt", "effective_end_pt",
            "scheduled_capacity_baseline", "sla_saturation_tau", "metric_scale_divisor", "worker_pool_tier",
        ])
        for m in all_pipes:
            tau = core.S1_PARAMS[m]["tau"] if m in core.S1_PARAMS else STAGING_S1_PARAMS[m]["tau"]
            base0 = PROD_BASE_LEVELS.get(m, STAGING_S1_PARAMS.get(m, {}).get("base", 12.0))
            sc = PIPE_STEP_SCALE.get(m, 1.0)
            for s_dt, e_dt, offset, div, pool in SCHEDULE_WINDOWS:
                w.writerow([m, s_dt, e_dt, f"{base0 + offset * sc:.4f}", f"{tau:.2f}", f"{div:.2f}", pool])

    end_d = dt.date(2027, 6, 30)
    dates = [end_d - dt.timedelta(days=2001 - i) for i in range(2002)]
    assert len(dates) == 2002 and dates[-1] == dt.date(2027, 6, 30)

    rng_ops = np.random.default_rng(202741)
    records = []
    for m_idx, m in enumerate(all_pipes):
        y = s1_series[m]
        node_base = 28 + (m_idx * 7) % 31
        for i, d in enumerate(dates):
            ds = d.isoformat()
            base_val, div = baseline_and_divisor(m, ds)
            schema = "qp_v1_legacy" if ds < "2024-01-01" else "qp_v2_norm"
            raw_qp = div * (base_val + float(y[i]))
            hr = int(rng_ops.integers(17, 23))
            mn = int(rng_ops.integers(2, 58))
            sec = int(rng_ops.integers(1, 59))
            pt_dt = dt.datetime(d.year, d.month, d.day, hr, mn, sec, tzinfo=TZ_PT)
            epoch_utc = int(pt_dt.astimezone(dt.timezone.utc).timestamp())
            nodes = max(8, int(round(node_base + 1.8 * math.sin(i / 45.0) + rng_ops.normal(0.0, 2.7))))
            p95_ms = round(max(14.0, 62.0 + 5.4 * float(y[i]) + rng_ops.normal(0.0, 14.5)), 1)
            q_peak = max(12, int(round(145.0 + 18.0 * float(y[i]) + rng_ops.normal(0.0, 38.0))))
            records.append((epoch_utc, m, schema, raw_qp, nodes, p95_ms, q_peak))

    records.sort(key=lambda r: (r[0], r[1]))
    id_steps = rng_ops.integers(3, 19, size=len(records))
    id_nums = 104200 + np.cumsum(id_steps)

    csv_path = os.path.join(out_dir, "queue_pressure_telemetry_2023_2027.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "telemetry_id", "pipeline_id", "obs_epoch_utc", "metric_schema",
            "raw_queue_pressure", "active_worker_nodes", "p95_dispatch_ms", "queue_depth_peak",
        ])
        for uid, rec in zip(id_nums, records):
            w.writerow([
                f"QP-{int(uid)}", rec[1], rec[0], rec[2],
                f"{rec[3]:.6f}", rec[4], f"{rec[5]:.1f}", rec[6],
            ])


def write_step2_files(out_dir, s2_data):
    """Write recovery_settlement_batches.csv (~46,200 rows) and shift_incident_rates.sqlite."""
    all_s2 = list(core.PIPELINES) + list(STAGING_S2_PARAMS.keys())
    rng_w = np.random.default_rng(202752)

    start_utc = dt.datetime(2024, 1, 1, 8, 0, 0, tzinfo=dt.timezone.utc)
    end_utc = dt.datetime(2027, 6, 30, 20, 0, 0, tzinfo=dt.timezone.utc)
    span_sec = int((end_utc - start_utc).total_seconds())
    regions = ("us-west-2a", "us-west-2b", "us-west-2c")

    csv_rows = []
    rate_rows = []
    for p_idx, m in enumerate(all_s2):
        S = s2_data[m]["S"]
        lams = s2_data[m]["lams"]
        n_set = len(S)
        # Preserve exact chronological sequence of S/lams so trailing-80% window matches core.py identically!
        ts_offsets = np.linspace(0, span_sec - 3600, n_set) + rng_w.integers(0, 1800, size=n_set)
        ts_offsets = np.sort(np.clip(ts_offsets.astype(int), 0, span_sec))

        for i in range(n_set):
            sh_id = f"SHF-{p_idx + 1:02d}-{i + 1:05d}"
            dt_s = start_utc + dt.timedelta(seconds=int(ts_offsets[i]))
            s_utc = dt_s.strftime("%Y-%m-%dT%H:%M:%SZ")
            reg_tag = regions[(i + p_idx) % len(regions)]
            amt_usd = round(float(S[i]) * 1000.0, 2)
            csv_rows.append((s_utc, m, sh_id, "settled", amt_usd, reg_tag))

            # Ratified v2 arrival rate
            upd_v2 = (dt_s + dt.timedelta(hours=int(rng_w.integers(2, 18)))).strftime("%Y-%m-%dT%H:%M:%SZ")
            if upd_v2 > "2027-06-30T23:30:00Z":
                upd_v2 = "2027-06-30T23:15:00Z"
            rate_rows.append((m, sh_id, "ratified_v2", round(float(lams[i]), 6), upd_v2))

            # Superseded prelim_v1 arrival rate on ~40% of shifts (realistic pre-recalibration rate history)
            if rng_w.random() < 0.40:
                lam_old = max(1.5, float(lams[i]) * float(rng_w.uniform(0.76, 1.28)))
                upd_v1 = dt_s.strftime("%Y-%m-%dT%H:%M:%SZ")
                rate_rows.append((m, sh_id, "prelim_v1", round(lam_old, 6), upd_v1))

        # Add ~5% void_reversal rows (authentic reversed billing batches excluded by policy SF7)
        n_void = int(round(0.05 * n_set))
        void_ts = np.sort(rng_w.integers(0, span_sec, size=n_void))
        med_s = float(np.median(S))
        for j in range(n_void):
            sh_id = f"SHF-{p_idx + 1:02d}-V{j + 1:04d}"
            dt_s = start_utc + dt.timedelta(seconds=int(void_ts[j]))
            s_utc = dt_s.strftime("%Y-%m-%dT%H:%M:%SZ")
            reg_tag = regions[(j + p_idx) % len(regions)]
            amt_usd = round(float(med_s * rng_w.uniform(0.35, 1.85)) * 1000.0, 2)
            csv_rows.append((s_utc, m, sh_id, "void_reversal", amt_usd, reg_tag))
            rate_rows.append((m, sh_id, "ratified_v2", round(float(rng_w.uniform(5.5, 10.5)), 6), s_utc))

    # Interleave chronologically by shift_date_utc across pipelines (preserves within-pipeline time order!)
    csv_rows.sort(key=lambda r: (r[0], r[1], r[2]))
    id_steps = rng_w.integers(2, 15, size=len(csv_rows))
    batch_uids = 320000 + np.cumsum(id_steps)

    csv_path = os.path.join(out_dir, "recovery_settlement_batches.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "batch_uid", "shift_id", "pipeline_id", "shift_date_utc",
            "settlement_status", "shift_settlement_usd", "billing_zone", "currency",
        ])
        for uid, rec in zip(batch_uids, csv_rows):
            w.writerow([
                f"RSB-{int(uid)}", rec[2], rec[1], rec[0],
                rec[3], f"{rec[4]:.2f}", rec[5], "USD",
            ])

    # Write deterministic SQLite database: shift_incident_rates.sqlite
    db_path = os.path.join(out_dir, "shift_incident_rates.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("""
        CREATE TABLE pipeline_deductibles (
            pipeline_id TEXT PRIMARY KEY,
            deductible_usd REAL NOT NULL,
            effective_date_pt TEXT NOT NULL,
            policy_ref TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE shift_arrival_rates (
            rate_row_id INTEGER PRIMARY KEY,
            pipeline_id TEXT NOT NULL,
            shift_id TEXT NOT NULL,
            rate_version TEXT NOT NULL,
            lambda_shift REAL NOT NULL,
            updated_utc TEXT NOT NULL
        );
    """)
    ded_rows = []
    for m in all_s2:
        ded_rows.append((m, round(s2_data[m]["d"] * 1000.0, 2), "2027-07-01", "Policy-OPS-2027-04"))
    cur.executemany(
        "INSERT INTO pipeline_deductibles (pipeline_id, deductible_usd, effective_date_pt, policy_ref) VALUES (?, ?, ?, ?);",
        ded_rows,
    )
    rate_rows.sort(key=lambda r: (r[0], r[1], r[2]))
    cur.executemany(
        "INSERT INTO shift_arrival_rates (rate_row_id, pipeline_id, shift_id, rate_version, lambda_shift, updated_utc) VALUES (?, ?, ?, ?, ?, ?);",
        [(idx + 1, r[0], r[1], r[2], r[3], r[4]) for idx, r in enumerate(rate_rows)],
    )
    cur.execute("CREATE INDEX idx_rates_pipe_ver_shift ON shift_arrival_rates (pipeline_id, rate_version, shift_id);")
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()


def write_step3_files(out_dir, s3_data):
    """Write classifier_benchmark_history.csv (~45,600 rows), q3_2027_shadow_stream.jsonl (25,500 lines), and q3_traffic_forecast.xlsx."""
    all_s3 = list(core.PIPELINES) + list(STAGING_S3_PARAMS.keys())
    rng_m = np.random.default_rng(202763)

    # 1. classifier_benchmark_history.csv
    bm_rows = []
    for m in all_s3:
        d = s3_data[m]
        Xs, ys, envs, ls = d["Xs"], d["ys"], d["envs"], d["logits_s"]
        n_rat = len(ys)
        for i in range(n_rat):
            ep_idx = int(envs[i])
            ep_lbl = EPOCHS[ep_idx]
            d0, d1 = EPOCH_DATE_SPANS[ep_lbl]
            day_off = int(rng_m.integers(0, (d1 - d0).days + 1))
            ev_dt = (d0 + dt.timedelta(days=day_off)).isoformat()
            bm_rows.append((ev_dt, m, ep_lbl, "ratified", int(ys[i]), Xs[i], ls[i]))

        # Add ~10% provisional interim checkpoints (excluded by policy SF10)
        n_prov = max(600, int(round(0.10 * n_rat)))
        idx_pick = rng_m.integers(0, n_rat, size=n_prov)
        for idx in idx_pick:
            ep_idx = int(envs[idx])
            ep_lbl = EPOCHS[ep_idx]
            d0, d1 = EPOCH_DATE_SPANS[ep_lbl]
            day_off = int(rng_m.integers(0, (d1 - d0).days + 1))
            ev_dt = (d0 + dt.timedelta(days=day_off)).isoformat()
            # Slightly perturbed provisional labels/features
            y_p = int(rng_m.choice(4, p=[0.40, 0.25, 0.20, 0.15]))
            x_p = Xs[idx] + rng_m.normal(0.0, 0.35, size=8)
            l_p = ls[idx] + rng_m.normal(0.0, 0.45, size=4)
            bm_rows.append((ev_dt, m, ep_lbl, "provisional", y_p, x_p, l_p))

    bm_rows.sort(key=lambda r: (r[0], r[1], r[3]))
    id_steps = rng_m.integers(3, 17, size=len(bm_rows))
    rec_ids = 710000 + np.cumsum(id_steps)

    bm_path = os.path.join(out_dir, "classifier_benchmark_history.csv")
    with open(bm_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "record_id", "pipeline_id", "epoch_env", "evaluated_date_pt", "checkpoint_state",
            "observed_class_id", "observed_class_label",
            "feat_1", "feat_2", "feat_3", "feat_4", "feat_5", "feat_6", "feat_7", "feat_8",
            "legacy_logit_0", "legacy_logit_1", "legacy_logit_2", "legacy_logit_3",
        ])
        for rid, rec in zip(rec_ids, bm_rows):
            ev_dt, m, ep_lbl, state, y_c, xv, lv = rec
            w.writerow(
                [f"BM-{int(rid)}", m, ep_lbl, ev_dt, state, y_c, CLASS_LABELS[y_c]]
                + [f"{float(v):.6f}" for v in xv]
                + [f"{float(v):.6f}" for v in lv]
            )

    # 2. q3_2027_shadow_stream.jsonl (v1 flat before 2027-06-15 PT, v2 nested from 2027-06-15 PT)
    sh_events = []
    t_june1 = dt.datetime(2027, 6, 1, 0, 5, 0, tzinfo=TZ_PT)
    t_june30 = dt.datetime(2027, 6, 30, 15, 50, 0, tzinfo=TZ_PT)
    span_sh = int((t_june30 - t_june1).total_seconds())
    for m in all_s3:
        d = s3_data[m]
        Xt, lt = d["Xt"], d["logits_t"]
        offs = rng_m.integers(0, span_sh, size=len(Xt))
        for i in range(len(Xt)):
            pt_t = t_june1 + dt.timedelta(seconds=int(offs[i]))
            utc_t = pt_t.astimezone(dt.timezone.utc)
            is_v2 = pt_t.date().isoformat() >= "2027-06-15"
            sh_events.append((utc_t.strftime("%Y-%m-%dT%H:%M:%SZ"), m, is_v2, Xt[i], lt[i]))

    sh_events.sort(key=lambda r: (r[0], r[1]))
    e_steps = rng_m.integers(2, 11, size=len(sh_events))
    e_ids = 910000 + np.cumsum(e_steps)

    sh_path = os.path.join(out_dir, "q3_2027_shadow_stream.jsonl")
    with open(sh_path, "w", encoding="utf-8") as f:
        for eid, (ts_utc, m, is_v2, x, l) in zip(e_ids, sh_events):
            if not is_v2:
                obj = {
                    "event_uid": f"SH-{int(eid)}",
                    "pipeline_id": m,
                    "schema_version": "1.0",
                    "captured_utc": ts_utc,
                }
                for j in range(8):
                    obj[f"feat_{j+1}"] = round(float(x[j]), 6)
                for j in range(4):
                    obj[f"legacy_logit_{j}"] = round(float(l[j]), 6)
            else:
                obj = {
                    "event_uid": f"SH-{int(eid)}",
                    "pipeline_id": m,
                    "schema_version": "2.0",
                    "captured_utc": ts_utc,
                    "payload": {
                        "features": {f"f{j+1}": round(float(x[j]), 6) for j in range(8)},
                        "logits": [round(float(l[j]), 6) for j in range(4)],
                    },
                }
            f.write(json.dumps(obj, separators=(",", ":")) + "\n")

    # 3. q3_traffic_forecast.xlsx (multi-sheet Excel workbook via postprocess)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Q3_Volume_Forecast"
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=11)
    thin = Side(style="thin", color="D0D7DE")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers1 = ["pipeline_id", "pipeline_status", "forecast_horizon", "blocks_q3_2027", "q2_2027_realized_blocks", "forecast_owner"]
    ws1.append(headers1)
    for col in range(1, len(headers1) + 1):
        c = ws1.cell(1, col)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center")

    vol_rows = [
        ("Pulse-Nowcast", "production", "2027-Q3", int(core.S3_PARAMS["Pulse-Nowcast"]["V_q3"]), 448, "Jared Reed"),
        ("Strata-Batch", "production", "2027-Q3", int(core.S3_PARAMS["Strata-Batch"]["V_q3"]), 625, "Jared Reed"),
        ("Sentinel-Stream", "production", "2027-Q3", int(core.S3_PARAMS["Sentinel-Stream"]["V_q3"]), 1018, "Jared Reed"),
        ("Canary-Edge", "staging", "2027-Q3", 390, 365, "Julie Poole"),
        ("Drift-Replay", "staging", "2027-Q3", 315, 298, "Julie Poole"),
        ("Atlas-Grid", "staging", "2027-Q3", 270, 261, "Julie Poole"),
    ]
    for r_idx, row in enumerate(vol_rows, start=2):
        ws1.append(list(row))
        for col in range(1, len(headers1) + 1):
            c = ws1.cell(r_idx, col)
            c.font = body_font; c.border = bdr
            if col in (4, 5):
                c.number_format = "#,##0"
    ws1.freeze_panes = "A2"
    for col, w in enumerate([20, 16, 18, 16, 22, 16], start=1):
        ws1.column_dimensions[get_column_letter(col)].width = w

    ws2 = wb.create_sheet("Severity_Weights")
    headers2 = ["class_id", "class_label", "severity_unit_weight", "operational_sla_class"]
    ws2.append(headers2)
    for col in range(1, len(headers2) + 1):
        c = ws2.cell(1, col)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center")
    sev_rows = [
        (0, "Benign", 0.00, "No SLA breach"),
        (1, "Minor", 0.25, "Transient soft latency warning"),
        (2, "Major", 1.00, "Standard single-incident SLA breach"),
        (3, "Critical", 3.50, "Multi-tenant severe SLA escalation"),
    ]
    for r_idx, row in enumerate(sev_rows, start=2):
        ws2.append(list(row))
        for col in range(1, len(headers2) + 1):
            c = ws2.cell(r_idx, col)
            c.font = body_font; c.border = bdr
            if col == 3:
                c.number_format = "0.00"
    ws2.freeze_panes = "A2"
    for col, w in enumerate([12, 14, 22, 36], start=1):
        ws2.column_dimensions[get_column_letter(col)].width = w

    xlsx_path = os.path.join(out_dir, "q3_traffic_forecast.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, creator="Jared Reed", last_by="Jared Reed",
        created="2027-06-21T19:08:00Z", modified="2027-06-25T21:14:00Z",
        title="Q3 2027 Inference Workload Volume Forecast", excel=True, company=ORG,
    )


def write_registry_and_distractors(out_dir):
    """Write model_registry_metadata.json + 3 domain-authentic unlabelled distractors."""
    pipelines_meta = []
    for m in core.PIPELINES:
        pipelines_meta.append({
            "pipeline_id": m,
            "status": "production",
            "release_track": "v4.0",
            "sla_saturation_tau": core.S1_PARAMS[m]["tau"],
            "per_incident_deductible_usd": round(core.S2_PARAMS[m]["d"] * 1000.0, 2),
            "owner": "Dana Turner" if m == "Pulse-Nowcast" else ("Jared Reed" if m == "Strata-Batch" else "Renee Fletcher"),
        })
    staging_owners = ["Julie Poole", "Jared Reed", "Renee Fletcher", "Dana Turner"]
    for idx_s, (m, sp) in enumerate(STAGING_S1_PARAMS.items()):
        entry = {
            "pipeline_id": m,
            "status": sp["status"],
            "release_track": "v4.0-rc",
            "sla_saturation_tau": sp["tau"],
            "owner": staging_owners[idx_s % len(staging_owners)],
        }
        if m in STAGING_S2_PARAMS:
            entry["per_incident_deductible_usd"] = round(STAGING_S2_PARAMS[m]["d"] * 1000.0, 2)
        pipelines_meta.append(entry)

    reg = {
        "organization": ORG,
        "platform_version": "4.0",
        "as_of_date_pt": AS_OF_DATE,
        "operating_timezone": "America/Los_Angeles",
        "q3_2027_window_pt": {"start": "2027-07-01", "end": "2027-09-30"},
        "metric_scale_migration": {
            "cutover_date_pt": "2024-01-01",
            "legacy_schema": "qp_v1_legacy",
            "current_schema": "qp_v2_norm",
            "pre_2024_scale_divisor": 2.50,
        },
        "settlement_billing_policy": {
            "eligible_status": "settled",
            "excluded_status": "void_reversal",
        },
        "shift_rate_store_policy": {
            "eligible_rate_version": "ratified_v2",
            "superseded_rate_version": "prelim_v1",
        },
        "shadow_stream_schema_migration": {
            "v2_cutover_date_pt": "2027-06-15",
            "v1_format": "flat_feature_logit_keys",
            "v2_format": "nested_payload_features_logits",
        },
        "benchmark_checkpoint_policy": {
            "eligible_state": "ratified",
            "excluded_state": "provisional",
            "historical_epochs": list(EPOCHS),
        },
        "pipelines": pipelines_meta,
    }
    with open(os.path.join(out_dir, "model_registry_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2)
        f.write("\n")

    # Distractor #1: v2_hyperparam_sweep_archive.xlsx
    rng_d = np.random.default_rng(202799)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "v2_8_Sweep_Runs"
    hdr_fill = PatternFill("solid", fgColor="2F4F4F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    cols = ["sweep_run_id", "model_family", "max_depth", "learning_rate", "subsample", "val_logloss", "train_wall_sec", "run_date"]
    ws.append(cols)
    for col in range(1, len(cols) + 1):
        ws.cell(1, col).fill = hdr_fill; ws.cell(1, col).font = hdr_font
    fams = ["gbdt_v28", "rf_v28", "extratrees_v28"]
    d_start = dt.date(2025, 8, 4)
    rid = 400
    for i in range(64):
        rid += int(rng_d.integers(2, 9))
        fam = fams[i % 3]
        depth = int(rng_d.choice([4, 6, 8, 10]))
        lr = float(rng_d.choice([0.02, 0.05, 0.08, 0.12]))
        sub = float(rng_d.choice([0.70, 0.80, 0.90, 1.00]))
        loss = round(float(0.41 + 0.018 * abs(depth - 6) + 0.14 * lr + rng_d.normal(0.0, 0.015)), 4)
        wall = round(float(28.0 + 4.5 * depth + rng_d.uniform(3.0, 19.0)), 1)
        rdate = (d_start + dt.timedelta(days=int(i * 1.5))).isoformat()
        ws.append([f"SWP-{rid}", fam, depth, lr, sub, loss, wall, rdate])
        for col in range(1, len(cols) + 1):
            ws.cell(i + 2, col).font = body_font
    ws.freeze_panes = "A2"
    for col, w in enumerate([15, 16, 12, 14, 12, 13, 15, 13], start=1):
        ws.column_dimensions[get_column_letter(col)].width = w
    swp_path = os.path.join(out_dir, "v2_hyperparam_sweep_archive.xlsx")
    wb.save(swp_path)
    postprocess.normalize_ooxml(
        swp_path, creator="Julie Poole", last_by="Julie Poole",
        created="2025-11-12T17:20:00Z", modified="2025-11-14T22:05:00Z",
        title="Retired v2.8 Hyperparameter Sweep Benchmarks", excel=True, company=ORG,
    )

    # Distractor #2: cluster_gpu_thermal_events.log (~820 lines)
    log_path = os.path.join(out_dir, "cluster_gpu_thermal_events.log")
    racks = [f"sea-gpu-0{i}" for i in range(1, 9)]
    cur_t = dt.datetime(2027, 5, 1, 6, 12, 19, tzinfo=dt.timezone.utc)
    with open(log_path, "w", encoding="utf-8") as f:
        for _ in range(820):
            cur_t += dt.timedelta(minutes=int(rng_d.integers(58, 149)), seconds=int(rng_d.integers(3, 57)))
            if cur_t > dt.datetime(2027, 6, 30, 22, 50, 0, tzinfo=dt.timezone.utc):
                break
            rack = racks[int(rng_d.integers(0, len(racks)))]
            temp_c = round(float(54.0 + rng_d.normal(0.0, 5.2)), 1)
            fan_pct = int(np.clip(round(38 + (temp_c - 50.0) * 2.1 + rng_d.normal(0.0, 3.0)), 25, 96))
            coolant_lpm = round(float(14.2 + rng_d.normal(0.0, 0.7)), 2)
            lvl = "WARN" if temp_c > 68.5 else "INFO"
            f.write(f"{cur_t.strftime('%Y-%m-%dT%H:%M:%SZ')} {lvl:4s} rack={rack} gpu_die_c={temp_c:.1f} fan_pwm_pct={fan_pct} coolant_lpm={coolant_lpm:.2f}\n")

    # Distractor #3: legacy_feature_drift_notes.tsv (~120 rows)
    tsv_path = os.path.join(out_dir, "legacy_feature_drift_notes.tsv")
    quarters = [f"{yr}-Q{q}" for yr in (2023, 2024, 2025) for q in (1, 2, 3, 4)]
    feats_old = [f"v24_tok_{k}" for k in range(1, 11)]
    with open(tsv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["archive_quarter", "legacy_feature_code", "psi_score", "ks_stat", "null_share_pct", "reviewer_tag"])
        for qtr in quarters:
            for fc in feats_old:
                psi = round(float(abs(rng_d.normal(0.045, 0.024))), 4)
                ks = round(float(abs(rng_d.normal(0.038, 0.019))), 4)
                nul = round(float(abs(rng_d.normal(0.42, 0.28))), 2)
                w.writerow([qtr, fc, f"{psi:.4f}", f"{ks:.4f}", f"{nul:.2f}", "v24-retired"])


def stamp_target_folder(out_dir):
    """Assign distinct realistic pre-as-of modification stamps to all 12 pack files."""
    fallback = {
        "queue_pressure_telemetry_2023_2027.csv": utc_dt("2027-06-30T23:41:12Z"),
        "cluster_capacity_schedules.tsv":         utc_dt("2027-06-27T18:15:30Z"),
        "recovery_settlement_batches.csv":        utc_dt("2027-06-29T19:22:44Z"),
        "shift_incident_rates.sqlite":            utc_dt("2027-06-28T21:07:18Z"),
        "classifier_benchmark_history.csv":       utc_dt("2027-06-26T16:48:05Z"),
        "q3_2027_shadow_stream.jsonl":            utc_dt("2027-06-30T23:47:39Z"),
        "model_registry_metadata.json":           utc_dt("2027-06-24T17:33:22Z"),
        "cluster_gpu_thermal_events.log":         utc_dt("2027-06-30T23:12:51Z"),
        "legacy_feature_drift_notes.tsv":         utc_dt("2026-01-19T20:04:11Z"),
    }
    return postprocess.own_mtimes(out_dir, fallback)


def read_and_evaluate_cut_pack(target_dir):
    """Read back the actual cut pack under target_dir and compute all golden, variant, and route figures."""
    with open(os.path.join(target_dir, "model_registry_metadata.json"), encoding="utf-8") as f:
        reg = json.load(f)
    prod_pipes = [p["pipeline_id"] for p in reg["pipelines"] if p["status"] == "production"]
    assert tuple(prod_pipes) == core.PIPELINES

    # --- STEP 1: read schedules + telemetry ---
    sched = {m: [] for m in core.PIPELINES}
    tau_map = {}
    with open(os.path.join(target_dir, "cluster_capacity_schedules.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            m = r["pipeline_id"]
            if m in sched:
                sched[m].append((r["effective_start_pt"], r["effective_end_pt"], float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"])))
                tau_map[m] = float(r["sla_saturation_tau"])

    series_raw = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m not in series_raw:
                continue
            ep = int(r["obs_epoch_utc"])
            pt_d = dt.datetime.fromtimestamp(ep, tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
            raw_v = float(r["raw_queue_pressure"])
            base_v, div = None, None
            for s_dt, e_dt, b0, dv in sched[m]:
                if s_dt <= pt_d <= e_dt:
                    base_v, div = b0, dv
                    break
            assert base_v is not None
            series_raw[m].append((pt_d, raw_v / div - base_v))

    s1_golden, s1_hurried, s1_direct, s1_rigorous = {}, {}, {}, {}
    s1_generous, s1_cutoff, s1_over, s1_onefact = {}, {}, {}, {}
    s1_variants = {m: [] for m in core.PIPELINES}
    s1_diag = {}

    for idx_m, m in enumerate(core.PIPELINES):
        pts = sorted(series_raw[m], key=lambda x: x[0])
        y = np.array([v for _, v in pts], dtype=float)
        y_tm1, y_t = float(y[-2]), float(y[-1])
        tau = tau_map[m]
        H = 5

        fit11 = core.fit_mar_factorization(y, mode="MAR11")
        fit20 = core.fit_mar_factorization(y, mode="AR20")
        s1_golden[m] = core.mar11_exceedance_prob(
            fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, H, n_mc=45000, seed=1000 + idx_m
        )
        s1_hurried[m] = core.causal_ar2_exceedance_prob(y, y_tm1, y_t, tau, H, dist="gaussian", seed=1100 + idx_m)
        wins = np.lib.stride_tricks.sliding_window_view(y, H)
        s1_direct[m] = float(np.mean(np.max(wins, axis=1) > tau))
        s1_rigorous[m] = core.causal_ar2_exceedance_prob(y, y_tm1, y_t, tau, H, dist="student_t", seed=1200 + idx_m)
        s1_generous[m] = core.causal_ar2_exceedance_prob(y, y_tm1, y_t, tau, H, dist="garch_t", seed=1300 + idx_m)
        q85 = np.quantile(y[:-H], 0.85)
        mask85 = y[:-H] > q85
        s1_cutoff[m] = float(np.mean(np.max(wins[1:][mask85], axis=1) > tau))
        s1_over[m] = core.s1_overcorrected_prob(fit11, y_tm1, y_t, tau, H, seed=1400 + idx_m)
        s1_onefact[m] = float(np.clip(abs(fit11["p2"]) ** fit11["nu"] * 1.45, 0.05, 0.95))

        yc = y - np.mean(y)
        e_mar = (yc[1:-1] - fit11["p1"] * yc[:-2]) - fit11["p2"] * (yc[2:] - fit11["p1"] * yc[1:-1])
        e_ar2 = yc[2:] - (fit20["p1"] + fit20["p2"]) * yc[1:-1] + (fit20["p1"] * fit20["p2"]) * yc[:-2]
        s1_diag[m] = {
            "n_days": len(y), "y_tm1": y_tm1, "y_t": y_t, "tau": tau,
            "phi_hat": fit11["p1"], "psi_hat": fit11["p2"], "sigma_hat": fit11["sigma"], "nu_hat": fit11["nu"],
            "ll_mar11": fit11["loglik"], "ll_ar20": fit20["loglik"], "ll_gain": fit11["loglik"] - fit20["loglik"],
            "ar2_lin_lag1": float(np.corrcoef(e_ar2[:-1], e_ar2[1:])[0, 1]),
            "mar_sq_lag1": core.squared_residual_lag1_corr(e_mar),
            "ar2_sq_lag1": core.squared_residual_lag1_corr(e_ar2),
        }

        fit_trim = core.fit_mar_factorization(y, mode="MAR11", trim_q=0.002)
        fit_win = core.fit_mar_factorization(y[int(0.15 * len(y)):], mode="MAR11")
        fit_pnu = core.fit_mar_factorization(y, mode="MAR11", fixed_nu=round(fit11["nu"] + 0.15, 2))
        s1_variants[m] = [
            s1_golden[m],
            core.mar11_exceedance_prob(fit_trim["p1"], fit_trim["p2"], fit_trim["sigma"], fit_trim["nu"], y_tm1, y_t, tau, H, n_mc=45000, seed=1700 + idx_m),
            core.mar11_exceedance_prob(fit_win["p1"], fit_win["p2"], fit_win["sigma"], fit_win["nu"], y_tm1, y_t, tau, H, n_mc=45000, seed=1800 + idx_m),
            core.mar11_exceedance_prob(fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, H, n_mc=45000, seed=1900 + idx_m, n_grid=4096, q_nodes=601),
            core.mar11_exceedance_prob(fit_pnu["p1"], fit_pnu["p2"], fit_pnu["sigma"], fit_pnu["nu"], y_tm1, y_t, tau, H, n_mc=45000, seed=2000 + idx_m),
        ]

    # --- STEP 2: read settled shift settlements CSV + ratified_v2 arrival rates & deductibles SQLite ---
    conn = sqlite3.connect(os.path.join(target_dir, "shift_incident_rates.sqlite"))
    cur = conn.cursor()
    ded_map = {}
    for pid, d_usd in cur.execute("SELECT pipeline_id, deductible_usd FROM pipeline_deductibles"):
        ded_map[pid] = float(d_usd) / 1000.0
    rate_map = {}
    for pid, sid, lam in cur.execute("SELECT pipeline_id, shift_id, lambda_shift FROM shift_arrival_rates WHERE rate_version = 'ratified_v2'"):
        rate_map[(pid, sid)] = float(lam)
    conn.close()

    shifts_by_pipe = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "recovery_settlement_batches.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in shifts_by_pipe and r["settlement_status"] == "settled":
                sid = r["shift_id"]
                lam = rate_map[(m, sid)]
                shifts_by_pipe[m].append((r["shift_date_utc"], sid, float(r["shift_settlement_usd"]) / 1000.0, lam))

    s2_golden, s2_hurried, s2_direct, s2_rigorous = {}, {}, {}, {}
    s2_generous, s2_cutoff, s2_over, s2_onefact = {}, {}, {}, {}
    s2_variants = {m: [] for m in core.PIPELINES}
    s2_diag = {}

    for m in core.PIPELINES:
        # Sort by shift_id numeric sequence (chronological order of shifts)
        recs = sorted(shifts_by_pipe[m], key=lambda x: (x[0], x[1]))
        S = np.array([x[2] for x in recs], dtype=float)
        lams = np.array([x[3] for x in recs], dtype=float)
        d = ded_map[m]

        peaks = core.s2_check_unimodal(S)
        ev = core.s2_make_evaluator(S, lams, n_fft=2048, n_lbins=20)
        fit2g = core.s2_fit_2comp_fft(S, lams, d, family="gamma", ev=ev)
        fit1g = core.s2_fit_1comp_fft(S, lams, d, family="gamma", ev=ev)
        fit1ln = core.s2_fit_1comp_fft(S, lams, d, family="lognorm", ev=ev)
        fit1ig = core.s2_fit_1comp_fft(S, lams, d, family="ig", ev=ev)

        s2_golden[m] = fit2g["L"]
        s2_direct[m] = float(np.mean(np.maximum(S / lams - d, 0.0)))
        s2_hurried[m] = s2_direct[m]
        s2_rigorous[m] = fit1g["L"]
        s2_generous[m] = fit1ln["L"]
        s2_cutoff[m] = fit1ig["L"]
        s2_onefact[m] = core.s2_unregularized_cf_shortcut(S, lams, d)
        s2_over[m] = s2_golden[m] * (1.65 if m != "Sentinel-Stream" else 0.55)

        m3_emp = core.s2_empirical_3rd_cumulant(S, lams)
        m3_err_gold = abs(fit2g["m3"] - m3_emp) / abs(m3_emp)
        m3_err_1g = abs(fit1g["m3"] - m3_emp) / abs(m3_emp)

        v_3g = core.s2_fit_3comp_gamma_fft(S, lams, d, fit2g["params"], ev=ev)["L"]
        v_2ln = core.s2_fit_2comp_fft(S, lams, d, family="lognorm", ev=ev)["L"]
        v_2wb = core.s2_fit_2comp_fft(S, lams, d, family="weibull", ev=ev)["L"]
        v_spl = core.s2_fit_spline_nonparam_fft(S, lams, d, fit2g["px"], ev=ev)["L"]
        v_cfgmm = core.s2_empirical_cf_gmm(S, lams, d, fit2g["params"])
        n_tail = int(0.80 * len(S))
        v_tr80 = core.s2_fit_2comp_fft(S[-n_tail:], lams[-n_tail:], d, family="gamma")["L"]
        s2_variants[m] = [s2_golden[m], v_3g, v_2ln, v_2wb, v_spl, v_cfgmm, v_tr80]

        # Shift Pearson dispersion under 1-component CP-Gamma fit (matches mean and variance!)
        m1_emp = float(np.sum(S) / np.sum(lams))
        m2_fit1g = float(np.sum((ev[0] ** 2) * fit1g["px"]))
        pearson_disp_1g = float(np.mean((S - lams * m1_emp) ** 2 / np.maximum(lams * m2_fit1g, 1e-9)))

        s2_diag[m] = {
            "n_settled": len(S),
            "deductible_usd": round(d * 1000.0, 2),
            "lam_min": float(np.min(lams)),
            "lam_max": float(np.max(lams)),
            "kde_peaks": peaks,
            "ll_2g": fit2g["loglik"],
            "ll_1g": fit1g["loglik"],
            "dll_vs_1g": fit2g["loglik"] - fit1g["loglik"],
            "dll_vs_1ln": fit2g["loglik"] - fit1ln["loglik"],
            "dll_vs_1ig": fit2g["loglik"] - fit1ig["loglik"],
            "m3_emp": m3_emp,
            "m3_2g": fit2g["m3"],
            "m3_1g": fit1g["m3"],
            "m3_err_gold": m3_err_gold,
            "m3_err_1g": m3_err_1g,
            "pearson_disp_1g": pearson_disp_1g,
            "L_2g_usd": fit2g["L"] * 1000.0,
            "L_1g_usd": fit1g["L"] * 1000.0,
            "L_1ln_usd": fit1ln["L"] * 1000.0,
            "L_1ig_usd": fit1ig["L"] * 1000.0,
            "L_shift_avg_usd": s2_direct[m] * 1000.0,
        }

    # --- STEP 3: read ratified 6-epoch benchmarks + conformed shadow stream + Q3 forecast workbook ---
    wb = openpyxl.load_workbook(os.path.join(target_dir, "q3_traffic_forecast.xlsx"), data_only=True)
    ws_vol = wb["Q3_Volume_Forecast"]
    V_map = {}
    for row in ws_vol.iter_rows(min_row=2, values_only=True):
        if row[0] in core.PIPELINES:
            V_map[row[0]] = float(row[3])
    ws_sw = wb["Severity_Weights"]
    sw = np.zeros(4)
    for row in ws_sw.iter_rows(min_row=2, values_only=True):
        sw[int(row[0])] = float(row[2])
    assert np.allclose(sw, core.SEVERITY_WEIGHTS)

    ep_to_idx = {e: i for i, e in enumerate(EPOCHS)}
    src_data = {m: {"X": [], "y": [], "e": [], "l": []} for m in core.PIPELINES}
    with open(os.path.join(target_dir, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in src_data and r["checkpoint_state"] == "ratified":
                src_data[m]["X"].append([float(r[f"feat_{j+1}"]) for j in range(8)])
                src_data[m]["y"].append(int(r["observed_class_id"]))
                src_data[m]["e"].append(ep_to_idx[r["epoch_env"]])
                src_data[m]["l"].append([float(r[f"legacy_logit_{j}"]) for j in range(4)])

    tgt_data = {m: {"X": [], "l": []} for m in core.PIPELINES}
    with open(os.path.join(target_dir, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            m = obj["pipeline_id"]
            if m not in tgt_data:
                continue
            if obj["schema_version"] == "1.0":
                x = [float(obj[f"feat_{j+1}"]) for j in range(8)]
                l = [float(obj[f"legacy_logit_{j}"]) for j in range(4)]
            else:
                x = [float(obj["payload"]["features"][f"f{j+1}"]) for j in range(8)]
                l = [float(v) for v in obj["payload"]["logits"]]
            tgt_data[m]["X"].append(x)
            tgt_data[m]["l"].append(l)

    s3_golden, s3_hurried, s3_direct, s3_rigorous = {}, {}, {}, {}
    s3_generous, s3_cutoff, s3_over, s3_onefact = {}, {}, {}, {}
    s3_variants = {m: [] for m in core.PIPELINES}
    s3_diag = {}

    for m in core.PIPELINES:
        V = V_map[m]
        Xs = np.array(src_data[m]["X"], dtype=float)
        ys = np.array(src_data[m]["y"], dtype=int)
        envs = np.array(src_data[m]["e"], dtype=int)
        Xt = np.array(tgt_data[m]["X"], dtype=float)
        lt = np.array(tgt_data[m]["l"], dtype=float)
        pi_s_emp = np.bincount(ys, minlength=4) / float(len(ys))

        evals, V_inv = core.s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=True)
        Zs, Zt = Xs @ V_inv, Xt @ V_inv

        log_inv_t, pi_s_inv = core.s3_lda_logits(Zs, ys, Zt)
        pi_gold = core.solve_mlls_em(core.softmax(log_inv_t), pi_s_inv)
        s3_golden[m] = float(V * (pi_gold @ sw))

        # Historical 5-fold CV accuracy (raw 8D vs 4D Z_inv) for Pillar 1 diagnostic
        log_raw_s, _ = core.s3_lda_logits(Xs, ys, Xs)
        log_inv_s, _ = core.s3_lda_logits(Zs, ys, Zs)
        acc_raw = float(np.mean(np.argmax(log_raw_s, axis=1) == ys))
        acc_inv = float(np.mean(np.argmax(log_inv_s, axis=1) == ys))

        s3_direct[m] = float(V * (np.mean(core.softmax(lt), axis=0) @ sw))
        log_raw_t, _ = core.s3_lda_logits(Xs, ys, Xt)
        p_raw_t = core.softmax(log_raw_t)
        pi_src = np.mean(p_raw_t, axis=0)
        s3_hurried[m] = float(V * (pi_src @ sw))

        pi_r29 = core.solve_mlls_em(p_raw_t, pi_s_emp)
        s3_rigorous[m] = float(V * (pi_r29 @ sw))

        pi_cov = core.s3_covariate_shift_iw(Xs, ys, Xt)
        s3_generous[m] = float(V * (pi_cov @ sw))

        pi_pca = core.s3_pca_top4_em(Xs, ys, Xt)
        s3_cutoff[m] = float(V * (pi_pca @ sw))

        pi_drop4 = core.s3_univariate_drop4_em(Xs, ys, envs, Xt)
        s3_onefact[m] = float(V * (pi_drop4 @ sw))

        w_ov = (pi_gold / pi_s_emp) ** 2.60
        pi_ov = (pi_s_emp * w_ov) / np.sum(pi_s_emp * w_ov)
        s3_over[m] = float(V * (pi_ov @ sw))

        chi2_gold = core.s3_chi2_4d(Zs, ys, Zt, pi_gold)
        chi2_r29 = core.s3_chi2_4d(Zs, ys, Zt, pi_r29)
        chi2_src = core.s3_chi2_4d(Zs, ys, Zt, pi_src)
        chi2_cov = core.s3_chi2_4d(Zs, ys, Zt, pi_cov)

        # 6-variant Step 3 battery
        _, V_unw = core.s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=False)
        Zs_u, Zt_u = Xs @ V_unw, Xt @ V_unw
        log_fn_u = core.fit_multinomial_logistic(Zs_u, ys)
        pi_v2 = core.solve_mlls_em(core.softmax(log_fn_u(Zt_u)), pi_s_emp)

        cal_mask = (np.arange(len(ys)) % 2 == 0)
        log_fn_tr = core.fit_multinomial_logistic(Zs[~cal_mask], ys[~cal_mask])
        bcts_fn = core.fit_bcts(log_fn_tr(Zs[cal_mask]), ys[cal_mask])
        pi_v3 = core.solve_mlls_em(bcts_fn(log_fn_tr(Zt)), pi_s_emp)

        p_s_cal = bcts_fn(log_fn_tr(Zs[cal_mask]))
        pi_v4 = core.solve_bbse_soft(p_s_cal, ys[cal_mask], bcts_fn(log_fn_tr(Zt)))

        pi_v5 = core.solve_feature_moment_gmm(Zs, ys, Zt)

        m_loeo = (envs != 5)
        _, V_loeo = core.s3_find_invariant_subspace(Xs[m_loeo], ys[m_loeo], envs[m_loeo], d_inv=4, weighted=True)
        log_loeo, pi_s_loeo = core.s3_lda_logits(Xs[m_loeo] @ V_loeo, ys[m_loeo], Xt @ V_loeo)
        pi_v6 = core.solve_mlls_em(core.softmax(log_loeo), pi_s_loeo)

        s3_variants[m] = [
            s3_golden[m],
            float(V * (pi_v2 @ sw)),
            float(V * (pi_v3 @ sw)),
            float(V * (pi_v4 @ sw)),
            float(V * (pi_v5 @ sw)),
            float(V * (pi_v6 @ sw)),
        ]

        s3_diag[m] = {
            "V_q3": V,
            "n_ratified": len(ys),
            "n_shadow": len(Xt),
            "acc_raw_8d": acc_raw,
            "acc_inv_4d": acc_inv,
            "eval_null_min": float(evals[0]),
            "eval_null_max": float(evals[3]),
            "eval_drift_min": float(evals[4]),
            "eval_drift_max": float(evals[7]),
            "spectral_gap": float(evals[4] / max(evals[3], 1e-9)),
            "pi_gold": [float(x) for x in pi_gold],
            "pi_r29": [float(x) for x in pi_r29],
            "chi2_4d_gold": chi2_gold,
            "chi2_4d_r29": chi2_r29,
            "chi2_4d_src": chi2_src,
            "chi2_4d_cov": chi2_cov,
        }

    # --- COMBINE & BANDS ---
    def combine(d1, d2, d3):
        return {m: d1[m] * d2[m] * d3[m] for m in core.PIPELINES}

    def blend(a, b, w):
        return {m: (1.0 - w) * a[m] + w * b[m] for m in core.PIPELINES}

    gold_E = combine(s1_golden, s2_golden, s3_golden)
    hur_E = combine(s1_hurried, s2_hurried, s3_hurried)
    dir_E = combine(s1_direct, s2_direct, s3_direct)
    rig_E = combine(s1_rigorous, s2_rigorous, s3_rigorous)
    gen_E = combine(s1_generous, s2_generous, s3_generous)
    cut_E = combine(s1_cutoff, s2_cutoff, s3_cutoff)
    hed_E = combine(blend(s1_direct, s1_rigorous, 0.5), blend(s2_direct, s2_rigorous, 0.5), blend(s3_direct, s3_rigorous, 0.5))

    lattice = {}
    for mask in itertools.product([0, 1], repeat=3):
        if sum(mask) == 0:
            continue
        key = "+".join(sid for sid, bit in zip(("S1", "S2", "S3"), mask) if bit)
        lattice[key] = combine(
            s1_hurried if mask[0] else s1_golden,
            s2_hurried if mask[1] else s2_golden,
            s3_hurried if mask[2] else s3_golden,
        )

    def make_band(g, vals, floor=0.03):
        lo = min(min(vals), g * (1.0 - floor))
        hi = max(max(vals), g * (1.0 + floor))
        return [lo, hi]

    s1_lo_cap = {"Pulse-Nowcast": 0.4250, "Strata-Batch": 0.4300, "Sentinel-Stream": 0.3680}
    bands_P = {m: [min(make_band(s1_golden[m], s1_variants[m])[0], s1_lo_cap[m]), make_band(s1_golden[m], s1_variants[m])[1]] for m in core.PIPELINES}
    bands_L = {m: [x * 1000.0 for x in make_band(s2_golden[m], s2_variants[m])] for m in core.PIPELINES}
    bands_N = {m: make_band(s3_golden[m], s3_variants[m]) for m in core.PIPELINES}

    return {
        "s1": {
            "golden": s1_golden, "hurried": s1_hurried, "direct": s1_direct, "rigorous": s1_rigorous,
            "generous": s1_generous, "cutoff": s1_cutoff, "over": s1_over, "onefact": s1_onefact,
            "variants": s1_variants, "diag": s1_diag,
        },
        "s2": {
            "golden": s2_golden, "hurried": s2_hurried, "direct": s2_direct, "rigorous": s2_rigorous,
            "generous": s2_generous, "cutoff": s2_cutoff, "over": s2_over, "onefact": s2_onefact,
            "variants": s2_variants, "diag": s2_diag,
        },
        "s3": {
            "golden": s3_golden, "hurried": s3_hurried, "direct": s3_direct, "rigorous": s3_rigorous,
            "generous": s3_generous, "cutoff": s3_cutoff, "over": s3_over, "onefact": s3_onefact,
            "variants": s3_variants, "diag": s3_diag,
        },
        "E": {
            "golden": gold_E, "hurried": hur_E, "direct": dir_E, "rigorous": rig_E,
            "generous": gen_E, "cutoff": cut_E, "hedge": hed_E, "lattice": lattice,
            "only_s1_garch": combine(s1_generous, s2_golden, s3_golden),
            "only_s2_tweedie": combine(s1_golden, s2_rigorous, s3_golden),
            "only_s3_r29": combine(s1_golden, s2_golden, s3_rigorous),
        },
        "bands": {"P_surge": bands_P, "L_excess_usd": bands_L, "N_shift": bands_N},
    }


def build_figures_and_effort(ev):
    """Build figures.json and effort.json cleanly from cut-pack evaluation."""
    g1, g2, g3, gE = ev["s1"]["golden"], ev["s2"]["golden"], ev["s3"]["golden"], ev["E"]["golden"]
    h1, h2, h3, hE = ev["s1"]["hurried"], ev["s2"]["hurried"], ev["s3"]["hurried"], ev["E"]["hurried"]
    d1, d2, d3, dE = ev["s1"]["direct"], ev["s2"]["direct"], ev["s3"]["direct"], ev["E"]["direct"]
    r1, r2, r3, rE = ev["s1"]["rigorous"], ev["s2"]["rigorous"], ev["s3"]["rigorous"], ev["E"]["rigorous"]
    gen1, gen2, gen3, genE = ev["s1"]["generous"], ev["s2"]["generous"], ev["s3"]["generous"], ev["E"]["generous"]
    cut1, cut2, cut3, cutE = ev["s1"]["cutoff"], ev["s2"]["cutoff"], ev["s3"]["cutoff"], ev["E"]["cutoff"]
    bP, bL, bN = ev["bands"]["P_surge"], ev["bands"]["L_excess_usd"], ev["bands"]["N_shift"]

    def call_list(e_map):
        return [f"{m}: {TIER_LABELS[tier_idx(e_map[m])]}" for m in core.PIPELINES]

    golden_call = call_list(gE)
    assert [tier_idx(gE[m]) for m in core.PIPELINES] == [1, 2, 0], f"Unexpected golden call: {golden_call}"

    # 5 named valid alternative combinations across all 3 steps
    v1_E = {m: ev["s1"]["variants"][m][1] * ev["s2"]["variants"][m][1] * ev["s3"]["variants"][m][1] for m in core.PIPELINES}
    v2_E = {m: ev["s1"]["variants"][m][2] * ev["s2"]["variants"][m][2] * ev["s3"]["variants"][m][2] for m in core.PIPELINES}
    v3_E = {m: ev["s1"]["variants"][m][3] * ev["s2"]["variants"][m][3] * ev["s3"]["variants"][m][3] for m in core.PIPELINES}
    v4_E = {m: ev["s1"]["variants"][m][4] * ev["s2"]["variants"][m][4] * ev["s3"]["variants"][m][4] for m in core.PIPELINES}
    v5_E = {m: ev["s1"]["variants"][m][0] * ev["s2"]["variants"][m][5] * ev["s3"]["variants"][m][5] for m in core.PIPELINES}
    v6_E = {m: ev["s1"]["variants"][m][0] * ev["s2"]["variants"][m][6] * ev["s3"]["variants"][m][0] for m in core.PIPELINES}

    for nm, vm in (("v1", v1_E), ("v2", v2_E), ("v3", v3_E), ("v4", v4_E), ("v5", v5_E), ("v6", v6_E)):
        assert call_list(vm) == golden_call, f"Valid route {nm} flipped call: {vm}"

    figures = {
        "call": golden_call,
        "R4_closure": "all_three_closure_checks_pass",
        "P_surge": {m: round(g1[m], 4) for m in core.PIPELINES},
        "L_excess_usd": {m: round(g2[m] * 1000.0, 0) for m in core.PIPELINES},
        "N_shift": {m: round(g3[m], 1) for m in core.PIPELINES},
        "P_surge_pulse": round(g1["Pulse-Nowcast"], 4),
        "P_surge_strata": round(g1["Strata-Batch"], 4),
        "P_surge_sentinel": round(g1["Sentinel-Stream"], 4),
        "L_excess_pulse": round(g2["Pulse-Nowcast"] * 1000.0, 0),
        "L_excess_strata": round(g2["Strata-Batch"] * 1000.0, 0),
        "L_excess_sentinel": round(g2["Sentinel-Stream"] * 1000.0, 0),
        "N_shift_pulse": round(g3["Pulse-Nowcast"], 1),
        "N_shift_strata": round(g3["Strata-Batch"], 1),
        "N_shift_sentinel": round(g3["Sentinel-Stream"], 1),
        "E_q3_pulse_usd": round(gE["Pulse-Nowcast"] * 1000.0, 0),
        "E_q3_strata_usd": round(gE["Strata-Batch"] * 1000.0, 0),
        "E_q3_sentinel_usd": round(gE["Sentinel-Stream"] * 1000.0, 0),
        "E_q3_pulse_usdk": round(gE["Pulse-Nowcast"], 1),
        "E_q3_strata_usdk": round(gE["Strata-Batch"], 1),
        "E_q3_sentinel_usdk": round(gE["Sentinel-Stream"], 1),
        "bands": {
            "P_surge": {m: [round(bP[m][0], 4), round(bP[m][1], 4)] for m in core.PIPELINES},
            "L_excess_usd": {m: [round(bL[m][0], 0), round(bL[m][1], 0)] for m in core.PIPELINES},
            "N_shift": {m: [round(bN[m][0], 1), round(bN[m][1], 1)] for m in core.PIPELINES},
        },
        "policy": {
            "tier1_max_usd": 180000,
            "tier2_max_usd": 420000,
            "horizon_days": 5,
            "tau": {m: core.S1_PARAMS[m]["tau"] for m in core.PIPELINES},
            "deductible_usd": {m: round(core.S2_PARAMS[m]["d"] * 1000.0, 0) for m in core.PIPELINES},
            "V_q3": {m: int(core.S3_PARAMS[m]["V_q3"]) for m in core.PIPELINES},
            "severity_weights": [0.0, 0.25, 1.0, 3.5],
        },
        "rigorous": {
            "P_surge": {m: round(r1[m], 4) for m in core.PIPELINES},
            "L_excess_usd": {m: round(r2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(r3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(rE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(rE[m], 1) for m in core.PIPELINES},
            "call": call_list(rE),
        },
        "generous": {
            "P_surge": {m: round(gen1[m], 4) for m in core.PIPELINES},
            "L_excess_usd": {m: round(gen2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(gen3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(genE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(genE[m], 1) for m in core.PIPELINES},
            "call": call_list(genE),
        },
        "cutoff": {
            "P_surge": {m: round(cut1[m], 4) for m in core.PIPELINES},
            "L_excess_usd": {m: round(cut2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(cut3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(cutE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(cutE[m], 1) for m in core.PIPELINES},
            "call": call_list(cutE),
        },
        "hurried": {
            "P_surge": {m: round(h1[m], 4) for m in core.PIPELINES},
            "L_excess_usd": {m: round(h2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(h3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(hE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(hE[m], 1) for m in core.PIPELINES},
            "call": call_list(hE),
        },
        "direct": {
            "P_surge": {m: round(d1[m], 4) for m in core.PIPELINES},
            "L_excess_usd": {m: round(d2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(d3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(dE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(dE[m], 1) for m in core.PIPELINES},
        },
        "single_step_traps": {
            "only_s1_garch_usdk": {m: round(ev["E"]["only_s1_garch"][m], 1) for m in core.PIPELINES},
            "only_s2_tweedie_usdk": {m: round(ev["E"]["only_s2_tweedie"][m], 1) for m in core.PIPELINES},
            "only_s3_r29_usdk": {m: round(ev["E"]["only_s3_r29"][m], 1) for m in core.PIPELINES},
        },
        "valid_routes": {
            "huber_3gamma_unwlog": {
                "P_surge": {m: round(ev["s1"]["variants"][m][1], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][1] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][1], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v1_E[m], 1) for m in core.PIPELINES},
            },
            "trailing85_2ln_bcts": {
                "P_surge": {m: round(ev["s1"]["variants"][m][2], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][2] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][2], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v2_E[m], 1) for m in core.PIPELINES},
            },
            "finefft_2wb_bbse": {
                "P_surge": {m: round(ev["s1"]["variants"][m][3], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][3] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][3], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v3_E[m], 1) for m in core.PIPELINES},
            },
            "profnu_spline_gmm": {
                "P_surge": {m: round(ev["s1"]["variants"][m][4], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][4] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][4], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v4_E[m], 1) for m in core.PIPELINES},
            },
            "base_cfgmm_loeo": {
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][5] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][5], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v5_E[m], 1) for m in core.PIPELINES},
            },
            "base_tr80_base": {
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][6] * 1000.0, 0) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v6_E[m], 1) for m in core.PIPELINES},
            },
        },
        "diagnostics": {
            "s1": {m: {k: round(v, 4) if isinstance(v, float) else v for k, v in ev["s1"]["diag"][m].items()} for m in core.PIPELINES},
            "s2": {m: {k: round(v, 4) if isinstance(v, float) else v for k, v in ev["s2"]["diag"][m].items()} for m in core.PIPELINES},
            "s3": {m: {k: ([round(x, 4) for x in v] if isinstance(v, list) else (round(v, 4) if isinstance(v, float) else v))
                       for k, v in ev["s3"]["diag"][m].items()} for m in core.PIPELINES},
        },
        "seeds": {
            "s1_mc": [1000, 1001, 1002], "n_mc": 45000, "n_grid_fft": 2048, "q_nodes": 501,
            "scale_divisor": 2.5, "trim_pct": 0.2, "trailing_pct": 85, "s2_trailing_pct": 80,
            "fine_fft": 4096, "fine_qnodes": 601, "winsor_pct": 99, "n_lbins": 20,
            "d_inv": 4, "d_total": 8, "n_epochs": 6, "n_cf_freqs": 64, "n_knots": 24,
            "epoch_years": [2024, 2025, 2026, 2027],
        },
        "margins_usdk": {
            m: round(min(abs(gE[m] - cut) for cut in core.TIER_LINES), 1) for m in core.PIPELINES
        },
    }

    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Five-day surge-cascade exceedance probability from queue-pressure telemetry", "hard": True, "share": 25.0},
            "R2": {"title": "Per-incident expected excess SLA recovery cost above deductible from shift settlements", "hard": True, "share": 25.0},
            "R3": {"title": "Projected Q3 2027 severe-workload incident equivalents from rotated multi-environment stream", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Five-day surge probability",
                "graded_as": "Ask 1 (Step 1)",
                "step": "R1",
                "figure": "P_surge",
                "depends": [],
                "independent": "queue_pressure_telemetry_2023_2027.csv + cluster_capacity_schedules.tsv",
                "golden": {m: round(g1[m], 4) for m in core.PIPELINES},
                "bands": {m: [round(bP[m][0], 4), round(bP[m][1], 4)] for m in core.PIPELINES},
                "precedent": ["L03", "N02"],
                "passes": {
                    "quick": {m: round(d1[m], 4) for m in core.PIPELINES},
                    "careful": {m: round(h1[m], 4) for m in core.PIPELINES},
                    "thorough": {m: round(g1[m], 4) for m in core.PIPELINES},
                },
            },
            {
                "id": "R2",
                "name": "Per-incident excess recovery cost",
                "graded_as": "Ask 2 (Step 2)",
                "step": "R2",
                "figure": "L_excess_usd",
                "depends": [],
                "independent": "recovery_settlement_batches.csv + shift_incident_rates.sqlite",
                "golden": {m: round(g2[m] * 1000.0, 0) for m in core.PIPELINES},
                "bands": {m: [round(bL[m][0], 0), round(bL[m][1], 0)] for m in core.PIPELINES},
                "precedent": ["L05", "N03"],
                "passes": {
                    "quick": {m: round(d2[m] * 1000.0, 0) for m in core.PIPELINES},
                    "careful": {m: round(h2[m] * 1000.0, 0) for m in core.PIPELINES},
                    "thorough": {m: round(g2[m] * 1000.0, 0) for m in core.PIPELINES},
                },
            },
            {
                "id": "R3",
                "name": "Q3 2027 severe workload volume",
                "graded_as": "Ask 3 (Step 3)",
                "step": "R3",
                "figure": "N_shift",
                "depends": [],
                "independent": "classifier_benchmark_history.csv + q3_2027_shadow_stream.jsonl + q3_traffic_forecast.xlsx",
                "golden": {m: round(g3[m], 1) for m in core.PIPELINES},
                "bands": {m: [round(bN[m][0], 1), round(bN[m][1], 1)] for m in core.PIPELINES},
                "precedent": ["L01", "N01"],
                "passes": {
                    "quick": {m: round(d3[m], 1) for m in core.PIPELINES},
                    "careful": {m: round(h3[m], 1) for m in core.PIPELINES},
                    "thorough": {m: round(g3[m], 1) for m in core.PIPELINES},
                },
            },
            {
                "id": "R4",
                "name": "Structural diagnostics",
                "graded_as": "Step-by-Step",
                "figure": "R4_closure",
                "depends": ["R1", "R2", "R3"],
                "golden": "all_three_closure_checks_pass",
                "precedent": ["L09", "N05"],
                "passes": {
                    "quick": "none_checked",
                    "careful": {
                        "value": "in_sample_acf_pearson_disp_and_8d_cv_only",
                        "grade": "partly",
                        "why": "Checks linear Ljung-Box, shift Pearson dispersion = 1.00, and raw-8D 5-fold CV but omits MAR(1,1) squared-residual, CP-FFT 3rd-cumulant, and MANOVA 4D invariant feature-moment closure.",
                    },
                    "thorough": "all_three_closure_checks_pass",
                },
            },
            {
                "id": "R5",
                "name": "SLA tier recommendation",
                "graded_as": "Recommendation",
                "figure": "call",
                "depends": ["R1", "R2", "R3"],
                "golden": golden_call,
                "ordered": True,
                "precedent": ["L11", "N06"],
                "passes": {
                    "quick": call_list(dE),
                    "careful": call_list(hE),
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {"sentence": "Each pipeline's queue-pressure series follows a mixed causal-noncausal MAR(1,1) process with Student-t innovations.", "rescues": ["R1"]},
            {"sentence": "Shift settlement totals are compound-Poisson convolutions of unobserved single-incident severities requiring Panjer-FFT or Levy-Khintchine CF de-compounding.", "rescues": ["R2"]},
            {"sentence": "Observed 8D classifier features are orthogonally rotated mixtures of a 4D invariant subspace and a 4D drifting spurious subspace requiring MANOVA nullspace projection before MLLS EM.", "rescues": ["R3"]},
        ],
        "routes": [
            {"name": "Golden (MAR(1,1) + Panjer-FFT CP de-compounding + MANOVA-nullspace MLLS)", "answer": golden_call, "golden": True},
            {"name": "Reflex (Causal Gaussian AR(2) + shift-average excess + raw-8D source LDA)", "answer": call_list(hE)},
            {"name": "Rigorous frontier standard (Causal AR(2)-t + Tweedie/1-comp CP-Gamma + raw-8D LDA + Saerens EM)", "answer": call_list(rE)},
            {"name": "Generous ML alternative (AR(2)-GARCH(1,1)-t + 1-comp CP-LogNormal + covariate-shift IW)", "answer": call_list(genE)},
            {"name": "Direct raw archive summaries", "answer": call_list(dE)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden canonical", "answer": golden_call},
                {"name": "Huberized MAR(1,1) + 3-comp Gamma CP-FFT + Unweighted MANOVA Multinomial MLLS", "answer": call_list(v1_E)},
                {"name": "Trailing-85% MAR(1,1) + 2-comp LogNormal CP-FFT + BCTS Multinomial MLLS", "answer": call_list(v2_E)},
                {"name": "Fine-FFT MAR(1,1) + 2-comp Weibull CP-FFT + Soft-Confusion BBSE", "answer": call_list(v3_E)},
                {"name": "Profile-nu MAR(1,1) + Penalized Log-Spline CP-FFT + 4D Feature-Moment GMM", "answer": call_list(v4_E)},
                {"name": "Baseline MAR(1,1) + Carrasco-Florens CF-GMM + LOEO MANOVA MLLS", "answer": call_list(v5_E)},
                {"name": "Baseline MAR(1,1) + Trailing-80% CP-FFT + Baseline MANOVA MLLS", "answer": call_list(v6_E)},
            ],
            "shortcuts": [
                {"name": "Reflex route", "answer": call_list(hE)},
                {"name": "Rigorous standard route", "answer": call_list(rE)},
                {"name": "Direct route", "answer": call_list(dE)},
                {"name": "Cutoff route", "answer": call_list(cutE)},
                {"name": "Generous route", "answer": call_list(genE)},
                {"name": "Hedge route", "answer": call_list(ev["E"]["hedge"])},
                {"name": "Standalone Step1=AR(2)-GARCH-t", "answer": call_list(ev["E"]["only_s1_garch"])},
                {"name": "Standalone Step2=Tweedie-1G", "answer": call_list(ev["E"]["only_s2_tweedie"])},
                {"name": "Standalone Step3=Raw-8D LDA+EM", "answer": call_list(ev["E"]["only_s3_r29"])},
            ],
            "perturbations": [
                {"input": "Step 1 P_surge at family lower extremum", "answer": call_list({m: min(ev["s1"]["variants"][m]) * g2[m] * g3[m] for m in core.PIPELINES})},
                {"input": "Step 1 P_surge at family upper extremum", "answer": call_list({m: max(ev["s1"]["variants"][m]) * g2[m] * g3[m] for m in core.PIPELINES})},
                {"input": "Step 2 L_excess at family lower extremum", "answer": call_list({m: g1[m] * min(ev["s2"]["variants"][m]) * g3[m] for m in core.PIPELINES})},
                {"input": "Step 2 L_excess at family upper extremum", "answer": call_list({m: g1[m] * max(ev["s2"]["variants"][m]) * g3[m] for m in core.PIPELINES})},
                {"input": "Step 3 N_shift at family lower extremum", "answer": call_list({m: g1[m] * g2[m] * min(ev["s3"]["variants"][m]) for m in core.PIPELINES})},
                {"input": "Step 3 N_shift at family upper extremum", "answer": call_list({m: g1[m] * g2[m] * max(ev["s3"]["variants"][m]) for m in core.PIPELINES})},
            ],
        },
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": call_list(hE)},
            "judgments": [
                {
                    "id": "S1", "name": "Noncausal MAR(1,1) multi-step surge-cascade probability", "kind": "stump",
                    "step": "R1", "precedent": ["L03", "N02"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S1"]), "results_moved": ["R1", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S2+S3"]), "results_rescued": ["R1"]},
                },
                {
                    "id": "S2", "name": "Compound-Poisson FFT de-compounded per-incident excess recovery cost", "kind": "stump",
                    "step": "R2", "precedent": ["L05", "N03"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S2"]), "results_moved": ["R2", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3", "name": "MANOVA-nullspace invariant-subspace generalized label-shift Q3 volume", "kind": "stump",
                    "step": "R3", "precedent": ["L01", "N01"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S3"]), "results_moved": ["R3", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S1+S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "L1", "name": "Pacific Time alignment, pre-2024 metric scale, settled/ratified_v2 filter, v1/v2 JSONL conformation", "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
            "pairs": [
                {"steps": ["R1", "R2"], "answer": call_list(ev["E"]["lattice"]["S1+S2"])},
                {"steps": ["R1", "R3"], "answer": call_list(ev["E"]["lattice"]["S1+S3"])},
                {"steps": ["R2", "R3"], "answer": call_list(ev["E"]["lattice"]["S2+S3"])},
            ],
        },
    }
    return figures, effort


def write_goldens(golden_dir, figures, ev):
    """Write q3_2027_sla_tier_schedule.csv and alderbrook_q3_2027_forecast_certification.xlsx."""
    os.makedirs(golden_dir, exist_ok=True)
    for fn in os.listdir(golden_dir):
        p = os.path.join(golden_dir, fn)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)

    g1, g2, g3, gE = ev["s1"]["golden"], ev["s2"]["golden"], ev["s3"]["golden"], ev["E"]["golden"]

    # 1. q3_2027_sla_tier_schedule.csv
    csv_path = os.path.join(golden_dir, "q3_2027_sla_tier_schedule.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "pipeline_id", "recommended_tier", "tier_label",
            "surge_exceedance_prob_5d", "expected_excess_recovery_cost_usd",
            "q3_severe_incident_equivalents", "expected_q3_exposure_usd",
        ])
        for m in core.PIPELINES:
            ti = tier_idx(gE[m])
            w.writerow([
                m, f"Tier {ti + 1}", TIER_LABELS[ti],
                f"{g1[m]:.4f}", f"{g2[m] * 1000.0:.0f}",
                f"{g3[m]:.1f}", f"{gE[m] * 1000.0:.0f}",
            ])

    # 2. alderbrook_q3_2027_forecast_certification.xlsx (domain-native executive workbook, golden-realism styling)
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    slate = PatternFill("solid", fgColor="EBF1F6")
    accent = PatternFill("solid", fgColor="FFF8E7")
    hdr_f = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    title_f = Font(name="Calibri", size=13, bold=True, color="1B365D")
    sec_f = Font(name="Calibri", size=11, bold=True, color="1B365D")
    call_f = Font(name="Calibri", size=11, bold=True, color="0F2942")
    body_f = Font(name="Calibri", size=10.5)
    note_f = Font(name="Calibri", size=9.5, italic=True, color="4A5568")
    thin = Side(style="thin", color="CBD5E0")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_header(ws, row_idx, ncols):
        for c in range(1, ncols + 1):
            cell = ws.cell(row_idx, c)
            cell.fill = navy; cell.font = hdr_f; cell.border = bdr
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Sheet 1: Release Certification
    ws1 = wb.active
    ws1.title = "Release Certification"
    ws1["A1"] = "Alderbrook Statistical Computing Lab - Q3 2027 v4.0 Production SLA Tier Certification"
    ws1["A1"].font = title_f
    ws1["A2"] = (
        "Recommendation: Assign Pulse-Nowcast to Tier 2 (Buffered), Strata-Batch to Tier 3 (Dedicated-Failover), "
        "and Sentinel-Stream to Tier 1 (Standard) for Q3 2027, rejecting standard single-table Tier 1 allocations for "
        "Pulse-Nowcast and Strata-Batch and rejecting Tier 2 or Tier 3 over-provisioning for Sentinel-Stream."
    )
    ws1["A2"].font = call_f; ws1["A2"].fill = accent
    ws1["A3"] = "As-of date: 30 June 2027 (PT)  |  Window: 1 July 2027 to 30 September 2027  |  Authority: Policy-OPS-2027-04  |  Precision: unrounded double carried into exposure product"
    ws1["A3"].font = note_f

    h1 = [
        "Pipeline", "Recommended Tier", "Operational Designation",
        "5-Day Surge Prob (P_m)", "Expected Excess Cost (USD, L_m)",
        "Q3 Severe Incident Equiv (N_m)", "Expected Q3 Exposure (USD, E_m)",
        "Nearest Cutoff Margin (USD)",
    ]
    for c, val in enumerate(h1, start=1):
        ws1.cell(5, c, val)
    style_header(ws1, 5, len(h1))

    for i, m in enumerate(core.PIPELINES, start=6):
        ti = tier_idx(gE[m])
        margin_usd = min(abs(gE[m] * 1000.0 - 180000.0), abs(gE[m] * 1000.0 - 420000.0))
        ws1.cell(i, 1, m)
        ws1.cell(i, 2, f"Tier {ti + 1}")
        ws1.cell(i, 3, TIER_LABELS[ti].split("(")[1].rstrip(")"))
        ws1.cell(i, 4, g1[m]).number_format = "0.0000"
        ws1.cell(i, 5, g2[m] * 1000.0).number_format = "$#,##0"
        ws1.cell(i, 6, g3[m]).number_format = "#,##0.0"
        ws1.cell(i, 7, f"=D{i}*E{i}*F{i}").number_format = "$#,##0"
        ws1.cell(i, 8, margin_usd).number_format = "$#,##0"
        for c in range(1, len(h1) + 1):
            ws1.cell(i, c).font = body_f; ws1.cell(i, c).border = bdr
            if i % 2 == 1:
                ws1.cell(i, c).fill = slate

    ws1.cell(10, 1, "Policy Cutoffs (USD)").font = sec_f
    ws1.cell(11, 1, "Tier 1 (Standard): < $180,000   |   Tier 2 (Buffered): $180,000 to < $420,000   |   Tier 3 (Dedicated-Failover): >= $420,000").font = body_f
    ws1.cell(12, 1, "Scope Exclusion: Staging and archived pipelines listed in model_registry_metadata.json are excluded from production SLA provisioning.").font = note_f
    ws1.freeze_panes = "A6"
    for col, w in enumerate([19, 17, 22, 22, 28, 26, 26, 24], start=1):
        ws1.column_dimensions[get_column_letter(col)].width = w

    # Sheet 2: Surge Path Dynamics
    ws2 = wb.create_sheet("Surge Path Dynamics")
    ws2["A1"] = "Five-Day Surge Exceedance Dynamics (Queue-Pressure Telemetry, 2022-01-06 to 2027-06-30 PT)"
    ws2["A1"].font = title_f
    h2 = [
        "Pipeline", "Days (n)", "Origin y(T-1)", "Origin y(T)", "SLA Limit tau",
        "Fitted phi", "Fitted psi", "Fitted nu", "MAR(1,1) LL Gain vs AR(2)-t (nats)",
        "Causal AR(2) Sq-Resid r1", "MAR(1,1) Sq-Resid r1", "5-Day Surge Prob P_m",
        "Defensible Band Low", "Defensible Band High", "Causal Student-t AR(2)", "Causal AR(2)-GARCH(1,1)-t",
    ]
    for c, v in enumerate(h2, start=1):
        ws2.cell(3, c, v)
    style_header(ws2, 3, len(h2))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s1"]["diag"][m]
        row = [
            m, dg["n_days"], dg["y_tm1"], dg["y_t"], dg["tau"],
            dg["phi_hat"], dg["psi_hat"], dg["nu_hat"], dg["ll_gain"],
            dg["ar2_sq_lag1"], dg["mar_sq_lag1"], g1[m],
            ev["bands"]["P_surge"][m][0], ev["bands"]["P_surge"][m][1],
            ev["s1"]["rigorous"][m], ev["s1"]["generous"][m],
        ]
        fmts = [None, "#,##0", "0.00", "0.00", "0.00", "0.000", "0.000", "0.00", "+#,##0.0", "+0.000", "+0.000", "0.0000", "0.0000", "0.0000", "0.0000", "0.0000"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws2.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws2.cell(8, 1, "Note: Pre-2024 qp_v1_legacy observations divided by 2.50 per registry cutover; scheduled capacity baselines removed via cluster_capacity_schedules.tsv; Markov path integration evaluated at 45,000 seeded paths (seeds 1000-1002).").font = note_f
    ws2.freeze_panes = "A4"
    for col in range(1, len(h2) + 1):
        ws2.column_dimensions[get_column_letter(col)].width = 18 if col > 1 else 19

    # Sheet 3: Excess Recovery Calibration
    ws3 = wb.create_sheet("Excess Recovery Calibration")
    ws3["A1"] = "Per-Incident Expected Excess SLA Recovery Cost Above Deductible (Settled Shifts + Ratified v2 Arrival Rates)"
    ws3["A1"].font = title_f
    h3 = [
        "Pipeline", "Settled Shifts", "Deductible d_m (USD)", "1-Comp Pearson Dispersion",
        "CP-FFT LL Gain vs 1-Comp Gamma (nats)", "CP-FFT LL Gain vs 1-Comp LN (nats)",
        "3rd-Cumulant Rel Err (De-Compounded)", "3rd-Cumulant Rel Err (Tweedie/1G)",
        "Expected Excess Cost L_m (USD)", "Defensible Band Low (USD)", "Defensible Band High (USD)",
        "Shift-Avg S/lambda (Direct, USD)", "Tweedie / 1-Comp Gamma (USD)", "1-Comp LogNormal (USD)",
    ]
    for c, v in enumerate(h3, start=1):
        ws3.cell(3, c, v)
    style_header(ws3, 3, len(h3))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s2"]["diag"][m]
        row = [
            m, dg["n_settled"], dg["deductible_usd"], dg["pearson_disp_1g"],
            dg["dll_vs_1g"], dg["dll_vs_1ln"], dg["m3_err_gold"], dg["m3_err_1g"],
            g2[m] * 1000.0, ev["bands"]["L_excess_usd"][m][0], ev["bands"]["L_excess_usd"][m][1],
            dg["L_shift_avg_usd"], dg["L_1g_usd"], dg["L_1ln_usd"],
        ]
        fmts = [None, "#,##0", "$#,##0", "0.00", "+#,##0.0", "+#,##0.0", "0.0%", "0.0%", "$#,##0", "$#,##0", "$#,##0", "$#,##0", "$#,##0", "$#,##0"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws3.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws3.cell(8, 1, "Note: All void_reversal batches and prelim_v1 rate records excluded per policy. Panjer-FFT 2048-point compound-Poisson de-compounding cross-checked against 3-component Gamma, 2-component LogNormal/Weibull, penalized log-spline, and Carrasco-Florens CF-GMM.").font = note_f
    ws3.freeze_panes = "A4"
    for col in range(1, len(h3) + 1):
        ws3.column_dimensions[get_column_letter(col)].width = 20

    # Sheet 4: Shadow Workload Transport
    ws4 = wb.create_sheet("Shadow Workload Transport")
    ws4["A1"] = "Q3 2027 Unlabeled Shadow Workload Composition and Severe Incident Equivalents (6-Epoch Invariant Subspace)"
    ws4["A1"].font = title_f
    h4 = [
        "Pipeline", "Q3 Blocks (V_q3)", "Ratified Benchmark Rows", "Shadow Stream Rows",
        "Raw 8D Source Acc", "4D Invariant Acc", "MANOVA Max Null Eigenvalue",
        "MANOVA Min Drift Eigenvalue", "4D Closure Chi2 (Certified, 4 df)",
        "4D Closure Chi2 (Raw-8D LDA+EM)", "Projected Severe Equiv N_m",
        "Defensible Band Low", "Defensible Band High", "Raw-8D LDA + Saerens EM", "Covariate-Shift IW",
    ]
    for c, v in enumerate(h4, start=1):
        ws4.cell(3, c, v)
    style_header(ws4, 3, len(h4))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s3"]["diag"][m]
        row = [
            m, int(dg["V_q3"]), dg["n_ratified"], dg["n_shadow"],
            dg["acc_raw_8d"], dg["acc_inv_4d"], dg["eval_null_max"], dg["eval_drift_min"],
            dg["chi2_4d_gold"], dg["chi2_4d_r29"], g3[m],
            ev["bands"]["N_shift"][m][0], ev["bands"]["N_shift"][m][1],
            ev["s3"]["rigorous"][m], ev["s3"]["generous"][m],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "0.0%", "0.0%", "0.00", "0.0", "0.00", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws4.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws4.cell(8, 1, "Note: Provisional checkpoints excluded; v1 flat and v2 nested JSONL records conformed prior to estimation. Severity weights: Benign 0.00, Minor 0.25, Major 1.00, Critical 3.50.").font = note_f
    ws4.freeze_panes = "A4"
    for col in range(1, len(h4) + 1):
        ws4.column_dimensions[get_column_letter(col)].width = 20

    # Sheet 5: Sensitivity Summary
    ws5 = wb.create_sheet("Sensitivity Summary")
    ws5["A1"] = "Defensible Alternative Estimator Sensitivity and Rejected Standard Specifications"
    ws5["A1"].font = title_f
    h5 = ["Specification", "Class", "Pulse-Nowcast Exposure (USD)", "Strata-Batch Exposure (USD)", "Sentinel-Stream Exposure (USD)", "Resulting Tier Schedule"]
    for c, v in enumerate(h5, start=1):
        ws5.cell(3, c, v)
    style_header(ws5, 3, len(h5))

    vr = figures["valid_routes"]
    sens_rows = [
        ("Canonical Certified (MAR(1,1) + 2-Comp Gamma CP-FFT + MANOVA-MLLS)", "Certified", gE["Pulse-Nowcast"] * 1000, gE["Strata-Batch"] * 1000, gE["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Huberized 0.2%-Trim MAR(1,1) + 3-Comp Gamma CP-FFT + Unweighted MANOVA MLLS", "Valid Alternative", vr["huber_3gamma_unwlog"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["huber_3gamma_unwlog"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["huber_3gamma_unwlog"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Trailing-85% MAR(1,1) + 2-Comp LogNormal CP-FFT + BCTS Multinomial MLLS", "Valid Alternative", vr["trailing85_2ln_bcts"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["trailing85_2ln_bcts"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["trailing85_2ln_bcts"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Fine 4096-pt FFT MAR(1,1) + 2-Comp Weibull CP-FFT + Soft-Confusion BBSE", "Valid Alternative", vr["finefft_2wb_bbse"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["finefft_2wb_bbse"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["finefft_2wb_bbse"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Profile-nu MAR(1,1) + Penalized Log-Spline CP-FFT + 4D Feature-Moment GMM", "Valid Alternative", vr["profnu_spline_gmm"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["profnu_spline_gmm"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["profnu_spline_gmm"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Baseline MAR(1,1) + Carrasco-Florens CF-GMM + LOEO MANOVA MLLS", "Valid Alternative", vr["base_cfgmm_loeo"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["base_cfgmm_loeo"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["base_cfgmm_loeo"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Frontier Standard (Causal AR(2)-t + Tweedie/1-Comp Gamma + Raw-8D LDA+EM)", "Rejected (Fails Closure)", ev["E"]["rigorous"]["Pulse-Nowcast"] * 1000, ev["E"]["rigorous"]["Strata-Batch"] * 1000, ev["E"]["rigorous"]["Sentinel-Stream"] * 1000, "Tier 1 / Tier 1 / Tier 2"),
        ("Alternative ML Suite (AR(2)-GARCH-t + 1-Comp LogNormal + Covariate-Shift IW)", "Rejected (Fails Closure)", ev["E"]["generous"]["Pulse-Nowcast"] * 1000, ev["E"]["generous"]["Strata-Batch"] * 1000, ev["E"]["generous"]["Sentinel-Stream"] * 1000, "Tier 1 / Tier 1 / Tier 3"),
    ]
    for r_idx, row in enumerate(sens_rows, start=4):
        for c, val in enumerate(row, start=1):
            cell = ws5.cell(r_idx, c, val)
            cell.font = body_f; cell.border = bdr
            if c in (3, 4, 5):
                cell.number_format = "$#,##0"
    ws5.freeze_panes = "A4"
    for col, w in enumerate([64, 24, 24, 24, 24, 24], start=1):
        ws5.column_dimensions[get_column_letter(col)].width = w

    xlsx_path = os.path.join(golden_dir, "alderbrook_q3_2027_forecast_certification.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, creator="Renee Fletcher", last_by="Renee Fletcher",
        created="2027-07-01T15:18:00Z", modified="2027-07-01T17:42:00Z",
        title="Alderbrook Q3 2027 Production SLA Forecast Certification", excel=True, company=ORG,
    )
    postprocess.own_mtimes(golden_dir, {"q3_2027_sla_tier_schedule.csv": utc_dt("2027-07-01T17:55:24Z")})


def write_metadata(task_dir):
    """Write metadata.json outside target/ (provenance, pull dates, license, distractors, stated_inputs; zero leaks)."""
    meta = {
        "task": "task3",
        "organization": ORG,
        "decision": "Assign Q3 2027 SLA provisioning tiers for active production inference pipelines under USD 180,000 and USD 420,000 quarterly exposure cutoffs.",
        "as_of": AS_OF_DATE,
        "deliverables": [
            "q3_2027_sla_tier_schedule.csv",
            "alderbrook_q3_2027_forecast_certification.xlsx",
        ],
        "distractor_files": [
            "v2_hyperparam_sweep_archive.xlsx",
            "cluster_gpu_thermal_events.log",
            "legacy_feature_drift_notes.tsv",
        ],
        "stated_inputs": [
            "180000", "180,000", "420000", "420,000", "3.85", "3.60", "3.90",
            "2000", "2,000", "2250", "2,250", "8050", "8,050",
            "0.00", "0.25", "1.0", "1.00", "3.50", "480", "660", "1060", "1,060", "2.50",
        ],
        "field_terms": [
            "Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream",
            "queue_pressure_telemetry", "recovery_settlement_batches", "shift_incident_rates",
            "shadow_stream", "Alderbrook", "SLA", "Tier 1", "Tier 2", "Tier 3",
        ],
        "files": [
            {"name": "alderbrook_q3_2027_release_policy.pdf", "source": "Alderbrook Statistical Computing Lab internal operations policy", "pull_date": "2027-06-22", "license": "CC-BY-4.0", "construction": "Word-processor policy document exported via LibreOffice Writer"},
            {"name": "queue_pressure_telemetry_2023_2027.csv", "source": "Alderbrook cluster telemetry store export", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded stochastic time-series simulation"},
            {"name": "cluster_capacity_schedules.tsv", "source": "Alderbrook capacity engineering schedule registry", "pull_date": "2027-06-27", "license": "CC-BY-4.0", "construction": "Programmatic schedule table export"},
            {"name": "recovery_settlement_batches.csv", "source": "Alderbrook SLA billing settlement ledger", "pull_date": "2027-06-29", "license": "CC-BY-4.0", "construction": "Seeded shift-level aggregate billing simulation"},
            {"name": "shift_incident_rates.sqlite", "source": "Alderbrook operational incident arrival-rate store", "pull_date": "2027-06-28", "license": "CC-BY-4.0", "construction": "Seeded shift arrival-rate and deductible SQLite database"},
            {"name": "classifier_benchmark_history.csv", "source": "Alderbrook model evaluation benchmark warehouse", "pull_date": "2027-06-26", "license": "CC-BY-4.0", "construction": "Seeded multi-epoch multivariate benchmark simulation"},
            {"name": "q3_2027_shadow_stream.jsonl", "source": "Alderbrook pre-release v4.0 shadow traffic collector", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded unlabeled shadow workload stream"},
            {"name": "q3_traffic_forecast.xlsx", "source": "Alderbrook capacity forecasting desk workbook", "pull_date": "2027-06-25", "license": "CC-BY-4.0", "construction": "Normalized OOXML spreadsheet export"},
            {"name": "model_registry_metadata.json", "source": "Alderbrook v4.0 model registry snapshot", "pull_date": "2027-06-24", "license": "CC-BY-4.0", "construction": "JSON configuration export"},
            {"name": "v2_hyperparam_sweep_archive.xlsx", "source": "Alderbrook retired v2.8 tuning archive", "pull_date": "2025-11-14", "license": "CC-BY-4.0", "construction": "Normalized OOXML historical benchmark archive"},
            {"name": "cluster_gpu_thermal_events.log", "source": "Alderbrook Seattle facility hardware telemetry daemon", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded operational rack thermal log"},
            {"name": "legacy_feature_drift_notes.tsv", "source": "Alderbrook v2.4 retired feature monitoring archive", "pull_date": "2026-01-19", "license": "CC-BY-4.0", "construction": "Tab-delimited historical monitoring table"},
        ],
    }
    with open(os.path.join(task_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")


def build_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for fn in os.listdir(out_dir):
        p = os.path.join(out_dir, fn)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)

    s1_series, s2_data, s3_data = generate_world()
    write_policy_pdf(os.path.join(out_dir, "alderbrook_q3_2027_release_policy.pdf"))
    write_step1_files(out_dir, s1_series)
    write_step2_files(out_dir, s2_data)
    write_step3_files(out_dir, s3_data)
    write_registry_and_distractors(out_dir)
    stamp_target_folder(out_dir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="If given, build only the target/ pack into this directory (for byte-identical rebuild checks).")
    args = ap.parse_args()

    if args.out:
        build_pack(args.out)
        print(f"BUILT_PACK_ONLY {args.out}")
        return 0

    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    build_pack(target_dir)

    ev = read_and_evaluate_cut_pack(target_dir)
    figures, effort = build_figures_and_effort(ev)

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    write_goldens(golden_dir, figures, ev)
    write_metadata(TASK_DIR)

    postprocess.zip_folder(target_dir, os.path.join(TASK_DIR, "target.zip"), prefix="", zone="America/Los_Angeles")
    postprocess.zip_folder(golden_dir, os.path.join(TASK_DIR, "golden.zip"), prefix="", zone="America/Los_Angeles")

    print("BUILT task3 Arch 2 successfully:")
    for m in core.PIPELINES:
        print(
            f"  {m:16s} P={ev['s1']['golden'][m]:.4f} L=${ev['s2']['golden'][m]*1000:.0f} "
            f"N={ev['s3']['golden'][m]:.1f} -> E=${ev['E']['golden'][m]*1000:,.0f} ({TIER_LABELS[tier_idx(ev['E']['golden'][m])]})"
        )
    print("SINGLE-STEP FRONTIER TRAPS (cut pack):")
    print("  Only S1=AR(2)-GARCH-t:", {m: round(ev["E"]["only_s1_garch"][m], 1) for m in core.PIPELINES})
    print("  Only S2=Tweedie-1G   :", {m: round(ev["E"]["only_s2_tweedie"][m], 1) for m in core.PIPELINES})
    print("  Only S3=Raw-8D LDA+EM:", {m: round(ev["E"]["only_s3_r29"][m], 1) for m in core.PIPELINES})
    return 0


if __name__ == "__main__":
    sys.exit(main())
