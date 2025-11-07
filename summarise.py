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
        "TotalOrders": [
            subset["TotalOrders"].min(),
            subset["TotalOrders"].median(),
            subset["TotalOrders"].mean(),
            subset["TotalOrders"].max(),
            subset["TotalOrders"].std(),
        ],
        "TotalHFTOrders": [
            subset["TotalHFTOrders"].min(),
            subset["TotalHFTOrders"].median(),
            subset["TotalHFTOrders"].mean(),
            subset["TotalHFTOrders"].max(),
            subset["TotalHFTOrders"].std(),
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
    panelA = df[df["EPM"] == 1]
    summaryA = summarize_panel(panelA)
    index_labels = ["Min", "Median", "Mean", "Max", "Std"]
    tableA = pd.DataFrame(summaryA, index=index_labels)
    tableA.round(4).to_csv(os.path.join(OUTPUT_DIR, f"{name}.csv"))