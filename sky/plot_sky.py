"""
Generate publication-grade summary figure for the SKY verification audit.
Saves both SVG and PNG under results/.
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"

C_BLUE = "#1f77b4"
C_ORANGE = "#ff7f0e"
C_RED = "#d62728"
C_GREEN = "#2ca02c"
C_PURPLE = "#9467bd"
C_GRAY = "#7f7f7f"


def main():
    res = json.loads((RESULTS_DIR / "sky_verification_results.json").read_text())
    per = pd.read_csv(RESULTS_DIR / "sky_funnel_17_catalogued_period_check.csv")

    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.3), constrained_layout=True)

    # Panel 1: 57-survivor funnel reconciliation
    ax = axes[0]
    cats = ["Uncatalogued\n(NOT IN ARCHIVE)", "Confirmed\nknown planets", "TOI PC", "TOI APC", "TOI FP"]
    vals = [40, 12, 2, 1, 2]
    cols = [C_BLUE, C_GREEN, C_ORANGE, C_PURPLE, C_RED]
    y = np.arange(len(cats))
    bars = ax.barh(y, vals, color=cols, height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(cats, fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlabel("Number of centroid-clean survivors")
    ax.set_title("Funnel reconciliation (total = 57)", fontsize=10.2)
    ax.set_xlim(0, 48)
    ax.grid(True, axis="x", alpha=0.25)
    for bar, v in zip(bars, vals):
        ax.text(v + 0.9, bar.get_y() + bar.get_height() / 2, str(v), va="center", fontsize=9.0, fontweight="bold")

    # Panel 2: Independent NEA period-match errors for all 17 catalogued survivors
    ax = axes[1]
    per_s = per.sort_values("period_err_pct", ascending=True).reset_index(drop=True)
    color_map = {
        "KNOWN PLANET (confirmed)": C_GREEN,
        "TOI planet candidate": C_ORANGE,
        "TOI active planet candidate": C_PURPLE,
        "TOI false positive": C_RED,
    }
    p_cols = [color_map.get(s, C_GRAY) for s in per_s["catalog_status_2026_12_01"]]
    labels = [
        f"{r['catalog_name_csv']}" if pd.notna(r["catalog_name_csv"]) and str(r["catalog_name_csv"]).strip()
        else f"TOI {r['toi_csv']}"
        for _, r in per_s.iterrows()
    ]
    yp = np.arange(len(per_s))
    ax.barh(yp, per_s["period_err_pct"], color=p_cols, height=0.68)
    ax.axvline(0.12, color=C_RED, linestyle="--", linewidth=1.2, label="0.12% threshold")
    ax.set_yticks(yp)
    ax.set_yticklabels(labels, fontsize=7.6)
    ax.set_xlabel("|P_found − P_NEA| / P_NEA (%)")
    ax.set_title("Period match vs live NEA (17/17 ≤ 0.12%)", fontsize=10.2)
    ax.set_xlim(0, 0.138)
    ax.grid(True, axis="x", alpha=0.25)
    ax.legend(loc="lower right", fontsize=8.0, frameon=True)

    # Panel 3: Gaia DR4 flags across 79 survivors
    ax = axes[2]
    g_cats = [
        "Matched in DR4",
        "With GSP-Phot R*",
        "NSS 2-body orbit",
        "RUWE masked",
        "Variability = ECL",
        "ECL + NSS",
        "RUWE > 1.4",
        "DR4 exoplanet cand.",
    ]
    g_vals = [79, 78, 35, 28, 18, 12, 8, 0]
    g_cols = [C_BLUE, C_BLUE, C_ORANGE, C_GRAY, C_RED, C_RED, C_PURPLE, C_GREEN]
    yg = np.arange(len(g_cats))
    gbars = ax.barh(yg, g_vals, color=g_cols, height=0.62)
    ax.set_yticks(yg)
    ax.set_yticklabels(g_cats, fontsize=8.4)
    ax.invert_yaxis()
    ax.set_xlabel("Count (out of 79 survivors)")
    ax.set_title("Gaia DR4 cross-match verification (n = 79)", fontsize=10.2)
    ax.set_xlim(0, 92)
    ax.grid(True, axis="x", alpha=0.25)
    for bar, v in zip(gbars, g_vals):
        ax.text(v + 1.3, bar.get_y() + bar.get_height() / 2, str(v), va="center", fontsize=8.8, fontweight="bold")

    fig.suptitle("SKY Audit: Funnel Reconciliation, Live NASA Exoplanet Archive Period Verification, and Gaia DR4 Flags", fontsize=11.3)
    fig.savefig(RESULTS_DIR / "sky_verification_summary.svg", bbox_inches="tight")
    fig.savefig(RESULTS_DIR / "sky_verification_summary.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("Saved SKY verification figure.")


if __name__ == "__main__":
    main()
