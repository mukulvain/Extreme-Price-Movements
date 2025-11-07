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


def summarise(df):
    df["RelativeSpread"] = df["Spread"] / df["Midpoint"]

    # Orders (counts)
    df["TotalOrders"] = (
        df["BuyDemandNumHFT"]
        + df["BuyDemandNumnHFT"]
        + df["BuySupplyNumHFT"]
        + df["BuySupplyNumnHFT"]
        + df["AskDemandNumHFT"]
        + df["AskDemandNumnHFT"]
        + df["AskSupplyNumHFT"]
        + df["AskSupplyNumnHFT"]
    )

    df["TotalHFTOrders"] = (
        df["BuyDemandNumHFT"]
        + df["BuySupplyNumHFT"]
        + df["AskDemandNumHFT"]
        + df["AskSupplyNumHFT"]
    )

    # Volumes (shares)
    df["ShareVolume"] = (
        df["BuyDemandVolHFT"]
        + df["BuyDemandVolnHFT"]
        + df["BuySupplyVolHFT"]
        + df["BuySupplyVolnHFT"]
        + df["AskDemandVolHFT"]
        + df["AskDemandVolnHFT"]
        + df["AskSupplyVolHFT"]
        + df["AskSupplyVolnHFT"]
    )
    df["DollarVolume"] = df["ShareVolume"] * df["Midpoint"]

    panelA = df[df["EPM"] == 1]
    panelB = df.copy()

    summaryA = summarize_panel(panelA)
    summaryB = summarize_panel(panelB)

    index_labels = ["Min", "Median", "Mean", "Max", "Std"]
    tableA = pd.DataFrame(summaryA, index=index_labels)
    tableB = pd.DataFrame(summaryB, index=index_labels)

    tableA.round(4).to_csv(os.path.join(OUTPUT_DIR, "Summary Stats Panel A.csv"))
    tableB.round(4).to_csv(os.path.join(OUTPUT_DIR, "Summary Stats Panel B.csv"))

    return df
