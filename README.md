# Two-Catalogues Audit

Independent, pre-registered cross-catalogue audit of two scientific catalogues:

1. **`earth/` — Indonesian Seismicity Cross-Agency Audit (2024–2026):**
   Systematic comparison of USGS ComCat events in the Indonesian region (2,977 events, M ≥ 4.5, 2024-01-01 to 2026-12-02) against independent seismic agencies under a fixed matching rule (±10 minutes, ≤100 km epicentral distance): all 145 events with M ≥ 5.5 plus a pre-registered random sample of 100 M 4.5–5.4 events (`seed = 20261204`). Includes an independent primary-source re-derivation of the 2 December 2026 Pariaman, West Sumatra earthquake (`us6000uf1n` / BMKG `20261202202011`) and a comparison against an independent USGS–EMSC audit.

2. **`sky/` — TESS Periodic Transit-Candidate Funnel & Kill-Gate Verification:**
   Independent arithmetic and internal-consistency audit of a TESS transit-vetting pipeline's 57 centroid-clean periodic survivors, blind known-planet recoveries, Gaia DR4 cross-match summary (79 targets), and TRICERATOPS false-positive probability kill verdicts for candidates TIC 356584675 and TIC 394340319. Verification only; killed candidates remain killed.

## Repository Layout

- `RESULTS.md` — Living record of verified numbers (with sources and dates) and the one-page audit verdict.
- `HANDOFF.md` — Current audit state, headline figures, file manifest, blockers, and next step.
- `earth/` — Seismic audit scripts, matched catalogues, and Pariaman primary-source audit.
- `sky/` — Exoplanet-candidate verification scripts and reconciliation tables.
- `results/` — Derived summary tables (CSV) and publication-ready charts (PNG/SVG).
