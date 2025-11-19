import os
from datetime import datetime
import pandas as pd

from .constants import (
    OUTPUT_DIR,
    PCT_EXPECTED,
    START_TIME,
    ANALYZE_START,
    ANALYZE_END,
    INTERVAL_SECONDS,
)
from .compute import compute_aggr
from .summarise import summarise

DURATION = datetime.strptime(ANALYZE_END, "%H:%M:%S") - datetime.strptime(
    ANALYZE_START, "%H:%M:%S"
)
EXPECTED_INTERVALS = int(DURATION.seconds / INTERVAL_SECONDS) + 1


def parse_date(df):
    df["date"] = pd.to_datetime(
        df["date"].astype(str), format="%d%m%Y", errors="coerce"
    ).dt.date
    return df


def period_to_timestamp(df, start_time=START_TIME, period_col="period"):
    start_time = datetime.strptime(start_time, "%H:%M:%S").time()
    df[period_col] = pd.to_numeric(df[period_col], errors="coerce")
    df["_base_dt"] = (
        pd.to_datetime(df["date"].astype(str))
        + pd.to_timedelta(int(start_time.hour), unit="h")
        + pd.to_timedelta(int(start_time.minute), unit="m")
        + pd.to_timedelta(int(start_time.second), unit="s")
    )
    df["timestamp"] = df["_base_dt"] + pd.to_timedelta(
        df[period_col] * INTERVAL_SECONDS, unit="s"
    )
    df.drop(columns=["_base_dt"], inplace=True)
    return df


def run_diagnostics(df):
    print("\n" + "=" * 30)
    print("--- Running Diagnostics ---")
    print("=" * 30)
    df = parse_date(df)
    df = period_to_timestamp(df, START_TIME)

    # Compute returns
    df["Returns"] = df.groupby("symbol")["Midpoint"].pct_change()
    df["AbsReturns"] = df["Returns"].abs()

    # Timestamp Filter
    start_t = datetime.strptime(ANALYZE_START, "%H:%M:%S").time()
    end_t = datetime.strptime(ANALYZE_END, "%H:%M:%S").time()
    df = df[
        (df["timestamp"].dt.time >= start_t) & (df["timestamp"].dt.time <= end_t)
    ].copy()

    # Return at 99th percentile per symbol
    threshold = (
        df.groupby("symbol")["AbsReturns"]
        .quantile(PCT_EXPECTED / 100.0)
        .rename("threshold")
        .reset_index()
    )
    thresholds = threshold.set_index("symbol")["threshold"].to_dict()

    df = df.merge(threshold, on="symbol", how="left")
    df["EPM"] = (df["AbsReturns"] >= df["threshold"]).astype(int)

    print(f"Per-symbol {PCT_EXPECTED}th percentile of absolute returns (sample):")
    print(threshold.head().to_string(index=False))

    filename = os.path.basename(__file__).split(".")[0]
    os.makedirs(os.path.join(OUTPUT_DIR, filename), exist_ok=True)
    pd.Series(thresholds).to_json(os.path.join(OUTPUT_DIR, filename, "thresholds.json"))

    df = compute_aggr(df)
    summarise(df=df[df["EPM"] == 1], name="Summary Panel A", directory=filename)
    summarise(df, name="Summary Panel B", directory=filename)

    print("\nDiagnostics saved to", os.path.join(OUTPUT_DIR, filename))
    return df
