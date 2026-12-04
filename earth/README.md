# EARTH — Indonesian Seismicity Cross-Agency Audit

Pre-registered protocol:
- **Sample:** All 145 USGS events with M ≥ 5.5 plus a random sample of 100 events from the remaining 2,832 M 4.5–5.49 events (`seed = 20261204`).
- **Matching rule (fixed):** Origin time difference |Δt| ≤ 10 minutes (600 s) and epicentral haversine distance ≤ 100 km. Never widened.
- **Metrics:** Δmagnitude (stratified by magnitude type), Δdepth (km), Δepicentre (km) — medians, 90th percentiles, maxima, worst 5 events, depth-class flips (shallow <70 / intermediate 70–300 / deep >300 km), and shallow-call (≤70 km) flips.
- **Worked case:** Independent primary-source re-derivation of the 2 Dec 2026 Pariaman earthquake (`us6000uf1n` vs BMKG `20261202202011`).
