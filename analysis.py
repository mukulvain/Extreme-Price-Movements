import pandas as pd

from Analysis.benchmark import analyze_benchmark
from Analysis.co_epm import analyze_co_epms
from Analysis.compute import compute_metrics
from Analysis.diagnostics import run_diagnostics
from Analysis.distribution import epm_distribution
from Analysis.epm import epm
from Analysis.epm_probability import analyze_epm_probability
from Analysis.epm_sequence import analyze_epm_sequences
from Analysis.magnitude import analyze_magnitude
from Analysis.multivariate import analyze_multivariate
from Analysis.profitability import analyze_profitability
from Analysis.QVaR import analyze_qvar
from Analysis.reversals import analyze_reversals
from Analysis.summarise import summarise
from Analysis.lead_lag import analyze_lead_lag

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
