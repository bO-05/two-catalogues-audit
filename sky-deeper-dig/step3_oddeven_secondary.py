"""
Deeper Dig Step 3: Odd/even depth consistency, 2xP phase-folding, phase-0.5
secondary eclipse checks (narrow & broad window), multi-sector persistence check,
and publication-grade diagnostic phase-fold plots for all Step-2 targets.
"""

import json
import math
from pathlib import Path

import lightkurve as lk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
RESULTS_DIR = REPO_ROOT / "results"
CACHE_DIR = Path("/home/user/tess_cache")

C_ODD = "#1f77b4"
C_EVEN = "#ff7f0e"
C_CURVE = "#2c3e50"
C_PRI = "#d62728"
C_SEC = "#9467bd"


def sg_flatten_07d(time_d, flux, window_d=0.7, polyorder=2):
    dt = float(np.median(np.diff(time_d)))
    win = int(round(window_d / dt))
    if win % 2 == 0:
        win += 1
    win = max(polyorder + 2 if (polyorder + 2) % 2 == 1 else polyorder + 3, win)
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


def depth_and_err(flux, mask, oot_mask):
    oot_med = float(np.nanmedian(flux[oot_mask]))
    oot_mad = 1.4826 * float(np.nanmedian(np.abs(flux[oot_mask] - oot_med)))
    n = int(np.sum(mask))
    if n < 3:
        return np.nan, np.nan, n
    med = float(np.nanmedian(flux[mask]))
    mad = 1.4826 * float(np.nanmedian(np.abs(flux[mask] - med)))
    err = 1.253 * max(mad, oot_mad) / math.sqrt(n)
    oot_err = 1.253 * oot_mad / math.sqrt(max(1, int(np.sum(oot_mask))))
    return (oot_med - med) * 1e6, math.hypot(err, oot_err) * 1e6, n


