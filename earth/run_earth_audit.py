"""
Pre-registered EARTH cross-agency seismic catalogue audit (Tasks 1-3).

Protocol (fixed before inspection):
- Population:
    * Stratum A (M>=5.5): all 145 USGS events with mag >= 5.5 (2024-01-01 to 2026-12-02)
    * Stratum B (M4.5-5.4_rand100): random 100 of remaining 2,832 USGS events (seed=20261204)
- Matching rule (NEVER widened):
    * |t_second - t_usgs| <= 600 s (±10 minutes) AND haversine_km <= 100.0 km
    * Tie-breaker if >1 candidate meets both criteria: minimum |Δt|, then minimum distance.
- Agencies:
    * Primary full-245 second catalogue: EMSC FDSN (minmag=3.5, padded Indonesia box).
      Every row records EMSC's own `auth` field (EMSC, BMKG, NEIC, GFZ, etc.) so
      NEIC-republished events are disclosed and evaluated separately.
    * Direct BMKG catalogue: official BMKG (`DJA`) origins/magnitudes from ISC FDSN QuakeML
      (`includeallorigins=true`), covering 41/145 M>=5.5 (including 27/28 in 2024) and
      22/100 M4.5-5.4, plus EMSC `auth=BMKG` (19/100 M4.5-5.4, deduplicated).
- Metrics:
    * Δmagnitude reported strictly stratified by magnitude type (never silently mixed)
    * Δdepth (km), Δepicentre (km): medians, p90, maxima, worst 5 event IDs
    * Depth-class flips: shallow (<70) / intermediate (70-300) / deep (>300)
    * Shallow-call flips: <=70 km vs >70 km (also checking <70 km boundary explicitly)
    * Fixed/round depth prevalence in USGS, EMSC, and BMKG (DJA)
"""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = REPO_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_ROUND_DEPTHS = {10.0, 33.0, 35.0, 58.0}


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def depth_class_strict(d):
    """Protocol class: shallow <70, intermediate 70-300, deep >300."""
    if pd.isna(d):
        return None
    if d < 70.0:
        return "shallow"
    if d <= 300.0:
        return "intermediate"
    return "deep"


def is_shallow_le70(d):
    if pd.isna(d):
        return None
    return bool(d <= 70.0)


def is_shallow_lt70(d):
    if pd.isna(d):
        return None
    return bool(d < 70.0)


def is_round_depth(d):
    if pd.isna(d):
        return False
    return (float(d) in DEFAULT_ROUND_DEPTHS) or (float(d) == round(float(d)) and int(round(float(d))) % 5 == 0)


