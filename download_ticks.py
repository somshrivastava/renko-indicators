from ib_insync import *
import pandas as pd
from datetime import datetime, timedelta
import pytz
import time

# =========================
# CONFIG
# =========================
SYMBOL = "SLV"                 # change if needed
EXCHANGE = "ARCA"
CURRENCY = "USD"

DAYS = 21                     # RTH days
MAX_TICKS_PER_REQ = 1000
SLEEP_SEC = 0.35               # pacing-safe

TIMEZONE = pytz.timezone("US/Eastern")
RTH_START = "09:30"
RTH_END = "16:00"

OUTPUT_FILE = "ticks_rth.csv"

# =========================
# CONNECT TO IBKR
# =========================
ib = IB()
ib.connect("127.0.0.1", 7497, clientId=19)   # 7497 = paper

contract = Stock(SYMBOL, EXCHANGE, CURRENCY)
ib.qualifyContracts(contract)

print(f"[INFO] Connected to IBKR")
print(f"[INFO] Fetching {DAYS} RTH days of tick data for {SYMBOL}")

# =========================
# TIME WINDOW
# =========================
end_time = datetime.now(pytz.UTC)
start_time = end_time - timedelta(days=DAYS + 2)  # buffer for weekends

all_ticks = []
req_count = 0

# =========================
# FETCH LOOP
# =========================
while end_time > start_time:
    req_count += 1
    print(f"[REQ {req_count}] Requesting ticks ending at {end_time}")

    ticks = ib.reqHistoricalTicks(
        contract,
        startDateTime="",
        endDateTime=end_time,
        numberOfTicks=MAX_TICKS_PER_REQ,
        whatToShow="TRADES",
        useRth=True
    )

    if not ticks:
        print("[WARN] No ticks returned — stopping")
        break

    all_ticks.extend(ticks)

    oldest_tick = ticks[0].time
    end_time = oldest_tick - timedelta(milliseconds=1)

    print(
        f"[REQ {req_count}] "
        f"Received {len(ticks)} ticks | "
        f"Total collected: {len(all_ticks)} | "
        f"Oldest tick: {oldest_tick}"
    )

    time.sleep(SLEEP_SEC)

ib.disconnect()
print("[INFO] IBKR connection closed")

# =========================
# CLEAN + FILTER
# =========================
print("[INFO] Processing tick data...")

df = pd.DataFrame(
    [(t.time, t.price, t.size) for t in all_ticks],
    columns=["time", "price", "size"]
)

# Convert to ET
df["time"] = pd.to_datetime(df["time"], utc=True).dt.tz_convert(TIMEZONE)

# RTH filter (double safety)
df = (
    df.set_index("time")
      .between_time(RTH_START, RTH_END)
      .reset_index()
)

df = df.sort_values("time").drop_duplicates().reset_index(drop=True)

# =========================
# SAVE
# =========================
df.to_csv(OUTPUT_FILE, index=False)

print("[DONE]")
print(f"[DONE] Saved {len(df)} ticks to {OUTPUT_FILE}")
print(f"[DONE] Date range: {df['time'].iloc[0]} → {df['time'].iloc[-1]}")
