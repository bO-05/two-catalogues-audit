"""
Deeper Dig Step 1: Physics density-ratio screen and Gaia DR4 flag ranking
for the 37 remaining uncatalogued periodic TESS transit candidates.

Exclusions (previously dispositioned; not re-run):
- TIC 356584675 (KILLED 2026-12-04: TRICERATOPS FPP >= 0.918, 42/42 runs)
- TIC 394340319 (KILLED 2026-12-04: TRICERATOPS FPP = 1.0000, 20/20 runs)
- TIC 320913313 (DEMOTED 2026-12-03: grazing V-shaped 10,855 ppm likely EB)
"""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
REPO_ROOT = ROOT.parent

EXCLUDED_TICS = {356584675, 394340319, 320913313}

# IAU 2015 nominal solar constants
G_SI = 6.67430e-11
M_SUN = 1.98847e30
R_SUN = 6.957e8
DAY_SEC = 86400.0
RHO_SUN_CGS = (M_SUN / ((4.0 / 3.0) * math.pi * (R_SUN ** 3))) / 1000.0  # ~1.408 g/cm^3


def compute_density_metrics(period_d, duration_h, depth_ppm, m_star_msun, r_star_rsun):
    """
    Seager & Mallen-Ornelas (2003) circular-orbit transit-implied stellar density at b=0
    vs Gaia DR4 catalogue stellar density from M* and R*.
    """
    p_sec = period_d * DAY_SEC
    t14_d = duration_h / 24.0
    k = math.sqrt(max(0.0, depth_ppm * 1e-6))

    # Exact b=0 a/R* = (1 + k) / sin(pi * T14 / P)
    sin_term = math.sin(math.pi * t14_d / period_d)
    a_r_tr_b0 = (1.0 + k) / sin_term

    # Implied stellar density (kg/m^3 -> g/cm^3)
    rho_imp_si = (3.0 * math.pi / (G_SI * (p_sec ** 2))) * (a_r_tr_b0 ** 3)
    rho_imp_cgs = rho_imp_si / 1000.0

    # Catalogue stellar density from Gaia DR4 M* and R*
    if pd.isna(m_star_msun) or pd.isna(r_star_rsun) or r_star_rsun <= 0 or m_star_msun <= 0:
        return np.nan, np.nan, np.nan, np.nan, np.nan, np.nan

    a_m = (G_SI * (m_star_msun * M_SUN) * (p_sec ** 2) / (4.0 * math.pi ** 2)) ** (1.0 / 3.0)
    a_r_kep = a_m / (r_star_rsun * R_SUN)
    rho_cat_si = (m_star_msun * M_SUN) / ((4.0 / 3.0) * math.pi * ((r_star_rsun * R_SUN) ** 3))
    rho_cat_cgs = rho_cat_si / 1000.0

    rho_ratio = rho_imp_cgs / rho_cat_cgs  # Identical to (a_r_tr_b0 / a_r_kep)**3
    arg = min(1.0, (1.0 + k) / a_r_kep)
    t14_expected_b0_h = (period_d / math.pi) * math.asin(arg) * 24.0
    return rho_imp_cgs, rho_cat_cgs, rho_ratio, a_r_tr_b0, a_r_kep, t14_expected_b0_h


