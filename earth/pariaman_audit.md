# Primary-Source Audit: 2 December 2026 Pariaman, West Sumatra Earthquake

*Independently re-derived from primary agency APIs and official bulletins on 2026-12-04.*

## 1. Multi-Agency Primary Solutions

| Agency & Status | Event / Bulletin ID | Origin Time (UTC) | Magnitude (Type) | Depth (km) | Epicentre | Depth vs USGS (km) | Epicentre vs USGS (km) | Depth Class (<70 / 70–300) |
|---|---|---|---|---:|---:|---:|---:|---|
| **USGS (reviewed)** | `us6000uf1n` | `13:17:48.163` | **Mww 5.0** (±0.098) | **111.281** (±6.303) | `0.6007°S, 99.9295°E` (21 km W of Pariaman) | 0.0 | 0.0 | Intermediate |
| **BMKG (initial bulletin)** | `20261202202011` (card, rel. 20:20:11 WIB) | `13:17:44` (20:17:44 WIB) | M 5.5 | 55.0 | `0.76°S, 99.71°E` (card: *49 km BaratDaya PAYAKUMBUH-SUMBAR*) | −56.3 | 30.2 | Shallow |
| **BMKG (revised update, official)** | `20261202202011` (*Siaran Pers* body) | `13:17:44` (20:17:44 WIB) | **M 5.2** | **74.0** | `0.81°S, 99.67°E` (55 km SW of Pariaman, at sea) | **−37.3** | **37.1** | Intermediate |
| **GFZ GEOFON (reviewed FDSN)** | `gfz2026xvtx` | `13:17:44.28` | **Mw 4.99** (ISC: `mb 5.46`) | **72.3** | `0.689°S, 99.862°E` | −39.0 | 12.4 | Intermediate |
| **EMSC (`EMSC-RTS`)** | `20261202_0000180` (upd. 14:24:17Z) | `13:17:43.79` | **Mw 5.0** | **69.2** | `0.6817°S, 99.8925°E` | −42.1 | 9.9 | **Shallow (<70)** |
| **Geoscience Australia (`AUST`, via ISC)** | ISC `origid=640425622` | `13:17:46.69` | `Mwp 5.24` / `mb 5.35` / `MLv 5.45` | 95.2 | `0.6133°S, 99.8614°E` | −16.1 | 7.7 | Intermediate |
| **MOS (via ISC)** | ISC `origid=640424877` | `13:17:45.10` | `MB 5.6` | 80.0 | `0.54°S, 99.95°E` | −31.3 | 7.1 | Intermediate |

*Primary sources verified 2026-12-04:*
- USGS GeoJSON API (`https://earthquake.usgs.gov/fdsnws/event/1/query?eventid=us6000uf1n&format=geojson`) and `earth/data/usgs_indonesia_m45_2024-2026.csv` (updated `2026-12-03T16:59:20Z`, horizontal error `±9.64 km`).
- BMKG official page (`https://www.bmkg.go.id/gempabumi/20261202202011`), signed by Dr. Wijayanto, S.T., M.Sc. (Director of Earthquake & Tsunami, BMKG).
- GFZ GEOFON FDSN (`https://geofon.gfz-potsdam.de/fdsnws/event/1/query`), EMSC FDSN (`https://www.seismicportal.eu/fdsnws/event/1/query`), and ISC FDSN QuakeML (`http://www.isc.ac.uk/fdsnws/event/1/query?includeallorigins=true`).

## 2. Line-by-Line Verification & Corrections to `pariaman-case.md`

- **Confirmed:**
  - Event origin time: `20:17:44 WIB` (BMKG) / `13:17:48.163 UTC` (USGS).
  - USGS reviewed solution: `Mww 5.0 ± 0.098`, depth `111.281 ± 6.303 km`, `0.6007°S, 99.9295°E`, `21 km W of Pariaman, Indonesia`.
  - BMKG same-day self-revision: `M 5.5 / 55 km / 0.76°S, 99.71°E` → `M 5.2 / 74 km / 0.81°S, 99.67°E` (`+19.0 km` depth, `−0.3` magnitude, `7.12 km` epicentre shift).
  - Headline post-revision gaps: magnitude gap `0.2` (`Mww 5.0` vs BMKG `M 5.2`) and depth gap `37.3 km` (`111.281` vs `74.0 km`), down from initial `0.5` and `56.3 km`.
  - BMKG tectonic & hazard notes: intermediate-depth intraslab oblique-thrust event in the subducting Indo-Australian plate; `TIDAK BERPOTENSI TSUNAMI`; felt **IV MMI** in Padang Pariaman, Pasaman, Padang Panjang, Bukittinggi, Padang (and **III MMI** in Kepulauan Mentawai, Mukomuko, Kerinci); no aftershocks detected by `20:35 WIB`.
- **Corrected (3 items):**
  1. **GFZ primary solution:** `pariaman-case.md` carried an unverified aggregator read (`M 5.5 / 58.9 km`). Primary GFZ GEOFON FDSN reports **`Mw 4.99` (`mb 5.46` in ISC) at `72.3 km`** (`0.689°S, 99.862°E`), closely aligning with BMKG's revised `74 km` and EMSC's `69.2 km` rather than `58.9 km`.
  2. **Post-revision epicentre separation:** Exact haversine distance between USGS (`-0.6007°, 99.9295°`) and BMKG revised (`-0.81°, 99.67°`) is **`37.1 km`** (`37.069 km`), not `~34 km`. Between USGS and BMKG initial (`-0.76°, 99.71°`) was `30.2 km` — BMKG's revision moved its epicentre `7.1 km` further southwest from USGS.
  3. **BMKG initial card place label:** The live BMKG page title and initial parameter card read **`49 km BaratDaya PAYAKUMBUH-SUMBAR`** (not `49 km SW of Pariaman`), whereas the press release (`Siaran Pers`) headline and revised body correctly place it off Padang Pariaman (`55 km barat daya Pariaman`).

## 3. Typical or Outlier?

- **Depth gap (`37.3 km` post-revision):** **Outlier (>90th percentile).** Exceeds the USGS–EMSC M≥5.5 p90 (`23.3 km`) and maximum (`36.0 km`), exceeds the USGS–BMKG (`ISC-DJA`) M≥5.5 clean p90 (`29.9 km`), and exceeds the USGS–EMSC M4.5–5.4 clean p90 (`31.8 km`), sitting near the USGS–BMKG M4.5–5.4 p90 (`40.2 km`).
- **Epicentre gap (`37.1 km` post-revision):** **Outlier (>90th percentile)** against both USGS–EMSC M≥5.5 (`p90 = 14.2 km`, `max = 35.3 km`) and USGS–BMKG M≥5.5 (`p90 = 34.5 km`).
- **Magnitude gap (`0.2` units post-revision):** **Typical** for USGS `mww` vs BMKG `M` (median `0.20`, p90 `0.60`), and at the upper bound of USGS–EMSC `mww`/`mw` (`max = 0.20`).
- **Classification flip:** After BMKG's same-day revision (`55 km → 74 km`), BMKG and USGS agree on **intermediate** depth (70–300 km), though EMSC (`69.2 km`) still places the exact same earthquake on the **shallow (<70 km)** side of the boundary.
