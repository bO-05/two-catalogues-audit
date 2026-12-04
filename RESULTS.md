# Results — Two-Catalogues Audit

*Living scientific record. Every reported number carries its source and verification date (2026-12-04).*

---

## 1. EARTH Audit — Indonesian Seismicity (2024–2026)

### 1.1 Protocol & Data Provenance (Verified 2026-12-04)

- **Primary catalogue (`earth/data/usgs_indonesia_m45_2024-2026.csv`):** 2,977 USGS ComCat events (2024-01-01 to 2026-12-02; lat −10.98° to +6.00°, lon 95.03° to 140.77°). Magnitude types across all 2,977 events: 2,585 `mb`, 390 `mww`, 2 `mwb`.
- **Pre-registered sample (245 events, `earth/data/usgs_preregistered_245.csv`):**
  - **Stratum A (`M ≥ 5.5`):** All **145** events (124 `mww`, 21 `mb`).
  - **Stratum B (`M 4.5–5.4`):** Random **100** of the remaining 2,832 events drawn with `pandas.DataFrame.sample(n=100, random_state=20261204)` (`results/earth_random100_selection_seed20261204.csv`).
- **Fixed matching rule (never widened):** `|t_second − t_usgs| ≤ 600 s` (±10 minutes) AND haversine epicentral distance `≤ 100.0 km`; tie-breaker: minimum `|Δt|`, then minimum distance.
- **BMKG bulk-access status (probed 2026-12-04):**
  - `https://repogempa.bmkg.go.id/eventcatalog` requires interactive email, institution, CSRF token, and image CAPTCHA (`reload-captcha`); programmatic bulk retrieval for 2024–2026 is not possible.
  - `https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json`, `live30event.xml`, and `bmkg.go.id/gempabumi/gempabumi-m5` retain only recent days/weeks (15–30 events).
  - **Implemented fallback (per pre-registered protocol):**
    1. **EMSC FDSN** (`https://www.seismicportal.eu/fdsnws/event/1/query`, `minmag=3.5`, padded box lat −13°..8°, lon 93°..143°, 16,245 events fetched 2026-12-04) for the full 245 events. Every matched row records EMSC's contributing `auth` field (`EMSC`, `BMKG`, `NEIC`, `GFZ`), allowing explicit exclusion of `auth=NEIC` echoes (7/145 in M≥5.5; 8/97 in M4.5–5.4).
    2. **Direct BMKG (`DJA` via ISC FDSN QuakeML)** (`http://www.isc.ac.uk/fdsnws/event/1/query?includeallorigins=true&includeallmagnitudes=true`, fetched 2026-12-04) across all 245 events: yields **41 direct BMKG matches in M ≥ 5.5** (38 true-event matches after flagging 3 aftershock cross-matches with `|Δt| > 30 s`, including **26/27 = 96.3% of clean 2024 M ≥ 5.5 events**) and **22 direct BMKG matches in M 4.5–5.4** (21 true-event matches), plus **19 additional BMKG-authored solutions inside EMSC** in M 4.5–5.4.
- **Aftershock cross-match diagnostic (fixed ±10 min window artifact):** Across all 245 events, 1 EMSC match (`us6000qyv5`, `Δt = 323.7 s`) and 4 ISC-DJA matches (`us6000tlwi` `485.8 s`, `us6000s52c` `506.1 s`, `us7000mc4q` `69.7 s`, `us6000nq2i` `91.6 s`) occurred 1–8 minutes after a larger mainshock where the second catalogue lacked the aftershock. Both raw pre-registered-window results and aftershock-cleaned (`|Δt| ≤ 30 s`) results are reported below.

### 1.2 Match Rates & Discrepancy Summary (`results/earth_audit_summary.csv`, 2026-12-04)

