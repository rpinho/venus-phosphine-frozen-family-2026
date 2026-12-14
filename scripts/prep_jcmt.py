"""JCMT 2017 prep (FREEZE.md 'JCMT preprocessing'): normal observations only (14 spectra each),
topocentric -> Venus frame using JPL Horizons range-rate at each spectrum's time, linear
interpolation to a common Venus-frame grid, mean of each observation's spectra, 5% edge trim.
Writes data/jcmt/jcmt_venus.npz (freq_mhz, spec[n_obs,n_chan], wt, obs) and
data/jcmt/doppler.tsv (per-spectrum range-rate and where image-sideband lines land).
Does not print or summarise data values."""
import glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_jcmt import read_raw
from astroquery.jplhorizons import Horizons
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
C = 299792.458
F_PH3 = 266944.5136
JCMT = {'lon': 204.52234, 'lat': 19.82281, 'elevation': 4.092}
IMAGE_LINES = {'SO2 9(3,7)-9(2,8)': 258942.1989, 'line 66004 259001.93': 259001.9306,
               '34SO2? 66002 259022.53': 259022.5293, '46005 259179.80': 259179.8022}

files = sorted(glob.glob(os.path.join(ROOT, 'data/jcmt/raw/a201706*.sdf')))
rows, wts, names, dop = [], [], [], []
grid = None
for fn in files:
    f, s, m = read_raw(fn)
    if s.shape[0] != 14:
        continue  # aborted observation (FREEZE: excluded)
    mjd_utc = np.asarray(m['tcs_tai_mjd'], float) - 37.0 / 86400
    eph = Horizons(id='299', location=JCMT, epochs=list(mjd_utc)).ephemerides(quantities='20')
    rdot = np.asarray(eph['delta_rate'], float)  # km/s, + = receding
    lo = m['lo_GHz'] * 1e3
    fm = f * 1e3  # MHz topocentric, decreasing
    specs = []
    for k in range(s.shape[0]):
        fr = fm * (1 + rdot[k] / C)
        if grid is None:
            grid = np.sort(fr)
        o = np.argsort(fr)
        specs.append(np.interp(grid, fr[o], s[k][o], left=np.nan, right=np.nan))
        for nm, fi in IMAGE_LINES.items():
            fprime = (2 * lo - fi * (1 - rdot[k] / C)) * (1 + rdot[k] / C)
            dop.append((os.path.basename(fn), k, mjd_utc[k], rdot[k], nm, (F_PH3 - fprime) / F_PH3 * C))
    rows.append(np.nanmean(specs, 0))
    tsys = float(np.median(m['tsys_K']))
    wts.append(float(np.sum(m['exposure_s'])) / tsys ** 2)
    names.append(os.path.basename(fn))
spec = np.array(rows)
n = grid.size; e = int(0.05 * n)
good = np.all(np.isfinite(spec), 0)
keep = np.zeros(n, bool); keep[e:n - e] = True; keep &= good
np.savez(os.path.join(ROOT, 'data/jcmt/jcmt_venus.npz'), freq_mhz=grid[keep], spec=spec[:, keep],
         wt=np.array(wts), obs=np.array(names))
with open(os.path.join(ROOT, 'data/jcmt/doppler.tsv'), 'w') as fo:
    fo.write('file\tk\tmjd_utc\trdot_kms\timage_line\tv_rel_PH3_kms\n')
    for r in dop:
        fo.write('\t'.join(map(str, r)) + '\n')
v = (F_PH3 - grid[keep]) / F_PH3 * C
print('obs', len(names), 'chan', keep.sum(), 'v range rel PH3: %.1f..%.1f km/s' % (v.min(), v.max()))
