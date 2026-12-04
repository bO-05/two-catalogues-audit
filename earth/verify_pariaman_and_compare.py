"""
EARTH Tasks 4 & 5:
- Task 4: Independent primary-source re-derivation of the 2 Dec 2026 Pariaman,
  West Sumatra earthquake (USGS us6000uf1n, BMKG 20261202202011, GFZ GEOFON,
  EMSC, and ISC QuakeML), verifying or correcting every figure in pariaman-case.md.
- Task 5: Quantitative reconciliation against the independent USGS-vs-EMSC audit
  (seismic-emsc-audit-muse-20261204.md), including minmag/tie-breaking sensitivity,
  random-100 draw verification, and fixed/default depth comparison across USGS,
  EMSC, and BMKG (ISC-DJA).
"""

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT.parent / "results"


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def fetch_pariaman_primary():
    out = {}

    # 1. USGS primary GeoJSON API
    r_usgs = requests.get(
        "https://earthquake.usgs.gov/fdsnws/event/1/query",
        params={"eventid": "us6000uf1n", "format": "geojson"},
        timeout=20,
    )
    r_usgs.raise_for_status()
    uj = r_usgs.json()
    up = uj["properties"]
    ug = uj["geometry"]["coordinates"]  # [lon, lat, depth_km]
    origin_props = {}
    for prod in up.get("products", {}).get("origin", []):
        if prod.get("source") == "us":
            origin_props = prod.get("properties", {})
            break
    out["usgs_api"] = {
        "id": uj.get("id"),
        "time_utc": pd.to_datetime(up["time"], unit="ms", utc=True).isoformat(),
        "updated_utc": pd.to_datetime(up["updated"], unit="ms", utc=True).isoformat(),
        "status": up.get("status"),
        "mag": up.get("mag"),
        "magType": up.get("magType"),
        "magError": origin_props.get("magnitude-error"),
        "place": up.get("place"),
        "lat": ug[1],
        "lon": ug[0],
        "depth_km": ug[2],
        "depthError_km": origin_props.get("vertical-error"),
        "horizontalError_km": origin_props.get("horizontal-error"),
        "mmi": up.get("mmi"),
        "tsunami": up.get("tsunami"),
    }

    # Check CSV row for us6000uf1n
    u_csv = pd.read_csv(DATA_DIR / "usgs_indonesia_m45_2024-2026.csv")
    u_row = u_csv[u_csv["id"] == "us6000uf1n"]
    out["usgs_csv_present"] = len(u_row) == 1
    if len(u_row) == 1:
        r0 = u_row.iloc[0]
        out["usgs_csv"] = {
            "time": r0["time"],
            "lat": float(r0["latitude"]),
            "lon": float(r0["longitude"]),
            "depth_km": float(r0["depth"]),
            "depthError_km": float(r0["depthError"]) if pd.notna(r0["depthError"]) else None,
            "mag": float(r0["mag"]),
            "magType": str(r0["magType"]),
            "magError": float(r0["magError"]) if pd.notna(r0["magError"]) else None,
            "horizontalError_km": float(r0["horizontalError"]) if pd.notna(r0["horizontalError"]) else None,
            "status": str(r0["status"]),
            "place": str(r0["place"]),
        }

    # 2. BMKG official event page
    r_bmkg = requests.get("https://www.bmkg.go.id/gempabumi/20261202202011", timeout=20)
    r_bmkg.raise_for_status()
    html = r_bmkg.text
    title_m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""
    body_txt = re.sub(r"<script[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    body_txt = re.sub(r"<style[^>]*>.*?</style>", " ", body_txt, flags=re.S | re.I)
    body_txt = re.sub(r"<[^>]+>", "\n", body_txt)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in body_txt.splitlines()]
    lines = [ln for ln in lines if ln]
    # Locate main article lines around "2 Desember 2026" or "Pariaman"
    article_lines = []
    capture = False
    for ln in lines:
        if "Gempa Bumi" in ln or "PADANG PARIAMAN" in ln or "2 Desember 2026" in ln:
            capture = True
        if capture:
            article_lines.append(ln)
            if len(article_lines) > 85:
                break
    out["bmkg_page"] = {
        "url": "https://www.bmkg.go.id/gempabumi/20261202202011",
        "http_status": r_bmkg.status_code,
        "title": title,
        "extracted_lines": article_lines,
    }

    # 3. EMSC primary FDSN
    r_emsc = requests.get(
        "https://www.seismicportal.eu/fdsnws/event/1/query",
        params={
            "start": "2026-12-02T13:10:00",
            "end": "2026-12-02T13:25:00",
            "minlat": -2.5,
            "maxlat": 1.0,
            "minlon": 98.0,
            "maxlon": 101.5,
            "format": "json",
        },
        timeout=20,
    )
    out["emsc_api"] = r_emsc.json().get("features", []) if r_emsc.status_code == 200 else []

    # 4. GFZ GEOFON primary FDSN
    r_gfz = requests.get(
        "https://geofon.gfz-potsdam.de/fdsnws/event/1/query",
        params={
            "starttime": "2026-12-02T13:10:00",
            "endtime": "2026-12-02T13:25:00",
            "minlat": -2.5,
            "maxlat": 1.0,
            "minlon": 98.0,
            "maxlon": 101.5,
            "format": "text",
        },
        timeout=20,
    )
    out["gfz_api"] = {
        "status": r_gfz.status_code,
        "text": r_gfz.text.strip(),
    }

    # 5. ISC QuakeML all origins for Pariaman
    r_isc = requests.get(
        "http://www.isc.ac.uk/fdsnws/event/1/query",
        params={
            "starttime": "2026-12-02T13:10:00",
            "endtime": "2026-12-02T13:25:00",
            "minlat": -2.5,
            "maxlat": 1.0,
            "minlon": 98.0,
            "maxlon": 101.5,
            "includeallorigins": "true",
            "includeallmagnitudes": "true",
            "format": "xml",
        },
        timeout=20,
    )
    isc_origins = []
    if r_isc.status_code == 200 and r_isc.text.strip().startswith("<"):
        root = ET.fromstring(r_isc.text)
        for ev in root.iter():
            if ev.tag.endswith("event"):
                mags_by_oid = {}
                for m in ev:
                    if m.tag.endswith("magnitude"):
                        oid = ""
                        mtype = ""
                        mval = None
                        mauth = ""
                        for c in m:
                            if c.tag.endswith("originID"):
                                oid = c.text or ""
                            elif c.tag.endswith("type"):
                                mtype = c.text or ""
                            elif c.tag.endswith("mag"):
                                for cc in c:
                                    if cc.tag.endswith("value"):
                                        mval = float(cc.text)
                            elif c.tag.endswith("creationInfo"):
                                for cc in c:
                                    if cc.tag.endswith("author") or cc.tag.endswith("agencyID"):
                                        mauth = cc.text or mauth
                        mags_by_oid.setdefault(oid, []).append(f"{mtype}={mval}({mauth})")
                for o in ev:
                    if o.tag.endswith("origin"):
                        oid = o.attrib.get("publicID", "")
                        rec = {"originID": oid, "mags": "; ".join(mags_by_oid.get(oid, []))}
                        for c in o:
                            if c.tag.endswith("time"):
                                for cc in c:
                                    if cc.tag.endswith("value"):
                                        rec["time"] = cc.text
                            elif c.tag.endswith("latitude"):
                                for cc in c:
                                    if cc.tag.endswith("value"):
                                        rec["lat"] = float(cc.text)
                            elif c.tag.endswith("longitude"):
                                for cc in c:
                                    if cc.tag.endswith("value"):
                                        rec["lon"] = float(cc.text)
                            elif c.tag.endswith("depth"):
                                for cc in c:
                                    if cc.tag.endswith("value"):
                                        rec["depth_km"] = float(cc.text) / 1000.0
                            elif c.tag.endswith("creationInfo"):
                                for cc in c:
                                    if cc.tag.endswith("author") or cc.tag.endswith("agencyID"):
                                        rec["author"] = cc.text
                        isc_origins.append(rec)
    out["isc_origins"] = isc_origins

    # Exact Pariaman geometry calculations
    u_lat, u_lon, u_dep = out["usgs_api"]["lat"], out["usgs_api"]["lon"], out["usgs_api"]["depth_km"]
    # BMKG initial: 0.76 S, 99.71 E, 55 km, M 5.5
    # BMKG revised: 0.81 S, 99.67 E, 74 km, M 5.2
    out["pariaman_deltas"] = {
        "usgs_vs_bmkg_initial_depth_km": round(u_dep - 55.0, 3),
        "usgs_vs_bmkg_revised_depth_km": round(u_dep - 74.0, 3),
        "bmkg_self_revision_depth_km": round(74.0 - 55.0, 3),
        "usgs_vs_bmkg_initial_epicentre_km": round(haversine_km(u_lat, u_lon, -0.76, 99.71), 3),
        "usgs_vs_bmkg_revised_epicentre_km": round(haversine_km(u_lat, u_lon, -0.81, 99.67), 3),
        "bmkg_self_revision_epicentre_km": round(haversine_km(-0.76, 99.71, -0.81, 99.67), 3),
        "usgs_vs_bmkg_initial_mag": round(5.5 - out["usgs_api"]["mag"], 3),
        "usgs_vs_bmkg_revised_mag": round(5.2 - out["usgs_api"]["mag"], 3),
    }

    (RESULTS_DIR / "pariaman_primary_verification.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out


def reconcile_against_independent_emsc_audit():
    """
    Reproduce the exact variations between our EMSC audit and the reference
    independent USGS-vs-EMSC audit (minmag=4.5 box, tie-breaking, quantile method,
    and random-100 draw).
    """
    u_all = pd.read_csv(DATA_DIR / "usgs_indonesia_m45_2024-2026.csv")
    u_245 = pd.read_csv(DATA_DIR / "usgs_preregistered_245.csv")
    e_full = pd.read_csv(DATA_DIR / "emsc_indonesia_2024_2026.csv")

    # 1. Check EMSC event count in strict USGS box (-11..6, 95..141) with minmag>=4.5
    e_box45 = e_full[
        (e_full["mag"] >= 4.5)
        & (e_full["latitude"] >= -11.0) & (e_full["latitude"] <= 6.0)
        & (e_full["longitude"] >= 95.0) & (e_full["longitude"] <= 141.0)
    ].copy()

    # 2. Test matching M>=5.5 under different tie-breakers / minmag>=4.5 to explain dMag max 1.30 & p90 23.5
    m55 = u_245[u_245["stratum"] == "M>=5.5"].copy()
    m55_ts = pd.to_datetime(m55["time"], utc=True).map(lambda x: x.timestamp()).values
    e45_ts = pd.to_datetime(e_box45["time"], utc=True).map(lambda x: x.timestamp()).values

    results = {
        "emsc_full_minmag35_padded_count": int(len(e_full)),
        "emsc_strict_box_minmag45_count": int(len(e_box45)),
    }

    for tie_mode in ["min_dt", "min_dist", "first_in_list"]:
        dmags, ddeps, depis = [], [], []
        for idx_row, (_, r) in enumerate(m55.iterrows()):
            t0 = m55_ts[idx_row]
            cand_idx = np.where(np.abs(e45_ts - t0) <= 600.0)[0]
            cands = []
            for j in cand_idx:
                er = e_box45.iloc[j]
                dist = haversine_km(r["latitude"], r["longitude"], er["latitude"], er["longitude"])
                if dist <= 100.0:
                    cands.append((abs(e45_ts[j] - t0), dist, j))
            if not cands:
                continue
            if tie_mode == "min_dt":
                cands.sort(key=lambda x: (x[0], x[1]))
            elif tie_mode == "min_dist":
                cands.sort(key=lambda x: (x[1], x[0]))
            # first_in_list keeps chronological EMSC order
            best = e_box45.iloc[cands[0][2]]
            dmags.append(abs(float(best["mag"]) - float(r["mag"])))
            ddeps.append(abs(float(best["depth_km"]) - float(r["depth"])))
            depis.append(cands[0][1])
        dmags_s = pd.Series(dmags)
        ddeps_s = pd.Series(ddeps)
        depis_s = pd.Series(depis)
        results[f"m55_box45_{tie_mode}"] = {
            "n_matched": int(len(dmags)),
            "dMag_med": round(float(dmags_s.median()), 3),
            "dMag_p90": round(float(dmags_s.quantile(0.90)), 3),
            "dMag_max": round(float(dmags_s.max()), 3),
            "dMag_ge03": int((dmags_s >= 0.3 - 1e-9).sum()),
            "dDepth_med": round(float(ddeps_s.median()), 3),
            "dDepth_p90_linear": round(float(ddeps_s.quantile(0.90)), 3),
            "dDepth_p90_higher": round(float(ddeps_s.quantile(0.90, interpolation="higher")), 3),
            "dDepth_max": round(float(ddeps_s.max()), 3),
            "dEpi_med": round(float(depis_s.median()), 3),
            "dEpi_p90": round(float(depis_s.quantile(0.90)), 3),
            "dEpi_max": round(float(depis_s.max()), 3),
        }

    # 3. Check our random 100 matched against minmag>=4.5 vs minmag>=3.5
    r100 = u_245[u_245["stratum"] == "M4.5-5.4_rand100"].copy()
    r100_ts = pd.to_datetime(r100["time"], utc=True).map(lambda x: x.timestamp()).values
    matched_box45 = 0
    for idx_row, (_, r) in enumerate(r100.iterrows()):
        t0 = r100_ts[idx_row]
        cand_idx = np.where(np.abs(e45_ts - t0) <= 600.0)[0]
        if any(
            haversine_km(r["latitude"], r["longitude"], e_box45.iloc[j]["latitude"], e_box45.iloc[j]["longitude"]) <= 100.0
            for j in cand_idx
        ):
            matched_box45 += 1
    results["our_rand100_matched_in_box45"] = matched_box45

    # 4. Check us6000t977 (the worst depth event cited in the independent EMSC audit)
    t977 = u_all[u_all["id"] == "us6000t977"]
    if len(t977) == 1:
        r0 = t977.iloc[0]
        t0 = pd.to_datetime(r0["time"], utc=True).timestamp()
        e_ts = pd.to_datetime(e_full["time"], utc=True).map(lambda x: x.timestamp()).values
        cand_idx = np.where(np.abs(e_ts - t0) <= 600.0)[0]
        emsc_t977 = []
        for j in cand_idx:
            er = e_full.iloc[j]
            dist = haversine_km(r0["latitude"], r0["longitude"], er["latitude"], er["longitude"])
            if dist <= 100.0:
                emsc_t977.append({
                    "emsc_id": er["emsc_id"], "auth": er["auth"], "mag": float(er["mag"]),
                    "depth_km": float(er["depth_km"]), "dist_km": round(dist, 2),
                    "dt_sec": round(abs(e_ts[j] - t0), 2)
                })
        results["us6000t977_check"] = {
            "in_our_pandas_rand100": bool("us6000t977" in set(r100["id"])),
            "usgs_time": r0["time"],
            "usgs_mag": float(r0["mag"]),
            "usgs_depth_km": float(r0["depth"]),
            "emsc_matches": emsc_t977,
        }
        # Test whether Python's stdlib random.Random(20261204).sample selects us6000t977
        import random
        rest_ids = u_all[u_all["mag"] < 5.5]["id"].tolist()
        py_sample = set(random.Random(20261204).sample(rest_ids, 100))
        results["us6000t977_in_stdlib_random_sample"] = ("us6000t977" in py_sample)

    (RESULTS_DIR / "earth_emsc_reconciliation.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    return results


if __name__ == "__main__":
    p = fetch_pariaman_primary()
    print("=== PARIAMAN USGS API ===")
    print(json.dumps(p["usgs_api"], indent=2))
    print("\n=== PARIAMAN USGS CSV ===")
    print(json.dumps(p.get("usgs_csv"), indent=2))
    print("\n=== PARIAMAN BMKG PAGE TITLE ===")
    print(p["bmkg_page"]["title"])
    print("\n=== PARIAMAN BMKG EXTRACTED LINES ===")
    for ln in p["bmkg_page"]["extracted_lines"][:45]:
        print(" ", ln)
    print("\n=== PARIAMAN EMSC API ===")
    print(json.dumps([f["properties"] for f in p["emsc_api"]], indent=2))
    print("\n=== PARIAMAN GFZ API ===")
    print(p["gfz_api"])
    print("\n=== PARIAMAN ISC ORIGINS ===")
    for o in p["isc_origins"]:
        print(" ", o)
    print("\n=== PARIAMAN DELTAS ===")
    print(json.dumps(p["pariaman_deltas"], indent=2))

    rec = reconcile_against_independent_emsc_audit()
    print("\n=== EMSC AUDIT RECONCILIATION ===")
    print(json.dumps(rec, indent=2))