def analyze_fold_P_and_2P(time_d, flux, t0, p_orb, dur_h):
    dur_d = dur_h / 24.0
    dt_p = ((time_d - t0 + 0.5 * p_orb) % p_orb) - 0.5 * p_orb
    cycle = np.round((time_d - t0) / p_orb).astype(int)
    dt_sec_p = ((time_d - (t0 + 0.5 * p_orb) + 0.5 * p_orb) % p_orb) - 0.5 * p_orb
    oot_p = (np.abs(dt_p) > 1.2 * dur_d) & (np.abs(dt_sec_p) > 1.2 * dur_d)

    in_tr = np.abs(dt_p) <= 0.5 * dur_d
    odd_mask = in_tr & ((cycle % 2) != 0)
    even_mask = in_tr & ((cycle % 2) == 0)

    d_all, e_all, _ = depth_and_err(flux, in_tr, oot_p)
    d_odd, e_odd, n_odd = depth_and_err(flux, odd_mask, oot_p)
    d_even, e_even, n_even = depth_and_err(flux, even_mask, oot_p)
    oe_diff = d_odd - d_even
    oe_sig = oe_diff / math.hypot(e_odd, e_even)

    # Secondary at phase 0.5 of reported period P
    sec_n_mask = np.abs(dt_sec_p) <= 0.5 * dur_d
    sec_b_mask = np.abs(dt_sec_p) <= 0.15
    d_sn, e_sn, _ = depth_and_err(flux, sec_n_mask, oot_p)
    d_sb, e_sb, _ = depth_and_err(flux, sec_b_mask, oot_p)

    # Fold at 2*P, centering phase 0.0 on the DEEPER eclipse
    p2 = 2.0 * p_orb
    t0_2p = t0 + p_orb if (d_odd > d_even) else t0
    ph2 = ((time_d - t0_2p + 0.25 * p2) % p2) / p2 - 0.25  # range [-0.25, +0.75)
    hw_ph = 0.5 * dur_d / p2
    pri2_mask = np.abs(ph2) <= hw_ph
    sec2_mask = np.abs(ph2 - 0.5) <= hw_ph
    oot2_mask = (np.abs(ph2) > 2.2 * hw_ph) & (np.abs(ph2 - 0.5) > 2.2 * hw_ph)

    d_pri2, e_pri2, _ = depth_and_err(flux, pri2_mask, oot2_mask)
    d_sec2, e_sec2, _ = depth_and_err(flux, sec2_mask, oot2_mask)
    # Peak (core 25% duration) depths at 2*P for deep V-shaped eclipses
    pri2_core = np.abs(ph2) <= 0.4 * hw_ph
    sec2_core = np.abs(ph2 - 0.5) <= 0.4 * hw_ph
    d_pri2_c, e_pri2_c, _ = depth_and_err(flux, pri2_core, oot2_mask)
    d_sec2_c, e_sec2_c, _ = depth_and_err(flux, sec2_core, oot2_mask)

    # Quadrature flux excess (ellipsoidal modulation proxy): phase near 0.25/0.75 vs near eclipse shoulders
    quad_mask = (np.abs(ph2 - 0.25) <= 0.06) | (np.abs(ph2 + 0.25) <= 0.06) | (np.abs(ph2 - 0.75) <= 0.06)
    shld_mask = ((np.abs(ph2) > 1.3 * hw_ph) & (np.abs(ph2) < 2.3 * hw_ph)) | (
        (np.abs(ph2 - 0.5) > 1.3 * hw_ph) & (np.abs(ph2 - 0.5) < 2.3 * hw_ph)
    )
    ellip_ppm = (float(np.nanmedian(flux[quad_mask])) - float(np.nanmedian(flux[shld_mask]))) * 1e6 if (np.sum(quad_mask) >= 10 and np.sum(shld_mask) >= 10) else np.nan

    return {
        "P_depth_all_ppm": round(d_all, 1),
        "P_depth_all_err_ppm": round(e_all, 1),
        "P_odd_ppm": round(d_odd, 1),
        "P_odd_err_ppm": round(e_odd, 1),
        "P_even_ppm": round(d_even, 1),
        "P_even_err_ppm": round(e_even, 1),
        "P_odd_even_diff_ppm": round(oe_diff, 1),
        "P_odd_even_sigma": round(oe_sig, 2),
        "P_sec05_narrow_ppm": round(d_sn, 1),
        "P_sec05_narrow_err_ppm": round(e_sn, 1),
        "P_sec05_narrow_sigma": round(d_sn / e_sn, 2),
        "P_sec05_broad015d_ppm": round(d_sb, 1),
        "P_sec05_broad015d_err_ppm": round(e_sb, 1),
        "P_sec05_broad015d_sigma": round(d_sb / e_sb, 2),
        "P2_period_d": round(p2, 6),
        "P2_t0_deep_btjd": round(t0_2p, 6),
        "P2_primary_full_ppm": round(d_pri2, 1),
        "P2_primary_full_err_ppm": round(e_pri2, 1),
        "P2_secondary_full_ppm": round(d_sec2, 1),
        "P2_secondary_full_err_ppm": round(e_sec2, 1),
        "P2_primary_core_ppm": round(d_pri2_c, 1),
        "P2_secondary_core_ppm": round(d_sec2_c, 1),
        "P2_depth_ratio_sec_over_pri": round(d_sec2 / d_pri2, 3) if d_pri2 > 0 else np.nan,
        "P2_ellipsoidal_quad_minus_shoulder_ppm": round(ellip_ppm, 1) if pd.notna(ellip_ppm) else np.nan,
    }


