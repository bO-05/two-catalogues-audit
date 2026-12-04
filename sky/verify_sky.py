"""
SKY Verification Audit (Tasks 1-3) — verification only, no re-hunting, no resurrection.

1. Funnel audit: reconcile sky/data/centroid_clean_candidates.csv (57 = 40 + 12 + 2 + 1 + 2),
   verify exact TIC lists, cross-check the 12 confirmed known planets (+ 5 TOIs) periods
   against the live NASA Exoplanet Archive TAP (pscomppars & toi) to independently test the
   <=0.12% period-match claim, and verify sky/data/control_known_planets.csv (8/8).
2. Kill-gate internal consistency: re-derive weighted means, z-scores, Keplerian a/R*,
   Seager & Mallen-Ornelas (2003) transit-duration / stellar-density ratios, implied Rp,
   and live NASA Exoplanet Archive zero-hit checks for TIC 356584675 and TIC 394340319.
   Explicitly classify every step as verified from package, verified via external catalogue,
   not verifiable from package, or not done.
3. Gaia DR4 audit: verify every count and subset in sky/data/gaia_dr4_crossmatch.csv
   against docs/GAIA_DR4.md and cross-check the 40 periodic TICs against the 40
   uncatalogued rows of centroid_clean_candidates.csv.
"""

import json
import math
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT.parent / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Physical constants (IAU 2015 nominal solar/planetary values)
G_SI = 6.67430e-11
M_SUN = 1.98847e30
R_SUN = 6.957e8
R_JUP_EQ = 7.1492e7
DAY_SEC = 86400.0


def query_nea_tap(adql):
    url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
    r = requests.get(url, params={"query": adql, "format": "csv"}, timeout=30)
    r.raise_for_status()
    from io import StringIO
    return pd.read_csv(StringIO(r.text))


