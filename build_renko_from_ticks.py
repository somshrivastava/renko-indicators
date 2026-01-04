import pandas as pd

# =========================
# CONFIG
# =========================
TICKS_FILE = "ticks_rth.csv"
OUTPUT_FILE = "renko_1pct_rth.csv"

PCT = 0.01   # 1% of anchor price

# =========================
# LOAD TICKS
# =========================
print("[INFO] Loading tick data...")
ticks = pd.read_csv(TICKS_FILE, parse_dates=["time"])
ticks = ticks.sort_values("time").reset_index(drop=True)

print(f"[INFO] Loaded {len(ticks)} ticks")
print(f"[INFO] Range: {ticks['time'].iloc[0]} → {ticks['time'].iloc[-1]}")

# =========================
# FIXED BRICK SIZE (GLOBAL ANCHOR)
# =========================
anchor_price = ticks.iloc[-1]["price"]
brick_size = anchor_price * PCT

print(f"[INFO] Anchor price (latest tick): {anchor_price}")
print(f"[INFO] FIXED brick size (1%): {brick_size}")

# =========================
# BUILD RENKO (NO REVERSAL)
# =========================
bricks = []

last_renko_close = anchor_price
brick_index = 0

for _, row in ticks.iterrows():
    price = row["price"]
    t = row["time"]

    while True:
        move = price - last_renko_close

        if abs(move) < brick_size:
            break

        direction = 1 if move > 0 else -1

        last_renko_close += direction * brick_size
        brick_index += 1

        bricks.append({
            "brick_index": brick_index,
            "time": t,
            "close": round(last_renko_close, 6),
            "dir": direction,
            "brick_size": round(brick_size, 6)
        })

print(f"[DONE] Built {brick_index} Renko bricks")

# =========================
# SAVE CSV
# =========================
renko = pd.DataFrame(bricks)
renko.to_csv(OUTPUT_FILE, index=False)

print(f"[DONE] Saved Renko CSV → {OUTPUT_FILE}")
