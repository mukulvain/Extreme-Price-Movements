import pandas as pd

from benchmark import analyze_benchmark
from co_epm import analyze_co_epms
from compute import compute_aggr, compute_metrics
from diagnostics import run_diagnostics
from distribution import epm_distribution
from epm import epm
from epm_probability import analyze_epm_probability
from epm_sequence import analyze_epm_sequences
from magnitude import analyze_magnitude
from multivariate import analyze_multivariate
from profitability import analyze_profitability
from qvar import analyze_qvar
from reversals import analyze_reversals
from summarise import summarise
from lead_lag import analyze_lead_lag

# ---------- CONFIG ----------
INPUT_PATH = "LOB/LOB_08042020.csv"
NUM_COLUMNS = 23


dtype_map = {i: "Int64" for i in range(NUM_COLUMNS)}
dtype_map[NUM_COLUMNS - 1] = str

# Read Data
print("Loading file:", INPUT_PATH)
df = pd.read_csv(INPUT_PATH, dtype=dtype_map)

# Base
df, thresholds = run_diagnostics(df)
df = compute_aggr(df)
summarise(df[df["EPM"] == 1], "Summary Panel A")
summarise(df, "Summary Panel B")
epm_distribution(df)

# Analysis
df = compute_metrics(df)
IMAGE_PATH = "./Analytics/Typical EPM.png"
epm(df, "EPM", "EPM", IMAGE_PATH)
df = analyze_reversals(df)
df = analyze_magnitude(df)
df = analyze_co_epms(df)
df = analyze_qvar(df)
df = analyze_epm_sequences(df)
df = analyze_multivariate(df)
df = analyze_benchmark(df)
df = analyze_lead_lag(df)
df = analyze_profitability(df)
df = analyze_epm_probability(df)
df.to_csv("analysis_output.csv")
