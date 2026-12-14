# Referee report R1: Venus PH3 frozen-family reanalysis (blind, clean-room)

Referee: Claude Opus 5.5 (AI), acting as an independent referee. I used only this repository and the supplied
interpreter. Review started 2026-12-14 07:18:55 EST and ended 07:26:26 EST. Every process stayed under 0.25 GB
RSS (peak measured 234 MB) and no more than one process ran at a time.

## Summary judgement

The headline verdict reproduces: NOT DETECTED under the frozen rule for JCMT, ALMA-narrow, wide29 and wide31.
- All four `summary.json` files re-derive bit-identically from the shipped tables.
- Re-fitting PH3 from the shipped spectra with the repository code reproduces `target.csv` exactly (18 random
  configurations).
- The verdict survives every stress test I tried on the null calibration:
  - removing null windows that contain the HDO line;
  - using only null windows from the PH3 spectral window;
  - re-including the configurations that failed the gate;
  - a minimal independent fit written from scratch.

The fraction of configurations at z >= 3 never got near the 10% threshold.

Several supporting claims are wrong or overstated:
- the published-depth "power" statement for ALMA;
- the JCMT SO2 bound;
- "every passing configuration";
- "each amendment committed before the affected PH3 window was read".

The pre-registration cannot be checked from this repository, and the null calibration has representativeness
and independence problems. These are MAJOR: they must be fixed or disclosed. None of them overturns the stated
conclusion, so I found nothing FATAL.

## Commands run (all from the repo root or from a scratch copy in `referee_tmp/`, interpreter `PY` = the supplied .venv, `-I`, `OMP_NUM_THREADS=1`)
1. `git log --stat`, then `cat` of README, FREEZE*, AMENDMENTS, RUNS, REPORT and the scripts. Also
   `git diff 4a60706 5ef3b3b` on the documentation files, and `git cat-file -t c7319e4e71`, which failed
   (the object is not in the repo).
2. `rsync` the repo to `referee_tmp/repo` (the shipped results were not touched), then
   `PY -I tests/test_pipeline.py`. Result: 9 PASS and 1 skip, 3.0 s, 68 MB.
3. `PY -I scripts/analyze.py {alma_narrow,jcmt,alma_wide29,alma_wide31}` in the copy, then a dict diff against
   the shipped `summary.json`. Result: no differences, 1.5-6 s each, at most 234 MB.
4. Ad hoc pandas checks (inline `PY -I -c`) on `per_config.csv`, `nulls.csv.gz`, `inject.csv.gz` and
   `line_*.csv`:
   - pass/fail breakdown;
   - null-window geometry from `run_family.null_centres`;
   - sigma_null by segment and by HDO proximity;
   - published-depth completeness per configuration;
   - ripple-on/off duplicates;
   - formal-error false-alarm rates (FDR), including z < -5;
   - JCMT SO2 upper-limit arithmetic;
   - xcheck comparison;
   - HDO control.
5. `PY -I referee_tmp/chk/spot.py referee_tmp/repo`. It re-fits 6 random configurations per dataset with
   `run_family.target_job` and compares them with `target.csv`; the maximum difference was 0. It then runs an
   independent minimal fit (numpy Legendre + Gaussian, strict null windows that do not overlap PH3 or HDO) on
   ALMA-narrow. 0.5 s, 94 MB.
6. SO2 ratio and DSB image-frequency arithmetic, done by hand (shown below).

I did not re-run the full controls; spot checks only.

## Findings

### MAJOR 1: the freeze cannot be verified from this repository, and REPORT says it can
- The release has two commits:
  - 4a60706 (07:01 on 14 Dec) holds FREEZE.md together with every result;
  - 5ef3b3b regenerates the results.
- The commits that FREEZE_PROVENANCE.md cites do not exist here (`git cat-file c7319e4e71` reports
  "Not a valid object name"). These are c7319e4e71, 8321cdc97c, 9ee1688365, aa2cf0c172, 45d410a0d8 and
  ec768d7f16.
- FREEZE.md says it is "FROZEN at the git commit that first contains this sentence". In this repository, that
  commit already contains the PH3 results.
- REPORT.md (Method) says "git history shows the order". For this release that is false.

Fix: ship the original history, or a verifiable external timestamp (for example a Zenodo/OSF deposit of
FREEZE.md before 13 Dec 11:01). Otherwise, describe the work as "frozen according to the authors' log, not
independently verifiable".

Mitigation: the result runs against the published claim and is uniform across the family, so the
cherry-picking that a freeze protects against is not a plausible explanation for it.

### MAJOR 2: amendment A5 changed the primary ALMA dataset after its PH3 window was read; REPORT says the opposite
- Timeline from FREEZE_PROVENANCE:
  - the ALMA-narrow PH3 fits were done at 13 Dec 11:01;
  - A5 was committed at 14 Dec 06:57;
  - by AMENDMENTS (correction), A5 changed 72 ALMA-narrow configurations.
