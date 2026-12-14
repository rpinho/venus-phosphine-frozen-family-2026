# Venus PH3 1-0 at 266.94 GHz: a pre-registered reanalysis of the public JCMT 2017 and ALMA 2019 data

Status: unrefereed draft, 2026-12-14. Ricardo Pinho (ORCID 0009-0006-2744-2599), with Claude (Anthropic) doing the analysis.

## Question
Is the phosphine J=1-0 absorption line reported at 266.9445 GHz in Venus (Greaves et al. 2020) present in the
public data, independent of the processing choices? Earlier critiques (Snellen et al. 2020, Thompson 2021,
Villanueva et al. 2021, Akins et al. 2021) showed that the result depends on processing, especially on high-order
polynomial baselines. What has not been published, as far as the prior-art review found (prior_art/PRIOR_ART.md),
is a detection-significance distribution over a pipeline family fixed in advance, calibrated on line-free windows
and injected lines, on both datasets. That is what this is.

## Short answer
No processing choice in the frozen family gives a robust PH3 detection in either dataset.

| Dataset | Configs passing controls | Median z | 5-95% of z | z >= 3 | Max z | Verdict (frozen rule) |
|---|---|---|---|---|---|---|
| JCMT 2017 (10 observations) | 826 / 1296 | -0.59 | -1.46 .. 0.42 | 0.0% | 1.76 | not detected |
| ALMA 2019, PH3 window (spw25) | 409 / 648 | 0.67 | -0.73 .. 2.20 | 1.2% | 3.54 | not detected |
| ALMA 2019, wide spw29 | 334 / 648 | 0.28 | -0.52 .. 0.72 | 0.0% | 1.37 | not detected |
| ALMA 2019, wide spw31 | 164 / 648 | 0.55 | -1.30 .. 1.25 | 0.0% | 2.90 | not detected |

z is the fitted line-to-continuum depth divided by sigma_null, the robust spread of the same fit in line-free
windows of the same spectrum (positive = absorption). Figure: figures/fig1_z_distributions.png.

![z distributions](figures/fig1_z_distributions.png)

What the null result means differs between the two telescopes:
- **ALMA (product cubes):** the test had the power to see the published depths. Injected at -1.8e-4 (Greaves et
  al. 2021, recalibrated data) a line is recovered at z > 3 in every passing configuration of the PH3 window; at
  -0.87e-4 (Greaves et al. 2020) in 33-100% depending on polynomial order. The 95% upper limit on the peak depth
  of a 4 km/s Lorentzian is 1.15e-4 of the continuum. Caveat: our continuum is the archive product image (2696 Jy
  over the disk); Greaves et al. 2021 normalised to the continuum left after removing baselines shorter than 33 m.
  The two l:c scales are not the same, so the comparison with their depths is indicative, not exact.
- **JCMT:** the test did not have the power. Calibrated on line-free windows, sigma_null is about 2.9e-4, about
  the size of the published depth (-2.5e-4) and three times the quoted error (0.8e-4). A line injected at the
  published depth is recovered at z > 3 in 0% of configurations. These data can neither confirm nor exclude a
  line of that depth. The measured depth has the emission sign (median +1.6e-4).

## Why the naive analysis finds lines
In line-free windows, using the formal least-squares error (what a single-pipeline analysis usually reports), a
> 3 sigma absorption appears in 3.7% (JCMT, median over p >= 2), 7.1% (ALMA PH3 window), 13% (wide spw29) and
7.3% (wide spw31) of windows, against 0.13% expected for white noise. sigma_null is 1.5-4.4 times the formal
error. This quantifies the processing critique: with these data, a "3 sigma" or even "5 sigma" line from one
pipeline and formal errors is not rare.

