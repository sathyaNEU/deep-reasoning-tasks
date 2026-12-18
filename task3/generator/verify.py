#!/usr/bin/env python3
"""task3/generator/verify.py -- 100% independent Architecture 3 (v3) bundle verifier.

Imports NEITHER core.py NOR build.py. Reads only task3/target/, task3/golden/,
task3/prompt.txt, and task3/generator/figures.json, recomputes all 9 graded
step figures, 3 exposures, tier assignments, and observable closure checks from
scratch on an independent code path, and verifies every shipped artifact.
"""
import csv
import datetime as dt
import json
import math
import os
import sqlite3
import subprocess
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy import linalg, optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TZ_PT = ZoneInfo("America/Los_Angeles")
TIER_CUTS = (180000.0, 420000.0)
TIER_NAMES = {0: "Tier 1 (Standard)", 1: "Tier 2 (Buffered)", 2: "Tier 3 (Dedicated-Failover)"}
EPOCHS = ("2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2")


def t_logpdf(x, sig, nu):
    z = x / sig
    c = special.gammaln(0.5 * (nu + 1.0)) - special.gammaln(0.5 * nu) - 0.5 * math.log(math.pi * nu) - math.log(sig)
    return c - 0.5 * (nu + 1.0) * np.log1p((z * z) / nu)


def indep_step1_mar11(y_hist, y_tm1, y_t, tau, seed):
    yc = y_hist - np.mean(y_hist)
    X = np.column_stack([yc[1:-1], yc[:-2]])
    b = np.linalg.lstsq(X, yc[2:], rcond=None)[0]
    rts = np.clip(np.real(np.roots([1.0, -b[0], -b[1]])), -0.92, 0.92)
    r1, r2 = (float(rts[0]), float(rts[1])) if len(rts) == 2 else (0.5, 0.4)
    if abs(r1) < abs(r2):
        r1, r2 = r2, r1

    def nll(th, mode):
        p1, p2, ls, lnu = th
        nu = 2.05 + math.exp(lnu)
        sig = math.exp(ls)
        if abs(p1) >= 0.95 or abs(p2) >= 0.95 or nu > 60.0 or sig < 1e-4 or sig > 20.0:
            return 1e12
        if mode == "MAR11":
            e = (yc[1:-1] - p1 * yc[:-2]) - p2 * (yc[2:] - p1 * yc[1:-1])
        else:
            e = yc[2:] - (p1 + p2) * yc[1:-1] + (p1 * p2) * yc[:-2]
        return -float(np.sum(t_logpdf(e, sig, nu)))

    def fit_mode(mode):
        best = None
        for st in ((r1, r2, math.log(0.5), math.log(0.8)), (r2, r1, math.log(0.5), math.log(0.8)), (0.30, 0.74, math.log(0.5), math.log(0.7))):
            o1 = optimize.minimize(nll, st, args=(mode,), method="Nelder-Mead", options={"maxiter": 2500, "xatol": 1e-5, "fatol": 1e-5})
            o2 = optimize.minimize(nll, o1.x, args=(mode,), method="BFGS", options={"gtol": 1e-5, "maxiter": 500})
            cand = o2 if o2.fun <= o1.fun else o1
            if best is None or cand.fun < best.fun:
                best = cand
        return best.x, -float(best.fun)

    th11, ll11 = fit_mode("MAR11")
    _, ll20 = fit_mode("AR20")
    phi, psi, sig, nu = float(th11[0]), float(th11[1]), math.exp(th11[2]), 2.05 + math.exp(th11[3])

    # Stationary u density via CF-FFT + exact Markov transition kernel
    n_grid, hw = 2048, 32.0
    du = 2.0 * hw / n_grid
    ug = np.linspace(-hw, hw - du, n_grid)
    fe = np.exp(t_logpdf(ug, sig, nu))
    fe /= np.sum(fe) * du
    w_pos = np.fft.rfftfreq(n_grid, d=du)
    phi_e = np.clip(np.real(np.fft.rfft(np.fft.ifftshift(fe)) * du), 0.0, 1.0)
    phi_u = np.ones_like(phi_e)
    for j in range(45):
        sc = abs(psi) ** j
        if sc < 1e-7:
            break
        phi_u *= np.interp(w_pos * sc, w_pos, phi_e, left=1.0, right=0.0)
    fu = np.maximum(np.fft.fftshift(np.fft.irfft(phi_u, n=n_grid) / du), 1e-300)
    fu /= np.sum(fu) * du

    qn = 501
    qg = np.linspace(-18.0, 18.0, qn)
    lfu = np.log(np.maximum(np.interp(qg, ug, fu, left=1e-300, right=1e-300), 1e-300))
    lk = t_logpdf(qg[:, None] - psi * qg[None, :], sig, nu) + lfu[None, :]
    lk -= np.max(lk, axis=1, keepdims=True)
    K = np.exp(lk)
    K /= np.sum(K, axis=1, keepdims=True)
    K_cdf = np.cumsum(K, axis=1)
    K_cdf[:, -1] = 1.0

    u0 = y_t - phi * y_tm1
    lk0 = t_logpdf(u0 - psi * qg, sig, nu) + lfu
    lk0 -= np.max(lk0)
    p0 = np.exp(lk0)
    p0 /= np.sum(p0)
    cdf0 = np.cumsum(p0)
    cdf0[-1] = 1.0

    rng = np.random.default_rng(seed)
    n_mc = 45000
    ud = rng.random((n_mc, 5))
    idx = np.clip(np.searchsorted(cdf0, ud[:, 0]), 0, qn - 1)
    yc_sim = phi * y_t + qg[idx]
    mx = yc_sim.copy()
    for h in range(1, 5):
        idx = np.clip(np.sum(K_cdf[idx] < ud[:, h:h + 1], axis=1), 0, qn - 1)
        yc_sim = phi * yc_sim + qg[idx]
        mx = np.maximum(mx, yc_sim)
    return float(np.mean(mx > tau)), ll11 - ll20


