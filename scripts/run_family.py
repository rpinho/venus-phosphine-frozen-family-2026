"""Run the frozen pipeline family on one dataset (FREEZE.md sections 4-6).

Input: an .npz with
  freq_mhz : (n_chan,) rest-frame frequency axis in the Venus frame (MHz), ascending
  spec     : (n_obs, n_chan) spectra (one row per observation/scan or a single coadd row)
  wt       : (n_obs,) weights for coadding (1/sigma^2), optional
Modes:
  controls : null windows (C1), injections (C2), scramble (C3b). Never touches the PH3 window.
  target   : PH3 position, all configurations; requires results/<tag>/CONTROLS_DONE.
Output: results/<tag>/{nulls.csv, inject.csv, target.csv}
"""
from __future__ import annotations
import argparse, csv, itertools, os, sys, time, zlib
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(__file__))
import ph3pipe as P

C = P.C_KMS
KS = [1, 2, 3, 4, 5, 7, 10]
N_INJ_POS = 12  # injection positions per (config, k), drawn from null centres


def load(path):
    d = np.load(path)
    f = d["freq_mhz"]; s = np.atleast_2d(d["spec"])
    wt = d["wt"] if "wt" in d.files else np.ones(s.shape[0])
    v = (P.F_PH3 - f) / P.F_PH3 * C  # velocity of each channel relative to PH3 (km/s)
    o = np.argsort(v)
    return v[o], s[:, o], wt


ISO_ABUND = {"65001": 0.0075, "66002": 0.042, "66004": 0.004}  # 33SO2, 34SO2, SO18O (terrestrial)


def masked_lines_v():
    """Velocities (relative to PH3) of catalog lines whose abundance-scaled JPL intensity
    log10(I * isotopic abundance) > -5 (FREEZE 2). JPL isotopologue intensities are per molecule."""
    out = []
    here = os.path.dirname(__file__)
    for line in open(os.path.join(here, "..", "catalog", "lines_265_268_jpl.txt")):
        fname = line.split()[0]
        rec = line[len(fname) + 1:]  # original JPL fixed-format record
        f, lgint = float(rec[0:13]), float(rec[21:29])
        tag = os.path.basename(fname)[1:7].lstrip("0")  # c064002.cat -> 64002
        lgint += np.log10(ISO_ABUND.get(tag, 1.0))
        if lgint > -5:
            out.append((P.F_PH3 - f) / P.F_PH3 * C)
    return np.array(sorted(set(np.round(out, 3))))


def segments(v):
    """Contiguous channel runs (split where the gap exceeds 5 median channel widths)."""
    dv = np.diff(v)
    br = np.where(dv > 5 * np.median(dv))[0]
    edges = np.concatenate([[0], br + 1, [len(v)]])
    return [(v[a], v[b - 1]) for a, b in zip(edges[:-1], edges[1:])]


def wmax(v):
    """Largest half-width that fits around PH3 inside PH3's own segment, minus a 5% guard, cap 300."""
    for lo, hi in segments(v):
        if lo <= 0 <= hi:
            return min(300.0, min(-lo, hi) - 0.05 * (hi - lo))
    raise ValueError("PH3 not inside any segment")


def coadd_first(spec, wt):
    return (spec * wt[:, None]).sum(0) / wt.sum()


def lorentz(v, fwhm):
    return 1.0 / (1.0 + (2.0 * v / fwhm) ** 2)


def measure(v, spec, wt, c0, cfg, W, coadd, inject=0.0, shape="gauss"):
    """Depth a at test position c0 (velocity relative to PH3). inject: depth of a Gaussian
    absorption (line-to-continuum) multiplied into every row at c0 with the config FWHM."""
    sel = np.abs(v - c0) <= W
    vv = v[sel] - c0
    rows = spec[:, sel]
    if inject:
        prof = P.gauss(vv, 0.0, cfg["fwhm"]) if shape == "gauss" else lorentz(vv, 4.0)
        rows = rows * (1.0 + inject * prof)[None, :]
    if coadd == "first" or rows.shape[0] == 1:
        y = coadd_first(rows, wt)
        a, ea, s, _ = P.fit_one(vv, y, cfg["p"], cfg["mode"], cfg["fwhm"], cfg["ripple"], cfg["so2"])
        return a, ea, s
    As, Es, Ss = [], [], []
    for r in rows:
        a, ea, s, _ = P.fit_one(vv, r, cfg["p"], cfg["mode"], cfg["fwhm"], cfg["ripple"], cfg["so2"])
        As.append(a); Es.append(ea); Ss.append(s)
    As, Es, Ss = map(np.array, (As, Es, Ss))
    w = wt / wt.sum()
    return float(np.sum(w * As)), float(np.sqrt(np.sum(w ** 2 * Es ** 2))), float(np.sum(w * Ss))


