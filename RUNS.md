# Frozen run commands (part of FREEZE)
```
.venv/bin/python -I scripts/prep_jcmt.py
.venv/bin/python -I scripts/prep_alma.py
# controls (never read the PH3 window)
.venv/bin/python -I scripts/run_family.py data/jcmt/jcmt_venus.npz jcmt controls --rebin 8 --extra-lines -30.1 --pub -2.5e-4 -2.1e-4
.venv/bin/python -I scripts/run_family.py data/alma/alma_narrow_disk.npz alma_narrow controls --pub -0.87e-4 -1.8e-4
.venv/bin/python -I scripts/run_family.py data/alma/alma_wide29_disk.npz alma_wide29 controls --pub -0.87e-4 -1.8e-4
.venv/bin/python -I scripts/run_family.py data/alma/alma_wide31_disk.npz alma_wide31 controls --pub -0.87e-4 -1.8e-4
.venv/bin/python -I scripts/analyze.py <tag>
# target (only after controls are reviewed): same commands with 'target' instead of 'controls'
```
