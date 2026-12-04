# Handoff — Two-Catalogues Audit

- **Repository:** Public repository `https://github.com/bO-05/two-catalogues-audit`, branch `main` (object format: SHA-256).
- **Last updated:** 2026-12-04 UTC.
- **Current state:** **ALL AUDIT TASKS COMPLETED AND PUSHED** (EARTH Tasks 1–5, SKY Tasks 1–3, one-page Verdict in `RESULTS.md`, all tables and figures verified and committed).

## Headline Numbers (All Verified 2026-12-04)

### EARTH — Indonesian Seismicity Cross-Agency Audit (2024–2026)
- **Population:** 2,977 USGS events (`2,585 mb`, `390 mww`, `2 mwb`); pre-registered sample = all **145** `M ≥ 5.5` (`124 mww`, `21 mb`) + random **100** `M 4.5–5.4` (`seed = 20261204`); fixed matching window `|Δt| ≤ 10 min`, `≤ 100 km` (never widened).
- **USGS vs EMSC (M ≥ 5.5, 145/145 matched = 100.0%; 138 excl. 7 `auth=NEIC` echoes):**
  - `|ΔMag|`: med `0.00`, p90 `0.10`, max `0.20` (`mww`/`mw` n=121 and `mb`/`mb` n=21; `0` events `≥ 0.3`).
  - `|ΔDepth|`: med `6.0 km`, p90 `23.3 km` (`23.5 km` higher-index), max `36.0 km` (`us7000sicu`: 22 vs 58 km).
  - `ΔEpicentre`: med `7.3 km`, p90 `14.2 km`, max `35.3 km` (`us6000sr5z`).
  - **Flips:** **9/145 (6.2%)** depth-class flips (`<70/70–300/>300`); **8/145 (5.5%)** shallow-call (`≤70 km`) flips.
- **USGS vs BMKG / ISC-DJA (M ≥ 5.5; 41 raw / 38 clean excl. 3 aftershock cross-matches; 26/27 = 96.3% of clean 2024 M ≥ 5.5):**
  - `|ΔMag|`: med `0.13`, p90 `0.31`, max `0.70` (`us7000rnwd`: USGS `Mww 6.4` vs BMKG `M 7.1`); stratified: `mww`/`Mw` med `0.01` (n=4), `mww`/`Mwp` med `0.14` (n=23), `mww`/`M` med `0.20` (n=11).
  - `|ΔDepth|`: med **`11.8 km`**, p90 **`29.9 km`**, max **`48.0 km`** (`us7000srb1`, `Mww 7.8`, USGS 57.0 vs BMKG 105.0 km).
  - `ΔEpicentre`: med **`14.0 km`**, p90 **`34.5 km`**, max **`53.4 km`** (`us6000mkvx`).
  - **Flips:** **5/38 (13.2%)** depth-class & shallow-call flips (all 5 shallow→intermediate).
- **USGS vs EMSC (M 4.5–5.4 random 100, 97/100 matched; 96 clean excl. 1 aftershock `us6000qyv5`):**
  - `|ΔDepth|`: med `3.7 km`, p90 `31.8 km`, max `77.0 km` (`us6000pk4k`: 35 vs BMKG 112 km); **6/96 (6.3%)** depth-class flips, **7/96 (7.3%)** shallow (`≤70 km`) flips.
- **USGS vs BMKG / ISC-DJA (M 4.5–5.4, 22 raw / 21 clean):** `|ΔMag|` med `0.42` (`mb` vs `mB` med `0.64`, n=11), `|ΔDepth|` med `14.5 km` (p90 `40.2 km`), `2/21` (9.5%) depth-class flips (`1/21` ≤70 km).
- **Pariaman (2 Dec 2026, primary-source verified):**
  - USGS reviewed `us6000uf1n`: `Mww 5.0 ± 0.098`, `111.281 ± 6.303 km`, `0.6007°S, 99.9295°E`.
  - BMKG `20261202202011`: initial `M 5.5 / 55 km` (card: `49 km BaratDaya PAYAKUMBUH-SUMBAR`) → same-day official revision **`M 5.2 / 74 km`** (`0.81°S, 99.67°E`, 55 km SW of Pariaman).
  - Post-revision USGS–BMKG gaps: **`37.3 km` depth** and **`37.1 km` epicentre** (both **>p90 outliers**); `0.2` magnitude (typical).
  - Three corrections to `pariaman-case.md`: (1) primary GFZ GEOFON FDSN is **`Mw 4.99 / 72.3 km`** (not `M 5.5 / 58.9 km`); (2) exact post-revision epicentre gap is **`37.1 km`** (not `~34 km`); (3) BMKG initial card says `PAYAKUMBUH-SUMBAR` (not Pariaman). EMSC reports **`Mw 5.0 / 69.2 km`** (shallow `<70 km`).
