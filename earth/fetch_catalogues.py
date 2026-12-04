"""
Fetch second-agency seismic catalogues for the pre-registered EARTH audit:
1. EMSC FDSN catalogue covering the Indonesian bounding box (2024-01-01 to 2026-12-03),
   chunked by quarter to avoid pagination truncation.
2. Official BMKG (ISC agency code 'DJA') origins and magnitudes via ISC FDSN QuakeML
   (includeallorigins=true, includeallmagnitudes=true) for all 245 pre-registered events
   (all 145 USGS M>=5.5 + random 100 of the remaining 2,832 M4.5-5.4, seed=20261204).
3. Recent BMKG official TEWS JSON/XML feeds for late-2026 coverage.
"""

import concurrent.futures
import json
import math
import time
import xml.etree.ElementTree as ET
from datetime import timedelta
from pathlib import Path

import pandas as pd
import requests
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
USGS_CSV = DATA_DIR / "usgs_indonesia_m45_2024-2026.csv"
SEED = 20261204


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def select_245_events():
    df = pd.read_csv(USGS_CSV)
    df["orig_row_idx"] = df.index
    m55 = df[df["mag"] >= 5.5].copy()
    m55["stratum"] = "M>=5.5"
    rest = df[df["mag"] < 5.5].copy()
    rand100 = rest.sample(n=100, random_state=SEED).copy()
    rand100["stratum"] = "M4.5-5.4_rand100"

    assert len(m55) == 145, f"Expected 145 M>=5.5 events, got {len(m55)}"
    assert len(rand100) == 100, f"Expected 100 random events, got {len(rand100)}"

    # Also pre-register a deterministic 20-event BMKG subsample of the 145 M>=5.5 (seed=20261204)
    bmkg_sub20_ids = set(m55.sample(n=20, random_state=SEED)["id"].tolist())
    m55["in_bmkg_sub20"] = m55["id"].isin(bmkg_sub20_ids)
    rand100["in_bmkg_sub20"] = False

    combined = pd.concat([m55, rand100], ignore_index=True)
    combined.to_csv(DATA_DIR / "usgs_preregistered_245.csv", index=False)
    print(f"Saved pre-registered 245 events: {len(m55)} M>=5.5 + {len(rand100)} random M4.5-5.4 (seed={SEED})")
    return combined


def fetch_emsc_catalogue():
    # Quarter-by-quarter chunks with 2-degree spatial padding around USGS box (-11..6, 95..141)
    windows = [
        ("2023-12-31T23:00:00", "2024-04-01T00:00:00"),
        ("2024-04-01T00:00:00", "2024-07-01T00:00:00"),
        ("2024-07-01T00:00:00", "2024-10-01T00:00:00"),
        ("2024-10-01T00:00:00", "2025-01-01T00:00:00"),
        ("2025-01-01T00:00:00", "2025-04-01T00:00:00"),
        ("2025-04-01T00:00:00", "2025-07-01T00:00:00"),
        ("2025-07-01T00:00:00", "2025-10-01T00:00:00"),
        ("2025-10-01T00:00:00", "2026-01-01T00:00:00"),
        ("2026-01-01T00:00:00", "2026-04-01T00:00:00"),
        ("2026-04-01T00:00:00", "2026-07-01T00:00:00"),
        ("2026-07-01T00:00:00", "2026-10-01T00:00:00"),
        ("2026-10-01T00:00:00", "2026-12-03T12:00:00"),
    ]
    rows = []
    seen_ids = set()
    url = "https://www.seismicportal.eu/fdsnws/event/1/query"
    for st, et in tqdm(windows, desc="EMSC quarterly fetch"):
        params = {
            "start": st,
            "end": et,
            "minlat": -13.0,
            "maxlat": 8.0,
            "minlon": 93.0,
            "maxlon": 143.0,
            "minmag": 3.5,
            "limit": 10000,
            "format": "json",
        }
        for attempt in range(3):
            try:
                r = requests.get(url, params=params, timeout=30)
                if r.status_code == 204:
                    break
                r.raise_for_status()
                feats = r.json().get("features", [])
                if len(feats) >= 9999:
                    print(f"WARNING: EMSC window {st}..{et} hit limit ({len(feats)})")
                for f in feats:
                    eid = f.get("id") or f["properties"].get("unid")
                    if eid in seen_ids:
                        continue
                    seen_ids.add(eid)
                    p = f["properties"]
                    rows.append({
                        "emsc_id": eid,
                        "unid": p.get("unid"),
                        "time": p.get("time"),
                        "latitude": p.get("lat"),
                        "longitude": p.get("lon"),
                        "depth_km": p.get("depth"),
                        "mag": p.get("mag"),
                        "magtype": p.get("magtype"),
                        "auth": p.get("auth"),
                        "flynn_region": p.get("flynn_region"),
                        "lastupdate": p.get("lastupdate"),
                    })
                break
            except Exception as e:
                if attempt == 2:
                    raise
                time.sleep(2 * (attempt + 1))

    emsc_df = pd.DataFrame(rows).sort_values("time").reset_index(drop=True)
    out_path = DATA_DIR / "emsc_indonesia_2024_2026.csv"
    emsc_df.to_csv(out_path, index=False)
    print(f"Saved EMSC catalogue: {len(emsc_df)} events -> {out_path}")
    print("EMSC auth counts (top 10):\n", emsc_df["auth"].value_counts(dropna=False).head(10))
    return emsc_df


