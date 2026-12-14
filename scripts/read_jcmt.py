"""Read JCMT ACSIS raw (.sdf, HDS v4) and archive-reduced (FITS) spectra without Starlink.

    from read_jcmt import read_raw, read_product, blind_mask
    freq_GHz, spectra, meta = read_raw("data/jcmt/raw/a20170616_00049_01_0001.sdf")
    freq_GHz, spectra, meta = read_product("data/jcmt/products/jcmth20170616_00049_01_reduced001_obs_000.fits")

read_raw   -> freq_GHz [n_chan] (TOPOCENTRIC, observed USB, decreasing with channel),
              spectra [n_spectra, n_chan] float32 TA* (K), bad values -> NaN, meta dict.
read_product -> freq_GHz [n_chan] (BARYCENTRIC per product header), spectra [1, n_chan], meta.

BLIND RULE (pre-registration): nothing here prints or summarizes values inside
266.90-266.99 GHz. Use blind_mask(freq) to exclude those channels from any statistic.

CLI demo:  python -I scripts/read_jcmt.py FILE [FILE ...]   (shapes, axes, metadata only)
"""
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hds4  # noqa: E402

BLIND_LO, BLIND_HI = 266.90, 266.99  # GHz
VAL_BADR = np.float32(-3.4028235e38)
C = 299792458.0


def blind_mask(freq_GHz):
    """True for channels INSIDE the blinded PH3 window (exclude these)."""
    f = np.asarray(freq_GHz)
    return (f >= BLIND_LO) & (f <= BLIND_HI)


def _ast_spectral_winmap(lines):
    """Return (shift_Hz, scale_Hz) of the GRID->frequency WinMap for axis 1, plus frame attrs.

    ACSIS raw WCS: FrameSet whose current Frame is CmpFrame(CmpFrame(DSBSpecFrame, SPACEINDEX),
    TimeFrame); Map5 = CmpMap(CmpMap(WinMap[axis1 freq Hz; axis2 receptor], LutMap[time]),
    MatrixMap(1e-9,...) ...). The WinMap Sft1/Scl1 give f_Hz = Sft1 + Scl1 * grid (grid=1..N),
    then 1e-9 scaling to GHz; later SpecMap converts to the frame's System (VRAD) for display.
    We check that structure rather than trusting it blindly.
    """
    txt = "\n".join(lines)
    attrs = {}
    m = re.search(r"Begin DSBSpecFrame(.*?)End DSBSpecFrame", txt, re.S)
    if not m:
        raise ValueError("no DSBSpecFrame in WCS")
    for k, v in re.findall(r"^\s*(\w+) = (.+)$", m.group(1), re.M):
        attrs[k] = v.strip().strip('"')
    wm = re.search(r"Map5 =.*?Begin WinMap(.*?)End WinMap", txt, re.S)
    if not wm:
        raise ValueError("no WinMap in Map5")
    w = dict(re.findall(r"^\s*(\w+) = (.+)$", wm.group(1), re.M))
    if w.get("Nin", "").strip() not in ("2", "3"):  # 3 when the time axis is linear
        raise ValueError("unexpected WinMap")
    sft, scl = float(w["Sft1"]), float(w["Scl1"])
    # sanity: the Hz->GHz MatrixMap must follow, and the SpecMap rest freq must equal RstFrq
    if not re.search(r"M0 = 1e-09", txt):
        raise ValueError("expected Hz->GHz MatrixMap not found")
    sp = re.search(r'Spec1 = "FRTOVL"\s*\n\s*Spec1a = ([0-9.eE+-]+)', txt)
    if not sp or abs(float(sp.group(1)) - float(attrs["RstFrq"])) > 1:
        raise ValueError("SpecMap rest frequency mismatch")
    return sft, scl, attrs


def _fits_cards(obj):
    out = {}
    for c in obj.data():
        s = c.decode("ascii", "replace")
        if len(s) > 9 and s[8] == "=":
            k = s[:8].strip()
            v = s[10:].split(" /")[0].strip()
            if v.startswith("'"):
                v = v.strip("'").strip()
            else:
                try:
                    v = float(v) if any(ch in v for ch in ".E") else int(v)
                except ValueError:
                    v = {"T": True, "F": False}.get(v, v)
            out[k] = v
    return out