| Comparison | Matched / N | \|ΔMag\| med / p90 / max | \|ΔDepth\| (km) med / p90 / max | ΔEpicentre (km) med / p90 / max | Depth-class flips (<70/70–300/>300) | Shallow-call flips (≤70 km) |
|---|---:|---:|---:|---:|---:|---:|
| **USGS vs EMSC (M ≥ 5.5, all 145)** | 145 / 145 (100.0%) | 0.00 / 0.10 / 0.20 | 6.0 / 23.3 / 36.0 | 7.3 / 14.2 / 35.3 | **9 / 145 (6.2%)** | **8 / 145 (5.5%)** |
| USGS vs EMSC (M ≥ 5.5, excl. 7 NEIC echoes) | 138 / 138 (100.0%) | 0.00 / 0.10 / 0.20 | 6.5 / 23.6 / 36.0 | 7.6 / 14.3 / 35.3 | 9 / 138 (6.5%) | 8 / 138 (5.8%) |
| **USGS vs EMSC (M 4.5–5.4, raw ±10 min)** | 97 / 100 (97.0%) | 0.00 / 0.30 / 1.00 | 3.8 / 33.0 / 77.0 | 8.5 / 27.1 / 96.0 | **6 / 97 (6.2%)** | **7 / 97 (7.2%)** |
| USGS vs EMSC (M 4.5–5.4, excl. 1 aftershock) | 96 / 99 (97.0%) | 0.00 / 0.25 / 1.00 | 3.7 / 31.8 / 77.0 | 8.5 / 27.1 / 96.0 | 6 / 96 (6.3%) | 7 / 96 (7.3%) |
| **USGS vs BMKG / ISC-DJA (M ≥ 5.5, raw)** | 41 / 145 (28.3%) | 0.14 / 0.46 / 2.00 | 12.0 / 32.0 / 48.0 | 13.8 / 34.4 / 53.4 | **5 / 41 (12.2%)** | **5 / 41 (12.2%)** |
| **USGS vs BMKG / ISC-DJA (M ≥ 5.5, clean)** | 38 / 142 (26.8%) | 0.13 / 0.31 / 0.70 | **11.8 / 29.9 / 48.0** | **14.0 / 34.5 / 53.4** | **5 / 38 (13.2%)** | **5 / 38 (13.2%)** |
| USGS vs BMKG / ISC-DJA (M ≥ 5.5, 2024 census) | 26 / 27 (96.3%) | 0.12 / 0.25 / 0.39 | 11.8 / 26.2 / 40.0 | 12.8 / 37.4 / 53.4 | 3 / 26 (11.5%) | 3 / 26 (11.5%) |
| **USGS vs BMKG / ISC-DJA (M 4.5–5.4, clean)** | 21 / 99 (21.2%) | 0.42 / 0.70 / 0.88 | 14.5 / 40.2 / 50.0 | 12.5 / 24.9 / 47.2 | **2 / 21 (9.5%)** | **1 / 21 (4.8%)** |
| USGS vs BMKG via EMSC (`auth=BMKG`, M 4.5–5.4) | 19 / 19 (100.0%) | 0.20 / 0.56 / 1.00 | 14.0 / 52.8 / 77.0 | 21.3 / 58.6 / 96.0 | 2 / 19 (10.5%) | 3 / 19 (15.8%) |

*Note on exact 70.0 km boundary:* Three matched events sit at exactly 70.0 km in the second catalogue (`us7000srci` EMSC 70.0 vs USGS 64.9 km; `us6000nk5a` BMKG-via-EMSC 70.0 vs USGS 98.5 km; `us6000mv6r` BMKG-DJA 70.0 vs USGS 20.0 km), which is why strict `<70` depth-class flips and `≤70` shallow-call flips differ by ±1 event.

### 1.3 Magnitude Discrepancies Stratified by Magnitude Type (`results/earth_magtype_stratified.csv`)

| Comparison | USGS `magType` | Second `magType` | N | \|ΔMag\| median | \|ΔMag\| p90 | \|ΔMag\| max | Signed median (2nd − USGS) |
|---|---|---|---:|---:|---:|---:|---:|
| USGS vs EMSC (M ≥ 5.5) | `mww` | `mw` | 121 | 0.00 | 0.10 | 0.20 | 0.00 |
| USGS vs EMSC (M ≥ 5.5) | `mb` | `mb` | 21 | 0.00 | 0.10 | 0.10 | 0.00 |
| USGS vs EMSC (M ≥ 5.5) | `mww` | `mb` | 3 | 0.10 | 0.10 | 0.10 | +0.10 |
| USGS vs EMSC (M 4.5–5.4 clean) | `mb` | `mb` | 67 | 0.00 | 0.10 | 0.20 | 0.00 |
| USGS vs EMSC (M 4.5–5.4 clean) | `mb` | `m` (BMKG) | 15 | 0.30 | 0.68 | 1.00 | −0.30 |
| USGS vs EMSC (M 4.5–5.4 clean) | `mww` | `mw` | 7 | 0.00 | 0.04 | 0.10 | 0.00 |
| USGS vs EMSC (M 4.5–5.4 clean) | `mww` | `mb` | 6 | 0.15 | 0.30 | 0.40 | +0.05 |
| USGS vs BMKG-DJA (M ≥ 5.5 clean) | `mww` | `Mw` | 4 | 0.01 | 0.08 | 0.11 | +0.01 |
| USGS vs BMKG-DJA (M ≥ 5.5 clean) | `mww` | `Mwp` | 23 | 0.14 | 0.26 | 0.39 | +0.14 |
| USGS vs BMKG-DJA (M ≥ 5.5 clean) | `mww` | `M` | 11 | 0.20 | 0.60 | 0.70 | +0.20 |
| USGS vs BMKG-DJA (M 4.5–5.4 clean) | `mb` | `mb` | 4 | 0.22 | 0.31 | 0.34 | +0.19 |
| USGS vs BMKG-DJA (M 4.5–5.4 clean) | `mb` | `mB` | 11 | 0.64 | 0.75 | 0.77 | +0.64 |
| USGS vs BMKG-DJA (M 4.5–5.4 clean) | `mww` | `Mwp` | 3 | 0.42 | 0.79 | 0.88 | +0.42 |

