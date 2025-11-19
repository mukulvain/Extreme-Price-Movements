import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from .constants import OUTPUT_DIR, NUM_METRICS, VOL_METRICS, INTERVAL_SECONDS


def create_table(df, metrics, path, prefix="EPM", epm_col="EPM"):

    LAGS = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5]
    cols_needed = list(set(metrics + ["symbol", "timestamp", epm_col]))
    work_df = df[cols_needed].copy()

    for m in metrics:
        grouped = work_df.groupby("symbol", observed=True)[m]
        for lag in LAGS:
            col_name = f"{m}_lag_{lag}"
            work_df[col_name] = grouped.shift(-lag)
    event_mask = work_df[epm_col] == 1
    event_rows = work_df[event_mask]

    col_labels = [f"t{lag*INTERVAL_SECONDS:+d}s" for lag in LAGS]

    mean_table = pd.DataFrame(index=metrics, columns=col_labels, dtype=float)
    pval_table = pd.DataFrame(index=metrics, columns=col_labels, dtype=float)
    n_table = pd.DataFrame(index=metrics, columns=col_labels, dtype=int)

    # 4. Populate Tables
    for m in metrics:
        for i, lag in enumerate(LAGS):
            col_label = col_labels[i]
            shifted_col_name = f"{m}_lag_{lag}"
            vals = event_rows[shifted_col_name].values
            vals = vals[~np.isnan(vals)]

            n = len(vals)
            mean = np.nan if n == 0 else np.mean(vals)
            pval = np.nan

            if n > 1 and not np.allclose(vals, 0, atol=1e-12):
                tstat, pval = stats.ttest_1samp(vals, 0.0, nan_policy="omit")

            mean_table.loc[m, col_label] = mean
            pval_table.loc[m, col_label] = pval
            n_table.loc[m, col_label] = n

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
    results_df.to_csv(os.path.join(path, f"{prefix}.csv"))

    print(f"Saved {prefix} outputs to", path)
    return results_df


def plot_epm(df, path):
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

    xlabels = data.columns.tolist()
    x = np.arange(len(xlabels))

    fig, ax = plt.subplots(figsize=(10, 6))
    for m in VOL_METRICS:
        ax.plot(x, data.loc[m, xlabels], marker="o", label=m)

    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels)
    ax.set_xlabel("Time relative to EPM")
    ax.set_ylabel("Directional volume imbalance")
    ax.set_title("Liquidity supply and demand around EPMs")
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(path, dpi=200)
    plt.close(fig)
    print(f"Saved figure: {path}")


def epm(df, prefix="EPM", epm_col="EPM", path=None, image=False):
    directory = os.path.join(OUTPUT_DIR, path)
    os.makedirs(os.path.dirname(directory), exist_ok=True)

    res = create_table(
        df, metrics=VOL_METRICS, path=directory, prefix=prefix, epm_col=epm_col
    )
    create_table(
        df,
        metrics=NUM_METRICS,
        path=directory,
        prefix=f"{prefix} Counts",
        epm_col=epm_col,
    )

    if image:
        image_path = os.path.join(directory, "EPM.png")
        plot_epm(res, image_path)