def audit_funnel():
    df = pd.read_csv(DATA_DIR / "centroid_clean_candidates.csv")
    status_counts = df["catalog_status_2026_12_01"].value_counts(dropna=False).to_dict()
    disp_counts = df["centroid_disposition"].value_counts(dropna=False).to_dict()

    expected = {
        "NOT IN ARCHIVE": 40,
        "KNOWN PLANET (confirmed)": 12,
        "TOI planet candidate": 2,
        "TOI active planet candidate": 1,
        "TOI false positive": 2,
    }
    reconciles = (
        len(df) == 57
        and df["tic_id"].nunique() == 57
        and status_counts == expected
        and disp_counts == {"CENTROID-CLEAN": 57}
    )

    # Check control_known_planets.csv arithmetic
    ctrl = pd.read_csv(DATA_DIR / "control_known_planets.csv")
    ctrl["recomputed_err_pct"] = (
        (ctrl["found_period_d"] - ctrl["catalog_period_d"]).abs() / ctrl["catalog_period_d"] * 100.0
    )
    ctrl["max_abs_diff_vs_reported_pct"] = (ctrl["recomputed_err_pct"] - ctrl["period_err_pct"]).abs()

    # Independently query NASA Exoplanet Archive TAP for all 17 catalogued TICs
    cat_df = df[df["catalog_status_2026_12_01"] != "NOT IN ARCHIVE"].copy()
    tics = [int(t) for t in cat_df["tic_id"].tolist()]
    tic_str_in = ",".join(f"'TIC {t}'" for t in tics)
    tid_in = ",".join(str(t) for t in tics)

    ps_df = query_nea_tap(
        f"select tic_id, pl_name, pl_orbper from pscomppars where tic_id in ({tic_str_in})"
    )
    toi_df = query_nea_tap(
        f"select tid, toi, tfopwg_disp, pl_orbper from toi where tid in ({tid_in})"
    )

    period_rows = []
    for _, r in cat_df.iterrows():
        tic = int(r["tic_id"])
        p_found = float(r["period_d"])
        status = str(r["catalog_status_2026_12_01"])
        cat_name = str(r["catalog_name"]) if pd.notna(r["catalog_name"]) else ""
        toi_val = str(r["toi"]) if pd.notna(r["toi"]) else ""

        ps_hits = ps_df[ps_df["tic_id"] == f"TIC {tic}"]
        toi_hits = toi_df[toi_df["tid"] == tic]

        # Match closest period row if multi-planet system exists
        p_ps = None
        ps_name = ""
        if len(ps_hits) > 0:
            ps_hits = ps_hits.dropna(subset=["pl_orbper"]).copy()
            if len(ps_hits) > 0:
                ps_hits["err"] = (ps_hits["pl_orbper"] - p_found).abs()
                best_ps = ps_hits.sort_values("err").iloc[0]
                p_ps = float(best_ps["pl_orbper"])
                ps_name = str(best_ps["pl_name"])

        p_toi = None
        toi_disp = ""
        if len(toi_hits) > 0:
            toi_hits = toi_hits.dropna(subset=["pl_orbper"]).copy()
            if len(toi_hits) > 0:
                toi_hits["err"] = (toi_hits["pl_orbper"] - p_found).abs()
                best_toi = toi_hits.sort_values("err").iloc[0]
                p_toi = float(best_toi["pl_orbper"])
                toi_disp = str(best_toi["tfopwg_disp"])

        p_ref = p_ps if (status == "KNOWN PLANET (confirmed)" and p_ps is not None) else (p_toi if p_toi is not None else p_ps)
        ref_source = "NEA_pscomppars" if (status == "KNOWN PLANET (confirmed)" and p_ps is not None) else "NEA_toi"
        err_pct = abs(p_found - p_ref) / p_ref * 100.0 if p_ref is not None else np.nan
        period_rows.append({
            "tic_id": tic,
            "catalog_status_2026_12_01": status,
            "catalog_name_csv": cat_name,
            "toi_csv": toi_val,
            "nea_ps_name": ps_name,
            "nea_toi_disp": toi_disp,
            "found_period_d": p_found,
            "nea_ps_period_d": p_ps,
            "nea_toi_period_d": p_toi,
            "ref_source": ref_source,
            "period_err_pct": round(float(err_pct), 6) if pd.notna(err_pct) else np.nan,
            "within_0_12_pct": bool(err_pct <= 0.12) if pd.notna(err_pct) else False,
        })

    per_df = pd.DataFrame(period_rows)
    per_df.to_csv(RESULTS_DIR / "sky_funnel_17_catalogued_period_check.csv", index=False)

    known12 = per_df[per_df["catalog_status_2026_12_01"] == "KNOWN PLANET (confirmed)"]
    return {
        "n_rows": int(len(df)),
        "n_unique_tic": int(df["tic_id"].nunique()),
        "status_counts": status_counts,
        "disposition_counts": disp_counts,
        "funnel_reconciles_exact": bool(reconciles),
        "known12_matched_in_nea": int(known12["nea_ps_period_d"].notna().sum()),
        "known12_all_within_0_12_pct": bool(known12["within_0_12_pct"].all()),
        "known12_period_err_min_pct": round(float(known12["period_err_pct"].min()), 4),
        "known12_period_err_max_pct": round(float(known12["period_err_pct"].max()), 4),
        "all17_all_within_0_12_pct": bool(per_df["within_0_12_pct"].all()),
        "all17_period_err_max_pct": round(float(per_df["period_err_pct"].max()), 4),
        "control8_n_pass": int((ctrl["status"] == "PASS").sum()),
        "control8_err_min_pct": round(float(ctrl["recomputed_err_pct"].min()), 4),
        "control8_err_max_pct": round(float(ctrl["recomputed_err_pct"].max()), 4),
        "control8_arithmetic_max_diff": float(ctrl["max_abs_diff_vs_reported_pct"].max()),
        "unreconciled_rows": int((~per_df["within_0_12_pct"]).sum()),
    }


def weighted_mean_and_z(vals, errs):
    v = np.array(vals, dtype=float)
    e = np.array(errs, dtype=float)
    w = 1.0 / (e ** 2)
    wm = float(np.sum(w * v) / np.sum(w))
    wm_err = float(math.sqrt(1.0 / np.sum(w)))
    z = [(float(x) - wm) / float(s) for x, s in zip(v, e)]
    chi2 = float(np.sum(((v - wm) / e) ** 2))
    return wm, wm_err, z, chi2


