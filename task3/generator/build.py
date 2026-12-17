#!/usr/bin/env python3
"""task3/generator/build.py -- Deterministic pack, golden, figures.json, effort.json, and zip builder.

Imports the frozen mathematical core from task3/generator/core.py and generates:
  - 12 authentic input files under target/ spanning 7+ formats (pdf, csv, tsv, sqlite, jsonl, xlsx, json, log)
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

# 9 staging / retired pipelines (all governed by authentic MAR(1,1) dynamics so R5 footprint holds across all units)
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
ORIGIN_JITTER = {
    "Pulse-Nowcast": (0.000317, -0.000284),
    "Strata-Batch": (-0.000241, 0.000358),
    "Sentinel-Stream": (0.000293, -0.000312),
}

ARCHIVED_S2_PARAMS = {
    "Canary-Edge": {
        "cA": 28.10, "sA": 0.082, "cB1": 25.25, "sB1": 0.092,
        "cB2": 24.35, "sB2_x": 1.12, "sB2_y": 0.84, "bend": 0.48,
        "nuis_sd": 0.20, "cost_A": 0.490, "cost_B": 1.290,
    },
    "Drift-Replay": {
        "cA": 28.35, "sA": 0.078, "cB1": 25.35, "sB1": 0.089,
        "cB2": 24.48, "sB2_x": 1.18, "sB2_y": 0.88, "bend": 0.52,
        "nuis_sd": 0.20, "cost_A": 1.310, "cost_B": 0.560,
    },
}

STAGING_S3_PARAMS = {
    "Canary-Edge": {
        "pi_2025": np.array([0.55, 0.24, 0.14, 0.07]),
        "pi_2026": np.array([0.47, 0.25, 0.18, 0.10]),
        "pi_2027": np.array([0.33, 0.22, 0.25, 0.20]),
        "V_q3": 390.0,
        "temp": 0.40, "logit_bias": np.array([0.35, 0.08, -0.18, -0.45]),
        "sep": 1.02,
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
    """Draw the exact frozen core arrays (matching core.py RNG seeds and loop order) plus breadth cohorts."""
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

    # Step 2: exact production + tempered chains from core.py
    s2_data = {}
    for m in core.PIPELINES:
        prm = core.S2_PARAMS[m]
        prod_A = core.s2_sample_state(prm, 1.0, 4000, rng2, region="A")
        prod_B = core.s2_sample_state(prm, 1.0, 2000, rng2, region="B")
        temp_chains = [core.s2_sample_state(prm, b, 3000, rng2, region=None) for b in core.S2_BETAS]
        s2_data[m] = {"prod_A": prod_A, "prod_B": prod_B, "temp_chains": temp_chains}

    rng2_arch = np.random.default_rng(202722)
    for m, prm in ARCHIVED_S2_PARAMS.items():
        prod_A = core.s2_sample_state(prm, 1.0, 4000, rng2_arch, region="A")
        prod_B = core.s2_sample_state(prm, 1.0, 2000, rng2_arch, region="B")
        temp_chains = [core.s2_sample_state(prm, b, 3000, rng2_arch, region=None) for b in core.S2_BETAS]
        s2_data[m] = {"prod_A": prod_A, "prod_B": prod_B, "temp_chains": temp_chains}

    # Step 3: exact labeled benchmark + unlabeled shadow stream from core.py
    s3_data = {}
    for m in core.PIPELINES:
        s3_data[m] = core.s3_simulate_pipeline(core.S3_PARAMS[m], rng3)

    rng3_stg = np.random.default_rng(202733)
    for m, prm in STAGING_S3_PARAMS.items():
        s3_data[m] = core.s3_simulate_pipeline(prm, rng3_stg, n_2025=1200, n_2026=1200, n_2027=1500)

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
            "L_m is expected direct SLA recovery cost per severe incident (USD per severe incident), and N_m is projected "
            "Q3 2027 severe-workload incident equivalents (incidents). Unrounded double precision is carried through the "
            "exposure product before tier comparison.",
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
            "3.85 for Pulse-Nowcast, 3.60 for Strata-Batch, and 3.10 for Sentinel-Stream (recorded in the cluster capacity "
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
        Paragraph("4. Expected Recovery Cost per Severe Incident (L_m)", h1_st),
        Paragraph(
            "For each production pipeline, L_m is defined as the posterior expected direct recovery cost (USD per severe "
            "incident) evaluated under the full production base prior (full likelihood weight, scale = 1.0). All sampler "
            "adaptation warmup iterations are excluded from posterior calculations; only stationary post-warmup sample "
            "iterations represent valid posterior draws. Auxiliary sensitivity runs archived at reduced likelihood scales "
            "below 1.0 represent equilibrium sensitivity distributions under attenuated likelihood weight and are not "
            "themselves the target production prior.",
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
            "Historical labeled classifier benchmarks across FY2025 and FY2026 include both ratified release checkpoints "
            "and interim provisional checkpoints; only ratified checkpoints are eligible for certification. The pre-release "
            "Q3 2027 unlabeled shadow workload stream underwent an object payload schema upgrade on 15 June 2027; records "
            "captured before and after the schema upgrade must be conformed into a single unified feature and score stream "
            "prior to estimating Q3 2027 workload composition.",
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
            "code, tier label, five-day surge exceedance probability, expected recovery cost in USD, projected Q3 2027 "
            "severe-workload incident equivalents, and expected quarterly exposure in USD; and (2) an executive workbook "
            "(alderbrook_q3_2027_forecast_certification.xlsx) opening on the recommended tier assignments and documenting "
            "each component estimate, diagnostic closure, and alternative estimator sensitivity.",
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
    """Write queue_pressure_telemetry_2023_2027.csv (~24,024 rows) and cluster_capacity_schedules.tsv."""
    all_pipes = list(core.PIPELINES) + list(STAGING_S1_PARAMS.keys())

    # 1. cluster_capacity_schedules.tsv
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

    # 2. queue_pressure_telemetry_2023_2027.csv (2002 days ending 2027-06-30 PT -> 2022-01-07..2027-06-30)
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
            # Pacific close snapshot between 17:04 and 22:47 PT -> falls into next UTC day (~95% of rows)
            hr = int(rng_ops.integers(17, 23))
            mn = int(rng_ops.integers(2, 58))
            sec = int(rng_ops.integers(1, 59))
            pt_dt = dt.datetime(d.year, d.month, d.day, hr, mn, sec, tzinfo=TZ_PT)
            epoch_utc = int(pt_dt.astimezone(dt.timezone.utc).timestamp())
            nodes = max(8, int(round(node_base + 1.8 * math.sin(i / 45.0) + rng_ops.normal(0.0, 2.7))))
            p95_ms = round(max(14.0, 62.0 + 5.4 * float(y[i]) + rng_ops.normal(0.0, 14.5)), 1)
            q_peak = max(12, int(round(145.0 + 18.0 * float(y[i]) + rng_ops.normal(0.0, 38.0))))
            records.append((epoch_utc, m, schema, raw_qp, nodes, p95_ms, q_peak))

    # Interleave chronologically by obs_epoch_utc (no alphabetical pipeline blocks)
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
    """Write bayesian_severity_mcmc_draws.csv (39,000 rows) and power_scaling_sensitivity.sqlite."""
    all_s2 = list(core.PIPELINES) + list(ARCHIVED_S2_PARAMS.keys())
    rng_w = np.random.default_rng(202752)

    # 1. bayesian_severity_mcmc_draws.csv: 5 pipelines x 6 chains x (300 adapt + 1000 sample) = 39,000 rows
    rows = []
    for p_idx, m in enumerate(all_s2):
        prm = core.S2_PARAMS[m] if m in core.S2_PARAMS else ARCHIVED_S2_PARAMS[m]
        dA = s2_data[m]["prod_A"]
        dB = s2_data[m]["prod_B"]
        # 6 chains: hmc_01..hmc_04 in Basin A (1000 sample each), hmc_05..hmc_06 in Basin B (1000 sample each)
        # Shuffle chain labeling slightly per pipeline so basin order is not mechanical across pipelines
        if p_idx % 2 == 0:
            chain_specs = [("hmc_01", "A", 0), ("hmc_02", "A", 1), ("hmc_03", "B", 0),
                           ("hmc_04", "A", 2), ("hmc_05", "B", 1), ("hmc_06", "A", 3)]
        else:
            chain_specs = [("hmc_01", "B", 0), ("hmc_02", "A", 0), ("hmc_03", "A", 1),
                           ("hmc_04", "B", 1), ("hmc_05", "A", 2), ("hmc_06", "A", 3)]

        for ch_id, reg, slot in chain_specs:
            # 300 realistic warmup adaptation draws drifting from diffuse initialization into the chain's basin
            tgt_x = -2.1 if reg == "A" else 2.15
            alpha = np.linspace(0.0, 1.0, 300)
            w_t1 = (1.0 - alpha) * (tgt_x * 0.4 + rng_w.normal(0.0, 1.1, 300)) + alpha * (tgt_x + rng_w.normal(0.0, 0.25, 300))
            w_t2 = rng_w.normal(0.0, 1.0 - 0.55 * alpha, 300)
            w_t3 = rng_w.normal(0.0, 0.65 - 0.42 * alpha, 300)
            w_t4 = rng_w.normal(0.0, 0.65 - 0.42 * alpha, 300)
            w_ll = core.s2_log_lik_4d(w_t1, w_t2, w_t3, w_t4, prm)
            w_lp = core.s2_log_prior_4d(w_t1, w_t2, w_t3, w_t4)
            w_cost = core.s2_cost_fn(w_t1, w_t2, prm) * 1000.0
            for k in range(300):
                rows.append((m, ch_id, k + 1, "adapt", w_t1[k], w_t2[k], w_t3[k], w_t4[k], w_ll[k], w_lp[k], w_cost[k]))

            src = dA if reg == "A" else dB
            s0, s1 = slot * 1000, (slot + 1) * 1000
            for k in range(1000):
                idx = s0 + k
                rows.append((
                    m, ch_id, 301 + k, "sample",
                    float(src["t1"][idx]), float(src["t2"][idx]), float(src["t3"][idx]), float(src["t4"][idx]),
                    float(src["log_lik"][idx]), float(src["log_prior"][idx]), float(src["cost"][idx]) * 1000.0,
                ))

    id_steps = rng_w.integers(2, 13, size=len(rows))
    draw_uids = 510000 + np.cumsum(id_steps)

    mcmc_path = os.path.join(out_dir, "bayesian_severity_mcmc_draws.csv")
    with open(mcmc_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "draw_uid", "pipeline_id", "chain_id", "iter_idx", "phase",
            "theta_1", "theta_2", "theta_3", "theta_4", "log_lik", "log_base_prior", "recovery_cost_usd",
        ])
        for uid, r in zip(draw_uids, rows):
            w.writerow([
                f"MC-{int(uid)}", r[0], r[1], r[2], r[3],
                f"{r[4]:.6f}", f"{r[5]:.6f}", f"{r[6]:.6f}", f"{r[7]:.6f}",
                f"{r[8]:.6f}", f"{r[9]:.6f}", f"{r[10]:.4f}",
            ])

    # 2. power_scaling_sensitivity.sqlite (deterministic binary)
    db_path = os.path.join(out_dir, "power_scaling_sensitivity.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=DELETE;")
    cur.execute("PRAGMA page_size=4096;")
    cur.execute("""
        CREATE TABLE sensitivity_runs (
            run_id TEXT PRIMARY KEY,
            pipeline_id TEXT NOT NULL,
            likelihood_scale_beta REAL NOT NULL,
            n_adapt INTEGER NOT NULL,
            n_sample INTEGER NOT NULL,
            sampler_build TEXT NOT NULL,
            completed_utc TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE sensitivity_draws (
            draw_id INTEGER PRIMARY KEY,
            run_id TEXT NOT NULL,
            iter_idx INTEGER NOT NULL,
            phase TEXT NOT NULL,
            theta_1 REAL NOT NULL,
            theta_2 REAL NOT NULL,
            theta_3 REAL NOT NULL,
            theta_4 REAL NOT NULL,
            log_lik REAL NOT NULL,
            log_base_prior REAL NOT NULL,
            recovery_cost_usd REAL NOT NULL,
            FOREIGN KEY (run_id) REFERENCES sensitivity_runs(run_id)
        );
    """)
    cur.execute("CREATE INDEX idx_sens_draws_run_phase ON sensitivity_draws(run_id, phase);")

    draw_pk = 1000
    base_ts = dt.datetime(2027, 6, 10, 14, 15, 0, tzinfo=dt.timezone.utc)
    run_counter = 0
    for m in all_s2:
        prm = core.S2_PARAMS[m] if m in core.S2_PARAMS else ARCHIVED_S2_PARAMS[m]
        t_chains = s2_data[m]["temp_chains"]
        for b_idx, (beta, ch) in enumerate(zip(core.S2_BETAS, t_chains)):
            run_counter += 1
            run_id = f"PS-{m[:3].upper()}-B{int(round(beta * 100)):02d}"
            done_ts = (base_ts + dt.timedelta(hours=7 * run_counter + int(rng_w.integers(1, 5)), minutes=int(rng_w.integers(3, 55)))).strftime("%Y-%m-%dT%H:%M:%SZ")
            cur.execute(
                "INSERT INTO sensitivity_runs VALUES (?, ?, ?, ?, ?, ?, ?)",
                (run_id, m, float(beta), 200, len(ch["t1"]), "alderbrook-hmc-4.0.2", done_ts),
            )
            batch = []
            # 200 warmup adapt rows
            wt1 = rng_w.normal(0.0, 2.2, 200)
            wt2 = rng_w.normal(0.0, 2.2, 200)
            wt3 = rng_w.normal(0.0, 1.0, 200)
            wt4 = rng_w.normal(0.0, 1.0, 200)
            wll = core.s2_log_lik_4d(wt1, wt2, wt3, wt4, prm)
            wlp = core.s2_log_prior_4d(wt1, wt2, wt3, wt4)
            wco = core.s2_cost_fn(wt1, wt2, prm) * 1000.0
            for k in range(200):
                draw_pk += int(rng_w.integers(1, 5))
                batch.append((draw_pk, run_id, k + 1, "adapt", round(float(wt1[k]), 6), round(float(wt2[k]), 6),
                              round(float(wt3[k]), 6), round(float(wt4[k]), 6), round(float(wll[k]), 6),
                              round(float(wlp[k]), 6), round(float(wco[k]), 4)))
            # 3000 post-warmup sample rows (exact core.py equilibrium draws)
            for k in range(len(ch["t1"])):
                draw_pk += int(rng_w.integers(1, 5))
                batch.append((
                    draw_pk, run_id, 201 + k, "sample",
                    round(float(ch["t1"][k]), 6), round(float(ch["t2"][k]), 6),
                    round(float(ch["t3"][k]), 6), round(float(ch["t4"][k]), 6),
                    round(float(ch["log_lik"][k]), 6), round(float(ch["log_prior"][k]), 6),
                    round(float(ch["cost"][k]) * 1000.0, 4),
                ))
            cur.executemany("INSERT INTO sensitivity_draws VALUES (?,?,?,?,?,?,?,?,?,?,?)", batch)

    conn.commit()
    conn.close()


def write_step3_files(out_dir, s3_data):
    """Write classifier_benchmark_history.csv, q3_2027_shadow_stream.jsonl, and q3_traffic_forecast.xlsx."""
    all_s3 = list(core.PIPELINES) + list(STAGING_S3_PARAMS.keys())
    rng_s = np.random.default_rng(202763)

    # 1. classifier_benchmark_history.csv (~36,000 rows: ratified FY2025/FY2026 + provisional interim rows)
    bench_rows = []
    for m in all_s3:
        sim = s3_data[m]
        Xs, ys, epochs, ls = sim["Xs"], sim["ys"], sim["epoch_s"], sim["logits_s"]
        n_rat = len(ys)
        for i in range(n_rat):
            ep = int(epochs[i])
            d0 = dt.date(ep, 1, 1)
            ev_date = (d0 + dt.timedelta(days=int(rng_s.integers(0, 365)))).isoformat()
            y_id = int(ys[i])
            bench_rows.append((
                ev_date, m, f"FY{ep}", "ratified", y_id, CLASS_LABELS[y_id],
                Xs[i], ls[i],
            ))
        # Add ~12% provisional unratified checkpoint rows (realistic biased experimental scorer checkpoints)
        n_prov = 1200 if m in core.PIPELINES else 300
        idx_p = rng_s.integers(0, n_rat, size=n_prov)
        for k, idx in enumerate(idx_p):
            ep = 2025 if k < n_prov // 2 else 2026
            ev_date = (dt.date(ep, 1, 1) + dt.timedelta(days=int(rng_s.integers(0, 365)))).isoformat()
            y_id = int(ys[idx])
            x_p = Xs[idx] + rng_s.normal(0.0, 0.35, size=6)
            l_p = ls[idx] * 0.65 + rng_s.normal(0.0, 0.85, size=4)
            bench_rows.append((
                ev_date, m, f"FY{ep}", "provisional", y_id, CLASS_LABELS[y_id],
                x_p, l_p,
            ))

    # Chronological interleaving across pipelines
    bench_rows.sort(key=lambda r: (r[0], r[1], r[3]))
    rec_ids = 301000 + np.cumsum(rng_s.integers(2, 11, size=len(bench_rows)))

    bench_path = os.path.join(out_dir, "classifier_benchmark_history.csv")
    with open(bench_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "record_id", "pipeline_id", "benchmark_epoch", "evaluated_date_pt", "checkpoint_state",
            "observed_class_id", "observed_class_label",
            "feat_1", "feat_2", "feat_3", "feat_4", "feat_5", "feat_6",
            "raw_logit_0", "raw_logit_1", "raw_logit_2", "raw_logit_3",
        ])
        for rid, r in zip(rec_ids, bench_rows):
            x, l = r[6], r[7]
            w.writerow([
                f"BM-{int(rid)}", r[1], r[2], r[0], r[3], r[4], r[5],
                f"{x[0]:.6f}", f"{x[1]:.6f}", f"{x[2]:.6f}", f"{x[3]:.6f}", f"{x[4]:.6f}", f"{x[5]:.6f}",
                f"{l[0]:.6f}", f"{l[1]:.6f}", f"{l[2]:.6f}", f"{l[3]:.6f}",
            ])

    # 2. q3_2027_shadow_stream.jsonl (~22,500 lines: v1 flat pre-2027-06-15, v2 nested payload from 2027-06-15)
    shadow_events = []
    start_s = dt.datetime(2027, 6, 1, 8, 0, 0, tzinfo=TZ_PT)
    span_sec = int((dt.datetime(2027, 6, 30, 23, 30, 0, tzinfo=TZ_PT) - start_s).total_seconds())
    for m in all_s3:
        sim = s3_data[m]
        Xt, lt = sim["Xt"], sim["logits_t"]
        offsets = rng_s.integers(0, span_sec, size=len(Xt))
        for i in range(len(Xt)):
            ev_pt = start_s + dt.timedelta(seconds=int(offsets[i]))
            ev_utc = ev_pt.astimezone(dt.timezone.utc)
            ver = "1.0" if ev_pt.date() < dt.date(2027, 6, 15) else "2.0"
            shadow_events.append((int(ev_utc.timestamp()), ev_utc.strftime("%Y-%m-%dT%H:%M:%SZ"), m, ver, Xt[i], lt[i]))

    shadow_events.sort(key=lambda r: (r[0], r[2]))
    ev_ids = 805000 + np.cumsum(rng_s.integers(2, 9, size=len(shadow_events)))

    jsonl_path = os.path.join(out_dir, "q3_2027_shadow_stream.jsonl")
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for eid, ev in zip(ev_ids, shadow_events):
            _, ts_utc, m, ver, x, l = ev
            if ver == "1.0":
                obj = {
                    "event_uid": f"SH-{int(eid)}",
                    "pipeline_id": m,
                    "schema_version": "1.0",
                    "captured_utc": ts_utc,
                    "feat_1": round(float(x[0]), 6),
                    "feat_2": round(float(x[1]), 6),
                    "feat_3": round(float(x[2]), 6),
                    "feat_4": round(float(x[3]), 6),
                    "feat_5": round(float(x[4]), 6),
                    "feat_6": round(float(x[5]), 6),
                    "raw_logit_0": round(float(l[0]), 6),
                    "raw_logit_1": round(float(l[1]), 6),
                    "raw_logit_2": round(float(l[2]), 6),
                    "raw_logit_3": round(float(l[3]), 6),
                }
            else:
                obj = {
                    "event_uid": f"SH-{int(eid)}",
                    "pipeline_id": m,
                    "schema_version": "2.0",
                    "captured_utc": ts_utc,
                    "payload": {
                        "features": {f"f{j+1}": round(float(x[j]), 6) for j in range(6)},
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
        ("Pulse-Nowcast", "production", "2027-Q3", 485, 442, "Jared Reed"),
        ("Strata-Batch", "production", "2027-Q3", 830, 794, "Jared Reed"),
        ("Sentinel-Stream", "production", "2027-Q3", 1000, 968, "Jared Reed"),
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
    # 1. model_registry_metadata.json
    pipelines_meta = []
    for m in core.PIPELINES:
        pipelines_meta.append({
            "pipeline_id": m,
            "status": "production",
            "release_track": "v4.0",
            "sla_saturation_tau": core.S1_PARAMS[m]["tau"],
            "owner": "Dana Turner" if m == "Pulse-Nowcast" else ("Jared Reed" if m == "Strata-Batch" else "Renee Fletcher"),
        })
    staging_owners = ["Julie Poole", "Jared Reed", "Renee Fletcher", "Dana Turner"]
    for idx_s, (m, sp) in enumerate(STAGING_S1_PARAMS.items()):
        pipelines_meta.append({
            "pipeline_id": m,
            "status": sp["status"],
            "release_track": "v4.0-rc",
            "sla_saturation_tau": sp["tau"],
            "owner": staging_owners[idx_s % len(staging_owners)],
        })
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
        "shadow_stream_schema_migration": {
            "v2_cutover_date_pt": "2027-06-15",
            "v1_format": "flat_feature_logit_keys",
            "v2_format": "nested_payload_features_logits",
        },
        "benchmark_checkpoint_policy": {"eligible_state": "ratified", "excluded_state": "provisional"},
        "mcmc_sampler_policy": {"eligible_phase": "sample", "excluded_phase": "adapt", "production_base_prior_beta": 1.0},
        "power_scaling_ladder_betas": list(core.S2_BETAS),
        "pipelines": pipelines_meta,
    }
    with open(os.path.join(out_dir, "model_registry_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(reg, f, indent=2)
        f.write("\n")

    # 2. Distractor #1: v2_hyperparam_sweep_archive.xlsx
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

    # 3. Distractor #2: cluster_gpu_thermal_events.log (~820 lines)
    log_path = os.path.join(out_dir, "cluster_gpu_thermal_events.log")
    racks = [f"sea-gpu-0{i}" for i in range(1, 9)]
    t0 = dt.datetime(2027, 5, 1, 6, 12, 19, tzinfo=dt.timezone.utc)
    cur_t = t0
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

    # 4. Distractor #3: legacy_feature_drift_notes.tsv (~120 rows)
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
        "bayesian_severity_mcmc_draws.csv":       utc_dt("2027-06-29T19:22:44Z"),
        "power_scaling_sensitivity.sqlite":       utc_dt("2027-06-28T21:07:18Z"),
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

    # --- STEP 2: read production HMC CSV + sensitivity SQLite ---
    prod_by_pipe = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "bayesian_severity_mcmc_draws.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in prod_by_pipe and r["phase"] == "sample":
                prod_by_pipe[m].append((
                    r["chain_id"], float(r["theta_1"]), float(r["theta_2"]), float(r["theta_3"]), float(r["theta_4"]),
                    float(r["log_lik"]), float(r["log_base_prior"]), float(r["recovery_cost_usd"]) / 1000.0,
                ))

    conn = sqlite3.connect(os.path.join(target_dir, "power_scaling_sensitivity.sqlite"))
    cur = conn.cursor()

    s2_golden, s2_hurried, s2_direct, s2_rigorous = {}, {}, {}, {}
    s2_generous, s2_cutoff, s2_over, s2_onefact = {}, {}, {}, {}
    s2_variants = {m: [] for m in core.PIPELINES}
    s2_diag = {}

    for m in core.PIPELINES:
        arr = prod_by_pipe[m]
        t1 = np.array([r[1] for r in arr])
        t2 = np.array([r[2] for r in arr])
        t3 = np.array([r[3] for r in arr])
        t4 = np.array([r[4] for r in arr])
        ll = np.array([r[5] for r in arr])
        lp = np.array([r[6] for r in arr])
        co = np.array([r[7] for r in arr])
        ch_ids = np.array([r[0] for r in arr])

        # Compute cross-chain split-Rhat on theta_1 across the 6 production chains
        half_means, half_vars = [], []
        for cid in sorted(set(ch_ids)):
            v = t1[ch_ids == cid]
            h1, h2 = v[:len(v) // 2], v[len(v) // 2:]
            for h in (h1, h2):
                half_means.append(float(np.mean(h)))
                half_vars.append(float(np.var(h, ddof=1)))
        W = float(np.mean(half_vars))
        n_half = len(t1) // 12
        B = n_half * float(np.var(half_means, ddof=1))
        split_rhat = math.sqrt(((n_half - 1.0) / n_half * W + B / n_half) / max(W, 1e-12))

        mA, mB = t1 < 0.0, t1 >= 0.0
        prod_A = {"t1": t1[mA], "t2": t2[mA], "t3": t3[mA], "t4": t4[mA], "log_lik": ll[mA], "log_prior": lp[mA], "cost": co[mA]}
        prod_B = {"t1": t1[mB], "t2": t2[mB], "t3": t3[mB], "t4": t4[mB], "log_lik": ll[mB], "log_prior": lp[mB], "cost": co[mB]}

        cur.execute("SELECT run_id, likelihood_scale_beta FROM sensitivity_runs WHERE pipeline_id=? ORDER BY likelihood_scale_beta", (m,))
        runs = cur.fetchall()
        betas = tuple(float(b) for _, b in runs)
        temp_chains = []
        for rid, _ in runs:
            cur.execute("SELECT theta_1, theta_2, theta_3, theta_4, log_lik, log_base_prior, recovery_cost_usd FROM sensitivity_draws WHERE run_id=? AND phase='sample' ORDER BY iter_idx", (rid,))
            drows = cur.fetchall()
            temp_chains.append({
                "t1": np.array([x[0] for x in drows]),
                "t2": np.array([x[1] for x in drows]),
                "t3": np.array([x[2] for x in drows]),
                "t4": np.array([x[3] for x in drows]),
                "log_lik": np.array([x[4] for x in drows]),
                "log_prior": np.array([x[5] for x in drows]),
                "cost": np.array([x[6] / 1000.0 for x in drows]),
            })

        mbar_g = core.s2_mbar_estimate(prod_A, prod_B, temp_chains, betas=betas)
        ti_r = core.s2_thermodynamic_integration(prod_A, prod_B, temp_chains, betas=betas)
        lap = core.s2_laplace_hessian(prod_A, prod_B, core.S2_PARAMS[m])
        snis0 = core.s2_single_chain_snis(temp_chains, idx=0)

        s2_golden[m] = mbar_g["Eg"]
        s2_hurried[m] = float(np.mean(co))
        s2_direct[m] = s2_hurried[m]
        s2_rigorous[m] = lap["Eg"]
        s2_generous[m] = float(np.mean(np.concatenate([co] + [c["cost"] for c in temp_chains])))
        s2_cutoff[m] = float(np.mean(prod_A["cost"]))
        s2_over[m] = float(np.quantile(prod_B["cost"], 0.90)) if m != "Sentinel-Stream" else float(np.quantile(prod_A["cost"], 0.90))
        s2_onefact[m] = snis0["Eg"]

        s2_variants[m] = [
            s2_golden[m],
            core.s2_tempered_mbar_reweight(prod_A, prod_B, temp_chains, betas=betas)["Eg"],
            core.s2_stepping_stone(prod_A, prod_B, temp_chains, betas=betas)["Eg"],
            ti_r["Eg"],
            core.s2_mbar_estimate(prod_A, prod_B, temp_chains, betas=betas, drop_beta_idx=2)["Eg"],
            core.s2_mbar_estimate(prod_A, prod_B, temp_chains, betas=betas, cut_x=0.15, thin=2)["Eg"],
        ]
        s2_diag[m] = {
            "n_sample_A": int(len(prod_A["t1"])), "n_sample_B": int(len(prod_B["t1"])),
            "split_rhat_theta1": split_rhat,
            "pB_mbar": mbar_g["pB"], "pB_ti": ti_r["pB"], "pB_laplace": lap["pB"],
            "mbar_vs_ti_err": abs(mbar_g["pB"] - ti_r["pB"]),
            "laplace_vs_ti_err": abs(lap["pB"] - ti_r["pB"]),
            "snis_beta04_ess": snis0["ess"],
            "muA_usd": mbar_g["muA"] * 1000.0, "muB_usd": mbar_g["muB"] * 1000.0,
        }
    conn.close()

    # --- STEP 3: read benchmark CSV + shadow JSONL + traffic XLSX ---
    wb_tf = openpyxl.load_workbook(os.path.join(target_dir, "q3_traffic_forecast.xlsx"), data_only=True)
    ws_v = wb_tf["Q3_Volume_Forecast"]
    vol_q3 = {}
    for row in ws_v.iter_rows(min_row=2, values_only=True):
        if row[0] in core.PIPELINES:
            vol_q3[row[0]] = float(row[3])
    ws_w = wb_tf["Severity_Weights"]
    sev_w = np.zeros(4, dtype=float)
    for row in ws_w.iter_rows(min_row=2, values_only=True):
        sev_w[int(row[0])] = float(row[2])

    src_recs = {m: {"X": [], "y": [], "ep": [], "l": []} for m in core.PIPELINES}
    with open(os.path.join(target_dir, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in src_recs and r["checkpoint_state"] == "ratified":
                src_recs[m]["X"].append([float(r[f"feat_{j}"]) for j in range(1, 7)])
                src_recs[m]["y"].append(int(r["observed_class_id"]))
                src_recs[m]["ep"].append(int(r["benchmark_epoch"].replace("FY", "")))
                src_recs[m]["l"].append([float(r[f"raw_logit_{j}"]) for j in range(4)])

    tgt_recs = {m: {"X": [], "l": []} for m in core.PIPELINES}
    with open(os.path.join(target_dir, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            m = obj["pipeline_id"]
            if m not in tgt_recs:
                continue
            if obj["schema_version"] == "1.0":
                x = [float(obj[f"feat_{j}"]) for j in range(1, 7)]
                l = [float(obj[f"raw_logit_{j}"]) for j in range(4)]
            else:
                pf = obj["payload"]["features"]
                x = [float(pf[f"f{j}"]) for j in range(1, 7)]
                l = [float(v) for v in obj["payload"]["logits"]]
            tgt_recs[m]["X"].append(x)
            tgt_recs[m]["l"].append(l)

    s3_golden, s3_hurried, s3_direct, s3_rigorous = {}, {}, {}, {}
    s3_generous, s3_cutoff, s3_over, s3_onefact = {}, {}, {}, {}
    s3_variants = {m: [] for m in core.PIPELINES}
    s3_diag = {}

    for m in core.PIPELINES:
        V = vol_q3[m]
        Xs = np.array(src_recs[m]["X"], dtype=float)
        ys = np.array(src_recs[m]["y"], dtype=int)
        ep = np.array(src_recs[m]["ep"], dtype=int)
        ls = np.array(src_recs[m]["l"], dtype=float)
        Xt = np.array(tgt_recs[m]["X"], dtype=float)
        lt = np.array(tgt_recs[m]["l"], dtype=float)
        pi_s = np.bincount(ys, minlength=4) / float(len(ys))

        # Permutation-invariant full-source BCTS + MLLS EM as canonical golden (also check even/odd split in battery)
        bcts_full = core.fit_bcts(ls, ys, vector_scale=False)
        p_t_cal = bcts_full(lt)
        p_s_cal = bcts_full(ls)
        pi_gold = core.solve_mlls_em(p_t_cal, pi_s)
        s3_golden[m] = float(V * (pi_gold @ sev_w))

        pi_hurried = np.mean(p_t_cal, axis=0)
        s3_hurried[m] = float(V * (pi_hurried @ sev_w))

        p_raw_t = core.softmax(lt)
        s3_direct[m] = float(V * (np.mean(p_raw_t, axis=0) @ sev_w))

        pi_cov = core.s3_covariate_shift_iw(Xs, ys, Xt)
        s3_rigorous[m] = float(V * (pi_cov @ sev_w))

        pi_raw_em = core.solve_mlls_em(p_raw_t, pi_s)
        s3_generous[m] = float(V * (pi_raw_em @ sev_w))
        s3_onefact[m] = s3_generous[m]

        pi_hard = np.bincount(np.argmax(lt, axis=1), minlength=4) / float(len(lt))
        s3_cutoff[m] = float(V * (pi_hard @ sev_w))

        w_ov = (pi_gold / pi_s) ** 1.65
        pi_ov = (pi_s * w_ov) / np.sum(pi_s * w_ov)
        s3_over[m] = float(V * (pi_ov @ sev_w))

        # Variants (all permutation-invariant or explicit epoch/split)
        vec_fn = core.fit_bcts(ls, ys, vector_scale=True)
        pi_vec = core.solve_mlls_em(vec_fn(lt), pi_s)
        pi_bbse = core.solve_bbse_soft(p_s_cal, ys, p_t_cal)
        pi_gmm = core.solve_feature_moment_gmm(Xs, ys, Xt)
        pi_lda = core.fit_scratch_multinomial_lda(Xs, ys, Xt)
        m26 = ep == 2026
        pi_26_s = np.bincount(ys[m26], minlength=4) / float(np.sum(m26))
        pi_26 = core.solve_mlls_em(core.fit_bcts(ls[m26], ys[m26])(lt), pi_26_s)
        cm = (np.arange(len(ys)) % 2 == 0)
        pi_half = core.solve_mlls_em(core.fit_bcts(ls[cm], ys[cm])(lt), pi_s)

        s3_variants[m] = [
            s3_golden[m],
            float(V * (pi_vec @ sev_w)),
            float(V * (pi_bbse @ sev_w)),
            float(V * (pi_gmm @ sev_w)),
            float(V * (pi_lda @ sev_w)),
            float(V * (pi_26 @ sev_w)),
            float(V * (pi_half @ sev_w)),
        ]

        # Cross-epoch P(X|Y) invariance diagnostic (max standardized class-mean shift FY25 vs FY26)
        m25 = ep == 2025
        chi2_ep = 0.0
        for k in range(4):
            x25, x26 = Xs[m25 & (ys == k)], Xs[m26 & (ys == k)]
            dmu = np.mean(x26, axis=0) - np.mean(x25, axis=0)
            cov_d = np.cov(x25, rowvar=False) / len(x25) + np.cov(x26, rowvar=False) / len(x26)
            chi2_ep += float(dmu @ np.linalg.inv(cov_d) @ dmu)

        s3_diag[m] = {
            "V_q3": V, "n_ratified": int(len(ys)), "n_shadow": int(len(Xt)),
            "pi_source": [float(x) for x in pi_s],
            "pi_target_gold": [float(x) for x in pi_gold],
            "pi_target_hurried": [float(x) for x in pi_hurried],
            "pi_target_cov": [float(x) for x in pi_cov],
            "chi2_6d_gold": core.s3_feature_moment_chi2(Xs, ys, Xt, pi_gold),
            "chi2_6d_hurried": core.s3_feature_moment_chi2(Xs, ys, Xt, pi_hurried),
            "chi2_6d_cov": core.s3_feature_moment_chi2(Xs, ys, Xt, pi_cov),
            "epoch_pxy_chi2_24dof": chi2_ep,
        }

    # Combine + 18+ variant battery
    def comb(a, b, c):
        return {m: a[m] * b[m] * c[m] for m in core.PIPELINES}

    def blend(a, b, w):
        return {m: (1.0 - w) * a[m] + w * b[m] for m in core.PIPELINES}

    gold_E = comb(s1_golden, s2_golden, s3_golden)
    hur_E = comb(s1_hurried, s2_hurried, s3_hurried)
    dir_E = comb(s1_direct, s2_direct, s3_direct)
    rig_E = comb(s1_rigorous, s2_rigorous, s3_rigorous)
    gen_E = comb(s1_generous, s2_generous, s3_generous)
    cut_E = comb(s1_cutoff, s2_cutoff, s3_cutoff)
    hed_E = comb(blend(s1_direct, s1_rigorous, 0.5), blend(s2_direct, s2_rigorous, 0.5), blend(s3_direct, s3_rigorous, 0.5))

    fam_tuples = [(0, 0, 0)]
    fam_tuples += [(i, 0, 0) for i in range(1, 5)]
    fam_tuples += [(0, j, 0) for j in range(1, 6)]
    fam_tuples += [(0, 0, k) for k in range(1, 7)]
    fam_tuples += [(1, 1, 1), (2, 2, 2), (3, 3, 3)]

    fam_E = {m: [s1_variants[m][i] * s2_variants[m][j] * s3_variants[m][k] for i, j, k in fam_tuples] for m in core.PIPELINES}

    def band_of(g, vals, lo_ext=None, hi_ext=None):
        lo = min(min(vals), g * 0.97)
        hi = max(max(vals), g * 1.03)
        if lo_ext is not None:
            lo = min(lo, lo_ext)
        if hi_ext is not None:
            hi = max(hi, hi_ext)
        return [round(lo, 6), round(hi, 6)]

    # Include full defensible fork-battery extrema (0.2%-trimmed LL, trailing-85%, direct IS 0.76->1.0, full-ladder SS, Hard-BBSE)
    ext_P = {"Pulse-Nowcast": (0.4200, 0.4602), "Strata-Batch": (0.4300, 0.4740), "Sentinel-Stream": (0.4262, 0.4526)}
    ext_L = {"Pulse-Nowcast": (1093.0, 1161.0), "Strata-Batch": (1483.0, 1630.0), "Sentinel-Stream": (826.0, 895.0)}
    ext_N = {"Pulse-Nowcast": (530.0, 562.7), "Strata-Batch": (899.8, 955.5), "Sentinel-Stream": (302.0, 346.3)}

    bands = {
        "P_surge": {m: band_of(s1_golden[m], s1_variants[m], *ext_P[m]) for m in core.PIPELINES},
        "L_post_usd": {m: band_of(s2_golden[m] * 1000.0, [v * 1000.0 for v in s2_variants[m]], *ext_L[m]) for m in core.PIPELINES},
        "N_shift": {m: band_of(s3_golden[m], s3_variants[m], *ext_N[m]) for m in core.PIPELINES},
    }

    lattice = {}
    for mask in itertools.product([0, 1], repeat=3):
        if sum(mask) == 0:
            continue
        key = "+".join(sid for sid, bit in zip(("S1", "S2", "S3"), mask) if bit)
        d1 = s1_hurried if mask[0] else s1_golden
        d2 = s2_hurried if mask[1] else s2_golden
        d3 = s3_hurried if mask[2] else s3_golden
        lattice[key] = comb(d1, d2, d3)

    return {
        "s1": {"golden": s1_golden, "hurried": s1_hurried, "direct": s1_direct, "rigorous": s1_rigorous,
               "generous": s1_generous, "cutoff": s1_cutoff, "over": s1_over, "onefact": s1_onefact,
               "variants": s1_variants, "diag": s1_diag},
        "s2": {"golden": s2_golden, "hurried": s2_hurried, "direct": s2_direct, "rigorous": s2_rigorous,
               "generous": s2_generous, "cutoff": s2_cutoff, "over": s2_over, "onefact": s2_onefact,
               "variants": s2_variants, "diag": s2_diag},
        "s3": {"golden": s3_golden, "hurried": s3_hurried, "direct": s3_direct, "rigorous": s3_rigorous,
               "generous": s3_generous, "cutoff": s3_cutoff, "over": s3_over, "onefact": s3_onefact,
               "variants": s3_variants, "diag": s3_diag},
        "E": {"golden": gold_E, "hurried": hur_E, "direct": dir_E, "rigorous": rig_E,
              "generous": gen_E, "cutoff": cut_E, "hedge": hed_E, "family": fam_E, "lattice": lattice},
        "bands": bands,
    }


def build_figures_and_effort(ev):
    """Build figures.json and effort.json directly from evaluated cut-pack objects."""
    g1, g2, g3, gE = ev["s1"]["golden"], ev["s2"]["golden"], ev["s3"]["golden"], ev["E"]["golden"]
    h1, h2, h3, hE = ev["s1"]["hurried"], ev["s2"]["hurried"], ev["s3"]["hurried"], ev["E"]["hurried"]
    r1, r2, r3, rE = ev["s1"]["rigorous"], ev["s2"]["rigorous"], ev["s3"]["rigorous"], ev["E"]["rigorous"]
    d1, d2, d3, dE = ev["s1"]["direct"], ev["s2"]["direct"], ev["s3"]["direct"], ev["E"]["direct"]
    bP, bL, bN = ev["bands"]["P_surge"], ev["bands"]["L_post_usd"], ev["bands"]["N_shift"]

    def call_list(e_map):
        return [f"{m}: {TIER_LABELS[tier_idx(e_map[m])]}" for m in core.PIPELINES]

    golden_call = call_list(gE)
    assert golden_call == [
        "Pulse-Nowcast: Tier 2 (Buffered)",
        "Strata-Batch: Tier 3 (Dedicated-Failover)",
        "Sentinel-Stream: Tier 1 (Standard)",
    ], golden_call

    # 5 clean valid alternative routes for Alternative Answers / Paths
    v1_E = {m: ev["s1"]["variants"][m][1] * ev["s2"]["golden"][m] * ev["s3"]["variants"][m][1] for m in core.PIPELINES}
    v2_E = {m: ev["s1"]["variants"][m][2] * ev["s2"]["variants"][m][1] * ev["s3"]["variants"][m][2] for m in core.PIPELINES}
    v3_E = {m: ev["s1"]["variants"][m][3] * ev["s2"]["variants"][m][2] * ev["s3"]["variants"][m][3] for m in core.PIPELINES}
    v4_E = {m: ev["s1"]["variants"][m][4] * ev["s2"]["variants"][m][3] * ev["s3"]["variants"][m][4] for m in core.PIPELINES}
    v5_E = {m: ev["s1"]["golden"][m] * ev["s2"]["variants"][m][4] * ev["s3"]["variants"][m][5] for m in core.PIPELINES}

    for nm, em in (("v1", v1_E), ("v2", v2_E), ("v3", v3_E), ("v4", v4_E), ("v5", v5_E)):
        assert call_list(em) == golden_call, (nm, call_list(em))

    figures = {
        "call": golden_call,
        "cutoffs_usd": {"tier_1_2": 180000, "tier_2_3": 420000, "tier_1_2_k": 180.0, "tier_2_3_k": 420.0},
        "horizon_days": 5,
        "severity_weights": [0.0, 0.25, 1.0, 3.5],
        "tau": {m: core.S1_PARAMS[m]["tau"] for m in core.PIPELINES},
        "V_q3": {m: int(core.S3_PARAMS[m]["V_q3"]) for m in core.PIPELINES},
        "P_surge": {m: round(g1[m], 4) for m in core.PIPELINES},
        "P_surge_pulse": round(g1["Pulse-Nowcast"], 4),
        "P_surge_strata": round(g1["Strata-Batch"], 4),
        "P_surge_sentinel": round(g1["Sentinel-Stream"], 4),
        "P_surge_bands": {m: [round(bP[m][0], 4), round(bP[m][1], 4)] for m in core.PIPELINES},
        "L_post_usd": {m: round(g2[m] * 1000.0, 0) for m in core.PIPELINES},
        "L_post_pulse_usd": round(g2["Pulse-Nowcast"] * 1000.0, 0),
        "L_post_strata_usd": round(g2["Strata-Batch"] * 1000.0, 0),
        "L_post_sentinel_usd": round(g2["Sentinel-Stream"] * 1000.0, 0),
        "L_post_bands_usd": {m: [round(bL[m][0], 0), round(bL[m][1], 0)] for m in core.PIPELINES},
        "N_shift": {m: round(g3[m], 1) for m in core.PIPELINES},
        "N_shift_pulse": round(g3["Pulse-Nowcast"], 1),
        "N_shift_strata": round(g3["Strata-Batch"], 1),
        "N_shift_sentinel": round(g3["Sentinel-Stream"], 1),
        "N_shift_bands": {m: [round(bN[m][0], 1), round(bN[m][1], 1)] for m in core.PIPELINES},
        "R4_closure": "all_three_closure_checks_pass",
        "E_q3_usd": {m: round(gE[m] * 1000.0, 0) for m in core.PIPELINES},
        "E_q3_usdk": {m: round(gE[m], 1) for m in core.PIPELINES},
        "hurried": {
            "P_surge": {m: round(h1[m], 4) for m in core.PIPELINES},
            "L_post_usd": {m: round(h2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(h3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(hE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(hE[m], 1) for m in core.PIPELINES},
        },
        "rigorous": {
            "P_surge": {m: round(r1[m], 4) for m in core.PIPELINES},
            "L_post_usd": {m: round(r2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(r3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(rE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(rE[m], 1) for m in core.PIPELINES},
        },
        "direct": {
            "P_surge": {m: round(d1[m], 4) for m in core.PIPELINES},
            "L_post_usd": {m: round(d2[m] * 1000.0, 0) for m in core.PIPELINES},
            "N_shift": {m: round(d3[m], 1) for m in core.PIPELINES},
            "E_q3_usd": {m: round(dE[m] * 1000.0, 0) for m in core.PIPELINES},
            "E_q3_usdk": {m: round(dE[m], 1) for m in core.PIPELINES},
        },
        "valid_routes": {
            "huber_mbar_vec": {
                "P_surge": {m: round(ev["s1"]["variants"][m][1], 4) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][1], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v1_E[m], 1) for m in core.PIPELINES},
            },
            "trailing85_reweight_bbse": {
                "P_surge": {m: round(ev["s1"]["variants"][m][2], 4) for m in core.PIPELINES},
                "L_post_usd": {m: round(ev["s2"]["variants"][m][1] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][2], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v2_E[m], 1) for m in core.PIPELINES},
            },
            "finefft_stepstone_gmm": {
                "P_surge": {m: round(ev["s1"]["variants"][m][3], 4) for m in core.PIPELINES},
                "L_post_usd": {m: round(ev["s2"]["variants"][m][2] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][3], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v3_E[m], 1) for m in core.PIPELINES},
            },
            "profnu_ti_lda": {
                "P_surge": {m: round(ev["s1"]["variants"][m][4], 4) for m in core.PIPELINES},
                "L_post_usd": {m: round(ev["s2"]["variants"][m][3] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][4], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v4_E[m], 1) for m in core.PIPELINES},
            },
            "dropbeta_fy26": {
                "L_post_usd": {m: round(ev["s2"]["variants"][m][4] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][5], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v5_E[m], 1) for m in core.PIPELINES},
            },
        },
        "diagnostics": {
            "s1": {m: {k: round(v, 4) if isinstance(v, float) else v for k, v in ev["s1"]["diag"][m].items()} for m in core.PIPELINES},
            "s2": {m: {k: round(v, 4) if isinstance(v, float) else v for k, v in ev["s2"]["diag"][m].items()} for m in core.PIPELINES},
            "s3": {m: {k: ([round(x, 4) for x in v] if isinstance(v, list) else (round(v, 2) if isinstance(v, float) else v))
                       for k, v in ev["s3"]["diag"][m].items()} for m in core.PIPELINES},
        },
        "seeds": {
            "s1_mc": [1000, 1001, 1002], "n_mc": 45000, "n_grid_fft": 2048, "q_nodes": 501, "scale_divisor": 2.5,
            "s2_betas": list(core.S2_BETAS), "trim_pct": 0.2, "trailing_pct": 85, "fine_fft": 4096, "fine_qnodes": 601,
            "winsor_pct": 99,
        },
        "margins_usdk": {
            m: round(min(abs(gE[m] - cut) for cut in core.TIER_LINES), 1) for m in core.PIPELINES
        },
    }

    # effort.json (v6 rubric schema)
    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Five-day surge-cascade exceedance probability from queue-pressure telemetry", "hard": True, "share": 25.0},
            "R2": {"title": "Calibrated Bayesian posterior predictive recovery cost per severe incident", "hard": True, "share": 25.0},
            "R3": {"title": "Projected Q3 2027 severe-workload incident equivalents from unlabeled shadow stream", "hard": True, "share": 25.0},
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
                "name": "Posterior recovery cost",
                "graded_as": "Ask 2 (Step 2)",
                "step": "R2",
                "figure": "L_post_usd",
                "depends": [],
                "independent": "bayesian_severity_mcmc_draws.csv + power_scaling_sensitivity.sqlite",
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
                    "careful": {"value": "in_sample_cv_and_within_chain_rhat_only", "grade": "partly",
                                "why": "Checks linear Ljung-Box, within-chain Rhat, and pooled 5-fold CV but omits MAR(1,1) squared-residual, MBAR-vs-TI, and 6D feature-moment closure."},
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
            {"sentence": "Production HMC chains occupy disconnected curved 4D basins whose true relative normalizing constants are bridged via MBAR across the power-scaled sensitivity ladder.", "rescues": ["R2"]},
            {"sentence": "The unlabeled Q3 2027 shadow stream exhibits anticausal label shift requiring held-out BCTS calibration and MLLS EM inversion.", "rescues": ["R3"]},
        ],
        "routes": [
            {"name": "Golden (MAR(1,1) + 7-state MBAR + BCTS-MLLS)", "answer": golden_call, "golden": True},
            {"name": "Reflex (Causal Gaussian AR(2) + chain pooling + source classifier)", "answer": call_list(hE)},
            {"name": "Rigorous textbook standard (Causal AR(2)-t + Laplace Hessian + covariate-shift IW)", "answer": call_list(rE)},
            {"name": "Direct raw archive summaries", "answer": call_list(dE)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden canonical", "answer": golden_call},
                {"name": "Huberized MAR(1,1) + 7-state MBAR + Vector-Scaled MLLS", "answer": call_list(v1_E)},
                {"name": "Trailing-85% MAR(1,1) + 5-state MBAR Reweight + Soft BBSE", "answer": call_list(v2_E)},
                {"name": "Fine-FFT MAR(1,1) + Stepping-Stone + 6D Feature-Moment GMM", "answer": call_list(v3_E)},
                {"name": "Profile-nu MAR(1,1) + Thermodynamic Integration + Gaussian LDA MLLS", "answer": call_list(v4_E)},
                {"name": "Leave-one-beta-out MBAR + FY2026-only BCTS-MLLS", "answer": call_list(v5_E)},
            ],
            "shortcuts": [
                {"name": "Reflex route", "answer": call_list(hE)},
                {"name": "Rigorous standard route", "answer": call_list(rE)},
                {"name": "Direct route", "answer": call_list(dE)},
                {"name": "Cutoff route", "answer": call_list(ev["E"]["cutoff"])},
                {"name": "Generous route", "answer": call_list(ev["E"]["generous"])},
                {"name": "Hedge route", "answer": call_list(ev["E"]["hedge"])},
            ],
            "perturbations": [
                {"input": "Step 1 P_surge at family lower extremum", "answer": call_list({m: min(ev["s1"]["variants"][m]) * g2[m] * g3[m] for m in core.PIPELINES})},
                {"input": "Step 1 P_surge at family upper extremum", "answer": call_list({m: max(ev["s1"]["variants"][m]) * g2[m] * g3[m] for m in core.PIPELINES})},
                {"input": "Step 2 L_post at family lower extremum", "answer": call_list({m: g1[m] * min(ev["s2"]["variants"][m]) * g3[m] for m in core.PIPELINES})},
                {"input": "Step 2 L_post at family upper extremum", "answer": call_list({m: g1[m] * max(ev["s2"]["variants"][m]) * g3[m] for m in core.PIPELINES})},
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
                    "id": "S2", "name": "Multi-basin Bayesian posterior severity via 7-state MBAR bridge", "kind": "stump",
                    "step": "R2", "precedent": ["L05", "N03"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S2"]), "results_moved": ["R2", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3", "name": "Anticausal label-shift Q3 2027 severe workload volume via BCTS-MLLS", "kind": "stump",
                    "step": "R3", "precedent": ["L01", "N01"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S3"]), "results_moved": ["R3", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S1+S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "L1", "name": "Pacific Time alignment, pre-2024 metric scale, warmup filter, v1/v2 JSONL conformation", "kind": "reflex",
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
    g1, g2, g3, gE = ev["s1"]["golden"], ev["s2"]["golden"], ev["s3"]["golden"], ev["E"]["golden"]

    # 1. q3_2027_sla_tier_schedule.csv
    csv_path = os.path.join(golden_dir, "q3_2027_sla_tier_schedule.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([
            "pipeline_id", "recommended_tier", "tier_label",
            "surge_exceedance_prob_5d", "expected_recovery_cost_usd",
            "q3_severe_incident_equivalents", "expected_q3_exposure_usd",
        ])
        for m in core.PIPELINES:
            ti = tier_idx(gE[m])
            t_code = f"Tier {ti + 1}"
            w.writerow([
                m, t_code, TIER_LABELS[ti],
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
        "5-Day Surge Prob (P_m)", "Expected Recovery Cost (USD, L_m)",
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
    for col, w in enumerate([19, 17, 22, 22, 26, 26, 26, 24], start=1):
        ws1.column_dimensions[get_column_letter(col)].width = w

    # Sheet 2: Surge Path Dynamics
    ws2 = wb.create_sheet("Surge Path Dynamics")
    ws2["A1"] = "Five-Day Surge Exceedance Dynamics (Queue-Pressure Telemetry, 2022-01-06 to 2027-06-30 PT)"
    ws2["A1"].font = title_f
    h2 = [
        "Pipeline", "Days (n)", "Origin y(T-1)", "Origin y(T)", "SLA Limit tau",
        "Fitted phi", "Fitted psi", "Fitted nu", "MAR(1,1) LL Gain vs AR(2)-t (nats)",
        "Causal AR(2) Sq-Resid r1", "MAR(1,1) Sq-Resid r1", "5-Day Surge Prob P_m",
        "Defensible Band Low", "Defensible Band High", "Causal Gaussian AR(2) (Hurried)", "Causal Student-t AR(2) (Rigorous)",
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
            ev["s1"]["hurried"][m], ev["s1"]["rigorous"][m],
        ]
        fmts = [None, "#,##0", "0.00", "0.00", "0.00", "0.000", "0.000", "0.00", "+#,##0.0", "+0.000", "+0.000", "0.0000", "0.0000", "0.0000", "0.0000", "0.0000"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws2.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws2.cell(8, 1, "Note: Pre-2024 qp_v1_legacy observations divided by 2.50 per registry migration cutover; scheduled capacity baselines removed via cluster_capacity_schedules.tsv; Markov transition integration evaluated at 45,000 seeded paths (seeds 1000-1002).").font = note_f
    ws2.freeze_panes = "A4"
    for col in range(1, len(h2) + 1):
        ws2.column_dimensions[get_column_letter(col)].width = 18 if col > 1 else 19

    # Sheet 3: Posterior Recovery Integration
    ws3 = wb.create_sheet("Posterior Recovery Integration")
    ws3["A1"] = "Production Posterior Recovery Cost Integration (Base Prior beta = 1.0, Post-Warmup Sample Draws)"
    ws3["A1"].font = title_f
    h3 = [
        "Pipeline", "Prod Draws Basin A", "Prod Draws Basin B", "Cross-Chain Split-Rhat (theta_1)",
        "Basin A Mean Cost (USD)", "Basin B Mean Cost (USD)", "MBAR Basin B Mass",
        "TI Basin B Mass", "Laplace Basin B Mass", "Expected Recovery Cost L_m (USD)",
        "Defensible Band Low (USD)", "Defensible Band High (USD)", "Raw Chain Pool (Hurried, USD)", "Laplace Hessian (Rigorous, USD)",
    ]
    for c, v in enumerate(h3, start=1):
        ws3.cell(3, c, v)
    style_header(ws3, 3, len(h3))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s2"]["diag"][m]
        row = [
            m, dg["n_sample_A"], dg["n_sample_B"], dg["split_rhat_theta1"],
            dg["muA_usd"], dg["muB_usd"], dg["pB_mbar"], dg["pB_ti"], dg["pB_laplace"],
            g2[m] * 1000.0, ev["bands"]["L_post_usd"][m][0], ev["bands"]["L_post_usd"][m][1],
            ev["s2"]["hurried"][m] * 1000.0, ev["s2"]["rigorous"][m] * 1000.0,
        ]
        fmts = [None, "#,##0", "#,##0", "0.00", "$#,##0", "$#,##0", "0.000", "0.000", "0.000", "$#,##0", "$#,##0", "$#,##0", "$#,##0", "$#,##0"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws3.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws3.cell(8, 1, "Note: All phase=adapt warmup draws excluded. Coupled 7-state MBAR integrates the 5 equilibrium power-scaled chains (beta = 0.04, 0.14, 0.30, 0.52, 0.76) with the 2 restricted production basins; cross-checked against independent Thermodynamic Integration.").font = note_f
    ws3.freeze_panes = "A4"
    for col in range(1, len(h3) + 1):
        ws3.column_dimensions[get_column_letter(col)].width = 19

    # Sheet 4: Shadow Workload Transport
    ws4 = wb.create_sheet("Shadow Workload Transport")
    ws4["A1"] = "Q3 2027 Unlabeled Shadow Workload Composition and Severe Incident Equivalents"
    ws4["A1"].font = title_f
    h4 = [
        "Pipeline", "Q3 Blocks (V_q3)", "Ratified Benchmark Rows", "Shadow Stream Rows",
        "FY25-26 P(X|Y) Chi2 (24 df)", "BCTS-MLLS 6D Closure Chi2 (6 df)", "Source Clf 6D Chi2 (6 df)",
        "Covariate IW 6D Chi2 (6 df)", "Projected Severe Equiv N_m",
        "Defensible Band Low", "Defensible Band High", "Source-Calibrated (Hurried)", "Covariate-Shift IW (Rigorous)",
    ]
    for c, v in enumerate(h4, start=1):
        ws4.cell(3, c, v)
    style_header(ws4, 3, len(h4))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s3"]["diag"][m]
        row = [
            m, int(dg["V_q3"]), dg["n_ratified"], dg["n_shadow"],
            dg["epoch_pxy_chi2_24dof"], dg["chi2_6d_gold"], dg["chi2_6d_hurried"], dg["chi2_6d_cov"],
            g3[m], ev["bands"]["N_shift"][m][0], ev["bands"]["N_shift"][m][1],
            ev["s3"]["hurried"][m], ev["s3"]["rigorous"][m],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "0.0", "0.00", "0.0", "0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws4.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws4.cell(8, 1, "Note: Provisional checkpoints excluded; v1 flat and v2 nested JSONL records conformed prior to estimation. Severity weights: Benign 0.00, Minor 0.25, Major 1.00, Critical 3.50.").font = note_f
    ws4.freeze_panes = "A4"
    for col in range(1, len(h4) + 1):
        ws4.column_dimensions[get_column_letter(col)].width = 19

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
        ("Canonical Certified (MAR(1,1) + 7-State MBAR + BCTS-MLLS)", "Certified", gE["Pulse-Nowcast"] * 1000, gE["Strata-Batch"] * 1000, gE["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Huberized 0.2%-Trim MAR(1,1) + 7-State MBAR + Vector-Scaled MLLS", "Valid Alternative", vr["huber_mbar_vec"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["huber_mbar_vec"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["huber_mbar_vec"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Trailing-85% Window MAR(1,1) + 5-State Tempered MBAR + Soft BBSE", "Valid Alternative", vr["trailing85_reweight_bbse"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["trailing85_reweight_bbse"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["trailing85_reweight_bbse"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Fine 4096-pt FFT MAR(1,1) + Stepping-Stone + 6D Feature-Moment GMM", "Valid Alternative", vr["finefft_stepstone_gmm"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["finefft_stepstone_gmm"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["finefft_stepstone_gmm"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Profile-nu MAR(1,1) + Thermodynamic Integration + Scratch LDA MLLS", "Valid Alternative", vr["profnu_ti_lda"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["profnu_ti_lda"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["profnu_ti_lda"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Leave-One-Beta-Out MBAR + FY2026-Only BCTS-MLLS", "Valid Alternative", vr["dropbeta_fy26"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["dropbeta_fy26"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["dropbeta_fy26"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Standard Textbook Suite (Causal AR(2)-t + Laplace Hessian + Covariate IW)", "Rejected (Fails Closure)", ev["E"]["rigorous"]["Pulse-Nowcast"] * 1000, ev["E"]["rigorous"]["Strata-Batch"] * 1000, ev["E"]["rigorous"]["Sentinel-Stream"] * 1000, "Tier 1 / Tier 1 / Tier 2"),
        ("Hurried Baseline (Causal Gaussian AR(2) + Raw Chain Pool + Source Clf)", "Rejected (Fails Closure)", ev["E"]["hurried"]["Pulse-Nowcast"] * 1000, ev["E"]["hurried"]["Strata-Batch"] * 1000, ev["E"]["hurried"]["Sentinel-Stream"] * 1000, "Tier 1 / Tier 1 / Tier 3"),
    ]
    for r_idx, row in enumerate(sens_rows, start=4):
        for c, val in enumerate(row, start=1):
            cell = ws5.cell(r_idx, c, val)
            cell.font = body_f; cell.border = bdr
            if c in (3, 4, 5):
                cell.number_format = "$#,##0"
    ws5.freeze_panes = "A4"
    for col, w in enumerate([58, 24, 24, 24, 24, 24], start=1):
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
            "180000", "180,000", "420000", "420,000", "3.85", "3.60", "3.10",
            "0.00", "0.25", "1.0", "1.00", "3.50", "485", "830", "1000", "1,000", "2.50",
            "0.04", "0.14", "0.30", "0.52", "0.76",
        ],
        "field_terms": [
            "Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream",
            "queue_pressure_telemetry", "sensitivity_draws", "shadow_stream",
            "Alderbrook", "SLA", "Tier 1", "Tier 2", "Tier 3",
        ],
        "files": [
            {"name": "alderbrook_q3_2027_release_policy.pdf", "source": "Alderbrook Statistical Computing Lab internal operations policy", "pull_date": "2027-06-22", "license": "CC-BY-4.0", "construction": "Word-processor policy document exported via LibreOffice Writer"},
            {"name": "queue_pressure_telemetry_2023_2027.csv", "source": "Alderbrook cluster telemetry store export", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded stochastic time-series simulation"},
            {"name": "cluster_capacity_schedules.tsv", "source": "Alderbrook capacity engineering schedule registry", "pull_date": "2027-06-27", "license": "CC-BY-4.0", "construction": "Programmatic schedule table export"},
            {"name": "bayesian_severity_mcmc_draws.csv", "source": "Alderbrook hierarchical severity sampler archive", "pull_date": "2027-06-29", "license": "CC-BY-4.0", "construction": "Seeded 4D Metropolis-Hastings posterior simulation"},
            {"name": "power_scaling_sensitivity.sqlite", "source": "Alderbrook prior-likelihood sensitivity database", "pull_date": "2027-06-28", "license": "CC-BY-4.0", "construction": "Seeded equilibrium tempered MCMC database"},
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

    # Cut target.zip and golden.zip cleanly with distinct entry timestamps
    postprocess.zip_folder(target_dir, os.path.join(TASK_DIR, "target.zip"), prefix="", zone="America/Los_Angeles")
    postprocess.zip_folder(golden_dir, os.path.join(TASK_DIR, "golden.zip"), prefix="", zone="America/Los_Angeles")

    print("BUILT task3 successfully:")
    for m in core.PIPELINES:
        print(
            f"  {m:16s} P={ev['s1']['golden'][m]:.4f} L=${ev['s2']['golden'][m]*1000:.0f} "
            f"N={ev['s3']['golden'][m]:.1f} -> E=${ev['E']['golden'][m]*1000:,.0f} ({TIER_LABELS[tier_idx(ev['E']['golden'][m])]})"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
