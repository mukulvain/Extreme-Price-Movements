import numpy as np
import statsmodels.api as sm


def analyze_profitability(df):
    print("\n" + "=" * 60)
    print("--- Analyzing HFT Profitability (Section 3.9 - Single Day) ---")
    print("=" * 60)

    df["HFT_CF"] = -df["HFT_NET"] * df["Midpoint"]
    daily_df = (
        df.groupby("symbol", observed=True)
        .agg(
            Daily_CF=("HFT_CF", "sum"),
            invHFT_N=("HFT_NET", "sum"),
            P_N=("Midpoint", "last"),
            nEPM=("EPM", "sum"),
            N_Intervals=("timestamp", "count"),
        )
        .reset_index()
    )

    daily_df = daily_df[daily_df["N_Intervals"] > 0].copy()
    daily_df["pi_HFT"] = daily_df["Daily_CF"] + (daily_df["invHFT_N"] * daily_df["P_N"])

    # Independent variable (X) - nEPM is the predictor
    X = sm.add_constant(daily_df["nEPM"], prepend=True).astype(np.float64)
    # Dependent variable (Y) - pi_HFT is the outcome
    Y = daily_df["pi_HFT"].astype(np.float64)

    # Run OLS Regression
    try:
        model = sm.OLS(Y, X).fit()
    except Exception as e:
        print(f"Regression failed: {e}")
        return df

    alpha = model.params["const"]
    beta = model.params["nEPM"]
    p_beta = model.pvalues["nEPM"]

    stars = ""
    if p_beta < 0.01:
        stars = "***"
    elif p_beta < 0.05:
        stars = "**"
    elif p_beta < 0.10:
        stars = "*"

    print("\n[HFT Profitability Regression Results]")
    print("Model: pi_HFT_i = alpha + beta * nEPM_i + epsilon_i")
    print("-" * 50)
    print(f"Alpha (Avg Revenue for a stock): ${alpha:,.0f}")
    print(f"Beta (Marginal Revenue per EPM): ${beta:,.0f} {stars}")
    print(f"P-value for Beta: {p_beta:.4f}")
    print(f"R-squared: {model.rsquared:.4f}")
    print("-" * 50)

    # Interpretation
    print(f"\nInterpretation:")
    print(
        f"- An average stock in the sample earned HFTs ${alpha:,.0f} in revenue on this day."
    )
    if beta > 0 and p_beta < 0.10:
        print(
            f"- For every additional EPM a stock experienced, HFTs earned ${beta:,.0f} more revenue, suggesting EPMs are profitable."
        )
    elif beta < 0 and p_beta < 0.10:
        print(
            f"- For every additional EPM a stock experienced, HFTs lost ${abs(beta):,.0f} in revenue, suggesting EPMs are costly."
        )
    else:
        print(
            "- The marginal revenue from EPMs is not statistically significant (Consistent with paper's reported insignificant breakdown results)."
        )

    return df
