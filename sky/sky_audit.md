# SKY Audit — Funnel, Kill-Gate, and Gaia DR4 Independent Verification

*Verification-only audit executed 2026-12-04. All signals are referred to strictly as candidates; killed candidates remain killed.*

## 1. Funnel Audit (`sky/data/centroid_clean_candidates.csv` + live NASA Exoplanet Archive TAP)

- **Exact reconciliation:** **57** rows, **57** unique TIC IDs, **57/57** `CENTROID-CLEAN`.
- **Category breakdown (`catalog_status_2026_12_01`):**
  - `NOT IN ARCHIVE` (uncatalogued): **40**
  - `KNOWN PLANET (confirmed)`: **12**
  - `TOI planet candidate` (PC): **2**
  - `TOI active planet candidate` (APC): **1**
  - `TOI false positive` (FP): **2**
  - **Total:** `40 + 12 + 2 + 1 + 2 = 57` (**0 unreconciled rows**).
- **Independent period-match verification against live NASA Exoplanet Archive TAP (`pscomppars` & `toi`, 2026-12-04; `results/sky_funnel_17_catalogued_period_check.csv`):**
  - All **12/12 confirmed known planets** match `pscomppars` periods within **`0.0005%` to `0.0707%`** (WASP-126 b `0.0005%`, TOI-905 b `0.0025%`, TOI-6564 b `0.0026%`, WASP-62 b `0.0031%`, WASP-97 b `0.0032%`, MASCARA-4 b `0.0097%`, TOI-1107 b `0.0124%`, TOI-3321 b `0.0126%`, HD 2685 b `0.0192%`, TOI-2236 b `0.0293%`, WASP-100 b `0.0303%`, TOI-159 b `0.0707%`) — **100% well within 0.12%**.
  - All **5/5 TOI-only matches** (2 PC, 1 APC, 2 FP) match `toi` periods within **`0.0154%` to `0.1159%`** (largest: TOI 322.01 at `0.1159%`), confirming that **17/17 catalogued periodic survivors** match within **0.12%**.
  - Deliberate 8-planet control (`sky/data/control_known_planets.csv`): **8/8 PASS**, period errors recomputed to exact match (`0.0139%`–`0.0824%`, max arithmetic diff `0.0%`).
- **Note on upstream scan headcount:** Four scan-progress totals appear across package documents written at different checkpoints (`1,341,692` in `evidence-pack/README.md`, `1,360,507` checkpoint-262 in `dec4-killgate-results.md`, `1,401,329` in the audit brief, `1,421,778` checkpoint-266 in `dec4-verdicts.md`). These reflect progressive shard completion and do not affect the 57-survivor accounting.

## 2. Kill-Gate Internal Consistency & Verdict (`dec4-killgate-results.md`)

### 2.1 Hero Candidate TIC 356584675

| Check | Reported in Package | Independent Audit Result | Verification Status |
|---|---|---|---|
| Bg-subtracted 3×3 depths (s39/64/65) | 6,838±144 / 7,206±157 / 7,248±162 ppm | Raw FITS/TPF extraction absent; arithmetic from reported values verified | Extraction: **not verifiable from package**; arithmetic: **VERIFIED** |
| Weighted mean & sector σ | 7,079 ± 89 ppm; −1.67 / +0.81 / +1.04σ; s39–s65 1.9σ | **7,078.76 ± 88.77 ppm**; **−1.672 / +0.810 / +1.045σ** (`χ²=4.54`, dof=2); s39–s65 **1.892σ** | **VERIFIED** (exact) |
| Raw SAP spread (s39 vs s65) | 6,625±133 vs 5,623±163 (4.8σ) | **4.763σ** | **VERIFIED** (exact) |
| PDCSAP weighted mean (s39/64/65) | 7,053 ppm (6,808±130 / 7,216±169 / 7,319±173) | **7,053.77 ± 88.53 ppm** (−1.89 / +0.96 / +1.53σ) | **VERIFIED** |
| Per-sector centroids (s39/64/65) | 0.223 px (1.78σ) / 0.355 px (1.45σ) / 0.145 px (0.86σ) | Discovery s39 in CSV is `0.324 px / 1.41σ` (`CENTROID-CLEAN`); 3-sector bootstrap JSON absent | 3-sector bootstrap: **not verifiable from package**; discovery CSV: **VERIFIED** |
| Gaia DR4 host clean | RUWE 0.95, no NSS, no vari, R* 1.775 R☉, Teff 6272 K, M* 1.1935 M☉ | CSV row `5200308816742436992`: RUWE **0.9538**, NSS empty, vari empty, R* **1.775 R☉**, Teff **6271.9 K**, M* **1.1935 M☉**, logg **4.0134**, plx S/N **570.4** | **VERIFIED** (from package CSV) |
| Fresh catalogue check (2026-12-04) | 0 hits in NEA `ps`, `toi`, ExoFOP | Live NEA TAP (2026-12-04): **0 rows** in `ps`, **0 rows** in `toi` (controls TIC 230982885 = 8 rows, TIC 394657039 = 1 row PASS) | **VERIFIED** (independently via live NEA TAP) |
| Independent duration-vs-density physics | Keplerian `a/R* = 4.77`; Seager `b ≈ 0.88`, `a/R* ≈ 7.6`; density `~4×` (`~19×` at `b=0`); P/2 dur `~3.5 h ≫ 1.7 h` | Exact Seager & Mallén-Ornelas (2003) from DR4 params + `T14=1.70 h`, `T23=0.60 h`, `k=0.090`: **`a/R* = 4.773`**, **`b = 0.881`**, **`(a/R*)_tr = 7.595`**, density ratio **`4.03×`** (**`19.39×`** at `b=0`), expected `b=0` dur **`4.60 h`** (`3.70 h` at `P/2`) | **VERIFIED** (exact independent physics) |
| TRICERATOPS 42/42 runs (configs A/C/D) | FPP ≥ 0.918 in 42/42 runs (means 0.9998 / 0.9959 / 1.0000); dominant `SEBx2P` | `.pkl` run files (`/tmp/mscheck/tri_runs_*.pkl`) are not in the package | **Not verifiable from package** (physically corroborated by exact density mismatch above) |
| `vespa` FPP | NOT DONE (build/numpy incompatibility) | Confirmed not run; no number claimed | **NOT DONE** (disclosed) |

