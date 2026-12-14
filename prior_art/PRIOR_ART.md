# Prior art: Venus PH3 J=1-0 (266.9445 GHz), JCMT 2017 and ALMA 2019

Compiled 2026-12-13 for the alien_venus_ph3_1213 lane. Sources were read from arXiv full texts, extracted to text locally. DOIs were checked against Crossref. Catalogue frequencies were pulled from the CDMS and JPL `.cat` files. Paraphrase is the default here, and any direct quote is under 15 words. **[UNVERIFIED]** marks anything I could not check against a primary text.

---

## 0. Rest frequencies and contaminants (the starting point for any pipeline)

The table below comes from the CDMS classic and JPL catalogue files, downloaded 2026-12-13. Velocities are in the PH3 1-0 rest frame, with v = c(f_PH3 - f)/f_PH3. A positive v means the line sits at lower frequency (red side).

| Species / transition | Catalogue | Rest freq (MHz) | unc. (MHz) | E_lower (K) | log10 I(300 K) | v offset (km/s) |
|---|---|---|---|---|---|---|
| **PH3 J=1-0** | CDMS 034501 | **266944.5136** | 0.0002 | 0 | -3.425 | 0 (reference) |
| PH3 J=1-0 (older value) | JPL 034003 | 266944.6620 | 0.0100 | 0 | -3.419 | -0.167 |
| **SO2 30(9,21)-31(8,24)**, v=0 | CDMS 064502 | **266943.3246** | 0.0012 | 613.1 | -3.995 | **+1.335** |
| same | JPL 064002 | 266943.3234 | 0.0026 | 613.1 | -3.961 | +1.337 |
| 33SO2 35(5,31)-36(2,34) (4 hfs comps) | CDMS 065501 | 266962.76-266966.62 | ~0.104 | 628.8 | ~-5.5 | -20.5 to -24.8 |
| SO18O 28(4,24)-28(3,25) | CDMS 066502 / JPL 066004 | 266977.771 | 0.015 | 380.9 | -3.260* | -37.35 |
| (l-HC4N, not plausible on Venus) | CDMS 063501 | ~266986.3-266986.9 | 2.45 | ~366 | -1.7 | -47 |

- **The SO2 contaminant is 1.189 MHz (1.335 km/s) below PH3 in frequency, not 0.1 MHz or 0.1 km/s.** The quantum numbers are **30(9,21)-31(8,24)**, not 30(9,21)-30(8,22). Greaves et al. 2022 prints the transition as "3(18,24)" in places, which is a typo. Every paper in the debate quotes "+1.3 km/s".
- Greaves 2020 tuned the telescopes to the old JPL frequency, 266.944662 GHz, then re-referenced the analysis to 266.9445 GHz. That leaves the central channel offset by about 0.18 km/s; my catalogue difference gives 0.167 km/s.
- Greaves 2020 SI Table 1 (from CDMS) and Villanueva 2021 both give PH3 266.944513/266.944514 GHz and SO2 266.943325/266.943329 GHz.
- The SO2 reference line used to bound the contaminant is SO2 13(3,11)-13(2,12) at **267.537458 GHz** (Villanueva 2021). It falls in the ALMA wideband window and the JCMT-Venus 'Ū'ū band. The Akins 2021 abstract misprints it as "257.54 GHz". HDO 2(2,0)-3(1,3) is at 266.161070 GHz, in the same ALMA dataset.
- No other Venus-plausible species has a catalogued line within ±50 km/s. I checked HDO, H2O, H2O2, OCS (and isotopologues), SO, 34SO, HCl, H37Cl, H2SO4 (JPL 098001), SO2 v2=1, 34SO2 and O3; only the rows in the table above fall inside the window. The 33SO2 and SO18O lines do fall inside a ±40-50 km/s baseline-fit window, so a pipeline should know where they are.
- \*Isotopologue intensities: **[UNVERIFIED]** whether these CDMS/JPL entries are scaled for isotopic abundance. If they are not, applying 18O/16O ≈ 2e-3 ×2 and Boltzmann-scaling to about 200 K puts SO18O at roughly 3% of the SO2 30(9,21) contaminant line, so it is negligible. That estimate is my calculation, not a published one.
- Greaves 2020 SI also lists exotic coincidences within 2.5 MHz (e.g. HC3N v7=4 at +1.3 km/s, SiS at +3.1 km/s, glycine, CH3COOH). All are implausible for Venus.
- Telluric lines: Greaves 2020 places the nearest telluric feature in the ALMA high-resolution spw at 267.3 GHz. The Venus-Earth velocity was +13.5 to +14.1 km/s at JCMT and +11.6 to +12.0 km/s at ALMA.

Useful numbers at 266.9445 GHz:
- 1 MHz = 1.123 km/s.
- The JCMT "16 MHz ripple" has a period of 17.97 km/s.
- JCMT 2017 channel: 30.5 kHz = 0.0343 km/s.
- ALMA narrowband channel: 61.0 kHz = 0.0685 km/s.
- ALMA wideband channel: 976.6 kHz = 1.097 km/s.

---

## 1. Greaves et al. 2020/2021: the discovery paper

