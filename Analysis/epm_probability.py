import numpy as np
import pandas as pd
import statsmodels.api as sm

from .constants import PREDICTORS


def standardize_by_symbol(series):
    return (series - series.mean()) / series.std()


def analyze_epm_probability(df):
    print("\n" + "=" * 60)
    print("--- Analyzing EPM Probability (Section 3.10) ---")
    print("=" * 60)

    LAG_PERIOD = 1

    df_reg = df[["symbol", "EPM"] + PREDICTORS].copy()
    df_reg[PREDICTORS] = df_reg.groupby("symbol", observed=True)[PREDICTORS].transform(
        standardize_by_symbol
    )

    LAG_COLS = []
    for p in PREDICTORS:
        new_col = f"{p}_L{LAG_PERIOD}"
        df_reg[new_col] = df_reg.groupby("symbol", observed=True)[p].shift(LAG_PERIOD)
        LAG_COLS.append(new_col)

    # Dependent Variable (Y): EPM (must be 0 or 1)
    Y = df_reg["EPM"].astype(np.float64)
    # Independent Variables (X): The lagged, standardized predictors
    X = df_reg[LAG_COLS].astype(np.float64)
    data_reg = pd.concat([Y.rename("EPM"), X], axis=1).dropna()

    # Final Y and X for Probit
    Y_final = data_reg["EPM"]
    X_final = sm.add_constant(data_reg.drop(columns=["EPM"]), prepend=True)

    # 4. Run Probit Regression
    try:
        model = sm.Probit(Y_final, X_final).fit(disp=False)
    except Exception as e:
        print(f"Probit Regression failed: {e}")
        return df

    # 5. Calculate Marginal Effects
    # Marginal effects at the mean of X (dY/dX)
    marginal_effects = model.get_margeff(at="mean", method="dydx")
    mfx_table = marginal_effects.summary_frame().reset_index()
    mfx_table = mfx_table.rename(
        columns={"index": "Variable", "dy/dx": "Marginal Effect", "Pr(>|z|)": "P-value"}
    )
    # 6. Report Results (Focus on HFT_NET)
    # Extract HFT_NET_L1 marginal effect
    hft_net_mfx_row = mfx_table[mfx_table["Variable"] == f"HFT_NET_L{LAG_PERIOD}"]
    hft_net_mfx = (
        hft_net_mfx_row["Marginal Effect"].iloc[0] * 100
    )  # Convert to percentage change
    hft_net_pvalue = hft_net_mfx_row["P-value"].iloc[0]

    stars = ""
    if hft_net_pvalue < 0.01:
        stars = "***"
    elif hft_net_pvalue < 0.05:
        stars = "**"
    elif hft_net_pvalue < 0.10:
        stars = "*"

    print("\n[Probit Regression Results - Probability of Future EPM]")
    print(f"Model: Prob(EPM=1) ~ Lagged Predictors (t-{LAG_PERIOD})")
    print("-" * 70)

    # Report the key marginal effect
    print(
        f"Marginal Effect of HFT_NET (Lag {LAG_PERIOD}): {hft_net_mfx:.4f}% {stars} (P-Value: {hft_net_pvalue:.4f})"
    )

    # Report other marginal effects for completeness
    print("\n--- All Marginal Effects (dY/dX in percentage) ---")
    mfx_table["Marginal Effect %"] = mfx_table["Marginal Effect"] * 100
    mfx_table = mfx_table.set_index("Variable")[["Marginal Effect %", "P-value"]]
    print(mfx_table.to_markdown(floatfmt=".4f"))

    print("-" * 70)

    # Interpretation
    print(
        "\nInterpretation (Change in EPM probability per standard deviation increase in predictor):"
    )
    if hft_net_mfx < 0 and hft_net_pvalue < 0.10:
        print(
            f"- HFT_NET: A 1-SD increase in lagged HFT net buying/demand reduces the probability of an EPM by {abs(hft_net_mfx):.4f}% of the base probability."
        )
        print(
            "- This result is consistent with the paper's finding that HFT activity stabilizes the market and contradicts the 'HFTs trigger EPMs' hypothesis."
        )
    elif hft_net_mfx > 0 and hft_net_pvalue < 0.10:
        print(
            f"- HFT_NET: A 1-SD increase in lagged HFT net buying/demand increases the probability of an EPM by {hft_net_mfx:.4f}% of the base probability."
        )
        print("- This result supports the hypothesis that HFTs trigger EPMs.")
    else:
        print(
            "- HFT_NET: The effect of lagged HFT activity on future EPM probability is not statistically significant."
        )

    return df
