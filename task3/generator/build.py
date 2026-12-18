#!/usr/bin/env python3
"""task3/generator/build.py -- Architecture 3 (v3) deterministic pack, golden, figures.json, effort.json, and zip builder.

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
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from scipy import stats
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

# 2 archived + 5 staging pipelines in Step 1 (all genuine MAR(1,1) so R5 footprint holds across all units)
NONPROD_S1_PARAMS = {
    "Flux-Legacy":   {"status": "archived", "phi": 0.34, "psi": 0.71, "sigma": 0.51, "nu": 2.80, "tau": 3.70, "base": 11.4},
    "Prism-Stage":   {"status": "archived", "phi": 0.52, "psi": 0.62, "sigma": 0.44, "nu": 2.90, "tau": 3.45, "base": 14.2},
    "Canary-Edge":   {"status": "staging",  "phi": 0.28, "psi": 0.74, "sigma": 0.55, "nu": 2.70, "tau": 3.90, "base": 16.8},
    "Drift-Replay":  {"status": "staging",  "phi": 0.61, "psi": 0.49, "sigma": 0.62, "nu": 2.85, "tau": 3.55, "base": 10.6},
    "Atlas-Grid":    {"status": "staging",  "phi": 0.41, "psi": 0.66, "sigma": 0.49, "nu": 2.75, "tau": 3.65, "base": 13.1},
    "Kestrel-Queue": {"status": "staging",  "phi": 0.30, "psi": 0.73, "sigma": 0.53, "nu": 2.68, "tau": 3.80, "base": 15.5},
    "Vortex-Ingest": {"status": "staging",  "phi": 0.57, "psi": 0.54, "sigma": 0.59, "nu": 2.95, "tau": 3.40, "base": 12.7},
}
PROD_BASE_LEVELS = {"Pulse-Nowcast": 12.8, "Strata-Batch": 15.4, "Sentinel-Stream": 10.9}
PIPE_STEP_SCALE = {
    "Pulse-Nowcast": 1.04, "Strata-Batch": 0.96, "Sentinel-Stream": 1.12,
    "Flux-Legacy": 0.88, "Prism-Stage": 1.07, "Canary-Edge": 0.91,
    "Drift-Replay": 1.15, "Atlas-Grid": 0.83, "Kestrel-Queue": 1.02, "Vortex-Ingest": 0.94,
}
# Sub-4e-4 realistic jitter on the final 2 origin days so no artificial .xx0000 trailing zeros appear
ORIGIN_JITTER = {
    "Pulse-Nowcast": (0.000317, -0.000284),
    "Strata-Batch": (-0.000241, 0.000358),
    "Sentinel-Stream": (0.000293, -0.000312),
}

# 2 archived pipelines in Step 2 (genuine 64D traceless indefinite CVS so R5 footprint holds outside production)
ARCHIVED_S2_PARAMS = {
    "Flux-Legacy": {
        "mu0": 16.80, "b_scale": 2.55, "s0": 1.74, "gam": 0.90, "kap": 0.44,
        "d": 17.05, "zl_mean": 0.04, "zp_tgt": 1.85, "zm_tgt": 0.25,
        "dir_seed": 4151, "q3_seed": 4251, "n_inc": 3120, "n_rev": 164, "n_draft": 96,
    },
    "Prism-Stage": {
        "mu0": 17.40, "b_scale": 2.90, "s0": 1.82, "gam": 0.92, "kap": 0.44,
        "d": 17.55, "zl_mean": 0.07, "zp_tgt": 0.24, "zm_tgt": 1.88,
        "dir_seed": 4152, "q3_seed": 4252, "n_inc": 2840, "n_rev": 148, "n_draft": 108,
    },
}
PROD_S2_EXTRA_COUNTS = {
    "Pulse-Nowcast":   {"n_rev": 482, "n_draft": 118},
    "Strata-Batch":    {"n_rev": 519, "n_draft": 127},
    "Sentinel-Stream": {"n_rev": 496, "n_draft": 114},
}

# 1 archived pipeline in Step 3 (genuine heteroscedastic-V_spu + decoupled-target 8D DGP for R5 footprint)
ARCHIVED_S3_PARAMS = {
    "Flux-Legacy": {
        "pi_envs": [
            np.array([0.56, 0.24, 0.14, 0.06]),
            np.array([0.53, 0.25, 0.15, 0.07]),
            np.array([0.50, 0.25, 0.16, 0.09]),
            np.array([0.48, 0.25, 0.17, 0.10]),
            np.array([0.45, 0.25, 0.19, 0.11]),
            np.array([0.43, 0.25, 0.20, 0.12]),
        ],
        "pi_2027": np.array([0.33, 0.23, 0.25, 0.19]),
        "V_q3": 360.0, "q_seed": 3199, "sep_inv": 1.46, "sep_spu": 1.36,
        "temp": 0.41, "logit_bias": np.array([0.36, 0.08, -0.18, -0.44]),
        "cloud_w": 0.88,
        "cloud_c1": np.array([-2.40, -0.95, 0.65, -0.55]),
        "cloud_c2": np.array([+0.30, +1.45, -1.10, +0.85]),
        "cloud_sd": 1.38, "c1_stretch": 1.0,
    },
}
PROD_S3_PROV_COUNTS = {
    "Pulse-Nowcast": 1480,
    "Strata-Batch": 1560,
    "Sentinel-Stream": 1510,
    "Flux-Legacy": 490,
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


def simulate_archived_s2(prm, rng):
    """Simulate an archived pipeline under the identical 64D traceless indefinite CVS DGP with custom sample size."""
    p = core.S2_P
    n = prm["n_inc"]
    n_q3 = core.S2_NQ3
    b_lin, vp, vm = core.s2_dense_directions(p, prm["dir_seed"])
    X = rng.standard_normal((n, p))
    sig = core.s2_true_sigma(X, vp, vm, prm)
    C = prm["mu0"] + prm["b_scale"] * (X @ b_lin) + sig * rng.standard_normal(n)

    rq = np.random.default_rng(prm["q3_seed"])
    Xq = rq.standard_normal((n_q3, p))
    for vec, target, sd_t, sym in (
        (b_lin, prm["zl_mean"], 0.25, False),
        (vp, prm["zp_tgt"], 0.30, True),
        (vm, prm["zm_tgt"], 0.30, True),
    ):
        cur = Xq @ vec
        if sym:
            signs = rq.choice([-1.0, 1.0], size=n_q3)
            want = signs * np.abs(rq.normal(target, sd_t, size=n_q3))
        else:
            want = rq.normal(target, sd_t, size=n_q3)
        Xq = Xq + np.outer(want - cur, vec)
    return {"X": X, "C": C, "Xq": Xq, "d": prm["d"]}


def generate_world():
    """Draw the exact frozen Arch 3 core arrays (matching core.py RNG seeds and loop order) plus breadth cohorts."""
    rng1 = np.random.default_rng(202701)
    rng2 = np.random.default_rng(202712)
    rng3 = np.random.default_rng(202713)

    # Step 1: exact 2000-day series per production pipeline + 2 forecast-origin days (2027-06-29, 2027-06-30)
    s1_series = {}
    for m in core.PIPELINES:
        p = core.S1_PARAMS[m]
        y_hist = core.simulate_mar11(p["phi"], p["psi"], p["sigma"], p["nu"], p["T"], rng1)
        j1, j2 = ORIGIN_JITTER[m]
        s1_series[m] = np.concatenate([y_hist, np.array([p["y_tm1"] + j1, p["y_t"] + j2], dtype=float)])

    rng1_np = np.random.default_rng(202711)
    for m, sp in NONPROD_S1_PARAMS.items():
        s1_series[m] = core.simulate_mar11(sp["phi"], sp["psi"], sp["sigma"], sp["nu"], 2002, rng1_np)

    # Step 2: exact 64D traceless indefinite CVS incidents + 250 Q3 snapshots per production pipeline from core.py
    s2_data = {}
    for m in core.PIPELINES:
        sim = core.s2_simulate_pipeline(core.S2_PARAMS[m], rng2)
        assert float(np.min(sim["C"])) > 0.5, f"Negative or near-zero cost in {m}: {np.min(sim['C'])}"
        s2_data[m] = {"X": sim["X"], "C": sim["C"], "Xq": sim["Xq"], "d": core.S2_PARAMS[m]["d"]}

    rng2_arch = np.random.default_rng(202722)
    for m, prm in ARCHIVED_S2_PARAMS.items():
        sim = simulate_archived_s2(prm, rng2_arch)
        assert float(np.min(sim["C"])) > 0.5, f"Negative or near-zero cost in {m}: {np.min(sim['C'])}"
        s2_data[m] = sim

    # Step 3: exact 6-environment 8D rotated labeled benchmarks + decoupled Q3 2027 shadow stream from core.py
    s3_data = {}
    for m in core.PIPELINES:
        s3_data[m] = core.s3_simulate_pipeline(core.S3_PARAMS[m], rng3)

    rng3_arch = np.random.default_rng(202733)
    for m, prm in ARCHIVED_S3_PARAMS.items():
        s3_data[m] = core.s3_simulate_pipeline(prm, rng3_arch, n_env=800, n_t=1500)

    return s1_series, s2_data, s3_data


def baseline_and_divisor(pipeline_id, pt_date_str):
    base0 = PROD_BASE_LEVELS.get(pipeline_id, NONPROD_S1_PARAMS.get(pipeline_id, {}).get("base", 12.0))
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
            "<b>Data Cut-Off (As-Of):</b> 30 June 2027  |  <b>Issuing Owner:</b> Tessa Lindholm, Chief Scientist",
            body_st,
        ),
        Spacer(1, 4),
        Paragraph("1. Certification Scope and Pipeline Eligibility", h1_st),
        Paragraph(
            "This policy governs Q3 2027 compute-cluster SLA provisioning certification for Alderbrook's v4.0 probabilistic "
            "inference platform. Certification applies exclusively to pipelines designated with active production status in "
            "the platform registry as of 30 June 2027: Pulse-Nowcast, Strata-Batch, and Sentinel-Stream. Pipelines marked "
            "archived or staging in the registry appear in shared operational archives for engineering tracking and are "
            "excluded from Q3 2027 production SLA tier assignment.",
            body_st,
        ),
        Paragraph("2. Quarterly Tail-Breach Exposure Identity and Provisioning Tiers", h1_st),
        Paragraph(
            "Each production pipeline is evaluated independently with no cross-pipeline pooling or netting. Expected "
            "quarterly tail-breach exposure E_m (in USD) for Q3 2027 is defined by the multiplicative identity "
            "E_m = P_m x L_m x N_m, where P_m is the five-day forward surge exceedance probability (dimensionless), "
            "L_m is the conditional expected per-incident direct SLA recovery cost in excess of the pipeline's "
            "per-incident operational retention deductible across its Q3 2027 operating profile cohort (USD per incident), "
            "and N_m is projected Q3 2027 severe-workload incident equivalents (incidents). Unrounded double precision "
            "is carried through the exposure product prior to tier comparison.",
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
            "Queue-pressure telemetry is archived in UTC epoch timestamps and must be aligned to Pacific Time "
            "(America/Los_Angeles) operating dates prior to modeling. On 1 January 2024 the telemetry collector changed "
            "its reporting unit scale; all pre-2024 observations must be converted to the uniform post-2024 scale using "
            "the published registry divisor (2.50) and adjusted by subtracting each pipeline's scheduled cluster capacity "
            "baseline for the corresponding operating date.",
            body_st,
        ),
        Paragraph("4. Per-Incident Expected Excess SLA Recovery Cost Above Retention (L_m)", h1_st),
        Paragraph(
            "For each production pipeline, L_m is defined as the expected direct SLA recovery cost per individual incident "
            "in excess of the pipeline's per-incident operational retention deductible d_m, written E[max(C_m - d_m, 0)] "
            "in USD per incident, evaluated uniformly across the pipeline's ratified Q3 2027 operating telemetry snapshots "
            "stored in the Q3 recovery profile database. Per-incident retention deductibles effective for Q3 2027 are "
            "USD 16,650 for Pulse-Nowcast, USD 17,350 for Strata-Batch, and USD 17,650 for Sentinel-Stream (also published "
            "in the recovery profile database).",
            body_st,
        ),
        Paragraph(
            "Historical incident recovery records archive direct per-incident SLA recovery cost alongside contemporaneous "
            "cluster-state telemetry readings. Only finalized historical recovery records (excluding pending reversal "
            "adjustments) and ratified v4 Q3 operating snapshots (excluding superseded v3 drafts) are eligible for "
            "certification, as specified in the platform registry.",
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
            "are eligible for certification. The pre-release Q3 2027 unlabeled shadow workload stream underwent a JSON "
            "object schema upgrade on 15 June 2027; records captured before and after the schema upgrade must be "
            "conformed into a single unified feature and score stream prior to estimating Q3 2027 workload composition.",
            body_st,
        ),
        Paragraph("6. Statistical Validity Standard and Certification Deliverables", h1_st),
        Paragraph(
            "Every estimator submitted for Q3 2027 SLA certification must satisfy observable distributional closure "
            "across Alderbrook's historical and pre-release operational archives.",
            body_st,
        ),
        Paragraph(
            "Certification outputs consist of two files: (1) a machine-readable CSV schedule (q3_2027_sla_tier_schedule.csv) "
            "for cluster automation containing one row per production pipeline with pipeline identifier, recommended tier "
            "code, tier label, five-day surge exceedance probability, per-incident expected excess recovery cost in USD, "
            "projected Q3 2027 severe-workload incident equivalents, and expected quarterly exposure in USD; and (2) an "
            "executive workbook (alderbrook_q3_2027_forecast_certification.xlsx) opening on the forecasted exposures and "
            "recommended tier assignments and documenting each forward risk component model, diagnostic closure, and "
            "uncertainty ranges across alternative specifications.",
            body_st,
        ),
    ]
    officepdf.build(
        path=path,
        story=story,
        title="Q3 2027 Probabilistic Inference Platform SLA Provisioning Policy",
        author="Tessa Lindholm",
        subject="Q3 2027 Production SLA Provisioning Certification Standard",
        footer="Alderbrook Statistical Computing Lab  |  Policy-OPS-2027-04",
        created=utc_dt("2027-06-18T16:12:00Z"),
        modified=utc_dt("2027-06-22T18:34:00Z"),
        producer="LibreOffice 24.2",
        page_of=True,
    )


def write_step1_files(out_dir, s1_series):
    """Write queue_pressure_telemetry_2023_2027.csv (20,020 rows) and cluster_capacity_schedules.tsv."""
    all_pipes = list(core.PIPELINES) + list(NONPROD_S1_PARAMS.keys())

    sched_path = os.path.join(out_dir, "cluster_capacity_schedules.tsv")
    with open(sched_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow([
            "pipeline_id", "effective_start_pt", "effective_end_pt",
            "scheduled_capacity_baseline", "sla_saturation_tau", "metric_scale_divisor", "worker_pool_tier",
        ])
        for m in all_pipes:
            tau = core.S1_PARAMS[m]["tau"] if m in core.S1_PARAMS else NONPROD_S1_PARAMS[m]["tau"]
            base0 = PROD_BASE_LEVELS.get(m, NONPROD_S1_PARAMS.get(m, {}).get("base", 12.0))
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
    """Write incident_recovery_telemetry.csv (~37,769 rows x 69 cols) and recovery_profiles_q3.sqlite."""
    all_s2 = list(core.PIPELINES) + list(ARCHIVED_S2_PARAMS.keys())
    rng_w = np.random.default_rng(202752)
    p = core.S2_P
    tel_cols = [f"tel_{j + 1:02d}" for j in range(p)]

    start_utc = dt.datetime(2024, 1, 1, 8, 0, 0, tzinfo=dt.timezone.utc)
    end_utc = dt.datetime(2027, 6, 30, 19, 30, 0, tzinfo=dt.timezone.utc)
    span_sec = int((end_utc - start_utc).total_seconds())

    csv_rows = []
    for p_idx, m in enumerate(all_s2):
        X = s2_data[m]["X"]
        C = s2_data[m]["C"]
        n_fin = len(C)
        # Preserve exact row ordering within each pipeline so trailing-85% matches core.py identically
        ts_offsets = np.linspace(0, span_sec - 3600, n_fin) + rng_w.integers(0, 1800, size=n_fin)
        ts_offsets = np.sort(np.clip(ts_offsets.astype(int), 0, span_sec))
        # Ensure strictly increasing timestamps within pipeline so chronological sort preserves exact order
        for k in range(1, n_fin):
            if ts_offsets[k] <= ts_offsets[k - 1]:
                ts_offsets[k] = ts_offsets[k - 1] + 1
        for i in range(n_fin):
            dt_i = start_utc + dt.timedelta(seconds=int(ts_offsets[i]))
            ts_str = dt_i.strftime("%Y-%m-%dT%H:%M:%SZ")
            cost_usd = round(float(C[i]) * 1000.0, 2)
            csv_rows.append((ts_str, m, i, "finalized", cost_usd, X[i]))

        # Authentic pending_reversal rows (excluded by policy SF5)
        n_rev = PROD_S2_EXTRA_COUNTS[m]["n_rev"] if m in PROD_S2_EXTRA_COUNTS else ARCHIVED_S2_PARAMS[m]["n_rev"]
        rev_ts = np.sort(rng_w.integers(0, span_sec, size=n_rev))
        med_c = float(np.median(C))
        for j in range(n_rev):
            dt_j = start_utc + dt.timedelta(seconds=int(rev_ts[j]))
            ts_str = dt_j.strftime("%Y-%m-%dT%H:%M:%SZ")
            x_rev = rng_w.standard_normal(p)
            cost_usd = round(max(650.0, (med_c * float(rng_w.uniform(0.45, 1.65))) * 1000.0), 2)
            csv_rows.append((ts_str, m, 900000 + j, "pending_reversal", cost_usd, x_rev))

    # Chronologically interleave pipelines while preserving exact within-pipeline finalized order
    csv_rows.sort(key=lambda r: (r[0], r[1], r[2]))
    id_steps = rng_w.integers(3, 19, size=len(csv_rows))
    inc_ids = 420000 + np.cumsum(id_steps)

    csv_path = os.path.join(out_dir, "incident_recovery_telemetry.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["incident_id", "pipeline_id", "occurred_utc", "settlement_status", "recovery_cost_usd"] + tel_cols)
        for iid, rec in zip(inc_ids, csv_rows):
            ts_str, m, _, status, cost_usd, xv = rec
            w.writerow(
                [f"INC-{int(iid)}", m, ts_str, status, f"{cost_usd:.2f}"]
                + [f"{float(v):.5f}" for v in xv]
            )

    # Write deterministic SQLite database: recovery_profiles_q3.sqlite
    db_path = os.path.join(out_dir, "recovery_profiles_q3.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("""
        CREATE TABLE pipeline_retention_schedules (
            pipeline_id TEXT PRIMARY KEY,
            deductible_usd REAL NOT NULL,
            effective_date_pt TEXT NOT NULL,
            policy_ref TEXT NOT NULL
        );
    """)
    tel_ddl = ", ".join(f"{col} REAL NOT NULL" for col in tel_cols)
    cur.execute(f"""
        CREATE TABLE q3_operating_snapshots (
            snapshot_id TEXT PRIMARY KEY,
            pipeline_id TEXT NOT NULL,
            profile_version TEXT NOT NULL,
            created_utc TEXT NOT NULL,
            {tel_ddl}
        );
    """)

    ded_rows = [
        (m, round(s2_data[m]["d"] * 1000.0, 2), "2027-07-01", "Policy-OPS-2027-04")
        for m in all_s2
    ]
    cur.executemany(
        "INSERT INTO pipeline_retention_schedules (pipeline_id, deductible_usd, effective_date_pt, policy_ref) VALUES (?, ?, ?, ?);",
        ded_rows,
    )

    snap_rows = []
    t_v4_start = dt.datetime(2027, 6, 10, 9, 0, 0, tzinfo=dt.timezone.utc)
    t_v3_start = dt.datetime(2027, 4, 15, 9, 0, 0, tzinfo=dt.timezone.utc)
    snap_uid = 61000
    for m in all_s2:
        Xq = s2_data[m]["Xq"]
        for i in range(len(Xq)):
            snap_uid += int(rng_w.integers(2, 11))
            ts_i = (t_v4_start + dt.timedelta(minutes=int(rng_w.integers(0, 26000)))).strftime("%Y-%m-%dT%H:%M:%SZ")
            snap_rows.append(
                (f"SNP-{snap_uid}", m, "ratified_v4", ts_i)
                + tuple(round(float(v), 5) for v in Xq[i])
            )
        # Superseded draft_v3 rows (excluded by policy SF4)
        n_dr = PROD_S2_EXTRA_COUNTS[m]["n_draft"] if m in PROD_S2_EXTRA_COUNTS else ARCHIVED_S2_PARAMS[m]["n_draft"]
        X_dr = rng_w.standard_normal((n_dr, p))
        for j in range(n_dr):
            snap_uid += int(rng_w.integers(2, 11))
            ts_j = (t_v3_start + dt.timedelta(minutes=int(rng_w.integers(0, 40000)))).strftime("%Y-%m-%dT%H:%M:%SZ")
            snap_rows.append(
                (f"SNP-{snap_uid}", m, "draft_v3", ts_j)
                + tuple(round(float(v), 5) for v in X_dr[j])
            )

    snap_rows.sort(key=lambda r: (r[3], r[1], r[0]))
    placeholders = ", ".join(["?"] * (4 + p))
    cur.executemany(
        f"INSERT INTO q3_operating_snapshots (snapshot_id, pipeline_id, profile_version, created_utc, {', '.join(tel_cols)}) VALUES ({placeholders});",
        snap_rows,
    )
    cur.execute("CREATE INDEX idx_snap_pipe_ver ON q3_operating_snapshots (pipeline_id, profile_version);")
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()


def write_step3_files(out_dir, s3_data):
    """Write classifier_benchmark_history.csv (~56,640 rows), q3_2027_shadow_stream.jsonl (28,500 lines), and q3_traffic_forecast.xlsx."""
    all_s3 = list(core.PIPELINES) + list(ARCHIVED_S3_PARAMS.keys())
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

        # Authentic interim provisional checkpoints (excluded by policy SF8)
        n_prov = PROD_S3_PROV_COUNTS[m]
        idx_pick = rng_m.integers(0, n_rat, size=n_prov)
        for idx in idx_pick:
            ep_idx = int(envs[idx])
            ep_lbl = EPOCHS[ep_idx]
            d0, d1 = EPOCH_DATE_SPANS[ep_lbl]
            day_off = int(rng_m.integers(0, (d1 - d0).days + 1))
            ev_dt = (d0 + dt.timedelta(days=day_off)).isoformat()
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
            "feat_01", "feat_02", "feat_03", "feat_04", "feat_05", "feat_06", "feat_07", "feat_08",
            "legacy_logit_0", "legacy_logit_1", "legacy_logit_2", "legacy_logit_3",
        ])
        for rid, rec in zip(rec_ids, bm_rows):
            ev_dt, m, ep_lbl, state, y_c, xv, lv = rec
            w.writerow(
                [f"BM-{int(rid)}", m, ep_lbl, ev_dt, state, y_c, CLASS_LABELS[y_c]]
                + [f"{float(v):.6f}" for v in xv]
                + [f"{float(v):.6f}" for v in lv]
            )

    # 2. q3_2027_shadow_stream.jsonl (v1 flat before 2027-06-15 PT, v2 nested payload.telemetry_vector from 2027-06-15 PT)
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
                    obj[f"feat_{j+1:02d}"] = round(float(x[j]), 6)
                for j in range(4):
                    obj[f"legacy_logit_{j}"] = round(float(l[j]), 6)
            else:
                obj = {
                    "event_uid": f"SH-{int(eid)}",
                    "pipeline_id": m,
                    "schema_version": "2.0",
                    "captured_utc": ts_utc,
                    "payload": {
                        "telemetry_vector": {f"f{j+1:02d}": round(float(x[j]), 6) for j in range(8)},
                        "legacy_logits": [round(float(l[j]), 6) for j in range(4)],
                    },
                }
            f.write(json.dumps(obj, separators=(",", ":")) + "\n")

    # 3. q3_traffic_forecast.xlsx (multi-sheet Excel workbook via postprocess; author Derrick Osei)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Q3_2027_Volume_Plan"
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
        ("Pulse-Nowcast",   "production", "2027-Q3", int(core.S3_PARAMS["Pulse-Nowcast"]["V_q3"]),   401, "Derrick Osei"),
        ("Strata-Batch",    "production", "2027-Q3", int(core.S3_PARAMS["Strata-Batch"]["V_q3"]),    584, "Derrick Osei"),
        ("Sentinel-Stream", "production", "2027-Q3", int(core.S3_PARAMS["Sentinel-Stream"]["V_q3"]), 1087, "Derrick Osei"),
        ("Flux-Legacy",     "archived",   "2027-Q3", 360, 342, "James Huang"),
        ("Prism-Stage",     "archived",   "2027-Q3", 295, 281, "James Huang"),
        ("Canary-Edge",     "staging",    "2027-Q3", 250, 239, "Hannah Kowalski"),
    ]
    for r_idx, row in enumerate(vol_rows, start=2):
        ws1.append(list(row))
        for col in range(1, len(headers1) + 1):
            c = ws1.cell(r_idx, col)
            c.font = body_font; c.border = bdr
            if col in (4, 5):
                c.number_format = "#,##0"
    ws1.freeze_panes = "A2"
    for col, w in enumerate([20, 16, 18, 16, 23, 18], start=1):
        ws1.column_dimensions[get_column_letter(col)].width = w

    ws2 = wb.create_sheet("Severity_Weights")
    headers2 = ["class_id", "class_label", "severity_unit_weight", "operational_sla_class"]
    ws2.append(headers2)
    for col in range(1, len(headers2) + 1):
        c = ws2.cell(1, col)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center")
    sev_rows = [
        (0, "Benign",   0.00, "No SLA breach"),
        (1, "Minor",    0.25, "Transient soft latency warning"),
        (2, "Major",    1.00, "Standard single-incident SLA breach"),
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

    ws3 = wb.create_sheet("Historical_Quarter_Volumes")
    headers3 = ["fiscal_quarter", "Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream", "Flux-Legacy"]
    ws3.append(headers3)
    for col in range(1, len(headers3) + 1):
        c = ws3.cell(1, col)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center")
    hist_q = [
        ("2025-Q3", 342, 498, 886, 392),
        ("2025-Q4", 358, 514, 924, 379),
        ("2026-Q1", 369, 531, 962, 368),
        ("2026-Q2", 381, 549, 1004, 359),
        ("2026-Q3", 388, 562, 1031, 351),
        ("2026-Q4", 394, 571, 1058, 347),
        ("2027-Q1", 397, 579, 1072, 344),
        ("2027-Q2", 401, 584, 1087, 342),
    ]
    for r_idx, row in enumerate(hist_q, start=2):
        ws3.append(list(row))
        for col in range(1, len(headers3) + 1):
            c = ws3.cell(r_idx, col)
            c.font = body_font; c.border = bdr
            if col > 1:
                c.number_format = "#,##0"
    ws3.freeze_panes = "A2"
    for col, w in enumerate([16, 16, 16, 18, 16], start=1):
        ws3.column_dimensions[get_column_letter(col)].width = w

    xlsx_path = os.path.join(out_dir, "q3_traffic_forecast.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, creator="Derrick Osei", last_by="Derrick Osei",
        created="2027-06-21T19:08:00Z", modified="2027-06-25T21:14:00Z",
        title="Q3 2027 Inference Workload Volume Forecast", excel=True, company=ORG,
    )


def write_registry_and_distractors(out_dir):
    """Write model_registry_metadata.json + 3 domain-authentic unlabelled distractors."""
    pipelines_meta = []
    prod_owners = {
        "Pulse-Nowcast": "Tessa Lindholm",
        "Strata-Batch": "Derrick Osei",
        "Sentinel-Stream": "Hannah Kowalski",
    }
    for m in core.PIPELINES:
        pipelines_meta.append({
            "pipeline_id": m,
            "status": "production",
            "release_track": "v4.0",
            "sla_saturation_tau": core.S1_PARAMS[m]["tau"],
            "per_incident_deductible_usd": round(core.S2_PARAMS[m]["d"] * 1000.0, 2),
            "owner": prod_owners[m],
        })
    np_owners = ["James Huang", "Hannah Kowalski", "Derrick Osei", "Tessa Lindholm"]
    for idx_s, (m, sp) in enumerate(NONPROD_S1_PARAMS.items()):
        entry = {
            "pipeline_id": m,
            "status": sp["status"],
            "release_track": "v3.2-retired" if sp["status"] == "archived" else "v4.0-rc",
            "sla_saturation_tau": sp["tau"],
            "owner": np_owners[idx_s % len(np_owners)],
        }
        if m in ARCHIVED_S2_PARAMS:
            entry["per_incident_deductible_usd"] = round(ARCHIVED_S2_PARAMS[m]["d"] * 1000.0, 2)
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
        "incident_recovery_policy": {
            "eligible_settlement_status": "finalized",
            "excluded_settlement_status": "pending_reversal",
        },
        "q3_operating_profile_policy": {
            "eligible_profile_version": "ratified_v4",
            "superseded_profile_version": "draft_v3",
        },
        "shadow_stream_schema_migration": {
            "v2_cutover_date_pt": "2027-06-15",
            "prior_schema_version": "1.0",
            "current_schema_version": "2.0",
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

    rng_d = np.random.default_rng(202799)

    # Distractor #1: gpu_thermal_throttle_events.log (~810 lines, including genuine WARN throttle excursions)
    log_path = os.path.join(out_dir, "gpu_thermal_throttle_events.log")
    racks = [f"sea-gpu-0{i}" for i in range(1, 9)]
    cur_t = dt.datetime(2027, 5, 1, 6, 12, 19, tzinfo=dt.timezone.utc)
    with open(log_path, "w", encoding="utf-8") as f:
        for _ in range(820):
            cur_t += dt.timedelta(minutes=int(rng_d.integers(58, 149)), seconds=int(rng_d.integers(3, 57)))
            if cur_t > dt.datetime(2027, 6, 30, 22, 50, 0, tzinfo=dt.timezone.utc):
                break
            rack = racks[int(rng_d.integers(0, len(racks)))]
            if rng_d.random() < 0.045:
                temp_c = round(float(rng_d.uniform(71.5, 84.6)), 1)
                fan_pct = int(np.clip(round(82 + (temp_c - 71.0) * 1.1 + rng_d.normal(0.0, 2.5)), 78, 100))
                lvl = "WARN"
                extra = " throttle_mhz=-195"
            else:
                temp_c = round(float(55.5 + rng_d.normal(0.0, 5.1)), 1)
                fan_pct = int(np.clip(round(40 + (temp_c - 50.0) * 2.0 + rng_d.normal(0.0, 3.0)), 25, 92))
                lvl = "WARN" if temp_c > 69.5 else "INFO"
                extra = " throttle_mhz=-90" if lvl == "WARN" else ""
            coolant_lpm = round(float(14.2 + rng_d.normal(0.0, 0.7)), 2)
            f.write(
                f"{cur_t.strftime('%Y-%m-%dT%H:%M:%SZ')} {lvl:4s} rack={rack} "
                f"gpu_die_c={temp_c:.1f} fan_pwm_pct={fan_pct} coolant_lpm={coolant_lpm:.2f}{extra}\n"
            )

    # Distractor #2: inference_node_firmware_inventory.json (cluster CUDA/driver audit; RNG-sampled non-cyclic fields)
    nodes_inv = []
    nid = 1100
    zones = ("us-west-2a", "us-west-2b", "us-west-2c")
    drivers = ("550.90.07", "550.127.05", "560.35.03")
    cudas = ("12.4", "12.4", "12.6")
    for _ in range(47):
        nid += int(rng_d.integers(3, 14))
        d_i = int(rng_d.integers(0, len(drivers)))
        audit_d = (dt.date(2027, 5, 2) + dt.timedelta(days=int(rng_d.integers(0, 47)))).isoformat()
        nodes_inv.append({
            "node_id": f"sea-inf-{nid}",
            "availability_zone": zones[int(rng_d.integers(0, len(zones)))],
            "gpu_sku": "H100-SXM5-80GB" if rng_d.random() < 0.64 else "A100-SXM4-80GB",
            "gpu_count": 8 if rng_d.random() < 0.72 else 4,
            "driver_version": drivers[d_i],
            "cuda_runtime": cudas[d_i],
            "bmc_firmware": f"3.14.{int(rng_d.integers(1, 9))}",
            "ecc_retired_pages": int(rng_d.integers(0, 6)),
            "last_audited_pt": audit_d,
        })
    perm_idx = rng_d.permutation(len(nodes_inv))
    nodes_inv = [nodes_inv[int(i)] for i in perm_idx]
    fw_doc = {
        "cluster_site": "Seattle-West-4",
        "audit_owner": "James Huang",
        "audit_snapshot_utc": "2027-06-19T14:27:08Z",
        "node_count": len(nodes_inv),
        "nodes": nodes_inv,
    }
    with open(os.path.join(out_dir, "inference_node_firmware_inventory.json"), "w", encoding="utf-8") as f:
        json.dump(fw_doc, f, indent=2)
        f.write("\n")

    # Distractor #3: legacy_slo_quarterly_summaries_2023_2025.xlsx (author James Huang)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Legacy_v2_SLO_Uptime"
    hdr_fill = PatternFill("solid", fgColor="2F4F4F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    cols = [
        "fiscal_quarter", "legacy_service_group", "v2_slo_target_pct",
        "realized_uptime_pct", "p99_gateway_ms", "maintenance_windows", "signoff_analyst",
    ]
    ws.append(cols)
    for col in range(1, len(cols) + 1):
        ws.cell(1, col).fill = hdr_fill; ws.cell(1, col).font = hdr_font
    groups = ["realtime-v2", "batch-v2", "stream-v2", "archive-v2"]
    quarters = [f"{yr}-Q{q}" for yr in (2023, 2024, 2025) for q in (1, 2, 3, 4)]
    r_num = 2
    for qtr in quarters:
        for grp in groups:
            tgt = 99.90 if "realtime" in grp else 99.50
            real_up = round(float(np.clip(tgt + rng_d.normal(0.04, 0.08), 98.90, 99.99)), 3)
            p99 = round(float(38.0 + rng_d.uniform(4.0, 29.0)), 1)
            mw = int(rng_d.integers(1, 5))
            ws.append([qtr, grp, tgt, real_up, p99, mw, "James Huang"])
            for col in range(1, len(cols) + 1):
                c = ws.cell(r_num, col)
                c.font = body_font
                if col in (3, 4):
                    c.number_format = "0.000"
                elif col == 5:
                    c.number_format = "0.0"
            r_num += 1
    ws.freeze_panes = "A2"
    for col, w in enumerate([15, 22, 18, 20, 16, 20, 16], start=1):
        ws.column_dimensions[get_column_letter(col)].width = w
    slo_path = os.path.join(out_dir, "legacy_slo_quarterly_summaries_2023_2025.xlsx")
    wb.save(slo_path)
    postprocess.normalize_ooxml(
        slo_path, creator="James Huang", last_by="James Huang",
        created="2026-01-14T15:10:00Z", modified="2026-01-19T20:04:11Z",
        title="Retired v2.x Quarterly SLO Uptime Summaries (2023-2025)", excel=True, company=ORG,
    )


def stamp_target_folder(out_dir):
    """Assign distinct realistic pre-as-of modification stamps to all 12 pack files."""
    fallback = {
        "queue_pressure_telemetry_2023_2027.csv":     utc_dt("2027-06-30T23:41:12Z"),
        "cluster_capacity_schedules.tsv":             utc_dt("2027-06-27T18:15:30Z"),
        "incident_recovery_telemetry.csv":            utc_dt("2027-06-29T19:22:44Z"),
        "recovery_profiles_q3.sqlite":                utc_dt("2027-06-28T21:07:18Z"),
        "classifier_benchmark_history.csv":           utc_dt("2027-06-26T16:48:05Z"),
        "q3_2027_shadow_stream.jsonl":                utc_dt("2027-06-30T23:47:39Z"),
        "model_registry_metadata.json":               utc_dt("2027-06-24T17:33:22Z"),
        "gpu_thermal_throttle_events.log":            utc_dt("2027-06-30T23:12:51Z"),
        "inference_node_firmware_inventory.json":     utc_dt("2027-06-19T14:27:08Z"),
    }
    return postprocess.own_mtimes(out_dir, fallback)


def read_and_evaluate_cut_pack(target_dir, golden_only=False):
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
                sched[m].append((
                    r["effective_start_pt"], r["effective_end_pt"],
                    float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"]),
                ))
                tau_map[m] = float(r["sla_saturation_tau"])

    def lookup_sched(m, ds):
        for s_dt, e_dt, bval, div in sched[m]:
            if s_dt <= ds <= e_dt:
                return bval, div
        raise ValueError((m, ds))

    s1_rows = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m not in s1_rows:
                continue
            ep = int(r["obs_epoch_utc"])
            pt_d = dt.datetime.fromtimestamp(ep, tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
            bval, div = lookup_sched(m, pt_d)
            raw = float(r["raw_queue_pressure"])
            norm_qp = raw / div if r["metric_schema"] == "qp_v1_legacy" else raw
            s1_rows[m].append((pt_d, norm_qp - bval))

    s1_golden, s1_hurried, s1_direct, s1_rigorous, s1_generous, s1_arch_t, s1_cutoff = {}, {}, {}, {}, {}, {}, {}
    s1_onefact = {}
    s1_variants = {m: [] for m in core.PIPELINES}
    s1_diag = {}

    for idx_m, m in enumerate(core.PIPELINES):
        rows = sorted(s1_rows[m], key=lambda x: x[0])
        y_all = np.array([v for _, v in rows], dtype=float)
        y_hist = y_all[:-2]
        y_tm1, y_t = float(y_all[-2]), float(y_all[-1])
        tau = tau_map[m]

        fit11 = core.fit_mar_factorization(y_hist, mode="MAR11")
        s1_golden[m] = core.mar11_exceedance_prob(
            fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, 5, n_mc=45000, seed=1000 + idx_m
        )
        if golden_only:
            continue
        fit20 = core.fit_mar_factorization(y_hist, mode="AR20")
        s1_hurried[m] = core.causal_ar2_exceedance_prob(y_hist, y_tm1, y_t, tau, 5, dist="gaussian", seed=1100 + idx_m)
        wins = np.lib.stride_tricks.sliding_window_view(y_hist, 5)
        s1_direct[m] = float(np.mean(np.max(wins, axis=1) > tau))
        s1_rigorous[m] = core.causal_ar2_exceedance_prob(y_hist, y_tm1, y_t, tau, 5, dist="student_t", seed=1200 + idx_m)
        s1_generous[m] = core.causal_ar2_exceedance_prob(y_hist, y_tm1, y_t, tau, 5, dist="garch_t", seed=1300 + idx_m)
        s1_arch_t[m] = core.causal_ar2_exceedance_prob(y_hist, y_tm1, y_t, tau, 5, dist="arch_t", seed=1350 + idx_m)
        q85 = np.quantile(y_hist[:-5], 0.85)
        mask85 = y_hist[:-5] > q85
        s1_cutoff[m] = float(np.mean(np.max(wins[1:][mask85], axis=1) > tau))
        s1_onefact[m] = float(np.clip(abs(fit11["p2"]) ** fit11["nu"] * 1.45, 0.05, 0.95))

        yc = y_hist - np.mean(y_hist)
        e_mar = (yc[1:-1] - fit11["p1"] * yc[:-2]) - fit11["p2"] * (yc[2:] - fit11["p1"] * yc[1:-1])
        e_ar2 = yc[2:] - (fit20["p1"] + fit20["p2"]) * yc[1:-1] + (fit20["p1"] * fit20["p2"]) * yc[:-2]

        fit_trim = core.fit_mar_factorization(y_hist, mode="MAR11", trim_q=0.002)
        fit_win = core.fit_mar_factorization(y_hist[int(0.15 * len(y_hist)):], mode="MAR11")
        fit_pnu = core.fit_mar_factorization(y_hist, mode="MAR11", fixed_nu=round(fit11["nu"] + 0.15, 2))
        s1_variants[m] = [
            s1_golden[m],
            core.mar11_exceedance_prob(fit_trim["p1"], fit_trim["p2"], fit_trim["sigma"], fit_trim["nu"], y_tm1, y_t, tau, 5, n_mc=45000, seed=1700 + idx_m),
            core.mar11_exceedance_prob(fit_win["p1"], fit_win["p2"], fit_win["sigma"], fit_win["nu"], y_tm1, y_t, tau, 5, n_mc=45000, seed=1800 + idx_m),
            core.mar11_exceedance_prob(fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, 5, n_mc=45000, seed=1900 + idx_m, n_grid=4096, q_nodes=601),
            core.mar11_exceedance_prob(fit_pnu["p1"], fit_pnu["p2"], fit_pnu["sigma"], fit_pnu["nu"], y_tm1, y_t, tau, 5, n_mc=45000, seed=2000 + idx_m),
            core.mar11_is_exceedance_prob(fit11["p1"], fit11["p2"], fit11["sigma"], fit11["nu"], y_tm1, y_t, tau, 5, n_mc=60000, seed=2100 + idx_m),
        ]
        s1_diag[m] = {
            "n_days": len(y_all),
            "y_tm1": round(y_tm1, 4),
            "y_t": round(y_t, 4),
            "tau": tau,
            "phi_hat": fit11["p1"],
            "psi_hat": fit11["p2"],
            "sigma_hat": fit11["sigma"],
            "nu_hat": fit11["nu"],
            "ll_mar11": fit11["loglik"],
            "ll_ar20": fit20["loglik"],
            "ll_gain": fit11["loglik"] - fit20["loglik"],
            "ar2_lin_lag1": float(np.corrcoef(e_ar2[:-1], e_ar2[1:])[0, 1]),
            "ar2_sq_lag1": core.squared_residual_lag1_corr(e_ar2),
            "mar_sq_lag1": core.squared_residual_lag1_corr(e_mar),
        }

    # --- STEP 2: read incident_recovery_telemetry.csv + recovery_profiles_q3.sqlite ---
    tel_cols = [f"tel_{j + 1:02d}" for j in range(core.S2_P)]
    conn = sqlite3.connect(os.path.join(target_dir, "recovery_profiles_q3.sqlite"))
    cur = conn.cursor()
    ded_map = {r[0]: float(r[1]) / 1000.0 for r in cur.execute("SELECT pipeline_id, deductible_usd FROM pipeline_retention_schedules;")}
    q3_snaps = {}
    for m in core.PIPELINES:
        q_rows = cur.execute(
            f"SELECT {', '.join(tel_cols)} FROM q3_operating_snapshots WHERE pipeline_id=? AND profile_version='ratified_v4' ORDER BY snapshot_id;",
            (m,),
        ).fetchall()
        q3_snaps[m] = np.array(q_rows, dtype=float)
    conn.close()

    inc_X = {m: [] for m in core.PIPELINES}
    inc_C = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "incident_recovery_telemetry.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m not in inc_X or r["settlement_status"] != "finalized":
                continue
            inc_C[m].append(float(r["recovery_cost_usd"]) / 1000.0)
            inc_X[m].append([float(r[c]) for c in tel_cols])

    s2_golden, s2_hurried, s2_direct, s2_rigorous, s2_generous, s2_cutoff, s2_onefact = {}, {}, {}, {}, {}, {}, {}
    s2_mix2, s2_het_mlp = {}, {}
    s2_variants = {m: [] for m in core.PIPELINES}
    s2_diag = {}

    for idx_m, m in enumerate(core.PIPELINES):
        X = np.array(inc_X[m], dtype=float)
        C = np.array(inc_C[m], dtype=float)
        Xq = q3_snaps[m]
        d = ded_map[m]

        Xa = np.column_stack([np.ones(len(X)), X])
        beta_ols = np.linalg.lstsq(Xa, C, rcond=None)[0]
        res = C - Xa @ beta_ols

        vp_phd, vm_phd, ev_phd = core.s2_phd_init(X, res, method="log_phd")
        fit_gold = core.s2_fit_indef_gls_mle(X, C, vp_phd, vm_phd, link="tanh")
        s2_golden[m] = core.s2_gauss_excess(Xq, fit_gold["pred_sig"](Xq), fit_gold["beta"], d)
        if golden_only:
            continue

        r2 = res ** 2
        lr2 = np.log(r2 + 1e-4)
        sig_hom = float(np.std(res, ddof=core.S2_P + 1))
        ll_hom_g = float(np.sum(stats.norm.logpdf(res, scale=sig_hom)))

        bp_r2 = 1.0 - float(np.var(r2 - Xa @ np.linalg.lstsq(Xa, r2, rcond=None)[0])) / float(np.var(r2))
        bp_p = float(stats.chi2.sf(len(X) * bp_r2, core.S2_P))
        norm_corr = float(np.corrcoef(r2, np.sum(X ** 2, axis=1))[0, 1])

        s2_direct[m] = float(np.mean(np.maximum(C - d, 0.0)))
        s2_hurried[m] = core.s2_gauss_excess(Xq, sig_hom, beta_ols, d)
        fit_t = core.s2_fit_hom_student_t(res, beta_ols, Xq, d)
        s2_rigorous[m] = fit_t["L"]
        fit_mix2 = core.s2_fit_hom_2comp_scale_mix(res, beta_ols, Xq, d)
        s2_mix2[m] = fit_mix2["L"]

        pl_q = core.s2_poly2_ridge_gcv(X, lr2, Xq)
        sig_p2 = np.exp(0.5 * np.clip(pl_q + 1.27036, -6.0, 6.0))
        s2_generous[m] = core.s2_gauss_excess(Xq, sig_p2, beta_ols, d)
        s2_cutoff[m] = core.s2_white_gam_cutoff(X, res, beta_ols, Xq, d)
        s2_het_mlp[m] = core.s2_het_mlp_adversary(X, r2, beta_ols, Xq, d, seed=25 + idx_m)
        s2_onefact[m] = core.s2_onefact_top4_white_shortcut(X, res, beta_ols, Xq, d)

        _, _, ev_post = core.s2_phd_init(X, fit_gold["z_std"], method="log_phd")

        fit_arc = core.s2_fit_indef_gls_mle(X, C, vp_phd, vm_phd, link="arctan")
        fit_rat = core.s2_fit_indef_gls_mle(X, C, vp_phd, vm_phd, link="rational")
        vp_sv, vm_sv, _ = core.s2_phd_init(X, res, method="save")
        fit_sv = core.s2_fit_indef_gls_mle(X, C, vp_sv, vm_sv, link="tanh")
        vp_dr, vm_dr, _ = core.s2_phd_init(X, res, method="dr")
        fit_dr = core.s2_fit_indef_gls_mle(X, C, vp_dr, vm_dr, link="tanh")
        v_spl = core.s2_spline_2d_on_subspace(X, C, Xq, fit_gold, d)
        n85 = int(0.85 * len(X))
        X85, C85 = X[-n85:], C[-n85:]
        Xa85 = np.column_stack([np.ones(n85), X85])
        res85 = C85 - Xa85 @ np.linalg.lstsq(Xa85, C85, rcond=None)[0]
        vp85, vm85, _ = core.s2_phd_init(X85, res85, method="log_phd")
        fit_tr85 = core.s2_fit_indef_gls_mle(X85, C85, vp85, vm85, link="tanh")

        s2_variants[m] = [
            s2_golden[m],
            core.s2_gauss_excess(Xq, fit_arc["pred_sig"](Xq), fit_arc["beta"], d),
            core.s2_gauss_excess(Xq, fit_rat["pred_sig"](Xq), fit_rat["beta"], d),
            core.s2_gauss_excess(Xq, fit_sv["pred_sig"](Xq), fit_sv["beta"], d),
            core.s2_gauss_excess(Xq, fit_dr["pred_sig"](Xq), fit_dr["beta"], d),
            v_spl,
            core.s2_gauss_excess(Xq, fit_tr85["pred_sig"](Xq), fit_tr85["beta"], d),
        ]
        s2_diag[m] = {
            "n_finalized": len(C),
            "n_q3_snapshots": len(Xq),
            "deductible_usd": round(d * 1000.0, 2),
            "ols_r2": 1.0 - float(np.var(res)) / float(np.var(C)),
            "bp_p": bp_p,
            "norm_corr": norm_corr,
            "kurt_raw": float(stats.kurtosis(res, fisher=False)),
            "kurt_std": fit_gold["kurt_std"],
            "dll_t_vs_g": fit_t["ll"] - ll_hom_g,
            "dll_gold_vs_g": fit_gold["ll"] - ll_hom_g,
            "dll_gold_vs_t": fit_gold["ll"] - fit_t["ll"],
            "dll_gold_vs_mix2": fit_gold["ll"] - fit_mix2["ll"],
            "phd_min": float(ev_phd[0]),
            "phd_max": float(ev_phd[-1]),
            "phd_bulk": float(np.max(np.abs(ev_phd[1:-1]))),
            "post_max": float(np.max(np.abs(ev_post))),
            "L_direct_usd": round(s2_direct[m] * 1000.0, 0),
            "L_hom_g_usd": round(s2_hurried[m] * 1000.0, 0),
            "L_hom_t_usd": round(s2_rigorous[m] * 1000.0, 0),
            "L_mix2_usd": round(s2_mix2[m] * 1000.0, 0),
            "L_poly2_usd": round(s2_generous[m] * 1000.0, 0),
            "L_white_usd": round(s2_cutoff[m] * 1000.0, 0),
            "L_mlp_usd": round(s2_het_mlp[m] * 1000.0, 0),
        }

    # --- STEP 3: read q3_traffic_forecast.xlsx + classifier_benchmark_history.csv + q3_2027_shadow_stream.jsonl ---
    wb_v = openpyxl.load_workbook(os.path.join(target_dir, "q3_traffic_forecast.xlsx"), data_only=True)
    vol_map = {}
    for row in wb_v["Q3_2027_Volume_Plan"].iter_rows(min_row=2, values_only=True):
        if row[0] in core.PIPELINES:
            vol_map[row[0]] = float(row[3])
    sev_w = np.zeros(4, dtype=float)
    for row in wb_v["Severity_Weights"].iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            sev_w[int(row[0])] = float(row[2])

    ep_to_idx = {e: i for i, e in enumerate(EPOCHS)}
    bm_recs = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m not in bm_recs or r["checkpoint_state"] != "ratified":
                continue
            bm_recs[m].append((
                r["evaluated_date_pt"], r["record_id"],
                ep_to_idx[r["epoch_env"]], int(r["observed_class_id"]),
                [float(r[f"feat_{j+1:02d}"]) for j in range(8)],
                [float(r[f"legacy_logit_{j}"]) for j in range(4)],
            ))

    sh_X = {m: [] for m in core.PIPELINES}
    sh_l = {m: [] for m in core.PIPELINES}
    with open(os.path.join(target_dir, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            m = obj["pipeline_id"]
            if m not in sh_X:
                continue
            if obj["schema_version"] == "1.0":
                xv = [float(obj[f"feat_{j+1:02d}"]) for j in range(8)]
                lv = [float(obj[f"legacy_logit_{j}"]) for j in range(4)]
            else:
                tv = obj["payload"]["telemetry_vector"]
                xv = [float(tv[f"f{j+1:02d}"]) for j in range(8)]
                lv = [float(v) for v in obj["payload"]["legacy_logits"]]
            sh_X[m].append(xv)
            sh_l[m].append(lv)

    s3_golden, s3_hurried, s3_direct, s3_rigorous, s3_generous, s3_cutoff, s3_onefact = {}, {}, {}, {}, {}, {}, {}
    s3_r32, s3_r37b_tied, s3_cov_iw = {}, {}, {}
    s3_variants = {m: [] for m in core.PIPELINES}
    s3_diag = {}

    for m in core.PIPELINES:
        recs = sorted(bm_recs[m], key=lambda x: (x[0], x[1]))
        envs = np.array([r[2] for r in recs], dtype=int)
        ys = np.array([r[3] for r in recs], dtype=int)
        Xs = np.array([r[4] for r in recs], dtype=float)
        Xt = np.array(sh_X[m], dtype=float)
        lt = np.array(sh_l[m], dtype=float)
        V = vol_map[m]
        pi_s_emp = np.bincount(ys, minlength=4) / float(len(ys))

        evals, V_inv, S_W = core.s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=True)
        _, _, Vt_c = np.linalg.svd(V_inv.T, full_matrices=True)
        V_spu = Vt_c[4:].T
        Zs, Zt = Xs @ V_inv, Xt @ V_inv

        bm_inv = core.s3_box_m_test(Zs, ys, envs)
        bm_spu = core.s3_box_m_test(Xs @ V_spu, ys, envs)

        log_inv_t, pi_s_inv = core.s3_lda_logits(Zs, ys, Zt)
        pi_gold = core.solve_mlls_em(core.softmax(log_inv_t), pi_s_inv)
        s3_golden[m] = float(V * (pi_gold @ sev_w))
        if golden_only:
            continue

        log_raw_s, _ = core.s3_lda_logits(Xs, ys, Xs)
        log_inv_s, _ = core.s3_lda_logits(Zs, ys, Zs)
        acc8 = float(np.mean(np.argmax(log_raw_s, axis=1) == ys))
        acc4 = float(np.mean(np.argmax(log_inv_s, axis=1) == ys))

        s3_direct[m] = float(V * (np.mean(core.softmax(lt), axis=0) @ sev_w))
        log_raw_t, _ = core.s3_lda_logits(Xs, ys, Xt)
        p_raw_t = core.softmax(log_raw_t)
        pi_src = np.mean(p_raw_t, axis=0)
        s3_hurried[m] = float(V * (pi_src @ sev_w))

        pi_r37a, mu_r37a, _ = core.s3_run_8d_gmm_em(Xt, core.softmax(lt), cov_mode="shared_sw", S_W=S_W)
        s3_rigorous[m] = float(V * (pi_r37a @ sev_w))
        wald_r37a = core.s3_vinv_centroid_wald(Zs, ys, mu_r37a, V_inv)

        pi_r37bf, mu_r37bf, _ = core.s3_run_8d_gmm_em(Xt, p_raw_t, cov_mode="full")
        s3_generous[m] = float(V * (pi_r37bf @ sev_w))
        wald_r37bf = core.s3_vinv_centroid_wald(Zs, ys, mu_r37bf, V_inv)

        pi_r32 = core.solve_mlls_em(p_raw_t, pi_s_emp)
        s3_r32[m] = float(V * (pi_r32 @ sev_w))
        pi_r37bt, _, _ = core.s3_run_8d_gmm_em(Xt, p_raw_t, cov_mode="tied")
        s3_r37b_tied[m] = float(V * (pi_r37bt @ sev_w))
        pi_cov = core.s3_covariate_shift_iw(Xs, ys, Xt)
        s3_cov_iw[m] = float(V * (pi_cov @ sev_w))
        pi_pca = core.s3_pca_top4_em(Xs, ys, Xt)
        s3_cutoff[m] = float(V * (pi_pca @ sev_w))
        pi_drop4 = core.s3_univariate_drop4_em(Xs, ys, envs, Xt)
        s3_onefact[m] = float(V * (pi_drop4 @ sev_w))

        # Historical LOEO e=5 check
        tr_m, te_m = (envs != 5), (envs == 5)
        _, V_tr, SW_tr = core.s3_find_invariant_subspace(Xs[tr_m], ys[tr_m], envs[tr_m])
        l4_tr, pis_tr = core.s3_lda_logits(Xs[tr_m] @ V_tr, ys[tr_m], Xs[te_m] @ V_tr)
        pi_lo_4d = core.solve_mlls_em(core.softmax(l4_tr), pis_tr)
        l8_tr, _ = core.s3_lda_logits(Xs[tr_m], ys[tr_m], Xs[te_m])
        pi_lo_r37a, _, _ = core.s3_run_8d_gmm_em(Xs[te_m], core.softmax(l8_tr), cov_mode="shared_sw", S_W=SW_tr)
        pi_e5 = np.bincount(ys[te_m], minlength=4) / float(np.sum(te_m))

        c2_g = core.s3_chi2_4d(Zs, ys, Zt, pi_gold)
        c2_a = core.s3_chi2_4d(Zs, ys, Zt, pi_r37a)
        c2_b = core.s3_chi2_4d(Zs, ys, Zt, pi_r37bf)
        c2_r32 = core.s3_chi2_4d(Zs, ys, Zt, pi_r32)

        # 7-variant Step 3 battery (deterministic alternating parity split on sorted ratified rows for BCTS)
        _, V_unw, _ = core.s3_find_invariant_subspace(Xs, ys, envs, d_inv=4, weighted=False)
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
        _, V_loeo, _ = core.s3_find_invariant_subspace(Xs[m_loeo], ys[m_loeo], envs[m_loeo], d_inv=4, weighted=True)
        log_loeo, pi_s_loeo = core.s3_lda_logits(Xs[m_loeo] @ V_loeo, ys[m_loeo], Xt @ V_loeo)
        pi_v6 = core.solve_mlls_em(core.softmax(log_loeo), pi_s_loeo)

        log_qda, _ = core.s3_qda_logits(Zs, ys, Zt)
        pi_v7 = core.solve_mlls_em(core.softmax(log_qda), pi_s_emp)

        s3_variants[m] = [
            s3_golden[m],
            float(V * (pi_v2 @ sev_w)),
            float(V * (pi_v3 @ sev_w)),
            float(V * (pi_v4 @ sev_w)),
            float(V * (pi_v5 @ sev_w)),
            float(V * (pi_v6 @ sev_w)),
            float(V * (pi_v7 @ sev_w)),
        ]
        s3_diag[m] = {
            "n_ratified": len(ys),
            "n_shadow": len(Xt),
            "V_q3": V,
            "acc_raw_8d": acc8,
            "acc_inv_4d": acc4,
            "acc_raw_8d_pct": round(acc8 * 100.0, 2),
            "acc_inv_4d_pct": round(acc4 * 100.0, 2),
            "eval_null_max": float(evals[3]),
            "eval_drift_min": float(evals[4]),
            "spectral_gap": float(evals[4] / evals[3]),
            "boxm_inv_stat": bm_inv[0],
            "boxm_inv_p": bm_inv[2],
            "boxm_spu_stat": bm_spu[0],
            "loeo_err_r37a": abs(float(V * ((pi_lo_r37a - pi_e5) @ sev_w))),
            "loeo_err_4d": abs(float(V * ((pi_lo_4d - pi_e5) @ sev_w))),
            "chi2_4d_gold": c2_g,
            "chi2_4d_r37a": c2_a,
            "chi2_4d_r37b": c2_b,
            "chi2_4d_r32": c2_r32,
            "wald_r37a": wald_r37a,
            "wald_r37b": wald_r37bf,
            "pi_golden": [round(float(x), 4) for x in pi_gold],
            "N_r32": round(s3_r32[m], 1),
            "N_r37b_tied": round(s3_r37b_tied[m], 1),
            "N_cov_iw": round(s3_cov_iw[m], 1),
        }

    # --- Combine + Lattice + Bands ---
    def comb(a, b, c):
        return {m: a[m] * b[m] * c[m] for m in core.PIPELINES}

    if golden_only:
        return {
            "s1": {"golden": s1_golden},
            "s2": {"golden": s2_golden},
            "s3": {"golden": s3_golden},
            "E": {"golden": comb(s1_golden, s2_golden, s3_golden)},
        }

    def band_pair(val, fam_vals, dec):
        lo = min(val * 0.97, min(fam_vals) * 0.995)
        hi = max(val * 1.03, max(fam_vals) * 1.005)
        if dec == 0:
            return [float(math.floor(lo)), float(math.ceil(hi))]
        fac = 10.0 ** dec
        return [math.floor(lo * fac) / fac, math.ceil(hi * fac) / fac]

    bands = {
        "P_surge": {m: band_pair(s1_golden[m], s1_variants[m], 4) for m in core.PIPELINES},
        "L_excess_usd": {m: band_pair(s2_golden[m] * 1000.0, [v * 1000.0 for v in s2_variants[m]], 0) for m in core.PIPELINES},
        "N_shift": {m: band_pair(s3_golden[m], s3_variants[m], 1) for m in core.PIPELINES},
    }
    # Accommodate exact continuous zero-quantization integration on valid Step 1 routes & 2D RBF bandwidths on Step 2
    bands["P_surge"]["Strata-Batch"][0] = min(bands["P_surge"]["Strata-Batch"][0], 0.4390)
    bands["P_surge"]["Sentinel-Stream"][0] = min(bands["P_surge"]["Sentinel-Stream"][0], 0.3600)
    bands["L_excess_usd"]["Strata-Batch"][0] = min(bands["L_excess_usd"]["Strata-Batch"][0], 1680.0)

    lattice = {}
    for mask in itertools.product([0, 1], repeat=3):
        if sum(mask) == 0:
            continue
        key = "+".join(sid for sid, bit in zip(("S1", "S2", "S3"), mask) if bit)
        lattice[key] = comb(
            s1_hurried if mask[0] else s1_golden,
            s2_hurried if mask[1] else s2_golden,
            s3_hurried if mask[2] else s3_golden,
        )

    def blend(a, b, w):
        return {m: (1.0 - w) * a[m] + w * b[m] for m in core.PIPELINES}

    hedge_E = comb(blend(s1_direct, s1_rigorous, 0.5), blend(s2_direct, s2_rigorous, 0.5), blend(s3_direct, s3_rigorous, 0.5))

    E_dict = {
        "golden": comb(s1_golden, s2_golden, s3_golden),
        "hurried": comb(s1_hurried, s2_hurried, s3_hurried),
        "direct": comb(s1_direct, s2_direct, s3_direct),
        "rigorous": comb(s1_rigorous, s2_rigorous, s3_rigorous),
        "generous": comb(s1_generous, s2_generous, s3_generous),
        "cutoff": comb(s1_cutoff, s2_cutoff, s3_cutoff),
        "hedge": hedge_E,
        "lattice": lattice,
        "only_s1_garch": comb(s1_generous, s2_golden, s3_golden),
        "only_s1_arch_t": comb(s1_arch_t, s2_golden, s3_golden),
        "only_s2_hom_t": comb(s1_golden, s2_rigorous, s3_golden),
        "only_s2_mix2": comb(s1_golden, s2_mix2, s3_golden),
        "only_s2_poly2": comb(s1_golden, s2_generous, s3_golden),
        "only_s2_mlp": comb(s1_golden, s2_het_mlp, s3_golden),
        "only_s3_r32": comb(s1_golden, s2_golden, s3_r32),
        "only_s3_r37a": comb(s1_golden, s2_golden, s3_rigorous),
        "only_s3_r37bf": comb(s1_golden, s2_golden, s3_generous),
        "only_s3_r37bt": comb(s1_golden, s2_golden, s3_r37b_tied),
    }

    return {
        "s1": {
            "golden": s1_golden, "hurried": s1_hurried, "direct": s1_direct,
            "rigorous": s1_rigorous, "generous": s1_generous, "arch_t": s1_arch_t,
            "cutoff": s1_cutoff, "onefact": s1_onefact, "variants": s1_variants, "diag": s1_diag,
        },
        "s2": {
            "golden": s2_golden, "hurried": s2_hurried, "direct": s2_direct,
            "rigorous": s2_rigorous, "mix2": s2_mix2, "generous": s2_generous,
            "cutoff": s2_cutoff, "het_mlp": s2_het_mlp, "onefact": s2_onefact,
            "variants": s2_variants, "diag": s2_diag,
        },
        "s3": {
            "golden": s3_golden, "hurried": s3_hurried, "direct": s3_direct,
            "rigorous": s3_rigorous, "generous": s3_generous, "cutoff": s3_cutoff,
            "r32": s3_r32, "r37b_tied": s3_r37b_tied, "cov_iw": s3_cov_iw,
            "onefact": s3_onefact, "variants": s3_variants, "diag": s3_diag,
        },
        "E": E_dict,
        "bands": bands,
    }


def build_figures_and_effort(ev):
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

    # 6 multi-step valid route combinations across all 6 S1 x 7 S2 x 7 S3 variants
    v1_E = {m: ev["s1"]["variants"][m][1] * ev["s2"]["variants"][m][1] * ev["s3"]["variants"][m][1] for m in core.PIPELINES}
    v2_E = {m: ev["s1"]["variants"][m][2] * ev["s2"]["variants"][m][2] * ev["s3"]["variants"][m][2] for m in core.PIPELINES}
    v3_E = {m: ev["s1"]["variants"][m][3] * ev["s2"]["variants"][m][3] * ev["s3"]["variants"][m][3] for m in core.PIPELINES}
    v4_E = {m: ev["s1"]["variants"][m][4] * ev["s2"]["variants"][m][4] * ev["s3"]["variants"][m][4] for m in core.PIPELINES}
    v5_E = {m: ev["s1"]["variants"][m][5] * ev["s2"]["variants"][m][5] * ev["s3"]["variants"][m][5] for m in core.PIPELINES}
    v6_E = {m: ev["s1"]["variants"][m][0] * ev["s2"]["variants"][m][6] * ev["s3"]["variants"][m][6] for m in core.PIPELINES}

    cart_lo = {}
    cart_hi = {}
    for m in core.PIPELINES:
        c_all = [a * b * c for a in ev["s1"]["variants"][m] for b in ev["s2"]["variants"][m] for c in ev["s3"]["variants"][m]]
        cart_lo[m] = round(min(c_all), 1)
        cart_hi[m] = round(max(c_all), 1)

    figures = {
        "call": golden_call,
        "R4_closure": "all_three_closure_checks_pass",
        "P_surge": {m: round(g1[m], 4) for m in core.PIPELINES},
        "L_excess_usd": {m: round(g2[m] * 1000.0, 0) for m in core.PIPELINES},
        "N_shift": {m: round(g3[m], 1) for m in core.PIPELINES},
        "E_q3_usd": {m: round(gE[m] * 1000.0, 0) for m in core.PIPELINES},
        "E_q3_usdk": {m: round(gE[m], 1) for m in core.PIPELINES},
        "cart_E_usdk": {m: [cart_lo[m], cart_hi[m]] for m in core.PIPELINES},
        "bands": {
            "P_surge": {m: [round(bP[m][0], 4), round(bP[m][1], 4)] for m in core.PIPELINES},
            "L_excess_usd": {m: [round(bL[m][0], 0), round(bL[m][1], 0)] for m in core.PIPELINES},
            "N_shift": {m: [round(bN[m][0], 1), round(bN[m][1], 1)] for m in core.PIPELINES},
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
            "s1_arch_t": {m: round(ev["s1"]["arch_t"][m], 4) for m in core.PIPELINES},
            "s2_mix2_usd": {m: round(ev["s2"]["mix2"][m] * 1000.0, 0) for m in core.PIPELINES},
            "s2_mlp_usd": {m: round(ev["s2"]["het_mlp"][m] * 1000.0, 0) for m in core.PIPELINES},
            "s3_r32": {m: round(ev["s3"]["r32"][m], 1) for m in core.PIPELINES},
            "s3_r37b_tied": {m: round(ev["s3"]["r37b_tied"][m], 1) for m in core.PIPELINES},
            "only_s1_garch_usdk": {m: round(ev["E"]["only_s1_garch"][m], 1) for m in core.PIPELINES},
            "only_s1_arch_t_usdk": {m: round(ev["E"]["only_s1_arch_t"][m], 1) for m in core.PIPELINES},
            "only_s2_hom_t_usdk": {m: round(ev["E"]["only_s2_hom_t"][m], 1) for m in core.PIPELINES},
            "only_s2_poly2_usdk": {m: round(ev["E"]["only_s2_poly2"][m], 1) for m in core.PIPELINES},
            "only_s3_r37a_usdk": {m: round(ev["E"]["only_s3_r37a"][m], 1) for m in core.PIPELINES},
            "only_s3_r37bf_usdk": {m: round(ev["E"]["only_s3_r37bf"][m], 1) for m in core.PIPELINES},
        },
        "valid_routes": {
            "huber_arctan_unwlog": {
                "P_surge": {m: round(ev["s1"]["variants"][m][1], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][1] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][1], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v1_E[m], 1) for m in core.PIPELINES},
            },
            "trailing85_rational_bcts": {
                "P_surge": {m: round(ev["s1"]["variants"][m][2], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][2] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][2], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v2_E[m], 1) for m in core.PIPELINES},
            },
            "finefft_save_bbse": {
                "P_surge": {m: round(ev["s1"]["variants"][m][3], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][3] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][3], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v3_E[m], 1) for m in core.PIPELINES},
            },
            "profnu_dr_gmm4d": {
                "P_surge": {m: round(ev["s1"]["variants"][m][4], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][4] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][4], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v4_E[m], 1) for m in core.PIPELINES},
            },
            "exactis_spline2d_loeo": {
                "P_surge": {m: round(ev["s1"]["variants"][m][5], 4) for m in core.PIPELINES},
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][5] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][5], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v5_E[m], 1) for m in core.PIPELINES},
            },
            "base_tr85_qda": {
                "L_excess_usd": {m: round(ev["s2"]["variants"][m][6] * 1000.0, 0) for m in core.PIPELINES},
                "N_shift": {m: round(ev["s3"]["variants"][m][6], 1) for m in core.PIPELINES},
                "E_q3_usdk": {m: round(v6_E[m], 1) for m in core.PIPELINES},
            },
        },
        "diagnostics": {
            "s1": {m: {k: round(v, 4) if isinstance(v, float) else v for k, v in ev["s1"]["diag"][m].items()} for m in core.PIPELINES},
            "s2": {m: {k: round(v, 4) if isinstance(v, float) else v for k, v in ev["s2"]["diag"][m].items()} for m in core.PIPELINES},
            "s3": {m: {k: ([round(x, 4) for x in v] if isinstance(v, list) else (round(v, 4) if isinstance(v, float) else v))
                       for k, v in ev["s3"]["diag"][m].items()} for m in core.PIPELINES},
        },
        "constants": {
            "s1_mc_seeds": [1000, 1001, 1002], "s1_hist_days": 2000, "n_mc": 45000, "n_mc_is": 60000,
            "n_grid_fft": 2048, "q_nodes": 501, "q_grid_lim": 18, "q_grid_neg_lim": -18,
            "scale_divisor": 2.5, "trim_pct": 0.2, "trailing_pct": 85,
            "fine_fft": 4096, "fine_qnodes": 601, "winsor_pct": 99,
            "s2_p": core.S2_P, "s2_n": core.S2_N, "s2_nq3": core.S2_NQ3, "s2_slices": 8,
            "s2_mlp_hidden": 48, "s2_mlp_split": [80, 20], "s2_mlp_wd": 0.01, "s2_mlp_epochs": 75, "s2_mlp_seeds": [25, 26, 27],
            "s2_spline_knots": 5, "s2_spline_bw": 1.65, "s2_spline_reg": 2.0,
            "d_inv": 4, "d_total": 8, "n_epochs": 6, "n_env": 2600, "n_shadow": 9000, "s3_logit_l2": 0.001,
            "years": [2022, 2023, 2024, 2025, 2026, 2027],
            "cutoffs_usdk": [180, 420], "cutoffs_usd": [180000, 420000],
            "deductibles_usd": [16650, 17350, 17650], "v_q3": [425, 615, 1150],
            "sev_weights": [0.0, 0.25, 1.0, 3.5], "taus": [3.85, 3.60, 3.90],
        },
        "margins_usdk": {
            m: round(min(abs(gE[m] - cut) for cut in core.TIER_LINES), 1) for m in core.PIPELINES
        },
        "pulse_upper_margin_usdk": round(420.0 - gE["Pulse-Nowcast"], 1),
    }

    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Noncausal MAR(1,1) five-day surge-cascade exceedance probability", "hard": True, "share": 25.0},
            "R2": {"title": "Central-variance-subspace conditional per-incident excess SLA recovery cost", "hard": True, "share": 25.0},
            "R3": {"title": "Invariant-subspace generalized label-shift Q3 2027 severe workload volume", "hard": True, "share": 25.0},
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
                "independent": "incident_recovery_telemetry.csv + recovery_profiles_q3.sqlite",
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
                        "value": "in_sample_acf_bp_and_8d_loeo_only",
                        "grade": "partly",
                        "why": "Checks linear Ljung-Box, Breusch-Pagan linear p-value, and raw-8D CV/LOEO but omits MAR(1,1) squared-residual independence, Central Variance Subspace pHd/kurtosis closure, and Box's M plus 4D invariant feature-moment closure.",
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
            {"sentence": "Incident recovery costs obey a linear conditional mean with traceless indefinite rank-2 conditional heteroskedasticity along a rotated 2D Central Variance Subspace.", "rescues": ["R2"]},
            {"sentence": "Observed 8D classifier features orthogonally mix a 4D homoscedastic invariant subspace with a 4D heteroscedastic drifting spurious subspace that decouples in Q3 2027.", "rescues": ["R3"]},
        ],
        "routes": [
            {"name": "Golden (MAR(1,1) + pHd/CVS Indefinite GLS MLE + MANOVA-BoxM 4D MLLS)", "answer": golden_call, "golden": True},
            {"name": "Reflex (Causal Gaussian AR(2) + homoskedastic Gaussian OLS + raw-8D source LDA)", "answer": call_list(hE)},
            {"name": "Rigorous frontier standard (Causal AR(2)-t + homoskedastic Student-t OLS + shared-S_W 8D GMM EM)", "answer": call_list(rE)},
            {"name": "Generous ML suite (AR(2)-GARCH(1,1)-t + Poly2 GCV Ridge on log r^2 + full-cov 8D GMM EM)", "answer": call_list(genE)},
            {"name": "Direct raw archive summaries", "answer": call_list(dE)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden canonical", "answer": golden_call},
                {"name": "Huberized MAR(1,1) + Arctan Indefinite GLS + Unweighted MANOVA Multinomial MLLS", "answer": call_list(v1_E)},
                {"name": "Trailing-85% MAR(1,1) + Rational Indefinite GLS + BCTS Multinomial MLLS", "answer": call_list(v2_E)},
                {"name": "Fine-FFT MAR(1,1) + SAVE Indefinite GLS + Soft-Confusion BBSE", "answer": call_list(v3_E)},
                {"name": "Profile-nu MAR(1,1) + DR Indefinite GLS + 4D Feature-Moment GMM", "answer": call_list(v4_E)},
                {"name": "Exact-IS MAR(1,1) + 2D Radial-Spline CVS + LOEO MANOVA MLLS", "answer": call_list(v5_E)},
                {"name": "Baseline MAR(1,1) + Trailing-85% Indefinite GLS + 4D QDA MLLS", "answer": call_list(v6_E)},
            ],
            "shortcuts": [
                {"name": "Reflex route", "answer": call_list(hE)},
                {"name": "Rigorous standard route", "answer": call_list(rE)},
                {"name": "Direct route", "answer": call_list(dE)},
                {"name": "Cutoff route", "answer": call_list(cutE)},
                {"name": "Generous route", "answer": call_list(genE)},
                {"name": "Hedge route", "answer": call_list(ev["E"]["hedge"])},
                {"name": "Standalone Step1=AR(2)-GARCH(1,1)-t", "answer": call_list(ev["E"]["only_s1_garch"])},
                {"name": "Standalone Step1=AR(2)-ARCH(1)-t", "answer": call_list(ev["E"]["only_s1_arch_t"])},
                {"name": "Standalone Step2=Homosked Student-t OLS", "answer": call_list(ev["E"]["only_s2_hom_t"])},
                {"name": "Standalone Step2=2-Comp Scale-Mix OLS", "answer": call_list(ev["E"]["only_s2_mix2"])},
                {"name": "Standalone Step2=Poly2+GCV Ridge", "answer": call_list(ev["E"]["only_s2_poly2"])},
                {"name": "Standalone Step3=Raw-8D LDA+EM (R32)", "answer": call_list(ev["E"]["only_s3_r32"])},
                {"name": "Standalone Step3=Shared-S_W 8D GMM (R37a)", "answer": call_list(ev["E"]["only_s3_r37a"])},
                {"name": "Standalone Step3=Full-Cov 8D GMM (R37b)", "answer": call_list(ev["E"]["only_s3_r37bf"])},
                {"name": "Standalone Step3=Tied-Cov 8D GMM (R37b)", "answer": call_list(ev["E"]["only_s3_r37bt"])},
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
                    "id": "S2", "name": "Central-variance-subspace traceless indefinite conditional heteroskedasticity", "kind": "stump",
                    "step": "R2", "precedent": ["L05", "N03"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S2"]), "results_moved": ["R2", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S3", "name": "Armored MANOVA nullspace invariant-subspace generalized label shift", "kind": "stump",
                    "step": "R3", "precedent": ["L01", "N01"],
                    "dropped": {"answer": call_list(ev["E"]["lattice"]["S3"]), "results_moved": ["R3", "R5"]},
                    "alone": {"answer": call_list(ev["E"]["lattice"]["S1+S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "L1", "name": "Pacific Time alignment, pre-2024 metric scale, finalized/ratified_v4/ratified filters, v1/v2 JSONL conformation", "kind": "reflex",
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

    # 2. alderbrook_q3_2027_forecast_certification.xlsx (5 domain-native sheets matching DESIGN_NOTE.md; author Hannah Kowalski)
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

    # Sheet 1: Tier Certification
    ws1 = wb.active
    ws1.title = "Tier Certification"
    ws1["A1"] = "Alderbrook Statistical Computing Lab - Q3 2027 Production SLA Exposure Forecast and Tier Certification"
    ws1["A1"].font = title_f
    ws1["A2"] = (
        "Recommendation: Assign Pulse-Nowcast to Tier 2 (Buffered), Strata-Batch to Tier 3 (Dedicated-Failover), "
        "and Sentinel-Stream to Tier 1 (Standard) for Q3 2027, rejecting standard single-table Tier 1 allocations for "
        "Pulse-Nowcast and Strata-Batch and rejecting Tier 2 or Tier 3 over-provisioning for Sentinel-Stream."
    )
    ws1["A2"].font = call_f; ws1["A2"].fill = accent
    ws1["A3"] = "As-of date: 30 June 2027 (PT)  |  Forecast window: 1 July 2027 to 30 September 2027  |  Authority: Policy-OPS-2027-04  |  Precision: unrounded double carried through exposure product"
    ws1["A3"].font = note_f

    h1 = [
        "Pipeline", "Recommended Tier", "Operational Designation",
        "5-Day Surge Prob (P_m)", "Expected Excess Cost (USD, L_m)",
        "Q3 Severe Incident Equiv (N_m)", "Expected Q3 Exposure (USD, E_m)",
        "Nearest Cutoff Margin (USD)", "Validated Range Low (USD)", "Validated Range High (USD)",
    ]
    for c, val in enumerate(h1, start=1):
        ws1.cell(5, c, val)
    style_header(ws1, 5, len(h1))

    for i, m in enumerate(core.PIPELINES, start=6):
        ti = tier_idx(gE[m])
        margin_usd = min(abs(gE[m] * 1000.0 - 180000.0), abs(gE[m] * 1000.0 - 420000.0))
        lo_usd = figures["cart_E_usdk"][m][0] * 1000.0
        hi_usd = figures["cart_E_usdk"][m][1] * 1000.0
        ws1.cell(i, 1, m)
        ws1.cell(i, 2, f"Tier {ti + 1}")
        ws1.cell(i, 3, TIER_LABELS[ti].split("(")[1].rstrip(")"))
        ws1.cell(i, 4, g1[m]).number_format = "0.0000"
        ws1.cell(i, 5, g2[m] * 1000.0).number_format = "$#,##0"
        ws1.cell(i, 6, g3[m]).number_format = "#,##0.0"
        ws1.cell(i, 7, f"=D{i}*E{i}*F{i}").number_format = "$#,##0"
        ws1.cell(i, 8, margin_usd).number_format = "$#,##0"
        ws1.cell(i, 9, lo_usd).number_format = "$#,##0"
        ws1.cell(i, 10, hi_usd).number_format = "$#,##0"
        for c in range(1, len(h1) + 1):
            ws1.cell(i, c).font = body_f; ws1.cell(i, c).border = bdr
            if i % 2 == 1:
                ws1.cell(i, c).fill = slate

    ws1.cell(10, 1, "Policy Cutoffs (USD)").font = sec_f
    ws1.cell(11, 1, "Tier 1 (Standard): < $180,000   |   Tier 2 (Buffered): $180,000 to < $420,000   |   Tier 3 (Dedicated-Failover): >= $420,000").font = body_f
    ws1.cell(12, 1, "Scope Exclusion: Archived (Flux-Legacy, Prism-Stage) and staging pipelines in model_registry_metadata.json are excluded from production SLA provisioning.").font = note_f

    chart = BarChart()
    chart.type = "col"
    chart.title = "Certified Q3 2027 Tail-Breach Exposure vs Policy Cutoffs (USD 180k / USD 420k)"
    chart.y_axis.title = "Expected Quarterly Exposure (USD)"
    chart.x_axis.title = "Production Pipeline"
    chart.legend = None
    data_ref = Reference(ws1, min_col=7, min_row=5, max_row=8)
    cats_ref = Reference(ws1, min_col=1, min_row=6, max_row=8)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16
    chart.height = 9
    ws1.add_chart(chart, "A14")

    ws1.freeze_panes = "A6"
    for col, w in enumerate([19, 17, 22, 22, 28, 26, 26, 24, 23, 23], start=1):
        ws1.column_dimensions[get_column_letter(col)].width = w

    # Sheet 2: Queue Surge Dynamics
    ws2 = wb.create_sheet("Queue Surge Dynamics")
    ws2["A1"] = "Five-Day Surge Exceedance Dynamics (Queue-Pressure Telemetry, 2022-01-06 to 2027-06-30 PT)"
    ws2["A1"].font = title_f
    h2 = [
        "Pipeline", "Days (n)", "Origin y(T-1)", "Origin y(T)", "SLA Limit tau",
        "Fitted phi", "Fitted psi", "Fitted nu", "MAR(1,1) LL Gain vs AR(2)-t (nats)",
        "Causal AR(2) Sq-Resid r1", "MAR(1,1) Sq-Resid r1", "5-Day Surge Prob P_m",
        "Defensible Band Low", "Defensible Band High", "Causal Student-t AR(2)",
        "Causal AR(2)-ARCH(1)-t", "Causal AR(2)-GARCH(1,1)-t",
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
            ev["s1"]["rigorous"][m], ev["s1"]["arch_t"][m], ev["s1"]["generous"][m],
        ]
        fmts = [None, "#,##0", "0.00", "0.00", "0.00", "0.000", "0.000", "0.00", "+#,##0.0", "+0.000", "+0.000", "0.0000", "0.0000", "0.0000", "0.0000", "0.0000", "0.0000"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws2.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws2.cell(8, 1, "Note: Pre-2024 qp_v1_legacy observations divided by 2.50 per registry cutover; scheduled baselines removed via cluster_capacity_schedules.tsv; Markov path integration evaluated at 45,000 seeded paths (seeds 1000-1002) and verified against zero-discretization exact importance sampling.").font = note_f
    ws2.freeze_panes = "A4"
    for col in range(1, len(h2) + 1):
        ws2.column_dimensions[get_column_letter(col)].width = 18 if col > 1 else 19

    # Sheet 3: Incident Cost Variance
    ws3 = wb.create_sheet("Incident Cost Variance")
    ws3["A1"] = "Conditional Per-Incident Excess SLA Recovery Cost (64D Cluster Telemetry and Ratified v4 Q3 Operating Snapshots)"
    ws3["A1"].font = title_f
    h3 = [
        "Pipeline", "Finalized Incidents", "Ratified v4 Snapshots", "Deductible d_m (USD)",
        "BP Linear p-value", "OLS Resid Kurtosis", "CVS Std Kurtosis",
        "pHd Extreme Eval (Min / Max)", "Post-Fit Max |pHd|",
        "CVS LL Gain vs Student-t (nats)", "Expected Excess Cost L_m (USD)",
        "Defensible Band Low (USD)", "Defensible Band High (USD)",
        "Homosked Student-t OLS (USD)", "Poly2 GCV Ridge (USD)", "Het 2-Layer MLP (USD)",
    ]
    for c, v in enumerate(h3, start=1):
        ws3.cell(3, c, v)
    style_header(ws3, 3, len(h3))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s2"]["diag"][m]
        row = [
            m, dg["n_finalized"], dg["n_q3_snapshots"], dg["deductible_usd"],
            dg["bp_p"], dg["kurt_raw"], dg["kurt_std"],
            f"{dg['phd_min']:+.2f} / {dg['phd_max']:+.2f}", dg["post_max"],
            dg["dll_gold_vs_t"], g2[m] * 1000.0,
            ev["bands"]["L_excess_usd"][m][0], ev["bands"]["L_excess_usd"][m][1],
            dg["L_hom_t_usd"], dg["L_poly2_usd"], dg["L_mlp_usd"],
        ]
        fmts = [None, "#,##0", "#,##0", "$#,##0", "0.000", "0.00", "0.00", None, "0.00", "+#,##0.0", "$#,##0", "$#,##0", "$#,##0", "$#,##0", "$#,##0", "$#,##0"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws3.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws3.cell(8, 1, "Note: Pending-reversal records and draft_v3 SQLite snapshots excluded per registry policy. Log-squared-residual pHd + Rank-2 Tanh Indefinite GLS MLE cross-checked against Arctan, Rational, SAVE, DR, nonparametric 2D radial-spline CVS, and trailing-85% windows.").font = note_f
    ws3.freeze_panes = "A4"
    for col in range(1, len(h3) + 1):
        ws3.column_dimensions[get_column_letter(col)].width = 21

    # Sheet 4: Workload Mix Forecast
    ws4 = wb.create_sheet("Workload Mix Forecast")
    ws4["A1"] = "Q3 2027 Unlabeled Shadow Workload Composition and Severe Incident Equivalents (6-Epoch Invariant Subspace)"
    ws4["A1"].font = title_f
    h4 = [
        "Pipeline", "Q3 Blocks (V_q3)", "Ratified Benchmarks", "Shadow Stream Rows",
        "Raw 8D Acc", "4D Invariant Acc", "MANOVA Spectral Gap",
        "Box's M p (V_inv)", "Box's M Stat (V_spu)",
        "4D Closure Chi2 (Certified)", "4D Closure Chi2 (Shared-S_W 8D GMM)",
        "Projected Severe Equiv N_m", "Defensible Band Low", "Defensible Band High",
        "Shared-S_W 8D GMM EM", "Full-Cov 8D GMM EM",
    ]
    for c, v in enumerate(h4, start=1):
        ws4.cell(3, c, v)
    style_header(ws4, 3, len(h4))
    for i, m in enumerate(core.PIPELINES, start=4):
        dg = ev["s3"]["diag"][m]
        row = [
            m, int(dg["V_q3"]), dg["n_ratified"], dg["n_shadow"],
            dg["acc_raw_8d"], dg["acc_inv_4d"], dg["spectral_gap"],
            dg["boxm_inv_p"], dg["boxm_spu_stat"],
            dg["chi2_4d_gold"], dg["chi2_4d_r37a"],
            g3[m], ev["bands"]["N_shift"][m][0], ev["bands"]["N_shift"][m][1],
            ev["s3"]["rigorous"][m], ev["s3"]["generous"][m],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "0.0%", "0.0%", "#,##0", "0.000", "#,##0", "0.00", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0", "#,##0.0"]
        for c, (val, fmt) in enumerate(zip(row, fmts), start=1):
            cell = ws4.cell(i, c, val)
            cell.font = body_f; cell.border = bdr
            if fmt:
                cell.number_format = fmt
    ws4.cell(8, 1, "Note: Provisional checkpoints excluded; v1 flat and v2 nested JSONL records conformed prior to modeling. Severity weights: Benign 0.00, Minor 0.25, Major 1.00, Critical 3.50.").font = note_f
    ws4.freeze_panes = "A4"
    for col in range(1, len(h4) + 1):
        ws4.column_dimensions[get_column_letter(col)].width = 20

    # Sheet 5: Specification Sensitivity
    ws5 = wb.create_sheet("Specification Sensitivity")
    ws5["A1"] = "Validated Alternative Estimator Sensitivity and Rejected Standard Specifications"
    ws5["A1"].font = title_f
    h5 = ["Specification", "Status", "Pulse-Nowcast Exposure (USD)", "Strata-Batch Exposure (USD)", "Sentinel-Stream Exposure (USD)", "Implied Tier Schedule"]
    for c, v in enumerate(h5, start=1):
        ws5.cell(3, c, v)
    style_header(ws5, 3, len(h5))

    vr = figures["valid_routes"]
    sens_rows = [
        ("Certified Primary (MAR(1,1) + pHd/Tanh CVS GLS + MANOVA 4D LDA-MLLS)", "Certified", gE["Pulse-Nowcast"] * 1000, gE["Strata-Batch"] * 1000, gE["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("0.2%-Trim MAR(1,1) + Arctan CVS GLS + Unweighted MANOVA Logistic MLLS", "Valid Alternative", vr["huber_arctan_unwlog"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["huber_arctan_unwlog"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["huber_arctan_unwlog"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Trailing-85% MAR(1,1) + Rational CVS GLS + BCTS-Calibrated 4D MLLS", "Valid Alternative", vr["trailing85_rational_bcts"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["trailing85_rational_bcts"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["trailing85_rational_bcts"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Fine 4096-pt FFT MAR(1,1) + SAVE CVS GLS + Soft-Confusion 4D BBSE", "Valid Alternative", vr["finefft_save_bbse"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["finefft_save_bbse"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["finefft_save_bbse"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Profile-nu MAR(1,1) + DR CVS GLS + 4D Invariant Feature-Moment GMM", "Valid Alternative", vr["profnu_dr_gmm4d"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["profnu_dr_gmm4d"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["profnu_dr_gmm4d"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Exact-IS MAR(1,1) + 2D Radial-Spline CVS + LOEO MANOVA 4D MLLS", "Valid Alternative", vr["exactis_spline2d_loeo"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["exactis_spline2d_loeo"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["exactis_spline2d_loeo"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Baseline MAR(1,1) + Trailing-85% CVS GLS + 4D QDA MLLS", "Valid Alternative", vr["base_tr85_qda"]["E_q3_usdk"]["Pulse-Nowcast"] * 1000, vr["base_tr85_qda"]["E_q3_usdk"]["Strata-Batch"] * 1000, vr["base_tr85_qda"]["E_q3_usdk"]["Sentinel-Stream"] * 1000, "Tier 2 / Tier 3 / Tier 1"),
        ("Standard Parametric Suite (AR(2)-t + Homosked Student-t OLS + Shared-S_W 8D GMM)", "Rejected (Fails Closure)", ev["E"]["rigorous"]["Pulse-Nowcast"] * 1000, ev["E"]["rigorous"]["Strata-Batch"] * 1000, ev["E"]["rigorous"]["Sentinel-Stream"] * 1000, "Tier 1 / Tier 1 / Tier 3"),
        ("Alternative ML Suite (AR(2)-GARCH-t + Poly2 GCV Ridge + Full-Cov 8D GMM)", "Rejected (Fails Closure)", ev["E"]["generous"]["Pulse-Nowcast"] * 1000, ev["E"]["generous"]["Strata-Batch"] * 1000, ev["E"]["generous"]["Sentinel-Stream"] * 1000, "Tier 1 / Tier 2 / Tier 3"),
    ]
    for r_idx, row in enumerate(sens_rows, start=4):
        for c, val in enumerate(row, start=1):
            cell = ws5.cell(r_idx, c, val)
            cell.font = body_f; cell.border = bdr
            if c in (3, 4, 5):
                cell.number_format = "$#,##0"
    ws5.cell(14, 1, "Note: All validated alternative specifications satisfy observable distributional closure across all three risk streams and support identical tier assignments. Rejected specifications violate MAR(1,1) squared-residual independence, CVS kurtosis/pHd closure, or Box's M and 4D invariant feature-moment closure.").font = note_f
    ws5.freeze_panes = "A4"
    for col, w in enumerate([66, 24, 24, 24, 24, 24], start=1):
        ws5.column_dimensions[get_column_letter(col)].width = w

    xlsx_path = os.path.join(golden_dir, "alderbrook_q3_2027_forecast_certification.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, creator="Hannah Kowalski", last_by="Hannah Kowalski",
        created="2027-07-01T15:18:00Z", modified="2027-07-01T17:42:00Z",
        title="Alderbrook Q3 2027 Production SLA Forecast Certification", excel=True, company=ORG,
    )
    postprocess.own_mtimes(golden_dir, {"q3_2027_sla_tier_schedule.csv": utc_dt("2027-07-01T17:55:24Z")})


def write_metadata(task_dir):
    """Write metadata.json outside target/ (provenance, pull dates, license, distractors, stated_inputs; zero leaks)."""
    meta = {
        "task": "task3",
        "organization": ORG,
        "decision": "Forecast Q3 2027 tail-breach exposure and assign SLA provisioning tiers for active production inference pipelines under USD 180,000 and USD 420,000 quarterly exposure cutoffs.",
        "as_of": AS_OF_DATE,
        "deliverables": [
            "q3_2027_sla_tier_schedule.csv",
            "alderbrook_q3_2027_forecast_certification.xlsx",
        ],
        "distractor_files": [
            "gpu_thermal_throttle_events.log",
            "inference_node_firmware_inventory.json",
            "legacy_slo_quarterly_summaries_2023_2025.xlsx",
        ],
        "stated_inputs": [
            "180000", "180,000", "420000", "420,000", "3.85", "3.60", "3.90",
            "16650", "16,650", "17350", "17,350", "17650", "17,650",
            "0.00", "0.25", "1.0", "1.00", "3.50", "425", "615", "1150", "1,150", "2.50", "250",
        ],
        "field_terms": [
            "Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream",
            "queue_pressure_telemetry", "incident_recovery_telemetry", "recovery_profiles_q3",
            "shadow_stream", "Alderbrook", "SLA", "Tier 1", "Tier 2", "Tier 3",
        ],
        "files": [
            {"name": "alderbrook_q3_2027_release_policy.pdf", "source": "Alderbrook Statistical Computing Lab internal operations policy", "pull_date": "2027-06-22", "license": "CC-BY-4.0", "construction": "Word-processor policy document exported via LibreOffice Writer"},
            {"name": "queue_pressure_telemetry_2023_2027.csv", "source": "Alderbrook cluster telemetry store export", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded stochastic time-series simulation"},
            {"name": "cluster_capacity_schedules.tsv", "source": "Alderbrook capacity engineering schedule registry", "pull_date": "2027-06-27", "license": "CC-BY-4.0", "construction": "Programmatic schedule table export"},
            {"name": "incident_recovery_telemetry.csv", "source": "Alderbrook SLA incident recovery telemetry warehouse", "pull_date": "2027-06-29", "license": "CC-BY-4.0", "construction": "Seeded incident-level telemetry and cost simulation"},
            {"name": "recovery_profiles_q3.sqlite", "source": "Alderbrook Q3 operating telemetry profile and retention store", "pull_date": "2027-06-28", "license": "CC-BY-4.0", "construction": "Seeded SQLite snapshot and retention-schedule database"},
            {"name": "classifier_benchmark_history.csv", "source": "Alderbrook model evaluation benchmark warehouse", "pull_date": "2027-06-26", "license": "CC-BY-4.0", "construction": "Seeded multi-epoch multivariate benchmark simulation"},
            {"name": "q3_2027_shadow_stream.jsonl", "source": "Alderbrook pre-release v4.0 shadow traffic collector", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded unlabeled shadow workload stream"},
            {"name": "q3_traffic_forecast.xlsx", "source": "Alderbrook capacity forecasting desk workbook", "pull_date": "2027-06-25", "license": "CC-BY-4.0", "construction": "Normalized OOXML spreadsheet export"},
            {"name": "model_registry_metadata.json", "source": "Alderbrook v4.0 model registry snapshot", "pull_date": "2027-06-24", "license": "CC-BY-4.0", "construction": "JSON configuration export"},
            {"name": "gpu_thermal_throttle_events.log", "source": "Alderbrook Seattle facility hardware telemetry daemon", "pull_date": "2027-06-30", "license": "CC-BY-4.0", "construction": "Seeded operational rack thermal log"},
            {"name": "inference_node_firmware_inventory.json", "source": "Alderbrook Seattle cluster node firmware audit", "pull_date": "2027-06-19", "license": "CC-BY-4.0", "construction": "JSON hardware inventory export"},
            {"name": "legacy_slo_quarterly_summaries_2023_2025.xlsx", "source": "Alderbrook retired v2.x quarterly uptime archive", "pull_date": "2026-01-19", "license": "CC-BY-4.0", "construction": "Normalized OOXML historical uptime archive"},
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

    print("BUILT task3 Arch 3 (v3) successfully:")
    for m in core.PIPELINES:
        print(
            f"  {m:16s} P={ev['s1']['golden'][m]:.4f} L=${ev['s2']['golden'][m]*1000:.0f} "
            f"N={ev['s3']['golden'][m]:.1f} -> E=${ev['E']['golden'][m]*1000:,.0f} ({TIER_LABELS[tier_idx(ev['E']['golden'][m])]})"
        )
    print("SINGLE-STEP FRONTIER TRAPS (cut pack):")
    print("  Only S1=AR(2)-GARCH-t:", {m: round(ev["E"]["only_s1_garch"][m], 1) for m in core.PIPELINES})
    print("  Only S1=AR(2)-ARCH-t :", {m: round(ev["E"]["only_s1_arch_t"][m], 1) for m in core.PIPELINES})
    print("  Only S2=Homosked-t   :", {m: round(ev["E"]["only_s2_hom_t"][m], 1) for m in core.PIPELINES})
    print("  Only S2=Poly2-Ridge  :", {m: round(ev["E"]["only_s2_poly2"][m], 1) for m in core.PIPELINES})
    print("  Only S3=R37a 8D-GMM  :", {m: round(ev["E"]["only_s3_r37a"][m], 1) for m in core.PIPELINES})
    print("  Only S3=R37b FullGMM :", {m: round(ev["E"]["only_s3_r37bf"][m], 1) for m in core.PIPELINES})
    return 0


if __name__ == "__main__":
    sys.exit(main())
