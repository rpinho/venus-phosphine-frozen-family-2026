# Venus PH3 1-0 at 266.94 GHz: a frozen-pipeline-family reanalysis of the public JCMT 2017 and ALMA 2019 data

Status: 2026-12-14. Checked by a blind clean-room AI referee (round 1: PASS, no FATAL; its MAJOR items are
addressed below and in REFEREE_R1_RESPONSE.md). Not peer reviewed by a journal. Ricardo Pinho
(ORCID 0009-0006-2744-2599), with Claude (Anthropic) doing the analysis.

## Question
Is the phosphine J=1-0 absorption line reported at 266.9445 GHz in Venus (Greaves et al. 2020) present in the
public data, independent of the processing choices? Earlier critiques (Snellen et al. 2020, Thompson 2021,
Villanueva et al. 2021, Akins et al. 2021) showed that the result depends on processing, especially on high-order
polynomial baselines. Much of what follows was partly done before. The ALMA null on revised calibrations
is already in Villanueva et al. 2021 (their own reductions of the JAO-revised data) and Akins et al. 2021 (QA3)
(and a footnote in Snellen et al. 2020, whose main
analysis used the original calibration), and, on the archive product cubes, in an independent sibling release
published on 2026-12-13, a day before this one (rpinho/venus-phosphine-alma-qa3-2026, doi:10.5281/zenodo.25159245). That single-pipeline significances in these spectra are
inflated by the baseline fit and the noise definition, producing false lines, is shown by Snellen et al. 2020 and
Thompson 2021. What we did not find in the prior-art review (prior_art/PRIOR_ART.md: arXiv full texts and
Crossref; not exhaustive) is a
detection-significance distribution over a pipeline family fixed in advance and calibrated on line-free windows
and injected lines, on both datasets, or, in the papers reviewed there, any mention of the JCMT image-sideband SO2 line (see SO2 blend test).
This work does that for a polynomial-plus-one-sinusoid family on the raw JCMT spectra and the ALMA
archive product cubes. It does not cover Fourier or multi-sinusoid baselines, the >33 m baseline cut, or
radiative-transfer-shaped injections.

## Short answer
No configuration family we ran gives a robust PH3 detection in either dataset.

| Dataset | Configs passing controls | Median z | 5-95% of z | z >= 3 | Max z | Verdict (frozen rule) |
|---|---|---|---|---|---|---|
| JCMT 2017 (10 observations) | 826 / 1296 | -0.59 | -1.46 .. 0.42 | 0.0% | 1.76 | not detected (no power at the published depth) |
| ALMA 2019, PH3 window (spw25) | 409 / 648 | 0.67 | -0.73 .. 2.20 | 1.2% | 3.54 | not detected |
| ALMA 2019, wide spw29 | 334 / 648 | 0.28 | -0.52 .. 0.72 | 0.0% | 1.37 | not detected |
| ALMA 2019, wide spw31 | 164 / 648 (84 distinct) | 0.55 | -1.30 .. 1.25 | 0.0% | 2.90 | uninformative (see below) |

z is the fitted line-to-continuum (l:c) depth divided by sigma_null, the robust spread (1.4826 x MAD) of the same
fit in line-free windows of the same spectrum; positive = absorption. Because the null windows overlap, sigma_null
rests on few independent stretches (median 2 for JCMT, 4 for the ALMA PH3 window; see Checks), so z is a calibrated
ratio with an uncertainty of tens of percent, not a Gaussian sigma. Figure: figures/fig1_z_distributions.png.

![z distributions](figures/fig1_z_distributions.png)