## SO2 blend test
SO2 30(9,21)-31(8,24) sits at +1.34 km/s from PH3. We measured a reference SO2 line in the same spectrum with
the same family and scaled it with single-temperature LTE (200-300 K):
- ALMA wide spw29, SO2 13(3,11)-13(2,12) at 267.537 GHz: median depth -7.0e-5 (median z 2.6). Predicted
  30(9,21) depth at PH3: -3.0e-6 to -7.2e-6, well below sigma_null.
- JCMT: the receiver is double sideband (LO 262.944662 GHz), so SO2 9(3,7)-9(2,8) at 258.942 GHz from the image
  band folds onto the signal axis at -30.1 km/s from PH3, inside the +-50 km/s fit window Greaves et al. used. We
  did not detect it (median z 0.09). Either the image sideband is suppressed more than the header's "DSB" suggests
  or the line is weak; we can't tell which. The predicted SO2 contribution at PH3 is negligible either way.
Single-temperature LTE is crude (the 30(9,21) line has E_low = 613 K and forms higher up); this test bounds the
blend from the data we have, it does not model the mesosphere.

## Method (frozen before the PH3 window was read)
Full text: FREEZE.md, AMENDMENTS.md (A1-A5, each committed before the affected PH3 window was read; git history
shows the order), RUNS.md.
- Data. JCMT: project S16BP007, RxA3m + ACSIS, 9-16 June 2017, the 10 complete observations (14 x 59 s each),
  raw files from CADC, read with a pure-Python HDS v4 reader (scripts/hds4.py). Each spectrum shifted to the
  Venus frame with its own JPL Horizons range-rate (+13.5 to +14.1 km/s), binned x8 (0.27 km/s). ALMA:
  2018.A.00023.S, 5 March 2019, archive product cubes after the Nov 2020 recalibration, summed over the
  geometric Venus disk (15.15 arcsec) with each channel's own beam, continuum image restored. Raw ASDMs were not
  re-reduced (machine memory limit); ALMA results are "pipeline product".
- Family. Legendre baseline order p in {1,2,3,4,5,6,8,10,12} x fit half-width (0.2, 0.35, 0.5 of the space
  available around PH3) x joint or masked baseline x Gaussian template FWHM {2,4,8} km/s x one-sinusoid ripple
  on/off x SO2 term on/off (x coadd before/after baseline for JCMT). 1296 configurations for JCMT, 648 per ALMA
  spectrum; configurations whose line core fills more than 60% of the window are infeasible (A1).
- Controls, per configuration: line-free windows every 2 km/s (PH3 +-10 km/s removed, catalogued lines avoided),
  sigma_null = 1.4826 x MAD of the fitted depth; injections at 1-10 sigma_null with the template shape and with a
  4 km/s Lorentzian (broad wings, A3), plus the published depths. A configuration enters the verdict only if
  matched 5 sigma injections are recovered at z > 3 in >= 80% of trials and <= 2% of null windows exceed z = 3.
- Verdict: robust if z >= 3 in >= 90% of passing configurations with median >= 4; processing-dependent if
  10-90%; not detected if < 10%.

## Checks on the checks
- An independent re-implementation written from FREEZE.md alone (xcheck/) reproduced sigma_null for 12
  configurations per dataset; 19 of 24 agree within 12%. The largest gaps are 0.69x and 1.49x
  (JCMT masked-mode rows with few channels outside the core) and 1.35x (one ALMA joint-mode row).
- Bugs found and turned into tests (tests/test_pipeline.py): Python hash() made injection positions
  non-reproducible; isotopologue lines were masked at full strength; blanked ALMA channels (exact zeros) looked
  like perfect continuum (A4); the ripple search crashed in windows under 10 km/s (A5); per-channel beam areas
  are checked against the raw cube.
- Post hoc (not in the freeze): null windows near PH3 are quieter than distant ones (sigma ratio 0.92 JCMT, 0.80
  ALMA PH3 window). With inner-only sigma, JCMT: 0.1% of configurations reach z >= 3; ALMA PH3 window: 4.0%
  among configurations with >= 20 inner windows (7.6% if the ones with 9 overlapping windows are kept). The
  verdict is the same.