### 1.4 Worst-5 Events per Metric (`results/earth_worst5_events.csv`)

- **USGS vs EMSC (M ≥ 5.5, n=145):**
  - **|ΔMag|:** `us6000tzer` (0.2), `us6000n1gi` (0.2), `us6000s711` (0.2), `us6000tm0u` (0.1), `us6000tm1j` (0.1).
  - **|ΔDepth|:** `us7000sicu` (36.0 km: 22.0 vs 58.0), `us7000srbe` (35.3 km: 44.7 vs 80.0), `us7000tgl2` (35.0 km: 115.0 vs 150.0), `us6000qulk` (33.0 km: 10.0 vs 43.0), `us6000qulb` (33.0 km: 10.0 vs 43.0).
  - **ΔEpicentre:** `us6000sr5z` (35.3 km), `us6000r3bg` (24.3 km), `us6000tkuf` (24.0 km), `us6000rjkv` (20.7 km), `us6000sm1v` (20.0 km).
- **USGS vs BMKG / ISC-DJA (M ≥ 5.5 clean, n=38):**
  - **|ΔMag|:** `us7000rnwd` (0.70: Mww 6.4 vs M 7.1), `us7000qx1z` (0.60: Mww 6.0 vs M 6.6), `us6000mwkd` (0.39: Mww 5.5 vs Mwp 5.89), `us7000mqdw` (0.32: Mww 5.5 vs Mwp 5.82), `us6000t8ec` (0.30: Mww 6.5 vs M 6.8). *(Raw ±10 min window adds aftershock cross-matches `us6000tlwi` and `us6000s52c`.)*
  - **|ΔDepth|:** `us7000srb1` (48.0 km: 57.0 vs 105.0, Mww 7.8!), `us7000mrz8` (40.0 km: 39.0 vs 79.0), `us6000m2jp` (32.4 km: 62.6 vs 95.0), `us6000t8ec` (32.0 km: 42.0 vs 10.0), `us7000tymu` (29.0 km: 68.0 vs 97.0).
  - **ΔEpicentre:** `us6000mkvx` (53.4 km), `us6000muc0` (41.6 km), `us6000nmzd` (39.8 km), `us6000nfw2` (34.9 km), `us6000ucij` (34.4 km).
- **USGS vs EMSC (M 4.5–5.4 clean, n=96):**
  - **|ΔMag|:** `us7000t0dr` (1.0: mb 4.5 vs BMKG m 3.5), `us6000nk5a` (0.8: mb 4.5 vs BMKG m 3.7), `us7000mybf` (0.5: mb 4.6 vs BMKG m 4.1), `us6000spps` (0.4: mb 4.6 vs BMKG m 4.2), `us7000t30r` (0.4: mww 5.0 vs EMSC mb 5.4).
  - **|ΔDepth|:** `us6000pk4k` (77.0 km: 35.0 vs BMKG 112.0), `us7000srp0` (73.1 km: 83.1 vs EMSC 10.0), `us6000s8rv` (68.0 km: 10.0 vs EMSC 78.0), `us7000srdy` (55.9 km: 52.1 vs BMKG 108.0), `us7000mybf` (52.1 km: 62.1 vs BMKG 10.0).
  - **ΔEpicentre:** `us7000srdy` (96.0 km), `us7000t0dr` (71.9 km), `us7000s0rg` (55.3 km), `us6000spps` (51.8 km), `us6000u3c5` (40.2 km).

### 1.5 Depth-Class & Shallow-Call Flip Event Lists (`results/earth_depth_flips.csv`)

