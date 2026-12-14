"""Frozen pipeline family for the Venus PH3 reanalysis (see FREEZE.md).

All functions work on a spectrum given as velocity (km/s, relative to a test position, in the Venus
frame) and flux y (any units; normalised internally by the fitted polynomial continuum).
"""
from __future__ import annotations
import itertools
import numpy as np
from numpy.polynomial import legendre as L

C_KMS = 299792.458
F_PH3 = 266944.5136  # MHz, CDMS 034501
F_SO2 = 266943.3234  # MHz, JPL 64002 30(9,21)-31(8,24)
V_SO2 = (F_PH3 - F_SO2) / F_PH3 * C_KMS  # +1.337 km/s

ORDERS = [1, 2, 3, 4, 5, 6, 8, 10, 12]
WFRAC = [0.2, 0.35, 0.5]
MODES = ["joint", "masked"]
FWHMS = [2.0, 4.0, 8.0]
RIPPLE = [False, True]
SO2 = [False, True]


def gauss(v, v0, fwhm):
    s = fwhm / 2.3548200450309493
    return np.exp(-0.5 * ((v - v0) / s) ** 2)


def ripple_period(v, r, mask, nper=400):
    """Top Lomb-Scargle peak of residual r over periods 20-500 km/s (capped at 0.9 x span),
    ignoring masked channels. Vectorised classic periodogram on a log-spaced period grid."""
    if np.sum(~mask) < 10:  # A5: window narrower than the |v|<10 mask -> no ripple term (as pmax<=20)
        return None
    vv, rr = v[~mask], r[~mask] - np.mean(r[~mask])
    span = vv.max() - vv.min()
    pmax = min(500.0, 0.9 * span)
    if pmax <= 20.0:
        return None
    per = np.geomspace(20.0, pmax, nper)
    ph = 2 * np.pi * vv[None, :] / per[:, None]
    c, s_ = np.cos(ph), np.sin(ph)
    pw = (c @ rr) ** 2 / np.sum(c * c, 1) + (s_ @ rr) ** 2 / np.sum(s_ * s_, 1)
    return float(per[np.argmax(pw)])


def _wls(A, y, w):
    sw = np.sqrt(w)
    Aw = A * sw[:, None]
    coef, *_ = np.linalg.lstsq(Aw, y * sw, rcond=None)
    resid = y - A @ coef
    dof = max(len(y) - A.shape[1], 1)
    s2 = np.sum(w * resid ** 2) / dof
    cov = np.linalg.pinv(Aw.T @ Aw) * s2
    return coef, cov


def fit_one(v, y, p, mode, fwhm, ripple, so2, w=None, period=None):
    """Return (a, a_formal_err, s, period) for one configuration on one window.

    v: velocities relative to the test position (km/s); y: flux. w: optional weights (1/sigma^2).
    The continuum P is the order-p polynomial (fitted with |v| < 1.5 FWHM masked); the model is
    fitted to y/P - 1 (normalised units). Two passes: the baseline found in pass 1 is folded into P.
    period: ripple period to reuse (else found from the data, |v| < 10 km/s masked).
    """
    v = np.asarray(v, float); y = np.asarray(y, float)
    ok = np.isfinite(y)
    v, y = v[ok], y[ok]
    w = np.ones_like(y) if w is None else np.asarray(w, float)[ok]
    x = (v - v.min()) / (v.max() - v.min()) * 2 - 1
    V = L.legvander(x, p)
    core = np.abs(v) < 1.5 * fwhm
    cP, _ = _wls(V[~core], y[~core], w[~core])
    P = V @ cP
    lin = [gauss(v, 0.0, fwhm)]
    if so2:
        lin.append(gauss(v, V_SO2, fwhm))
    lin = np.vstack(lin).T
    for it in range(2):
        yn = y / P - 1.0
        cols = V
        if ripple:
            if period is None:
                m10 = np.abs(v) < 10.0
                cr, _ = _wls(V[~m10], yn[~m10], w[~m10])
                period = ripple_period(v, yn - V @ cr, m10)
            if period is not None:
                cols = np.hstack([V, np.sin(2 * np.pi * v / period)[:, None],
                                  np.cos(2 * np.pi * v / period)[:, None]])
        nb = cols.shape[1]
        if mode == "joint":
            coef, cov = _wls(np.hstack([cols, lin]), yn, w)
            a, ea = coef[nb], np.sqrt(cov[nb, nb])
            s = coef[nb + 1] if so2 else np.nan
            base = cols @ coef[:nb]
        else:  # masked
            cb, _ = _wls(cols[~core], yn[~core], w[~core])
            base = cols @ cb
            coef, cov = _wls(lin, yn - base, w)
            a, ea = coef[0], np.sqrt(cov[0, 0])
            s = coef[1] if so2 else np.nan
        P = P * (1.0 + base)
    return float(a), float(ea), float(s), period


def configs(apply_coadd=False):
    for p, wf, m, fw, rp, so in itertools.product(ORDERS, WFRAC, MODES, FWHMS, RIPPLE, SO2):
        yield dict(p=p, wfrac=wf, mode=m, fwhm=fw, ripple=rp, so2=so)


def window(v_all, y_all, v0, W, w_all=None):
    sel = np.abs(v_all - v0) <= W
    return v_all[sel] - v0, y_all[sel], (None if w_all is None else w_all[sel])


def null_centres(v_all, W, W_step, exclude_v, excl_half):
    """Line-free test positions: windows fully inside the band, not overlapping masked lines.
    exclude_v: velocities (same frame as v_all) of lines to avoid; excl_half: their half-widths.
    A window centre c is allowed if |c - e| > W + h for the PH3 position and > h + 1.5*fwhm_max
    is handled by caller via excl_half."""
    lo, hi = v_all.min() + W, v_all.max() - W
    cs = np.arange(lo, hi + 1e-9, W_step)
    keep = []
    for c in cs:
        good = True
        for e, h in zip(exclude_v, excl_half):
            if abs(c - e) < h:
                good = False
                break
        if good:
            keep.append(c)
    return np.array(keep)