- The released numbers changed (411 passing → 409; median 0.64 → 0.67). AMENDMENTS.md discloses this.
- REPORT.md still says "A1-A5, each committed before the affected PH3 window was read". That is false for A5
  and ALMA-narrow.
- The change is a defensible bug fix, and it is small. REPORT should say plainly that one post-unblinding
  method change touched ALMA-narrow, and keep the pre-A5 numbers next to the post-A5 ones.

### MAJOR 3: null windows are not representative of the PH3 window (the HDO line sits inside most ALMA-narrow null windows at large W)
- At W = 29.3 km/s (wfrac 0.5), the ALMA-narrow null set has about 9 windows from the PH3 spw and 24 from the
  HDO spw (median over passing configurations).
- Of those 24, only 1 has a fit window that excludes HDO 266.161 GHz. That line is a real line detected at a
  median z of 7.6. It is masked only as a window centre (more than max(3 FWHM, 10) km/s away), not as content.
- At W = 20.5, 14 of the 33 HDO-spw windows contain HDO.
- The PH3 window contains nothing comparable: the predicted SO2 is about 3-7e-6.
- Measured effect: sigma from PH3-spw windows only, divided by the frozen sigma_null, is 0.88, 0.84 and 0.59 at
  W = 11.7, 20.5 and 29.3. HDO-spw windows give 1.06-1.15, and HDO-free HDO-spw windows give about 1.0. So the
  "quieter near PH3" pattern that REPORT reports post hoc (ratio 0.80) is partly HDO contamination, not only
  band position. It inflates sigma_null and deflates z, which works against detection.
- Robustness, which I ran:
  - With windows containing HDO removed and N >= 20 required:
    - frozen passing set: 0.7% at z >= 3 (n = 278, max 3.54);
    - all calibrated configurations: 1.9-2.2% at z >= 3, max 4.48.
  - With PH3-spw-only sigma: 7.6% at z >= 3 (4.0% when n >= 20).
  - The verdict holds in every case.
- REPORT must:
  - state this;
  - give the HDO-free result;
  - drop the explanation that the effect comes only from position in the band.

### MAJOR 4: null windows are highly overlapping; sigma_null rests on very few independent stretches, and the gate does not see it
- Windows step by 2 km/s. Maximum number of non-overlapping windows I found:

  | Dataset | W (km/s) | N_null | Non-overlapping |
  |---|---|---|---|
  | ALMA-narrow | 29.3 | 21-35 | 4 |
  | ALMA-narrow | 20.5 | 42-58 | 4 |
  | ALMA-narrow | 11.7 | 79-81 | 8 |
  | JCMT | 34.7 | 29-46 | 2 |
  | JCMT | 49.6 | 24-27 | 2 |
  | JCMT | 19.8 | 63-66 | 4-5 |

- The pass rule "N_null >= 20" counts overlapping windows, so it does not ensure calibration. A MAD from 2-4
  independent stretches is uncertain by tens of percent, and treating z as Gaussian sigma is not justified.
- Implementation spread is of the same size:
  - xcheck sigma_null differs from the main pipeline by 0.67-1.46x;
  - my minimal implementation gives 0.72-1.40x (for p = 8, FWHM 4, W 20.5: z 2.43 against the frozen 1.75).
- The C1 gate (at most 2% of nulls with z_null > 3) uses the same windows that define sigma_null, so it is
  nearly circular. With N = 21, a single outlier fails it. The gate excluded 167 ALMA-narrow configurations
  whose PH3 z values run higher (median 1.13, 4.8% at z >= 3, max 4.47). Pooled with the passing ones, 2.3% of
  the 576 calibrated configurations are at z >= 3, so the verdict does not change.
- FREEZE §5 says the effective independent count "is reported". It appears nowhere in `per_config.csv` or
  `summary.json`. That is a frozen reporting item silently dropped.

Fix:
- report N_eff (or the number of non-overlapping windows) per configuration;
- give the verdict restricted to configurations with N_eff above some minimum;
- describe z as a calibrated ratio with tens-of-percent uncertainty, not as Gaussian sigma.

### MAJOR 5: the ALMA "power" claim is overstated, and the README states it without the caveat
- README: "lines at the published depths would have been seen".
- REPORT adds that the two l:c scales differ and calls the comparison "indicative, not exact". The repository's
  own PRIOR_ART.md shows the gap may be large:
  - Greaves 2021's -1.8e-4 is relative to a >33 m filtered continuum that keeps about 22% of the flux;
  - spatial-filtering losses are 60-92%;
  - a compact cloud keeps a different fraction of its line than the disc continuum does.
