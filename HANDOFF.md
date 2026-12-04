# Handoff — Two-Catalogues Audit

- **Repository:** Public repository `https://github.com/bO-05/two-catalogues-audit`, branch `main` (object format: SHA-256).
- **Last updated:** 2026-12-04 UTC.
- **Current state:** Tasks 1, 2, and 3 (**ALL EARTH Tasks 1–5**) **COMPLETED and PUSHED**.

## Headline Numbers (Verified 2026-12-04)

- **EARTH Tasks 1–3:**
  - USGS vs EMSC (M ≥ 5.5, 145/145): `|ΔDepth|` med 6.0 / p90 23.3 / max 36.0 km; `ΔEpicentre` med 7.3 / p90 14.2 / max 35.3 km; `|ΔMag|` med 0.00 / p90 0.10 / max 0.20; **9/145 (6.2%) depth-class flips** (8 shallow ≤70 km).
  - USGS vs BMKG / ISC-DJA (M ≥ 5.5, 38 clean / 41 raw; 26/27 = 96.3% of clean 2024): `|ΔDepth|` med **11.8** / p90 **29.9** / max **48.0 km** (`us7000srb1`, Mww 7.8); `ΔEpicentre` med **14.0** / p90 **34.5** / max **53.4 km**; `|ΔMag|` med 0.13 / p90 0.31 / max 0.70 (`us7000rnwd`); **5/38 (13.2%) depth-class & shallow flips** (all shallow→intermediate).
  - USGS vs EMSC (M 4.5–5.4 random 100, seed `20261204`): 97/100 matched (96 clean excl. 1 aftershock cross-match `us6000qyv5`), `|ΔDepth|` med 3.7 / p90 31.8 / max 77.0 km; 6/96 (6.3%) depth-class flips (7 shallow ≤70 km).
- **EARTH Task 4 (Pariaman, 2 Dec 2026):**
  - Confirmed USGS reviewed `us6000uf1n` (`Mww 5.0 ± 0.098`, `111.281 ± 6.303 km`) and BMKG same-day revision (`M 5.5/55 km → M 5.2/74 km`, `+19 km`, `−0.3 M`).
  - Three corrections to `pariaman-case.md`: (1) GFZ primary FDSN is **`Mw 4.99 / 72.3 km`** (not `M 5.5 / 58.9 km`); (2) post-revision USGS–BMKG epicentre separation is **`37.1 km`** (not `~34 km`); (3) BMKG's initial card printed **`49 km BaratDaya PAYAKUMBUH-SUMBAR`** rather than Pariaman. Also verified EMSC `Mw 5.0 / 69.2 km` (shallow <70 km!).
  - **Outlier (>p90)** on both depth (`37.3 km`) and epicentre (`37.1 km`) against both EMSC and BMKG-DJA M≥5.5 distributions.
- **EARTH Task 5 (Reconciliation vs Independent EMSC Audit):**
  - Reproduced all numbers exactly (`2,776` events at `minmag≥4.5` strict box; `dMag max=1.30`, `dMag≥0.3=4`, `dEpi med=7.1 km` under `min_dist` tie-breaking vs `max=0.20`, `0`, `7.3 km` under `min_dt`; `23.5` vs `23.26 km` higher-index vs linear p90; `us6000t977` from Python stdlib `random.Random(20261204).sample`).

## Key Files

- `earth/fetch_catalogues.py`, `earth/run_earth_audit.py`, `earth/plot_earth.py`, `earth/verify_pariaman_and_compare.py`, `earth/pariaman_audit.md`
- `results/earth_*.csv`, `results/earth_depth_comparison.{png,svg}`, `results/earth_discrepancy_cdfs.{png,svg}`, `results/pariaman_primary_verification.json`, `results/earth_emsc_reconciliation.json`

## Blockers / Notes

- None. All EARTH deliverables verified and pushed.

## Exact Next Step

1. Execute **SKY Tasks 1–3** (`sky/verify_sky.py`):
   - Task 1: Verify `57 = 40 + 12 + 2 + 1 + 2` from `sky/data/centroid_clean_candidates.csv` and verify the 12 confirmed known planets' period match ≤ 0.12% (checking against NASA Exoplanet Archive `pscomppars` / `toi` + package `control_known_planets.csv`).
   - Task 2: Check internal consistency of `dec4-killgate-results.md` (weighted mean `7,079 ± 89 ppm`, per-sector σ, Keplerian `a/R* = 4.77`, density ratio `~4×` / `~19×`, reserve weighted mean `6,785 ± 59 ppm`, `Rp ≈ 2.02 Rjup`, TRICERATOPS 42/42 and 20/20 verdicts — explicitly marking steps not verifiable from package files).
   - Task 3: Verify `sky/data/gaia_dr4_crossmatch.csv` against `docs/GAIA_DR4.md` (79/79 matched, 8 RUWE>1.4, 35 NSS, 18 ECL, 0 exoplanet candidates).
   - Commit and push.
2. Write the one-page Verdict in `RESULTS.md`, polish figures, and push final commit.