- **USGS vs EMSC M ≥ 5.5 (9 depth-class flips / 8 shallow ≤70 flips):** `us6000tl1s` (65→72.8 km), `us7000st48` (72.0→62.7 km), `us7000srfx` (88.3→57.0 km), `us7000srci` (64.9→70.0 km, class flip only under <70), `us7000srcg` (75.1→69.6 km), `us7000srbe` (44.7→80.0 km), `us6000smj4` (67.0→90.5 km), `us7000qcik` (70.7→65.9 km), `us6000m2jp` (62.6→91.0 km).
- **USGS vs BMKG / ISC-DJA M ≥ 5.5 (5 flips / 38 clean = 13.2%, ALL 5 shallow→intermediate):** `us7000tymu` (68.0→97.0 km, Mww 6.6), `us7000srb1` (57.0→105.0 km, Mww 7.8), `us7000mrz8` (39.0→79.0 km, Mww 5.8), `us6000muc0` (59.7→83.0 km, Mww 6.1), `us6000m2jp` (62.6→95.0 km, Mww 6.7).
- **USGS vs EMSC M 4.5–5.4 (6 depth-class flips / 7 shallow ≤70 flips):** `us7000ssls` (70.9→57.0 km), `us6000pk4k` (35.0→112.0 km, BMKG), `us6000s8rv` (10.0→78.0 km), `us7000srdy` (52.1→108.0 km, BMKG), `us6000nk5a` (98.5→70.0 km, BMKG; ≤70 flip only), `us7000srp0` (83.1→10.0 km), `us7000lzt3` (75.2→35.0 km).
- **USGS vs BMKG / ISC-DJA M 4.5–5.4 (2 depth-class flips / 1 shallow ≤70 flip):** `us6000mv6r` (20.0→70.0 km, <70 class flip only), `us7000lzt3` (75.2→35.0 km).

### 1.6 Fixed / Default Depth Disclosure

Default fixed depths (`10.0`, `33.0`, `35.0`, `58.0` km) occur frequently in **all three agencies**, not only EMSC:
- **USGS:** 22.8% of M ≥ 5.5 (23 at 10.0 km, 10 at 35.0 km) and 47.4% of M 4.5–5.4 (38 at 10.0 km, 8 at 35.0 km).
- **EMSC:** 26.9% of M ≥ 5.5 (27 at 10.0 km, 11 at 35.0 km; 60.7% integer depths) and 40.2% of M 4.5–5.4 (29 at 10.0 km, 9 at 35.0 km; 81.4% integer depths).
- **BMKG (ISC-DJA):** 21.1% of clean M ≥ 5.5 (89.5% integer depths; 9/63 origins explicitly tagged `operator assigned` in QuakeML) and 19.1% of clean M 4.5–5.4 (57.1% integer depths).

### 1.7 Figures Generated

- `results/earth_depth_comparison.png` / `.svg`
- `results/earth_discrepancy_cdfs.png` / `.svg`

---

## 2. EARTH Tasks 4–5 — Pariaman Primary Audit & Independent EMSC Audit Comparison

### 2.1 Pariaman, 2 December 2026 — Primary-Source Verification (`earth/pariaman_audit.md`, `results/pariaman_primary_verification.json`, 2026-12-04)

- **Confirmed primary solutions:**
  - **USGS (reviewed, `us6000uf1n`):** `2026-12-02T13:17:48.163Z`, **`Mww 5.0 ± 0.098`**, depth **`111.281 ± 6.303 km`**, `0.6007°S, 99.9295°E` (`21 km W of Pariaman`, horizontal error `±9.64 km`). Identical in live GeoJSON API and `usgs_indonesia_m45_2024-2026.csv`.
  - **BMKG (official page `bmkg.go.id/gempabumi/20261202202011`):**
    - Initial bulletin card (released `20:20:11 WIB`): `M 5.5`, depth `55 km`, `0.76°S, 99.71°E`, origin `20:17:44 WIB`.
    - Revised update (*Siaran Pers* body, same page): **`M 5.2`**, depth **`74 km`**, `0.81°S, 99.67°E` (`55 km barat daya Pariaman`, at sea); intermediate-depth oblique thrust in subducting Indo-Australian plate; `TIDAK BERPOTENSI TSUNAMI`; felt IV MMI in Padang Pariaman, Pasaman, Padang Panjang, Bukittinggi, Padang (and III MMI in Mentawai, Mukomuko, Kerinci); no aftershocks detected by `20:35 WIB`.
    - BMKG self-revision: `+19.0 km` depth, `−0.3` magnitude, `7.12 km` epicentre shift. Post-revision USGS–BMKG gap: **`37.3 km` depth**, **`0.2` magnitude**, **`37.1 km` epicentre** (down from initial `56.3 km` depth / `0.5` magnitude, though epicentre separation widened from `30.2 km` to `37.1 km`).
