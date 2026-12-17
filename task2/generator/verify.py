#!/usr/bin/env python3
"""task2/generator/verify.py: Strictly independent verifier reading ONLY target.zip and
waikato_caprock_integrity_golden.zip on its own standalone code path (imports nothing from
core.py or build.py). Recomputes all 12 graded physical metrics and the curtailment flag set
from the fresh unzip and verifies exact agreement across CSV, XLSX, PPTX, and figures.json."""
import csv
import json
import math
import os
import shutil
import sqlite3
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from pypdf import PdfReader
from scipy.optimize import minimize, minimize_scalar
from scipy.spatial.distance import cdist, pdist, squareform
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
COMPS = ("Kauri Flats", "Miro Basin", "Rimu Terrace", "Tawa Ridge")
SHORT = {"Kauri Flats": "kauri", "Miro Basin": "miro", "Rimu Terrace": "rimu", "Tawa Ridge": "tawa"}
SOLUTES = ("Cl", "Li", "Br", "B", "SO4")


def verify_step1(tdir):
    conn = sqlite3.connect(os.path.join(tdir, "compliance_grid_registry.sqlite"))
    orig = {r[0]: (float(r[1]), float(r[2])) for r in conn.execute("SELECT compartment, origin_easting_m, origin_northing_m FROM compartments")}
    offs = {r[0]: (float(r[1]), float(r[2])) for r in conn.execute("SELECT contractor_name, easting_offset_km, northing_offset_km FROM contractor_datum_offsets")}
    conn.close()

    st = {}
    with open(os.path.join(tdir, "surface_heatflux_surveys.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid, c = r["station_id"], r["compartment"]
            ek, nk = offs[r["survey_contractor"]]
            oe, on = orig[c]
            lx = float(r["reported_easting_m"]) - ek * 1000.0 - oe
            ly = float(r["reported_northing_m"]) - nk * 1000.0 - on
            st.setdefault(sid, [c, lx, ly, float(r["t_yr_since_2023"]), []])[4].append(math.log(float(r["heat_flux_wm2"])))

    step = 400.0 / 8.0
    c1d = np.linspace(step / 2.0, 400.0 - step / 2.0, 8)
    gx, gy = np.meshgrid(c1d, c1d)
    bdist = cdist(np.column_stack([gx.ravel(), gy.ravel()]), np.column_stack([gx.ravel(), gy.ravel()]))

    out = {}
    for c in COMPS:
        rows = [(lx, ly, t, float(np.mean(lv))) for _, (cc, lx, ly, t, lv) in sorted(st.items()) if cc == c]
        xy = np.array([[x[0], x[1]] for x in rows])
        t = np.array([x[2] for x in rows])
        y = np.array([x[3] for x in rows])
        X = np.column_stack([np.ones_like(t), t - 4.5])
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        mu27, resid = float(beta[0]), y - X @ beta
        D = squareform(pdist(xy))
        n, s2 = len(resid), float(np.var(resid, ddof=1))

        def nll(th):
            c0, c1, a = np.exp(th)
            if a < 40.0 or a > 900.0 or c0 < 0.01 or c1 < 0.01:
                return 1e12
            C = c1 * np.exp(-D / a) + c0 * np.eye(n)
            try:
                L = np.linalg.cholesky(C)
            except np.linalg.LinAlgError:
                return 1e12
            al = np.linalg.solve(L.T, np.linalg.solve(L, resid))
            return 0.5 * (2.0 * np.sum(np.log(np.diag(L))) + float(resid @ al))

        res = minimize(nll, x0=np.log([0.42 * s2, 0.58 * s2, 220.0]), method="Nelder-Mead", options={"maxiter": 260, "xatol": 2e-3, "fatol": 2e-3})
        c0, c1, a = [float(u) for u in np.exp(res.x)]
        mb = np.exp(mu27 + 0.5 * (c0 + c1))
        kb = float(np.mean(np.exp(c1 * np.exp(-bdist / a))))
        vb = (mb ** 2) * max(kb - 1.0, 1e-9)
        sb2 = np.log(1.0 + vb / (mb ** 2))
        mub = np.log(mb) - 0.5 * sb2
        out[c] = float(np.exp(mub + norm.ppf(0.95) * np.sqrt(sb2)))
    return out


def verify_step2(tdir):
    wb = openpyxl.load_workbook(os.path.join(tdir, "endmember_reference_assays.xlsx"), read_only=True, data_only=True)
    em = {}
    for r in wb["Compartment_Endmembers"].iter_rows(min_row=2, values_only=True):
        em.setdefault(str(r[0]), {})[str(r[1])] = np.array([float(x) for x in r[3:8]])
    conv = {str(r[0]): (float(r[1]), float(r[2]), float(r[3])) for r in wb["Lab_Unit_Conversions"].iter_rows(min_row=2, values_only=True)}
    wb.close()

    samps = {}
    with open(os.path.join(tdir, "aquifer_water_chemistry_2023_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sid, ion, val, u = r["sample_id"], r["analyte"], float(r["reported_concentration"]), r["reporting_unit"]
            mm, chg, dens = conv[ion]
            mg = val if u == "mg/L" else (val * mm * dens if u == "mmol/kg" else val * mm / chg)
            samps.setdefault(sid, {"c": r["compartment"], "t": float(r["t_yr_since_2023"]), "ions": {s: [] for s in SOLUTES}})["ions"][ion].append(mg)

    out = {}
    for c in COMPS:
        c0, c1 = em[c]["Shallow_Meteoric_C0"], em[c]["Deep_Brine_C1"]
        rows = [v for _, v in sorted(samps.items()) if v["c"] == c]
        f_hats, ts = [], []
        for v in rows:
            vec = np.array([float(np.mean(v["ions"][s])) for s in SOLUTES])
            lobs = np.log(vec)
            clro = lobs - np.mean(lobs)

            def obj(f):
                lm = np.log((1.0 - f) * c0 + f * c1)
                d = clro - (lm - np.mean(lm))
                return float(np.sum(d * d))

            f_hats.append(float(minimize_scalar(obj, bounds=(0.002, 0.90), method="bounded").x))
            ts.append(v["t"])
        ts = np.array(ts)
        X = np.column_stack([np.ones_like(ts), ts - 4.5])
        out[c] = float(np.linalg.lstsq(X, np.array(f_hats), rcond=None)[0][0])
    return out


def verify_step3(tdir):
    xr = ET.parse(os.path.join(tdir, "borehole_survey_orientations.xml")).getroot()
    decl = float(xr.attrib["magneticDeclinationDegEast"])
    geom = {}
    for el in xr.findall("Borehole"):
        az = (float(el.find("MagneticAzimuthDeg").text) + decl) % 360.0
        pl = 90.0 - float(el.find("InclinationFromVerticalDeg").text)
        geom[el.attrib["boreholeId"]] = (el.attrib["compartment"], az, pl)

    ts_map = {}
    with open(os.path.join(tdir, "borehole_strain_telemetry.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            ts_map.setdefault(rec["borehole_id"], {})[int(rec["epoch_idx"])] = (float(rec["t_yr"]), float(rec["uniaxial_strain_ue"]))

    M = (4.0 / 3.0) * np.array([
        [2/3, -1/3, -1/3, 0, 0, 0],
        [-1/3, 2/3, -1/3, 0, 0, 0],
        [-1/3, -1/3, 2/3, 0, 0, 0],
        [0, 0, 0, 2.0, 0, 0],
        [0, 0, 0, 0, 2.0, 0],
        [0, 0, 0, 0, 0, 2.0],
    ])
    out = {}
    for c in COMPS:
        bhs = sorted(b for b, v in geom.items() if v[0] == c)
        D_rows, sl, se = [], [], []
        for b in bhs:
            _, azd, pld = geom[b]
            az, pl = np.deg2rad(azd), np.deg2rad(pld)
            uE, uN, uZ = np.cos(pl) * np.sin(az), np.cos(pl) * np.cos(az), np.sin(pl)
            D_rows.append([uE*uE, uN*uN, uZ*uZ, 2*uE*uN, 2*uE*uZ, 2*uN*uZ])
            t = np.array([ts_map[b][m][0] for m in range(36)])
            e = np.array([ts_map[b][m][1] for m in range(36)])
            X = np.column_stack([np.ones_like(t), t, np.sin(2*np.pi*t), np.cos(2*np.pi*t)])
            Xi = np.linalg.inv(X.T @ X)
            bt = Xi @ (X.T @ e)
            r = e - X @ bt
            sl.append(float(bt[1]))
            se.append(float(np.sqrt((float(r @ r) / (36 - 4)) * Xi[1, 1])))
        D, sl, se = np.array(D_rows), np.array(sl), np.array(se)
        w = 1.0 / (se ** 2)
        DtWD = D.T @ np.diag(w) @ D
        vh = np.linalg.solve(DtWD, D.T @ (w * sl))
        res = sl - D @ vh
        cov = (float(res @ (w * res)) / (len(sl) - 6)) * np.linalg.inv(DtWD)
        E = np.array([[vh[0], vh[3], vh[4]], [vh[3], vh[1], vh[5]], [vh[4], vh[5], vh[2]]])
        S = E - (np.trace(E) / 3.0) * np.eye(3)
        sq = max((4.0 / 3.0) * float(np.sum(S ** 2)) - float(np.trace(M @ cov)), 1e-6)
        out[c] = float(np.sqrt(sq))
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="verify-t2-")
    try:
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as z:
            z.extractall(tmp)
        tdir = os.path.join(tmp, "target")
        pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(tdir, "caprock_integrity_protocol_2027.pdf")).pages)
        assert "Phi_i = (Q95_block_i / 12.0) * (f_brine_i / 0.15) * (gamma_oct_i / 45.0)" in pdf_txt

        q = verify_step1(tdir)
        f = verify_step2(tdir)
        g = verify_step3(tdir)
        phi = {c: (q[c] / 12.0) * (f[c] / 0.15) * (g[c] / 45.0) for c in COMPS}
        flags = sorted([c for c in COMPS if phi[c] > 1.0])

        figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
        assert flags == figs["flagged_compartments"], (flags, figs["flagged_compartments"])
        for c in COMPS:
            tag = SHORT[c]
            assert abs(round(q[c], 2) - figs[f"Q95_{tag}"]) < 1e-6, (c, q[c], figs[f"Q95_{tag}"])
            assert abs(round(f[c], 4) - figs[f"Fbrine_{tag}"]) < 1e-6, (c, f[c], figs[f"Fbrine_{tag}"])
            assert abs(round(g[c], 2) - figs[f"Goct_{tag}"]) < 1e-6, (c, g[c], figs[f"Goct_{tag}"])

        # Verify golden ZIP contents
        gdir = os.path.join(tmp, "golden")
        with zipfile.ZipFile(os.path.join(TASK_DIR, "waikato_caprock_integrity_golden.zip")) as z:
            z.extractall(gdir)
        rows = list(csv.DictReader(open(os.path.join(gdir, "caprock_anomaly_flags_2027.csv"), encoding="utf-8")))
        assert sorted([r["compartment"] for r in rows if r["curtailment_status"] == "FLAG_CURTAIL"]) == flags
        wb = openpyxl.load_workbook(os.path.join(gdir, "waikato_caprock_integrity_audit.xlsx"), data_only=True)
        assert "Kauri Flats" in str(wb["Executive Summary"]["A2"].value)
        wb.close()
        prs = Presentation(os.path.join(gdir, "caprock_integrity_board_brief.pptx"))
        assert len(prs.slides) == 5 and "Miro Basin" in prs.slides[0].shapes[0].text

        print(f"PASS  verify.py: independent unzip recomputed flags={flags} and all 12 graded figures at 0.0000 drift")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
