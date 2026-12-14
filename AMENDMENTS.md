# Amendments to FREEZE.md (dated, with reasons)

## A1 — 2026-12-13, before any PH3-window data were read
Configurations whose line core (|v| < 1.5 FWHM) covers more than 60% of the fit window are
infeasible and excluded (reported as such): with FWHM 8 km/s and W = 11.7 km/s (ALMA narrow,
W fraction 0.2) the continuum fit had no channels and every null returned NaN. Found when the
ALMA-narrow controls run crashed. Rule: keep a configuration only if 1.5 FWHM <= 0.6 W.
Affects W x FWHM = 19.8 x 8 (JCMT), 11.7 x 8 (ALMA narrow), 13.3 x 8 (ALMA wide31).
Scope note (2026-12-14, after referee round 1): the list above was written from the ALMA-narrow case
and is incomplete. The same rule (together with "no null window fits") also removes other wide31
configurations: 432 of 648 wide31 configurations are infeasible (W_max there is 23.9 km/s, not the
value used for the 13.3 above). JCMT 144, ALMA narrow 72, wide29 72. The rule itself is unchanged.

## A2 — 2026-12-13, text correction only, before any PH3-window data were read
FREEZE section 4 quoted "ALMA narrow about 52 km/s, W = 10/18/26". The frozen rule (PH3's segment,
nearer edge minus 5% of the segment span) gives W_max = 58.6 km/s, W = 11.7/20.5/29.3; the code always
used the rule. JCMT W_max = 99.2 km/s as stated. Found by the independent re-implementation (xcheck/).

## A3 — 2026-12-13, before any PH3-window data were read
Grief of the ALMA-narrow controls: injecting the exact template shape is recovered with bias 1.000 in
every configuration, because the joint fit is linear in the template. That test cannot see the
depth loss a real pressure-broadened line suffers when the polynomial absorbs its wings (Greaves
report ~60-75% retained). Added: every injection is also done with a Lorentzian of FWHM 4 km/s
(peak depth d, wings across the whole window), reported as lor_compl/lor_bias. The pass rule stays
on the matched-shape completeness (as frozen); the 95% upper limit (FREEZE 6) now uses the
Lorentzian completeness, which is the conservative choice. Controls re-run for all datasets.

## A4 — 2026-12-13, before the wide-window PH3 data were read
Bug found in the ALMA-wide29 controls: 4402 null windows returned depth exactly 0 with zero formal
error. The product cubes contain blanked channels set to exactly 0 (spw29: 384 channels at
267085.6-267459.7 MHz and 8 at the top edge; spw31: 41 channels at 267057.4-267096.4 MHz; none in
spw25/spw27 and none inside the PH3 window). prep_alma.py turned them into "perfect continuum".
Fix: channels with no finite non-zero pixel are NaN; run_family removes non-finite channels, so they
become segment gaps. ALMA-narrow is unaffected (no blanked channels; its controls and result stand).
wide29/wide31 controls re-run. Permanent test added.

## A5 — 2026-12-14, before the wide31 PH3 window was read
Bug: in ALMA-wide31 (W_max 23.9 km/s by the frozen 5%-of-segment guard) the W = 8.4 km/s windows lie
entirely inside the |v| < 10 km/s mask of the ripple period search, which crashed. Fix: with fewer
than 10 unmasked channels the ripple term is omitted, which is what the frozen rule already did for
windows shorter than the 20 km/s minimum period. Regression test test_ripple_narrow_window.
Correction (2026-12-14, found by the fresh-clone rerun): the statement first written here, that no
completed run was affected, was wrong. ALMA-narrow W = 11.7 km/s leaves fewer than 10 channels outside
|v| < 10, so its 72 ripple-on configurations changed (before A5 they fitted a ripple period from ~6
channels). The rerun with the final code gives the same verdict (median z 0.67, 1.2% >= 3, max 3.54,
409 passing configurations). All four datasets were then regenerated with the final code; the released
numbers come from that run.