def seager_mallen_ornelas(p_days, t14_h, t23_h, k):
    """Exact Seager & Mallen-Ornelas (2003) Eqs. 7-8 for circular orbit."""
    t14_d = t14_h / 24.0
    t23_d = t23_h / 24.0
    s14 = math.sin(math.pi * t14_d / p_days)
    s23 = math.sin(math.pi * t23_d / p_days)
    ratio2 = (s23 / s14) ** 2
    b2 = ((1.0 - k) ** 2 - ratio2 * (1.0 + k) ** 2) / (1.0 - ratio2)
    b = math.sqrt(max(0.0, b2))
    a_over_r = math.sqrt((1.0 + k) ** 2 - b2 * (1.0 - s14 ** 2)) / s14
    return b, a_over_r


def kepler_a_over_r(p_days, m_star_msun, r_star_rsun):
    p_sec = p_days * DAY_SEC
    a_m = (G_SI * (m_star_msun * M_SUN) * (p_sec ** 2) / (4.0 * math.pi ** 2)) ** (1.0 / 3.0)
    return a_m / (r_star_rsun * R_SUN)


def audit_kills():
    g = pd.read_csv(DATA_DIR / "gaia_dr4_crossmatch.csv")
    c = pd.read_csv(DATA_DIR / "centroid_clean_candidates.csv")

    # 1. Hero TIC 356584675
    h_wm, h_err, h_z, h_chi2 = weighted_mean_and_z([6838, 7206, 7248], [144, 157, 162])
    h_pair_s39_s65 = (7248.0 - 6838.0) / math.hypot(144.0, 162.0)
    h_raw_pair = (6625.0 - 5623.0) / math.hypot(133.0, 163.0)
    h_pdc_wm, h_pdc_err, h_pdc_z, _ = weighted_mean_and_z([6808, 7216, 7319], [130, 169, 173])

    h_g = g[g["tic"] == 356584675].iloc[0]
    h_c = c[c["tic_id"] == 356584675].iloc[0]

    # Duration-vs-density corroboration (dec4-killgate-results.md Step 4)
    p_hero = 2.614380
    a_r_kep = kepler_a_over_r(p_hero, float(h_g["mass_gspphot_msun"]), float(h_g["radius_gspphot_rsun"]))
    b_est, a_r_tr = seager_mallen_ornelas(p_hero, 1.70, 0.60, 0.090)
    rho_ratio_fitted_b = (a_r_tr / a_r_kep) ** 3
    # At b=0 with T14=1.70 h and k=0.090:
    s14 = math.sin(math.pi * (1.70 / 24.0) / p_hero)
    a_r_b0 = (1.0 + 0.090) / s14
    rho_ratio_b0 = (a_r_b0 / a_r_kep) ** 3
    # Expected central (b=0) duration for DR4 star at P=2.614380 d and at P/2:
    t14_expected_b0_h = (p_hero / math.pi) * math.asin((1.0 + 0.090) / a_r_kep) * 24.0
    a_r_halfp = kepler_a_over_r(p_hero / 2.0, float(h_g["mass_gspphot_msun"]), float(h_g["radius_gspphot_rsun"]))
    t14_expected_halfp_b0_h = ((p_hero / 2.0) / math.pi) * math.asin((1.0 + 0.090) / a_r_halfp) * 24.0

    # 2. Reserve TIC 394340319
    r_wm, r_err, r_z, r_chi2 = weighted_mean_and_z([7136, 6600, 6840, 6632], [125, 103, 121, 132])
    r_g = g[g["tic"] == 394340319].iloc[0]
    r_c = c[c["tic_id"] == 394340319].iloc[0]
    r_rp_rjup = math.sqrt(r_wm * 1e-6) * float(r_g["radius_gspphot_rsun"]) * (R_SUN / R_JUP_EQ)
    r_a_r_kep = kepler_a_over_r(3.037250, float(r_g["mass_gspphot_msun"]), float(r_g["radius_gspphot_rsun"]))
    r_k = math.sqrt(r_wm * 1e-6)
    r_t14_expected_b0_h = (3.037250 / math.pi) * math.asin((1.0 + r_k) / r_a_r_kep) * 24.0

    # 3. Live independent NASA Exoplanet Archive catalogue check (2026-12-04) + positive controls
    ps_check = query_nea_tap(
        "select tic_id, pl_name from ps where tic_id in ('TIC 356584675','TIC 394340319','TIC 230982885')"
    )
    toi_check = query_nea_tap(
        "select tid, toi, tfopwg_disp from toi where tid in (356584675,394340319,394657039)"
    )

    return {
        "hero_TIC_356584675": {
            "bg_sap_weighted_mean_ppm": round(h_wm, 2),
            "bg_sap_weighted_err_ppm": round(h_err, 2),
            "bg_sap_sector_z": [round(x, 3) for x in h_z],
            "bg_sap_chi2_dof2": round(h_chi2, 3),
            "bg_sap_s39_s65_pairwise_sigma": round(h_pair_s39_s65, 3),
            "raw_sap_s39_s65_pairwise_sigma": round(h_raw_pair, 3),
            "pdcsap_weighted_mean_ppm": round(h_pdc_wm, 2),
            "pdcsap_weighted_err_ppm": round(h_pdc_err, 2),
            "pdcsap_sector_z": [round(x, 3) for x in h_pdc_z],
            "csv_discovery_centroid_px": float(h_c["centroid_offset_px"]),
            "csv_discovery_centroid_sigma": float(h_c["centroid_offset_sigma"]),
            "gaia_dr4_source_id": str(h_g["gaia_dr4_source_id"]),
            "gaia_dr4_ruwe": round(float(h_g["ruwe"]), 4),
            "gaia_dr4_nss": "" if pd.isna(h_g["nss_two_body_orbit"]) else str(h_g["nss_two_body_orbit"]),
            "gaia_dr4_vari": "" if pd.isna(h_g["vari_best_class"]) else str(h_g["vari_best_class"]),
            "gaia_dr4_radius_rsun": float(h_g["radius_gspphot_rsun"]),
            "gaia_dr4_mass_msun": float(h_g["mass_gspphot_msun"]),
            "gaia_dr4_teff_k": round(float(h_g["teff_gspphot_k"]), 2),
            "gaia_dr4_logg": float(h_g["logg_gspphot"]),
            "gaia_dr4_parallax_snr": float(h_g["parallax_snr"]),
            "physics_kepler_a_over_r": round(a_r_kep, 3),
            "physics_seager_b": round(b_est, 3),
            "physics_seager_a_over_r": round(a_r_tr, 3),
            "physics_density_ratio_fitted_b": round(rho_ratio_fitted_b, 2),
            "physics_density_ratio_b0": round(rho_ratio_b0, 2),
            "physics_expected_b0_duration_h": round(t14_expected_b0_h, 2),
            "physics_expected_halfP_b0_duration_h": round(t14_expected_halfp_b0_h, 2),
            "nea_ps_hits_live": int((ps_check["tic_id"] == "TIC 356584675").sum()),
            "nea_toi_hits_live": int((toi_check["tid"] == 356584675).sum()),
        },
        "reserve_TIC_394340319": {
            "pdcsap_weighted_mean_ppm": round(r_wm, 2),
            "pdcsap_weighted_err_ppm": round(r_err, 2),
            "pdcsap_sector_z": [round(x, 3) for x in r_z],
            "pdcsap_chi2_dof3": round(r_chi2, 3),
            "implied_rp_rjup_if_planet_dr4": round(r_rp_rjup, 3),
            "physics_kepler_a_over_r": round(r_a_r_kep, 3),
            "physics_expected_b0_duration_h": round(r_t14_expected_b0_h, 2),
            "csv_discovery_centroid_px": float(r_c["centroid_offset_px"]),
            "csv_discovery_centroid_sigma": float(r_c["centroid_offset_sigma"]),
            "gaia_dr4_ruwe_masked": bool(pd.isna(r_g["ruwe"])),
            "gaia_dr4_nss": str(r_g["nss_two_body_orbit"]),
            "gaia_dr4_radius_rsun": float(r_g["radius_gspphot_rsun"]),
            "gaia_dr4_mass_msun": float(r_g["mass_gspphot_msun"]),
            "gaia_dr4_teff_k": round(float(r_g["teff_gspphot_k"]), 2),
            "gaia_dr4_logg": float(r_g["logg_gspphot"]),
            "nea_ps_hits_live": int((ps_check["tic_id"] == "TIC 394340319").sum()),
            "nea_toi_hits_live": int((toi_check["tid"] == 394340319).sum()),
        },
        "nea_positive_controls": {
            "ps_control_TIC_230982885_rows": int((ps_check["tic_id"] == "TIC 230982885").sum()),
            "toi_control_TIC_394657039_rows": int((toi_check["tid"] == 394657039).sum()),
        },
    }


