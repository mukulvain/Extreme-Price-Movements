import os

from .constants import INTERVAL_SECONDS, OUTPUT_DIR
from .epm import epm
from .summarise import summarise


def analyze_reversals(df):
    print("\n" + "=" * 60)
    print("--- Analyzing Reversals (Section 3.2) ---")
    print("=" * 60)

    PERIOD = 30
    INTERVALS_PER_PERIOD = int((PERIOD * 60) / INTERVAL_SECONDS)

    df["Prv_Midpoint"] = df["Midpoint"].shift(1)
    df["Future_Midpoint"] = df["Midpoint"].shift(-INTERVALS_PER_PERIOD)

    epm_impact = df["Midpoint"] - df["Prv_Midpoint"]
    subsequent_move = df["Future_Midpoint"] - df["Midpoint"]
    reversal_fraction = -subsequent_move / epm_impact
    is_classifiable_epm = (
        (df["EPM"] == 1)
        & (epm_impact != 0)
        & (df["Future_Midpoint"].notna())
        & (df["Prv_Midpoint"].notna())
    )

    # Transitory: Reverts by more than 2/3
    transitory_mask = is_classifiable_epm & (reversal_fraction > 2 / 3)
    # Permanent: Reverts by 1/3 or less (this includes continuations)
    permanent_mask = is_classifiable_epm & (reversal_fraction <= 1 / 3)

    df["EPM_Transitory"] = 0
    df["EPM_Permanent"] = 0
    df.loc[transitory_mask, "EPM_Transitory"] = 1
    df.loc[permanent_mask, "EPM_Permanent"] = 1

    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)

    print("\n--- Analyzing Transitory EPMs ---")
    summarise(
        df=df[df["EPM_Transitory"] == 1], name="Summary Transitory", directory=filename
    )
    epm(df=df, prefix="EPM_Transitory", epm_col="EPM_Transitory", path=filename)

    print("\n--- Analyzing Permanent EPMs ---")
    summarise(
        df=df[df["EPM_Permanent"] == 1], name="Summary Permanent", directory=filename
    )
    epm(df=df, prefix="EPM_Permanent", epm_col="EPM_Permanent", path=filename)
    return df