- If the absorbing gas were compact and unfiltered, -1.8e-4 relative to 22% of the continuum is about -4e-5
  relative to the full continuum. That is well below the 95% limit of 1.15e-4 used here.
- Two further reasons the scale is unsettled:
  - the product line cubes are described as "dirty-ish" (data/alma/PROVENANCE.md). The disc sum of a lightly
    cleaned, continuum-subtracted cube is normalised by a cleaned continuum (2696 Jy). Injections into the final
    1-D spectrum cannot test that transfer function;
  - the HDO positive control shows that the cube carries line signal, but no expected HDO depth is given, so it
    does not fix the l:c scale.
- Greaves' signal is reported in >33 m data. Snellen 2020 found nothing (SNR ≤ 1) with all baselines. So an
  all-baseline null result does not directly test the published claim.

Fix: qualify the README sentence, and give the plausible range of the conversion factor.

### MAJOR 6: "recovered at z > 3 in every passing configuration" (ALMA, -1.8e-4) is false
- Over the 409 passing ALMA-narrow configurations, completeness at -1.8e-4 (matched Gaussian) is:
  - 1.0 in 76.0% of them;
  - at least 0.8 in 83.6%;
  - 0 in 4.4% (mostly FWHM 8 km/s, where sigma_null is about 1.25e-4).
- The Lorentzian is similar (26% below 1).
- REPORT took the by-p medians (all 1.0) and stated them as "every configuration".

Fix: give the per-configuration fraction.

### MAJOR 7: the JCMT SO2 statement "negligible either way" does not follow
- The JCMT reference line, SO2 9(3,7)-9(2,8) in the image band, is undetected: median z 0.09, median depth
  -2.2e-5.
- `so2_blend.py` multiplies that undetected median by the LTE ratio and gets -1.2e-6 to -3.2e-6, which it calls
  negligible. A non-detection gives an upper limit, not a point value.
- 3 sigma_null is 8.6e-4. Times the ratio (0.055-0.142), the bound on the blend at PH3 is 4.8e-5 to 1.2e-4.
  That is 19-49% of the published -2.5e-4: not negligible.
- If the image sideband is suppressed (one of REPORT's own two options), the image line says nothing about SO2
  at all.
- The JCMT data therefore do not bound the 2017 SO2 blend. Borrowing ALMA 2019 SO2 across epochs is not valid
  either, because Venus SO2 varies by large factors.

Fix: replace the statement with the upper-limit bound, or with "not constrained by these data".

### MAJOR 8: the JCMT "cannot test" conclusion belongs to this family and this reduction, not to "the raw data"
- REPORT says "the raw data cannot test it". The family has no multi-component Fourier or multi-sinusoid ripple
  removal. That is Greaves' main JCMT method (PRIOR_ART: 6 Fourier components, ripple periods 8-16 per
  250 MHz, varying by observation). The family has one sinusoid plus a polynomial.
- sigma_null (2.9e-4) is 3.6 times the published error and about 5 times Greaves' Fourier baseline sigma.
- There is no JCMT positive control. No line is detected in the JCMT spectrum, the image SO2 included, so the
  frequency axis, Doppler sign and sideband handling are not validated on the sky.
- The ORAC-DR archive products were downloaded but no noise comparison against them is reported.

Fix:
- say "with this family" instead of "the raw data";
- add a line-free noise comparison with the archive reduced spectra;
- state that the JCMT reduction has no positive control.

The "+1.6e-4 emission sign" remark should carry the same caveat.

### MAJOR 9: the wide31 family is mostly degenerate, and A1 misstates its scope
- For wide31, W_max is 23.9 km/s: the frozen 5% guard is 5% of a roughly 2000 km/s segment. The fit windows
  are therefore ±4.8, 8.4 and 11.9 km/s.
- 432 of 648 configurations are infeasible (all of wfrac 0.2, all of FWHM 8). A1 instead says only
  "13.3 x 8 (ALMA wide31)", which is wrong.
- Every ripple-on configuration in wide31 is identical to its ripple-off twin (108/108; checked on a and
  sigma_null). So the 164 passing configurations are about 84 distinct ones.
- The PH3 fit windows (±8-12 km/s) are about as wide as the line plus its core mask. They cannot separate a
  4-8 km/s line from the baseline in any useful way.
- In wide31 the failing configurations include z = 21.8.

Fix: in REPORT, either drop wide31 as uninformative or state these limits next to its row in the table.

### MINOR
1. ALMA-narrow W = 11.7: after A5, the 72 ripple-on configurations duplicate their ripple-off twins (61
   duplicated pairs both pass), so they are counted twice in the distribution. Effect on the fractions is
   negligible; disclose it.
