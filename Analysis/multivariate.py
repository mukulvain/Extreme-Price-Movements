import numpy as np
import pandas as pd
import statsmodels.api as sm

from .constants import PREDICTORS


def standardize_by_symbol(series):
    return (series - series.mean()) / series.std()


def analyze_multivariate(df):
    print("\n" + "=" * 60)
    print("--- Analyzing HFT-NET Multivariate Regression (Section 3.7) ---")
    print("=" * 60)

    LAG_PERIODS = range(1, 6)
    df_reg = df[["symbol", "EPM"] + PREDICTORS].copy()
    df_reg[PREDICTORS] = df_reg.groupby("symbol", observed=True)[PREDICTORS].transform(
        standardize_by_symbol
    )

    for p in PREDICTORS:
        for lag in LAG_PERIODS:
            new_col = f"{p}_L{lag}"
            df_reg[new_col] = df_reg.groupby("symbol", observed=True)[p].shift(lag)

    # Dependent Variable: HFT_NET
    Y = df_reg["HFT_NET"].astype(np.float64)

    # Independent Variables: EPM dummy + Contemporaneous Predictors + All Lags
    X_cols = ["EPM"] + PREDICTORS[1:]

    # Add all lag columns
    for p in PREDICTORS:
        for lag in LAG_PERIODS:
            X_cols.append(f"{p}_L{lag}")

    X = df_reg[X_cols].astype(np.float64)
    data_reg = pd.concat([Y.rename("HFT_NET"), X], axis=1).dropna()

    # Final Y and X for OLS
    Y_final = data_reg["HFT_NET"]
    X_final = sm.add_constant(data_reg.drop(columns=["HFT_NET"]), prepend=True)

    # 4. Run OLS Regression
    try:
        model = sm.OLS(Y_final, X_final).fit()
    except Exception as e:
        print(f"Regression failed: {e}")
        return df

    # Beta_1: Coefficient on 1_EPM (Incremental effect during EPMs)
    beta_epm = model.params["EPM"]
    p_epm = model.pvalues["EPM"]

    # Beta_2: Coefficient on Returns (General HFT-Return Relation)
    beta_ret = model.params["Returns"]
    p_ret = model.pvalues["Returns"]

    stars_epm = ""
    if p_epm < 0.01:
        stars_epm = "***"
    elif p_epm < 0.05:
        stars_epm = "**"
    elif p_epm < 0.10:
        stars_epm = "*"

    stars_ret = ""
    if p_ret < 0.01:
        stars_ret = "***"
    elif p_ret < 0.05:
        stars_ret = "**"
    elif p_ret < 0.10:
        stars_ret = "*"

    print("\n[Multivariate Regression Results (Pooled OLS)]")
    print("-" * 70)
    print(f"{'Variable':<20} | {'Coefficient':<15} | {'P-Value':<8}")
    print("-" * 70)
    print(
        f"{'Constant (alpha)':<20} | {model.params['const']:<15.4f} | {model.pvalues['const']:<8.4f}"
    )
    print(f"{'EPM (Beta_1)':<20} | {beta_epm:<15.4f} {stars_epm} | {p_epm:<8.4f}")
    print(f"{'Returns (Beta_2)':<20} | {beta_ret:<15.4f} {stars_ret} | {p_ret:<8.4f}")
    print(
        f"{'Volume (Beta_3)':<20} | {model.params['ShareVolume']:<15.4f} | {model.pvalues['ShareVolume']:<8.4f}"
    )
    print(
        f"{'Spread (Beta_4)':<20} | {model.params['RelativeSpread']:<15.4f} | {model.pvalues['RelativeSpread']:<8.4f}"
    )
    print(
        f"\nTotal Lags included: {len(LAG_PERIODS) * len(PREDICTORS)} ({len(LAG_PERIODS)} lags for 4 variables)"
    )
    print(f"R-squared: {model.rsquared:.4f}")
    print("-" * 70)

    # Interpretation
    print("\nInterpretation (Coefficients are standardized units):")
    print(
        f"Beta_2 (Returns): {beta_ret:.4f} {stars_ret}. {'Positive: HFTs demand liquidity in the direction of return (momentum) during normal times.' if beta_ret > 0 else 'Negative: HFTs provide liquidity against the direction of return.'}"
    )
    print(
        f"Beta_1 (EPM): {beta_epm:.4f} {stars_epm}. {'Negative: HFTs reduce liquidity demand (i.e., provide liquidity) during EPMs.' if beta_epm < 0 else 'Positive: HFTs increase liquidity demand during EPMs.'}"
    )

    return df