def all_cfgs(nobs):
    coadds = ["first", "per_obs"] if nobs > 1 else ["first"]
    for cfg in P.configs():
        for co in coadds:
            yield {**cfg, "coadd": co}


G = {}


def _init(path, pub=(), extra=(), rebin=1):
    G["pub"] = list(pub)
    v, spec, wt = load(path)
    good = np.all(np.isfinite(spec), 0)  # A4: blanked channels are removed, so they form segment gaps
    v, spec = v[good], spec[:, good]
    if rebin > 1:  # FREEZE: JCMT binned x8 (0.27 km/s) before fitting
        n = (len(v) // rebin) * rebin
        v = v[:n].reshape(-1, rebin).mean(1)
        spec = spec[:, :n].reshape(spec.shape[0], -1, rebin).mean(2)
    G["v"], G["spec"], G["wt"] = v, spec, wt
    G["lines"] = np.concatenate([masked_lines_v(), np.asarray(extra, float)])
    G["Wmax"] = wmax(G["v"])
    G["segs"] = segments(G["v"])
    G["dv"] = float(np.median(np.diff(G["v"])))


def _init_at(path, pub, extra, rebin, at):
    _init(path, pub, extra, rebin)
    G["at"] = at


NULL_STEP = 2.0   # km/s between null test positions
PH3_CORE = 10.0   # km/s: channels with |v_PH3| < 10 are removed from every null window


def null_centres(cfg):
    """FREEZE 5: centres every 2 km/s inside each contiguous segment (window fully inside it),
    > max(3 FWHM, 10) km/s from every masked line (PH3 included), window keeps >= 80% of its
    channels after the PH3 core is removed."""
    v, W = G["v"], cfg["wfrac"] * G["Wmax"]
    exc = max(3 * cfg["fwhm"], 10.0)
    keep = []
    for lo, hi in G["segs"]:
        for c in np.arange(lo + W, hi - W + 1e-9, NULL_STEP):
            if abs(c) <= exc or np.any(np.abs(G["lines"] - c) <= exc):
                continue
            sel = (np.abs(v - c) <= W) & (np.abs(v) >= PH3_CORE)
            if sel.sum() >= 0.8 * (2 * W / G["dv"]):
                keep.append(c)
    return np.array(keep), W


def null_spec(spec, v):
    out = spec.copy()
    out[:, np.abs(v) < PH3_CORE] = np.nan
    return out


def feasible(cfg, W):
    """AMENDMENT A1: the line core (|v| < 1.5 FWHM) may use at most 60% of the fit window, otherwise
    the continuum is fitted on almost no channels (FWHM 8 with W ~ 12 km/s leaves none)."""
    return 1.5 * cfg["fwhm"] <= 0.6 * W


def controls_job(cfg):
    v, spec, wt = G["v"], G["spec"], G["wt"]
    if not feasible(cfg, cfg["wfrac"] * G["Wmax"]):
        return cfg, cfg["wfrac"] * G["Wmax"], [], []
    cs, W = null_centres(cfg)
    spec = null_spec(spec, v)
    nulls = []
    for c in cs:
        a, ea, s = measure(v, spec, wt, c, cfg, W, cfg["coadd"])
        nulls.append((c, a, ea, s))
    out_inj = []
    if len(cs) >= 20:
        A = np.array([n[1] for n in nulls])
        sig = 1.4826 * np.median(np.abs(A - np.median(A)))
        rng = np.random.default_rng(zlib.crc32(repr(sorted(cfg.items())).encode()))  # deterministic
        pos = rng.choice(cs, size=min(N_INJ_POS, len(cs)), replace=False)
        base = {c: a for c, a, _, _ in nulls}
        levels = [(k, -k * sig) for k in KS] + [(-1, d) for d in G.get("pub", [])]
        for shape in ("gauss", "lor4"):  # A3: matched Gaussian and Lorentzian FWHM 4 km/s (broad wings)
            for k, d in levels:
                for c in pos:
                    a, ea, s = measure(v, spec, wt, c, cfg, W, cfg["coadd"], inject=d, shape=shape)
                    out_inj.append((shape, k, d, c, a, a - base[c]))
    return cfg, W, nulls, out_inj


def target_job(cfg):
    v, spec, wt = G["v"], G["spec"], G["wt"]
    W = cfg["wfrac"] * G["Wmax"]
    if G.get("at") is not None:  # reference-line mode (FREEZE 7b): same family centred on another line
        v = v - G["at"]
    if not feasible(cfg, W):
        return cfg, W, np.nan, np.nan, np.nan, np.nan
    a, ea, s = measure(v, spec, wt, 0.0, cfg, W, cfg["coadd"])
    a_em, _, _ = measure(v, -spec + 2 * np.nanmedian(spec), wt, 0.0, cfg, W, cfg["coadd"])
    return cfg, W, a, ea, s, a_em


KEYS = ["p", "wfrac", "mode", "fwhm", "ripple", "so2", "coadd"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("npz"); ap.add_argument("tag"); ap.add_argument("mode", choices=["controls", "target", "line"])
    ap.add_argument("--at", type=float, default=None, help="line mode: centre velocity rel. PH3 (km/s)")
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--pub", type=float, nargs="*", default=[], help="published depths to inject (k=-1 rows)")
    ap.add_argument("--extra-lines", type=float, nargs="*", default=[], help="extra masked line velocities rel. PH3 (km/s)")
    ap.add_argument("--rebin", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0, help="debug: only first N configs")
    a = ap.parse_args()
    outd = os.path.join(os.path.dirname(__file__), "..", "results", a.tag)
    os.makedirs(outd, exist_ok=True)
    _init(a.npz, a.pub, a.extra_lines, a.rebin)
    cfgs = list(all_cfgs(G["spec"].shape[0]))
    if a.limit:
        cfgs = cfgs[: a.limit]
    t0 = time.time()
    if a.mode == "controls":
        fn = open(os.path.join(outd, "nulls.csv"), "w", newline="")
        fi = open(os.path.join(outd, "inject.csv"), "w", newline="")
        wn, wi = csv.writer(fn), csv.writer(fi)
        wn.writerow(KEYS + ["W", "centre", "a", "a_formal", "s"])
        wi.writerow(KEYS + ["W", "shape", "k", "depth", "centre", "a", "a_minus_null"])
        with Pool(a.procs, initializer=_init, initargs=(a.npz, a.pub, a.extra_lines, a.rebin)) as pool:
            for i, (cfg, W, nulls, inj) in enumerate(pool.imap_unordered(controls_job, cfgs, chunksize=4)):
                kv = [cfg[k] for k in KEYS]
                for n in nulls:
                    wn.writerow(kv + [round(W, 3), *n])
                for r in inj:
                    wi.writerow(kv + [round(W, 3), *r])
                if i % 50 == 0:
                    print(f"{i}/{len(cfgs)} {time.time()-t0:.0f}s", flush=True)
        fn.close(); fi.close()
        open(os.path.join(outd, "CONTROLS_DONE"), "w").write(time.ctime() + "\n")
    else:
        if not os.path.exists(os.path.join(outd, "CONTROLS_DONE")):
            sys.exit("controls not done for this tag; refusing to read the PH3 window")
        G["at"] = a.at if a.mode == "line" else None
        ft = open(os.path.join(outd, "target.csv" if a.mode == "target" else f"line_{a.at:+.1f}.csv"), "w", newline="")
        wt_ = csv.writer(ft)
        wt_.writerow(KEYS + ["W", "a", "a_formal", "s", "a_emission_flip"])
        with Pool(a.procs, initializer=_init_at, initargs=(a.npz, a.pub, a.extra_lines, a.rebin, G["at"])) as pool:
            for cfg, W, aa, ea, s, aem in pool.imap_unordered(target_job, cfgs, chunksize=8):
                wt_.writerow([cfg[k] for k in KEYS] + [round(W, 3), aa, ea, s, aem])
        ft.close()
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
