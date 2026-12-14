# Venus phosphine at 266.94 GHz: a frozen-pipeline-family reanalysis of the public JCMT 2017 and ALMA 2019 data

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25192117.svg)](https://doi.org/10.5281/zenodo.25192117)

Is the PH3 J=1-0 absorption line reported in Venus (Greaves et al. 2020) in the public data, independent of how
the spectra are processed? We fixed a family of 648-1296 processing choices before looking at the PH3 window,
calibrated every choice on line-free windows and injected lines, and report the significance distribution.

**Result.** No robust detection in either dataset with this family. ALMA 2019 (2018.A.00023.S, archive product
cubes after the Nov 2020 recalibration, all baselines): median z 0.67, 1.2% of 409 passing configurations reach
z = 3, and lines at the published depths would have been seen *in our line-to-continuum scale*. Greaves et al.
2021 normalised to the continuum left after a >33 m baseline cut; if their line is compact, their depth is about
4 times smaller in our scale and below what this test can see, so this is not a direct test of that result.
JCMT 2017 (raw data): median z -0.59, none of 826 reach 3, but the calibrated noise (2.9e-4 of the continuum) is
about the size of the published depth, so our method cannot test it. Greaves et al. quote a depth error about
3.6 times smaller for the same data (0.8e-4), from a different pipeline; whether the data support that smaller error is not
shown. The ALMA null itself was partly done before (Snellen et al. 2020
on the original calibration; Villanueva et al. 2021 and Akins et al. 2021 on revised calibrations; the sibling
release rpinho/venus-phosphine-alma-qa3-2026 on the same archive product cubes). What we did not find in earlier work
(prior_art/PRIOR_ART.md, not exhaustive) is a pre-fixed, calibrated family on both datasets, or the JCMT
image-sideband SO2 check. z is the depth over a
noise level calibrated on line-free windows that overlap; it is a calibrated ratio with tens-of-percent
uncertainty, not a Gaussian sigma. Details, caveats and the comparison with an independent analysis:
[REPORT.md](REPORT.md).

![z distributions](figures/fig1_z_distributions.png)

Unrefereed by a journal. The analysis was done by Claude (Anthropic) under Ricardo Pinho's direction and
checked by a blind clean-room AI referee (REFEREE_R1.md; our response: REFEREE_R1_RESPONSE.md; v1.1 wording check: REVIEW_WORDING_R1.md and REVIEW_WORDING_R2.md).

## Files
- REPORT.md: results, method, checks, limits, comparison with rpinho/venus-phosphine-alma-qa3-2026.
- FREEZE.md, AMENDMENTS.md, RUNS.md, FREEZE_PROVENANCE.md, provenance/: the pre-registration, when each piece was
  fixed, and the working-folder commit history as patches.
- scripts/: data access, preparation (prep_jcmt.py, prep_alma.py), the pipeline (ph3pipe.py, run_family.py),
  analysis (analyze.py, so2_blend.py, diag_null_position.py, diag_referee_r1.py), figure.
- data/: the prepared Venus-frame spectra (jcmt_venus.npz, alma_*_disk.npz) and provenance of the raw data.
- results/<dataset>/: summary.json, per_config.csv (every configuration, its controls and its PH3 z),
  target.csv, null and injection tables (gzipped), SO2 and positive-control line fits.
- xcheck/: an independent re-implementation of the controls written from FREEZE.md alone.
- prior_art/PRIOR_ART.md: what earlier papers did and did not do.

## Reproduce
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -I tests/test_pipeline.py          # tests (one skips without the raw ALMA cubes)
.venv/bin/python scripts/analyze.py alma_narrow       # re-derive the summary from the shipped tables
```
Re-running the controls and the PH3 fits uses the commands in RUNS.md (about 10 min for ALMA-narrow, about 1 h
for JCMT on one core). Raw data: CADC JCMT archive (project S16BP007) and ALMA archive (2018.A.00023.S).

## License and citation
CC-BY-4.0 (text, data products and code). Cite via CITATION.cff. Data: JCMT (EAO, CADC) and ALMA (ESO/NRAO/NAOJ)
public archives; line data from CDMS and JPL.
