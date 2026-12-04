"""
Deeper Dig Step 2: Multi-run TRICERATOPS 1.1.0 kill-gate on the top 3 ranked
uncatalogued periodic candidates (TIC 438467637, TIC 279569707, TIC 309658221).

Protocol matches dec4-killgate-results.md verbatim:
- Stellar inputs overridden with Gaia DR4 values (mass, rad, Teff, plx).
- Phase-folded, binned TESS PDCSAP light curves at reported period P, +-0.35 d,
  0.005 d bins (~140 bins), N=100,000 draws/run, serial mode (parallel=False).
- Two independent input constructions per target (matching dec4 Config C & A):
    * Config C: 0.7 d Savitzky-Golay flattened (no sigma-clip), median-binned (10 runs)
    * Config A: unflattened PDCSAP, mean-binned (5 runs)
- Fixed pass bar: FPP < 0.5 AND NFPP < 1e-3.
- Saves every single run to CSV and full per-target summary to JSON.
"""

import concurrent.futures
import json
import os
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm
import triceratops.triceratops as tr

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CACHE_DIR = Path("/home/user/tess_cache")

N_DRAWS = 100000
N_RUNS_CFG_C = 10
N_RUNS_CFG_A = 5


def build_binned_lc(lc_df, p_orb, t0, mode="C"):
    dt = ((lc_df["time_btjd"].values - t0 + 0.5 * p_orb) % p_orb) - 0.5 * p_orb
    fl = lc_df["flux_sg07_flat"].values if mode == "C" else lc_df["flux_pdcsap_norm"].values
    edges = np.arange(-0.35, 0.35 + 0.005, 0.005)
    tb, fb, eb = [], [], []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (dt >= a) & (dt < b)
        n = int(np.sum(m))
        if n >= 3:
            vals = fl[m]
            tb.append(0.5 * (a + b))
            if mode == "C":
                med = float(np.nanmedian(vals))
                mad = 1.4826 * float(np.nanmedian(np.abs(vals - med)))
                fb.append(med)
                eb.append(1.253 * mad / np.sqrt(n))
            else:
                fb.append(float(np.nanmean(vals)))
                eb.append(float(np.nanstd(vals, ddof=1)) / np.sqrt(n))
    tb, fb, eb = np.array(tb), np.array(fb), np.array(eb)
    # Re-normalize out-of-transit baseline (|t| > 0.15 d) to 1.0
    oot = np.abs(tb) > 0.18
    if np.sum(oot) >= 10:
        base = float(np.nanmedian(fb[oot])) if mode == "C" else float(np.nanmean(fb[oot]))
        fb = fb / base
    tdepth = max(1e-4, 1.0 - float(np.min(fb)))
    ferr = float(np.nanmedian(eb[oot])) if np.sum(oot) >= 10 else float(np.nanmedian(eb))
    return tb, fb, ferr, tdepth