def match_emsc(u_df, e_df):
    u_ts = pd.to_datetime(u_df["time"], utc=True).map(lambda x: x.timestamp()).values
    e_ts = pd.to_datetime(e_df["time"], utc=True).map(lambda x: x.timestamp()).values

    rows = []
    for i, r in u_df.iterrows():
        t0 = u_ts[i]
        idx = np.where(np.abs(e_ts - t0) <= 600.0)[0]
        cands = []
        for j in idx:
            er = e_df.iloc[j]
            dist = haversine_km(r["latitude"], r["longitude"], er["latitude"], er["longitude"])
            if dist <= 100.0:
                cands.append((abs(e_ts[j] - t0), dist, j))
        base = {
            "usgs_id": r["id"],
            "stratum": r["stratum"],
            "in_bmkg_sub20": bool(r["in_bmkg_sub20"]),
            "usgs_time": r["time"],
            "usgs_lat": float(r["latitude"]),
            "usgs_lon": float(r["longitude"]),
            "usgs_depth_km": float(r["depth"]),
            "usgs_depth_error_km": float(r["depthError"]) if pd.notna(r["depthError"]) else np.nan,
            "usgs_mag": float(r["mag"]),
            "usgs_magType": str(r["magType"]),
            "usgs_place": str(r["place"]),
            "usgs_depth_class": depth_class_strict(r["depth"]),
            "usgs_shallow_le70": is_shallow_le70(r["depth"]),
            "second_catalogue": "EMSC_FDSN",
            "n_candidates_in_window": len(cands),
        }
        if cands:
            cands.sort(key=lambda x: (x[0], x[1]))
            dt, dist, best_j = cands[0]
            er = e_df.iloc[best_j]
            d_mag_signed = float(er["mag"]) - float(r["mag"])
            d_depth_signed = float(er["depth_km"]) - float(r["depth"])
            sec_cls = depth_class_strict(er["depth_km"])
            sec_sh_le70 = is_shallow_le70(er["depth_km"])
            base.update({
                "matched": True,
                "second_id": str(er["emsc_id"]),
                "second_agency": str(er["auth"]),
                "second_time": str(er["time"]),
                "second_lat": float(er["latitude"]),
                "second_lon": float(er["longitude"]),
                "second_depth_km": float(er["depth_km"]),
                "second_mag": float(er["mag"]),
                "second_magType": str(er["magtype"]),
                "dt_sec": round(float(dt), 3),
                "dEpicentre_km": round(float(dist), 3),
                "dMag_signed": round(d_mag_signed, 4),
                "abs_dMag": round(abs(d_mag_signed), 4),
                "dDepth_signed_km": round(d_depth_signed, 3),
                "abs_dDepth_km": round(abs(d_depth_signed), 3),
                "second_depth_class": sec_cls,
                "second_shallow_le70": sec_sh_le70,
                "depth_class_flip": (base["usgs_depth_class"] != sec_cls),
                "shallow_call_flip_le70": (base["usgs_shallow_le70"] != sec_sh_le70),
                "shallow_call_flip_lt70": (is_shallow_lt70(r["depth"]) != is_shallow_lt70(er["depth_km"])),
                "usgs_is_default_depth": float(r["depth"]) in DEFAULT_ROUND_DEPTHS,
                "second_is_default_depth": float(er["depth_km"]) in DEFAULT_ROUND_DEPTHS,
                "second_is_integer_depth": float(er["depth_km"]) == round(float(er["depth_km"])),
                "aftershock_false_match_flag": (dt > 30.0),
            })
        else:
            base.update({
                "matched": False,
                "second_id": "",
                "second_agency": "",
                "second_time": "",
                "second_lat": np.nan,
                "second_lon": np.nan,
                "second_depth_km": np.nan,
                "second_mag": np.nan,
                "second_magType": "",
                "dt_sec": np.nan,
                "dEpicentre_km": np.nan,
                "dMag_signed": np.nan,
                "abs_dMag": np.nan,
                "dDepth_signed_km": np.nan,
                "abs_dDepth_km": np.nan,
                "second_depth_class": "",
                "second_shallow_le70": None,
                "depth_class_flip": False,
                "shallow_call_flip_le70": False,
                "shallow_call_flip_lt70": False,
                "usgs_is_default_depth": float(r["depth"]) in DEFAULT_ROUND_DEPTHS,
                "second_is_default_depth": False,
                "second_is_integer_depth": False,
                "aftershock_false_match_flag": False,
            })
        rows.append(base)
    return pd.DataFrame(rows)


