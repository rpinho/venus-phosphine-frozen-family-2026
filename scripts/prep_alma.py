"""ALMA 2018.A.00023.S product-cube prep (FREEZE.md 'ALMA preprocessing').
Cubes are continuum-subtracted (first order, pipeline) in the Venus (SOURCE) frame. For each spatial
mask M: y(nu) = sum_M cube(nu)/Abeam_pix(nu) + sum_M cont/Abeam_pix(cont)  [Jy], i.e. the continuum
is restored before the line-to-continuum normalisation. Channel-by-channel memmap reads (<0.5 GB).
Masks: 'disk' = geometric Venus disk (Horizons angular diameter, ALMA site, DATE-OBS), centred on
the phase centre; 'cont50' = continuum image > 50% of its peak.
Writes data/alma/alma_<spwset>_<mask>.npz. Prints no data values."""
import glob, os
import numpy as np
from astropy.io import fits
from astropy.time import Time
from astroquery.jplhorizons import Horizons
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PD = os.path.join(ROOT, 'data/alma/product')

def beam_pix(bmaj_deg, bmin_deg, cdelt_deg):
    return np.pi / (4 * np.log(2)) * bmaj_deg * bmin_deg / cdelt_deg ** 2

cont_f = glob.glob(os.path.join(PD, '*cont.I.manual.pbcor.fits'))[0]
hc = fits.getheader(cont_f)
cont = fits.getdata(cont_f, memmap=True)[0, 0].astype(float)
cd = abs(hc['CDELT2'])
ny, nx = cont.shape
yy, xx = np.mgrid[:ny, :nx]
x0, y0 = hc['CRPIX1'] - 1, hc['CRPIX2'] - 1
t = Time(hc['DATE-OBS'])
eph = Horizons(id='299', location={'lon': -67.7548, 'lat': -23.0293, 'elevation': 5.05}, epochs=[t.jd]).ephemerides()
diam_arcsec = float(eph['ang_width'][0])
r_pix = diam_arcsec / 2 / 3600 / cd
masks = {'disk': (xx - x0) ** 2 + (yy - y0) ** 2 <= r_pix ** 2,
         'cont50': np.nan_to_num(cont) > 0.5 * np.nanmax(cont)}
Ac = beam_pix(hc['BMAJ'], hc['BMIN'], cd)
info = open(os.path.join(ROOT, 'data/alma/prep_info.txt'), 'w')
info.write(f'DATE-OBS {hc["DATE-OBS"]} Venus diameter {diam_arcsec:.3f} arcsec = {2*r_pix:.1f} px; '
           f'disk px {masks["disk"].sum()} cont50 px {masks["cont50"].sum()}\n')

def cube_spec(fn, mask):
    hd = fits.open(fn, memmap=True)
    h = hd[0].header; data = hd[0].data
    beams = hd['BEAMS'].data
    n = h['NAXIS3']
    f = h['CRVAL3'] + (np.arange(n) + 1 - h['CRPIX3']) * h['CDELT3']
    bmaj = np.asarray(beams['BMAJ'], float) / 3600; bmin = np.asarray(beams['BMIN'], float) / 3600
    if len(bmaj) == 1:
        bmaj = np.repeat(bmaj, n); bmin = np.repeat(bmin, n)
    s = np.empty(n)
    for k in range(n):
        plane = np.asarray(data[0, k], float)
        if not np.any(np.isfinite(plane) & (plane != 0)):
            s[k] = np.nan  # A4: blanked channel (all zero or NaN), not line-free continuum
            continue
        s[k] = np.nansum(plane[mask]) / beam_pix(bmaj[k], bmin[k], cd)
    hd.close()
    return f / 1e6, s

sets = {'narrow': ['spw25_45_65', 'spw27_47_67'], 'wide29': ['spw29_49_69'], 'wide31': ['spw31_51_71']}
for mname, M in masks.items():
    Sc = np.nansum(cont[M]) / Ac
    info.write(f'{mname}: continuum {Sc:.3f} Jy (product image, all baselines)\n')
    for sname, spws in sets.items():
        F, S = [], []
        for spw in spws:
            fn = glob.glob(os.path.join(PD, f'*{spw}.cube.I.manual.pbcor.fits'))[0]
            f, s = cube_spec(fn, M)
            F.append(f); S.append(s + Sc)
        F = np.concatenate(F); S = np.concatenate(S)
        o = np.argsort(F)
        np.savez(os.path.join(ROOT, f'data/alma/alma_{sname}_{mname}.npz'), freq_mhz=F[o], spec=S[o][None, :], wt=np.ones(1))
info.close()
print(open(os.path.join(ROOT, 'data/alma/prep_info.txt')).read())
