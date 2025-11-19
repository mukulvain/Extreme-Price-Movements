import os

import matplotlib.pyplot as plt
import pandas as pd

from .constants import ANALYZE_START, OUTPUT_DIR

SMOOTHING_WINDOW = 5


def epm_distribution(df):
    print("\n" + "=" * 60)
    print("--- Creating EPM Distribution Chart ---")
    print("=" * 60)

    base_time = pd.to_datetime(df["date"].astype(str) + " " + ANALYZE_START)
    df["minutes_from_open"] = (
        (df["timestamp"] - base_time) / pd.Timedelta(minutes=1)
    ).astype(int)

    grp = (
        df.groupby(["minutes_from_open"])
        .agg(
            intervals_in_minute=("Midpoint", "count"),
            epms_in_minute=("EPM", "sum"),
        )
        .reset_index()
    )

    minute_df = (
        grp.groupby("minutes_from_open")["epms_in_minute"].sum().rename("EPMs_min")
    ).to_frame()
    total_epms = minute_df["EPMs_min"].sum()
    minute_df["percent_EPMs"] = 100.0 * minute_df["EPMs_min"] / total_epms

    minute_df["pct_smoothed"] = (
        minute_df["percent_EPMs"]
        .rolling(window=SMOOTHING_WINDOW, center=True, min_periods=1)
        .mean()
    )

    fig, ax1 = plt.subplots(figsize=(14, 5))
    mins = minute_df.index.values

    ax1.bar(
        mins,
        minute_df["percent_EPMs"],
        width=1.0,
        alpha=0.5,
        label="% of all EPMs (per minute)",
    )
    ax1.plot(
        mins,
        minute_df["pct_smoothed"],
        color="red",
        lw=1.5,
        label=f"{SMOOTHING_WINDOW}-min smoothed %",
    )
    ax1.set_ylabel("% of all EPMs", color="tab:blue")
    ax1.tick_params(axis="y", labelcolor="tab:blue")

    ax1.set_xlabel("Minutes since market start (%s)" % ANALYZE_START)
    ax1.legend(loc="upper left")
    ax1.set_title("Intraday distribution of EPMs (minute-by-minute)")

    plt.tight_layout()
    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)
    plt.savefig(os.path.join(OUTPUT_DIR, filename, "distribution.png"), dpi=200)
    plt.close(fig)

    print(
        f"Saved EPM distribution figure to: {os.path.join(OUTPUT_DIR, filename, 'distribution.png')}"
    )