What the null result means differs between the two telescopes:
- **ALMA (product cubes).** In our l:c scale the test has the power to see the published depths. A line injected
  at -1.8e-4 (Greaves et al. 2021) is recovered at z > 3 in all 12 injection positions for 76% of passing
  PH3-window configurations, in at least 80% of positions for 84%, and in none for 4.4% (mostly FWHM 8 km/s). At
  -0.87e-4 (Greaves et al. 2020): 48%, 59% and 14%. The 95% completeness limit for a 4 km/s Lorentzian is 1.15e-4
  (median over configurations; 22 configurations with no k reaching 95% are excluded, which biases it low).
  **The l:c scale is the main caveat.** Our continuum is the archive product image (2696 Jy over the disk). Greaves
  et al. 2021 normalised to the continuum left after removing baselines shorter than 33 m, about 22% of the flux.
  If the absorbing gas were compact and kept by that filter, their -1.8e-4 would be about -4e-5 in our scale,
  roughly 2 sigma_null, which this test could not detect. The conversion lies somewhere between about 0.2 and 1
  and we do not know where. The product line cubes are also lightly cleaned and continuum-subtracted in the uv
  plane; injections into the extracted spectrum do not test that transfer function. Snellen et al. 2020 also found
  nothing with all baselines. So the ALMA null applies to the archive product with all baselines; it is not a
  direct test of the >33 m result.
- **JCMT.** With this family and this reduction the test has no power at the published depth. This is a limit of
  our method, not shown to be a limit of the data. sigma_null is about 2.9e-4, about the published depth (-2.5e-4)
  and 3.6 to 6.3 times the errors Greaves et al. quote for the same data (0.8e-4 on the depth; 0.46e-4 per 3.5 km/s
  bin, not a like-for-like quantity). A line injected at the
  published depth is recovered at z > 3 in no configuration. The family has one sinusoid plus a polynomial; Greaves
  et al. 2020 used a three-stage high-order polynomial pipeline (and later a multi-component Fourier baseline,
  arXiv 2012.05844), which may reach lower noise or may understate it. There is no JCMT positive
  control: no line, including the image-band SO2, is detected in our JCMT spectrum, so the frequency axis, Doppler
  sign and sideband handling are not validated on the sky. We did not compare our line-free noise with the
  archive's ORAC-DR reduced spectra. The median measured depth has the emission sign (+1.6e-4, about 0.6
  sigma_null), with the same caveats. The 95% Lorentzian completeness limit, 1.95e-3, is about 8 times the
  published depth.
- **wide spw31 is uninformative.** The frozen guard (5% of a 2000 km/s segment) leaves fit windows of +-8 to +-12
  km/s around PH3, about the width of the line and its core mask. 432 of 648 configurations are infeasible, and
  every ripple-on configuration equals its ripple-off twin (the ripple search needs windows over 20 km/s), so the
  164 passing configurations are 84 distinct ones. Among gate failures there is a z of 21.8: an order-12
  polynomial on about 15 channels, with 63% of its null windows above 3 sigma_null, which the gate exists to
  exclude. We report the row for completeness and draw nothing from it.

## Why the naive analysis finds lines
In line-free windows, using the formal least-squares error (what a single-pipeline analysis usually reports), a
> 3 sigma absorption appears in 3.7% (JCMT), 6.1% (ALMA PH3 window), 13% (wide spw29) and 7.3% (wide spw31) of
windows (median over calibrated configurations with p >= 2; means over configurations are 10-16%), against 0.13%
expected for white noise. Pooling all null windows with p >= 2, 4-8% show a formal "absorption" above 5 sigma. sigma_null is 1.5-4.4 times the
formal error (by polynomial order, median over configurations) in JCMT, the ALMA PH3 window and spw29, and 0.7-12.9
times in spw31. With these data, a "3 sigma" or "5 sigma" line from one pipeline and formal errors is not rare.

## SO2 blend test
SO2 30(9,21)-31(8,24) sits at +1.34 km/s from PH3. We measured a reference SO2 line in the same spectrum with the
same family and scaled it with single-temperature LTE (200-300 K; the partition function cancels):
- **ALMA wide spw29**, SO2 13(3,11)-13(2,12) at 267.537 GHz: median depth -7.0e-5 (median z 2.6, itself marginal;
  OCS at 267.530 GHz, 8.1 km/s away, sits inside every fit window and was not fitted). Predicted 30(9,21) depth at
  PH3: -3.0e-6 to -7.2e-6, far below sigma_null. With the SO2 term on, the median PH3 z changes from 0.82 to 0.55
  (PH3 window) and 0.51 to 0.02 (spw29).