def audit_gaia_dr4():
    g = pd.read_csv(DATA_DIR / "gaia_dr4_crossmatch.csv")
    c = pd.read_csv(DATA_DIR / "centroid_clean_candidates.csv")

    ruwe_gt_14 = g[g["ruwe"] > 1.4].sort_values("ruwe", ascending=False)
    nss = g[g["nss_two_body_orbit"] == "YES"]
    ecl = g[g["vari_best_class"] == "ECL"]
    ecl_and_nss = g[(g["vari_best_class"] == "ECL") & (g["nss_two_body_orbit"] == "YES")]
    vari_counts = g["vari_best_class"].value_counts(dropna=False).to_dict()
    exo_hits = g["gaia_dr4_exoplanet_candidate"].dropna()
    exo_hits_nonempty = [x for x in exo_hits if str(x).strip() != ""]

    # Cross-check 40 periodic TICs in Gaia DR4 CSV vs 40 NOT IN ARCHIVE in centroid_clean_candidates.csv
    gaia_periodic_tics = set(g[g["kind"] == "periodic"]["tic"].astype(int).tolist())
    csv_uncat_tics = set(c[c["catalog_status_2026_12_01"] == "NOT IN ARCHIVE"]["tic_id"].astype(int).tolist())

    missing_gsp = g[g["radius_gspphot_rsun"].isna()]["tic"].astype(int).tolist()
    neg_plx = g[g["parallax_mas"] < 0][["tic", "parallax_mas", "parallax_snr"]].to_dict("records")

    out = {
        "n_rows": int(len(g)),
        "n_unique_tic": int(g["tic"].nunique()),
        "kind_counts": g["kind"].value_counts().to_dict(),
        "n_matched_dr4_source_id": int(g["gaia_dr4_source_id"].notna().sum()),
        "sep_median_arcsec": round(float(g["sep_arcsec"].median()), 3),
        "sep_max_arcsec": round(float(g["sep_arcsec"].max()), 3),
        "n_with_gspphot_radius": int(g["radius_gspphot_rsun"].notna().sum()),
        "n_with_gspphot_teff": int(g["teff_gspphot_k"].notna().sum()),
        "n_with_gspphot_mass": int(g["mass_gspphot_msun"].notna().sum()),
        "missing_gspphot_tics": missing_gsp,
        "n_ruwe_gt_1_4": int(len(ruwe_gt_14)),
        "ruwe_gt_1_4_table": ruwe_gt_14[["tic", "ruwe", "kind"]].to_dict("records"),
        "n_ruwe_masked_missing": int(g["ruwe"].isna().sum()),
        "n_nss_two_body_orbit": int(len(nss)),
        "n_vari_ecl": int(len(ecl)),
        "vari_ecl_by_kind": ecl["kind"].value_counts().to_dict(),
        "n_ecl_and_nss": int(len(ecl_and_nss)),
        "vari_class_counts": {str(k): int(v) for k, v in vari_counts.items()},
        "n_gaia_exoplanet_candidates": int(len(exo_hits_nonempty)),
        "negative_parallax_targets": neg_plx,
        "periodic_40_matches_centroid_clean_uncatalogued_exact": bool(gaia_periodic_tics == csv_uncat_tics),
        "summary_matches_GAIA_DR4_md_exact": bool(
            len(g) == 79
            and int(g["gaia_dr4_source_id"].notna().sum()) == 79
            and int(g["radius_gspphot_rsun"].notna().sum()) == 78
            and len(ruwe_gt_14) == 8
            and int(g["ruwe"].isna().sum()) == 28
            and len(nss) == 35
            and len(ecl) == 18
            and len(ecl_and_nss) == 12
            and len(exo_hits_nonempty) == 0
        ),
    }
    return out


def main():
    res = {
        "audit_date_utc": "2026-12-04",
        "task1_funnel": audit_funnel(),
        "task2_kills": audit_kills(),
        "task3_gaia_dr4": audit_gaia_dr4(),
    }
    out_path = RESULTS_DIR / "sky_verification_results.json"
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
