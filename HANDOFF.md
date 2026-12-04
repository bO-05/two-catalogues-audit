# Handoff — Two-Catalogues Audit

- **Repository:** Public repository `https://github.com/bO-05/two-catalogues-audit`, branch `main` (object format: SHA-256).
- **Last updated:** 2026-12-04 UTC.
- **Current state:** Task 1 (Repo setup & BMKG probe) and Task 2 (EARTH Tasks 1–3: 245-event matching, stratified metrics, worst-5, depth-class flips, and figures) **COMPLETED and PUSHED**.

## Headline Numbers (Verified 2026-12-04)

- **USGS vs EMSC (M ≥ 5.5, n = 145/145 matched, 100.0%; 138 excl. NEIC echoes):**
  - `|ΔMag|`: median 0.00, p90 0.10, max 0.20 (both `mww`/`mw` and `mb`/`mb`).
  - `|ΔDepth|`: median 6.0 km, p90 23.3 km, max 36.0 km (`us7000sicu`: 22 vs 58 km).
  - `ΔEpicentre`: median 7.3 km, p90 14.2 km, max 35.3 km (`us6000sr5z`).
  - **Flips:** 9/145 (6.2%) depth-class flips; 8/145 (5.5%) shallow (≤70 km) call flips.
- **USGS vs EMSC (M 4.5–5.4 random 100, seed 20261204; 97/100 matched, 96 clean excl. 1 aftershock cross-match `us6000qyv5`):**
  - `|ΔDepth|`: median 3.7 km, p90 31.8 km, max 77.0 km (`us6000pk4k`: 35 vs BMKG 112 km).
  - **Flips:** 6/96 (6.3%) depth-class flips; 7/96 (7.3%) shallow (≤70 km) call flips.
- **USGS vs BMKG / ISC-DJA (M ≥ 5.5; 41/145 raw, 38 clean excl. 3 aftershock cross-matches; 26/27 = 96.3% of clean 2024 M ≥ 5.5):**
  - `|ΔMag|`: median 0.13, p90 0.31, max 0.70 (`us7000rnwd`: Mww 6.4 vs M 7.1). By type: `mww` vs `Mw` med 0.01 (n=4), `mww` vs `Mwp` med 0.14 (n=23), `mww` vs `M` med 0.20 (n=11).
  - `|ΔDepth|`: median **11.8 km**, p90 **29.9 km**, max **48.0 km** (`us7000srb1`: Mww 7.8, 57.0 vs 105.0 km).
  - `ΔEpicentre`: median **14.0 km**, p90 **34.5 km**, max **53.4 km** (`us6000mkvx`).
  - **Flips:** **5/38 (13.2%)** depth-class & shallow-call flips (all 5 shallow→intermediate).

## Key Files

- `earth/fetch_catalogues.py` — Downloads EMSC quarterly chunks (`minmag=3.5`) + ISC FDSN QuakeML BMKG (`DJA`) origins + recent BMKG feeds.
- `earth/run_earth_audit.py` — Runs fixed-window matching, stratified metrics, worst-5, and depth flips.
- `earth/plot_earth.py` — Generates `results/earth_depth_comparison.{png,svg}` and `results/earth_discrepancy_cdfs.{png,svg}`.
- `results/earth_usgs_vs_emsc_245.csv`, `results/earth_usgs_vs_bmkg_isc_dja_245.csv` — Full pair-level matched catalogues.
- `results/earth_audit_summary.csv`, `results/earth_magtype_stratified.csv`, `results/earth_worst5_events.csv`, `results/earth_depth_flips.csv`, `results/earth_random100_selection_seed20261204.csv`.

## Blockers / Notes

- `repogempa.bmkg.go.id` is CAPTCHA-gated; ISC FDSN QuakeML (`DJA`) supplies official BMKG origins for 26/27 (96.3%) of clean 2024 M ≥ 5.5 events and 12 events in 2025–2026 (38 clean M ≥ 5.5 + 21 clean M 4.5–5.4 total), exceeding the 20-event direct BMKG subsample requirement.

## Exact Next Step

1. Execute **EARTH Tasks 4–5**: independently re-derive Pariaman (`us6000uf1n` & BMKG `20261202202011`, plus ISC/GFZ/EMSC), verify/correct every number in `pariaman-case.md`, and compare our EARTH audit against the independent USGS–EMSC audit (`seismic-emsc-audit-muse-20261204.md`), explaining every discrepancy (including `minmag` filter, aftershock cross-matches, `auth=NEIC` echoes, and round/default depths). Commit and push.
2. Execute **SKY Tasks 1–3**: funnel reconciliation, kill-gate consistency audit, and Gaia DR4 verification. Commit and push.
3. Write the one-page Verdict in `RESULTS.md` and perform final polish + push.