def read_raw(path):
    f = hds4.HDSFile(path)
    t = f.top
    data = t["DATA_ARRAY.DATA"].data(mmap_ok=False)  # (n_time, n_receptor, n_chan)
    f_ = data.astype(np.float32)
    f_[f_ == VAL_BADR] = np.nan
    nt, nrec, nchan = f_.shape
    spectra = f_.reshape(nt * nrec, nchan)  # time-major, receptor-minor
    wcs = [x.decode().rstrip() for x in t["WCS.DATA"].data()]
    sft, scl, attrs = _ast_spectral_winmap(wcs)
    grid = np.arange(1, nchan + 1, dtype=np.float64)
    freq_GHz = (sft + scl * grid) * 1e-9
    hdr = _fits_cards(t["MORE.FITS"])
    st = t["MORE.JCMTSTATE"]
    lo = float(hdr["LOFREQS"])
    meta = dict(
        file=os.path.basename(path), hds_version=f.version, raw_shape=data.shape,
        n_time=nt, n_receptor=nrec, n_chan=nchan,
        receptors=[r.decode().strip() for r in np.atleast_1d(t["MORE.ACSIS.RECEPTORS"].data())],
        units=t["UNITS"].data().decode().strip(), temp_scale=hdr.get("TEMPSCAL"),
        freq_frame=attrs.get("SoR"), axis_sideband=attrs.get("SideBn"),
        dsb_centre_GHz=float(attrs["DSBCen"]) * 1e-9, ast_IF_GHz=float(attrs["IF"]) * 1e-9,
        rest_freq_GHz=float(attrs["RstFrq"]) * 1e-9, src_vel=float(attrs.get("SrcVel", 0)),
        src_vel_frame=attrs.get("SrcVRF"),
        lo_GHz=lo, if_GHz=float(hdr["IFFREQ"]), obs_sb=hdr.get("OBS_SB"), sb_mode=hdr.get("SB_MODE"),
        chan_width_Hz=scl, if_chan_spacing_Hz=hdr.get("IFCHANSP"),
        bandwidth_MHz=abs(scl) * nchan / 1e6,
        image_freq_GHz=2 * lo - freq_GHz,  # DSB image band folded onto the same channels
        tsys_K=t["MORE.ACSIS.TSYS"].data(mmap_ok=False).copy(),   # (n_time, n_receptor)
        trx_K=t["MORE.ACSIS.TRX"].data(mmap_ok=False).copy(),
        exposure_s=st["ACS_EXPOSURE"].data(mmap_ok=False).copy(),
        off_exposure_s=st["ACS_OFFEXPOSURE"].data(mmap_ok=False).copy(),
        tcs_tai_mjd=st["TCS_TAI"].data(mmap_ok=False).copy(),
        airmass=st["TCS_AIRMASS"].data(mmap_ok=False).copy(),
        fe_lofreq_GHz=st["FE_LOFREQ"].data(mmap_ok=False).copy(),
        fe_doppler=st["FE_DOPPLER"].data(mmap_ok=False).copy(),
        header=hdr,
    )
    f.close()
    return freq_GHz, spectra, meta


def read_product(path):
    from astropy.io import fits
    with fits.open(path, memmap=False) as h:
        hd = h[0].header
        d = h[0].data.astype(np.float32)  # (n_chan, 1, 1)
        var = h["VARIANCE"].data.astype(np.float32) if "VARIANCE" in h else None
    n = hd["NAXIS3"]
    pix = np.arange(1, n + 1, dtype=np.float64)
    freq_GHz = hd["CRVAL3"] + (pix - hd["CRPIX3"]) * hd["CD3_3"]
    spectra = d.reshape(n, -1).T
    meta = {k: hd.get(k) for k in ("SPECSYS", "SSYSOBS", "VELOSYS", "VELOSYSA", "RESTFRQ", "IMAGFREQ",
                                   "OBS_SB", "LOFREQS", "MEDTSYS", "INT_TIME", "EXP_TIME", "PRODUCT",
                                   "ASN_TYPE", "OBSCNT", "BUNIT", "DATE-OBS", "MJD-OBS")}
    meta.update(file=os.path.basename(path), n_chan=n, chan_width_Hz=hd["CD3_3"] * 1e9,
                bandwidth_MHz=abs(hd["CD3_3"]) * n * 1e3,
                variance=None if var is None else var.reshape(n, -1).T)
    return freq_GHz, spectra, meta


def _demo(path):
    if path.endswith(".sdf"):
        fr, sp, m = read_raw(path)
    else:
        fr, sp, m = read_product(path)
    print(f"== {m['file']}")
    print(f"  spectra shape {sp.shape}; freq {fr.min():.6f}-{fr.max():.6f} GHz "
          f"(ch1={fr[0]:.6f}, chN={fr[-1]:.6f}); chan width {m['chan_width_Hz']:.3f} Hz; "
          f"bandwidth {m['bandwidth_MHz']:.3f} MHz")
    keep = ~blind_mask(fr)
    print(f"  blinded channels excluded from stats: {int((~keep).sum())}")
    x = sp[:, keep]
    print(f"  line-free stats (blind window excluded): median {np.nanmedian(x):.4f}, "
          f"robust std {1.4826*np.nanmedian(np.abs(x-np.nanmedian(x))):.4f}, NaN frac {np.isnan(x).mean():.4f}")
    skip = {"header", "image_freq_GHz", "variance"}
    for k, v in m.items():
        if k in skip:
            continue
        if isinstance(v, np.ndarray) and v.size > 4:
            v = f"array{v.shape} min={np.nanmin(v):.6g} max={np.nanmax(v):.6g}"
        print(f"  {k}: {v}")
    if "image_freq_GHz" in m:
        im = m["image_freq_GHz"]
        print(f"  image band: {im.min():.6f}-{im.max():.6f} GHz")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        _demo(p)
