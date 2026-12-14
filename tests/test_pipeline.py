"""Permanent tests: synthetic recovery, null calibration, and the blind gate. Run: .venv/bin/python -I tests/test_pipeline.py"""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
os.chdir(ROOT)
import ph3pipe as P

def synth(depth, nobs=3, seed=0, rip=0.003):
    rng = np.random.default_rng(seed)
    f = np.arange(P.F_PH3 - 250, P.F_PH3 + 250, 0.488)
    v = (P.F_PH3 - f) / P.F_PH3 * P.C_KMS
    x = v / v.max()
    rows = []
    for k in range(nobs):
        cont = 1 + 0.02*x - 0.01*x**2 + rip*np.sin(2*np.pi*v/70 + k)
        rows.append(cont * (1 + depth*P.gauss(v, 0, 4)) + 1e-3*rng.standard_normal(v.size))
    return f, np.array(rows)

def test_recovery():
    f, s = synth(-4e-3)
    v = (P.F_PH3 - f) / P.F_PH3 * P.C_KMS
    for p in (2, 4, 12):  # p=1 underfits the curved synthetic continuum (bias ~25%), by design not tested
        for mode in ('joint', 'masked'):
            sel = np.abs(v) < 100
            a = P.fit_one(v[sel], s.mean(0)[sel], p, mode, 4.0, True, True)[0]
            assert abs(a/-4e-3 - 1) < 0.25, (p, mode, a)

def test_so2_offset():
    assert abs(P.V_SO2 - 1.337) < 0.002

