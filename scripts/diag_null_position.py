"""POST-HOC diagnostic (not part of FREEZE): does sigma_null depend on where the null window sits?
Compares 1.4826*MAD of null depths for centres with |c| < CUT vs >= CUT km/s, per config, and the
PH3 z recomputed with the inner-only sigma. Usage: diag_null_position.py <tag> <cut_kms>"""
import sys, os, json
import numpy as np, pandas as pd

def _csv(d, name):
    """Plain CSV if present, else the gzipped copy shipped in the release."""
    p = os.path.join(d, name)
    return p if os.path.exists(p) else p + ".gz"


KEYS = ["p", "wfrac", "mode", "fwhm", "ripple", "so2", "coadd"]
tag, cut = sys.argv[1], float(sys.argv[2])
d = os.path.join(os.path.dirname(__file__), '..', 'results', tag)
n = pd.read_csv(_csv(d, 'nulls.csv')); pc = pd.read_csv(os.path.join(d, 'per_config.csv'))
mad = lambda a: 1.4826 * np.median(np.abs(a - np.median(a))) if len(a) >= 8 else np.nan
rows = []
for key, g in n.groupby(KEYS):
    inner, outer = g[np.abs(g.centre) < cut].a.values, g[np.abs(g.centre) >= cut].a.values
    rows.append(dict(zip(KEYS, key), n_in=len(inner), n_out=len(outer), s_in=mad(inner), s_out=mad(outer)))
r = pd.DataFrame(rows).merge(pc[KEYS + ['passes_controls', 'a', 'sigma_null']], on=KEYS)
r = r[r.passes_controls & np.isfinite(r.s_in)]
r['z_inner'] = -r.a / r.s_in
out = dict(tag=tag, cut=cut, n=len(r), median_ratio_in_over_all=float(np.median(r.s_in / r.sigma_null)),
           median_ratio_in_over_out=float(np.nanmedian(r.s_in / r.s_out)),
           median_z_inner=float(np.median(r.z_inner)), frac_z_inner_ge3=float(np.mean(r.z_inner >= 3)),
           max_z_inner=float(r.z_inner.max()))
json.dump(out, open(os.path.join(d, f'diag_null_position_{int(cut)}.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