def _text(elem, tag):
    if elem is None:
        return None
    for child in elem:
        if child.tag.endswith("}" + tag) or child.tag == tag:
            return child.text
    return None


def _child(elem, tag):
    if elem is None:
        return None
    for child in elem:
        if child.tag.endswith("}" + tag) or child.tag == tag:
            return child
    return None


def _children(elem, tag):
    if elem is None:
        return []
    return [c for c in elem if c.tag.endswith("}" + tag) or c.tag == tag]


def fetch_isc_dja_for_event(row_dict):
    """Query ISC FDSN QuakeML for one USGS event and extract BMKG (DJA) origin + magnitude."""
    usgs_id = row_dict["id"]
    t0 = pd.to_datetime(row_dict["time"])
    st = (t0 - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%S")
    et = (t0 + timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%S")
    lat, lon = float(row_dict["latitude"]), float(row_dict["longitude"])
    params = {
        "starttime": st,
        "endtime": et,
        "minlat": max(-90.0, lat - 1.5),
        "maxlat": min(90.0, lat + 1.5),
        "minlon": lon - 1.5,
        "maxlon": lon + 1.5,
        "includeallorigins": "true",
        "includeallmagnitudes": "true",
        "format": "xml",
    }
    url = "http://www.isc.ac.uk/fdsnws/event/1/query"
    for attempt in range(3):
        try:
            r = requests.get(url, params=params, timeout=30)
            if r.status_code == 204 or not r.text.strip():
                return {"usgs_id": usgs_id, "isc_status": r.status_code, "dja_found": False, "all_authors": ""}
            if r.status_code != 200:
                time.sleep(1.5 * (attempt + 1))
                continue
            root = ET.fromstring(r.text)
            ev_params = _child(root, "eventParameters")
            events = _children(ev_params, "event")

            best_dja = None
            all_authors = set()
            for ev in events:
                ev_id = ev.attrib.get("publicID", "")
                origins = _children(ev, "origin")
                mags = _children(ev, "magnitude")

                # Collect DJA magnitudes keyed by originID (and fallback any DJA mag on this event)
                dja_mags = []
                for m in mags:
                    ci = _child(m, "creationInfo")
                    mauth = (_text(ci, "author") or _text(ci, "agencyID") or "").strip()
                    if mauth == "DJA":
                        val = _text(_child(m, "mag"), "value")
                        mtype = _text(m, "type") or ""
                        oid = _text(m, "originID") or ""
                        if val is not None:
                            dja_mags.append({"mag": float(val), "magType": mtype, "originID": oid})

                for o in origins:
                    ci = _child(o, "creationInfo")
                    oauth = (_text(ci, "author") or _text(ci, "agencyID") or "").strip()
                    if oauth:
                        all_authors.add(oauth)
                    if oauth != "DJA":
                        continue
                    otime_str = _text(_child(o, "time"), "value")
                    olat_str = _text(_child(o, "latitude"), "value")
                    olon_str = _text(_child(o, "longitude"), "value")
                    odepth_str = _text(_child(o, "depth"), "value")
                    depth_type = _text(o, "depthType") or ""
                    oid = o.attrib.get("publicID", "")
                    if not (otime_str and olat_str and olon_str):
                        continue
                    ot = pd.to_datetime(otime_str, utc=True)
                    dt_sec = abs((ot - t0).total_seconds())
                    dist_km = haversine_km(lat, lon, float(olat_str), float(olon_str))
                    if dt_sec > 600.0 or dist_km > 100.0:
                        continue
                    # ISC QuakeML depth is in meters! Verify magnitude & convert to km.
                    depth_km = float(odepth_str) / 1000.0 if odepth_str is not None else None
                    # Match DJA magnitude for this origin, preferring Mw/M/mb/MLv in order of specificity
                    matched_mags = [m for m in dja_mags if m["originID"] == oid] or dja_mags
                    chosen_mag = None
                    if matched_mags:
                        # Prefer Mww/Mw/Mwp/M over mb over MLv if multiple exist, else first
                        pref = {"Mww": 0, "Mw": 1, "Mw(mB)": 2, "Mwp": 3, "mB": 4, "M": 5, "mb": 6, "MLv": 7, "ML": 8}
                        matched_mags.sort(key=lambda x: pref.get(x["magType"], 99))
                        chosen_mag = matched_mags[0]

                    cand = {
                        "usgs_id": usgs_id,
                        "isc_status": 200,
                        "isc_event_id": ev_id,
                        "dja_found": True,
                        "dja_origin_id": oid,
                        "dja_time": otime_str,
                        "dja_lat": float(olat_str),
                        "dja_lon": float(olon_str),
                        "dja_depth_km": depth_km,
                        "dja_depth_type": depth_type,
                        "dja_mag": chosen_mag["mag"] if chosen_mag else None,
                        "dja_magType": chosen_mag["magType"] if chosen_mag else None,
                        "dja_all_mags": ";".join(f"{m['magType']}={m['mag']}" for m in matched_mags),
                        "dt_sec": dt_sec,
                        "dist_km": dist_km,
                        "all_authors": ",".join(sorted(all_authors)),
                    }
                    if best_dja is None or (cand["dt_sec"], cand["dist_km"]) < (best_dja["dt_sec"], best_dja["dist_km"]):
                        best_dja = cand

            if best_dja is not None:
                best_dja["all_authors"] = ",".join(sorted(all_authors))
                return best_dja
            return {
                "usgs_id": usgs_id,
                "isc_status": 200,
                "dja_found": False,
                "all_authors": ",".join(sorted(all_authors)),
            }
        except Exception as e:
            if attempt == 2:
                return {"usgs_id": usgs_id, "isc_status": -1, "dja_found": False, "all_authors": f"ERROR:{e}"}
            time.sleep(2 * (attempt + 1))
    return {"usgs_id": usgs_id, "isc_status": -1, "dja_found": False, "all_authors": "FAILED"}


def fetch_isc_dja_all(df_245):
    records = df_245.to_dict("records")
    out = []
    # Polite concurrency of 4 workers against ISC FDSN
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in tqdm(ex.map(fetch_isc_dja_for_event, records), total=len(records), desc="ISC DJA (BMKG) fetch"):
            out.append(res)
    dja_df = pd.DataFrame(out)
    out_path = DATA_DIR / "isc_dja_bmkg_245.csv"
    dja_df.to_csv(out_path, index=False)
    print(f"Saved ISC DJA results: {len(dja_df)} queried, {dja_df['dja_found'].sum()} DJA matches -> {out_path}")
    return dja_df


def fetch_bmkg_recent_feeds():
    saved = {}
    for name, url in [
        ("gempaterkini.json", "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"),
        ("gempadirasakan.json", "https://data.bmkg.go.id/DataMKG/TEWS/gempadirasakan.json"),
        ("live30event.xml", "https://bmkg-content-inatews.storage.googleapis.com/live30event.xml"),
    ]:
        try:
            r = requests.get(url, timeout=20)
            r.raise_for_status()
            (DATA_DIR / f"bmkg_{name}").write_text(r.text, encoding="utf-8")
            saved[name] = len(r.text)
        except Exception as e:
            saved[name] = f"ERROR: {e}"
    print("BMKG recent feeds saved:", saved)


if __name__ == "__main__":
    df_245 = select_245_events()
    fetch_emsc_catalogue()
    fetch_isc_dja_all(df_245)
    fetch_bmkg_recent_feeds()