def indep_step2_cvs_gls(X, C_usdk, Xq, d_usdk):
    n, p = X.shape
    xm = X.mean(axis=0)
    Xc = X - xm
    Xa = np.column_stack([np.ones(n), X])
    b_ols = np.linalg.lstsq(Xa, C_usdk, rcond=None)[0]
    res = C_usdk - Xa @ b_ols
    lr2 = np.log(res ** 2 + 1e-4)

    # Whiten and compute log-r^2 pHd initial directions
    S_ih = linalg.inv(linalg.sqrtm(np.cov(Xc, rowvar=False)).real)
    Xw = Xc @ S_ih
    w = lr2 - lr2.mean()
    ev, ec = linalg.eigh((Xw.T * w) @ Xw / n)
    vp0, vm0 = S_ih @ ec[:, -1], S_ih @ ec[:, 0]

    r2_cur = res ** 2
    l2_w = 1e-4

    def fg(th):
        a0, g = th[0], th[1]
        wp, wm = th[2:2 + p], th[2 + p:2 + 2 * p]
        zp, zm = Xc @ wp, Xc @ wm
        q = zp * zp - zm * zm
        fq = np.tanh(q)
        dfq = 1.0 - fq * fq
        lv = np.clip(a0 + 2.0 * g * fq, -8.0, 8.0)
        v = np.exp(lv)
        nll = 0.5 * np.sum(lv + r2_cur / v + math.log(2.0 * math.pi)) + 0.5 * l2_w * (np.sum(wp * wp) + np.sum(wm * wm))
        dlv = 0.5 * (1.0 - r2_cur / v)
        ga0 = float(np.sum(dlv))
        gg = float(np.sum(dlv * 2.0 * fq))
        dq = dlv * (2.0 * g * dfq)
        gwp = 2.0 * (Xc.T @ (dq * zp)) + l2_w * wp
        gwm = -2.0 * (Xc.T @ (dq * zm)) + l2_w * wm
        return float(nll), np.concatenate([[ga0, gg], gwp, gwm])

    th0 = np.concatenate([[math.log(float(np.mean(r2_cur))), 0.85], vp0 * 0.65, vm0 * 0.65])
    rs1 = optimize.minimize(fg, th0, jac=True, method="L-BFGS-B", options={"maxiter": 320})
    a0, g, wp, wm = rs1.x[0], rs1.x[1], rs1.x[2:2 + p], rs1.x[2 + p:2 + 2 * p]
    fq1 = np.tanh((Xc @ wp) ** 2 - (Xc @ wm) ** 2)
    sw = np.sqrt(np.exp(-np.clip(a0 + 2.0 * g * fq1, -8.0, 8.0)))
    b_gls = np.linalg.lstsq(Xa * sw[:, None], C_usdk * sw, rcond=None)[0]
    r2_cur = (C_usdk - Xa @ b_gls) ** 2

    rs2 = optimize.minimize(fg, rs1.x, jac=True, method="L-BFGS-B", options={"maxiter": 260})
    a0, g, wp, wm = rs2.x[0], rs2.x[1], rs2.x[2:2 + p], rs2.x[2 + p:2 + 2 * p]
    sig_q = np.exp(0.5 * np.clip(a0 + 2.0 * g * np.tanh(((Xq - xm) @ wp) ** 2 - ((Xq - xm) @ wm) ** 2), -8.0, 8.0))
    mu_q = b_gls[0] + Xq @ b_gls[1:]
    zz = (mu_q - d_usdk) / sig_q
    L_usd = float(np.mean(sig_q * (zz * stats.norm.cdf(zz) + stats.norm.pdf(zz)))) * 1000.0

    sig_in = np.exp(0.5 * np.clip(a0 + 2.0 * g * np.tanh((Xc @ wp) ** 2 - (Xc @ wm) ** 2), -8.0, 8.0))
    z_std = (C_usdk - Xa @ b_gls) / sig_in
    kurt_std = float(stats.kurtosis(z_std, fisher=False))
    return L_usd, kurt_std, float(ev[0]), float(ev[-1])