**Greaves, J.S., Richards, A.M.S., Bains, W., et al. "Phosphine gas in the cloud decks of Venus." Nature Astronomy 5, 655-664 (2021; online 2020-09-14).** DOI [10.1038/s41550-020-1174-4](https://doi.org/10.1038/s41550-020-1174-4); arXiv [2009.06593](https://arxiv.org/abs/2009.06593). On 2020-11-20 the journal added an editor's note telling readers not to rely on the ALMA numbers.

### JCMT data
- **Project S16BP007** (service programme, semester 2016B), held at CADC/JCMT archive. Receiver **RxA3**, backend **ACSIS**.
- Usable observations, all in the morning (UT 15:30-20:40), June 2017: 9th (#49), 11th (#96, 97), 12th (#97, 100), 14th (#76, 78) and 16th (#49, 52, 55, 59).
- That is 10 observations × 14 samples of about 2 min each, giving **140 spectra**. Observation #79 on 10 June was rejected as too noisy, and the short lost-lock observations were also rejected.
- Correlator setup: **8192 channels over 250 MHz**, i.e. 0.03427 km/s per channel.
- Beam-switched with a 60" chop. Beam about 19"; Venus was 22" across at phase 0.55.
- Tsys 460 ± 50 K. τ225 = 0.09-0.17. Airmass 1.01-1.90. Mean continuum TA* = 152 ± 15 K.

### JCMT processing (three steps, applied per sub-scan)
1. Fit a **4th-order polynomial** over the full passband to remove the dominant quasi-sinusoidal ripple, which is up to 2 K in TA*.
2. Boxcar-filter the spectrum over **1024 channels**, fit a **9th-order polynomial** to the filtered spectrum, and subtract that polynomial from the unfiltered data. This removes a second ripple of about 0.1 K.
3. Remove the residual ripple, which has about 8 and 16 periods across 250 MHz (the known JCMT 16-MHz ripple). The passband is truncated to **100 km/s** and an **8th-order polynomial** is fitted outside an interpolation interval |v| < v_mask.
   - The adopted mask is **|v| = 5 km/s**, i.e. the fit uses v < -5 and v > +5 km/s.
   - Masks of 2 and 8 km/s are used as the systematic bounds.
   - The allowed range was ~4-16 km/s, and no more than ~18 km/s can be interpolated.
   - The order was described as "an empirical minimum" just below the expected N+1.
   - Thompson 2021 reproduced this step as a 100 km/s window running from -36 to +64 km/s.
- An l:c spectrum is formed per sub-observation.
- A co-author reduced the data independently by collapsing over time and fitting one low-order polynomial. The line was recovered, but at lower S/N.
- Line-wing loss: the processed model line keeps about 60% of its depth. In 1000 tests with random sine-wave ripples and |v| = 8 km/s, the median was also about 60%, with a few percent of tests recovering the full depth.

### JCMT result (Table 1)
| Quantity | Value |
|---|---|
| l:c depth (whole planet) | **-2.5 ± 0.8 × 10^-4**; masks 2/8 km/s give -2.2 / -3.1 |
| Centroid | -0.2 ± 1.1 km/s |
| FWHM | 3.6 ± 1.2 km/s; 2.8 / 8.2 km/s for masks 2/8 |
| Line-integrated S/N over 10 km/s | **4.3**; 3.0 / 6.7 for masks 2/8 |
| Per-bin noise | 1σ = 0.46 × 10^-4 per 3.5 km/s bin |
| Abundance | **~20 ppb**; ~20-30 ppb depending on broadening, systematics -2/+5 ppb |
| Broadening coefficient adopted | 0.186 cm^-1/atm (NH3 proxy) |

### ALMA data
- Project **2018.A.00023.S** (Cycle 6 DDT), observed **2019-03-05** in 2 EBs, 12:19-15:50 UTC.
- **44 × 12 m antennas**, baselines **15-314 m** (C-2 according to Akins 2021).
- Venus was 15.36" across at phase 0.74.
- Bandpass and flux calibrator: **Callisto**. Phase calibrator: J2000-1748.
- Spectral setup: four spws in two pairs, each pair one **1.875 GHz** (wideband) and one **117.1875 MHz** (narrowband) window, every spw with **1920 channels**. One pair was centred near 266.9 GHz (PH3), the other near 266.1 GHz (HDO).
- Each band was observed with three LO settings.
- Tsys about 100 K; PWV 1.6-2.1 mm.
- Analysis resolution: about 8 channels binned to **0.55 km/s**. Synthesized beam 1.088" × 0.777"; rms about 3.5 mJy/beam per channel.

### ALMA processing
- QA2 calibration was run by the UK ARC node, with Callisto restricted to baselines < 180 kλ.
- **All baselines < 33 m were flagged.** The authors tested cuts from 20 to 50 m. After the cut, the largest angular scale imaged reliably is 4.3" and the largest detected is 7.1".
- Phase-only self-calibration with a 30 s solution interval, excluding the central channels. A 1st-order continuum fit was subtracted in the uv domain. Imaging used a 15.36" mask.
- Spectra were extracted as latitude bands (zonal "side-to-side" means), because limb ripples and gradients were present.
- Final step: a **12th-order polynomial** over **±40 km/s**, interpolated across **|v| < 5 km/s**. The authors report that order 11 was noisier and order 14 gave no improvement.
- Continuum values used: 16.1 (whole planet), 16.3 (equator), 16.2 (mid-latitude) and 13.8 (polar) Jy/beam. The primary-beam-corrected whole-planet flux was 2769 Jy.
- The original bandpass used 8-MHz channel averaging on Callisto. The later re-analysis (arXiv 2011.08176) says 4 MHz; **[discrepancy noted]**.

### ALMA result (Table 1)
| Region | l:c depth (×10^-4) | Centroid (km/s) | FWHM (km/s) | S/N |
|---|---|---|---|---|
| Whole planet | **-0.87 ± 0.11** | +0.7 ± 0.3 | 4.1 ± 0.5 | **13.3** (widely quoted as "~15σ") |
| Equator | -0.39 ± 0.14 | — | — | 5.0 |
| Mid-latitude | -1.26 ± 0.14 | — | — | 14.5 |
| Polar | 3σ limit -0.29 | — | — | — |

- Spatial filtering: comparing continua with and without the short baselines gives losses of 60% (polar) to 92% (equator). Correcting the whole-planet line for this would take the l:c from -0.9 to -4.9 × 10^-4.
- A simulated 8" off-centre cloud lost 37.5% of its line signal with all baselines and 80-90% with the < 33 m baselines removed.

### Robustness tests reported
- ALMA offset test: the same reduction was run on windows **offset ±400 channels** (2 windows only). The artefacts produced were about 2 channels wide, with integrated l:c of 18 ± 4% (14-22%) of the real line and FWHM 1.8 and 2.4 km/s, versus 4.1 km/s for the real line.
- "Double-coincidence" test: the JCMT and ALMA spectra were compared *before* the final polynomial step, and no other common absorption feature was found.
- ALMA wideband check: a 1st-order fit over -20 to -5 and +5 to +20 km/s gave a line about 50% deeper than in the narrowband data, at -0.9 ± 0.6 km/s, of "modest significance".
- SO2 bound from the wideband SO2 13(3,11)-13(2,12) non-detection: **≤10 ppb SO2 above 88 km**. That implies a contaminant l:c of at most -0.2 × 10^-4 (the model gives < 2 × 10^-5), a contribution under 10% (8%) of the line integrated over ±5 km/s, and a centroid shift under 0.1 km/s.

---

## 2. Snellen et al. 2020: ALMA re-analysis

**Snellen, I.A.G., Guzman-Ramirez, L., Hogerheijde, M.R., Hygate, A.P.S., van der Tak, F.F.S. "Re-analysis of the 267 GHz ALMA observations of Venus. No statistically significant detection of phosphine." A&A 644, L2 (2020).** DOI [10.1051/0004-6361/202039717](https://doi.org/10.1051/0004-6361/202039717); arXiv [2010.09761](https://arxiv.org/abs/2010.09761).

- **Data:** the original (pre-QA3) 2018.A.00023.S narrowband data, processed with the Greaves scripts. They cut baselines at **>33 m**, and also produced all-baseline, >20 m and >50 m versions; those cuts sit at the 1st, 2nd and 3rd visibility minima. Spectra were binned to **1.10 km/s**.
  - Limb exclusion: pixels within 1.16" of the limb were dropped.
  - Their continuum came out at 12.8 Jy/beam, against 16.1 Jy/beam in Greaves 2020.
  - Imaging: multiscale clean, niter 1e6.
- **Reproduction:** with the 12th-order fit over ±40 km/s and a |v| < 5 km/s mask, they get SNR **~18**. SNR was defined as peak over std after a 7-step boxcar; Greaves reported 15σ.
- **Critique mechanism:** removing a high-order polynomial over a short range suppresses the surrounding noise and ripple, which inflates the apparent significance.
  - Searching by eye within |v| < 60 km/s and applying the same recipe produced **at least 5 other features with SNR > 10**: 3 in absorption and 2 in emission, none with a plausible assignment.
  - This is a hand-picked demonstration, not a systematic false-alarm rate.
- **Independent analysis:**
  - Removing a **3rd-order polynomial** from the disc-averaged spectrum leaves std = **3.5 × 10^-5**, and the PH3 dip has **SNR ~2**. With no polynomial at all the SNR is about 1.
  - The noise histogram is **bimodal and non-Gaussian**, so no false-alarm probability can be attached.
  - Ripples alone can give extremes of 1.5-2σ.
- **Baseline-cut dependence:**
  - All baselines and >20 m: a dip at SNR ≤ 1.
  - >33 m: SNR ~2.
  - >50 m: no dip.
  - They conclude the >33 m cut maximised the signal. Splitting the data into time halves or quadrants removes any candidate.
- Their footnote on the QA3-reprocessed data: no clear absorption feature remains.

---

## 3. Thompson 2021: JCMT statistical reliability (closest prior art to a null-distribution study)

**Thompson, M.A. "The statistical reliability of 267-GHz JCMT observations of Venus: no significant evidence for phosphine absorption." MNRAS Letters 501, L18-L22 (2021; online 2020-11-24).** DOI [10.1093/mnrasl/slaa187](https://doi.org/10.1093/mnrasl/slaa187); arXiv [2010.15188](https://arxiv.org/abs/2010.15188).

### What was done
- **Data:** S16BP007 raw time-series cubes (TA*), processed with modified versions of the Greaves scripts. **512 channels** were blanked at each band edge. The composite spectrum is the time-integrated spectrum at native 0.0347 km/s, divided by the mean continuum.
- **Low-order test (Section 2.1):**
  - **3rd- and 4th-order** polynomials were fitted to the collapsed spectrum over several window widths centred on the PH3 velocity, with **|Δv| = 5 km/s** excluded, and the result rebinned to **3.5 km/s**.
  - Only the 4th-order fit over the smallest window (|Δv| ≤ 30 km/s) recovers a single-channel feature, at **SNR 2.6** and l:c = -1.66 × 10^-4.
- **Bootstrap 1 (low order):**
  - A 30 km/s window is slid to centre on **every native channel**, about **4500 windows** in total. Each gets the same fit, and the **minimum within the central ±5 km/s** is recorded.
  - **65%** of realisations give a deeper minimum than the candidate.
  - Fully random channel resampling was rejected because it would destroy the ripple structure.
- **Bootstrap 2 (high order, full Greaves pipeline):**
  - The full 4th / 9th-smoothed / 8th-over-100-km/s pipeline is re-run with the 100 km/s window centred on different channels, again recording the minimum within ±5 km/s.
  - **25%** of realisations are deeper than the candidate; the Fig. 5 caption gives 2.38 × 10^-4.
  - The caption also says "4th-order polynomial fit shown in Figure 4", which looks like a caption slip. **[internal inconsistency noted]**
  - Conclusion: high-order fitting also creates false positives in the JCMT data.

### What was *not* done
These points matter for the gap analysis in Section 13.
- **JCMT only.** No ALMA.
- **No injection-recovery.** No synthetic PH3 line was injected, so false-negative rate, depth bias and power were never measured.
- **Only two fixed pipeline configurations** were run through the bootstrap: one low-order (4th order, 30 km/s window) and the full Greaves high-order pipeline. The orders × windows × masks grid of Fig. 2 was shown at the PH3 position only, as a handful of SNR values, and **not** as a significance distribution over the pipeline family.
- **Test statistic was single-parameter.** It used the minimum anywhere within ±5 km/s, with no velocity-coincidence, width or line-shape criterion. Greaves et al. (2021 Reply and arXiv 2012.05844) attack exactly this point.
- **Strongly overlapping windows.** Windows were stepped by one 0.0347 km/s channel, so the effective number of independent trials is much smaller than about 4500; Greaves estimate about 70 independent ±1.1 km/s regions. Windows near the band edges and the PH3 region itself are included.
- **No per-sub-scan variants** of the 3-step pipeline. No Fourier or sinusoid alternatives. No mask-width sweep inside the bootstrap. No pre-registration. No look-elsewhere correction to a fixed target frequency.
- **No quoted p-value at fixed velocity**; the 65% and 25% figures are fractions of windows deeper than the candidate.

---

## 4. Villanueva et al. 2021: "No evidence" (Matters Arising)

**Villanueva, G.L., Cordiner, M., Irwin, P.G.J., et al. "No evidence of phosphine in the atmosphere of Venus from independent analyses." Nature Astronomy 5, 631-635 (2021).** DOI [10.1038/s41550-021-01422-z](https://doi.org/10.1038/s41550-021-01422-z); arXiv [2010.14305](https://arxiv.org/abs/2010.14305). The first arXiv version was titled "No phosphine in the atmosphere of Venus".

- **Bandpass:** they found the original calibration did not enable `usescratch=True` in setjy for the Callisto model, and that the type of bandpass solution matters a great deal (channel-to-channel vs polynomial vs smoothed). JAO subsequently put the data into **QA3** reprocessing.
- **Three independent reductions of the JAO-revised data:**
  1. GSFC, CASA, JAO scripts throughout. Needed a **6th-order** polynomial with the ±5 km/s mask.
  2. Berkeley, CASA. Phase-only self-cal with a limb-darkened model, no amplitude self-cal. **2nd order** was enough.
  3. NRAO, AIPS. A second bandpass on a Callisto model, flux rescaled, **<33 m baselines excluded**. **2nd order** was enough.
- Methods 1 and 2 used all baselines. All three used the whole disc.
- **Polynomial-order sequence (Suppl. Fig. FS1/S2):** with a 12th-order amplitude bandpass and all baselines, orders 0→12 were fitted with a ±5 km/s mask. Order 6 already gives a good residual and order 11 is similar. **Only order 12 produces a G2020-like feature.**
- **Upper limit:** **< 1 ppbv (3σ)** with broadening 0.186 cm^-1/atm. With 0.12 the limit is **< 0.7 ppbv**; with 0.286 it is **< 1.5 ppbv**.
- **JCMT / SO2:** a mesospheric SO2 profile (Belyaev 2012 / Lincowski case D: ~30 ppbv at 80 km, ~100 ppb at 90 km, ~300 ppb at 95 km) reproduces the JCMT feature through the SO2 30(9,21)-31(8,24) line.
- **Line width:** with 0.186 cm^-1/atm, PH3 at 70 km would be 213 km/s wide. A ±5 or ±10 km/s window therefore keeps only a core formed **above ~80 km**.
- **Other lines in the same data:** SO2 13(3,11)-13(2,12) gives < 10 ppbv; HDO gives H2O ≈ 60 ppbv for D/H = 200.

## 5. Greaves et al. responses and the Addendum (2020-2021)

**(a) Greaves et al. "Re-analysis of Phosphine in Venus' Clouds," arXiv [2011.08176](https://arxiv.org/abs/2011.08176) (Nov 2020).** This was the first response to Villanueva, and the first QA3 results.
- **QA3 reprocessing** changed four things:
  - corrected flux scale;
  - Callisto model via `usescratch=True`;
  - bandpass as a polynomial, **3rd order in amplitude and 5th in phase**;
  - a "zigzag" artefact identified, introduced when bandpass channels are averaged (4 MHz), affecting l:c below about 1:1000.
- Experimental option: **Venus bandpass self-calibration with a 12th-order amplitude / 5th-order phase polynomial.**
- Whole-planet spectrum: baselines > 33 m, no post-processing, divided by 13.77 Jy/beam.
  - **4.8σ line-integrated over ±8 km/s**, centroid -0.6 ± 0.7 km/s, FWHM about 4.5 km/s.
  - **~1-4 ppb** planet-averaged.
  - The model was processed with a 12th-order fit and ±10 km/s interpolation, which costs about 25% of the depth.
- Small region (4" circle near the limb, smoothed-bandpass reduction):
  - **4th-order** polynomial subtracted.
  - **4.4σ** over ±7 km/s, centroid +0.5 ± 0.5 km/s, about 5 ppb.
  - The region was chosen *a posteriori* as being "relatively clean", i.e. selected after looking.
- New SO2 contamination limit from wideband: -1 × 10^-5.

**(b) Greaves et al. "On the Robustness of Phosphine Signatures in Venus' Clouds," arXiv [2012.05844](https://arxiv.org/abs/2012.05844) (Dec 2020, not peer reviewed as far as I can find).** This is the most direct counter to Thompson.
- **"Fake line" test on JCMT:**
  - 95 "draws" at the rest frequencies of 25 C-bearing molecules from the JPL catalogue. They kept 56 frequencies and "cloned" 39 more at 1 MHz steps.
  - Each draw ran the Greaves script over 100 km/s windows with a ±5 km/s mask, then a Lorentzian fit over ±10 km/s.
  - **20% of draws are deeper than PH3 in absorption, but only 2/95 (~2%) match in velocity**. Both coincide with the largest ripples. Their summary figure is a chance "under ~1%".
- **Usable band:** 256 noisy channels were dropped at each end, and ±(5-50) km/s fitting regions were allowed. That leaves 153 km/s, which they count as **about 70 independent ±1.1 km/s test regions**.
- **Polynomial-order rule:** P = 1 + N, with N the number of peaks plus troughs outside the masked fraction Z. For a ripple of period B, the interpolation gap must be ≤ B/2 (Nyquist). They argue Thompson's 3rd/4th orders under-fit (N ≈ 6) and Snellen/Villanueva's 12th order over-fits.
- **Fourier baseline:**
  - KAPPA `fourier` on the 140-row time × frequency stack, keeping 6 components above 10σ in the Hermitian (values 4.67-6.39, σ = 0.42).
  - Wave periods: 8, 9, 12 and 16 across 250 MHz. Per-observation mean periods 29.5, 20.5 and 15.8 MHz, varying by up to ~7%.
  - Number of components above 5σ per observation: 2-8.
  - With this baseline, a 20 ppb model sits at **4.8σ** against baseline uncertainty: line minimum -2.65 × 10^-4, baseline σ 0.55 × 10^-4 in that channel. Measured against the ripple standard deviation it is 3σ.

**(c) Greaves et al. "Reply to: No evidence of phosphine in the atmosphere of Venus from independent analyses." Nature Astronomy 5, 636-639 (2021).** DOI [10.1038/s41550-021-01424-x](https://doi.org/10.1038/s41550-021-01424-x). Preprint: "Recovery of Spectra of Phosphine in Venus' Clouds," arXiv [2104.09285](https://arxiv.org/abs/2104.09285).
- **ALMA, three calibration methods:**
  - Venus bandpass self-cal (12th-order amplitude / 5th-order phase), baselines > 33 m, no post-extraction polynomial: whole planet **5.4σ over ±8 km/s**, centroid -0.5 ± 0.6 km/s.
  - The text gives this as 3σ discrepant with SO2's +1.3 km/s.
  - Two simpler methods (QA3 plus a 3rd-order image-plane fit; QA3 plus a 6th-order image-plane fit) give **4.5-4.8σ** on the equatorial belt.
- **l:c_min = -1.8 × 10^-4** using the in-parallel filtered continuum. About 22% of the continuum survives the baseline cut. Abundance **~7 ppb**.
- Villanueva's all-baseline spectra are about 2.5× noisier channel-to-channel. Both spectra show ripple of about 0.275 mJy/beam peak-to-peak.
- Their Addendum quotes a **JCMT false-alarm probability < ~1% from a 2-parameter (depth + velocity) test**.
- A processing script was released for the whole-planet spectrum.
- Note: Crossref lists the Reply as 01424-x and the Addendum as 01423-y, opposite to the order one might guess.

**(d) Greaves et al. "Addendum: Phosphine gas in the cloud deck of Venus." Nature Astronomy 5, 726-728 (2021).** DOI [10.1038/s41550-021-01423-y](https://doi.org/10.1038/s41550-021-01423-y).
- **[UNVERIFIED: paywalled, full text not read.]**
- Going by the Reply and 2104.09285, it presents the QA3/self-cal ALMA spectra that supersede Table 1. It also gives the 2-parameter JCMT false-alarm test (< ~1%), which matches the 95-draw analysis in 2012.05844.

## 6. Greaves et al. 2022 MNRAS: SO2 contamination

**Greaves, J.S., Rimmer, P.B., Richards, A.M.S., et al. "Low levels of sulphur dioxide contamination of Venusian phosphine spectra." MNRAS 514, 2994-3001 (2022).** DOI [10.1093/mnras/stac1438](https://doi.org/10.1093/mnras/stac1438); arXiv [2108.08393](https://arxiv.org/abs/2108.08393). Version 1 was an ApJL submission with different numbers.

- **ALMA processing:**
  - QA3 basis, baselines **33-314 m**.
  - **6th-order image-plane fit** for the narrowband (PH3) cube and **3rd-order** for the wideband (SO2) cube. No trendline was fitted to the extracted spectra.
  - Extraction box: **97 × 37 pixels** at 0.16"/pixel, nearly aligned with the equator, covering 49% of the disc and no latitudes above 40°.
  - Wideband SO2 ripple was reduced by subtracting a "template" line-free section shifted by +145 km/s.
- **ALMA PH3:** **7.7σ over ±6 km/s**, centroid -0.2 ± 0.5 km/s.
  - SO2 13(3,11)-13(2,12) not detected, giving **≲3 ppb SO2 at ≥80 km**. The model was processed with a quadratic fit outside ±10 km/s.
  - Resulting SO2 contamination: **<2%** over ±10 km/s.
  - Line depth varies by about ±10% across latitude-band boxes.
- **JCMT SO2:** archival HARP data from programme **M17AP081** (PI H. Sagawa): SO2 19(1,19)-18(0,18) at 346.6 GHz, 0.98 MHz resolution, observed 26, 17 and 6 days before the PH3 run.
  - l:c of SO2 was -0.0043, -0.0029 and -0.0044.
  - Fits after a 4th-order trendline: 20 ppb at ≥75 km or 25 ppb at ≥80 km, with reduced χ² of 1.8 and 1.65.
- **Contaminant line in the JCMT data:** the model SO2 30(9,21)-31(8,24) line, after a quadratic fit over ±8 km/s, contributes **9-11%** of the JCMT absorption. JCMT PH3 is quoted at **6.7σ over ±8 km/s**, or about 6.0σ after removing the contamination.
- **Converged depths:** at uniform 3.5 km/s bins, JCMT l:c_min = **-2.1 × 10^-4** and ALMA **-1.7 × 10^-4**, which they summarise as -1.9(±0.2) × 10^-4.
- **Model caveat:** their simplified code gives SO2 lines 15-25% shallower than detailed codes, and a 1:31 J=31:J=13 line ratio where detailed codes give 1:40 ± 2. Broadening was taken as 0.18 cm^-1/atm.

## 7. Akins et al. 2021: ALMA complications

**Akins, A.B., Lincowski, A.P., Meadows, V.S., Steffes, P.G. "Complications in the ALMA Detection of Phosphine at Venus." ApJL 907, L27 (2021).** DOI [10.3847/2041-8213/abd56a](https://doi.org/10.3847/2041-8213/abd56a); arXiv [2101.09831](https://arxiv.org/abs/2101.09831).

- **Reductions:** both the original and the QA3 (3rd-order amplitude / 5th-order phase) calibrations, each in two variants:
  - LB: baselines > 33 m;
  - AB: all baselines.
- Self-cal used a fitted limb-darkened disc instead of the Butler-JPL-Horizons model. Multiscale CLEAN; the data stay at 1920 channels.
- Spectra were binned to 1.1 km/s, then given **a 12th-order polynomial over ±40 km/s with a ±5 km/s mask**, following G2020.
- **Results:**
  - Original calibration plus the 12th-order fit gives a distinct 266.94 GHz feature.
  - **The QA3 calibration gives no feature.** The wideband data show no feature under either calibration.
  - They caution that a 12th-order *bandpass* (as in Greaves's later self-cal) could create the same problem as the post-hoc 12th-order fit.
- **Spatial filtering:**
  - The C-2 maximum recoverable scale is about 9.8"; with the < 33 m (~30 kλ) cut it is about 7.1".
  - Simulated SO2 distributions are diluted by **>90%, about 95% for large-scale/hemispheric patterns** with LB, and some even appear in emission.
  - So SO2 at hundreds of ppb could go undetected in the ALMA wideband data.

## 8. Lincowski et al. 2021: mesospheric SO2

**Lincowski, A.P., Meadows, V.S., Crisp, D., et al. "Claimed Detection of PH3 in the Clouds of Venus Is Consistent with Mesospheric SO2." ApJL 908, L44 (2021).** DOI [10.3847/2041-8213/abde47](https://doi.org/10.3847/2041-8213/abde47); arXiv [2101.09837](https://arxiv.org/abs/2101.09837).

- Radiative transfer with SMART/LBLABC and HITRAN2016, SO2 broadened by CO2 (γ about 0.17-0.19 cm^-1/atm).
- The 266.94 GHz core forms **above 80 km**, not in the clouds.
- **Case D:** an SO2 profile running from 30 ppb at 78 km to 400 ± 150 ppb at 100 km fits the JCMT feature's depth and width **without PH3**. It is consistent with the 275 ppb at 64 km that Encrenaz 2019 measured with TEXES in July 2017.
- With ALMA dilution, the 267.54 GHz reference line falls below Greaves's limit.
- **Methods note for a reanalysis:** they built l:c by masking and linear interpolation of the noiseless model; the data's polynomial processing was not applied to the models.

## 9. Infrared and in-situ constraints

**Encrenaz, T., Greathouse, T.K., Marcq, E., et al. "A stringent upper limit of the PH3 abundance at the cloud top of Venus." A&A 643, L5 (2020).** DOI [10.1051/0004-6361/202039559](https://doi.org/10.1051/0004-6361/202039559); arXiv [2010.07817](https://arxiv.org/abs/2010.07817).
- IRTF/TEXES, observed **2015-03-28** at 01:21 UT, covering 951-956 cm^-1. Venus was 14" across.
- Key PH3 line: **955.23 cm^-1**; analysis restricted to 954-956 cm^-1.
- Disc-integrated **3σ < 5 ppbv**, assuming a constant profile. Sensitive near the cloud top and lower mesosphere, about 60+ km.
- PH3 broadening was taken from an NH3 analogue: 0.112 cm^-1/atm.

**Trompet, L., Robert, S., Mahieux, A., et al. "Phosphine in Venus' atmosphere: Detection attempts and upper limits above the cloud top assessed from the SOIR/VEx spectra." A&A 645, L4 (2021).** DOI [10.1051/0004-6361/202039932](https://doi.org/10.1051/0004-6361/202039932).
- No detection. Their abstract says the limits are nearly two orders of magnitude below 20 ppb.
- Cordiner 2022 cites them as "<20 ppb" in places, and Villanueva cites "<0.2 ppbv". **[Exact altitude-resolved values not extracted; full text not read.]**

**Mogul, R., Limaye, S.S., Way, M.J., Cordova, J.A. "Venus' Mass Spectra Show Signs of Disequilibria in the Middle Clouds." GRL 48, e2020GL091327 (2021).** DOI [10.1029/2020GL091327](https://doi.org/10.1029/2020GL091327); arXiv [2009.12758](https://arxiv.org/abs/2009.12758).
- Pioneer Venus Large Probe neutral mass spectrometer, 51.3 km. Assigns PH3 at 33.997 amu/q and PH2+, but these blend with H2S+ (33.988) and HS+.
- The "~100 ppb" figure is Greaves's scaling in 2011.08176, not Mogul's.

## 10. SOFIA (J=2-1 at 534 GHz, J=4-3 at 1067 GHz)

The brief said 1-1.5 THz. In fact the bands were 0.534 and 1.067 THz.

**Cordiner, M.A., Villanueva, G.L., Wiesemeyer, H., et al. "Phosphine in the Venusian Atmosphere: A Strict Upper Limit From SOFIA GREAT Observations." GRL 49, e2022GL101055 (2022).** DOI [10.1029/2022GL101055](https://doi.org/10.1029/2022GL101055); arXiv [2210.13519](https://arxiv.org/abs/2210.13519).
- **Observations:** 4GREAT on 2021-11-10, 12 and 13 (DDT #75_0059), **36 min** on Venus. Venus was 28" across. The beam was 54" (4G1) and 25" (4G2), pointed 8" off centre.
- **Spectrometer:** FFTS covering 4-8 GHz IF in 16,384 channels at **244 kHz**, rebinned ×4 to 976 kHz.
- **Lines:**
  - 533.7946 and 533.8153 GHz (J=2-1, in 4G1 LSB);
  - 1066.8359, 1066.8769, 1067.0003 and 1067.2063 GHz (J=4-3, in 4G2 USB).
- **Fringes:** about 0.7% of the continuum. Removed with an **iterative Lomb-Scargle** fit of 7 sinusoids per channel, with ±5 km/s masks, analysed within ±100 km/s.
- **RMS:** 24 mK (4G1) and 59 mK (4G2).
- **Limits (Δχ² vs constant-abundance PSG model):**
  - J=4-3: **< 0.8 ppb at 75-110 km**, at 99% confidence (Δχ² = 6.63).
  - J=2-1: a minimum at 2.3 ppb with Δχ² = -2.3, i.e. **~1.5σ**, and a 99% limit of 6.97 ppb.

**Greaves, J.S., Petkowski, J.J., Richards, A.M.S., Sousa-Silva, C., Seager, S., Clements, D.L. "Comment on 'Phosphine in the Venusian Atmosphere: A Strict Upper Limit From SOFIA GREAT Observations' by Cordiner et al." GRL 50, e2023GL103539 (2023).** DOI [10.1029/2023GL103539](https://doi.org/10.1029/2023GL103539); arXiv [2211.09852](https://arxiv.org/abs/2211.09852), "Recovering Phosphine in Venus' Atmosphere from SOFIA Observations".
- Bypassed the hot/cold load calibration, forming l/c = (On_line - Off*_line) / [0.5(On - Off)], with Off* scaled by about 1.05.
- One-stage Fourier cleaning with 3σ cuts and quadratic interpolation across the line regions.
- Stacked the 24 J=4-3 samples (6 observations × 4 components) to get **5.7σ, ~3 ppb**.
- The method failed for J=2-1.
- Proposed a morning/evening photolysis explanation for the spread of results.

**Cordiner, M.A., et al. Reply.** GRL 50 (2023), DOI [10.1029/2023GL106136](https://doi.org/10.1029/2023GL106136).
- They re-ran the load-free method and found it leaves bandpass residuals from the arbitrary off-scaling. The result also depends on an ill-constrained continuum interpolation at the line positions.
- The claimed lines are artefacts. **[Read from search summary and DOAJ record only; full text not read.]**

## 11. JCMT-Venus (2022-2026) and Greaves 2024 methods paper

**Clements, D.L. "Venus Phosphine: Updates and lessons learned." Proc. IAU Symp. 387 (2024).** arXiv [2409.13438](https://arxiv.org/abs/2409.13438). Related talk: RAS NAM, Hull, 2024-07-17 (press coverage only).
- **Programme:** JCMT-Venus, **200 h** awarded, with campaigns in Feb 2022, Jul 2023 and Sep 2023; about 100 h had been used at the time of writing.
- **Instrument:** 'Ū'ū receiver on Nāmakanui. RxA3 was retired in 2020.
- **PH3 results so far:**
  - Fourier ripple removal on "the first few days" of campaign 1 recovers both the PH3 and HDO line cores.
  - An experimental "post-hoc frequency switching" step keeps the broad wings and gives **~0.3 ppm PH3 at ~55 km (preliminary)**.
  - **No significance, no false-alarm rate and no line depth are given.** Not peer reviewed.

**Tang, W., Clements, D.L., Greaves, J., et al. "JCMT-Venus: Daily Monitoring of HDO and SO2 Absorption in Venus' Mesosphere." MNRAS (accepted 2026-11-12).** arXiv [2611.18271](https://arxiv.org/abs/2611.18271).
- **Data:** 'Ū'ū (2SB, dual polarisation) with ACSIS hybrid mode: 2 × 1000 MHz spws per IF, **2048 channels each, 0.488 MHz/channel**. USB tuning at 266.7445 GHz (campaign 1) and 266.8445 GHz (later campaigns).
- **Campaigns:**
  - 1-20 Feb 2022, 191 observations (morning);
  - 6-27 Jul 2023, 122 observations (evening);
  - 27 Aug-24 Sep 2023, 114 observations (morning).
  - Each observation is 4 × 30 s; beam FWHP 18.4"; Venus > 36" across.
- **Pipeline:**
  - Remove a mean-filtered large-scale ripple (~300 MHz period).
  - Average each day's scans, then linearly interpolate across ±2 channels at the line.
  - Fourier-transform a 401-channel section, keep the dominant components and subtract the inverse transform.
  - Forward-model the abundance through the same processing.
- **Injection tests:** model lines injected **±50-100 channels from the line** (102 per day), with the 16th/84th percentiles taken as the error bars.
- **This paper reports HDO and SO2 only, not PH3.** It cites a JCMT-Venus overview paper, **Clements et al. 2026, PASP**, which I could not find online.
- **EPSC2026-1119** (Tang, Clements, Greaves, Richards, Peel) says it will present a "re-detection of PH3" and its robustness, with no numbers in the abstract. Four campaigns are complete and a fifth was approved for Jul 2026. [Abstract](https://meetingorganizer.copernicus.org/EPSC2026/EPSC2026-1119.html).

**Greaves, J.S. "Limits to dynamic range in GHz-THz single-dish planetary spectra." RAS Techniques & Instruments 3, 759-770 (2024).** DOI [10.1093/rasti/rzae046](https://doi.org/10.1093/rasti/rzae046); arXiv [2411.04078](https://arxiv.org/abs/2411.04078).
- **Data for the fake-line test:** JCMT **May 2023**, 1.8 GHz band, 13 short test observations, about 30 min on Venus. HDO at 266.161 GHz was used as the "training" line.
- **Fit settings:** **12th-order polynomial over 100 km/s with a 10 km/s bridge**.
  - Orders 6-11 left larger residuals, up to about 25% noisier.
  - Higher orders reduced noise by less than 10%.
- **Fake-line scan:** the window was stepped by 2 channels (1.1 km/s) across about 1940 km/s, about **1750 tests**.
  - About 12 candidates came out within 1 km/s of the window centre, an **initial false-alarm rate of ~0.7%**.
  - 3 survived as distinct; all failed shape and order-stability checks and lay near the band ends.
- The abstract claims "zero fake lines in >1000 comparisons" for an H2SO4 limit.
- **This is the first published sliding-window false-alarm test paired with an explicit order-stability criterion, but it is on 2023 data and the HDO line, not PH3 in the 2017 or 2019 data.**

## 12. Other reviews and secondary sources (context only)

- Clements, D.L. "Venus, Phosphine and the Possibility of Life." Contemporary Physics 63, 180 (2022/23), DOI [10.1080/00107514.2023.2184932](https://doi.org/10.1080/00107514.2023.2184932); arXiv [2301.05160](https://arxiv.org/abs/2301.05160).
- Bains et al. "Phosphine on Venus Cannot be Explained by Conventional Processes," Astrobiology (2021); arXiv [2009.06499](https://arxiv.org/abs/2009.06499). Chemistry only.
- Bibas & Vidal 2025, arXiv [2512.04122](https://arxiv.org/abs/2512.04122), and Vidal et al. 2026, arXiv [2607.17217](https://arxiv.org/abs/2607.17217). Sociology of the claim; they describe community opinion as having drifted toward scepticism.
- "Beaudet" (named in the brief): **no Venus PH3 paper by an author of that name was found.** **[not located]**
- No 2024-2026 peer-reviewed paper re-processing the **2017 JCMT or 2019 ALMA PH3 data** was found. ALMA follow-up observations had not been approved as of the 2023 review; I found no later evidence either way. **[not verified]**

---

## Summary table of reported PH3 1-0 numbers (same two datasets unless noted)

| Paper | Data / calibration | Baseline treatment | Depth l:c (×10^-4) | Significance | Abundance |
|---|---|---|---|---|---|
| Greaves 2020 | JCMT 2017 | 4th + 9th(smoothed) + 8th over 100 km/s, mask ±5 | -2.5 ± 0.8 | 4.3 (3.0-6.7) | ~20 ppb |
| Greaves 2020 | ALMA QA2, >33 m | 12th over ±40, mask ±5 | -0.87 ± 0.11 | 13.3 ("15σ") | ~7 ppb unfiltered |
| Snellen 2020 | ALMA QA2, >33 m | 3rd order | std 0.35 | ~2 (≤1 for other cuts) | — |
| Thompson 2021 | JCMT 2017 | 3rd/4th, ≤30 km/s, mask ±5 | -1.66 | 2.6; 65% of windows deeper | — |
| Thompson 2021 | JCMT 2017 | full G2020 pipeline | 2.38 (caption) | 25% of windows deeper | — |
| Villanueva 2021 | ALMA JAO-revised, 3 groups | 6th (all baselines) / 2nd | none | — | <1 ppbv (3σ) |
| Greaves 2011.08176 | ALMA QA3 + 12th-amp self-cal | none post-extraction | — | 4.8 (±8 km/s) | ~1-4 ppb |
| Akins 2021 | ALMA QA3, >33 m | 12th over ±40, mask ±5 | none | — | — |
| Greaves 2021 Reply | ALMA self-cal, >33 m | none post-extraction | -1.8 | 5.4 (±8 km/s) | ~7 ppb |
| Greaves 2022 MNRAS | ALMA QA3, 6th-order image-plane, half-disc box | none | -1.7 (3.5 km/s bins) | 7.7 (±6 km/s) | — |
| Greaves 2022 MNRAS | JCMT 2017 | G2020 | -2.1 | 6.7 (±8 km/s) | — |
| Greaves 2012.05844 | JCMT 2017 | Fourier (6 components) | -2.65 (model) | 4.8σ vs baseline σ | 20 ppb model |

Note how the JCMT significance grows from 4.3 to 6.7 across Greaves papers on the same data. The difference is the integration range and noise definition, not new data. Snellen and Thompson show the significance depends strongly on noise definition and baseline order.

---

## 13. What is not yet done (gap for a new reanalysis)

**Question:** has anyone published a significance *distribution* over a pre-registered pipeline family (polynomial orders × fit windows × bandpass/calibration handling), with injection-recovery and line-free-window false-detection rates, on **both** the JCMT 2017 and ALMA 2019 data?

**Answer: no.** The pieces exist only in fragments, each on one dataset, with one or two pipelines, and none pre-registered.

1. **Thompson 2021 (JCMT only)** is the closest.
   - Did: two fixed pipelines (4th order over a 30 km/s window with a ±5 mask; the full G2020 4th/9th/8th pipeline over 100 km/s), each slid across every native channel, about 4500 strongly overlapping windows.
   - Statistic: the minimum within ±5 km/s. Result: 65% and 25% of windows deeper than the candidate.
   - Did not: inject lines (no recovery or power); scan orders, windows or masks *inside* the null distribution (Fig. 2 shows only a few SNRs at the PH3 position); use a velocity/width criterion; correct for window overlap; touch ALMA; pre-register.
2. **Greaves 2012.05844 (JCMT only):** one pipeline (G2020, 8th order), 95 catalogue-frequency draws, a two-parameter criterion (depth + velocity within errors) giving ≈2% (2/95), "under ~1%" after inspection. Sample size is small, the draws were curated, there is no injection test, and it is not peer reviewed.
3. **Greaves 2020 ALMA (QA2):** offset test on only **2** windows (±400 channels). A JCMT sine-wave injection (1000 seeds) measured depth loss (~60%) but no detection rate.
4. **Snellen 2020 ALMA (QA2):** 5 hand-picked spurious >10σ features and 4 baseline cuts. No systematic FAR, no injection, nothing on QA3.
5. **Villanueva 2021 ALMA (JAO-revised):** 3 calibration paths and an order sweep 0-12 at the PH3 position only. They show a 12th-order feature appears where order 6 or 11 gives none, but there is no null distribution elsewhere in the band and no injection.
6. **Akins 2021 ALMA:** QA2 vs QA3 × LB/AB baseline sets, with a fixed 12th-order post-fit, plus spatial-dilution simulations for SO2. No FAR or injection for PH3.
7. **Greaves 2024 RASTI:** the first sliding-window FAR (~0.7% initial) combined with an order-stability criterion, but on **2023 JCMT 'Ū'ū data and HDO**, not on PH3 in the 2017 or 2019 data.
8. **Tang et al. 2026:** injection-recovery at ±50-100 channels (102 per day), but for **HDO and SO2 in 2022-2023 data**, using a 4-channel interpolation. No PH3 and no FAR.

**Open space for a new reanalysis:**
- A frozen family run on both JCMT S16BP007 (140 spectra) and ALMA 2018.A.00023.S. For ALMA, include QA2 vs QA3 vs Venus-self-cal bandpass, and baseline cuts of all / >20 / >33 / >50 m.
- The family grid:
  - polynomial orders, roughly 1-14;
  - fit half-windows, roughly 20-100 km/s;
  - masks of ±2/5/8/10 km/s;
  - per-sub-scan vs collapsed processing;
  - Fourier or sinusoid alternatives (G2012.05844 / G2024 / Lomb-Scargle as in Cordiner 2022);
  - image-plane vs spectral-domain fits for ALMA.
- For every configuration, report:
  - significance at the fixed predicted velocity;
  - the null distribution from line-free windows, using non-overlapping or decorrelated windows and a fixed-velocity criterion (both one- and two-parameter, to answer the Thompson vs Greaves dispute);
  - injection-recovery of a radiative-transfer-shaped line at several depths (e.g. 0.5-3 × 10^-4), giving power and depth bias;
  - an SO2 template at +1.335 km/s fitted jointly, so the PH3/SO2 split is a parameter rather than an argument.
- Then publish the **distribution** of the PH3 statistic across the family instead of one chosen pipeline.

**Caveats a reanalysis must address from this literature:**
- The JCMT ripple changes within and between mornings, with 8/9/12/16 periods in 250 MHz.
- ALMA's spatial filtering means l:c depends on which continuum is used (filtered vs model). Greaves 2021 says about 22% of the continuum survives the >33 m cut.
- Any a posteriori region choice (e.g. the 4" circle, the 97 × 37 box) is a forking path.
- The ALMA archive now serves QA3-calibrated products, so the QA2 state used in 2020 must be rebuilt from the raw data and the original scripts (Greaves 2020 Supplementary Software 2-4).
