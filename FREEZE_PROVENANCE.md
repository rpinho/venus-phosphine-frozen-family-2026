# When each piece was fixed

The analysis was developed in Ricardo Pinho's open-science working repository (a private repository,
folder alien_venus_ph3_1213). Commit times (local, UTC-5) and the file times of the outputs:

| Time | Event |
|---|---|
| 2026-12-13 10:28 | c7319e4e71 FREEZE.md, pipeline, controls driver, tests committed |
| 2026-12-13 10:32 | 8321cdc97c amendment A1 |
| 2026-12-13 10:42 | 9ee1688365 amendments A2, A3; controls restarted |
| 2026-12-13 11:00 | ALMA-narrow controls done; 11:01 ALMA-narrow PH3 fits (target.csv) |
| 2026-12-13 12:22 | aa2cf0c172 amendment A4 (affects only the wide windows) |
| 2026-12-13 12:24 | JCMT controls done; 12:28 JCMT PH3 fits |
| 2026-12-13 12:54 | ALMA-wide29 controls done (after A4) |
| 2026-12-14 06:57 | 45d410a0d8 amendment A5 (wide31; also changed ALMA-narrow, whose PH3 fits were already read); wide29 PH3 fits 06:57; wide31 controls 06:58, PH3 fits 06:58 |
| 2026-12-14 06:59 | ec768d7f16 REPORT.md with all four results committed |
| 2026-12-14 07:0x | Antigravity release read; comparison section and HDO positive control added |
| 2026-12-14 07:1x | fresh-clone rerun showed A5 changed 72 ALMA-narrow configurations; A5 text corrected |
| 2026-12-14 | all four datasets regenerated with the final code; released numbers are from this run (JCMT, wide29, wide31 bit-identical to the earlier run; ALMA-narrow differs only in those 72) |

The working repository is private; every commit that touched the folder is shipped as a patch with its
original hash, author and time in provenance/commits/. Commit times are self-reported by git; they show the order in the authors' record, not an external timestamp.
One method change came after a PH3 window had been read: A5 changed 72 ALMA-narrow configurations
(before A5: 411 passing, median z 0.64, 1.2% at z >= 3; after: 409, 0.67, 1.2%). See REPORT.md. The subagents that
downloaded the data were told not to print, plot or fit anything in 266.90-266.99 GHz.
