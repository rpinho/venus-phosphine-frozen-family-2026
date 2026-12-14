"""POST-HOC diagnostics requested by referee R1 (not part of FREEZE).
(1) HDO-free calibration for ALMA-narrow: drop null windows whose fit window contains HDO (v = +879.85 km/s).
(2) N_eff: greedy count of non-overlapping null windows per configuration; verdict restricted to N_eff >= 4.
Writes results/<tag>/diag_referee_r1.json."""
import json, os, sys
import numpy as np, pandas as pd
KEYS = ["p", "wfrac", "mode", "fwhm", "ripple", "so2", "coadd"]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
V_HDO = (266944.5136 - 266161.07) / 266944.5136 * 299792.458

def _csv(d, n):
    p = os.path.join(d, n); return p if os.path.exists(p) else p + '.gz'

def mad(a):
    return 1.4826 * np.median(np.abs(a - np.median(a)))

def neff(centres, W):
    c = np.sort(centres); n, last = 0, -np.inf
    for x in c:
        if x - last >= 2 * W:
            n += 1; last = x
    return n

def run(tag):
    d = os.path.join(ROOT, 'results', tag)
    nul = pd.read_csv(_csv(d, 'nulls.csv')); pc = pd.read_csv(os.path.join(d, 'per_config.csv'))
    rows = []
    for key, g in nul.groupby(KEYS):
        W = g.W.iloc[0]
        r = dict(zip(KEYS, key), N_eff=neff(g.centre.values, W))
        h = g[np.abs(g.centre - V_HDO) > W]
        r['N_hdofree'] = len(h); r['sigma_hdofree'] = mad(h.a.values) if len(h) >= 5 else np.nan
        rows.append(r)
    m = pc.merge(pd.DataFrame(rows), on=KEYS)
    ok = m[m.passes_controls]
    out = dict(tag=tag)
    out['N_eff_median'] = float(ok.N_eff.median()); out['N_eff_by_wfrac'] = ok.groupby('wfrac').N_eff.median().to_dict()
    for nmin in (3, 4, 6):
        s = ok[ok.N_eff >= nmin]
        out[f'neff_ge{nmin}'] = dict(n=len(s), frac_z_ge3=float(np.mean(s.z_abs >= 3)) if len(s) else None,
                                     median_z=float(np.median(s.z_abs)) if len(s) else None)
    if tag == 'alma_narrow':
        h = ok[ok.N_hdofree >= 20].copy(); h['z_hf'] = -h.a / h.sigma_hdofree
        out['hdo_free'] = dict(n=len(h), frac_z_ge3=float(np.mean(h.z_hf >= 3)), median_z=float(np.median(h.z_hf)),
                               max_z=float(h.z_hf.max()), sigma_ratio_median=float(np.median(h.sigma_hdofree / h.sigma_null)))
        cal = m[m.calibrated]
        out['all_calibrated_incl_gate_failures'] = dict(n=len(cal), frac_z_ge3=float(np.mean(cal.z_abs >= 3)), max_z=float(cal.z_abs.max()))
    else:
        cal = m[m.calibrated]
        out['all_calibrated_incl_gate_failures'] = dict(n=len(cal), frac_z_ge3=float(np.mean(cal.z_abs >= 3)), max_z=float(cal.z_abs.max()))
    unc = m[~m.calibrated & m.z_abs.notna()]
    out['uncalibrated'] = dict(n=len(unc), frac_z_ge3=float(np.mean(unc.z_abs >= 3)) if len(unc) else None, max_z=float(unc.z_abs.max()) if len(unc) else None)
    # distinct configurations among passing ones (ripple-on twins identical to ripple-off)
    k2 = [k for k in KEYS if k != 'ripple']
    out['n_pass_distinct'] = int(ok.drop_duplicates(subset=k2 + ['a', 'sigma_null']).shape[0])
    for col, name in (('pub0_compl', 'pub_1.8e-4'), ('pub1_compl', 'pub_0.87e-4')):
        if col in ok:
            out[name] = dict(frac_full=float(np.mean(ok[col] >= 1)), frac_ge08=float(np.mean(ok[col] >= 0.8)), frac_zero=float(np.mean(ok[col] == 0)))
    fd = m[m.calibrated & (m.p >= 2)].groupby('p').fdr_formal_absorb3.median()
    out['formal_fdr_median_calibrated_p_ge2'] = float(m[m.calibrated & (m.p >= 2)].fdr_formal_absorb3.median())
    json.dump(out, open(os.path.join(d, 'diag_referee_r1.json'), 'w'), indent=1)
    print(json.dumps(out))

for t in sys.argv[1:]:
    run(t)
