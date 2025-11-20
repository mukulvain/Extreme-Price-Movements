import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from .constants import OUTPUT_DIR


def analyze_epm_sequences(df):
    print("\n" + "=" * 60)
    print("--- Analyzing EPM Sequences (Section 3.6) ---")
    print("=" * 60)

    epm_rows = df[df["EPM"] == 1].copy()

    def assign_sequence_positions(group):
        dirs = group["EPM_dir"].values
        run_start = np.empty(len(dirs), dtype=int)
        run_start[0] = 1
        for i in range(1, len(dirs)):
            if dirs[i] != dirs[i - 1]:
                run_start[i] = 1
            else:
                run_start[i] = 0
        run_id = np.cumsum(run_start)
        seq_pos = np.zeros(len(run_id), dtype=int)
        counts = {}
        for idx, rid in enumerate(run_id):
            counts.setdefault(rid, 0)
            counts[rid] += 1
            seq_pos[idx] = counts[rid]
        group["EPM_RunID"] = run_id
        group["Seq_Pos"] = seq_pos
        return group

    epm_rows = epm_rows.groupby("symbol", observed=True).apply(
        assign_sequence_positions, include_groups=False
    )
    epm_rows["Seq_Capped"] = epm_rows["Seq_Pos"].clip(upper=16)
    seq_stats = (
        epm_rows.groupby("Seq_Capped", observed=True)["HFT_NET"]
        .mean()
        .reindex(range(1, 17), fill_value=np.nan)
    )

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ["green" if v < 0 else "red" for v in seq_stats.values]
    bars = ax.bar(
        seq_stats.index, seq_stats.values, color=colors, alpha=0.7, edgecolor="black"
    )

    ax.set_xlabel("EPM Sequence Number (Intraday)", fontsize=12)
    ax.set_ylabel(
        "Average HFT Net Liquidity (Shares)\n(< 0 = Providing, > 0 = Taking)",
        fontsize=12,
    )
    ax.set_title(
        "HFT Liquidity Provision vs. EPM Sequence (Table 6 Panel B)", fontsize=14
    )

    ticks = list(seq_stats.index)
    labels = [str(t) if t < 16 else "16+" for t in ticks]
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels)

    ax.axhline(0, color="black", linewidth=1.2)
    plt.grid(axis="y", linestyle="--", alpha=0.7)

    for bar in bars:
        height = bar.get_height()
        xy_pos = (bar.get_x() + bar.get_width() / 2, height)
        text_val = f"{height:.1f}"
        offset = 5 if height >= 0 else -15
        ax.annotate(
            text_val,
            xy=xy_pos,
            xytext=(0, offset),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    # Save
    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, filename, "EPM_Sequences.png")
    plt.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved Sequence chart to: {output_path}")

    return df
