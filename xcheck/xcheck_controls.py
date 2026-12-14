"""Independent cross-check of FREEZE.md sections 3-5 (controls only).

Written from FREEZE.md, AMENDMENTS.md, RUNS.md and catalog/lines_265_268_jpl.txt only.
BLIND: channels with |v_PH3| < 10 km/s and raw channels in 266935-266954 MHz are set to NaN
at load time (before binning) and dropped; nothing is ever fitted at the PH3 position.

Usage: python -I xcheck_controls.py
"""
import csv
import os
import sys

import numpy as np

C = 299792.458
F_PH3 = 266944.5136
BLIND_MHZ = (266935.0, 266954.0)
HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")

ABUND = {65001: 0.0075, 66002: 0.042, 66004: 0.004}  # 33SO2, 34SO2, SO18O
LOGI_THRESH = -5.0


def vel(f):
    return (F_PH3 - f) / F_PH3 * C


def masked_line_velocities():
    out = []
    with open(os.path.join(LANE, "catalog", "lines_265_268_jpl.txt")) as fh:
        for line in fh:
            if not line.strip():
                continue
            tag = int(line[1:7])
            freq = float(line[12:25])
            lgint = float(line[33:41])
            if lgint + np.log10(ABUND.get(tag, 1.0)) > LOGI_THRESH:
                out.append((tag, freq, vel(freq)))
    return out


