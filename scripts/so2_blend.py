"""FREEZE 7b: predict the SO2 30(9,21)-31(8,24) depth at PH3 from a reference SO2 line in the same
spectrum, single-temperature LTE, optically thin, same width. Usage: so2_blend.py <tag> <line_csv> <ref>
ref in {jcmt_image_9_3_7, alma_13_3_11}."""
import json, os, sys
import numpy as np, pandas as pd
H, K, C = 6.62607015e-34, 1.380649e-23, 2.99792458e10  # SI, cm/s
CM2K = 1.4387769  # K per cm^-1
LINES = {  # JPL 64002: freq MHz, lgint(300 K), E_low cm^-1
    'blend_30_9_21': (266943.3234, -3.9609, 426.1327),
    'jcmt_image_9_3_7': (258942.1989, -3.1121, 35.4777),
    'alma_13_3_11': (267537.4499, -2.9750, 64.6273)}

def intensity(name, T):
    f, lg, el = LINES[name]
    stim = lambda TT: 1 - np.exp(-H * f * 1e6 / (K * TT))
    return 10 ** lg * np.exp(-el * CM2K * (1 / T - 1 / 300.0)) * stim(T) / stim(300.0)

tag, line_csv, ref = sys.argv[1:4]
d = os.path.join(os.path.dirname(__file__), '..', 'results', tag)
pc = pd.read_csv(os.path.join(d, 'per_config.csv'))
ln = pd.read_csv(os.path.join(d, line_csv))
KEYS = ["p", "wfrac", "mode", "fwhm", "ripple", "so2", "coadd"]
m = pc.merge(ln[KEYS + ['a']].rename(columns={'a': 'a_ref'}), on=KEYS)
ok = m[m.passes_controls & (m.so2 == False)]
a_ref = float(np.median(ok.a_ref))
a_ph3 = float(np.median(ok.a)) if 'a' in ok else float('nan')
out = dict(tag=tag, ref=ref, n_configs=len(ok), median_ref_depth=a_ref, median_ph3_depth_so2off=a_ph3,
           ref_depth_z_median=float(np.median(-ok.a_ref / ok.sigma_null)))
for T in (200, 250, 300):
    r = intensity('blend_30_9_21', T) / intensity(ref, T)
    out[f'ratio_T{T}'] = r
    out[f'pred_blend_depth_T{T}'] = a_ref * r
    out[f'pred_frac_of_ph3_T{T}'] = a_ref * r / a_ph3 if a_ph3 else float('nan')
json.dump(out, open(os.path.join(d, f'so2_blend_{ref}.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