def test_gate_and_family():
    f, s = synth(-4e-3, rip=0.0)  # gate test: smooth continuum so even p=1 configs are calibrated
    npz = os.path.join(ROOT, 'results', '_test_synth.npz'); os.makedirs(os.path.dirname(npz), exist_ok=True)
    np.savez(npz, freq_mhz=f, spec=s, wt=np.ones(len(s)))
    tag = '_test_synth'
    done = os.path.join(ROOT, 'results', tag, 'CONTROLS_DONE')
    if os.path.exists(done): os.remove(done)
    r = subprocess.run([sys.executable, os.path.join(ROOT,'scripts','run_family.py'), npz, tag, 'target', '--limit', '4'], capture_output=True, text=True)
    assert r.returncode != 0 and 'refusing' in r.stderr, r.stderr
    r = subprocess.run([sys.executable, os.path.join(ROOT,'scripts','run_family.py'), npz, tag, 'controls', '--limit', '8', '--procs', '2'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    r = subprocess.run([sys.executable, os.path.join(ROOT,'scripts','run_family.py'), npz, tag, 'target', '--limit', '8', '--procs', '2'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    import csv
    nul = list(csv.DictReader(open(os.path.join(ROOT,'results',tag,'nulls.csv'))))
    tgt = list(csv.DictReader(open(os.path.join(ROOT,'results',tag,'target.csv'))))
    inj = list(csv.DictReader(open(os.path.join(ROOT,'results',tag,'inject.csv'))))
    assert len(inj) > 0
    key = lambda r: tuple(r[k] for k in ('p','wfrac','mode','fwhm','ripple','so2','coadd'))
    for t in tgt:
        A = np.array([float(n['a']) for n in nul if key(n) == key(t)])
        sig = 1.4826*np.median(np.abs(A - np.median(A)))
        z = -float(t['a'])/sig
        assert len(A) >= 20 and z > 3, (key(t), len(A), z)


def test_segments_and_nulls():
    """Regression: Wmax must come from PH3's own segment; null windows never use the PH3 core."""
    import run_family as R
    f1 = np.arange(P.F_PH3 - 58, P.F_PH3 + 58, 0.49)      # narrow PH3 spw
    f2 = np.arange(266103.0, 266219.0, 0.49)              # HDO spw, ~900 km/s away
    f = np.concatenate([f2, f1]); s = np.ones((1, f.size))
    npz = os.path.join(ROOT, 'results', '_test_seg.npz'); np.savez(npz, freq_mhz=f, spec=s, wt=np.ones(1))
    R._init(npz)
    assert 55 < R.G['Wmax'] < 62, R.G['Wmax']
    assert len(R.G['segs']) == 2
    cfg = dict(p=2, wfrac=0.2, mode='joint', fwhm=4.0, ripple=False, so2=False, coadd='first')
    cs, W = R.null_centres(cfg)
    assert np.all(np.abs(cs) > 10) and any(c > 500 for c in cs), cs
    ns = R.null_spec(R.G['spec'], R.G['v'])
    assert np.all(np.isnan(ns[:, np.abs(R.G['v']) < 10]))

def test_injection_positions_deterministic():
    """Regression: injection positions used Python hash() (randomised per process)."""
    code = ("import sys;sys.path.insert(0,%r);import run_family as R,numpy as np,zlib;"
            "cfg=dict(p=2,wfrac=0.2,mode='joint',fwhm=4.0,ripple=False,so2=False,coadd='first');"
            "print(np.random.default_rng(zlib.crc32(repr(sorted(cfg.items())).encode())).integers(1e9))") % os.path.join(ROOT,'scripts')
    outs = {subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env={**os.environ, 'PYTHONHASHSEED': str(k)}).stdout for k in (1, 2)}
    assert len(outs) == 1, outs
    assert 'zlib.crc32' in open(os.path.join(ROOT, 'scripts', 'run_family.py')).read()

def test_isotopologue_scaling():
    """Regression: catalog tag parse failed, so 33SO2/SO18O lines (tiny abundance) were masked."""
    import run_family as R
    l = R.masked_lines_v()
    assert np.any(np.abs(l - 1.337) < 0.01)        # main SO2 blend line kept
    assert not np.any(np.abs(l + 37.43) < 0.05)    # SO18O (66004) dropped after abundance scaling
    assert not np.any(np.abs(l + 20.6) < 0.1)      # 33SO2 group dropped

def test_alma_per_channel_beam():
    """Regression for the Antigravity gotcha: the cube must be converted Jy/beam -> Jy with each
    channel's own beam and the continuum with its own (16% smaller) beam. Checks 3 channels outside
    the PH3 window against data/alma/alma_narrow_disk.npz. Skipped if data are absent."""
    import glob
    from astropy.io import fits
    npz = os.path.join(ROOT, 'data/alma/alma_narrow_disk.npz')
    PD = os.path.join(ROOT, 'data/alma/product')
    if not (os.path.exists(npz) and os.path.isdir(PD)):
        print('skip (needs the ALMA product cubes: scripts/alma_download.sh)'); return
    hc = fits.getheader(glob.glob(PD + '/*cont.I.manual.pbcor.fits')[0])
    cont = fits.getdata(glob.glob(PD + '/*cont.I.manual.pbcor.fits')[0])[0, 0].astype(float)
    cd = abs(hc['CDELT2']); bp = lambda a, b: np.pi / (4 * np.log(2)) * a * b / cd ** 2
    ny, nx = cont.shape; yy, xx = np.mgrid[:ny, :nx]
    r = 47.35  # px, from data/alma/prep_info.txt (94.7 px diameter)
    M = (xx - (hc['CRPIX1'] - 1)) ** 2 + (yy - (hc['CRPIX2'] - 1)) ** 2 <= r ** 2
    Sc = np.nansum(cont[M]) / bp(hc['BMAJ'], hc['BMIN'])
    hd = fits.open(glob.glob(PD + '/*spw25_45_65.cube.I.manual.pbcor.fits')[0], memmap=True)
    h = hd[0].header; b = hd['BEAMS'].data
    d = np.load(npz); f = d['freq_mhz']; y = d['spec'][0]
    for k in (2, 10, 230):
        fk = (h['CRVAL3'] + (k + 1 - h['CRPIX3']) * h['CDELT3']) / 1e6
        assert not (266900 <= fk <= 266990)
        Sk = np.nansum(np.asarray(hd[0].data[0, k], float)[M]) / bp(b['BMAJ'][k] / 3600, b['BMIN'][k] / 3600) + Sc
        j = np.argmin(np.abs(f - fk))
        assert abs(Sk / y[j] - 1) < 2e-3, (k, Sk, y[j])
    ratio = bp(hc['BMAJ'], hc['BMIN']) / bp(b['BMAJ'][10] / 3600, b['BMIN'][10] / 3600)
    assert 0.85 < ratio < 0.875, ratio

def test_blanked_channels_are_gaps():
    """Regression (A4): blanked cube channels (exact zeros) must become NaN and segment gaps."""
    import run_family as R
    npz = os.path.join(ROOT, 'data/alma/alma_wide29_disk.npz')
    if not os.path.exists(npz):
        print('skip (no data)'); return
    d = np.load(npz)
    assert np.isnan(d['spec']).sum() == 392
    R._init(npz)
    assert len(R.G['segs']) == 2 and np.all(np.isfinite(R.G['spec']))
    assert 'A4' in open(os.path.join(ROOT, 'scripts', 'prep_alma.py')).read()

def test_ripple_narrow_window():
    """Regression (A5): W < 10 km/s masked every channel in the ripple search and crashed (wide31)."""
    v = np.arange(-8.35, 8.36, 1.1); y = 1 + 1e-4 * np.random.default_rng(0).standard_normal(v.size)
    a, ea, s, per = P.fit_one(v, y, 1, 'joint', 2.0, True, False)
    assert per is None and np.isfinite(a)

if __name__ == '__main__':
    for n, fn in list(globals().items()):
        if n.startswith('test_'):
            fn(); print('PASS', n)