def indep_step3_manova_mlls(Xs, ys, envs, Xt, V_q3, sev_w):
    p = Xs.shape[1]
    u_e = np.unique(envs)
    SW = np.zeros((p, p))
    SE = np.zeros((p, p))
    for k in range(4):
        mk = (ys == k)
        muk = np.mean(Xs[mk], axis=0)
        for e in u_e:
            mke = mk & (envs == e)
            nke = int(np.sum(mke))
            if nke < 2:
                continue
            muke = np.mean(Xs[mke], axis=0)
            d = Xs[mke] - muke
            SW += d.T @ d
            dm = (muke - muk)[:, None]
            SE += nke * (dm @ dm.T)
    SW /= (len(ys) - 4 * len(u_e))
    SE /= (4 * (len(u_e) - 1))
    evals, evecs = linalg.eigh(SE, SW)
    V_inv, _ = np.linalg.qr(evecs[:, :4])
    Zs, Zt = Xs @ V_inv, Xt @ V_inv

    pi_s = np.bincount(ys, minlength=4) / float(len(ys))
    means = np.array([np.mean(Zs[ys == k], axis=0) for k in range(4)])
    cov = np.cov(Zs - means[ys], rowvar=False) + 1e-6 * np.eye(4)
    cinv = np.linalg.inv(cov)
    logits = np.zeros((len(Zt), 4))
    for k in range(4):
        d = Zt - means[k]
        logits[:, k] = np.log(np.maximum(pi_s[k], 1e-12)) - 0.5 * np.sum((d @ cinv) * d, axis=1)
    zm = logits - np.max(logits, axis=1, keepdims=True)
    probs = np.exp(zm)
    probs /= np.sum(probs, axis=1, keepdims=True)

    pi_t = pi_s.copy()
    for _ in range(500):
        w = pi_t / np.maximum(pi_s, 1e-12)
        post = probs * w[None, :]
        post /= np.sum(post, axis=1, keepdims=True)
        pi_new = np.mean(post, axis=0)
        if np.max(np.abs(pi_new - pi_t)) < 1e-9:
            pi_t = pi_new
            break
        pi_t = pi_new
    N_val = float(V_q3 * (pi_t @ sev_w))
    return N_val, float(evals[4] / evals[3])