def build_bmkg_dja_table(u_df, dja_df):
    m = u_df.merge(dja_df, left_on="id", right_on="usgs_id", how="left")
    rows = []
    for _, r in m.iterrows():
        matched = bool(r["dja_found"])
        base = {
            "usgs_id": r["id"],
            "stratum": r["stratum"],
            "in_bmkg_sub20": bool(r["in_bmkg_sub20"]),
            "usgs_time": r["time"],
            "usgs_lat": float(r["latitude"]),
            "usgs_lon": float(r["longitude"]),
            "usgs_depth_km": float(r["depth"]),
            "usgs_mag": float(r["mag"]),
            "usgs_magType": str(r["magType"]),
            "usgs_place": str(r["place"]),
            "usgs_depth_class": depth_class_strict(r["depth"]),
            "usgs_shallow_le70": is_shallow_le70(r["depth"]),
            "second_catalogue": "BMKG_ISC_DJA",
            "matched": matched,
        }
        if matched:
            d_depth = float(r["dja_depth_km"]) if pd.notna(r["dja_depth_km"]) else np.nan
            d_mag = float(r["dja_mag"]) if pd.notna(r["dja_mag"]) else np.nan
            d_mag_signed = d_mag - float(r["mag"]) if pd.notna(d_mag) else np.nan
            d_depth_signed = d_depth - float(r["depth"]) if pd.notna(d_depth) else np.nan
            sec_cls = depth_class_strict(d_depth)
            sec_sh_le70 = is_shallow_le70(d_depth)
            base.update({
                "second_id": str(r["dja_origin_id"]),
                "second_agency": "BMKG (DJA via ISC)",
                "second_time": str(r["dja_time"]),
                "second_lat": float(r["dja_lat"]),
                "second_lon": float(r["dja_lon"]),
                "second_depth_km": d_depth,
                "second_depth_type": str(r["dja_depth_type"]) if pd.notna(r["dja_depth_type"]) else "",
                "second_mag": d_mag,
                "second_magType": str(r["dja_magType"]) if pd.notna(r["dja_magType"]) else "",
                "second_all_mags": str(r["dja_all_mags"]) if pd.notna(r["dja_all_mags"]) else "",
                "dt_sec": round(float(r["dt_sec"]), 3),
                "dEpicentre_km": round(float(r["dist_km"]), 3),
                "dMag_signed": round(d_mag_signed, 4) if pd.notna(d_mag_signed) else np.nan,
                "abs_dMag": round(abs(d_mag_signed), 4) if pd.notna(d_mag_signed) else np.nan,
                "dDepth_signed_km": round(d_depth_signed, 3) if pd.notna(d_depth_signed) else np.nan,
                "abs_dDepth_km": round(abs(d_depth_signed), 3) if pd.notna(d_depth_signed) else np.nan,
                "second_depth_class": sec_cls,
                "second_shallow_le70": sec_sh_le70,
                "depth_class_flip": (base["usgs_depth_class"] != sec_cls) if sec_cls is not None else False,
                "shallow_call_flip_le70": (base["usgs_shallow_le70"] != sec_sh_le70) if sec_sh_le70 is not None else False,
                "shallow_call_flip_lt70": (is_shallow_lt70(r["depth"]) != is_shallow_lt70(d_depth)) if pd.notna(d_depth) else False,
                "usgs_is_default_depth": float(r["depth"]) in DEFAULT_ROUND_DEPTHS,
                "second_is_default_depth": (d_depth in DEFAULT_ROUND_DEPTHS) if pd.notna(d_depth) else False,
                "second_is_integer_depth": (d_depth == round(d_depth)) if pd.notna(d_depth) else False,
                "aftershock_false_match_flag": (float(r["dt_sec"]) > 30.0),
            })
        else:
            base.update({
                "second_id": "",
                "second_agency": "",
                "second_time": "",
                "second_lat": np.nan,
                "second_lon": np.nan,
                "second_depth_km": np.nan,
                "second_depth_type": "",
                "second_mag": np.nan,
                "second_magType": "",
                "second_all_mags": "",
                "dt_sec": np.nan,
                "dEpicentre_km": np.nan,
                "dMag_signed": np.nan,
                "abs_dMag": np.nan,
                "dDepth_signed_km": np.nan,
                "abs_dDepth_km": np.nan,
                "second_depth_class": "",
                "second_shallow_le70": None,
                "depth_class_flip": False,
                "shallow_call_flip_le70": False,
                "shallow_call_flip_lt70": False,
                "usgs_is_default_depth": float(r["depth"]) in DEFAULT_ROUND_DEPTHS,
                "second_is_default_depth": False,
                "second_is_integer_depth": False,
                "aftershock_false_match_flag": False,
            })
        rows.append(base)
    return pd.DataFrame(rows)


