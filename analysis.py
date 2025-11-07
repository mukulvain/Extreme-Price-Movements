import numpy as np
import pandas as pd

from diagnostics import run_diagnostics
from distribution import epm_distribution
from summarise import summarise
from compute import compute_metrics
from typical_epm import typical_epm

# ---------- CONFIG ----------
INPUT_PATH = "LOB/LOB_080420201.csv"
NUM_COLUMNS = 23


dtype_map = {i: "Int64" for i in range(NUM_COLUMNS)}
dtype_map[NUM_COLUMNS - 1] = str

# Read Data
print("Loading file:", INPUT_PATH)
df = pd.read_csv(INPUT_PATH, dtype=dtype_map)

# Base
df, thresholds = run_diagnostics(df)
df = summarise(df)
epm_distribution(df)

# Analysis
df = compute_metrics(df)
typical_epm(df)