2. The upper limit's "95% completeness" uses 12 injection positions, so it means 12 of 12. The k grid
   {.., 5, 7, 10} quantises the limit. 22 passing configurations with no k reaching 95% are dropped from the
   median as NaN, which biases the limit low. The JCMT Lorentzian limit (1.95e-3, about 8 times the published
   depth) is not reported in REPORT and should be.
3. The REPORT figure of 7.1% for the ALMA-narrow formal-error FDR does not reproduce from the shipped tables.
   The median over calibrated p >= 2 configurations is 6.1% (6.9% for all p). It looks stale from before
   regeneration. The JCMT 3.7%, wide29 13% and wide31 7.3% reproduce. The means over configurations are much
   higher (10-16%). The range "sigma_null is 1.5-4.4x formal" excludes wide31 (0.70-12.9x by p). The claim
   "even 5 sigma is not rare" holds: 5-8% of pooled null windows reach formal z < -5.
4. xcheck agreement: matching the xcheck rows against the main pipeline (FWHM 4, ripple off, SO2 off,
   coadd-first), I get 17 of 24 within 12%, not 19. There are also gaps of 0.82x and 0.86x besides the three
   quoted. Re-state.
5. The frozen rule gives a calibration warning that REPORT omits. The real HDO line, at median z 7.6, reaches
   z >= 3 in only 84% of passing configurations. So the frozen rule would label a clearly real line
   "PROCESSING-DEPENDENT", not "ROBUST". REPORT should say how strict the rule is.
6. Frozen items not done or not prominent:
   - ppb conversion (FREEZE §6) is not done; this is disclosed;
   - the SO2-on/off comparison (FREEZE §7a) is only in `summary.json`, not in REPORT.
7. The SO2 13(3,11) reference line (ALMA wide29) has OCS 267530.24 MHz (JPL log I -2.49) 8.1 km/s away,
   inside every fit window. It is not fitted, so it can bias the reference depth: median z 2.6, itself marginal.
8. Smaller items:
   - FREEZE §4 still carries the stale W values (A2 corrects them);
   - README says "two skip"; I saw one;
   - README calls the ALMA data "ALMA 2019" while the claim says 2018.A.00023.S. These are consistent
     (observed March 2019) but should be worded the same way.
9. Prior art: "what is new" (a significance distribution over a pre-fixed family with null and injection
   calibration on both datasets) agrees with the dossier's §13. But:
   - "pre-registered" is not verifiable (MAJOR 1);
   - most of the dossier's own "open space" list is not done: baseline cuts, QA2/QA3, non-overlapping windows,
     Fourier baselines, RT-shaped injections.
   "That is what this is" should be scoped to what was actually done.
10. ALMA product continuum subtraction (uvcontsub order 1) excluded narrow-spw channels 181-203 (the PH3
    region) from the continuum fit. Null windows elsewhere were treated differently. With first order the
    effect should be small; mention it.

## Checks that passed
- SO2 ratios: I recomputed by hand. For the alma_13_3_11 reference at 200 K: 10^-0.986 × exp(-361.5 ×
  1.4388 × (1/200 - 1/300)) = 0.1033 × 0.420 = 0.0434, which gives -3.0e-6 at PH3. At 300 K: 0.103, giving
  -7.2e-6. Both match. The partition function cancels and stimulated emission is applied correctly. The
  +1.337 km/s offset is correct.
- DSB image line: LO 262944.662 MHz and range-rate 13.8 km/s give an image SO2 at 258930.28 MHz topocentric.
  Its signal-axis position is 266959.04 MHz topocentric, which is 266971.33 MHz in the Venus frame, or
  -30.12 km/s from PH3. The spread is ±0.6 km/s for range-rates 13.5-14.1. Both match. It is not a direct
  blend, as REPORT says.
- The verdict rule in analyze.py matches FREEZE §6. Every configuration appears in `per_config.csv`, and
  infeasible, uncalibrated and failing configurations can be identified. Nothing was dropped outside the
  documented rules. (The 144 uncalibrated JCMT configurations reach max z 3.92 and 1.4% at z >= 3; FREEZE
  excludes them, and they belong in REPORT.)
- Injection: A3 correctly identifies that matched-shape injection is exactly linear (bias 1.000) and adds a
  4 km/s Lorentzian. Lorentzian depth retention is 0.72-0.90 (ALMA-narrow) and 0.79-0.94 (JCMT). This is a
  reasonable test of polynomial absorption of wings, though not of uv-plane or imaging losses (MAJOR 5).
- HDO positive control reproduces: median depth -1.14e-4, median z 7.59, 83.9% at z >= 3.
- REPORT's wording avoids "debunked" and "confirmed", and "What this does not show" is appropriate. The
  overstatements are those listed in MAJOR 5-8.

VERDICT: PASS
