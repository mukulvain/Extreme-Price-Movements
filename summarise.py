import os

import numpy as np
import pandas as pd

OUTPUT_DIR = "./Analytics"


def summarize_panel(subset):
    return {
        "AbsReturn_%": [
            subset["AbsReturns"].min() * 100,
            subset["AbsReturns"].median() * 100,
            subset["AbsReturns"].mean() * 100,
            subset["AbsReturns"].max() * 100,
            subset["AbsReturns"].std() * 100,
        ],
        "TotalTrades": [
            subset["TotalTrades"].min(),
            subset["TotalTrades"].median(),
            subset["TotalTrades"].mean(),
            subset["TotalTrades"].max(),
            subset["TotalTrades"].std(),
        ],
        "TotalHFTTrades": [
            subset["TotalHFTTrades"].min(),
            subset["TotalHFTTrades"].median(),
            subset["TotalHFTTrades"].mean(),
            subset["TotalHFTTrades"].max(),
            subset["TotalHFTTrades"].std(),
        ],
        "DollarVolume": [
            subset["DollarVolume"].min(),
            subset["DollarVolume"].median(),
            subset["DollarVolume"].mean(),
            subset["DollarVolume"].max(),
            subset["DollarVolume"].std(),
        ],
        "ShareVolume": [
            subset["ShareVolume"].min(),
            subset["ShareVolume"].median(),
            subset["ShareVolume"].mean(),
            subset["ShareVolume"].max(),
            subset["ShareVolume"].std(),
        ],
        "QuotedSpread": [
            subset["Spread"].min(),
            subset["Spread"].median(),
            subset["Spread"].mean(),
            subset["Spread"].max(),
            subset["Spread"].std(),
        ],
        "RelSpread_%": [
            subset["RelativeSpread"].min() * 100,
            subset["RelativeSpread"].median() * 100,
            subset["RelativeSpread"].mean() * 100,
            subset["RelativeSpread"].max() * 100,
            subset["RelativeSpread"].std() * 100,
        ],
        "N": [len(subset), len(subset), len(subset), len(subset), np.nan],
    }


def summarise(df, name):
    panel = df[df["EPM"] == 1]
    summary = summarize_panel(panel)
    index_labels = ["Min", "Median", "Mean", "Max", "Std"]
    table = pd.DataFrame(summary, index=index_labels)
    table.round(4).to_csv(os.path.join(OUTPUT_DIR, f"{name}.csv"))