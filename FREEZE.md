# FREEZE — Venus PH3 1-0 reanalysis (alien-venus-ph3, 2026-12-13)

Status: FROZEN at the git commit that first contains this sentence. Written before anyone in this lane
looked at data values within 266.90-266.99 GHz. Data subagents were told not to print, plot or fit
values in that window. Any later change is an amendment (AMENDMENTS.md), dated, with its reason.

## 1. Hypothesis
H1: the public data contain an absorption line at the PH3 J=1-0 rest frequency in Venus's frame,
detected robustly across reasonable processing choices.
H0: the apparent feature is no deeper than what the same processing produces in line-free windows.

Two datasets, analysed separately (never combined into one significance):
- JCMT: June 2017 Venus ACSIS spectra (Greaves et al. 2020), CADC archive.
- ALMA: 2018.A.00023.S, March 2019, the archive version after ALMA's Nov 2020 recalibration.

## 2. Line catalog (fixed)
- PH3 1-0: 266944.5136 MHz (CDMS 034501). Template centre v = 0 km/s in the Venus frame.
- SO2 30(9,21)-31(8,24): 266943.3234 MHz (JPL 64002, E_low 426.1 cm^-1 = 613 K): +1.337 km/s from PH3.
- SO2 13(3,11)-13(2,12): 267537.4499 MHz (JPL 64002, E_low 64.6 cm^-1): SO2 reference line if in band.
- HDO 2(2,0)-3(1,3): 266161.07 MHz: reference line if in band.
- Masked lines: every catalogued line (catalog/lines_265_268_jpl.txt) with abundance-scaled JPL
  intensity log10(I x isotopic abundance) > -5 (33SO2 0.0075, 34SO2 0.042, SO18O 0.004; JPL
  isotopologue intensities are per molecule). No null test position within max(3 FWHM, 10) km/s of one.
  The weak 33SO2 group near -21/-25 km/s falls below the threshold and is not masked.