- **JCMT**: the receiver is double sideband (LO 262.944662 GHz), so SO2 9(3,7)-9(2,8) at 258.942 GHz from the image
  band folds onto the signal axis at -30.1 km/s from PH3, inside the +-50 km/s fit window Greaves et al. used. It
  is not detected (median z 0.09). That gives an upper limit, not a value: 3 sigma_null on the reference line
  (8.6e-4) times the LTE ratio (0.055-0.14) bounds the 2017 blend at PH3 to below 4.8e-5 to 1.2e-4, 19-49% of the
  published -2.5e-4. If the image sideband is suppressed more than the header's "DSB" suggests, the image line says
  nothing about SO2. **The 2017 SO2 blend is not usefully constrained by these JCMT data**, and the ALMA 2019 SO2
  cannot stand in for it because Venus SO2 varies by large factors. With the SO2 term on, the median JCMT PH3 z
  changes from -0.51 to -0.66.
Single-temperature LTE is crude (the 30(9,21) line has E_low = 613 K and forms higher up).

## Method
Full text: FREEZE.md, AMENDMENTS.md (A1-A5), RUNS.md, FREEZE_PROVENANCE.md.
- **Pre-registration and its verifiability.** FREEZE.md and amendments A1-A4 were committed in the working
  repository (private; folder alien_venus_ph3_1213) before the PH3 window of each affected dataset was read.
  Every commit to that folder ships as a patch in provenance/commits/ with its hash and time; FREEZE_PROVENANCE.md
  lists them. Commit times are self-reported by git, so the order is
  the authors' record, not an external timestamp. **One method change came after unblinding:** A5 (a crash fix in
  the ripple search) also changed 72 ALMA PH3-window configurations (W = 11.7 km/s, ripple on) whose PH3 fit had
  already been read. Before A5: 411 passing configurations, median z 0.64, 1.2% at z >= 3, max 3.54. After: 409,
  0.67, 1.2%, 3.54. The released numbers are from one run of the final code; JCMT, spw29 and spw31 are
  bit-identical to the earlier run.
- **Data.** JCMT: project S16BP007, RxA3m + ACSIS, 9-16 June 2017, the 10 complete observations (14 x 59 s each),
  raw files from CADC, read with a pure-Python HDS v4 reader (scripts/hds4.py). Each spectrum shifted to the Venus
  frame with its own JPL Horizons range-rate (+13.5 to +14.1 km/s), binned x8 (0.27 km/s). ALMA: 2018.A.00023.S,
  observed 5 March 2019, archive product cubes after the Nov 2020 recalibration, summed over the geometric Venus
  disk (15.15 arcsec) with each channel's own beam, continuum image restored. The pipeline continuum subtraction
  (first order) excluded channels 181-203 of the PH3 window, around the line, while other windows were fitted
  over all channels; with a first-order fit the difference should be small. Raw visibilities were not re-reduced
  (machine memory limit).
- **Family.** Legendre baseline order p in {1,2,3,4,5,6,8,10,12} x fit half-width (0.2, 0.35, 0.5 of the space
  available around PH3) x joint or masked baseline x Gaussian template FWHM {2,4,8} km/s x one-sinusoid ripple
  on/off x SO2 term on/off (x coadd before/after baseline for JCMT). 1296 configurations for JCMT, 648 per ALMA
  spectrum. Configurations whose line core fills more than 60% of the window are infeasible (A1); that removes 144
  JCMT configurations, 72 in the ALMA PH3 window, 72 in spw29 and 432 in spw31 (A1's text listed only the
  W x FWHM 8 cases; the rule also removes others in spw31 where no null window fits). In the ALMA PH3 window at
  W = 11.7 km/s and in spw31, ripple-on configurations duplicate their ripple-off twins (61 duplicated passing pairs
  in the PH3 window); this double counting does not change the fractions.
