# Blind referee review: wording revision (changes.diff)

Scope: only the sentences changed in changes.diff (LAUNCH_FACTS.md, README.md, REPORT.md), checked against
PRIOR_ART.md and the rest of REPORT.md / README.md.

## Summary of checks

- **Arithmetic.** 2.9e-4 / 0.8e-4 = 3.63, so "3.6" is right. 2.9e-4 / 0.46e-4 = 6.30, so "6" rounds down. The
  range should be "3.6 to 6.3" (MINOR, item 4).
- **"A limit of our method".** This part is fair. With this family, sigma_null is about the published depth, so
  our test has no power there. The added clause "not of the data" / "not a statement about the data" goes
  further than the evidence and contradicts REPORT.md's own hedge (MAJOR, item 1).
- **Novelty.** The REPORT.md paragraph is mostly well hedged and matches PRIOR_ART.md section 13. Some
  attributions are loose, and the README version drops the hedges (items 2, 3, 5, 6).

## Problems

### 1. MAJOR: "not of the data" is an overclaim and contradicts REPORT.md
Where:
- README.md lines 15-16: "so this is a limit of our statistic and reduction, not of the data."
- REPORT.md lines 172-174 ("What this does not show"): "so this is a limit of our statistic and reduction,
  not a statement about the data."
- LAUNCH_FACTS.md: "(Greaves et al. report 3.6-6x lower noise on the same data: our limit, not the data's)".

Why it is wrong:
- REPORT.md lines 53-54, the main JCMT paragraph, says correctly: "a limit of our method, **not shown to be** a
  limit of the data." The three sentences above turn "not shown to be" into a positive claim that it is *not* a
  limit of the data. The release now says two different things.
- Nothing in the release shows that the data can support the lower noise.
  - Greaves et al.'s 0.8e-4 and 0.46e-4 come from one high-order polynomial pipeline (4th + 9th + 8th order,
    PRIOR_ART section 1). They are the kind of single-pipeline error estimate that the REPORT's own section
    "Why the naive analysis finds lines" argues is too small: sigma_null is 1.5-4.4 times the formal error.
  - Snellen 2020 and Thompson 2021 show that the significance depends strongly on the noise definition and the
    baseline order (PRIOR_ART lines 122, 387). Thompson's bootstrap of the full G2020 pipeline finds 25% of
    windows deeper than the candidate (PRIOR_ART line 153). That points to an empirical spread comparable to
    the published depth, not 3.6-6 times below it.
  - REPORT.md lines 60-61 says we did not compare our line-free noise with the archive's reduced spectra.
    REPORT.md lines 164-166 says "The JCMT noise is real" (1.8 times the radiometer equation).
- So whether lower noise is reachable is an open question. Saying that it is reachable is the opposite of the
  caution the release asks for in "Words to avoid".

Exact fixes:
- README.md: replace "Greaves et al. report 3.6-6 times lower noise for the same data, so this is a limit of
  our statistic and reduction, not of the data." with:
  "Greaves et al. quote errors 3.6-6 times smaller for the same data (0.8e-4 on the depth, 0.46e-4 per
  3.5 km/s bin) from a different pipeline, so this is a limit of our method; whether the data support the
  smaller error is not shown."
- REPORT.md lines 172-174: replace "Greaves et al. report 3.6-6 times lower noise on the same data, so this is
  a limit of our statistic and reduction, not a statement about the data." with:
  "Greaves et al. quote 3.6-6 times smaller errors on the same data from a different pipeline, so this is a
  limit of our method; we have not shown whether it is also a limit of the data."
- LAUNCH_FACTS.md: replace "(Greaves et al. report 3.6-6x lower noise on the same data: our limit, not the
  data's)" with "(Greaves et al. quote 3.6-6x smaller errors from a different pipeline: a limit of our method,
  not shown to be one of the data)".

### 2. MINOR: the 0.46e-4 ratio appears in summaries without its caveat
REPORT.md lines 55-56 notes that 0.46e-4 per 3.5 km/s bin is "not a like-for-like quantity". README.md,
LAUNCH_FACTS.md and REPORT.md lines 172-174 all quote "3.6-6 times" with no caveat. The only like-for-like
comparison is with the error on the depth, which gives 3.6 times.

Fix (choose one):
- (a) In the summaries, quote "about 3.6 times the quoted depth error (0.8e-4)" and keep the 0.46e-4 figure
  only in REPORT.md lines 55-56.
- (b) Write "3.6-6 times (the upper value from a per-bin noise, not like-for-like)".