- Positive control (post hoc, added after reading the Antigravity release, which had one): the same frozen
  family centred on HDO 2(2,0)-3(1,3) at 266.161 GHz in the ALMA spw27 window gives median depth -1.1e-4,
  median z 7.6 and z >= 3 in 84% of the 409 passing configurations. The pipeline does see a real line of
  about the size of the published PH3 depths in the same cube.
- The sign-flip "emission" check in FREEZE C3 mirrors the absorption statistic by construction, so it adds
  nothing independent; we do not count it.
- The JCMT noise is real: single spectra are 1.8x the radiometer equation with the header Tsys (the Venus
  continuum, ~150 K T_A*, adds to the system temperature), averaging within an observation gains less than
  sqrt(N), and frequency binning is white.

## What this does not show
- It does not show there is no PH3 on Venus. It shows that these two public datasets, processed by a broad
  frozen family, do not give a robust detection; for JCMT the data cannot test the published depth at all.
- ALMA was not re-reduced from raw visibilities, and the baseline selection Greaves et al. 2021 used (> 33 m)
  was not reproduced. A re-reduction with their baseline cut could change the l:c scale.
- The upper limits are in line-to-continuum units of our normalisation; we did not convert them to ppb.

## Comparison with the independent Antigravity analysis
Antigravity (another AI harness, same project lead) released an independent blind analysis of the same ALMA
product cubes: rpinho/venus-phosphine-alma-qa3-2026, doi:10.5281/zenodo.25159245. We read it only after the
results above were computed and committed (commit ec768d7f16). Their sign convention is positive = absorption.
- **Agreement, ALMA PH3 window.** Both find no significant PH3 absorption. Their calibrated SNRs for five
  estimators (GP, Fourier, joint polynomial N=3 and N=12, masked N=12) are -0.52 to +1.38; our family median is
  +0.67 with 1.2% of configurations reaching 3. Fitted depths agree in size: theirs -1.1e-5 to +3.0e-5 l:c,
  our median +1.1e-5 (absorption sign). Both use per-channel beam areas; both find Omega_cont/Omega_line = 0.860.
- **Agreement, the mechanism.** Both find that formal errors overstate significance badly. Their masked
  degree-12 polynomial gives 24.9% false >= 3 sigma on real out-of-band nulls; our formal-error rate for the
  PH3 window is 3.4-12% across orders (one-sided). Their windows and null construction differ (two-sided
  SNR, other spectral windows, a fixed 5 km/s line), so the rates are not expected to match; the direction does.
- **Upper limits are defined differently.** Theirs is a standard calibrated 95% limit on the fitted depth
  (1.9e-5 to 6.6e-5 l:c). Ours is the depth a 4 km/s Lorentzian needs to be recovered at z > 3 in 95% of
  injections (1.15e-4), which is larger by construction. They are not in conflict.
- **JCMT, different inputs.** They analysed the processed JCMT spectrum from Greaves et al.'s published source
  data (Fig. 1b) and found 2.4-2.9 sigma, falling to about zero when SO2 at +1.33 km/s is fitted jointly. We
  re-reduced the raw CADC files and find the published depth is about 1 sigma_null, so the raw data cannot test
  it. Both say the JCMT spectrum gives no robust PH3 detection; they reach it through the SO2 blend, we through
  the calibrated noise.
- **What only one of us did.** Antigravity: HDO positive control, a GP and a Fourier estimator, synthetic SO2
  injections, limb vs core regions, the pre-QA3 spectrum from the source data. This work: the raw JCMT data, a
  frozen 648-1296 configuration family with its significance distribution, the two wide ALMA windows, the JCMT
  double-sideband image-line point, and an injection test with broad Lorentzian wings.

## Reproduce
`.venv/bin/python -I tests/test_pipeline.py`, then the commands in RUNS.md. Data: CADC (JCMT) and the ALMA
archive; scripts/jcmt_*.py and scripts/alma_*.py fetch them.
