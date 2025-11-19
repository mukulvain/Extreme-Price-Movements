import os

from .constants import OUTPUT_DIR
from .epm import epm
from .summarise import summarise


def analyze_magnitude(df):
    print("\n" + "=" * 60)
    print("--- Analyzing Magnitude (Section 3.3) ---")
    print("=" * 60)

    epm_returns = df.loc[df["EPM"] == 1, "AbsReturns"]
    q_vals = epm_returns.quantile([0.25, 0.5, 0.75])
    q1_cutoff = q_vals[0.25]
    q2_cutoff = q_vals[0.5]
    q3_cutoff = q_vals[0.75]

    mask_epm = df["EPM"] == 1
    mask_q1 = mask_epm & (df["AbsReturns"] <= q1_cutoff)
    mask_q2 = (
        mask_epm & (df["AbsReturns"] > q1_cutoff) & (df["AbsReturns"] <= q2_cutoff)
    )
    mask_q3 = (
        mask_epm & (df["AbsReturns"] > q2_cutoff) & (df["AbsReturns"] <= q3_cutoff)
    )
    mask_q4 = mask_epm & (df["AbsReturns"] > q3_cutoff)

    # Handle potential edge case where all returns are identical
    if q1_cutoff == q3_cutoff:
        mask_q1 = mask_epm & False
        mask_q2 = mask_epm & False
        mask_q3 = mask_epm & False
        mask_q4 = mask_epm

    df["EPM_Q1"] = 0
    df["EPM_Q2"] = 0
    df["EPM_Q3"] = 0
    df["EPM_Q4"] = 0
    df.loc[mask_q1, "EPM_Q1"] = 1
    df.loc[mask_q2, "EPM_Q2"] = 1
    df.loc[mask_q3, "EPM_Q3"] = 1
    df.loc[mask_q4, "EPM_Q4"] = 1

    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)

    print("\n--- Analyzing EPM Magnitude Q1 (Smallest) ---")
    summarise(df=df[df["EPM_Q1"] == 1], name="Summary Q1", directory=filename)
    epm(df=df, prefix="EPM_Quartile_1", epm_col="EPM_Q1", path=filename)

    print("\n--- Analyzing EPM Magnitude Q2 ---")
    summarise(df=df[df["EPM_Q2"] == 1], name="Summary Q2", directory=filename)
    epm(df=df, prefix="EPM_Quartile_2", epm_col="EPM_Q2", path=filename)

    print("\n--- Analyzing EPM Magnitude Q3 ---")
    summarise(df=df[df["EPM_Q3"] == 1], name="Summary Q3", directory=filename)
    epm(df=df, prefix="EPM_Quartile_3", epm_col="EPM_Q3", path=filename)

    print("\n--- Analyzing EPM Magnitude Q4 (Largest) ---")
    summarise(df=df[df["EPM_Q4"] == 1], name="Summary Q4", directory=filename)
    epm(df=df, prefix="EPM_Quartile_4", epm_col="EPM_Q4", path=filename)

    return df
