# JCMT Venus PH3 data: provenance

Retrieved 2026-12-13 from the CADC JCMT archive (public data; release date 2018-08-01). No login.

## Identification
- Project: **S16BP007** (JCMT Service Programme cited by Greaves et al. 2020), MSB title "Phosphine 2-1 line".
- Instrument: RxA3m front end + ACSIS (CAOM instrument `RXA3M-ACSIS`), 1 receptor ('A'), DSB, observed sideband USB,
  LO 262.944662 GHz, IF 4.0 GHz, rest freq 266.944662 GHz, 250MHzx8192 mode, chop (60" AZ throw), grid, TA* scale.
- June 2017 dates in the archive: 9, 10, 11, 12, 14, 16 June (UT). Greaves 2020 says "5 mornings, 9-16 June":
  all six UT dates hold data; several observations are ABORTED (see table in the final report / read_jcmt summary).
- The same project also has Venus observations on 2017-04-19/20/21 and 2017-05-20 (same setup). Downloaded to
  `extra_2017AprMay/` as possible controls; not part of the Greaves June set.
- Note: CAOM also lists HARP observations of Venus on 2017-06-06 under project M17AP081 (345.8/330.6/346.6 GHz, the
  SO2/HDO lines used later); NOT downloaded (outside scope).

## Query (CADC TAP, CAOM2)
Endpoint: `https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus` (the brief's host `...hia-iha.nrc-gc.ca` does not resolve;
the correct domain is `nrc-cnrc.gc.ca`).

Discovery (scripts/jcmt_query.py):
```sql
SELECT o.observationID, o.proposal_id, o.target_name, o.instrument_name, o.type, o.intent,
       p.productID, p.calibrationLevel, p.dataProductType, p.time_bounds_lower, p.time_exposure,
       p.energy_bounds_lower, p.energy_bounds_upper, p.energy_restwav, p.dataRelease, p.publisherID
FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID = p.obsID
WHERE o.collection = 'JCMT' AND lower(o.target_name) LIKE '%venus%'
  AND p.time_bounds_lower BETWEEN 57900 AND 57950
ORDER BY p.time_bounds_lower
```
Artifact list (scripts/jcmt_artifacts.py, result saved as `artifacts_query.csv`, 202 rows incl. duplicates across planes):
```sql
SELECT o.observationID, o.target_name, o.instrument_name, o.intent, p.productID, p.calibrationLevel,
       p.time_bounds_lower, p.dataRelease, a.uri, a.productType, a.contentType, a.contentLength, a.contentChecksum
FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID = p.obsID JOIN caom2.Artifact a ON a.planeID = p.planeID
WHERE o.collection = 'JCMT' AND o.proposal_id = 'S16BP007'
ORDER BY p.time_bounds_lower, a.uri
```

## Download (scripts/jcmt_download.py)
- URL pattern: `https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/raven/files/cadc:JCMT/<filename>` (redirects to
  `ws-cadc.canfar.net/minoc/...`). Every file's MD5 matched the CAOM `contentChecksum` (MANIFEST.tsv column md5_ok).
- Each observation is a single subscan file `aYYYYMMDD_NNNNN_01_0001.sdf` (requests for `_0002` / subsystem `_02_`
  return 403 = absent).
- **Deliberately not downloaded:** the archive preview/thumbnail PNGs (`*_preview_1024.png`, `*_preview_256.png`):
  they plot the reduced spectra including the blinded PH3 window.
- Layout: `raw/` (18 June raw .sdf), `products/` (20 June FITS: per-obs `reduced001_obs` and `rsp_obs` for 9
  observations, plus nightly `nit` coadd for 2017-06-16), `extra_2017AprMay/{raw,products}` (36+18 files).
  92 files, 37.9 MB total. Full list with sizes and MD5 in `MANIFEST.tsv`.

## Formats
- Raw: Starlink NDF in HDS **version 4** (magic `SDS\x04`, not HDF5). Read with `scripts/hds4.py` (pure Python,
  written from the HDS-v4 C source) via `scripts/read_jcmt.py`.
- Products: FITS (ORAC-DR REDUCE_SCIENCE_NARROWLINE, archive processing 2019-06-29), 7742 channels = raw channels
  226-7967, spectral WCS FREQ in **BARYCENT** frame (f_bary = f_topo*(1+VELOSYSA/c) to within 0.3 channel);
  `reduced` = baselined spectrum, `rsp` = representative spectrum; VARIANCE extension included.
