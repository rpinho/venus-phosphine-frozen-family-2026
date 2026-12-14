# Venus phosphine at 266.94 GHz: a frozen-pipeline-family reanalysis of the public JCMT 2017 and ALMA 2019 data

Is the PH3 J=1-0 absorption line reported in Venus (Greaves et al. 2020) in the public data, independent of how
the spectra are processed? We fixed a family of 648-1296 processing choices before looking at the PH3 window,
calibrated every choice on line-free windows and injected lines, and report the significance distribution.

**Result.** No robust detection in either dataset. ALMA (archive product cubes after the Nov 2020
recalibration): median significance 0.67 sigma, 1.2% of 409 passing configurations reach 3 sigma, and lines at
the published depths would have been seen. JCMT (raw 2017 data): median -0.59 sigma, none of 826 reach 3 sigma,
but the calibrated noise (2.9e-4 of the continuum) is about the size of the published depth, so these data
cannot test it. Details, caveats and the comparison with an independent analysis: [REPORT.md](REPORT.md).

![z distributions](figures/fig1_z_distributions.png)

Unrefereed by a journal. The analysis was done by Claude (Anthropic) under Ricardo Pinho's direction and
checked by a blind clean-room AI referee (REFEREE.md).

## Files
- REPORT.md: results, method, checks, limits, comparison with rpinho/venus-phosphine-alma-qa3-2026.
- FREEZE.md, AMENDMENTS.md, RUNS.md, FREEZE_PROVENANCE.md: the pre-registration and when each piece was fixed.
- scripts/: data access, preparation (prep_jcmt.py, prep_alma.py), the pipeline (ph3pipe.py, run_family.py),
  analysis (analyze.py, so2_blend.py, diag_null_position.py), figure.
- data/: the prepared Venus-frame spectra (jcmt_venus.npz, alma_*_disk.npz) and provenance of the raw data.
- results/<dataset>/: summary.json, per_config.csv (every configuration, its controls and its PH3 z),
  target.csv, null and injection tables (gzipped), SO2 and positive-control line fits.
- xcheck/: an independent re-implementation of the controls written from FREEZE.md alone.
- prior_art/PRIOR_ART.md: what earlier papers did and did not do.

## Reproduce
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -I tests/test_pipeline.py          # tests (two skip without the raw ALMA cubes)
.venv/bin/python scripts/analyze.py alma_narrow       # re-derive the summary from the shipped tables
```
Re-running the controls and the PH3 fits uses the commands in RUNS.md (about 10 min for ALMA-narrow, about 1 h
for JCMT on one core). Raw data: CADC JCMT archive (project S16BP007) and ALMA archive (2018.A.00023.S).

## License and citation
CC-BY-4.0 (text, data products and code). Cite via CITATION.cff. Data: JCMT (EAO, CADC) and ALMA (ESO/NRAO/NAOJ)
public archives; line data from CDMS and JPL.
