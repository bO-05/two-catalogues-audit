# Handoff — Two-Catalogues Audit

- **Repository:** Public repository `two-catalogues-audit`, branch `main`.
- **Last updated:** 2026-12-04 UTC.
- **Current state:** Task 1 (repository initialization & BMKG bulk-access probe) complete.

## Headline Numbers (Verified So Far)

- **USGS Indonesian catalogue (`usgs_indonesia_m45_2024-2026.csv`):** 2,977 events (2024-01-01 to 2026-12-02; lat −10.98° to +6.00°, lon 95.03° to 140.77°).
  - M ≥ 5.5: **145** events (124 `mww`, 21 `mb`).
  - M 4.5–5.49: **2,832** events (total across all 2,977: 2,585 `mb`, 390 `mww`, 2 `mwb`).
- **BMKG bulk-access status:** Automated bulk download of 2024–2026 BMKG historical catalogue is blocked by CAPTCHA on `repogempa.bmkg.go.id/eventcatalog`; recent feeds cover only 15–30 events. Official BMKG (`DJA`) origins are available via ISC FDSN QuakeML (`includeallorigins=true`) for ingested periods, and individual BMKG event pages (e.g., `20261202202011`) are reachable.

## Files Created

- `README.md`
- `RESULTS.md`
- `HANDOFF.md`
- `earth/README.md`
- `sky/README.md`
- `results/.gitkeep`

## Blockers / Constraints

- BMKG historical bulk catalogue (`repogempa.bmkg.go.id`) is CAPTCHA-gated → applying pre-registered fallback: EMSC for full 245 events + direct BMKG audit on a pre-registered 20-event subsample (and all ISC `DJA` matches) of the 145 M ≥ 5.5 events.

## Exact Next Step

1. Run **EARTH Tasks 1–3**: download EMSC catalogue for the Indonesia bounding box (2024–2026), query ISC FDSN (`includeallorigins=true`) for BMKG (`DJA`) origins across the 145 M ≥ 5.5 events + direct BMKG feeds/pages for the pre-registered 20-event subsample, match strictly within ±10 minutes and ≤100 km, compute Δmagnitude (stratified by magnitude type), Δdepth, Δepicentre, worst-5 events, and depth-class / shallow-call flips, write CSVs + charts under `results/`, and push.
