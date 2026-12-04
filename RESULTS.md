# Results — Two-Catalogues Audit

*Living scientific record. Every reported number carries its source and verification date.*

## Status Summary (2026-12-04)

- **Repository initialized:** `two-catalogues-audit` (`main`).
- **BMKG bulk-access probe completed (2026-12-04):**
  - `https://repogempa.bmkg.go.id/eventcatalog` (BMKG Earthquake Repository) requires interactive form submission with email, institution, CSRF token, and image CAPTCHA (`reload-captcha`); programmatic bulk retrieval for 2024–2026 is not possible without bypassing CAPTCHA.
  - `https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json` and `https://bmkg-content-inatews.storage.googleapis.com/live30event.xml` expose only the most recent 15–30 events.
  - `https://www.bmkg.go.id/gempabumi/gempabumi-m5` and `gempabumi-realtime` cover only recent weeks/days (Nov–Dec 2026).
  - `http://www.isc.ac.uk/fdsnws/event/1/query` (`includeallorigins=true`, QuakeML) distributes official BMKG (`DJA`) bulletins where ingested (2024 and parts of 2026), and individual BMKG event pages (`https://www.bmkg.go.id/gempabumi/<timestamp>`) are directly accessible for recent significant earthquakes.
  - Per the pre-registered fallback protocol, EMSC (`https://www.seismicportal.eu/fdsnws/event/1/query`) will serve as the second agency for the full 245-event audit, supplemented by a direct BMKG audit (`DJA` bulletins via ISC + direct BMKG pages) covering a pre-registered 20-event subsample (and all available `DJA` matches) of the 145 M ≥ 5.5 events.

## EARTH Audit (In Progress)

*Pending execution of Tasks 1–5.*

## SKY Audit (In Progress)

*Pending execution of Tasks 1–3.*

## Verdict

*To be completed once both audits are verified.*