def run_one_target(info):
    tic = int(info["tic_id"])
    sec = int(info["fetched_sector"])
    p_orb = float(info["period_d"])
    t0 = float(info["t0_btjd"])
    exptime_d = float(info["exptime_s"]) / 86400.0

    gaia = pd.read_csv(DATA_DIR / "gaia_dr4_crossmatch.csv")
    gr = gaia[gaia["tic"] == tic].iloc[0]
    lc_df = pd.read_csv(CACHE_DIR / f"tic_{tic}_sec{sec}_clean.csv")

    t_init = time.time()
    target = tr.target(ID=tic, sectors=np.array([sec]))
    tic_defaults = {
        "mass": float(target.stars.loc[0, "mass"]) if pd.notna(target.stars.loc[0, "mass"]) else None,
        "rad": float(target.stars.loc[0, "rad"]) if pd.notna(target.stars.loc[0, "rad"]) else None,
        "Teff": float(target.stars.loc[0, "Teff"]) if pd.notna(target.stars.loc[0, "Teff"]) else None,
        "plx": float(target.stars.loc[0, "plx"]) if pd.notna(target.stars.loc[0, "plx"]) else None,
    }

    # Override row 0 with Gaia DR4 values
    target.stars.loc[0, "mass"] = float(gr["mass_gspphot_msun"])
    target.stars.loc[0, "rad"] = float(gr["radius_gspphot_rsun"])
    target.stars.loc[0, "Teff"] = float(gr["teff_gspphot_k"])
    target.stars.loc[0, "plx"] = float(gr["parallax_mas"])

    dr4_overrides = {
        "mass": float(gr["mass_gspphot_msun"]),
        "rad": float(gr["radius_gspphot_rsun"]),
        "Teff": float(gr["teff_gspphot_k"]),
        "plx": float(gr["parallax_mas"]),
        "logg": float(gr["logg_gspphot"]),
    }

    init_sec = round(time.time() - t_init, 1)
    print(f"[TIC {tic}] TRICERATOPS target initialized in {init_sec}s (S{sec}); starting {N_RUNS_CFG_C} C + {N_RUNS_CFG_A} A runs", flush=True)

    run_rows = []
    config_summaries = {}

    for cfg_name, n_runs in [("C", N_RUNS_CFG_C), ("A", N_RUNS_CFG_A)]:
        tb, fb, ferr, tdepth = build_binned_lc(lc_df, p_orb, t0, mode=cfg_name)
        target.calc_depths(tdepth=tdepth)
        flux_ratio = float(target.stars.loc[0, "fluxratio"]) if "fluxratio" in target.stars.columns else np.nan

        # Save binned profile for Step 3 diagnostics
        pd.DataFrame({"dt_d": tb, "flux": fb}).to_csv(
            ROOT / f"binned_tic{tic}_cfg{cfg_name}.csv", index=False
        )

        fpps, nfpps, tops = [], [], []
        for r_idx in range(1, n_runs + 1):
            t_r = time.time()
            target.calc_probs(
                time=tb,
                flux_0=fb,
                flux_err_0=ferr,
                P_orb=p_orb,
                N=N_DRAWS,
                parallel=False,
                verbose=0,
                exptime=exptime_d,
            )
            elapsed = round(time.time() - t_r, 1)
            fpp = float(target.FPP)
            nfpp = float(target.NFPP)
            probs_sorted = target.probs.sort_values("prob", ascending=False)
            top = probs_sorted.iloc[0]
            top_scen = str(top["scenario"])
            top_prob = float(top["prob"])
            top_id = str(top["ID"])
            sec2_scen = str(probs_sorted.iloc[1]["scenario"]) if len(probs_sorted) > 1 else ""
            sec2_prob = float(probs_sorted.iloc[1]["prob"]) if len(probs_sorted) > 1 else 0.0

            # Extract TP probability explicitly
            tp_rows = target.probs[target.probs["scenario"] == "TP"]
            tp_prob = float(tp_rows["prob"].sum()) if len(tp_rows) else 0.0

            fpps.append(fpp)
            nfpps.append(nfpp)
            tops.append(top_scen)
            run_rows.append({
                "tic_id": tic,
                "rank": int(info["rank"]),
                "sector": sec,
                "config": cfg_name,
                "run_idx": r_idx,
                "n_draws": N_DRAWS,
                "n_bins": len(tb),
                "binned_tdepth_ppm": round(tdepth * 1e6, 1),
                "binned_ferr_ppm": round(ferr * 1e6, 1),
                "target_flux_ratio": round(flux_ratio, 4) if pd.notna(flux_ratio) else np.nan,
                "FPP": round(fpp, 6),
                "NFPP": round(nfpp, 8),
                "TP_prob": round(tp_prob, 6),
                "top_scenario": top_scen,
                "top_prob": round(top_prob, 6),
                "top_ID": top_id,
                "second_scenario": sec2_scen,
                "second_prob": round(sec2_prob, 6),
                "elapsed_s": elapsed,
            })
            print(
                f"  [TIC {tic} cfg {cfg_name} run {r_idx:2d}/{n_runs}] FPP={fpp:.6f} NFPP={nfpp:.3e} top={top_scen}({top_prob:.4f}) ({elapsed}s)",
                flush=True,
            )

        config_summaries[cfg_name] = {
            "n_runs": n_runs,
            "n_bins": int(len(tb)),
            "binned_tdepth_ppm": round(tdepth * 1e6, 1),
            "binned_ferr_ppm": round(ferr * 1e6, 1),
            "target_flux_ratio": round(flux_ratio, 4) if pd.notna(flux_ratio) else None,
            "FPP_mean": round(float(np.mean(fpps)), 6),
            "FPP_median": round(float(np.median(fpps)), 6),
            "FPP_std": round(float(np.std(fpps, ddof=1)) if len(fpps) > 1 else 0.0, 6),
            "FPP_min": round(float(np.min(fpps)), 6),
            "FPP_max": round(float(np.max(fpps)), 6),
            "NFPP_mean": float(f"{np.mean(nfpps):.3e}"),
            "NFPP_median": float(f"{np.median(nfpps):.3e}"),
            "NFPP_max": float(f"{np.max(nfpps):.3e}"),
            "top_scenario_counts": dict(Counter(tops)),
        }

    all_fpps = [r["FPP"] for r in run_rows]
    all_nfpps = [r["NFPP"] for r in run_rows]
    passes_fpp = float(np.median(all_fpps)) < 0.5
    passes_nfpp = float(np.median(all_nfpps)) < 1e-3
    verdict = "SURVIVES" if (passes_fpp and passes_nfpp) else "KILLED"

    target_summary = {
        "tic_id": tic,
        "rank": int(info["rank"]),
        "sector": sec,
        "author": info["author"],
        "exptime_s": info["exptime_s"],
        "period_d": p_orb,
        "t0_btjd": t0,
        "tic_defaults": tic_defaults,
        "dr4_overrides": dr4_overrides,
        "total_runs": len(run_rows),
        "FPP_all_mean": round(float(np.mean(all_fpps)), 6),
        "FPP_all_median": round(float(np.median(all_fpps)), 6),
        "FPP_all_min": round(float(np.min(all_fpps)), 6),
        "FPP_all_max": round(float(np.max(all_fpps)), 6),
        "NFPP_all_median": float(f"{np.median(all_nfpps):.3e}"),
        "NFPP_all_max": float(f"{np.max(all_nfpps):.3e}"),
        "dominant_scenario_counts": dict(Counter(r["top_scenario"] for r in run_rows)),
        "configs": config_summaries,
        "pass_bar_FPP_lt_05": passes_fpp,
        "pass_bar_NFPP_lt_1e3": passes_nfpp,
        "triceratops_verdict": verdict,
    }
    return target_summary, run_rows


