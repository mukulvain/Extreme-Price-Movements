import os

import matplotlib.pyplot as plt

from .constants import OUTPUT_DIR


def analyze_epm_sequences(df):
    print("\n" + "=" * 60)
    print("--- Analyzing EPM Sequences (Section 3.6) ---")
    print("=" * 60)

    df["EPM_Seq"] = df.groupby("symbol", observed=True)["EPM"].cumsum()
    epm_events = df[df["EPM"] == 1].copy()
    epm_events["Seq_Capped"] = epm_events["EPM_Seq"].clip(upper=10)
    seq_stats = epm_events.groupby("Seq_Capped")["HFT_NET"].mean()

    fig, ax = plt.subplots(figsize=(10, 6))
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

    ticks = sorted(seq_stats.index.unique())
    labels = [str(int(t)) if t < 10 else "10+" for t in ticks]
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
    plt.savefig(output_path, dpi=200)
    plt.close(fig)
    print(f"Saved Sequence chart to: {output_path}")

    return df