- **Reconciliation with independent USGS–EMSC audit:** Exact reproduction of `2,776` events (`minmag≥4.5` strict box), `dMag max = 1.30` & `4` events `≥ 0.3` & `dEpi med = 7.1 km` (`min_dist` tie-breaking vs `min_dt`), `23.5` vs `23.26 km` (higher-index vs linear p90), and `us6000t977` (Python stdlib `random.Random(20261204).sample` vs `pandas.sample`). Fixed default depths (`10/33/35/58 km`) affect all three agencies (USGS 22.8%/47.4%, EMSC 26.9%/40.2%, BMKG-DJA 21.1%/19.1%).

### SKY — TESS Periodic Transit-Candidate Verification (Verification Only)
- **Funnel:** Exact match `57 = 40 uncatalogued + 12 confirmed known planets + 2 TOI PC + 1 TOI APC + 2 TOI FP` (0 unreconciled rows). Live NASA Exoplanet Archive TAP confirms **12/12** known planets within **`0.0005%`–`0.0707%`** and **17/17** catalogued survivors within **`0.1159%`** (`≤ 0.12%`).
- **Kills:** **Both justified; both stay KILLED.** Hero `TIC 356584675` bg-SAP weighted mean `7,078.76 ± 88.77 ppm`, clean DR4 host (`RUWE 0.9538`), 0 live NEA hits, exact Seager & Mallén-Ornelas density ratio **`4.03×`** (`19.39×` at `b=0`, `a/R* = 4.773` vs `7.595`) corroborating TRICERATOPS `SEBx2P` (`FPP ≥ 0.918`, 42/42). Reserve `TIC 394340319` PDCSAP weighted mean `6,785.01 ± 59.34 ppm`, `3×` duration mismatch (`2.21 h` vs `6.66 h`), implied `Rp = 2.02 Rjup`, DR4 NSS flag, 0 live NEA hits. Unbundled `.pkl`/FITS/JSON artifacts explicitly marked **not verifiable from package**; `vespa` **not done**.
- **Gaia DR4:** Exact match across all headline counts (`79/79` matched, `78` GSP-Phot, `8` `RUWE > 1.4` [noting `TIC 363933313` = `3.0246` → `3.02` vs `3.03` in `docs/GAIA_DR4.md`], `28` masked RUWE, `35` NSS, `18` ECL, `12` ECL+NSS, `0` DR4 exoplanet candidates).

## Complete File Manifest

- Root: `README.md`, `RESULTS.md`, `HANDOFF.md`
- `earth/`: `README.md`, `fetch_catalogues.py`, `run_earth_audit.py`, `plot_earth.py`, `verify_pariaman_and_compare.py`, `pariaman_audit.md`, `data/*`
- `sky/`: `README.md`, `verify_sky.py`, `plot_sky.py`, `sky_audit.md`, `data/*`
- `results/`:
  - `earth_usgs_vs_emsc_245.csv`, `earth_usgs_vs_bmkg_isc_dja_245.csv`, `earth_random100_selection_seed20261204.csv`
  - `earth_audit_summary.csv`, `earth_magtype_stratified.csv`, `earth_worst5_events.csv`, `earth_depth_flips.csv`
  - `pariaman_primary_verification.json`, `earth_emsc_reconciliation.json`
  - `earth_depth_comparison.{png,svg}`, `earth_discrepancy_cdfs.{png,svg}`
  - `sky_verification_results.json`, `sky_funnel_17_catalogued_period_check.csv`, `sky_verification_summary.{png,svg}`

## Reproducibility

```bash
python3 earth/fetch_catalogues.py
python3 earth/run_earth_audit.py
python3 earth/plot_earth.py
python3 earth/verify_pariaman_and_compare.py
python3 sky/verify_sky.py
python3 sky/plot_sky.py
```

## Blockers / Next Steps

- **No open blockers.** All pre-registered tasks, verifications, tables, figures, and the one-page Verdict are complete and pushed to `main`.
- Optional future extension (outside this pre-registered scope): if BMKG opens an un-CAPTCHAed historical FDSN/REST archive (or once ISC completes 2025–2026 `DJA` bulletin ingestion), re-run `earth/fetch_catalogues.py` and `earth/run_earth_audit.py` to extend direct BMKG coverage from 38 to all 145 M ≥ 5.5 events.
