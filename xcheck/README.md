# xcheck: independent second implementation of the FREEZE controls

This was written from FREEZE.md, AMENDMENTS.md, RUNS.md and catalog/lines_265_268_jpl.txt only. Nothing in
scripts/, tests/ or results/ was opened.

Run: `OMP_NUM_THREADS=1 .venv/bin/python -I xcheck/xcheck_controls.py` (one process, about 40 MB RSS, about 3 s).
Outputs: `out/jcmt_controls.csv`, `out/alma_narrow_controls.csv`, and `out/*_log.txt` (segments, W_max,
masked lines used).

Subset run: p in {2, 5, 10}, W fraction in {0.2, 0.5}, mode in {joint, masked}, FWHM 4 km/s, ripple off,
SO2 off, coadd-then-baseline. Controls only: null windows and injections at k = 3 and k = 5. The extra
`N_eff` column is FREEZE's effective independent count, sum over segments of (segment length / 2W).

## Blinding
Raw channels at 266935-266954 MHz, and any channel with |v| < 10 km/s, are set to NaN at load time, before
binning. Any x8 bin that touches one becomes NaN and is dropped. Nothing is fitted at the PH3 position.
This removes slightly more than FREEZE's |v| < 10 km/s rule (it runs to about -10.7/+10.6 km/s), so the
80% channel rule can drop a window here that the main pipeline keeps, but only for windows that reach
within about 10.7 km/s of PH3.

## Ambiguities in FREEZE.md and how I resolved them
1. **W_max for ALMA narrow.** Section 4 says "about 52 km/s, W = 10/18/26". A1 says W = 11.7 at fraction
   0.2, which implies W_max = 58.5. My W_max is the smaller distance from PH3 to its segment edge, minus 5%
   of the segment span, capped at 300. That gives 58.62 km/s (ALMA) and 99.41 km/s (JCMT, which matches
   "about 99" and A1's 19.8). So I follow A1, and the "52 / 10/18/26" text in section 4 looks stale.
   "Minus a 5% guard" could also mean 0.95 x distance (that would give 61.9 and 106.4), but that matches
   neither number, so I did not use it.
2. **The "iterated twice" fit.** Joint mode: an initial linear LSQ of y on [Legendre_0..p, G] gives P. Then
   twice: n = y/P - 1, LSQ of n on [Legendre, G], a = the G coefficient, P <- P(1 + Legendre part). Masked
   mode: twice, fit P to y/(1 + aG) using only channels with |v - v0| >= 1.5 FWHM (a = 0 on the first
   pass), then a = LSQ of n = y/P - 1 on G alone, over all window channels.
3. **Legendre variable.** x = (v - v0)/W, the nominal window, not the span of the channels actually kept.
   Order p means degrees 0..p.
4. **Abundance scaling.** I applied isotopic factors only to the three species FREEZE lists (65001 x0.0075,
   66002 x0.042, 66004 x0.004). Everything else is factor 1, including SO2 v2=1 (64005) and **HDO (19002)**.
   Consequences: HDO 266161.07 MHz (+879.85 km/s, in the ALMA HDO segment) is masked. It could be argued
   that HDO, being an isotopologue entry, should get a D/H factor, which would drop it below the threshold
   and add ALMA nulls. The SO2 v2=1 line at 267006.77 MHz (log I = -4.79, v = -69.9 km/s) is also masked.
   FREEZE section 2 does not name it, but it follows from the threshold. It removes JCMT and ALMA null
   positions near -70 km/s.
5. **Null-position grid.** FREEZE says "every 2 km/s" without an anchor. I used v0 = 2k km/s in PH3 velocity
   (also in the ALMA HDO segment), keeping v0 only when [v0 - W, v0 + W] lies within the segment's channel
   centres. Exclusion is strict: |v0 - line| > max(3 FWHM, 10).
6. **The 80% rule.** It is counted against the channels the window would have in that segment with no
   blinding. NaN or blinded bins count as removed.
7. **JCMT binning.** Binning x8 starts at channel 0 of each segment. The 6 trailing channels (7374 = 921 x 8
   + 6) are dropped. The bin frequency is the mean of its channels. Coadd weights are `wt`. Binning commutes
   with coadding.
8. **Injection.** Multiplicative: y -> y (1 + d G(v; v0, FWHM)), with the same FWHM as the template and
   d = -k sigma_null. One injection per null window, at its centre, into the coadded spectrum. Recovered
   means -a_rec / sigma_null > 3. Bias = median(a_rec / d).
9. **sigma_null.** 1.4826 x median|a - median(a)| (the MAD about the median, not about 0).
10. **Segments.** A segment is split wherever the frequency step is more than 1.5x the median step. ALMA
    narrow has two (PH3 spw and HDO spw), and nulls come from both, as FREEZE says. W_max uses only PH3's
    segment.
11. **Masked lines just outside a band.** These still exclude null positions within the exclusion
    distance (all catalog lines are used, in or out of band).
