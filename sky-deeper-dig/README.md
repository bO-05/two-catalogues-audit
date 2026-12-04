# SKY Deeper Dig — Physics Screen, TRICERATOPS Gate, and Odd/Even Checks

Follow-up screening of the 37 remaining uncatalogued periodic TESS transit candidates from the 40-target `NOT IN ARCHIVE` survivor set (excluding previously dispositioned `TIC 356584675`, `TIC 394340319`, and `TIC 320913313`).

- `step1_physics_screen.py` → `step1_ranked_37_targets.csv`: Seager & Mallén-Ornelas (2003) `b = 0` stellar-density ratio (`rho_implied / rho_catalogue`) and Gaia DR4 suspect flags (`RUWE > 1.4`, `NSS = YES`, `ECL`), ranked flag-free first, then multiplicative proximity to density ratio = 1 (`|log10(rho_ratio)|`), then SNR.
- `step2_triceratops.py` → MAST TESS light-curve fetch, unbiased depth/ephemeris re-measurement (`QUALITY == 0`, 0.7 d Savitzky–Golay flatten, no sigma-clip), and multi-run TRICERATOPS validation (Gaia DR4 stellar inputs, fixed pass bar `FPP < 0.5` and `NFPP < 1e-3`) on the top 3 ranked candidates.
- `step3_oddeven_secondary.py` → Folding at `P` and `2×P`, odd/even depth consistency, narrow and broad phase-0.5 secondary eclipse checks, and diagnostic plots.

All signals are referred to strictly as candidates; passing a gate means only "survives this gate."