### 2.2 Reserve Candidate TIC 394340319

| Check | Reported in Package | Independent Audit Result | Verification Status |
|---|---|---|---|
| 4-sector PDCSAP weighted mean (s28/39/66/68) | 6,785 ± 59 ppm (−1.78σ…+2.80σ) | **6,785.01 ± 59.34 ppm** (`+2.81 / −1.80 / +0.46 / −1.16σ`, `χ²=12.66`, dof=3) | Arithmetic: **VERIFIED**; raw LC extraction: **not verifiable from package** |
| Implied `Rp` (if planet, DR4 `R* = 2.5203 R☉`) | ≈ 2.02 Rjup | **`2.020 Rjup`**; expected `b=0` duration **`6.66 h`** vs observed `2.208 h` (3× mismatch) | **VERIFIED** (exact) |
| Gaia DR4 host flags | `nss_two_body_orbit = YES` (`P ≈ 461.5 d, e ≈ 0.19`), RUWE masked | CSV confirms `nss_two_body_orbit = YES`, `ruwe` masked, `R* = 2.5203 R☉`, `M* = 1.3031 M☉`, `Teff = 6088.7 K`, `logg = 3.7466`. Specific `P=461.5 d, e=0.19` not in CSV. | CSV flags: **VERIFIED**; NSS period/eccentricity: **not verifiable from package** |
| TRICERATOPS 20/20 runs | FPP = 1.0000 in 20/20 runs (`SEBx2P`) | `res_tri_runs.pkl` not in package | **Not verifiable from package** (corroborated by 3× duration mismatch + NSS flag + 2.02 Rjup size) |
| Fresh catalogue check (2026-12-04) | 0 hits | Live NEA TAP: **0 rows** in `ps` and `toi` | **VERIFIED** |

### 2.3 Plain Verdict on Both Kills

**Both kills are justified on the evidence in the package, and both candidates remain KILLED.** No error was found in the kill arithmetic or physical reasoning. Even though the raw TRICERATOPS `.pkl` run files and per-sector light-curve extractions are not bundled in the package (and are explicitly marked "not verifiable from package" above), the Gaia DR4 stellar parameters present in the package CSV independently force a **4.03× stellar-density mismatch** (`19.39×` at `b = 0`) for TIC 356584675 and a **3× duration mismatch** (`2.21 h` observed vs `6.66 h` expected central transit) plus an astrometric binary flag (`nss_two_body_orbit = YES`) and `2.02 Rjup` implied companion radius for TIC 394340319 — fully corroborating the `SEBx2P` false-positive kills.

## 3. Gaia DR4 Cross-Match Audit (`sky/data/gaia_dr4_crossmatch.csv` vs `docs/GAIA_DR4.md`)

- **79 / 79 matched** (`40` periodic + `39` single; median sep `0.32"`, max `4.09"`). The 40 `periodic` TIC IDs match the 40 `NOT IN ARCHIVE` rows in `centroid_clean_candidates.csv` **100% identically**.
- **78 / 79** have GSP-Phot `radius`, `Teff`, and `mass` (missing: `TIC 341295670`).
- **8 / 79** have `RUWE > 1.4` (`304071827`: 11.69, `456609929`: 8.18, `235013992`: 3.98, `363933313`: **3.02** [`3.0246`, printed as `3.03` in `docs/GAIA_DR4.md` — minor 0.01 rounding discrepancy], `375879953`: 2.46, `407584737`: 2.25, `374860590`: 1.89, `266851670`: 1.42).
- **28 / 79** have masked/missing `RUWE`; **1 / 79** (`TIC 344800831`) has negative parallax (`−0.164 mas`, S/N `−0.5`).
- **35 / 79** have `nss_two_body_orbit = YES`.
- **18 / 79** have `vari_best_class = ECL` (**15** periodic, **3** single); **12 / 79** have **both `ECL` and `NSS`**. Other classes: `SOLARLIKE` 5, `LPV` 3, `SPB` 1, `CP` 1 (51 unlabelled).
- **0 / 79** appear in `gaia_dr4_exoplanet_candidate`.
- **Conclusion:** Every headline count in `docs/GAIA_DR4.md` is **EXACTLY VERIFIED** (with one 0.01 rounding note on TIC 363933313 RUWE `3.0246` vs `3.03`).