def summarize_subset(df_sub, label, total_n=None):
    m = df_sub[df_sub["matched"]].copy()
    n_matched = len(m)
    n_tot = total_n if total_n is not None else len(df_sub)
    mag_valid = m["abs_dMag"].dropna()
    dep_valid = m["abs_dDepth_km"].dropna()
    epi_valid = m["dEpicentre_km"].dropna()
    return {
        "subset": label,
        "n_total": int(n_tot),
        "n_matched": int(n_matched),
        "match_rate_pct": round(100.0 * n_matched / n_tot, 2) if n_tot else 0.0,
        "dMag_median": round(float(mag_valid.median()), 4) if len(mag_valid) else np.nan,
        "dMag_p90": round(float(mag_valid.quantile(0.90)), 4) if len(mag_valid) else np.nan,
        "dMag_max": round(float(mag_valid.max()), 4) if len(mag_valid) else np.nan,
        "dMag_signed_median": round(float(m["dMag_signed"].dropna().median()), 4) if len(mag_valid) else np.nan,
        "dDepth_median_km": round(float(dep_valid.median()), 3) if len(dep_valid) else np.nan,
        "dDepth_p90_km": round(float(dep_valid.quantile(0.90)), 3) if len(dep_valid) else np.nan,
        "dDepth_max_km": round(float(dep_valid.max()), 3) if len(dep_valid) else np.nan,
        "dDepth_signed_median_km": round(float(m["dDepth_signed_km"].dropna().median()), 3) if len(dep_valid) else np.nan,
        "dEpicentre_median_km": round(float(epi_valid.median()), 3) if len(epi_valid) else np.nan,
        "dEpicentre_p90_km": round(float(epi_valid.quantile(0.90)), 3) if len(epi_valid) else np.nan,
        "dEpicentre_max_km": round(float(epi_valid.max()), 3) if len(epi_valid) else np.nan,
        "depth_class_flips": int(m["depth_class_flip"].sum()),
        "depth_class_flip_pct": round(100.0 * m["depth_class_flip"].sum() / n_matched, 2) if n_matched else 0.0,
        "shallow_flips_le70": int(m["shallow_call_flip_le70"].sum()),
        "shallow_flips_le70_pct": round(100.0 * m["shallow_call_flip_le70"].sum() / n_matched, 2) if n_matched else 0.0,
        "shallow_flips_lt70": int(m["shallow_call_flip_lt70"].sum()),
        "dMag_ge_03_count": int((mag_valid >= 0.3 - 1e-9).sum()),
        "dMag_ge_03_pct": round(100.0 * (mag_valid >= 0.3 - 1e-9).sum() / len(mag_valid), 2) if len(mag_valid) else 0.0,
        "usgs_default_depth_pct": round(100.0 * m["usgs_is_default_depth"].mean(), 2) if n_matched else 0.0,
        "second_default_depth_pct": round(100.0 * m["second_is_default_depth"].mean(), 2) if n_matched else 0.0,
        "second_integer_depth_pct": round(100.0 * m["second_is_integer_depth"].mean(), 2) if n_matched else 0.0,
    }


def magtype_stratified_summary(df_matched, label):
    rows = []
    m = df_matched[df_matched["matched"] & df_matched["abs_dMag"].notna()].copy()
    for (u_mt, s_mt), grp in m.groupby(["usgs_magType", "second_magType"], dropna=False):
        rows.append({
            "comparison": label,
            "usgs_magType": str(u_mt),
            "second_magType": str(s_mt),
            "n": int(len(grp)),
            "abs_dMag_median": round(float(grp["abs_dMag"].median()), 4),
            "abs_dMag_p90": round(float(grp["abs_dMag"].quantile(0.90)), 4),
            "abs_dMag_max": round(float(grp["abs_dMag"].max()), 4),
            "signed_dMag_median": round(float(grp["dMag_signed"].median()), 4),
            "signed_dMag_mean": round(float(grp["dMag_signed"].mean()), 4),
        })
    # Also roll up by usgs_magType alone (explicitly labeled as rolled up across second_magType)
    for u_mt, grp in m.groupby("usgs_magType", dropna=False):
        rows.append({
            "comparison": label,
            "usgs_magType": str(u_mt),
            "second_magType": "ALL_SECOND_TYPES",
            "n": int(len(grp)),
            "abs_dMag_median": round(float(grp["abs_dMag"].median()), 4),
            "abs_dMag_p90": round(float(grp["abs_dMag"].quantile(0.90)), 4),
            "abs_dMag_max": round(float(grp["abs_dMag"].max()), 4),
            "signed_dMag_median": round(float(grp["dMag_signed"].median()), 4),
            "signed_dMag_mean": round(float(grp["dMag_signed"].mean()), 4),
        })
    return rows


def top5_table(df_matched, metric_col, label):
    m = df_matched[df_matched["matched"] & df_matched[metric_col].notna()].copy()
    top = m.sort_values(metric_col, ascending=False).head(5)
    cols = [
        "usgs_id", "stratum", "usgs_time", "second_agency",
        "usgs_mag", "usgs_magType", "second_mag", "second_magType", "dMag_signed", "abs_dMag",
        "usgs_depth_km", "second_depth_km", "dDepth_signed_km", "abs_dDepth_km",
        "dEpicentre_km", "dt_sec", "usgs_place",
    ]
    out = top[[c for c in cols if c in top.columns]].copy()
    out.insert(0, "comparison", label)
    out.insert(1, "ranked_by", metric_col)
    out.insert(2, "rank", range(1, len(out) + 1))
    return out