def main():
    meta = json.loads((ROOT / "step2a_lc_inspection.json").read_text())
    infos = sorted(meta.values(), key=lambda x: x["rank"])
    n_cpu = os.cpu_count() or 2
    workers = min(3, max(1, n_cpu))
    print(f"Running TRICERATOPS 1.1.0 across {len(infos)} targets using {workers} parallel processes (CPUs={n_cpu})", flush=True)

    summaries = {}
    all_runs = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        fut_map = {ex.submit(run_one_target, info): info["tic_id"] for info in infos}
        for fut in concurrent.futures.as_completed(fut_map):
            tic = fut_map[fut]
            s, rows = fut.result()
            summaries[str(tic)] = s
            all_runs.extend(rows)
            print(f"\n>>> FINISHED TIC {tic}: verdict={s['triceratops_verdict']} FPP_med={s['FPP_all_median']} FPP_min={s['FPP_all_min']} NFPP_med={s['NFPP_all_median']} scenarios={s['dominant_scenario_counts']}\n", flush=True)

    runs_df = pd.DataFrame(all_runs).sort_values(["rank", "config", "run_idx"]).reset_index(drop=True)
    runs_df.to_csv(ROOT / "step2_triceratops_runs.csv", index=False)
    (ROOT / "step2_triceratops_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    print("Saved step2_triceratops_runs.csv and step2_triceratops_summary.json")


if __name__ == "__main__":
    main()
