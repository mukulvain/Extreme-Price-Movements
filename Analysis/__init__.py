import os


OUTPUT_DIR = "./Results/"
COLUMNS = [
    "HFT_D",
    "HFT_S",
    "HFT_NET",
    "nHFT_D",
    "nHFT_S",
    "nHFT_NET",
    "HFT_D_Num",
    "HFT_S_Num",
    "HFT_NET_Num",
    "nHFT_D_Num",
    "nHFT_S_Num",
    "nHFT_NET_Num",
]
NUM_METRICS = [
    "HFT_NET_Num",
    "HFT_D_Num",
    "HFT_S_Num",
    "nHFT_NET_Num",
    "nHFT_D_Num",
    "nHFT_S_Num",
]
VOL_METRICS = ["HFT_NET", "HFT_D", "HFT_S", "nHFT_NET", "nHFT_D", "nHFT_S"]
PREDICTORS = ["HFT_NET", "Returns", "ShareVolume", "RelativeSpread"]
PCT_EXPECTED = 99
START_TIME = "09:15:00"
ANALYZE_START = "09:30:00"
ANALYZE_END = "15:30:00"
INTERVAL_SECONDS = 10

os.makedirs(OUTPUT_DIR, exist_ok=True)
