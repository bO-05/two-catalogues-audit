"""
Generate publication-grade figures for the EARTH cross-agency seismic audit.
Saves both SVG and PNG under results/.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

C_EMSC_55 = "#1f77b4"
C_EMSC_45 = "#17becf"
C_BMKG_55 = "#ff7f0e"
C_BMKG_45 = "#9467bd"
C_FLIP = "#d62728"
C_REF = "#555555"

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"


def save_both(fig, stem):
    fig.savefig(RESULTS_DIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(RESULTS_DIR / f"{stem}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_depth_comparison(emsc, bmkg):
    e_m55 = emsc[(emsc["stratum"] == "M>=5.5") & emsc["matched"]]
    b_m55 = bmkg[(bmkg["stratum"] == "M>=5.5") & bmkg["matched"] & (~bmkg["aftershock_false_match_flag"])]

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), constrained_layout=True, sharex=True, sharey=True)

    for ax, df, color, title_lbl in [
        (axes[0], e_m55, C_EMSC_55, f"USGS vs EMSC (M ≥ 5.5, n = {len(e_m55)})"),
        (axes[1], b_m55, C_BMKG_55, f"USGS vs BMKG / ISC-DJA (M ≥ 5.5, n = {len(b_m55)} clean)"),
    ]:
        lim = 260
        ax.plot([0, lim], [0, lim], linestyle="--", linewidth=1.0, color=C_REF, alpha=0.7, label="1:1 agreement")
        ax.axvline(70, linestyle=":", linewidth=1.1, color=C_FLIP, alpha=0.7)
        ax.axhline(70, linestyle=":", linewidth=1.1, color=C_FLIP, alpha=0.7, label="70 km shallow/interm. boundary")

        non_flip = df[~df["depth_class_flip"]]
        flips = df[df["depth_class_flip"]]

        # Clip visual coordinates >250 only for plotting clarity? Better: check max depth!
        ax.scatter(
            non_flip["usgs_depth_km"], non_flip["second_depth_km"],
            s=28, alpha=0.72, color=color, edgecolors="none", label="Same depth class"
        )
        ax.scatter(
            flips["usgs_depth_km"], flips["second_depth_km"],
            s=52, alpha=0.95, color=C_FLIP, marker="D", edgecolors="white", linewidths=0.6,
            label=f"Depth-class flip (n = {len(flips)})"
        )

        # Plot Pariaman on the BMKG panel (post-revision BMKG 74 km vs USGS 111.3 km; initial 55 km)
        if "BMKG" in title_lbl:
            ax.scatter([111.281], [74.0], s=85, marker="*", color="#111111", zorder=6, label="Pariaman (revised: 111 vs 74 km)")
            ax.scatter([111.281], [55.0], s=50, marker="x", color="#444444", zorder=5, label="Pariaman (initial: 111 vs 55 km)")
            ax.annotate(
                "Pariaman\n(Δ=37 km rev.)",
                xy=(111.281, 74.0), xytext=(135, 32),
                fontsize=8.2, arrowprops=dict(arrowstyle="->", lw=0.9, color="#222222"),
            )

        ax.set_title(title_lbl, fontsize=10.5)
        ax.set_xlabel("USGS depth (km)")
        ax.set_xlim(0, 260)
        ax.set_ylim(0, 260)
        ax.grid(True, alpha=0.25)
        ax.legend(loc="upper left", fontsize=7.8, frameon=True)

    axes[0].set_ylabel("Second-agency depth (km)")
    fig.suptitle("Cross-agency focal depth agreement and shallow/intermediate class flips (0–260 km view)", fontsize=11.5)
    save_both(fig, "earth_depth_comparison")


def plot_discrepancy_cdfs(emsc, bmkg):
    e_m55 = emsc[(emsc["stratum"] == "M>=5.5") & emsc["matched"]]
    e_r100 = emsc[(emsc["stratum"] == "M4.5-5.4_rand100") & emsc["matched"] & (~emsc["aftershock_false_match_flag"])]
    b_m55 = bmkg[(bmkg["stratum"] == "M>=5.5") & bmkg["matched"] & (~bmkg["aftershock_false_match_flag"])]
    b_r100 = bmkg[(bmkg["stratum"] == "M4.5-5.4_rand100") & bmkg["matched"] & (~bmkg["aftershock_false_match_flag"])]

    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.1), constrained_layout=True)

    series = [
        (e_m55, C_EMSC_55, "-", f"USGS–EMSC M≥5.5 (n={len(e_m55)})"),
        (e_r100, C_EMSC_45, "--", f"USGS–EMSC M4.5–5.4 (n={len(e_r100)})"),
        (b_m55, C_BMKG_55, "-", f"USGS–BMKG (DJA) M≥5.5 (n={len(b_m55)})"),
        (b_r100, C_BMKG_45, ":", f"USGS–BMKG (DJA) M4.5–5.4 (n={len(b_r100)})"),
    ]

    specs = [
        ("abs_dDepth_km", "|Δ Depth| (km)", "Focal depth discrepancy CDF", (0, 82)),
        ("dEpicentre_km", "Δ Epicentre (km)", "Epicentre offset CDF", (0, 100)),
        ("abs_dMag", "|Δ Magnitude| (units)", "Magnitude discrepancy CDF (all types)", (0, 1.05)),
    ]

    for ax, (col, xlabel, title, xlim) in zip(axes, specs):
        for df, color, ls, label in series:
            vals = np.sort(df[col].dropna().values)
            if len(vals) == 0:
                continue
            y = np.arange(1, len(vals) + 1) / len(vals)
            ax.step(vals, y, where="post", color=color, linestyle=ls, linewidth=1.8, label=label)
        ax.axhline(0.5, color=C_REF, linestyle=":", linewidth=0.9, alpha=0.6)
        ax.axhline(0.9, color=C_REF, linestyle="--", linewidth=0.9, alpha=0.6)
        if col == "abs_dDepth_km":
            ax.axvline(37.281, color=C_FLIP, linestyle="-.", linewidth=1.3, label="Pariaman rev. (37.3 km depth / 37.1 km epi.)")
        elif col == "dEpicentre_km":
            ax.axvline(37.069, color=C_FLIP, linestyle="-.", linewidth=1.3, label="Pariaman rev. (37.3 km depth / 37.1 km epi.)")
        ax.set_xlabel(xlabel)
        ax.set_title(title, fontsize=10.2)
        ax.set_xlim(*xlim)
        ax.set_ylim(0, 1.02)
        ax.grid(True, alpha=0.25)

    axes[0].set_ylabel("Cumulative fraction of matched events")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=8.3, frameon=True)
    fig.suptitle("Empirical CDFs of USGS vs EMSC and USGS vs BMKG (ISC-DJA) discrepancies (2024–2026)", fontsize=11.5)
    save_both(fig, "earth_discrepancy_cdfs")


if __name__ == "__main__":
    emsc = pd.read_csv(RESULTS_DIR / "earth_usgs_vs_emsc_245.csv")
    bmkg = pd.read_csv(RESULTS_DIR / "earth_usgs_vs_bmkg_isc_dja_245.csv")
    plot_depth_comparison(emsc, bmkg)
    plot_discrepancy_cdfs(emsc, bmkg)
    print("Saved EARTH figures to", RESULTS_DIR)
