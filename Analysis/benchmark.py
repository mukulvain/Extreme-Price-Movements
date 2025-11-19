import os

import matplotlib.pyplot as plt
from scipy import stats

from .constants import OUTPUT_DIR


def analyze_benchmark(df):
    print("\n" + "=" * 60)
    print("--- Analyzing Benchmark (Section 3.7) ---")
    print("=" * 60)

    metrics = ["HFT_NET", "HFT_D", "HFT_S", "ShareVolume", "Spread"]
    means_bench = []
    means_epm = []
    p_values = []

    for m in metrics:
        vals_benchmark = df.loc[df["EPM"] == 0, m].dropna()
        vals_epm = df.loc[df["EPM"] == 1, m].dropna()

        mu_b = vals_benchmark.mean()
        mu_e = vals_epm.mean()

        means_bench.append(mu_b)
        means_epm.append(mu_e)

        t_stat, p_val = stats.ttest_ind(vals_epm, vals_benchmark, equal_var=False)
        p_values.append(p_val)

    fig, axes = plt.subplots(1, 5, figsize=(20, 5))
    fig.suptitle("HFT Behavior: Normal Market vs. EPMs", fontsize=16)

    colors = ["#bdc3c7", "#e74c3c"]  # Grey for Normal, Red for EPM
    labels = ["Normal", "EPM"]

    for i, metric in enumerate(metrics):
        ax = axes[i]
        vals = [means_bench[i], means_epm[i]]
        bars = ax.bar(labels, vals, color=colors, edgecolor="black", alpha=0.8)
        ax.set_title(metric, fontsize=12, fontweight="bold")
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        p = p_values[i]
        sig = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else "ns"
        ax.set_xlabel(f"Sig: {sig}")
        for bar in bars:
            height = bar.get_height()
            offset = 10 if height >= 0 else -20
            va = "bottom" if height >= 0 else "top"

            ax.annotate(
                f"{height:.0f}",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, offset),
                textcoords="offset points",
                ha="center",
                va=va,
                fontsize=10,
            )

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, filename, "Comparison.png")
    plt.savefig(output_path, dpi=200)
    plt.close(fig)
    print(f"\nSaved benchmark comparison chart to: {output_path}")

    mask_bench = df["EPM"] == 0
    mask_standalone = (df["EPM"] == 1) & (df["epms_at_time"] == 1)
    mask_co_epm = (df["EPM"] == 1) & (df["epms_at_time"] >= 2)

    mean_bench = df.loc[mask_bench, "HFT_NET"].mean()
    mean_standalone = df.loc[mask_standalone, "HFT_NET"].mean()
    mean_co_epm = df.loc[mask_co_epm, "HFT_NET"].mean()

    fig, ax = plt.subplots(figsize=(9, 6))

    categories = [
        "Normal Market\n(Benchmark)",
        "Standalone EPM\n(Single Stock)",
        "Co-EPM\n(Multi-Stock)",
    ]
    values = [mean_bench, mean_standalone, mean_co_epm]
    colors = ["gray", "green", "red"]

    bars = ax.bar(categories, values, color=colors, alpha=0.8, edgecolor="black")

    ax.set_ylabel("Average HFT Net Liquidity (Shares)", fontsize=12)
    ax.set_title("HFT Behavior: Normal vs. Crash vs. Systemic Crash", fontsize=14)
    ax.axhline(0, color="black", linewidth=1)

    for bar in bars:
        height = bar.get_height()
        offset = 5 if height >= 0 else -15
        ax.annotate(
            f"{height:.1f}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, offset),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )

    plt.grid(axis="y", linestyle="--", alpha=0.5)

    output_path = os.path.join(OUTPUT_DIR, filename, "Benchmark.png")
    plt.savefig(output_path, dpi=200)
    plt.close(fig)
    print(f"Saved Benchmark chart to: {output_path}")

    return df
