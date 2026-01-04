import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# =========================
# CONFIG
# =========================
RENKO_CSV = "renko_1pct_minute.csv"
BRICK_SIZE_PCT = 0.01  # 1%

# =========================
# LOAD DATA
# =========================
df = pd.read_csv(RENKO_CSV)

df = df.sort_values("brick_index").reset_index(drop=True)

# Brick size = 1% of LAST price (constant)
last_price = df["close"].iloc[-1]
brick_size = last_price * BRICK_SIZE_PCT

# =========================
# PLOT SETUP
# =========================
fig, (ax_price, ax_hm) = plt.subplots(
    2, 1,
    figsize=(14, 8),
    gridspec_kw={"height_ratios": [3, 1]},
    sharex=True
)

# =========================
# RENKO BRICKS
# =========================
for i in range(len(df)):
    x = df.loc[i, "brick_index"]
    close = df.loc[i, "close"]
    direction = df.loc[i, "direction"]

    if direction == 1:
        open_price = close - brick_size
        color = "green"
    else:
        open_price = close + brick_size
        color = "red"

    rect = Rectangle(
        (x - 0.45, open_price),
        0.9,
        brick_size,
        facecolor=color,
        edgecolor=color
    )

    ax_price.add_patch(rect)

# =========================
# WMA OVERLAY
# =========================
ax_price.plot(
    df["brick_index"],
    df["wma_21"],
    color="orange",
    linewidth=2,
    label="WMA 21"
)

ax_price.set_ylabel("Price")
ax_price.set_title("Minute-based Renko + Hilega Milega")
ax_price.grid(True)
ax_price.legend()

# =========================
# HILEGA MILEGA PANEL
# =========================
ax_hm.plot(
    df["brick_index"],
    df["rsi_9"],
    color="blue",
    linewidth=2,
    label="RSI 9"
)

ax_hm.axhline(60, color="green", linestyle="--", alpha=0.6)
ax_hm.axhline(40, color="red", linestyle="--", alpha=0.6)

ax_hm.set_ylim(0, 100)
ax_hm.set_ylabel("HM (RSI)")
ax_hm.grid(True)
ax_hm.legend()

# =========================
# FINALIZE
# =========================
plt.xlabel("Renko Brick Index")
plt.tight_layout()
plt.show()