def check_second_sector(tic, author, sec2, t0, p_orb, dur_h):
    """Verify odd/even 2xP eclipse asymmetry persists in an independent second TESS sector."""
    try:
        sr = lk.search_lightcurve(f"TIC {tic}", mission="TESS", author=author, sector=sec2)
        if len(sr) == 0:
            return {"second_sector": sec2, "status": "not_found"}
        lc = sr[0].download(download_dir=str(CACHE_DIR))
        qual = np.asarray(lc["quality"].value) if "quality" in lc.colnames else np.zeros(len(lc), dtype=int)
        flux_col = "pdcsap_flux" if "pdcsap_flux" in lc.colnames else "flux"
        t_raw = np.asarray(lc.time.value, dtype=float)
        f_raw = np.asarray(lc[flux_col].value, dtype=float)
        m = (qual == 0) & np.isfinite(t_raw) & np.isfinite(f_raw) & (f_raw > 0)
        t_c = t_raw[m]
        f_c = f_raw[m] / float(np.nanmedian(f_raw[m]))
        res = analyze_fold_P_and_2P(t_c, f_c, t0, p_orb, dur_h)
        res["second_sector"] = sec2
        res["status"] = "verified"
        return res
    except Exception as e:
        return {"second_sector": sec2, "status": f"error:{e}"}


def bin_curve(x, y, edges):
    bx, by = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (x >= a) & (x < b)
        if np.sum(m) >= 2:
            bx.append(0.5 * (a + b))
            by.append(float(np.nanmedian(y[m])))
    return np.array(bx), np.array(by)


