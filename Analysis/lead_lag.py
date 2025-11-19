import os

import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm

from .constants import OUTPUT_DIR


def analyze_lead_lag(df):
    print("\n" + "=" * 60)
    print("--- Analyzing Lead-Lag Relation (Section 3.8) ---")
    print("=" * 60)

    df_sorted = df.sort_values(["symbol", "timestamp"])

    df_sorted["Ret_Lag1"] = df_sorted.groupby("symbol", observed=True)["Returns"].shift(1)
    df_sorted["HFT_NET_Lag1"] = df_sorted.groupby("symbol", observed=True)["HFT_NET"].shift(1)

    data_reg = df_sorted[["Returns", "HFT_NET", "Ret_Lag1", "HFT_NET_Lag1"]].copy()
    data_reg.dropna(inplace=True)

    for col in data_reg.columns:
        data_reg[col] = data_reg[col].astype(np.float64)

    data_reg.dropna(inplace=True)
    data_reg = (data_reg - data_reg.mean()) / data_reg.std()

    # --- Regression 1: Does Past Price Move drive Current HFT Activity? ---
    # Model: HFT_NET_t = alpha + beta * Return_{t-1}
    X1 = sm.add_constant(data_reg["Ret_Lag1"])
    Y1 = data_reg["HFT_NET"]
    model1 = sm.OLS(Y1, X1).fit()

    # --- Regression 2: Does Past HFT Activity drive Current Price Move? ---
    # Model: Return_t = alpha + beta * HFT_NET_{t-1}
    X2 = sm.add_constant(data_reg["HFT_NET_Lag1"])
    Y2 = data_reg["Returns"]
    model2 = sm.OLS(Y2, X2).fit()

    # Report Results
    print("\n[Hypothesis Test Results]")

    beta_ret_drives_hft = model1.params["Ret_Lag1"]
    p_ret_drives_hft = model1.pvalues["Ret_Lag1"]

    beta_hft_drives_ret = model2.params["HFT_NET_Lag1"]
    p_hft_drives_ret = model2.pvalues["HFT_NET_Lag1"]

    print(f"1. Do Returns drive HFTs? (Reactive Liquidity)")
    print(f"   Coefficient: {beta_ret_drives_hft:.4f}")
    print(f"   P-Value:     {p_ret_drives_hft:.4f}")
    if p_ret_drives_hft < 0.05 and beta_ret_drives_hft < 0:
        print("   -> YES. Negative Returns significantly predict HFT Buying.")
    elif p_ret_drives_hft < 0.05 and beta_ret_drives_hft > 0:
        print("   -> YES. But Positive Returns predict HFT Buying (Momentum).")
    else:
        print("   -> NO significant relation.")

    print(f"\n2. Do HFTs drive Returns? (Active Price Impact)")
    print(f"   Coefficient: {beta_hft_drives_ret:.4f}")
    print(f"   P-Value:     {p_hft_drives_ret:.4f}")

    # Visualization (Cross-Correlation)

    fig, ax = plt.subplots(figsize=(8, 5))

    # Calculate simple correlations
    lags = [-3, -2, -1, 0, 1, 2, 3]
    corrs = []
    labels = []

    # We want Corr(HFT_t, Ret_{t+k})
    # Lag < 0: Ret leads HFT (Ret_{t-1} vs HFT_t)
    # Lag > 0: HFT leads Ret (HFT_t vs Ret_{t+1})

    for lag in lags:
        if lag < 0:
            # Returns happen first
            c = df_sorted["Returns"].shift(abs(lag)).corr(df_sorted["HFT_NET"])
            label = f"Ret(t{lag}) -> HFT(t)"
        elif lag > 0:
            # HFT happens first
            c = df_sorted["HFT_NET"].shift(abs(lag)).corr(df_sorted["Returns"])
            label = f"HFT(t) -> Ret(t+{lag})"
        else:
            c = df_sorted["Returns"].corr(df_sorted["HFT_NET"])
            label = "Contemporaneous"

        corrs.append(c)
        labels.append(str(lag))

    # Plot
    ax.bar(labels, corrs, color="purple", alpha=0.7, edgecolor="black")
    ax.set_xlabel("Lag (Intervals)")
    ax.set_ylabel("Correlation")
    ax.set_title("Lead-Lag Correlation: HFT Net Flow vs Returns")
    ax.axhline(0, color="black", linewidth=0.8)

    # Add note
    ax.text(
        0.05,
        0.9,
        "Left: Returns Lead HFT\nRight: HFT Leads Returns",
        transform=ax.transAxes,
        fontsize=9,
        bbox=dict(facecolor="white", alpha=0.8),
    )
    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, filename, "Lead_Lag.png")
    plt.savefig(output_path, dpi=200)
    plt.close(fig)
    print(f"Saved Lead-Lag plot to: {output_path}")

    return df
