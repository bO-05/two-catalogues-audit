# Handoff — Two-Catalogues Audit

- **Repository:** Public repository `https://github.com/bO-05/two-catalogues-audit`, branch `main` (object format: SHA-256).
- **Last updated:** 2026-12-04 UTC.
- **Current state:** Tasks 1, 2, 3, and 4 (**ALL EARTH Tasks 1–5 and ALL SKY Tasks 1–3**) **COMPLETED and PUSHED**. Only the final one-page Verdict in `RESULTS.md` and final repository polish remain.

## Headline Numbers (Verified 2026-12-04)

- **EARTH (245-event cross-agency seismic audit + Pariaman):**
  - USGS vs EMSC (M ≥ 5.5, 145/145): `|ΔDepth|` med 6.0 / p90 23.3 / max 36.0 km; `ΔEpicentre` med 7.3 / p90 14.2 / max 35.3 km; `|ΔMag|` med 0.00 / p90 0.10 / max 0.20; **9/145 (6.2%) depth-class flips** (8 shallow ≤70 km).
  - USGS vs BMKG / ISC-DJA (M ≥ 5.5, 38 clean / 41 raw; 26/27 = 96.3% of clean 2024): `|ΔDepth|` med **11.8** / p90 **29.9** / max **48.0 km** (`us7000srb1`, Mww 7.8); `ΔEpicentre` med **14.0** / p90 **34.5** / max **53.4 km**; `|ΔMag|` med 0.13 / p90 0.31 / max 0.70 (`us7000rnwd`); **5/38 (13.2%) depth-class & shallow flips** (all shallow→intermediate).
  - Pariaman (2 Dec 2026): Confirmed USGS `Mww 5.0 / 111.3 km` and BMKG revision `M 5.5/55 km → M 5.2/74 km`; post-revision gaps (`37.3 km` depth, `37.1 km` epicentre) are **>p90 outliers**; corrected GFZ to primary `Mw 4.99 / 72.3 km`, epicentre distance to `37.1 km`, and BMKG initial card label to `PAYAKUMBUH-SUMBAR`. EMSC reports `Mw 5.0 / 69.2 km` (shallow `<70 km`).
- **SKY (Verification-only audit):**
  - Funnel: **57 = 40 uncatalogued + 12 confirmed known planets + 2 TOI PC + 1 TOI APC + 2 TOI FP** (0 unreconciled rows). Live NASA Exoplanet Archive TAP confirms **12/12** confirmed planets match within **`0.0005%`–`0.0707%`** and **17/17** catalogued survivors within **`0.1159%`** (`≤ 0.12%`).
  - Kills: **Both justified; both stay KILLED.** Hero TIC 356584675 weighted mean `7,078.76 ± 88.77 ppm`, clean DR4 host, 0 live NEA hits, and exact Seager & Mallén-Ornelas (2003) density ratio **`4.03×`** (`19.39×` at `b=0`, `a/R*=4.773` vs `7.595`) corroborating TRICERATOPS `SEBx2P` (`FPP ≥ 0.918`, 42/42). Reserve TIC 394340319 weighted mean `6,785.01 ± 59.34 ppm`, `3×` duration mismatch (`2.21 h` vs `6.66 h`), `Rp = 2.02 Rjup`, DR4 NSS flag. Raw `.pkl` runs and multi-sector light-curve extractions explicitly marked **not verifiable from package**; `vespa` **not done**.
  - Gaia DR4: **79/79** matched, **78** GSP-Phot, **8** `RUWE > 1.4` (`TIC 363933313` is `3.0246` → `3.02`, minor `3.03` rounding typo in `docs/GAIA_DR4.md`), **35** NSS, **18** ECL (12 also NSS), **0** DR4 exoplanet candidates — exact match.

## Key Files

- `earth/`: `fetch_catalogues.py`, `run_earth_audit.py`, `plot_earth.py`, `verify_pariaman_and_compare.py`, `pariaman_audit.md`
- `sky/`: `verify_sky.py`, `plot_sky.py`, `sky_audit.md`
- `results/`: `earth_*.csv`, `earth_depth_comparison.{png,svg}`, `earth_discrepancy_cdfs.{png,svg}`, `pariaman_primary_verification.json`, `earth_emsc_reconciliation.json`, `sky_verification_results.json`, `sky_funnel_17_catalogued_period_check.csv`, `sky_verification_summary.{png,svg}`

## Blockers / Notes

- None.

## Exact Next Step

1. Write the one-page **Verdict** in `RESULTS.md` covering for each audit one sentence each for (a) non-specialist, (b) scientist, and (c) journalist, with numbers behind every sentence.
2. Perform final repository hygiene & reproducibility audit, update `HANDOFF.md`, commit, and push final commit.
