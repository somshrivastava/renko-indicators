import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =========================
# CONFIG (MATCH YOUR TV SETTINGS)
# =========================
RENKO_FILE = "renko_1pct_rth.csv"

RSI_LEN = 9
WMA_LEN = 21

UPPER = 60
LOWER = 40
MID = 50

# =========================
# LOAD RENKO
# =========================
df = pd.read_csv(RENKO_FILE, parse_dates=["time"])
df = df.sort_values("brick_index").reset_index(drop=True)

# =========================
# RSI(9) ON RENKO CLOSE
# =========================
delta = df["close"].diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)

avg_gain = gain.ewm(alpha=1/RSI_LEN, adjust=False).mean()
avg_loss = loss.ewm(alpha=1/RSI_LEN, adjust=False).mean()

rs = avg_gain / avg_loss
df["rsi"] = 100 - (100 / (1 + rs))

# =========================
# WMA(21) OF RSI
# =========================
weights = np.arange(1, WMA_LEN + 1)

def wma(series):
    return np.dot(series, weights) / weights.sum()

df["wma"] = df["rsi"].rolling(WMA_LEN).apply(wma, raw=True)

# =========================
# HM CROSS DETECTION
# =========================
df["hm_state"] = 0
df["hm_cross"] = None

for i in range(1, len(df)):
    if pd.isna(df.loc[i, "wma"]):
        continue

    rsi_prev = df.loc[i-1, "rsi"]
    rsi_now = df.loc[i, "rsi"]
    wma_prev = df.loc[i-1, "wma"]
    wma_now = df.loc[i, "wma"]

    if rsi_prev <= wma_prev and rsi_now > wma_now:
        df.loc[i, "hm_cross"] = "HILEGA"
        df.loc[i, "hm_state"] = 1

    elif rsi_prev >= wma_prev and rsi_now < wma_now:
        df.loc[i, "hm_cross"] = "MILEGA"
        df.loc[i, "hm_state"] = -1

    else:
        df.loc[i, "hm_state"] = df.loc[i-1, "hm_state"]

# =========================
# PLOTTING (2 PANES)
# =========================
fig, (ax_price, ax_hm) = plt.subplots(
    2, 1,
    figsize=(15, 8),
    gridspec_kw={"height_ratios": [3, 1]},
    sharex=True
)

# =========================
# RENKO PLOT (TOP) — WITH TIMESTAMPS
# =========================
x = 0
y = df.loc[0, "close"] - df.loc[0, "brick_size"]

y_values = []

for _, row in df.iterrows():
    size = row["brick_size"]
    direction = row["dir"]
    t = row["time"]

    if direction == 1:
        y += size
        color = "#1fa67a"
    else:
        y -= size
        color = "#e04f5f"

    # draw renko brick
    rect = plt.Rectangle(
        (x, y),
        1,
        size,
        facecolor=color,
        edgecolor="black"
    )
    ax_price.add_patch(rect)

    # save y-range
    y_values.extend([y, y + size])

    # timestamp label (TradingView-style)
    ax_price.text(
        x + 0.5,
        y + size / 2,
        pd.to_datetime(t).strftime("%m-%d\n%H:%M"),
        ha="center",
        va="center",
        fontsize=7,
        color="white",
        rotation=90
    )

    x += 1

# force y-limits so bricks appear
ax_price.set_ylim(min(y_values) * 0.995, max(y_values) * 1.005)
ax_price.set_xlim(0, x)

ax_price.set_ylabel("Price")
ax_price.set_title("Renko (Percentage LTP 1%)")


# =========================
# HM OSCILLATOR (BOTTOM)
# =========================
ax_hm.plot(df["rsi"], color="#4da6ff", linewidth=1.5, label="RSI 9")
ax_hm.plot(df["wma"], color="#ff66cc", linewidth=1.5, label="WMA 21")

# Fill area
ax_hm.fill_between(
    range(len(df)),
    df["rsi"],
    df["wma"],
    where=df["rsi"] >= df["wma"],
    color="lightgreen",
    alpha=0.6
)

ax_hm.fill_between(
    range(len(df)),
    df["rsi"],
    df["wma"],
    where=df["rsi"] < df["wma"],
    color="lightcoral",
    alpha=0.6
)

# Levels
ax_hm.axhline(UPPER, color="gray", linestyle="--", linewidth=0.7)
ax_hm.axhline(LOWER, color="gray", linestyle="--", linewidth=0.7)
ax_hm.axhline(MID, color="gray", linestyle=":", linewidth=0.7)

# Cross markers
for i, row in df.iterrows():
    if row["hm_cross"] == "HILEGA":
        ax_hm.scatter(i, row["rsi"], marker="^", color="green", s=80)
    elif row["hm_cross"] == "MILEGA":
        ax_hm.scatter(i, row["rsi"], marker="v", color="red", s=80)

ax_hm.set_ylim(0, 100)
ax_hm.set_ylabel("HM")
ax_hm.legend(loc="upper left")

plt.tight_layout()
plt.show()
