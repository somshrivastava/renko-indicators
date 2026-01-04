import pandas as pd
import numpy as np

# =========================
# CONFIG (HM SETTINGS)
# =========================
RENKO_FILE = "renko_1pct_rth.csv"
OUTPUT_FILE = "hm_on_renko.csv"

RSI_LEN = 9
WMA_LEN = 21

# =========================
# LOAD RENKO
# =========================
print("[INFO] Loading Renko data...")
df = pd.read_csv(RENKO_FILE, parse_dates=["time"])
df = df.sort_values("brick_index").reset_index(drop=True)

print(f"[INFO] Loaded {len(df)} Renko bricks")

# =========================
# RSI(9) ON RENKO CLOSE
# =========================
print("[INFO] Computing RSI(9)...")

delta = df["close"].diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)

avg_gain = gain.ewm(alpha=1/RSI_LEN, adjust=False).mean()
avg_loss = loss.ewm(alpha=1/RSI_LEN, adjust=False).mean()

rs = avg_gain / avg_loss
df["rsi_9"] = 100 - (100 / (1 + rs))

# =========================
# WMA(21) ON RENKO CLOSE
# =========================
print("[INFO] Computing WMA(21)...")

weights = np.arange(1, WMA_LEN + 1)

def wma(series):
    return np.dot(series, weights) / weights.sum()

df["wma_21"] = (
    df["close"]
    .rolling(WMA_LEN)
    .apply(wma, raw=True)
)

# =========================
# HM CROSS DETECTION
# =========================
print("[INFO] Detecting Hilega / Milega crosses...")

df["hm_signal"] = None
df["hm_state"] = None   # +1 bullish, -1 bearish

for i in range(1, len(df)):
    if pd.isna(df.loc[i - 1, "rsi_9"]) or pd.isna(df.loc[i - 1, "wma_21"]):
        continue

    rsi_prev = df.loc[i - 1, "rsi_9"]
    rsi_now = df.loc[i, "rsi_9"]
    wma_prev = df.loc[i - 1, "wma_21"]
    wma_now = df.loc[i, "wma_21"]

    if rsi_prev <= wma_prev and rsi_now > wma_now:
        df.loc[i, "hm_signal"] = "HILEGA"
        df.loc[i, "hm_state"] = 1

    elif rsi_prev >= wma_prev and rsi_now < wma_now:
        df.loc[i, "hm_signal"] = "MILEGA"
        df.loc[i, "hm_state"] = -1

    else:
        df.loc[i, "hm_state"] = df.loc[i - 1, "hm_state"]

# =========================
# SAVE
# =========================
df.to_csv(OUTPUT_FILE, index=False)

print("[DONE]")
print(f"[DONE] Saved HM data → {OUTPUT_FILE}")
print(f"[DONE] Columns: {list(df.columns)}")