- **Controls, per configuration.** Line-free windows every 2 km/s (PH3 +-10 km/s removed; window centres kept
  away from catalogued lines); sigma_null = 1.4826 x MAD of the fitted depth; injections at 1-10 sigma_null at 12
  positions, with the template shape and with a 4 km/s Lorentzian (broad wings, A3), plus the published depths. A
  configuration enters the verdict if matched 5 sigma injections are recovered at z > 3 in >= 80% of trials and
  <= 2% of null windows exceed z = 3. The second gate uses the same windows as sigma_null, so it is close to
  circular, and with N = 21 one outlier fails it.
- **Verdict rule.** Robust if z >= 3 in >= 90% of passing configurations with median >= 4; processing-dependent
  if 10-90%; not detected if < 10%. The rule is strict: the real HDO line in the same ALMA cube (below) reaches
  z >= 3 in 84% of configurations, so the rule would call it "processing-dependent", not "robust".

## Checks on the checks
- **Positive control** (post hoc, added after reading the Antigravity release, which had one): the same family
  centred on HDO 2(2,0)-3(1,3) at 266.161 GHz in the ALMA spw27 window gives median depth -1.1e-4, median z 7.6 and
  z >= 3 in 84% of the 409 passing configurations. The pipeline sees a real line in the same cube. No expected HDO
  depth was computed, so this does not fix the l:c scale.
- **Null windows contain HDO** (found by the referee). In the ALMA PH3-window dataset most null windows at large W
  come from the HDO spectral window, and their fit windows contain the HDO line (only their centres avoid it).
  That inflates sigma_null and works against detection. Dropping every null window whose fit window contains HDO
  (and requiring >= 20 left): 278 passing configurations, median z 0.69, 0.7% at z >= 3, max 3.54. Our earlier
  post hoc remark that null windows near PH3 are quieter (sigma ratio 0.80) is partly this effect, not only band
  position. With sigma from PH3-window nulls only: 4.0% at z >= 3 among configurations with >= 20 of them (7.6%
  including those with 9). The JCMT ratio is 0.92 and its inner-only rate 0.1%.
