import os

from .constants import OUTPUT_DIR
from .epm import epm
from .summarise import summarise
from matplotlib import pyplot as plt


def plot_co_epms(df, path):
    epms_only = df[df["EPM"] == 1].copy()
    epms_only["num_epms_capped"] = epms_only["epms_at_time"].clip(upper=10)
    grouped = epms_only.groupby("num_epms_capped")[["HFT_D", "HFT_S", "HFT_NET"]].mean()

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(
        grouped.index,
        grouped["HFT_D"],
        marker="o",
        color="blue",
        label="HFT Demand (HFT_D)",
        linewidth=2,
    )
    ax.plot(
        grouped.index,
        grouped["HFT_S"],
        marker="s",
        color="red",
        label="HFT Supply (HFT_S)",
        linewidth=2,
        linestyle="--",
    )
    ax.plot(
        grouped.index,
        grouped["HFT_S"],
        marker="s",
        color="red",
        label="HFT Supply (HFT_S)",
        linewidth=2,
        linestyle="--",
    )
    ax.plot(
        grouped.index,
        grouped["HFT_NET"],
        marker="^",
        color="green",
        label="HFT Net (HFT_NET)",
        linewidth=2,
        linestyle=":",
    )

    ax.set_xlabel("Number of stocks with simultaneous EPMs")
    ax.set_ylabel("Shares per stock")
    ax.set_title("HFT Liquidity Provision vs. Co-EPM Intensity")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.legend()
    ax.grid(True, linestyle=":", alpha=0.6)

    ax.set_xticks(grouped.index)
    labels = [str(int(x)) for x in grouped.index]
    if 10 in grouped.index:
        labels[-1] = "10+"
    ax.set_xticklabels(labels)

    output_path = os.path.join(OUTPUT_DIR, path, "CoEPM_Sensitivity.png")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close(fig)
    print(f"Saved sensitivity plot to: {output_path}")


def analyze_co_epms(df):
    print("\n" + "=" * 60)
    print("--- Analyzing Co-EPMs (Section 3.4) ---")
    print("=" * 60)


    epms_df = df[df["EPM"] == 1]
    epms_per_timestamp = (
        epms_df.groupby("timestamp")["symbol"].nunique().rename("epms_at_time")
    )

    df = df.merge(epms_per_timestamp, on="timestamp", how="left")
    df["epms_at_time"] = df["epms_at_time"].fillna(0)

    mask_standalone = (df["EPM"] == 1) & (df["epms_at_time"] == 1)
    mask_co_epm = (df["EPM"] == 1) & (df["epms_at_time"] >= 2)

    mask_2 = (df["EPM"] == 1) & (df["epms_at_time"] == 2)
    mask_3 = (df["EPM"] == 1) & (df["epms_at_time"] == 3)
    mask_4 = (df["EPM"] == 1) & (df["epms_at_time"] == 4)
    mask_5plus = (df["EPM"] == 1) & (df["epms_at_time"] >= 5)

    df["EPM_Standalone"] = 0
    df["EPM_CoEPM_All"] = 0
    df["EPM_CoEPM_2"] = 0
    df["EPM_CoEPM_3"] = 0
    df["EPM_CoEPM_4"] = 0
    df["EPM_CoEPM_5plus"] = 0

    df.loc[mask_standalone, "EPM_Standalone"] = 1
    df.loc[mask_co_epm, "EPM_CoEPM_All"] = 1
    df.loc[mask_2, "EPM_CoEPM_2"] = 1
    df.loc[mask_3, "EPM_CoEPM_3"] = 1
    df.loc[mask_4, "EPM_CoEPM_4"] = 1
    df.loc[mask_5plus, "EPM_CoEPM_5plus"] = 1

    total_standalone = mask_standalone.sum()
    total_co_epm = mask_co_epm.sum()
    total_all = total_standalone + total_co_epm

    pct_standalone = 100 * total_standalone / total_all
    pct_co_epm = 100 * total_co_epm / total_all
    print(f"Total EPMs classified: {total_all}")
    print(f"  - Standalone EPMs: {total_standalone} ({pct_standalone:.1f}%)")
    print(f"  - Co-EPMs:         {total_co_epm} ({pct_co_epm:.1f}%)")

    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)

    co_epm_times = df.loc[mask_co_epm, "timestamp"]
    avg_stocks = epms_per_timestamp.loc[co_epm_times.unique()].mean()
    print(f"  - Avg. stocks in a Co-EPM: {avg_stocks:.2f}")

    print("\n--- Analyzing Standalone EPMs ---")
    summarise(df=df[df["EPM_Standalone"] == 1], name="Summary Standalone", directory=filename)
    epm(df=df, prefix="EPM_Standalone", epm_col="EPM_Standalone", path=filename)

    print("\n--- Analyzing Co-EPMs ---")
    summarise(df=df[df["EPM_CoEPM_All"] == 1], name="Summary CoEPM All", directory=filename)
    epm(df=df, prefix="EPM_CoEPM_All", epm_col="EPM_CoEPM_All", path=filename)

    if mask_2.sum() > 0:
        print("\n--- Analyzing Co-EPMs (2 stocks) ---")
        summarise(df=df[df["EPM_CoEPM_2"] == 1], name="Summary CoEPM 2", directory=filename)
        epm(df=df, prefix="EPM_CoEPM_2", epm_col="EPM_CoEPM_2", path=filename)

    if mask_3.sum() > 0:
        print("\n--- Analyzing Co-EPMs (3 stocks) ---")
        summarise(df=df[df["EPM_CoEPM_3"] == 1], name="Summary CoEPM 3", directory=filename)
        epm(df=df, prefix="EPM_CoEPM_3", epm_col="EPM_CoEPM_3", path=filename)

    if mask_4.sum() > 0:
        print("\n--- Analyzing Co-EPMs (4 stocks) ---")
        summarise(df=df[df["EPM_CoEPM_4"] == 1], name="Summary CoEPM 4", directory=filename)
        epm(df=df, prefix="EPM_CoEPM_4", epm_col="EPM_CoEPM_4", path=filename)

    if mask_5plus.sum() > 0:
        print("\n--- Analyzing Co-EPMs (5+ stocks) ---")
        summarise(df=df[df["EPM_CoEPM_5plus"] == 1], name="Summary CoEPM 5plus", directory=filename)
        epm(df=df, prefix="EPM_CoEPM_5plus", epm_col="EPM_CoEPM_5plus", path=filename)

    plot_co_epms(df=df, path=filename)

    return df
