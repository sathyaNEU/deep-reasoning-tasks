#!/usr/bin/env python3
"""task3/generator/verify.py -- Fully independent Architecture 2 (v2) bundle verifier.

Reads ONLY the shipped target/ files, golden/ deliverables, and generator/figures.json,
sharing ZERO code with core.py or build.py, and recomputes every graded figure from scratch.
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
EPOCHS = ("2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2")


def indep_t_logpdf(x, sigma, nu):
    z = x / sigma
    return (
        special.gammaln(0.5 * (nu + 1.0))
        - special.gammaln(0.5 * nu)
        - 0.5 * math.log(math.pi * nu)
        - math.log(sigma)
        - 0.5 * (nu + 1.0) * np.log1p((z * z) / nu)
    )


def indep_fit_mar11(y):
    yc = y - np.mean(y)
    X = np.column_stack([yc[1:-1], yc[:-2]])
    b = np.linalg.lstsq(X, yc[2:], rcond=None)[0]
    rts = np.clip(np.real(np.roots([1.0, -b[0], -b[1]])), -0.92, 0.92)
    r1, r2 = (float(rts[0]), float(rts[1])) if len(rts) == 2 else (0.5, 0.4)
    if abs(r1) < abs(r2):
        r1, r2 = r2, r1

    def obj(th):
        p1, p2, lsig, lnu = th
        nu = 2.05 + math.exp(lnu)
        sig = math.exp(lsig)
        if abs(p1) >= 0.95 or abs(p2) >= 0.95 or nu > 60.0 or sig < 1e-4 or sig > 20.0:
            return 1e12
        e = (yc[1:-1] - p1 * yc[:-2]) - p2 * (yc[2:] - p1 * yc[1:-1])
        return -float(np.sum(indep_t_logpdf(e, sig, nu)))

    best = None
    for st in ((r1, r2, math.log(0.5), math.log(0.8)), (r2, r1, math.log(0.5), math.log(0.8)),
               (0.30, 0.74, math.log(0.5), math.log(0.7)), (0.74, 0.35, math.log(0.5), math.log(0.7))):
        r = optimize.minimize(obj, st, method="Nelder-Mead", options={"maxiter": 2500, "xatol": 1e-5, "fatol": 1e-5})
        r2m = optimize.minimize(obj, r.x, method="BFGS", options={"gtol": 1e-5, "maxiter": 500})
        cand = r2m if r2m.fun <= r.fun else r
        if best is None or cand.fun < best.fun:
            best = cand
    p1, p2, lsig, lnu = best.x
    return float(p1), float(p2), float(math.exp(lsig)), float(2.05 + math.exp(lnu))


def indep_mar_exceed(phi, psi, sigma, nu, y_tm1, y_t, tau, seed):
    n_grid, hw = 2048, 32.0
    du = 2.0 * hw / n_grid
    ug = np.linspace(-hw, hw - du, n_grid)
    fe = np.exp(indep_t_logpdf(ug, sigma, nu))
    fe /= np.sum(fe) * du
    w = np.fft.rfftfreq(n_grid, d=du)
    pe = np.clip(np.real(np.fft.rfft(np.fft.ifftshift(fe)) * du), 0.0, 1.0)
    pu = np.ones_like(pe)
    for j in range(45):
        sc = abs(psi) ** j
        if sc < 1e-7:
            break
        pu *= np.interp(w * sc, w, pe, left=1.0, right=0.0)
    fu = np.maximum(np.fft.fftshift(np.fft.irfft(pu, n=n_grid) / du), 1e-300)
    fu /= np.sum(fu) * du

    qg = np.linspace(-18.0, 18.0, 501)
    lfu = np.log(np.maximum(np.interp(qg, ug, fu, left=1e-300, right=1e-300), 1e-300))
    lk = indep_t_logpdf(qg[:, None] - psi * qg[None, :], sigma, nu) + lfu[None, :]
    lk -= np.max(lk, axis=1, keepdims=True)
    K = np.exp(lk)
    K /= np.sum(K, axis=1, keepdims=True)
    K_cdf = np.cumsum(K, axis=1); K_cdf[:, -1] = 1.0

    u0 = y_t - phi * y_tm1
    lk0 = indep_t_logpdf(u0 - psi * qg, sigma, nu) + lfu
    lk0 -= np.max(lk0)
    p0 = np.exp(lk0); p0 /= np.sum(p0)
    c0 = np.cumsum(p0); c0[-1] = 1.0

    rng = np.random.default_rng(seed)
    ud = rng.random((45000, 5))
    idx = np.clip(np.searchsorted(c0, ud[:, 0]), 0, 500)
    yc = phi * y_t + qg[idx]
    mx = yc.copy()
    for h in range(1, 5):
        idx = np.clip(np.sum(K_cdf[idx] < ud[:, h : h + 1], axis=1), 0, 500)
        yc = phi * yc + qg[idx]
        mx = np.maximum(mx, yc)
    return float(np.mean(mx > tau))


def indep_gamma_pmf(xg, dx, mu, sd):
    a = (mu / sd) ** 2
    sc = (sd ** 2) / mu
    p = np.maximum(stats.gamma.cdf(xg + 0.5 * dx, a=a, scale=sc) - stats.gamma.cdf(np.maximum(xg - 0.5 * dx, 0.0), a=a, scale=sc), 0.0)
    p[0] = 0.0
    return p / max(float(np.sum(p)), 1e-300)


def indep_cp_fft_2gamma(S, lams, d):
    nfft = 2048
    dx = float(np.max(S)) * 1.18 / nfft
    xg = np.arange(nfft) * dx
    edges = np.quantile(lams, np.linspace(0.0, 1.0, 21))
    edges[0] -= 1e-6; edges[-1] += 1e-6
    bins = []
    for k in range(20):
        mk = (lams >= edges[k]) & (lams < edges[k + 1])
        sk = S[mk]
        idx = np.clip(np.round(sk / dx).astype(int), 0, nfft - 1)
        bins.append((float(np.mean(lams[mk])), int(np.sum(sk == 0.0)), idx[sk > 0.0]))

    def make_px(th):
        p2 = float(special.expit(th[0]))
        m1 = math.exp(th[1]); m2 = m1 + math.exp(th[2])
        cv1 = float(np.clip(math.exp(th[3]), 0.12, 1.4))
        cv2 = float(np.clip(math.exp(th[4]), 0.10, 1.4))
        if m2 > 35.0 or m1 < 0.05:
            return None
        return (1.0 - p2) * indep_gamma_pmf(xg, dx, m1, m1 * cv1) + p2 * indep_gamma_pmf(xg, dx, m2, m2 * cv2)

    def nll(th):
        px = make_px(th)
        if px is None:
            return 1e12
        fx = np.fft.rfft(px, n=nfft)
        tot = 0.0
        for lk, zc, pi in bins:
            pmf = np.maximum(np.fft.irfft(np.exp(lk * (fx - 1.0)), n=nfft), 1e-300)
            if zc > 0:
                tot += zc * lk
            tot -= float(np.sum(np.log(pmf[pi] / dx)))
        return tot

    starts = [
        [-0.7, math.log(0.38), math.log(6.2), math.log(0.45), math.log(0.24)],
        [0.1, math.log(0.55), math.log(8.2), math.log(0.42), math.log(0.18)],
        [-0.9, math.log(0.35), math.log(7.5), math.log(0.42), math.log(0.24)],
    ]
    best = min((optimize.minimize(nll, st, method="Nelder-Mead", options={"maxiter": 1400, "xatol": 1e-4, "fatol": 1e-3}) for st in starts), key=lambda r: r.fun)
    px = make_px(best.x)
    return float(np.sum(np.maximum(xg - d, 0.0) * px)) * 1000.0


def indep_manova_mlls(Xs, ys, envs, Xt):
    p = Xs.shape[1]
    u_e = np.unique(envs)
    Sw = np.zeros((p, p)); Se = np.zeros((p, p))
    for k in range(4):
        mk = (ys == k)
        muk = np.mean(Xs[mk], axis=0)
        for e in u_e:
            mke = mk & (envs == e)
            nke = int(np.sum(mke))
            if nke < 2:
                continue
            muke = np.mean(Xs[mke], axis=0)
            df = Xs[mke] - muke
            Sw += df.T @ df
            dm = (muke - muk)[:, None]
            Se += nke * (dm @ dm.T)
    Sw /= max(len(ys) - 4 * len(u_e), 1)
    Se /= max(4 * (len(u_e) - 1), 1)
    _, evecs = linalg.eigh(Se, Sw)
    Vinv, _ = np.linalg.qr(evecs[:, :4])
    Zs, Zt = Xs @ Vinv, Xt @ Vinv

    pi_s = np.bincount(ys, minlength=4) / float(len(ys))
    means = np.array([np.mean(Zs[ys == k], axis=0) for k in range(4)])
    cov = np.cov(Zs - means[ys], rowvar=False) + 1e-6 * np.eye(4)
    cinv = np.linalg.inv(cov)
    logits = np.zeros((len(Zt), 4))
    for k in range(4):
        d = Zt - means[k]
        logits[:, k] = np.log(np.maximum(pi_s[k], 1e-12)) - 0.5 * np.sum((d @ cinv) * d, axis=1)
    em = np.exp(logits - np.max(logits, axis=1, keepdims=True))
    pt = em / np.sum(em, axis=1, keepdims=True)

    pi_t = pi_s.copy()
    for _ in range(500):
        post = pt * (pi_t / np.maximum(pi_s, 1e-12))[None, :]
        post /= np.sum(post, axis=1, keepdims=True)
        pn = np.mean(post, axis=0)
        if np.max(np.abs(pn - pi_t)) < 1e-9:
            return pn
        pi_t = pn
    return pi_t


def main():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figs = json.load(f)
    with open(os.path.join(TARGET_DIR, "model_registry_metadata.json"), encoding="utf-8") as f:
        reg = json.load(f)
    pipes = [p["pipeline_id"] for p in reg["pipelines"] if p["status"] == "production"]
    assert pipes == ["Pulse-Nowcast", "Strata-Batch", "Sentinel-Stream"]

    # Policy PDF readability check
    pdf_p = os.path.join(TARGET_DIR, "alderbrook_q3_2027_release_policy.pdf")
    txt1 = "\n".join(p.extract_text() or "" for p in PdfReader(pdf_p).pages)
    txt2 = subprocess.check_output(["pdftotext", "-layout", pdf_p, "-"], text=True)
    for kw in ("180,000", "420,000", "3.85", "3.60", "3.90", "2,000", "2,250", "8,050", "3.50"):
        assert kw in txt1 and kw in txt2, f"Missing {kw} in policy PDF"

    # Step 1 independent recompute
    sched, taus = {m: [] for m in pipes}, {}
    with open(os.path.join(TARGET_DIR, "cluster_capacity_schedules.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["pipeline_id"] in sched:
                sched[r["pipeline_id"]].append((r["effective_start_pt"], r["effective_end_pt"], float(r["scheduled_capacity_baseline"]), float(r["metric_scale_divisor"])))
                taus[r["pipeline_id"]] = float(r["sla_saturation_tau"])
    ts_map = {m: [] for m in pipes}
    with open(os.path.join(TARGET_DIR, "queue_pressure_telemetry_2023_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in ts_map:
                pt_d = dt.datetime.fromtimestamp(int(r["obs_epoch_utc"]), tz=dt.timezone.utc).astimezone(TZ_PT).date().isoformat()
                for s_d, e_d, b0, dv in sched[m]:
                    if s_d <= pt_d <= e_d:
                        ts_map[m].append((pt_d, float(r["raw_queue_pressure"]) / dv - b0))
                        break
    P_ind = {}
    for i, m in enumerate(pipes):
        y = np.array([v for _, v in sorted(ts_map[m])])
        phi, psi, sig, nu = indep_fit_mar11(y)
        P_ind[m] = indep_mar_exceed(phi, psi, sig, nu, float(y[-2]), float(y[-1]), taus[m], 1000 + i)

    # Step 2 independent recompute
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "shift_incident_rates.sqlite"))
    cur = conn.cursor()
    deds = {pid: float(val) / 1000.0 for pid, val in cur.execute("SELECT pipeline_id, deductible_usd FROM pipeline_deductibles")}
    rates = {(pid, sid): float(lam) for pid, sid, lam in cur.execute("SELECT pipeline_id, shift_id, lambda_shift FROM shift_arrival_rates WHERE rate_version='ratified_v2'")}
    conn.close()
    s2_by_p = {m: [] for m in pipes}
    with open(os.path.join(TARGET_DIR, "recovery_settlement_batches.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in s2_by_p and r["settlement_status"] == "settled":
                s2_by_p[m].append((r["shift_date_utc"], r["shift_id"], float(r["shift_settlement_usd"]) / 1000.0, rates[(m, r["shift_id"])]))
    L_ind = {}
    for m in pipes:
        recs = sorted(s2_by_p[m], key=lambda x: (x[0], x[1]))
        S = np.array([x[2] for x in recs], dtype=float)
        lams = np.array([x[3] for x in recs], dtype=float)
        L_ind[m] = indep_cp_fft_2gamma(S, lams, deds[m])

    # Step 3 independent recompute
    wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "q3_traffic_forecast.xlsx"), data_only=True)
    V_map = {r[0]: float(r[3]) for r in wb["Q3_Volume_Forecast"].iter_rows(min_row=2, values_only=True) if r[0] in pipes}
    sw = np.zeros(4)
    for r in wb["Severity_Weights"].iter_rows(min_row=2, values_only=True):
        sw[int(r[0])] = float(r[2])
    ep_idx = {e: i for i, e in enumerate(EPOCHS)}
    src = {m: {"X": [], "y": [], "e": []} for m in pipes}
    with open(os.path.join(TARGET_DIR, "classifier_benchmark_history.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m = r["pipeline_id"]
            if m in src and r["checkpoint_state"] == "ratified":
                src[m]["X"].append([float(r[f"feat_{j+1}"]) for j in range(8)])
                src[m]["y"].append(int(r["observed_class_id"]))
                src[m]["e"].append(ep_idx[r["epoch_env"]])
    tgt = {m: [] for m in pipes}
    with open(os.path.join(TARGET_DIR, "q3_2027_shadow_stream.jsonl"), encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            m = o["pipeline_id"]
            if m in tgt:
                if o["schema_version"] == "1.0":
                    tgt[m].append([float(o[f"feat_{j+1}"]) for j in range(8)])
                else:
                    tgt[m].append([float(o["payload"]["features"][f"f{j+1}"]) for j in range(8)])
    N_ind = {}
    for m in pipes:
        pi_t = indep_manova_mlls(np.array(src[m]["X"]), np.array(src[m]["y"]), np.array(src[m]["e"]), np.array(tgt[m]))
        N_ind[m] = float(V_map[m] * (pi_t @ sw))

    # Assert exact agreement with figures.json and golden deliverables
    short = {"Pulse-Nowcast": "pulse", "Strata-Batch": "strata", "Sentinel-Stream": "sentinel"}
    with open(os.path.join(GOLDEN_DIR, "q3_2027_sla_tier_schedule.csv"), encoding="utf-8") as f:
        g_csv = {r["pipeline_id"]: r for r in csv.DictReader(f)}
    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "alderbrook_q3_2027_forecast_certification.xlsx"), data_only=False)
    ws_cert = wb_g["Release Certification"]

    for row_i, m in enumerate(pipes, start=6):
        s = short[m]
        E_ind = P_ind[m] * L_ind[m] * N_ind[m]
        assert abs(P_ind[m] - figs[f"P_surge_{s}"]) < 5e-4, (m, P_ind[m], figs[f"P_surge_{s}"])
        assert abs(L_ind[m] - figs[f"L_excess_{s}"]) < 2.0, (m, L_ind[m], figs[f"L_excess_{s}"])
        assert abs(N_ind[m] - figs[f"N_shift_{s}"]) < 0.25, (m, N_ind[m], figs[f"N_shift_{s}"])
        assert abs(E_ind - figs[f"E_q3_{s}_usd"]) < 250.0, (m, E_ind, figs[f"E_q3_{s}_usd"])

        assert abs(float(g_csv[m]["surge_exceedance_prob_5d"]) - P_ind[m]) < 5e-4
        assert abs(float(g_csv[m]["expected_excess_recovery_cost_usd"]) - L_ind[m]) < 2.0
        assert abs(float(g_csv[m]["q3_severe_incident_equivalents"]) - N_ind[m]) < 0.25
        assert abs(float(g_csv[m]["expected_q3_exposure_usd"]) - E_ind) < 250.0

        assert ws_cert.cell(row_i, 1).value == m
        assert abs(float(ws_cert.cell(row_i, 4).value) - P_ind[m]) < 5e-4
        assert abs(float(ws_cert.cell(row_i, 5).value) - L_ind[m]) < 2.0
        assert abs(float(ws_cert.cell(row_i, 6).value) - N_ind[m]) < 0.25
        assert ws_cert.cell(row_i, 7).value == f"=D{row_i}*E{row_i}*F{row_i}"

        t_ind = "Tier 1" if E_ind < 180000 else ("Tier 2" if E_ind < 420000 else "Tier 3")
        assert g_csv[m]["recommended_tier"] == t_ind and ws_cert.cell(row_i, 2).value == t_ind
        print(f"VERIFIED  {m:16s} P={P_ind[m]:.4f}  L=${L_ind[m]:.0f}  N={N_ind[m]:.1f}  E=${E_ind:,.0f}  -> {t_ind}")

    print("INDEPENDENT VERIFY PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
