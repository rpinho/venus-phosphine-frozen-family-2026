# ALMA 2018.A.00023.S provenance

Retrieved 2026-12-13 from the ALMA Science Archive (ESO mirror), anonymous, no login.

## Project
- 2018.A.00023.S (DDT, Cycle 6), PI J. Greaves, "Confirming Phospine in the atmosphere of Venus".
- One science goal / group / member OUS: science_goal uid://A001/X13b3/X1d, group uid://A001/X13b3/X1e,
  member uid://A001/X13b3/X1f (SB Venus_a_06_TM1, 12-m array, Band 6).
- Two execution blocks, both 2019-03-05 (MJD 58547.52-58547.6): uid://A002/Xd90607/X10526 and uid://A002/Xd90607/X10f75.
- Calibrators: Callisto (bandpass + flux), J2000-1748 (phase). Venus is the TARGET.

## Recalibrated (QA3) version
Archive `obs_release_date` = 2020-11-15 for every row, and the MOUS README (meta/member...README.txt) describes the
QA3 reprocessing: setjy usescratch=True, BPOLY bandpass (amp 3, phase 5), self-cal against the Butler-JPL-Horizons 2012
Venus model, CASA 5.6.1 imaging with the PB-correction fix. All products, scripts and calibration tables here are that
QA3 version (FITS ORIGIN = "CASA 5.6.1-8"; calibration scripts contain usescratch=True and bandtype='BPOLY').
The original 2019 delivery is not offered by the archive any more.

## Queries
1. ObsCore TAP (scripts/alma_query.py, astroquery 0.4.12, archive_url https://almascience.eso.org):
   `SELECT * FROM ivoa.obscore WHERE proposal_id = '2018.A.00023.S'` -> 36 rows, saved to meta/obscore_2018.A.00023.S.ecsv
2. DataLink (scripts/alma_filelist.py): `Alma.get_data_info('uid://A001/X13b3/X1f', expand_tarfiles=True)`
   -> meta/datalink_X1f.ecsv (URLs, sizes, semantics).

## Downloads (scripts/alma_download.sh, curl -C - resumable; log: download.log)
- https://almascience.eso.org/dataPortal/member.uid___A001_X13b3_X1f.README.txt
- https://almascience.eso.org/dataPortal/2018.A.00023.S_uid___A001_X13b3_X1f_auxiliary.tar (579,643,392 B)
- https://almascience.eso.org/dataPortal/2018.A.00023.S_uid___A001_X13b3_X1f_001_of_001.tar (937,977,856 B)
- https://almascience.eso.org/dataPortal/2018.A.00023.S_uid___A002_Xd90607_X10526.asdm.sdm.tar (49,460,261,888 B) -> raw/
- https://almascience.eso.org/dataPortal/2018.A.00023.S_uid___A002_Xd90607_X10f75.asdm.sdm.tar (48,833,047,552 B) -> raw/

The two product/auxiliary tars were extracted to extracted/ (tar -xf; no absolute or ../ paths). The README was copied
into the member_ouss directory as the archive README instructs. Extracted file sizes match DataLink content_length.

## Spectral setup (per EB, 4 spws, each present in 3 Doppler-setting groups: 25/45/65, 27/47/67, 29/49/69, 31/51/71)
| group | role | sky freq (GHz, approx) | native channels | product cube |
|---|---|---|---|---|
| 25/45/65 | narrow, PH3 1-0 266.944662 GHz | 266.85-266.97 | 384 | spw25_45_65 cube, 0.55 km/s (~490 kHz), 238 ch |
| 27/47/67 | narrow, HDO 266.16107 GHz | 266.06-266.18 | 384 | spw27_47_67 cube, 238/239 ch, ~488 kHz |
| 29/49/69 | wide 1.875 GHz | 265.96-267.85 | 1920 | spw29_49_69 cube, 976.6 kHz, 1879 ch |
| 31/51/71 | wide 1.875 GHz | 265.18-267.06 | 1920 | spw31_51_71 cube, 976.6 kHz, 1898 ch |

All four cubes are dirty-ish tclean cubes from continuum-subtracted data (uvcontsub fitorder=1; narrow-spw continuum
channels 0~180;204~382), specmode='cubesource' (SPECSYS=SOURCE, Venus rest frame).

## Rules followed
Header/axis metadata only was inspected. No pixel values in 266.90-266.99 GHz were read, printed, plotted or fitted
(blind window for the pre-registration). Beam summaries (scripts/alma_beams.py) exclude blind-window channels.

## Raw download note
The archive answers HTTP 416 to Range requests (no resume). At 15:16Z the serial downloader was stopped and the two
ASDMs restarted as parallel full downloads (scripts/alma_download_raw.sh): X10526 from almascience.nrao.edu, X10f75 from
almascience.eso.org (same archive, mirrored). Files are written as *.part and renamed only on an exact size match;
a stalled transfer (<20 kB/s for 300 s) restarts from zero, up to 6 tries. Re-run scripts/alma_manifest.sh after both
show DONE in download.log to add their md5. The archive publishes no checksums, so md5 here is local only.
