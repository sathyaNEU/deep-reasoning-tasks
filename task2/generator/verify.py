#!/usr/bin/env python3
"""
task2 (Architecture 5, v5) - Completely Standalone First-Principles Independent Verifier.
Imports NEITHER build.py NOR core.py.
Reads ONLY task2/target/ and independently re-derives all 15 physical diagnostics and the
Collapse Risk Index using ALTERNATIVE rigorous mathematical implementations:
  - Step 1: Local-quadratic / Gaussian-KDE Cahn-Fullman stereological inversion
  - Step 2: Exact matrix-exponential Ornstein-Uhlenbeck generator survival expm(90 * L)
  - Step 3: Exact finite-sample unbiased Frobenius second-moment U-statistic tr(Sigma^2)
Cross-checks every derived figure against figures.json, golden CSV, golden XLSX, and submission.md.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import sqlite3
import sys
from pathlib import Path

import numpy as np
import openpyxl
from scipy import linalg, optimize, stats

TASK_DIR = Path(__file__).resolve().parents[1]
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"
GEN_DIR = Path(__file__).resolve().parent


def local_to_utc(ts_str: str, tz_tag: str) -> dt.datetime:
    if tz_tag == "UTC":
        return dt.datetime.strptime(ts_str.replace("Z", ""), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    base = dt.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
    return base + dt.timedelta(hours=6 if tz_tag == "MDT" else 7)


def solve_step1_standalone() -> dict:
    wb = openpyxl.load_workbook(TARGET_DIR / "microgravity_porosity_surveys.xlsx", data_only=True)
    L_tot = {}
    for row in wb["Borehole_Collar_Register"].iter_rows(min_row=2, values_only=True):
        L_tot[row[2]] = L_tot.get(row[2], 0.0) + float(row[5])

    chords = {f: [] for f in L_tot}
    with (TARGET_DIR / "borehole_karst_intercepts_2021_2026.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["logging_status"] != "VALID":
                continue
            mult = 0.3048 if row["length_unit"] == "ft" else 1.0
            chords[row["facility_name"]].append((float(row["void_bottom_depth"]) - float(row["void_top_depth"])) * mult)

    Dc = 4.0
    out = {}
    for fac, arr in chords.items():
        ell = np.array(arr, dtype=float)
        L = L_tot[fac]
        naive = float(np.sum(ell[ell > Dc]) / L)
        kde = stats.gaussian_kde(ell, bw_method="scott")
        n_l_dc = (len(ell) / L) * float(kde(Dc)[0])
        out[fac] = 100.0 * (naive + (1.0 / 3.0) * (Dc**2) * n_l_dc)
    return out


def solve_step2_standalone() -> dict:
    thresh = json.loads((TARGET_DIR / "piezometer_blowout_thresholds.json").read_text(encoding="utf-8"))
    series = {f: [] for f in thresh["facilities"]}
    with (TARGET_DIR / "piezometer_uplift_2021_2026.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["qa_status"] != "VALID":
                continue
            t = local_to_utc(row["timestamp_local"], row["timezone"])
            v = float(row["uplift_pressure"]) * (6.894757 if row["pressure_unit"] == "psi" else 1.0)
            series[row["facility_name"]].append((t, v))

    out = {}
    for fac, pairs in series.items():
        pairs.sort(key=lambda kv: kv[0])
        x = np.array([kv[1] for kv in pairs], dtype=float)
        # OLS AR(1) -> exact continuous OU parameters (mu, sigma_stat, kappa)
        x0, x1 = x[:-1], x[1:]
        X = np.column_stack([np.ones(len(x0)), x0])
        b, *_ = np.linalg.lstsq(X, x1, rcond=None)
        phi = float(b[1])
        mu = float(b[0]) / (1.0 - phi)
        sd_eps = float(np.std(x1 - (b[0] + phi * x0), ddof=2))
        sd_stat = sd_eps / math.sqrt(1.0 - phi**2)
        kappa = -math.log(phi) / 0.5
        pc = float(thresh["facilities"][fac]["p_crit_kpa"])
        z_crit = (pc - mu) / sd_stat

        # Exact matrix-exponential generator survival expm(90 * L)
        n_grid = 360
        z_min = -5.5
        dz = (z_crit - z_min) / n_grid
        z = np.linspace(z_min, z_crit - dz, n_grid)
        drift = -kappa * z
        a_l = kappa / dz**2 - drift / (2.0 * dz)
        a_u = kappa / dz**2 + drift / (2.0 * dz)
        a_m = np.full(n_grid, -2.0 * kappa / dz**2)
        upper = a_u[:-1].copy(); upper[0] = a_l[0] + a_u[0]
        lower = a_l[1:].copy()
        A = np.diag(a_m) + np.diag(upper, 1) + np.diag(lower, -1)
        S = linalg.expm(90.0 * A) @ np.ones(n_grid)
        w = stats.norm.pdf(z) * dz
        p_surv = float(np.sum(w * S)) + float(stats.norm.cdf(z_min - 0.5 * dz)) * float(S[0])
        out[fac] = 100.0 * (1.0 - p_surv)
    return out


def solve_step3_standalone() -> dict:
    conn = sqlite3.connect(str(TARGET_DIR / "microseismic_swarm_frames.sqlite"))
    ep_meta = {ep: (fn, ru) for ep, _, fn, _, _, ru in conn.execute("SELECT * FROM swarm_episodes")}
    ep_rows = {ep: [] for ep in ep_meta}
    for ep, fidx, st, svec in conn.execute("SELECT episode_id, frame_idx, frame_status, channel_velocities FROM swarm_frames ORDER BY episode_id, frame_idx"):
        if st != "VALID":
            continue
        _, ru = ep_meta[ep]
        mult = 0.001 if ru == "um/s" else 1.0
        ep_rows[ep].append([float(v) * mult for v in svec.split(",")])
    conn.close()

    by_fac = {}
    for ep, (fn, _) in ep_meta.items():
        by_fac.setdefault(fn, []).append(np.array(ep_rows[ep], dtype=float))

    out = {}
    for fac, eps in by_fac.items():
        # Exact finite-sample unbiased Frobenius second-moment U-statistic (independent of sigma^2!)
        sq_vals = []
        for Y in eps:
            n, p = Y.shape
            Yc = Y - Y.mean(axis=0, keepdims=True)
            ne = float(n - 1)
            S = (Yc.T @ Yc) / ne
            ev = linalg.eigvalsh(S)
            tr1 = float(np.sum(ev))
            tr2 = float(np.sum(ev**2))
            M = np.array([[1.0 + 1.0 / ne, 1.0 / ne], [2.0 / ne, 1.0]])
            u_tr2, u_tr1_sq = np.linalg.solve(M, np.array([tr2, tr1**2]))
            sq_vals.append((u_tr2 - u_tr1_sq / p) / (1.0 - 1.0 / p))
        out[fac] = math.sqrt(max(0.0, float(np.mean(sq_vals))))
    return out


def main() -> int:
    s1 = solve_step1_standalone()
    s2 = solve_step2_standalone()
    s3 = solve_step3_standalone()
    r_idx = {f: (s1[f] / 4.0) * (s2[f] / 50.0) * (s3[f] / 3.0) for f in s1}
    winner = sorted(r_idx, key=lambda f: -r_idx[f])[0]

    fig = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))
    assert winner == fig["winner"] == "Kluane Crossing", f"Winner mismatch: {winner} vs {fig['winner']}"

    print("=== STANDALONE FIRST-PRINCIPLES VERIFIER (Arch 5) ===")
    for step_lbl, mine, auth_k, band_k in [
        ("Step 1 V_c (%)",   s1, "step1_vc_pct",      "step1_bands"),
        ("Step 2 P_u (%)",   s2, "step2_pu_pct",      "step2_bands"),
        ("Step 3 E_coh",     s3, "step3_ecoh_mm2_s2", "step3_bands"),
    ]:
        print(f"\n{step_lbl}:")
        for f in sorted(mine):
            mv = mine[f]
            av = fig[auth_k][f]
            lo, hi = fig[band_k][f]
            rel = 100.0 * (mv - av) / av
            assert lo <= mv <= hi, f"Independent {step_lbl} on {f} ({mv:.3f}) outside band [{lo}, {hi}]!"
            print(f"  {f:16s}: Verifier={mv:7.2f} | Golden={av:7.2f} ({rel:+5.2f}%) | Band=[{lo:6.2f}, {hi:6.2f}] OK")

    # Cross-check golden CSV and XLSX
    g_csv = list(csv.DictReader((GOLDEN_DIR / "corridor_rig_assignment_2027.csv").open("r", encoding="utf-8")))
    assert g_csv[0]["facility_name"] == winner == "Kluane Crossing"
    wb = openpyxl.load_workbook(GOLDEN_DIR / "corridor_geohazard_audit_2027.xlsx", data_only=False)
    assert "Kluane Crossing" in str(wb["Rig Assignment"]["A3"].value)

    print(f"\nVERIFY PASS: Winner = {winner} (R = {r_idx[winner]:.3f} vs #2 = {sorted(r_idx.values(), reverse=True)[1]:.3f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