- **Three corrections to `pariaman-case.md`:**
  1. **GFZ primary solution:** `pariaman-case.md` carried an unverified aggregator read (`M 5.5 / 58.9 km`). Primary GFZ GEOFON FDSN (`gfz2026xvtx`) reports **`Mw 4.99`** (ISC: `mb 5.46`), depth **`72.3 km`**, `0.689°S, 99.862°E`.
  2. **Post-revision epicentre distance:** Exact haversine distance between USGS (`-0.6007°, 99.9295°`) and BMKG revised (`-0.81°, 99.67°`) is **`37.1 km`** (`37.069 km`), not `~34 km`.
  3. **BMKG initial card place label:** The live BMKG page title and parameter card print **`49 km BaratDaya PAYAKUMBUH-SUMBAR`**, not `49 km SW of Pariaman` (the press release text below correctly locates it off Padang Pariaman).
- **Additional primary agencies:** **EMSC** (`20261202_0000180`) reports **`Mw 5.0` at `69.2 km`** (placing the event on the **shallow <70 km** side of the boundary, 42.1 km shallower than USGS); **Geoscience Australia (`AUST`, ISC)** reports `Mwp 5.24 / mb 5.35` at **`95.2 km`**; **MOS (ISC)** reports `MB 5.6` at **`80.0 km`**.
- **Typical or outlier?** **Outlier (>p90)** in both focal depth (`37.3 km` > EMSC M≥5.5 p90 `23.3 km` and max `36.0 km`; > BMKG-DJA M≥5.5 clean p90 `29.9 km`) and epicentre (`37.1 km` > EMSC p90 `14.2 km`; > BMKG-DJA p90 `34.5 km`). In magnitude (`0.2`), typical for USGS `mww` vs BMKG `M` (median `0.20`).

### 2.2 Reconciliation Against the Independent USGS–EMSC Audit (`results/earth_emsc_reconciliation.json`, 2026-12-04)

| Metric | Independent EMSC Audit (2026-12-04) | This Audit — USGS vs EMSC | This Audit — USGS vs BMKG (`ISC-DJA`, clean) | Exact Cause of Difference (Verified) |
|---|---:|---:|---:|---|
| EMSC pool size | 2,776 | 16,245 (2,776 in strict box `minmag≥4.5`) | — | Querying `minmag=3.5` + 2° box padding captures M 3.5–4.4 EMSC/BMKG matches missed at `minmag=4.5`. |
| M ≥ 5.5 match rate | 145 / 145 (100%) | 145 / 145 (100%) | 38 / 142 (26.8%; 26/27 = 96.3% in 2024) | Identical on EMSC; ISC-DJA reflects BMKG bulletin ingestion lag in 2025–2026. |
| M ≥ 5.5 `|ΔMag|` max / `≥0.3` | 1.30 / 4 (2.8%) | **0.20 / 0 (0.0%)** | 0.70 / 5 (13.2%) | **Tie-breaker:** breaking multi-candidate ties by `min_dist` reproduces `max=1.30` and `4` events `≥0.3` (aftershock cross-matches); breaking ties by `min_dt` matches every M≥5.5 within ≤6 s (`max=0.20`, `0` events `≥0.3`). |
| M ≥ 5.5 `|ΔDepth|` med / p90 / max | 6.0 / 23.5 / 36.0 km | **6.0 / 23.3 / 36.0 km** | **11.8 / 29.9 / 48.0 km** | Exact match on median & max (`us7000sicu`); `23.5` vs `23.26 km` is higher-index vs linear 90th-percentile interpolation. BMKG-DJA gaps are ~2× larger. |
| M ≥ 5.5 `ΔEpicentre` med / max | 7.1 / 35.3 km | **7.3 / 35.3 km** | **14.0 / 53.4 km** | `7.08 km` reproduces exactly under `min_dist` tie-breaking vs `7.32 km` under `min_dt`. |
| M ≥ 5.5 depth-class / shallow flips | 9/145 (6.2%) / 8 | **9/145 (6.2%) / 8** | **5/38 (13.2%) / 5** | Exact match on EMSC; BMKG-DJA flip rate is >2× higher. |
| M 4.5–5.4 matched / max `|ΔDepth|` | 92/100 / 76.6 km (`us6000t977`) | **97/100 (96 clean) / 77.0 km (`us6000pk4k`)** | 21/99 / 50.0 km (`us6000mv6r`) | Two exact causes: (1) `random.Random(20261204).sample` (stdlib, selects `us6000t977`) vs `pandas.sample(random_state=20261204)`; (2) `minmag=4.5` drops M 3.5–4.4 EMSC/BMKG counterparts (our sample drops from 97 to 84 matches at `minmag=4.5`). |