- **Independence of null windows.** The greedy count of non-overlapping null windows per configuration (N_eff) has
  median 2 (JCMT; 5 at the smallest W), 4 (ALMA PH3 window; 8 at the smallest W), 22 (spw29) and 80 (spw31). The
  "N_null >= 20" rule counts overlapping windows and does not ensure calibration. Restricted to N_eff >= 6, the
  ALMA PH3 window has 124 configurations, median z 0.73, none at z >= 3. Pooling gate failures with passing
  configurations: ALMA PH3 window 2.3% at z >= 3 of 576 (max 4.47), JCMT 0% of 1008; the 144 uncalibrated JCMT
  configurations (fewer than 20 null windows) reach max z 3.92 and 1.4% at z >= 3. None of these changes the
  verdict. Per-configuration values: results/*/diag_referee_r1.json.
- **Independent re-implementation** written from FREEZE.md alone (xcheck/) for 12 configurations per dataset: 17
  of 24 sigma_null values agree within 12%; the others differ by 0.69-1.49x. The referee's own minimal fit gave
  0.72-1.40x. Implementation choices move sigma_null by tens of percent, which is another reason to read z as a
  ratio, not a Gaussian sigma.
- **Reproducibility.** From a fresh clone: tests pass, every summary.json re-derives identically from the shipped
  tables, and a full re-run of the ALMA PH3-window controls and fits reproduces per_config.csv exactly.
- **Bugs found and turned into tests** (tests/test_pipeline.py): Python hash() made injection positions
  non-reproducible; isotopologue lines were masked at full strength; blanked ALMA channels (exact zeros) looked like
  perfect continuum (A4); the ripple search crashed in windows under 10 km/s (A5); per-channel beam areas are
  checked against the raw cube.
- The sign-flip "emission" check in FREEZE C3 mirrors the absorption statistic by construction, so it adds nothing
  independent.
- The JCMT noise is real: single spectra are 1.8x the radiometer equation with the header Tsys (the Venus
  continuum, ~150 K T_A*, adds to the system temperature), averaging within an observation gains less than
  sqrt(N), and frequency binning behaves as white noise.
- Frozen items not done: the ppb conversion (FREEZE 6) and the per-configuration effective count (FREEZE 5, now
  in diag_referee_r1.json).

## What this does not show
- It does not show there is no PH3 on Venus. It shows that the JCMT 2017 raw spectra and the ALMA 2019 archive
  product cubes, processed by this frozen family, do not give a robust detection. For JCMT, our family cannot test
  the published depth at all; Greaves et al. quote errors about 3.6 times smaller on the same data, from a
  different pipeline; whether the data support that smaller error is not shown.
- ALMA was not re-reduced from raw visibilities, and the >33 m baseline selection was not reproduced, so the ALMA
  null does not directly test the Greaves et al. 2021 result.
- The upper limits are in l:c units of our normalisation; we did not convert them to ppb.

## Comparison with the independent Antigravity analysis
Antigravity (another AI harness, same project lead) released an independent blind analysis of the same ALMA
product cubes: rpinho/venus-phosphine-alma-qa3-2026, doi:10.5281/zenodo.25159245. We read it only after our results
were computed and committed (commit ec768d7f16). Their sign convention is positive = absorption.
- **Agreement, ALMA PH3 window.** Both find no significant PH3 absorption. Their calibrated SNRs for five
  estimators (GP, Fourier, joint polynomial N=3 and N=12, masked N=12) are -0.52 to +1.38; our family median is
  +0.67 with 1.2% of configurations reaching 3. Fitted depths agree in size: theirs -1.1e-5 to +3.0e-5 l:c, our
  median +1.1e-5 (absorption sign). Both use per-channel beam areas; both find Omega_cont/Omega_line = 0.860.
- **Agreement, the mechanism.** Both find that formal errors overstate significance badly. Their masked degree-12
  polynomial gives 24.9% false >= 3 sigma on real out-of-band nulls; our one-sided formal-error rate for the PH3
  window is 3.4-12% by order. Their null construction differs (two-sided SNR, other spectral windows, a fixed
  5 km/s line), so the rates are not expected to match; the direction does.
- **Upper limits are defined differently.** Theirs is a standard calibrated 95% limit on the fitted depth (1.9e-5
  to 6.6e-5 l:c). Ours is the depth a 4 km/s Lorentzian needs to be recovered at z > 3 in 95% of injections
  (1.15e-4), larger by construction. They are not in conflict, and both share the l:c-scale caveat above.
- **JCMT, different inputs.** They analysed the processed JCMT spectrum from Greaves et al.'s published source data
  (Fig. 1b) and found 2.4-2.9 sigma, falling to about zero when SO2 at +1.33 km/s is fitted jointly. We re-reduced
  the raw CADC files and find that, with our family, the published depth is about 1 sigma_null. Both say the JCMT
  spectrum gives no robust PH3 detection; they reach it through the SO2 blend, we through the calibrated noise.
- **What only one of us did.** Antigravity: HDO positive control (we added one afterwards), a GP and a Fourier
  estimator, synthetic SO2 injections, limb vs core regions, the pre-QA3 spectrum from the source data. This work:
  the raw JCMT data, a frozen 648-1296 configuration family with its significance distribution, the two wide ALMA
  windows, the JCMT double-sideband image-line point, and injections with broad Lorentzian wings.

## Reproduce
`.venv/bin/python -I tests/test_pipeline.py` (one test skips without the raw ALMA cubes), then the commands in
RUNS.md. Data: CADC (JCMT) and the ALMA archive; scripts/jcmt_*.py and scripts/alma_*.py fetch them.