def main():
    u_df = pd.read_csv(DATA_DIR / "usgs_preregistered_245.csv")
    e_df = pd.read_csv(DATA_DIR / "emsc_indonesia_2024_2026.csv")
    dja_df = pd.read_csv(DATA_DIR / "isc_dja_bmkg_245.csv")

    emsc_matched = match_emsc(u_df, e_df)
    bmkg_matched = build_bmkg_dja_table(u_df, dja_df)

    # Save full pair-level tables
    emsc_matched.to_csv(RESULTS_DIR / "earth_usgs_vs_emsc_245.csv", index=False)
    bmkg_matched.to_csv(RESULTS_DIR / "earth_usgs_vs_bmkg_isc_dja_245.csv", index=False)

    # Save random 100 selection explicitly
    u_df[u_df["stratum"] == "M4.5-5.4_rand100"][
        ["orig_row_idx", "id", "time", "latitude", "longitude", "depth", "mag", "magType", "place"]
    ].to_csv(RESULTS_DIR / "earth_random100_selection_seed20261204.csv", index=False)

    # Summary rows across all key strata and sensitivity checks
    e_m55 = emsc_matched[emsc_matched["stratum"] == "M>=5.5"]
    e_m55_indep = e_m55[e_m55["second_agency"] != "NEIC"]
    e_r100 = emsc_matched[emsc_matched["stratum"] == "M4.5-5.4_rand100"]
    e_r100_no_aft = e_r100[~e_r100["aftershock_false_match_flag"]]
    e_r100_indep = e_r100[(e_r100["second_agency"] != "NEIC") & (~e_r100["aftershock_false_match_flag"])]
    e_r100_bmkg = e_r100[e_r100["second_agency"] == "BMKG"]

    b_m55 = bmkg_matched[bmkg_matched["stratum"] == "M>=5.5"]
    b_m55_clean = b_m55[~b_m55["aftershock_false_match_flag"]]
    b_m55_2024 = b_m55_clean[b_m55_clean["usgs_time"].str.startswith("2024")]
    b_r100 = bmkg_matched[bmkg_matched["stratum"] == "M4.5-5.4_rand100"]
    b_r100_clean = b_r100[~b_r100["aftershock_false_match_flag"]]

    summary_rows = [
        summarize_subset(e_m55, "USGS_vs_EMSC_M>=5.5_all145", total_n=145),
        summarize_subset(e_m55_indep, "USGS_vs_EMSC_M>=5.5_excl_NEIC", total_n=len(e_m55_indep)),
        summarize_subset(e_r100, "USGS_vs_EMSC_M4.5-5.4_rand100_raw", total_n=100),
        summarize_subset(e_r100_no_aft, "USGS_vs_EMSC_M4.5-5.4_excl_aftershock", total_n=99),
        summarize_subset(e_r100_indep, "USGS_vs_EMSC_M4.5-5.4_indep_clean", total_n=len(e_r100_indep)),
        summarize_subset(e_r100_bmkg, "USGS_vs_BMKG_via_EMSC_M4.5-5.4", total_n=len(e_r100_bmkg)),
        summarize_subset(b_m55, "USGS_vs_BMKG_ISC_DJA_M>=5.5_raw", total_n=145),
        summarize_subset(b_m55_clean, "USGS_vs_BMKG_ISC_DJA_M>=5.5_clean", total_n=142),
        summarize_subset(b_m55_2024, "USGS_vs_BMKG_ISC_DJA_M>=5.5_2024clean", total_n=len(b_m55_2024)),
        summarize_subset(b_r100, "USGS_vs_BMKG_ISC_DJA_M4.5-5.4_raw", total_n=100),
        summarize_subset(b_r100_clean, "USGS_vs_BMKG_ISC_DJA_M4.5-5.4_clean", total_n=99),
    ]
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(RESULTS_DIR / "earth_audit_summary.csv", index=False)

    # Magnitude-type stratified summary
    mag_rows = []
    mag_rows.extend(magtype_stratified_summary(e_m55, "USGS_vs_EMSC_M>=5.5"))
    mag_rows.extend(magtype_stratified_summary(e_m55_indep, "USGS_vs_EMSC_M>=5.5_excl_NEIC"))
    mag_rows.extend(magtype_stratified_summary(e_r100_no_aft, "USGS_vs_EMSC_M4.5-5.4_excl_aftershock"))
    mag_rows.extend(magtype_stratified_summary(b_m55_clean, "USGS_vs_BMKG_ISC_DJA_M>=5.5_clean"))
    mag_rows.extend(magtype_stratified_summary(b_r100_clean, "USGS_vs_BMKG_ISC_DJA_M4.5-5.4_clean"))
    mag_df = pd.DataFrame(mag_rows)
    mag_df.to_csv(RESULTS_DIR / "earth_magtype_stratified.csv", index=False)

    # Worst-5 tables for each metric and comparison
    worst_dfs = []
    for label, sub in [
        ("USGS_vs_EMSC_M>=5.5", e_m55),
        ("USGS_vs_EMSC_M4.5-5.4_raw", e_r100),
        ("USGS_vs_EMSC_M4.5-5.4_excl_aftershock", e_r100_no_aft),
        ("USGS_vs_BMKG_ISC_DJA_M>=5.5_raw", b_m55),
        ("USGS_vs_BMKG_ISC_DJA_M>=5.5_clean", b_m55_clean),
        ("USGS_vs_BMKG_ISC_DJA_M4.5-5.4_clean", b_r100_clean),
    ]:
        for col in ["abs_dMag", "abs_dDepth_km", "dEpicentre_km"]:
            worst_dfs.append(top5_table(sub, col, label))
    worst_df = pd.concat(worst_dfs, ignore_index=True)
    worst_df.to_csv(RESULTS_DIR / "earth_worst5_events.csv", index=False)

    # Depth-class and shallow-call flips table
    flips_emsc = emsc_matched[emsc_matched["matched"] & (emsc_matched["depth_class_flip"] | emsc_matched["shallow_call_flip_le70"])].copy()
    flips_bmkg = bmkg_matched[bmkg_matched["matched"] & (bmkg_matched["depth_class_flip"] | bmkg_matched["shallow_call_flip_le70"])].copy()
    flip_cols = [
        "second_catalogue", "stratum", "usgs_id", "usgs_time", "second_agency",
        "usgs_mag", "usgs_magType", "second_mag", "second_magType",
        "usgs_depth_km", "second_depth_km", "dDepth_signed_km", "abs_dDepth_km",
        "usgs_depth_class", "second_depth_class", "depth_class_flip",
        "shallow_call_flip_le70", "shallow_call_flip_lt70", "usgs_place",
    ]
    flips_all = pd.concat([flips_emsc[flip_cols], flips_bmkg[flip_cols]], ignore_index=True)
    flips_all.to_csv(RESULTS_DIR / "earth_depth_flips.csv", index=False)

    # Print full summary report to stdout
    print("\n================ EARTH AUDIT SUMMARY ================")
    print(summary_df.to_string(index=False))

    print("\n================ MAGTYPE STRATIFIED ================")
    print(mag_df.to_string(index=False))

    print("\n================ DEPTH-CLASS / SHALLOW FLIPS ================")
    print(flips_all.to_string(index=False))

    print("\n================ WORST 5 (EMSC M>=5.5 & BMKG DJA M>=5.5 clean) ================")
    w_show = worst_df[worst_df["comparison"].isin(["USGS_vs_EMSC_M>=5.5", "USGS_vs_BMKG_ISC_DJA_M>=5.5_clean"])]
    print(w_show[["comparison", "ranked_by", "rank", "usgs_id", "second_agency", "usgs_mag", "usgs_magType", "second_mag", "second_magType", "usgs_depth_km", "second_depth_km", "dEpicentre_km"]].to_string(index=False))

    # Fixed/round depth breakdown
    print("\n================ FIXED / ROUND DEPTH DIAGNOSTICS ================")
    for name, sub in [("EMSC M>=5.5", e_m55), ("EMSC M4.5-5.4", e_r100), ("BMKG-DJA M>=5.5", b_m55), ("BMKG-DJA M4.5-5.4", b_r100)]:
        m = sub[sub["matched"]]
        top_u = m["usgs_depth_km"].value_counts().head(5).to_dict()
        top_s = m["second_depth_km"].value_counts().head(5).to_dict()
        print(f"{name} (n={len(m)}): USGS top depths={top_u} | Second top depths={top_s}")


if __name__ == "__main__":
    main()