def main():
    uncat = pd.read_csv(DATA_DIR / "uncatalogued_survivors.csv")
    gaia = pd.read_csv(DATA_DIR / "gaia_dr4_crossmatch.csv")
    gaia_p = gaia[gaia["kind"] == "periodic"].copy()

    assert len(uncat) == 40, f"Expected 40 uncatalogued rows, got {len(uncat)}"
    df = uncat[~uncat["tic_id"].isin(EXCLUDED_TICS)].copy()
    assert len(df) == 37, f"Expected 37 targets after exclusions, got {len(df)}"

    m = df.merge(gaia_p, left_on="tic_id", right_on="tic", how="left", validate="one_to_one")
    assert len(m) == 37

    rows = []
    for _, r in m.iterrows():
        rho_imp, rho_cat, ratio, ar_tr, ar_kep, t14_exp = compute_density_metrics(
            float(r["period_d"]),
            float(r["duration_h"]),
            float(r["depth_ppm"]),
            r["mass_gspphot_msun"],
            r["radius_gspphot_rsun"],
        )

        ruwe_val = float(r["ruwe"]) if pd.notna(r["ruwe"]) else np.nan
        flag_ruwe = bool(pd.notna(ruwe_val) and ruwe_val > 1.4)
        flag_nss = bool(str(r["nss_two_body_orbit"]).strip().upper() == "YES") if pd.notna(r["nss_two_body_orbit"]) else False
        flag_ecl = bool(str(r["vari_best_class"]).strip().upper() == "ECL") if pd.notna(r["vari_best_class"]) else False
        is_suspect = flag_ruwe or flag_nss or flag_ecl

        flag_list = []
        if flag_ruwe:
            flag_list.append(f"RUWE={ruwe_val:.2f}")
        if flag_nss:
            flag_list.append("NSS")
        if flag_ecl:
            flag_list.append("ECL")

        ruwe_masked = bool(pd.isna(ruwe_val))
        neg_plx = bool(pd.notna(r["parallax_mas"]) and float(r["parallax_mas"]) < 0)
        notes = []
        if ruwe_masked:
            notes.append("RUWE_masked")
        if neg_plx:
            notes.append(f"neg_plx(G={float(r['g_mag']):.2f})")
        if pd.notna(r["vari_best_class"]) and str(r["vari_best_class"]).strip() not in ("", "ECL"):
            notes.append(f"vari={r['vari_best_class']}")

        dist_log10 = abs(math.log10(ratio)) if (pd.notna(ratio) and ratio > 0) else float("inf")
        dist_linear = abs(ratio - 1.0) if pd.notna(ratio) else float("inf")

        rows.append({
            "tic_id": int(r["tic_id"]),
            "sector": int(r["sector"]),
            "tmag": round(float(r["tmag"]), 3),
            "period_d": round(float(r["period_d"]), 6),
            "duration_h": round(float(r["duration_h"]), 3),
            "expected_b0_dur_h": round(float(t14_exp), 2) if pd.notna(t14_exp) else np.nan,
            "pack_depth_ppm_biased_low": round(float(r["depth_ppm"]), 1),
            "snr": round(float(r["snr"]), 1),
            "n_transits": int(round(float(r["n_transits"]))),
            "centroid_offset_px": round(float(r["centroid_offset_px"]), 3),
            "centroid_offset_sigma": round(float(r["centroid_offset_sigma"]), 2),
            "dr4_mass_msun": round(float(r["mass_gspphot_msun"]), 4) if pd.notna(r["mass_gspphot_msun"]) else np.nan,
            "dr4_radius_rsun": round(float(r["radius_gspphot_rsun"]), 4) if pd.notna(r["radius_gspphot_rsun"]) else np.nan,
            "dr4_teff_k": round(float(r["teff_gspphot_k"]), 1) if pd.notna(r["teff_gspphot_k"]) else np.nan,
            "dr4_logg": round(float(r["logg_gspphot"]), 4) if pd.notna(r["logg_gspphot"]) else np.nan,
            "dr4_ruwe": round(ruwe_val, 4) if pd.notna(ruwe_val) else np.nan,
            "dr4_nss": "YES" if flag_nss else "",
            "dr4_vari_class": str(r["vari_best_class"]) if pd.notna(r["vari_best_class"]) else "",
            "dr4_g_mag": round(float(r["g_mag"]), 3) if pd.notna(r["g_mag"]) else np.nan,
            "dr4_sep_arcsec": round(float(r["sep_arcsec"]), 2) if pd.notna(r["sep_arcsec"]) else np.nan,
            "rho_implied_b0_cgs": round(float(rho_imp), 4) if pd.notna(rho_imp) else np.nan,
            "rho_cat_dr4_cgs": round(float(rho_cat), 4) if pd.notna(rho_cat) else np.nan,
            "rho_ratio_b0": round(float(ratio), 3) if pd.notna(ratio) else np.nan,
            "abs_log10_ratio": round(float(dist_log10), 4),
            "abs_linear_diff_1": round(float(dist_linear), 4),
            "a_over_r_tr_b0": round(float(ar_tr), 3) if pd.notna(ar_tr) else np.nan,
            "a_over_r_kep": round(float(ar_kep), 3) if pd.notna(ar_kep) else np.nan,
            "is_gaia_suspect": is_suspect,
            "gaia_suspect_flags": ";".join(flag_list) if flag_list else "NONE",
            "ruwe_masked": ruwe_masked,
            "extra_notes": ";".join(notes),
        })

    out = pd.DataFrame(rows)

    # Primary ranking per protocol:
    # 1. Flag-free first (is_gaia_suspect == False)
    # 2. Density ratio closest to 1 in multiplicative sense (abs_log10_ratio ascending)
    # 3. SNR descending
    out = out.sort_values(
        by=["is_gaia_suspect", "abs_log10_ratio", "snr"],
        ascending=[True, True, False],
    ).reset_index(drop=True)
    out.insert(0, "rank", range(1, len(out) + 1))

    # Also compute linear-distance rank for transparency
    lin_order = out.sort_values(
        by=["is_gaia_suspect", "abs_linear_diff_1", "snr"],
        ascending=[True, True, False],
    )["tic_id"].tolist()
    lin_rank_map = {tid: idx + 1 for idx, tid in enumerate(lin_order)}
    out["rank_linear_diff"] = out["tic_id"].map(lin_rank_map)

    out.to_csv(ROOT / "step1_ranked_37_targets.csv", index=False)

    # Print full ranked table
    cols_show = [
        "rank", "rank_linear_diff", "tic_id", "sector", "tmag", "period_d", "duration_h",
        "expected_b0_dur_h", "snr", "dr4_radius_rsun", "dr4_mass_msun", "dr4_ruwe",
        "rho_ratio_b0", "gaia_suspect_flags", "extra_notes"
    ]
    print("================ FULL 37-TARGET PHYSICS & GAIA DR4 RANKED SCREEN ================")
    print(out[cols_show].to_string(index=False))

    n_clean = int((~out["is_gaia_suspect"]).sum())
    n_susp = int(out["is_gaia_suspect"].sum())
    print(f"\nSummary: 37 screened -> {n_clean} flag-free, {n_susp} Gaia-flagged suspects.")
    print("Flag-free top 10 (by log10 proximity to ratio=1):")
    print(out[~out["is_gaia_suspect"]][cols_show].to_string(index=False))


if __name__ == "__main__":
    main()
