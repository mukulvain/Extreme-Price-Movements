import os

import numpy as np
from matplotlib import pyplot as plt

from .constants import OUTPUT_DIR


def calculate_ret_tail(df):
    portfolio_returns = df.groupby(["timestamp"])["Returns"].mean().reset_index()
    portfolio_returns["AbsPortfolioReturns"] = portfolio_returns["Returns"].abs()

    thresholdval = portfolio_returns["AbsPortfolioReturns"].quantile(0.99)
    portfolio_returns["is_tail"] = (
        portfolio_returns["AbsPortfolioReturns"] > thresholdval
    )

    tail_timestamps = portfolio_returns.loc[portfolio_returns["is_tail"], "timestamp"]
    df["is_tail"] = df["timestamp"].isin(tail_timestamps)
    tail_returns_df = df[df["is_tail"]].copy()
    ret_tail_id = (
        tail_returns_df.groupby("symbol", observed=True)["Returns"].mean().rename("Ret_tail_id")
    )

    df = df.merge(ret_tail_id, on="symbol", how="left")
    # Previous day proxy
    df["Ret_tail_id-1"] = df["Ret_tail_id"]
    df["Ret_tail_id-1"] = df["Ret_tail_id-1"].fillna(0)

    return df


def plot_qvar(qvar_summary, path):
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(
        qvar_summary.index, qvar_summary.values, color="skyblue", edgecolor="black"
    )
    ax.set_xlabel("Number of Stocks with Simultaneous EPMs", fontsize=12)
    ax.set_ylabel("Average QVaR ($)", fontsize=12)
    ax.set_title(
        "HFT Quasi-VaR vs. Co-EPM Intensity (Figure 6 Replication)", fontsize=14
    )
    ticks = sorted(qvar_summary.index.unique())
    labels = [str(int(t)) if t < 10 else "10+" for t in ticks]
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels)

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height,
            f"${height:,.0f}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.grid(axis="y", linestyle="--", alpha=0.7)

    output_path = os.path.join(OUTPUT_DIR, path, "QVaR.png")
    plt.savefig(output_path, dpi=200)
    plt.close(fig)
    print(f"Saved QVaR chart to: {output_path}")


def analyze_qvar(df):
    print("\n" + "=" * 60)
    print("--- Analyzing QVaR (Section 3.5) ---")
    print("=" * 60)

    df = calculate_ret_tail(df)

    # HFT_Net_Shares = (Total HFT Buys) - (Total HFT Sells)
    hft_buy_vol = df["BuyDemandVolHFT"] + df["BuySupplyVolHFT"]
    hft_sell_vol = df["AskDemandVolHFT"] + df["AskSupplyVolHFT"]

    df["HFT_Net_Shares_t"] = hft_buy_vol - hft_sell_vol
    df["DINV_it"] = df["HFT_Net_Shares_t"] * df["Midpoint"]

    # Calculate QVaR Terms per stock per interval
    #    Term 1: Market moves UP (Positive Tail Return)
    #    Term 2: Market moves DOWN (Negative Tail Return)
    df["Term_Pos_i"] = df["Ret_tail_id-1"] * df["DINV_it"]
    df["Term_Neg_i"] = -df["Ret_tail_id-1"] * df["DINV_it"]

    # Sum components to the portfolio level (per interval)
    qvar_terms_t = df.groupby("timestamp")[["Term_Pos_i", "Term_Neg_i"]].sum()
    qvar_terms_t["QVaR_t"] = -np.minimum(
        qvar_terms_t["Term_Pos_i"], qvar_terms_t["Term_Neg_i"]
    )
    df = df.merge(qvar_terms_t["QVaR_t"], on="timestamp", how="left")

    df["epms_capped"] = df["epms_at_time"].clip(upper=10)
    qvar_summary = df.groupby("epms_capped")["QVaR_t"].mean()

    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)
    plot_qvar(qvar_summary, path=filename)

    return df