*Fixed/default depth check across both second agencies:* Fixed default depths (`10`, `33`, `35`, `58` km) affect **all three agencies** (USGS 22.8% M≥5.5 / 47.4% M4.5–5.4; EMSC 26.9% / 40.2%; BMKG-DJA 21.1% / 19.1%, with 89.5% of M≥5.5 BMKG-DJA depths rounded to whole kilometres and 9/63 explicitly tagged `operator assigned`). Thus fixed-depth reporting contributes materially to apparent cross-agency depth disagreements in both EMSC and BMKG.

---

## 3. SKY Audit — Verification Only (`sky/sky_audit.md`, `results/sky_verification_results.json`, 2026-12-04)

*All sky signals are candidates only. Killed candidates remain killed.*

### 3.1 Funnel Reconciliation & Blind Known-Planet Period Check (`sky/data/centroid_clean_candidates.csv` + live NEA TAP)

- **Exact reconciliation:** **57** rows, **57** unique TIC IDs, **57/57** `CENTROID-CLEAN`, **0 unreconciled rows**:
  - `40` `NOT IN ARCHIVE` + `12` `KNOWN PLANET (confirmed)` + `2` `TOI planet candidate` (PC) + `1` `TOI active planet candidate` (APC) + `2` `TOI false positive` (FP) = **57**.
- **Independent live NASA Exoplanet Archive TAP verification (2026-12-04, `results/sky_funnel_17_catalogued_period_check.csv`):**
  - All **12/12 confirmed known planets** match `pscomppars` periods within **`0.0005%`–`0.0707%`** (WASP-126 b `0.0005%` to TOI-159 b `0.0707%`), well inside `0.12%`.
  - All **17/17 catalogued periodic survivors** match `pscomppars`/`toi` periods within **`0.0005%`–`0.1159%`** (largest: TOI 322.01 at `0.1159%`).
  - Deliberate 8-planet control (`sky/data/control_known_planets.csv`): **8/8 PASS**, recomputed errors `0.0139%`–`0.0824%` (exact match, `0.0%` arithmetic discrepancy).
- **Upstream scan-count timing note:** Four cumulative scan totals appear across package documents (`1,341,692`, `1,360,507`, `1,401,329`, `1,421,778`) reflecting different processing checkpoints; none affect the 57-survivor funnel.

### 3.2 Kill-Gate Verification (`dec4-killgate-results.md`)

- **Hero candidate TIC 356584675 (KILLED — justified):**
  - **Verified arithmetic:** Bg-subtracted 3×3 depths (`6,838±144`, `7,206±157`, `7,248±162` ppm) → weighted mean **`7,078.76 ± 88.77 ppm`** (`7,079 ± 89`), sector deviations **`−1.672σ / +0.810σ / +1.045σ`**, pairwise s39–s65 **`1.892σ`** (raw SAP pairwise **`4.763σ`**; PDCSAP weighted mean **`7,053.77 ± 88.53 ppm`**).
  - **Verified from package CSV & live NEA TAP:** Gaia DR4 host clean (`RUWE = 0.9538`, no NSS, no vari, `R* = 1.775 R☉`, `M* = 1.1935 M☉`, `Teff = 6271.9 K`, `logg = 4.0134`, parallax S/N `570.4`). Fresh 2026-12-04 NEA TAP query confirms **0 hits** in `ps` and `toi` (positive controls PASS: WASP-97 b 8 rows, TOI 159.01 1 row).
  - **Verified independent physics (Seager & Mallén-Ornelas 2003):** Keplerian `a/R* = 4.773` (expected `b=0` duration **`4.60 h`**, or `3.70 h` at `P/2`) vs observed `T14 = 1.70 h`, `T23 = 0.60 h`, `k = 0.090` → **`b = 0.881`**, `(a/R*)_transit = 7.595`, implying stellar density **`4.03×`** the Gaia DR4 host (**`19.39×`** at `b = 0`), independently corroborating TRICERATOPS's `SEBx2P` false-positive kill (`FPP ≥ 0.918` in `42/42` runs).
