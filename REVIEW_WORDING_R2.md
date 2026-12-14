# Blind referee review, round 2: wording revision (changes.diff)

Scope: only the sentences changed in changes.diff (LAUNCH_FACTS.md, README.md, REPORT.md). I checked them against
PRIOR_ART.md and the rest of REPORT.md / README.md, and I checked each REVIEW_R1.md item against the revised files.

## Checks

### 1. Novelty statements vs PRIOR_ART.md
- **"Pre-fixed, calibrated family on both datasets".** README.md:19-21 and REPORT.md:16-19 make this claim. It
  matches PRIOR_ART section 13 ("Answer: no"; fragments exist only on one dataset each, with one or two pipelines,
  and none pre-registered). Both places now hedge it as "what we did not find ... not exhaustive". REPORT.md:20-22
  states what the family does not cover. Not an overclaim.
- **Prior work acknowledged.**
  - ALMA null: Villanueva, Akins, the Snellen footnote, and the sibling release. This matches PRIOR_ART sections
    2, 4 and 7.
  - Inflated single-pipeline significance: Snellen 2020 (>10 sigma spurious features) and Thompson 2021 (25% / 65%
    of windows deeper than the candidate). This matches PRIOR_ART sections 2 and 3.
- **JCMT image-sideband SO2.** PRIOR_ART never mentions the image sideband. "We did not find" is therefore
  literally true, but it is weak evidence: the review was not looking for this. The claim is hedged, so I accept
  it (see the nit at item 3).

### 2. JCMT numbers
- **Arithmetic.**
  - 2.9e-4 / 0.8e-4 = 3.63.
  - 2.9e-4 / 0.46e-4 = 6.30.
  - So "3.6 to 6.3" (REPORT.md:57) is correct.
  - The summaries use only the like-for-like 3.6 (README.md:16, REPORT.md:176, LAUNCH_FACTS.md).
  - The per-bin 0.46e-4 figure is labelled "not a like-for-like quantity", which is right. sigma_null is a spread
    in fitted template depth, not a per-bin noise.
  - 0.8e-4 is the depth error in PRIOR_ART section 1 Table 1. 0.46e-4 per 3.5 km/s bin is also from that table.
    Both are attributed correctly to the Greaves 2020 polynomial pipeline. The Fourier baseline (2012.05844, sigma
    0.55e-4) is now attributed separately (REPORT.md:59-61).
- **"A limit of our method" is fair as now worded.**
  - It is true by construction: this family, at this sigma_null, cannot test -2.5e-4.
  - Every instance pairs it with "not shown to be / we have not shown whether it is also a limit of the data".
  - That hedge is needed. Thompson's bootstrap of the full Greaves pipeline finds 25% of windows deeper than the
    candidate (PRIOR_ART:153), which suggests an empirical spread near the published depth. REPORT.md:167-169
    also says "The JCMT noise is real". The added clause "may reach lower noise or may understate it"
    (REPORT.md:61) states both possibilities fairly.

### 3. Contradictions with the rest of REPORT.md / README.md
I found none.
- The JCMT wording now agrees in all places: REPORT.md:29 (table verdict), 55-56, 175-177, and 199-200
  ("published depth is about 1 sigma_null"); README.md:14-17; and LAUNCH_FACTS ("Words to avoid").
- The ALMA prior-art sentences agree with the Antigravity comparison (REPORT.md:182-204).
- The SO2 novelty agrees with REPORT.md:89-96 and 204.

## Status of REVIEW_R1 items
| R1 item | Status |
|---|---|
| 1 MAJOR, "not of the data" overclaim (README, REPORT "does not show", LAUNCH_FACTS) | Fixed in all three places; consistent with REPORT.md:55-56 |
| 2 MINOR, 0.46e-4 ratio without caveat in summaries | Fixed (option a: summaries quote 3.6 / 0.8e-4 only; caveat kept at REPORT.md:58) |
| 3 MINOR, "Greaves et al. report ... lower noise" | Fixed ("quote ... errors") |
| 4 MINOR, rounding 6 -> 6.3 | Fixed (REPORT.md:57) |
| 5 MINOR, loose ALMA-null and false-line attributions | Fixed in REPORT.md:11-16 and README.md:17-19, using R1's wording |
| 6 MINOR, README hedge / search scope / "a day earlier" | Partly fixed: the README hedge and the REPORT search-scope wording are fixed; **"a day earlier" is still there** (see item 1 below) |
| Out-of-scope note, Fourier vs polynomial attribution | Fixed (REPORT.md:59-61) |