### 3. MINOR: "Greaves et al. report ... lower noise" puts our ratio in their mouth
Greaves et al. report 0.8e-4 and 0.46e-4. They do not report a comparison with our noise. The ratio is ours.

Fix: "Greaves et al.'s quoted errors are 3.6-6 times smaller" (already part of the item 1 wording).

### 4. MINOR: arithmetic rounding
2.9 / 0.46 = 6.3. Fix: "3.6 to 6.3 times" in REPORT.md line 55, or "3.6-6.3" in the other places. "About 4-6
times" would also be acceptable.

### 5. MINOR: prior-art attributions for the ALMA null and for false lines are loose
REPORT.md lines 11-14.

- **The ALMA null.** It says the null "on the recalibrated product data is already in Snellen et al. 2020,
  Villanueva et al. 2021 and Akins et al. 2021".
  - Per PRIOR_ART section 2, Snellen 2020 analysed the original (pre-QA3) data. Their only statement on the
    recalibrated data is a footnote: no clear feature.
  - Villanueva and Akins re-reduced the recalibrated visibilities themselves. They did not use the archive
    product cubes.
  - Fix: "The ALMA null on the recalibrated data is already in Villanueva et al. 2021 and Akins et al. 2021
    (and a footnote in Snellen et al. 2020, whose main analysis used the original calibration), and, on the
    archive product cubes, in an independent sibling release (...)". README.md lines 16-18 should match:
    "(Snellen et al. 2020 on the original calibration; Villanueva et al. 2021, Akins et al. 2021 and the
    sibling release ... on the recalibrated data)".
- **False lines.** It says "That formal least-squares errors produce false lines in these spectra is shown by
  Snellen et al. 2020 and Thompson 2021."
  - Per PRIOR_ART, Snellen showed that high-order polynomial removal over a short range inflates significance
    (SNR = peak / std after a boxcar). Thompson showed with a bootstrap that both low-order and high-order
    pipelines give comparable false minima.
  - Neither one is specifically about formal least-squares errors.
  - Fix: "That single-pipeline significances in these spectra are inflated by the baseline fit and the noise
    definition, producing false lines, is shown by Snellen et al. 2020 and Thompson 2021."

### 6. MINOR: the README novelty statement drops the REPORT's hedges; the search scope is not documented
- README.md lines 18-19 says without qualification: "what is added here is the pre-fixed, calibrated family on
  both datasets and the JCMT image-sideband SO2 check". REPORT.md hedges the same claim ("What we did not find
  in the prior-art review ... not exhaustive"). PRIOR_ART.md never discusses the RxA3 image sideband at all, so
  for the SO2 point "not found" is the most the review supports.
  - Fix for README.md: "what we did not find in earlier work (prior_art/PRIOR_ART.md, not exhaustive) is a
    pre-fixed, calibrated family on both datasets, or the JCMT image-sideband SO2 check".
- REPORT.md line 15 describes the review as "arXiv, Crossref and GitHub searches". PRIOR_ART.md (line 3)
  documents arXiv full texts and Crossref DOI checks only. It does not mention GitHub, and it does not list the
  sibling release.
  - Fix: either add the GitHub search and the sibling release to PRIOR_ART.md, or change the wording to
    "(prior_art/PRIOR_ART.md: arXiv full texts and Crossref; not exhaustive)".
- "A day earlier" for the sibling release cannot be checked from the files supplied. Keep it only if the dates
  are verifiable, for example from the Zenodo record dates.

## Note outside scope (unchanged text, next to a changed sentence)
REPORT.md lines 57-58: "Greaves et al. used multi-component Fourier ripple removal, which may reach lower
noise."
- The 0.8e-4 and 0.46e-4 that the new sentence cites come from the Greaves 2020 polynomial pipeline
  (4th / 9th / 8th order; PRIOR_ART section 1).
- The Fourier baseline is from arXiv 2012.05844 (baseline sigma 0.55e-4).
- Read next to the new sentence, this implies that Fourier removal produced the quoted errors.
- Suggested fix: "Greaves et al. 2020 used a three-stage high-order polynomial pipeline (and later a
  multi-component Fourier baseline, arXiv 2012.05844), which may reach lower noise or may understate it."

## Contradictions check (question 3)
- **Found:** item 1. README.md lines 15-16 and REPORT.md lines 172-174 contradict REPORT.md lines 53-54. They
  also sit badly with REPORT.md lines 60-61 and 71-77.
- **Not found:** no other changed sentence contradicts REPORT.md or README.md. The SO2 image-line novelty
  agrees with REPORT.md lines 86-93 and 200-201. The ALMA prior-art acknowledgement agrees with lines 179-197.

VERDICT: FAIL