- **Reserve candidate TIC 394340319 (KILLED — justified):**
  - **Verified arithmetic & DR4:** 4-sector PDCSAP weighted mean **`6,785.01 ± 59.34 ppm`** (`+2.81 / −1.80 / +0.46 / −1.16σ`), implied `Rp = 2.020 Rjup` at DR4 `R* = 2.5203 R☉`, expected `b=0` duration **`6.66 h`** vs observed `2.208 h` (`3×` mismatch), Gaia DR4 `nss_two_body_orbit = YES` and `RUWE` masked, 0 hits in live NEA TAP.
- **Explicitly not verifiable from package:**
  - Raw FITS/TESScut light-curve extractions and per-sector depth fits (`step2*.json`, `reserve_steps12.json` absent from package).
  - Multi-sector bootstrap difference-image centroids (`step3_results.json` absent; single-sector discovery centroids verified in CSV).
  - TRICERATOPS `.pkl` Monte Carlo outputs (`42/42` hero and `20/20` reserve runs absent from package; corroborated physically above).
  - Reserve NSS orbital elements (`P ≈ 461.5 d, e ≈ 0.19` not present in CSV, which stores only `YES`).
  - `vespa` FPP: **NOT DONE** (build/dependency failure disclosed in package).

### 3.3 Gaia DR4 Cross-Match Audit (`sky/data/gaia_dr4_crossmatch.csv` vs `docs/GAIA_DR4.md`)

- **Exact match across all headline counts:** **79/79** matched (`40` periodic + `39` single; median sep `0.32"`, max `4.09"`; the 40 `periodic` TICs match the 40 `NOT IN ARCHIVE` rows in `centroid_clean_candidates.csv` identically); **78/79** with GSP-Phot radius/Teff/mass (missing `TIC 341295670`); **8/79** with `RUWE > 1.4` *(minor rounding note: `TIC 363933313` is `3.0246` → `3.02`, printed as `3.03` in `docs/GAIA_DR4.md`)*; **28/79** with masked RUWE; **35/79** with `nss_two_body_orbit = YES`; **18/79** with `vari_best_class = ECL` (15 periodic, 3 single; **12** also NSS; other classes: 5 SOLARLIKE, 3 LPV, 1 SPB, 1 CP); **0/79** in `gaia_dr4_exoplanet_candidate`.
- **Figure generated:** `results/sky_verification_summary.png` / `.svg`.

---

## 4. Verdict: One-Page Audit Synthesis (2026-12-04)

Both audits evaluate the same empirical principle across two domains: a catalogue row is a time-stamped model solution, not a settled physical fact.

### EARTH Audit: Indonesian Seismicity (USGS vs EMSC & BMKG / ISC-DJA, 2024–2026)

- **(a) Non-specialist relying on the catalogue:** Expect a single agency's focal depth or location to move by roughly 6–14 km routinely and by 23–35 km in the worst 10% of M ≥ 5.5 earthquakes (USGS–EMSC median `|ΔDepth|` 6.0 km, p90 23.3 km; USGS–BMKG ISC-DJA clean median 11.8 km, p90 29.9 km; epicentre medians 7.3 km and 14.0 km), with **6.2% (9/145 vs EMSC) to 13.2% (5/38 vs BMKG-DJA)** of M ≥ 5.5 quakes flipping across the 70 km shallow/intermediate hazard boundary (including the Mww 7.8 `us7000srb1`, USGS 57.0 km shallow vs BMKG-DJA 105.0 km intermediate), so official tsunami and shaking advisories should be read alongside revisions rather than from a single first alert.
- **(b) Scientist using one catalogue as ground truth:** Treating any single seismic catalogue as unbiased ground truth introduces systematic depth, epicentre, and scale errors: 19%–47% of focal depths across USGS, EMSC, and BMKG-DJA sit on default fixed values (`10`, `33`, `35`, `58` km), cross-agency `|ΔMag|` is near zero only when magnitude types match (USGS `mww` vs EMSC `mw` median 0.00, max 0.20, n=121) but rises to median 0.64 when comparing USGS `mb` against BMKG `mB` (n=11), and matching across catalogues with a ±10 min window without a tight origin-time tie-breaker (`|Δt| ≤ 30 s`) cross-matches 4 M ≥ 5.5 events in EMSC (inflating max `|ΔMag|` from 0.20 to 1.30) and 4 events in ISC-DJA onto nearby mainshocks.
- **(c) Journalist quoting a single catalogue line:** Always quote the agency, magnitude type, and revision timestamp rather than an initial headline: for the 2 Dec 2026 Pariaman event, BMKG revised its own bulletin within hours from initial `M 5.5 / 55 km` (card labelled `Payakumbuh-Sumbar`) to official `M 5.2 / 74 km` (`+19.0 km`, `−0.3` magnitude), leaving a post-revision `37.3 km` depth gap and `37.1 km` epicentre gap against USGS reviewed `Mww 5.0 / 111.3 km` (both >90th-percentile outliers) while GFZ (`Mw 4.99 / 72.3 km`) and EMSC (`Mw 5.0 / 69.2 km`, shallow `<70 km`) span the 70 km boundary.