- JCMT only (RxA3m is double-sideband, LO 262.944662 GHz): image-band lines fold onto the signal axis.
  From the per-spectrum Horizons range-rate (data/jcmt/doppler.tsv, computed from metadata only) they
  land at: SO2 9(3,7)-9(2,8) 258942.199 MHz -> -30.1 km/s (+-0.6) from PH3 (added to the JCMT masked
  list); SO18O 259001.93 -> +37.0 and 34SO2 259022.53 -> +60.1 are below the intensity threshold.
  (Greaves' JCMT fit window, about +-50 km/s, contains the image SO2 line; not a direct blend.)
Frames: JCMT raw spectra are topocentric with no Doppler tracking; each 59 s spectrum is shifted with
the JPL Horizons range-rate at its own time (+13.5 to +14.1 km/s). ALMA cubes are already in the
Venus frame (SPECSYS = SOURCE).

## 3. Statistic
Model in a fit window of half-width W (km/s) centred on the test position:
  y(v) = P_p(v) * [1 + a * G(v; 0, FWHM) + s * G(v; 1.337, FWHM_SO2)] , solved as linear least squares on
  the continuum-normalised spectrum y/P - 1 iterated twice (P_p = Legendre polynomial of order p).
a = line-to-continuum depth (negative = absorption). JCMT is binned x8 (0.27 km/s); ALMA native
channels (0.55 km/s narrow, 1.1 km/s wide). Correlated channels are handled by the empirical sigma.
z = a / sigma_null, with sigma_null = 1.4826 * MAD of a over the line-free null windows run through
the identical configuration (same p, W, mode, FWHM, ripple, SO2 setting). One-sided: absorption z < 0.
We report z_abs = -z (positive = absorption) and the empirical p-value = fraction of null windows with
a <= a_obs (floor 1/(N_null+1)).

## 4. Frozen pipeline family (every combination is run and reported)
- polynomial order p in {1, 2, 3, 4, 5, 6, 8, 10, 12}
- fit half-width W in {0.2, 0.35, 0.5} x W_max, W_max = largest half-width around PH3 that fits inside
  PH3's own contiguous spectral segment minus a 5% guard, capped at 300 km/s (JCMT about 99 km/s, so
  W = 20/35/50; ALMA narrow about 52 km/s, W = 10/18/26). Larger W cannot be null-calibrated in these
  bandwidths (Greaves' ALMA +-40 km/s window spans most of the 117 MHz window), so it is not in the family.
- baseline mode: joint (template fitted with polynomial) | masked (polynomial fitted with
  |v| < 1.5 FWHM excluded, then template fitted to residual)
- template FWHM in {2, 4, 8} km/s (Gaussian)
- ripple: off | on (one sinusoid, period = top Lomb-Scargle peak of the residual over 20-500 km/s,
  with |v| < 10 km/s masked, fitted jointly)
- SO2 term: off | on (FWHM_SO2 = FWHM; s free)
- JCMT only, coadd order: baseline-then-coadd (per observation, weights exposure/Tsys^2) |
  coadd-then-baseline
That is 1296 configurations for JCMT and 648 for each ALMA spectrum.

### Preprocessing (frozen)
JCMT (scripts/prep_jcmt.py): the 10 normal observations of 9-16 June 2017 (14 spectra each; the 8
aborted ones with 1-5 spectra are dropped), each spectrum Doppler-shifted to the Venus frame and
linearly interpolated to a common grid, averaged within each observation, 5% trimmed from each band
edge, then binned x8. April/May 2017 data from the same project are not used.
ALMA (scripts/prep_alma.py): archive product cubes (pipeline-calibrated after the Nov 2020 fix,
first-order continuum-subtracted), summed over the geometric Venus disk (Horizons diameter 15.15
arcsec, centred on the phase centre), each channel divided by its own beam area, plus the continuum
image summed over the same disk (2696 Jy) restored, so l:c is relative to the product continuum. A
"continuum > 50% of peak" mask selects nearly the same pixels (7059 vs 7033), so it is not a family axis.
Datasets: JCMT (primary); ALMA-narrow = PH3 spw25/45/65 + HDO spw27/47/67 (same setup, nulls come
from both; primary); ALMA-wide29 and ALMA-wide31 (1.1 km/s channels, about 2 GHz, secondary checks).

## 5. Controls (run before the PH3 window is read)
Null windows: test positions every 2 km/s inside each contiguous segment (fit window fully inside it),
more than max(3 FWHM, 10 km/s) from PH3 and from every masked line; the channels with |v_PH3| < 10 km/s
are removed from every null window, and a window must keep >= 80% of its channels; other lines inside
a null window are left in, as SO2 and 33SO2 are inside the PH3 window. Null windows overlap, so the
effective independent count is smaller than N_null and is reported (segment length / 2W); N_null reported per configuration (needed >= 20, else that
configuration is reported as "uncalibrated" and excluded from the verdict count).
C1 false-detection rate: in null windows, fraction with |z_formal| > 3 using the FORMAL least-squares
  error (the naive analysis) and fraction with z_abs > 3 using sigma_null. Reported per p.
C2 injection-recovery: inject Gaussian absorption at null positions with depth d = k x sigma_null,
  k in {1, 2, 3, 4, 5, 7, 10}, and also at the published depths (prior_art/PRIOR_ART.md): JCMT l:c -2.5e-4 (Greaves 2020) and
  -2.1e-4 (Greaves 2021 converged); ALMA -0.87e-4 (Greaves 2020) and -1.8e-4 (Greaves 2021 recalibrated). Report recovered depth bias (a_rec / d) and completeness
  (fraction z_abs > 3). Order-p suppression of real lines is the expected failure mode.
C3 emission test: the same pipeline on the sign-flipped spectrum at PH3 should give no detection.
Pass rule for a configuration to enter the verdict: C2 completeness at k = 5 >= 80% and C1
  (sigma_null) rate <= 2%. Failing configurations are listed, not hidden.

## 6. Verdict rule (per dataset, over configurations that pass controls)
- ROBUST DETECTION: z_abs >= 3 in >= 90% of configurations and median z_abs >= 4.
- PROCESSING-DEPENDENT: z_abs >= 3 in 10-90% of configurations.
- NOT DETECTED: z_abs >= 3 in < 10% of configurations; then quote the 95th-percentile upper limit on
  depth from injection (depth recovered at z_abs > 3 in 95% of trials, median over configs) and convert
  to ppb only by scaling the published depth-to-abundance relation (no new radiative transfer).
Report the full z_abs distribution (histogram, median, 5-95%), split by p and by SO2 on/off.

## 7. SO2 blend test
(a) SO2-on vs SO2-off: change in PH3 z distribution.
(b) Reference SO2 line in the same spectrum: JCMT image-band SO2 9(3,7)-9(2,8) (at -30.1 km/s);
ALMA-wide29 SO2 13(3,11)-13(2,12) at 267537.45 MHz. Measure its depth with the same family (template
centred on it, median over passing configs) and predict the 30(9,21)-31(8,24) depth for LTE
T_ex in {200, 250, 300} K from the JPL 300 K intensities (the partition function cancels between two
SO2 lines; Boltzmann and stimulated-emission factors applied). Report the predicted SO2 contribution
at PH3 and whether SO2 alone could explain the observed depth. Single-temperature LTE is crude
(the 613 K line forms higher); stated as such.

## 8. Compute and limits
Machine memory cap: every process < 0.5 GB (orchestrator, 12-13). Raw ALMA ASDMs (98 GB) are
downloading but cannot be calibrated or imaged under that cap, so no ALMA re-reduction is in scope.

## 9. What would change the verdict (disclosed in advance)
The ALMA product cube includes all baselines; long baselines resolve out the Venus continuum and
Greaves 2021 used a restricted baseline set. If only product cubes can be processed, ALMA results
are labelled "pipeline-product" and are not a full re-reduction.