## Problems

### 1. MINOR: "a day earlier" is still unverifiable (R1 item 6, not fixed)
- Where: REPORT.md:13-14, "in an independent sibling release a day earlier (rpinho/venus-phosphine-alma-qa3-2026)".
- Problem: no supplied file gives the sibling release's date. PRIOR_ART.md does not list the release. The Zenodo
  record numbers (25159245 vs 25192117) show the order of the two releases but not the gap between them.
- Fix: delete "a day earlier", or replace it with "released before this one (doi:10.5281/zenodo.25159245)". If the
  date is kept, quote it from the Zenodo record, e.g. "released on <date> (Zenodo record)".

### 2. MINOR: Villanueva et al. 2021 did not necessarily use "the recalibrated data" this release uses
- Where: REPORT.md:11-12 ("The ALMA null on the recalibrated data is already in Villanueva et al. 2021 and Akins et
  al. 2021") and README.md:18-19 ("... on the recalibrated data").
- Problem: PRIOR_ART section 4 says Villanueva made three reductions of the "JAO-revised data" with their own
  bandpass handling. One of these was an NRAO/AIPS reduction with a second Callisto bandpass. The JAO then put the
  data into QA3 reprocessing (PRIOR_ART:173-174). The arXiv v1 (Oct 2020) predates the Nov 2020 recalibration that
  this release's product cubes come from. Akins clearly used QA3 (PRIOR_ART:256). Putting the two together implies
  more than PRIOR_ART supports.
- Fix:
  - REPORT.md: "The ALMA null on revised calibrations is already in Villanueva et al. 2021 (their own reductions of
    the JAO-revised data) and Akins et al. 2021 (QA3) ..."
  - README.md: "(Snellen et al. 2020 on the original calibration; Villanueva et al. 2021 and Akins et al. 2021 on
    revised calibrations; the sibling release on the same archive product cubes)".

### 3. MINOR (nit): "so this is a limit of our method" reads as an inference from Greaves's smaller error
- Where: README.md:16 and REPORT.md:177.
- Problem: the "so" makes it sound as though the limit follows from Greaves et al.'s quoted error. But the limit of
  our method holds whatever Greaves quotes, and their smaller error is the thing that has not been shown. The
  hedge that follows makes the overall meaning acceptable, so this is wording only.
- Fix (README): "... so our method cannot test it. Greaves et al. quote a depth error about 3.6 times smaller for
  the same data (0.8e-4), from a different pipeline; whether the data support that smaller error is not shown."
  Apply the same pattern in REPORT.md:175-177.

### 4. MINOR (nit): the image-sideband novelty rests on a review that did not search for it
- Where: REPORT.md:19 ("or any mention of the JCMT image-sideband SO2 line").
- Problem: PRIOR_ART.md has no section on sideband handling. The JCMT-Venus papers (PRIOR_ART section 11) use the
  same receiver band and were not checked for this point.
- Fix: "... or, in the papers reviewed there, any mention of the JCMT image-sideband SO2 line".

### 5. MINOR (cosmetic): broken line wraps
- Where: README.md:21 ("z is the depth over a" followed by a short line) and REPORT.md:17 ("Crossref; not
  exhaustive) is a").
- Problem: these do not affect the rendered Markdown, but the source is messy.
- Fix: rewrap the paragraphs.

No FATAL or MAJOR problems remain. The R1 MAJOR is fixed consistently everywhere, and the JCMT numbers are correct.

VERDICT: PASS
