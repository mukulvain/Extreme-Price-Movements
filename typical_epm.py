import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

OUTPUT_DIR = "./Analytics"
IMAGE_PATH = "./Analytics/Typical EPM.png"


def create_table(df, metrics, lags=[-2, -1, 0, 1, 2], prefix="EPM"):
    event_indices = df.index[df["EPM"] == 1].tolist()

    minlag, maxlag = min(lags), max(lags)
    valid_events = [
        i for i in event_indices if (i + minlag >= 0) and (i + maxlag < len(df))
    ]

    mean_table = pd.DataFrame(
        index=metrics, columns=[f"t{lag*10:+d}s" for lag in lags], dtype=float
    )
    pval_table = pd.DataFrame(
        index=metrics, columns=[f"t{lag*10:+d}s" for lag in lags], dtype=float
    )
    n_table = pd.DataFrame(
        index=metrics, columns=[f"t{lag*10:+d}s" for lag in lags], dtype=int
    )

    for m in metrics:
        for lag in lags:
            vals = []
            for idx in valid_events:
                val = df.iloc[idx + lag][m]
                if pd.isna(val):
                    continue
                vals.append(val)
            arr = np.array(vals, dtype=float)
            n = len(arr)
            mean = np.nan if n == 0 else np.nanmean(arr)
            pval = np.nan
            if n > 1 and not np.allclose(arr, 0, atol=1e-12):
                tstat, pval = stats.ttest_1samp(arr, 0.0, nan_policy="omit")
            mean_table.loc[m, f"t{lag*10:+d}s"] = mean
            pval_table.loc[m, f"t{lag*10:+d}s"] = pval
            n_table.loc[m, f"t{lag*10:+d}s"] = n

    def stars(p):
        if pd.isna(p):
            return ""
        if p < 0.01:
            return "***"
        if p < 0.05:
            return "**"
        if p < 0.10:
            return "*"
        return ""

    rows = []
    index = []
    for m in metrics:
        mean_row = []
        p_row = []
        for col in mean_table.columns:
            mv = mean_table.loc[m, col]
            pv = pval_table.loc[m, col]
            if pd.isna(mv):
                mean_row.append("")
            else:
                if abs(mv) >= 1000:
                    mean_row.append(f"{mv:0.0f}" + stars(pv))
                else:
                    mean_row.append(f"{mv:0.1f}" + stars(pv))
            p_row.append("" if pd.isna(pv) else f"({pv:0.2f})")
        rows.append(mean_row)
        index.append(m)
        rows.append(p_row)
        index.append(m + " (p)")

    results_df = pd.DataFrame(rows, index=index, columns=mean_table.columns)
    results_df.to_csv(os.path.join(OUTPUT_DIR, f"{prefix}.csv"))

    print(f"Saved {prefix} outputs to", OUTPUT_DIR)
    return results_df


def plot_epm(df):
    data = df[~df.index.str.endswith("(p)")].copy()

    def strip_stars(x):
        try:
            return (
                float(x.strip("*")) if isinstance(x, str) and x.strip("*") else np.nan
            )
        except:
            return np.nan

    for c in data.columns:
        data[c] = data[c].apply(strip_stars)

    xlabels = ["t-20s", "t-10s", "t+0s", "t+10s", "t+20s"]
    x = np.arange(len(xlabels))

    fig, ax = plt.subplots(figsize=(8, 5))
    for m in ["HFT_D", "HFT_S", "HFT_NET", "nHFT_D", "nHFT_S", "nHFT_NET"]:
        ax.plot(x, data.loc[m, xlabels], marker="o", label=m)

    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels)
    ax.set_xlabel("Time relative to EPM")
    ax.set_ylabel("Directional volume imbalance")
    ax.set_title("Liquidity supply and demand around EPMs")
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(IMAGE_PATH, dpi=200)
    plt.close(fig)
    print(f"Saved figure: {IMAGE_PATH}")


def typical_epm(df):

    vol_metrics = ["HFT_NET", "HFT_D", "HFT_S", "nHFT_NET", "nHFT_D", "nHFT_S"]
    res = create_table(df, metrics=vol_metrics)
    plot_epm(res)

    num_metrics = [
        "HFT_NET_Num",
        "HFT_D_Num",
        "HFT_S_Num",
        "nHFT_NET_Num",
        "nHFT_D_Num",
        "nHFT_S_Num",
    ]
    create_table(df, metrics=num_metrics, prefix="EPM Counts")