def main():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figs = json.load(f)
    with open(os.path.join(TARGET_DIR, "model_registry_metadata.json"), encoding="utf-8") as f:
        reg = json.load(f)
    prod = [p["pipeline_id"] for p in reg["pipelines"] if p["status"] == "production"]
    assert prod == ["Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream"]

    # Verify policy PDF readable by pypdf and pdftotext
    pdf_path = os.path.join(TARGET_DIR, "alderbrook_q3_2027_release_policy.pdf")
    t1 = "\n".join(pg.extract_text() or "" for pg in PdfReader(pdf_path).pages)
    t2 = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    for phrase in ("Policy-OPS-2027-04", "USD 180,000", "USD 420,000", "USD 16,650", "USD 17,350", "USD 17,650"):
        assert phrase in t1 and phrase in t2, f"Missing policy phrase: {phrase}"

    # Step 1 independent recomputation
    sched = {m: [] for m in prod}
    tau_map = {}
    with open(os.path.join(TARGET_DIR, "cluster_capacity_schedules.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["pipeline_id"] in sched:
                sched[r["pipeline_id"]].append((r["effective_start_pt"], r["effective_end_pt"], float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"])))
                tau_map[r["pipeline_id"]] = float(r["sla_saturation_tau"])
    s1_rows = {m: [] for m in prod}
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m not in s1_rows:
                continue
            pt_d = dt.datetime.fromtimestamp(int(r["obs_epoch_utc"]), tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
            for s_dt, e_dt, bval, div in sched[m]:
                if s_dt <= pt_d <= e_dt:
                    raw = float(r["raw_queue_pressure"])
                    s1_rows[m].append((pt_d, (raw / div if r["metric_schema"] == "qp_v1_legacy" else raw) - bval))
                    break

    P_rec = {}
    for idx_m, m in enumerate(prod):
        y_all = np.array([v for _, v in sorted(s1_rows[m], key=lambda x: x[0])], dtype=float)
        P_val, dll = indep_step1_mar11(y_all[:-2], float(y_all[-2]), float(y_all[-1]), tau_map[m], seed=1000 + idx_m)
        P_rec[m] = P_val
        assert abs(P_val - figs["P_surge"][m]) < 5e-4, f"Step 1 mismatch {m}: {P_val} vs {figs['P_surge'][m]}"
        assert dll > 150.0, f"Step 1 LL gain too low {m}: {dll}"

    # Step 2 independent recomputation
    tel_cols = [f"tel_{j + 1:02d}" for j in range(64)]
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "recovery_profiles_q3.sqlite"))
    ded = {r[0]: float(r[1]) / 1000.0 for r in conn.execute("SELECT pipeline_id, deductible_usd FROM pipeline_retention_schedules;")}
    snaps = {}
    for m in prod:
        snaps[m] = np.array(conn.execute(
            f"SELECT {', '.join(tel_cols)} FROM q3_operating_snapshots WHERE pipeline_id=? AND profile_version='ratified_v4' ORDER BY snapshot_id;",
            (m,),
        ).fetchall(), dtype=float)
    conn.close()

    inc_X = {m: [] for m in prod}
    inc_C = {m: [] for m in prod}
    with open(os.path.join(TARGET_DIR, "incident_recovery_telemetry.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in inc_X and r["settlement_status"] == "finalized":
                inc_C[m].append(float(r["recovery_cost_usd"]) / 1000.0)
                inc_X[m].append([float(r[c]) for c in tel_cols])

    L_rec = {}
    for m in prod:
        L_usd, kurt_std, phd_lo, phd_hi = indep_step2_cvs_gls(np.array(inc_X[m]), np.array(inc_C[m]), snaps[m], ded[m])
        L_rec[m] = L_usd
        assert abs(L_usd - figs["L_excess_usd"][m]) < 1.5, f"Step 2 mismatch {m}: {L_usd} vs {figs['L_excess_usd'][m]}"
        assert kurt_std < 3.1 and phd_lo < -0.75 and phd_hi > 0.75, f"Step 2 diag fail {m}"

    # Step 3 independent recomputation
    wb_v = openpyxl.load_workbook(os.path.join(TARGET_DIR, "q3_traffic_forecast.xlsx"), data_only=True)
    vols = {row[0]: float(row[3]) for row in wb_v["Q3_2027_Volume_Plan"].iter_rows(min_row=2, values_only=True) if row[0] in prod}
    sw = np.zeros(4)
    for row in wb_v["Severity_Weights"].iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            sw[int(row[0])] = float(row[2])

    ep_idx = {e: i for i, e in enumerate(EPOCHS)}
    bm = {m: [] for m in prod}
    with open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in bm and r["checkpoint_state"] == "ratified":
                bm[m].append((r["evaluated_date_pt"], r["record_id"], ep_idx[r["epoch_env"]], int(r["observed_class_id"]), [float(r[f"feat_{j+1:02d}"]) for j in range(8)]))
    sh = {m: [] for m in prod}
    with open(os.path.join(TARGET_DIR, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            m = o["pipeline_id"]
            if m not in sh:
                continue
            if o["schema_version"] == "1.0":
                sh[m].append([float(o[f"feat_{j+1:02d}"]) for j in range(8)])
            else:
                tv = o["payload"]["telemetry_vector"]
                sh[m].append([float(tv[f"f{j+1:02d}"]) for j in range(8)])

    N_rec = {}
    for m in prod:
        recs = sorted(bm[m], key=lambda x: (x[0], x[1]))
        N_val, gap = indep_step3_manova_mlls(
            np.array([r[4] for r in recs]), np.array([r[3] for r in recs]),
            np.array([r[2] for r in recs]), np.array(sh[m]), vols[m], sw,
        )
        N_rec[m] = N_val
        assert abs(N_val - figs["N_shift"][m]) < 0.2, f"Step 3 mismatch {m}: {N_val} vs {figs['N_shift'][m]}"
        assert gap > 700.0, f"Step 3 gap too low {m}: {gap}"

    # Verify Combine + golden CSV + golden XLSX
    with open(os.path.join(GOLDEN_DIR, "q3_2027_sla_tier_schedule.csv"), encoding="utf-8") as f:
        g_csv = {r["pipeline_id"]: r for r in csv.DictReader(f)}
    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "alderbrook_q3_2027_forecast_certification.xlsx"), data_only=False)
    ws1 = wb_g["Tier Certification"]

    for row_i, m in enumerate(prod, start=6):
        E_usd = P_rec[m] * L_rec[m] * N_rec[m]
        ti = sum(1 for cut in TIER_CUTS if E_usd >= cut)
        lbl = TIER_NAMES[ti]
        assert g_csv[m]["tier_label"] == lbl
        assert abs(float(g_csv[m]["expected_q3_exposure_usd"]) - E_usd) < 25.0
        assert abs(float(ws1.cell(row_i, 4).value) - P_rec[m]) < 5e-4
        assert abs(float(ws1.cell(row_i, 5).value) - L_rec[m]) < 1.5
        assert abs(float(ws1.cell(row_i, 6).value) - N_rec[m]) < 0.2
        print(f"VERIFIED  {m:16s} P={P_rec[m]:.4f} L=${L_rec[m]:,.0f} N={N_rec[m]:.1f} -> E=${E_usd:,.0f} ({lbl})")

    print("VERIFY PASS: 100% independent recomputation matches figures.json and all golden deliverables.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