def load(path, rebin):
    d = np.load(path)
    f = np.asarray(d["freq_mhz"], float)
    S = np.array(d["spec"], float)
    w = np.asarray(d["wt"], float)
    blind = ((f >= BLIND_MHZ[0]) & (f <= BLIND_MHZ[1])) | (np.abs(vel(f)) < 10.0)
    S[:, blind] = np.nan  # blind before anything else
    # contiguous segments from the frequency grid only
    df = np.diff(f)
    brk = np.where(df > 1.5 * np.median(df))[0]
    starts = np.r_[0, brk + 1]
    ends = np.r_[brk + 1, len(f)]
    fb, Sb = [], []
    segid = []
    for k, (a, b) in enumerate(zip(starts, ends)):
        n = (b - a) // rebin * rebin
        fb.append(f[a:a + n].reshape(-1, rebin).mean(1))
        Sb.append(S[:, a:a + n].reshape(S.shape[0], -1, rebin).mean(2))  # NaN propagates
        segid.append(np.full(n // rebin, k))
    f = np.concatenate(fb)
    S = np.concatenate(Sb, axis=1)
    seg = np.concatenate(segid)
    y = (w[:, None] * S).sum(0) / w.sum()  # coadd-then-baseline
    v = vel(f)
    keep = np.isfinite(y) & (np.abs(v) >= 10.0) & ~((f >= BLIND_MHZ[0]) & (f <= BLIND_MHZ[1]))
    segs = []
    for k in np.unique(seg):
        vk = v[seg == k]
        segs.append((vk.min(), vk.max()))
    return dict(v_all=v, seg_all=seg, v=v[keep], y=y[keep], seg=seg[keep], segs=segs,
                f_all=f)


def wmax(data):
    vmin_ph3 = None
    for k, (lo, hi) in enumerate(data["segs"]):
        if lo <= 0.0 <= hi:
            span = hi - lo
            return min(min(-lo, hi) - 0.05 * span, 300.0)
    raise RuntimeError("no PH3 segment")


def gauss(v, v0, fwhm):
    return np.exp(-4.0 * np.log(2.0) * ((v - v0) / fwhm) ** 2)


def fit_depth(v, y, v0, W, p, mode, fwhm):
    x = (v - v0) / W
    L = np.polynomial.legendre.legvander(x, p)
    G = gauss(v, v0, fwhm)
    if mode == "joint":
        A = np.column_stack([L, G])
        c = np.linalg.lstsq(A, y, rcond=None)[0]
        P = L @ c[:p + 1]
        a = np.nan
        for _ in range(2):
            n = y / P - 1.0
            c = np.linalg.lstsq(A, n, rcond=None)[0]
            a = c[-1]
            P = P * (1.0 + L @ c[:p + 1])
        return a
    if mode == "masked":
        out = np.abs(v - v0) >= 1.5 * fwhm
        a = 0.0
        for _ in range(2):
            yc = y / (1.0 + a * G)
            cP = np.linalg.lstsq(L[out], yc[out], rcond=None)[0]
            P = L @ cP
            n = y / P - 1.0
            a = (G @ n) / (G @ G)
        return a
    raise ValueError(mode)


def null_windows(data, W, fwhm, lines_v):
    excl = max(3.0 * fwhm, 10.0)
    res = []
    for k, (lo, hi) in enumerate(data["segs"]):
        k0 = int(np.ceil((lo + W) / 2.0))
        k1 = int(np.floor((hi - W) / 2.0))
        for kk in range(k0, k1 + 1):
            v0 = 2.0 * kk
            if abs(v0) <= excl or any(abs(v0 - lv) <= excl for lv in lines_v):
                continue
            nfull = np.sum((data["seg_all"] == k) & (np.abs(data["v_all"] - v0) <= W))
            sel = (data["seg"] == k) & (np.abs(data["v"] - v0) <= W)
            if sel.sum() < 0.8 * nfull:
                continue
            assert np.all(np.abs(data["v"][sel]) >= 10.0)
            res.append((v0, sel))
    return res


def run(name, path, rebin, extra_lines):
    data = load(path, rebin)
    cat = masked_line_velocities()
    lines_v = [lv for _, _, lv in cat] + list(extra_lines)
    Wm = wmax(data)
    log = [f"{name}: segments (km/s) {[(round(float(a), 2), round(float(b), 2)) for a, b in data['segs']]}",
           f"{name}: W_max = {Wm:.3f} km/s; n_chan kept = {len(data['v'])} / {len(data['v_all'])}",
           f"{name}: masked lines (tag, MHz, v) within segments+-60 km/s: " +
           str([(t, fq, round(float(lv), 2)) for t, fq, lv in cat
                if any(lo - 60 <= lv <= hi + 60 for lo, hi in data['segs'])] +
               [("extra", None, e) for e in extra_lines])]
    rows = []
    fwhm = 4.0
    for p in (2, 5, 10):
        for wf in (0.2, 0.5):
            W = wf * Wm
            if not 1.5 * fwhm <= 0.6 * W:  # A1
                continue
            wins = null_windows(data, W, fwhm, lines_v)
            neff = sum((hi - lo) / (2 * W) for lo, hi in data["segs"])
            for mode in ("joint", "masked"):
                a0 = np.array([fit_depth(data["v"][s], data["y"][s], v0, W, p, mode, fwhm)
                               for v0, s in wins])
                sig = 1.4826 * np.median(np.abs(a0 - np.median(a0)))
                comp, bias = {}, {}
                for k in (3, 5):
                    d = -k * sig
                    ar = np.array([fit_depth(data["v"][s],
                                             data["y"][s] * (1 + d * gauss(data["v"][s], v0, fwhm)),
                                             v0, W, p, mode, fwhm) for v0, s in wins])
                    comp[k] = np.mean(-ar / sig > 3.0)
                    bias[k] = np.median(ar / d)
                rows.append(dict(p=p, wfrac=wf, mode=mode, W_kms=round(W, 3), N_null=len(wins),
                                 sigma_null=f"{sig:.4e}", compl_k3=round(comp[3], 3),
                                 compl_k5=round(comp[5], 3), median_bias_k5=round(bias[5], 4),
                                 N_eff=round(neff, 2)))
    fn = os.path.join(OUT, f"{name}_controls.csv")
    with open(fn, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    with open(os.path.join(OUT, f"{name}_log.txt"), "w") as fh:
        fh.write("\n".join(log) + "\n")
    print("\n".join(log))
    print(open(fn).read())


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    run("jcmt", os.path.join(LANE, "data/jcmt/jcmt_venus.npz"), 8, [-30.1])
    run("alma_narrow", os.path.join(LANE, "data/alma/alma_narrow_disk.npz"), 1, [])
