# Response to referee round 1 (verdict PASS, 9 MAJOR, 8 MINOR)

The referee report is REFEREE_R1.md. Numbers below come from scripts/diag_referee_r1.py
(results/<dataset>/diag_referee_r1.json) and the shipped summaries.

| Item | Action |
|---|---|
| M1 freeze not verifiable | The working repository is private, so every commit to the lane folder ships as a patch (provenance/commits/) with its original hash and time; FREEZE_PROVENANCE.md lists them. REPORT says the order is the authors' git record, not an external timestamp. |
| M2 A5 after unblinding | Disclosed in REPORT (Method) and FREEZE_PROVENANCE, with pre-A5 numbers (411 passing, median 0.64, 1.2%, max 3.54) next to the post-A5 ones (409, 0.67, 1.2%, 3.54). |
| M3 HDO in null windows | HDO-free result added: 278 configurations, median 0.69, 0.7% at z >= 3, max 3.54. The "band position" explanation is withdrawn as the only cause. |
| M4 overlapping nulls | N_eff reported (JCMT 2, ALMA PH3 window 4, spw29 22, spw31 80); N_eff >= 6 subset for the ALMA PH3 window: 124 configurations, 0%. z described as a calibrated ratio with tens-of-percent uncertainty. Gate near-circularity stated. Gate failures pooled: 2.3% (max 4.47). Uncalibrated JCMT: max 3.92, 1.4%. |
| M5 ALMA power | Qualified in REPORT and README: power holds in our l:c scale only; the >33 m normalisation could make the published depth ~-4e-5 here; uv-plane transfer not tested; Snellen et al. all-baseline null cited. |
| M6 "every configuration" | Replaced by per-configuration fractions (76% / 84% / 4.4% at -1.8e-4; 48% / 59% / 14% at -0.87e-4). |
| M7 JCMT SO2 | Now an upper limit: blend < 4.8e-5 to 1.2e-4 (19-49% of the published depth), or no constraint if the image sideband is suppressed. "Negligible" removed. |
| M8 JCMT scope | "With this family and this reduction"; no Fourier ripple model, no JCMT positive control, no ORAC-DR noise comparison, all stated. |
| M9 wide31 | Called uninformative: 432 infeasible, 84 distinct passing, windows +-8 to +-12 km/s; z = 21.8 gate failure explained. A1 scope note added in AMENDMENTS.md. |
| m1 duplicates | Disclosed (61 duplicated passing pairs at W 11.7). |
| m2 upper limits | 12 of 12 meaning, NaN exclusion (22 configurations) and the JCMT limit 1.95e-3 now in REPORT. |
| m3 formal FDR | 6.1% (was 7.1%, stale); means 10-16% stated; spw31 range given separately; pooled formal tail >5 sigma: 4-8% (p >= 2, our recomputation). |
| m4 xcheck | 17 of 24 within 12%; range 0.69-1.49x. |
| m5 rule strictness | HDO at 84% would be "processing-dependent" under the frozen rule; stated. |
| m6 SO2 on/off, ppb | SO2 on/off medians now in REPORT; ppb not done, stated. |
| m7 OCS near SO2 reference | Stated; reference depth called marginal. |
| m8 smaller items | README "one skips"; ALMA naming made consistent; FREEZE section 4 left as frozen, corrected by A2. |
| "What is new" | Scoped in the Question section: polynomial-plus-one-sinusoid family on raw JCMT and ALMA product cubes, not Fourier baselines or the >33 m cut. |