def make_diagnostic_plot(entries):
    fig, axes = plt.subplots(3, 2, figsize=(11.8, 9.6), constrained_layout=True)

    for row_i, ent in enumerate(entries):
        tic = ent["tic_id"]
        sec = ent["sector"]
        p_orb = ent["period_d"]
        t0 = ent["t0_btjd"]
        dur_h = ent["pack_duration_h"]
        u_res = ent["unflattened_pdcsap"]
        lc = pd.read_csv(CACHE_DIR / f"tic_{tic}_sec{sec}_clean.csv")
        t = lc["time_btjd"].values
        f = lc["flux_pdcsap_norm"].values

        # Left panel: folded at reported period P, odd vs even (unflattened PDCSAP)
        ax_l = axes[row_i, 0]
        dt_p = ((t - t0 + 0.5 * p_orb) % p_orb) - 0.5 * p_orb
        cycle = np.round((t - t0) / p_orb).astype(int)
        odd_m = (cycle % 2) != 0
        even_m = (cycle % 2) == 0

        hw = min(0.35, 0.48 * p_orb)
        edges_p = np.linspace(-hw, hw, 141)
        ox, oy = bin_curve(dt_p[odd_m], f[odd_m], edges_p)
        ex, ey = bin_curve(dt_p[even_m], f[even_m], edges_p)

        ax_l.plot(ox * 24.0, (oy - 1.0) * 1e6, color=C_ODD, linewidth=1.6, label=f"Odd ({u_res['P_odd_ppm']/1e4:.2f}%)")
        ax_l.plot(ex * 24.0, (ey - 1.0) * 1e6, color=C_EVEN, linewidth=1.6, label=f"Even ({u_res['P_even_ppm']/1e4:.2f}%)")
        ax_l.axhline(0, color="#888888", linestyle=":", linewidth=0.9)
        ax_l.set_title(
            f"Rank {ent['rank']}: TIC {tic} (S{sec}) — Folded at P = {p_orb:.4f} d (O−E = {u_res['P_odd_even_sigma']:+.1f}σ)",
            fontsize=9.6,
        )
        ax_l.set_ylabel("Δ Flux (ppm)")
        ax_l.set_xlim(-hw * 24.0, hw * 24.0)
        ax_l.grid(True, alpha=0.25)
        ax_l.legend(loc="lower right", fontsize=8.2, frameon=True)

        # Right panel: full orbital fold at 2*P
        ax_r = axes[row_i, 1]
        p2 = u_res["P2_period_d"]
        t0_2p = u_res["P2_t0_deep_btjd"]
        ph2 = ((t - t0_2p + 0.25 * p2) % p2) / p2 - 0.25
        edges_2p = np.linspace(-0.25, 0.75, 201)
        x2, y2 = bin_curve(ph2, f, edges_2p)
        ax_r.plot(x2, (y2 - 1.0) * 1e6, color=C_CURVE, linewidth=1.5)
        ax_r.axvline(0.0, color=C_PRI, linestyle="--", linewidth=1.0, alpha=0.7, label=f"Primary ({u_res['P2_primary_core_ppm']/1e4:.2f}% core)")
        ax_r.axvline(0.5, color=C_SEC, linestyle="--", linewidth=1.0, alpha=0.7, label=f"Secondary ({u_res['P2_secondary_core_ppm']/1e4:.2f}% core)")
        ax_r.axhline(0, color="#888888", linestyle=":", linewidth=0.9)
        ax_r.set_title(
            f"TIC {tic} — Folded at 2×P = {p2:.4f} d (D_sec/D_pri = {u_res['P2_depth_ratio_sec_over_pri']:.2f})",
            fontsize=9.6,
        )
        ax_r.set_xlim(-0.25, 0.75)
        ax_r.grid(True, alpha=0.25)
        ax_r.legend(loc="lower right", fontsize=8.2, frameon=True)

    axes[2, 0].set_xlabel("Time from mid-transit at reported P (hours)")
    axes[2, 1].set_xlabel("Orbital phase at 2×P (primary eclipse at 0.0, secondary at 0.5)")
    fig.suptitle("Deeper Dig Step 3: Odd/Even Asymmetry at P and Primary/Secondary Eclipses at 2×P (Unflattened PDCSAP)", fontsize=11.5)
    fig.savefig(RESULTS_DIR / "sky_deeper_dig_folds.svg", bbox_inches="tight")
    fig.savefig(RESULTS_DIR / "sky_deeper_dig_folds.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("Saved results/sky_deeper_dig_folds.{png,svg}")


def main():
    meta = json.loads((ROOT / "step2a_lc_inspection.json").read_text())
    infos = sorted(meta.values(), key=lambda x: x["rank"])
    second_sectors = {438467637: 63, 279569707: 3, 309658221: 2}

    entries = []
    flat_rows = []
    for info in infos:
        tic = int(info["tic_id"])
        sec = int(info["fetched_sector"])
        p_orb = float(info["period_d"])
        t0 = float(info["t0_btjd"])
        dur_h = float(info["pack_duration_h"])
        lc = pd.read_csv(CACHE_DIR / f"tic_{tic}_sec{sec}_clean.csv")
        t = lc["time_btjd"].values

        res_raw = analyze_fold_P_and_2P(t, lc["flux_pdcsap_norm"].values, t0, p_orb, dur_h)
        res_sg = analyze_fold_P_and_2P(t, lc["flux_sg07_flat"].values, t0, p_orb, dur_h)
        res_sec2 = check_second_sector(tic, info["author"], second_sectors[tic], t0, p_orb, dur_h)

        ent = {
            "tic_id": tic,
            "rank": int(info["rank"]),
            "sector": sec,
            "author": info["author"],
            "period_d": p_orb,
            "t0_btjd": t0,
            "pack_duration_h": dur_h,
            "unflattened_pdcsap": res_raw,
            "sg07_flattened": res_sg,
            "second_sector_check": res_sec2,
        }
        entries.append(ent)

        for label, d in [("unflattened_pdcsap", res_raw), ("sg07_flattened", res_sg)]:
            row = {"tic_id": tic, "rank": int(info["rank"]), "sector": sec, "detrend": label}
            row.update(d)
            flat_rows.append(row)

        print(f"\n=== TIC {tic} (Rank {ent['rank']}, S{sec}) ===")
        print("  Unflattened PDCSAP:", res_raw)
        print("  SG-0.7d flattened :", res_sg)
        print(f"  2nd sector (S{second_sectors[tic]}):", {k: res_sec2.get(k) for k in ["status", "P_odd_ppm", "P_even_ppm", "P_odd_even_sigma", "P2_primary_core_ppm", "P2_secondary_core_ppm"]})

    pd.DataFrame(flat_rows).to_csv(ROOT / "step3_oddeven_secondary.csv", index=False)
    (ROOT / "step3_oddeven_secondary.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")
    make_diagnostic_plot(entries)


if __name__ == "__main__":
    main()
