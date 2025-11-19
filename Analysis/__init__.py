import os

from .benchmark import analyze_benchmark
from .co_epm import analyze_co_epms
from .compute import compute_metrics
from .constants import OUTPUT_DIR
from .diagnostics import run_diagnostics
from .distribution import epm_distribution
from .epm import epm
from .epm_probability import analyze_epm_probability
from .epm_sequence import analyze_epm_sequences
from .lead_lag import analyze_lead_lag
from .magnitude import analyze_magnitude
from .multivariate import analyze_multivariate
from .profitability import analyze_profitability
from .QVaR import analyze_qvar
from .reversals import analyze_reversals

__all__ = [
    "analyze_benchmark",
    "analyze_co_epms",
    "compute_metrics",
    "run_diagnostics",
    "epm_distribution",
    "epm",
    "analyze_epm_probability",
    "analyze_epm_sequences",
    "analyze_lead_lag",
    "analyze_magnitude",
    "analyze_multivariate",
    "analyze_profitability",
    "analyze_qvar",
    "analyze_reversals",
]


os.makedirs(OUTPUT_DIR, exist_ok=True)
