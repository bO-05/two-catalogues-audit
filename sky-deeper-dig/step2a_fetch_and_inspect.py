"""
Deeper Dig Step 2a: Fetch TESS SPOC/TESS-SPOC light curves for the top 3 ranked
candidates (TIC 438467637, TIC 279569707, TIC 309658221), perform live NASA
Exoplanet Archive catalogue check, refine ephemerides (t0, P), measure unbiased
transit depths (unflattened PDCSAP and 0.7 d SG-flattened, QUALITY==0, no
sigma-clip), and inspect folded profiles before running multi-run TRICERATOPS.
"""

import json
import math
from io import StringIO
from pathlib import Path

import lightkurve as lk
import numpy as np
import pandas as pd
import requests
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CACHE_DIR = Path("/home/user/tess_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def query_nea_tap(adql):
    r = requests.get(
        "https://exoplanetarchive.ipac.caltech.edu/TAP/sync",
        params={"query": adql, "format": "csv"},
        timeout=30,
    )
    r.raise_for_status()
    return pd.read_csv(StringIO(r.text))


def sg_flatten_07d(time_d, flux, window_d=0.7, polyorder=2):
    """Savitzky-Golay 0.7 d flatten per sector, no sigma-clipping (matching Dec 4 runbook)."""
    dt = float(np.median(np.diff(time_d)))
    win = int(round(window_d / dt))
    if win % 2 == 0:
        win += 1
    win = max(polyorder + 2 if (polyorder + 2) % 2 == 1 else polyorder + 3, win)
    # Split across data gaps > 0.3 d to avoid edge artifacts
    gaps = np.where(np.diff(time_d) > 0.3)[0] + 1
    chunks = np.split(np.arange(len(time_d)), gaps)
    trend = np.ones_like(flux, dtype=float)
    for idx in chunks:
        if len(idx) >= win:
            trend[idx] = savgol_filter(flux[idx], window_length=win, polyorder=polyorder)
        elif len(idx) >= polyorder + 3:
            w_local = len(idx) if len(idx) % 2 == 1 else len(idx) - 1
            trend[idx] = savgol_filter(flux[idx], window_length=w_local, polyorder=polyorder)
        else:
            trend[idx] = np.nanmedian(flux[idx])
    return flux / trend


def find_best_t0_and_period(time_d, flux_flat, p_init, dur_h):
    """Find precise mid-transit epoch t0 (and refine P slightly if multi-transit)."""
    # Coarse phase scan over 2000 steps in [0, P)
    t_ref = float(time_d[0])
    dur_d = dur_h / 24.0
    phases = np.linspace(0.0, p_init, 1500, endpoint=False)
    rel_t = time_d - t_ref
    best_depth = -1.0
    best_ph = 0.0
    for ph in phases:
        dt = ((rel_t - ph + 0.5 * p_init) % p_init) - 0.5 * p_init
        in_tr = np.abs(dt) <= 0.4 * dur_d
        if np.sum(in_tr) < 5:
            continue
        d = 1.0 - float(np.nanmedian(flux_flat[in_tr]))
        if d > best_depth:
            best_depth = d
            best_ph = ph
    t0 = t_ref + best_ph

    # Fine scan for t0 within +-0.04 d
    fine_offsets = np.linspace(-0.04, 0.04, 401)
    best_score = -1.0
    best_off = 0.0
    for off in fine_offsets:
        dt = ((time_d - (t0 + off) + 0.5 * p_init) % p_init) - 0.5 * p_init
        in_tr = np.abs(dt) <= 0.35 * dur_d
        if np.sum(in_tr) < 5:
            continue
        d = 1.0 - float(np.nanmedian(flux_flat[in_tr]))
        if d > best_score:
            best_score = d
            best_off = off
    t0 += best_off
    return float(t0), float(best_score)


def measure_transit_stats(time_d, flux, t0, p_orb, dur_h):
    """Measure primary depth, central depth, odd/even, and phase-0.5 secondary."""
    dur_d = dur_h / 24.0
    dt = ((time_d - t0 + 0.5 * p_orb) % p_orb) - 0.5 * p_orb
    cycle = np.round((time_d - t0) / p_orb).astype(int)

    in_tr = np.abs(dt) <= 0.5 * dur_d
    in_core = np.abs(dt) <= 0.25 * dur_d
    # Out-of-transit: exclude primary (|dt| < dur_d) and secondary (|dt - P/2| < dur_d)
    dt_sec = ((time_d - (t0 + 0.5 * p_orb) + 0.5 * p_orb) % p_orb) - 0.5 * p_orb
    oot = (np.abs(dt) > 1.2 * dur_d) & (np.abs(dt_sec) > 1.2 * dur_d)

    oot_med = float(np.nanmedian(flux[oot]))
    oot_mad = 1.4826 * float(np.nanmedian(np.abs(flux[oot] - oot_med)))

    def depth_and_err(mask):
        n = int(np.sum(mask))
        if n < 3:
            return np.nan, np.nan, n
        med = float(np.nanmedian(flux[mask]))
        mad = 1.4826 * float(np.nanmedian(np.abs(flux[mask] - med)))
        # Uncertainty of median ~ 1.253 * sigma / sqrt(n)
        err = 1.253 * max(mad, oot_mad) / math.sqrt(n)
        oot_err = 1.253 * oot_mad / math.sqrt(max(1, int(np.sum(oot))))
        return (oot_med - med) * 1e6, math.hypot(err, oot_err) * 1e6, n

    d_full, e_full, n_full = depth_and_err(in_tr)
    d_core, e_core, n_core = depth_and_err(in_core)

    odd_mask = in_tr & ((cycle % 2) != 0)
    even_mask = in_tr & ((cycle % 2) == 0)
    d_odd, e_odd, n_odd = depth_and_err(odd_mask)
    d_even, e_even, n_even = depth_and_err(even_mask)
    oe_sigma = (d_odd - d_even) / math.hypot(e_odd, e_even) if (e_odd > 0 and e_even > 0) else np.nan

    sec_narrow = np.abs(dt_sec) <= 0.5 * dur_d
    sec_broad = np.abs(dt_sec) <= 0.15
    d_sec_n, e_sec_n, n_sec_n = depth_and_err(sec_narrow)
    d_sec_b, e_sec_b, n_sec_b = depth_and_err(sec_broad)

    return {
        "depth_full_ppm": round(d_full, 1),
        "depth_full_err_ppm": round(e_full, 1),
        "n_in_tr": n_full,
        "depth_core_ppm": round(d_core, 1),
        "depth_core_err_ppm": round(e_core, 1),
        "oot_scatter_ppm": round(oot_mad * 1e6, 1),
        "odd_ppm": round(d_odd, 1),
        "odd_err_ppm": round(e_odd, 1),
        "even_ppm": round(d_even, 1),
        "even_err_ppm": round(e_even, 1),
        "odd_even_diff_ppm": round(d_odd - d_even, 1),
        "odd_even_sigma": round(oe_sigma, 2),
        "sec_narrow_ppm": round(d_sec_n, 1),
        "sec_narrow_err_ppm": round(e_sec_n, 1),
        "sec_narrow_sigma": round(d_sec_n / e_sec_n, 2) if e_sec_n > 0 else np.nan,
        "sec_broad_015d_ppm": round(d_sec_b, 1),
        "sec_broad_015d_err_ppm": round(e_sec_b, 1),
        "sec_broad_015d_sigma": round(d_sec_b / e_sec_b, 2) if e_sec_b > 0 else np.nan,
    }


def fetch_best_lc(tic, preferred_sector):
    """Fetch highest-cadence SPOC / TESS-SPOC PDCSAP light curve cleanly."""
    # Try SPOC 120s in preferred sector first, then SPOC any sector, then TESS-SPOC
    for author, sec_filter in [
        ("SPOC", preferred_sector),
        ("TESS-SPOC", preferred_sector),
        ("SPOC", None),
        ("TESS-SPOC", None),
        ("QLP", preferred_sector),
    ]:
        kwargs = {"mission": "TESS", "author": author}
        if sec_filter is not None:
            kwargs["sector"] = sec_filter
        sr = lk.search_lightcurve(f"TIC {tic}", **kwargs)
        if len(sr) > 0:
            # Prefer 120s / 200s cadence over 1800s if multiple exist
            tab = sr.table.to_pandas()
            best_idx = int(tab["exptime"].astype(float).idxmin())
            lc = sr[best_idx].download(download_dir=str(CACHE_DIR))
            actual_sec = int(lc.meta.get("SECTOR", sec_filter or -1))
            exptime_s = float(tab.iloc[best_idx]["exptime"])
            return lc, author, actual_sec, exptime_s
    raise RuntimeError(f"No TESS light curve found for TIC {tic}")


def main():
    ranked = pd.read_csv(ROOT / "step1_ranked_37_targets.csv")
    top3 = ranked.head(3).copy()

    # Live NASA Exoplanet Archive check on top 3
    tics = [int(x) for x in top3["tic_id"].tolist()]
    ps_in = ",".join(f"'TIC {t}'" for t in tics)
    tid_in = ",".join(str(t) for t in tics)
    ps_hits = query_nea_tap(f"select tic_id, pl_name from ps where tic_id in ({ps_in},'TIC 230982885')")
    toi_hits = query_nea_tap(f"select tid, toi, tfopwg_disp from toi where tid in ({tid_in},394657039)")
    print("Live NEA PS check:", ps_hits.to_dict("records"))
    print("Live NEA TOI check:", toi_hits.to_dict("records"))

    summary = {}
    for _, r in top3.iterrows():
        tic = int(r["tic_id"])
        disc_sec = int(r["sector"])
        p_orb = float(r["period_d"])
        dur_h = float(r["duration_h"])

        lc, author, actual_sec, exptime_s = fetch_best_lc(tic, disc_sec)
        # Apply QUALITY == 0 and PDCSAP_FLUX (fallback flux)
        qual = np.asarray(lc["quality"].value) if "quality" in lc.colnames else np.zeros(len(lc), dtype=int)
        flux_col = "pdcsap_flux" if "pdcsap_flux" in lc.colnames else "flux"
        t_raw = np.asarray(lc.time.value, dtype=float)
        f_raw = np.asarray(lc[flux_col].value, dtype=float)
        mask = (qual == 0) & np.isfinite(t_raw) & np.isfinite(f_raw) & (f_raw > 0)
        t_clean = t_raw[mask]
        f_clean = f_raw[mask] / float(np.nanmedian(f_raw[mask]))
        f_flat = sg_flatten_07d(t_clean, f_clean, window_d=0.7, polyorder=2)

        t0, peak_d = find_best_t0_and_period(t_clean, f_flat, p_orb, dur_h)
        stats_flat = measure_transit_stats(t_clean, f_flat, t0, p_orb, dur_h)
        stats_raw = measure_transit_stats(t_clean, f_clean, t0, p_orb, dur_h)

        # Save clean per-cadence table for Step 2 & Step 3
        lc_df = pd.DataFrame({
            "time_btjd": t_clean,
            "flux_pdcsap_norm": f_clean,
            "flux_sg07_flat": f_flat,
        })
        lc_df.to_csv(CACHE_DIR / f"tic_{tic}_sec{actual_sec}_clean.csv", index=False)

        # Also check a second sector if available to verify signal persists multi-sector!
        info = {
            "tic_id": tic,
            "rank": int(r["rank"]),
            "discovery_sector": disc_sec,
            "fetched_sector": actual_sec,
            "author": author,
            "exptime_s": exptime_s,
            "flux_column": flux_col,
            "n_cadences_q0": int(len(t_clean)),
            "period_d": p_orb,
            "pack_duration_h": dur_h,
            "pack_depth_ppm_biased_low": float(r["pack_depth_ppm_biased_low"]),
            "t0_btjd": round(t0, 6),
            "dr4_mass_msun": float(r["dr4_mass_msun"]),
            "dr4_radius_rsun": float(r["dr4_radius_rsun"]),
            "dr4_teff_k": float(r["dr4_teff_k"]),
            "dr4_logg": float(r["dr4_logg"]),
            "nea_ps_hits_live": int((ps_hits["tic_id"] == f"TIC {tic}").sum()),
            "nea_toi_hits_live": int((toi_hits["tid"] == tic).sum()),
            "stats_sg07_flat": stats_flat,
            "stats_unflattened_pdcsap": stats_raw,
        }
        summary[str(tic)] = info
        print(f"\n=== TIC {tic} (Rank {int(r['rank'])}, {author} S{actual_sec}, {exptime_s:.0f}s, n={len(t_clean)}) ===")
        print("  SG-0.7d flat:", stats_flat)
        print("  Unflattened :", stats_raw)

    (ROOT / "step2a_lc_inspection.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
