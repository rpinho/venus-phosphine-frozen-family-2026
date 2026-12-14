# LAUNCH_FACTS: Venus PH3 frozen-family reanalysis

- Repository: https://github.com/rpinho/venus-phosphine-frozen-family-2026
- Zenodo DOI: v1.1 https://doi.org/10.5281/zenodo.25209426 (v1.0 10.5281/zenodo.25192117; concept 10.5281/zenodo.25192116),
  HTTP 200 checked 2026-12-14. v1.1: prior-art credit for the ALMA null; JCMT limit stated as our method's.
- Creator: Pinho, Ricardo (ORCID 0009-0006-2744-2599); CC-BY-4.0
- AI disclosure: directed by Ricardo Pinho; analysis by AI agents (Claude); blind clean-room AI referee round 1 PASS
  (REFEREE_R1.md, response REFEREE_R1_RESPONSE.md). Not journal peer reviewed. egress-gate PASS on the bundle and pushes.

## Numbers (results/*/summary.json, diag_referee_r1.json)
- ALMA PH3 window (spw25): 409 of 648 configs pass controls; median z 0.67; 1.2% at z >= 3; max 3.54. HDO-free nulls:
  0.7% (n 278). N_eff >= 6 subset: 0% (n 124). Gate failures pooled: 2.3% (max 4.47).
- ALMA power: published -1.8e-4 recovered in all positions for 76% of configs (our l:c scale only; the >33 m
  normalisation could make it ~-4e-5 here, below reach). Not a direct test of Greaves et al. 2021.
- JCMT 2017 raw: 826 pass; median z -0.59; 0% at z >= 3; sigma_null 2.9e-4, about the published depth: with this
  family our method cannot test it (Greaves et al. quote a ~3.6x smaller depth error from a different pipeline: a
  limit of our method, not shown to be one of the data). SO2 image line undetected; 2017 blend bound < 4.8e-5 to 1.2e-4.
- wide spw29: 334 pass, median 0.28, 0%. wide spw31: uninformative (432 infeasible, 84 distinct configs).
- Formal least-squares errors: false >= 3 sigma in 3.7-13% of line-free windows (median over configs).
- HDO positive control (ALMA): median z 7.6, 84% at z >= 3.
- Pre-A5 ALMA PH3 window (A5 came after unblinding): 411 pass, median 0.64, 1.2%.

## Words to avoid
Not "debunked", not "no phosphine on Venus". Say: no robust detection with this family; JCMT not testable by our method at the
published depth; ALMA null applies to archive product cubes with all baselines.