### SKY Audit: TESS Periodic Transit-Candidate Verification (57 Survivors, 79 Gaia DR4 Targets)

- **(a) Non-specialist relying on the catalogue:** Passing automated transit detection, light-curve vetting, centroid vetting, and an archive novelty check does not make a periodic dip a planet: 2 of the 57 centroid-clean survivors are already known TOI false positives (`TOI 1101.01`, `TOI 1993.01`), 35 of 79 uncatalogued survivors carry Gaia DR4 non-single-star binary orbits (and 18 carry Gaia `ECL` eclipsing-binary flags), and both top-ranked candidates (`TIC 356584675` and `TIC 394340319`) were killed at the probabilistic false-positive gate (`TRICERATOPS FPP ≥ 0.918` in 42/42 runs and `FPP = 1.0000` in 20/20 runs) and remain killed.
- **(b) Scientist using one catalogue as ground truth:** Cross-matching against a single archive or trusting single-instrument vetting misses both already-known objects and unresolved blends: the pipeline's blind recovery of 12/12 confirmed planets within `0.0005%`–`0.0707%` of live NASA Exoplanet Archive periods (17/17 catalogued survivors within `0.1159%`) validates period recovery, while independent Gaia DR4 stellar parameters (`R* = 1.775 R☉`, `M* = 1.1935 M☉`) mathematically force a `4.03×` stellar-density mismatch (`19.39×` at `b=0`, `a/R* = 4.773` vs `7.595`) on `TIC 356584675` and a `3×` duration mismatch (`2.21 h` vs `6.66 h`) plus NSS binary flag on `TIC 394340319`; meanwhile, auditing requires bundling raw run artifacts because the TRICERATOPS `.pkl` outputs, multi-sector light-curve extractions, and `vespa` (`NOT DONE`) cannot be re-executed from summary files alone.
- **(c) Journalist quoting a single catalogue line:** Report the 40 uncatalogued TESS signals strictly as unvetted *candidates* rather than discoveries, state exact reconciled funnel counts (`57 = 40 uncatalogued + 12 known planets + 2 TOI PC + 1 TOI APC + 2 TOI FP`, `0/79` in Gaia DR4's exoplanet-candidate table), and publish the kills alongside the survivors: the two fully vetted candidates failed false-positive validation despite clean 3-sector depth consistency (`7,079 ± 89 ppm`), on-target centroids, clean Gaia DR4 astrometry (`RUWE = 0.9538`), and zero archive hits as of 2026-12-04.

---

## 5. Completeness & Disclosure Ledger

- **Done & verified from primary data/APIs:** EARTH Tasks 1–5 (EMSC full 245-event audit, ISC-DJA direct BMKG 41-raw / 38-clean M≥5.5 + 22-raw / 21-clean M4.5–5.4 audit, Pariaman 6-agency primary-source verification, exact reconciliation with the independent EMSC audit) and SKY Tasks 1–3 (57-survivor funnel reconciliation, live NEA TAP period check for all 17 catalogued survivors, independent Seager & Mallén-Ornelas physics check of both kills, live NEA TAP zero-hit check, and exact 79-target Gaia DR4 verification).
- **Not done / not verifiable from package (explicitly disclosed):**
  - *BMKG 2024–2026 bulk catalogue download:* **Not done** (`repogempa.bmkg.go.id/eventcatalog` is gated by interactive email/institution/CSRF/image CAPTCHA; mitigated via pre-registered EMSC full-245 fallback plus direct official BMKG `DJA` origins from ISC FDSN QuakeML for 38 clean M≥5.5 events—including 26/27 = 96.3% of clean 2024 M≥5.5—and 21 clean M4.5–5.4 events, plus 19 BMKG-authored EMSC M4.5–5.4 rows).
  - *SKY raw light-curve/TPF extractions, 3-sector bootstrap centroids, TRICERATOPS `.pkl` runs, and reserve NSS orbital elements (`P=461.5 d, e=0.19`):* **Not verifiable from package** (summary reports and CSVs verified for arithmetic and physical consistency; raw `.pkl`/JSON/FITS files not bundled).
  - *SKY `vespa` FPP:* **Not done** (environment/build failure disclosed in package; no value estimated).
