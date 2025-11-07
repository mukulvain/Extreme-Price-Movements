import numpy as np

COLUMNS = [
    "HFT_D",
    "HFT_S",
    "HFT_NET",
    "nHFT_D",
    "nHFT_S",
    "nHFT_NET",
    "HFT_D_Num",
    "HFT_S_Num",
    "HFT_NET_Num",
    "nHFT_D_Num",
    "nHFT_S_Num",
    "nHFT_NET_Num",
]


def compute_aggr(df):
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
    return df


def compute_metrics(df):
    df["EPM_dir"] = np.sign(df["Returns"])

    # Initialize columns
    for col in COLUMNS:
        df[col] = 0

    # Positive direction (= BUY is in-direction)
    mask_pos = df["EPM_dir"] > 0

    df.loc[mask_pos, "HFT_D"] = (
        df["BuyDemandVolHFT"][mask_pos] - df["AskDemandVolHFT"][mask_pos]
    )
    df.loc[mask_pos, "HFT_S"] = (
        df["AskSupplyVolHFT"][mask_pos] - df["BuySupplyVolHFT"][mask_pos]
    )
    df.loc[mask_pos, "nHFT_D"] = (
        df["BuyDemandVolnHFT"][mask_pos] - df["AskDemandVolnHFT"][mask_pos]
    )
    df.loc[mask_pos, "nHFT_S"] = (
        df["AskSupplyVolnHFT"][mask_pos] - df["BuySupplyVolnHFT"][mask_pos]
    )

    df.loc[mask_pos, "HFT_D_Num"] = (
        df["BuyDemandNumHFT"][mask_pos] - df["AskDemandNumHFT"][mask_pos]
    )
    df.loc[mask_pos, "HFT_S_Num"] = (
        df["AskSupplyNumHFT"][mask_pos] - df["BuySupplyNumHFT"][mask_pos]
    )
    df.loc[mask_pos, "nHFT_D_Num"] = (
        df["BuyDemandNumnHFT"][mask_pos] - df["AskDemandNumnHFT"][mask_pos]
    )
    df.loc[mask_pos, "nHFT_S_Num"] = (
        df["AskSupplyNumnHFT"][mask_pos] - df["BuySupplyNumnHFT"][mask_pos]
    )

    # Negative direction (= ASK is in-direction)
    mask_neg = df["EPM_dir"] < 0

    df.loc[mask_neg, "HFT_D"] = (
        df["AskDemandVolHFT"][mask_neg] - df["BuyDemandVolHFT"][mask_neg]
    )
    df.loc[mask_neg, "HFT_S"] = (
        df["BuySupplyVolHFT"][mask_neg] - df["AskSupplyVolHFT"][mask_neg]
    )
    df.loc[mask_neg, "nHFT_D"] = (
        df["AskDemandVolnHFT"][mask_neg] - df["BuyDemandVolnHFT"][mask_neg]
    )
    df.loc[mask_neg, "nHFT_S"] = (
        df["BuySupplyVolnHFT"][mask_neg] - df["AskSupplyVolnHFT"][mask_neg]
    )

    df.loc[mask_neg, "HFT_D_Num"] = (
        df["AskDemandNumHFT"][mask_neg] - df["BuyDemandNumHFT"][mask_neg]
    )
    df.loc[mask_neg, "HFT_S_Num"] = (
        df["BuySupplyNumHFT"][mask_neg] - df["AskSupplyNumHFT"][mask_neg]
    )
    df.loc[mask_neg, "nHFT_D_Num"] = (
        df["AskDemandNumnHFT"][mask_neg] - df["BuyDemandNumnHFT"][mask_neg]
    )
    df.loc[mask_neg, "nHFT_S_Num"] = (
        df["BuySupplyNumnHFT"][mask_neg] - df["AskSupplyNumnHFT"][mask_neg]
    )

    # For zero or NaN direction, leave zeros (no direction)
    df["HFT_NET"] = df["HFT_D"] - df["HFT_S"]
    df["nHFT_NET"] = df["nHFT_D"] - df["nHFT_S"]

    df["HFT_NET_Num"] = df["HFT_D_Num"] - df["HFT_S_Num"]
    df["nHFT_NET_Num"] = df["nHFT_D_Num"] - df["nHFT_S_Num"]

    return df


def norm(df):
    df_norm = df.copy()

    imbalance = (df_norm["HFT_D"] + df_norm["nHFT_D"]) - (
        df_norm["HFT_S"] + df_norm["nHFT_S"]
    )

    adj_d = -imbalance / 2.0
    adj_s = +imbalance / 2.0

    total_abs_d = abs(df_norm["HFT_D"]) + abs(df_norm["nHFT_D"])
    frac_hft_d = (abs(df_norm["HFT_D"]) / total_abs_d).replace(np.nan, 0.5)
    frac_nhft_d = 1.0 - frac_hft_d

    total_abs_s = abs(df_norm["HFT_S"]) + abs(df_norm["nHFT_S"])
    frac_hft_s = (abs(df_norm["HFT_S"]) / total_abs_s).replace(np.nan, 0.5)
    frac_nhft_s = 1.0 - frac_hft_s

    df_norm["HFT_D"] = df_norm["HFT_D"] + (adj_d * frac_hft_d)
    df_norm["nHFT_D"] = df_norm["nHFT_D"] + (adj_d * frac_nhft_d)
    df_norm["HFT_S"] = df_norm["HFT_S"] + (adj_s * frac_hft_s)
    df_norm["nHFT_S"] = df_norm["nHFT_S"] + (adj_s * frac_nhft_s)

    df_norm["HFT_NET"] = df_norm["HFT_D"] - df_norm["HFT_S"]
    df_norm["nHFT_NET"] = df_norm["nHFT_D"] - df_norm["nHFT_S"]
    return df_norm

