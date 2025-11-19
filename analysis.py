import pandas as pd

from Analysis import *

# ---------- CONFIG ----------
INPUT_PATH = "LOB/LOB_08042020.csv"
NUM_COLUMNS = 23


dtype_map = {i: "Int64" for i in range(NUM_COLUMNS)}
dtype_map[NUM_COLUMNS - 1] = str

print("Loading file:", INPUT_PATH)
df = pd.read_csv(INPUT_PATH, dtype=dtype_map)
df = run_diagnostics(df)
epm_distribution(df)

# Base Analysis
df = compute_metrics(df)
print("\n" + "=" * 30)
print("--- Typical EPM ---")
print("=" * 30)
epm(df=df, prefix="EPM", epm_col="EPM", path="EPM", image=True)

# Sectional Analysis
df = analyze_reversals(df)  # 3.2
df = analyze_magnitude(df)  # 3.3
df = analyze_co_epms(df)  # 3.4
df = analyze_qvar(df)  # 3.5
df = analyze_epm_sequences(df)  # 3.6
df = analyze_multivariate(df)  # 3.7
df = analyze_benchmark(df)  # 3.7
df = analyze_lead_lag(df)  # 3.8
df = analyze_profitability(df)  # 3.9
df = analyze_epm_probability(df)  # 3.10
df.to_csv("analysis_output.csv")
