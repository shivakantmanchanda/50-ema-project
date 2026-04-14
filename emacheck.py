"""

import pandas as pd

# -------- CONFIG --------
CSV_FILE = "infy.csv"   # change this
EMA_PERIOD = 50
# ------------------------

# Read CSV
df = pd.read_csv(CSV_FILE)
df['Close'] = (
    df['Close']
    .astype(str)          # ensure string
    .str.replace(',', '') # remove commas
    .astype(float)        # convert to float
)


# Ensure Date is datetime & sorted
df['Date'] = pd.to_datetime(df['Date'])
df = df.sort_values('Date').reset_index(drop=True)

# Safety check
if len(df) < EMA_PERIOD:
    raise ValueError("Not enough data to calculate 50 EMA")

# Calculate 50 EMA
df['EMA_50'] = df['Close'].ewm(span=EMA_PERIOD, adjust=False).mean()

# Get latest values
latest_close = df.iloc[-1]['Close']
latest_ema = df.iloc[-1]['EMA_50']
latest_date = df.iloc[-1]['Date'].date()

# Check condition
print(f"Date: {latest_date}")
print(f"Latest Close (LTP): {latest_close:.2f}")
print(f"50 EMA: {latest_ema:.2f}")

if latest_close > latest_ema:
    print("🟢 Price is ABOVE 50 EMA (Bullish)")
else:
    print("🔴 Price is BELOW 50 EMA (Bearish)")

import os

# ---------- RESULT PREPARATION ----------
stock_name = os.path.splitext(os.path.basename(CSV_FILE))[0]

signal = (
    "ABOVE 50 EMA (Bullish)"
    if latest_close > latest_ema
    else "BELOW 50 EMA (Bearish)"
)

result_df = pd.DataFrame({
    "Stock": [stock_name],
    "EMA_50_Signal": [signal],
    "Date": [latest_date],
    "Close": [round(latest_close, 2)],
    "EMA_50": [round(latest_ema, 2)]
})

# ---------- WRITE TO EXCEL ----------
OUTPUT_FILE = "ema_results.xlsx"

# Append if file exists, else create new
if os.path.exists(OUTPUT_FILE):
    existing_df = pd.read_excel(OUTPUT_FILE)
    final_df = pd.concat([existing_df, result_df], ignore_index=True)
else:
    final_df = result_df

final_df.to_excel(OUTPUT_FILE, index=False)

print(f"✅ Result saved to {OUTPUT_FILE}")
"""
import pandas as pd
import os

# ---------- CONFIG ----------
DATA_FOLDER = "./data"        # folder containing CSV files
EMA_PERIOD = 50
OUTPUT_FILE = "ema_results.xlsx"
# ----------------------------

results = []

for file in os.listdir(DATA_FOLDER):
    if not file.lower().endswith(".csv"):
        continue

    csv_path = os.path.join(DATA_FOLDER, file)
    stock_name = os.path.splitext(file)[0]

    try:
        df = pd.read_csv(csv_path)
        if 'Date' not in df.columns and 'Price' in df.columns:
            df.rename(columns={'Price': 'Date'}, inplace=True)
        required_cols = ['Date', 'Close']
        if not all(col in df.columns for col in required_cols):
            raise ValueError(f"Required columns missing in {stock_name}: {df.columns.tolist()}")

        df['Close'] = pd.to_numeric(
        df['Close'].astype(str).str.replace(',', ''),errors='coerce'
        )
        df = df.dropna(subset=['Close'])

        # Date handling
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.sort_values('Date').reset_index(drop=True)

        # Safety check
        if len(df) < EMA_PERIOD:
            print(f"⚠️ Skipping {stock_name} (not enough data)")
            continue

        # EMA calculation
        df['EMA_50'] = df['Close'].ewm(span=EMA_PERIOD, adjust=False).mean()

        latest = df.iloc[-1]

        signal = (
            "ABOVE 50 EMA (Bullish)"
            if latest['Close'] > latest['EMA_50']
            else "BELOW 50 EMA (Bearish)"
        )

        results.append({
            "Stock": stock_name,
            "Date": latest['Date'].date(),
            "Close": round(latest['Close'], 2),
            "EMA_50": round(latest['EMA_50'], 2),
            "EMA_50_Signal": signal
        })

        print(f"✅ Processed {stock_name}")

    except Exception as e:
        print(f"❌ Error processing {stock_name}: {e}")

# ---------- SAVE RESULTS ----------
if results:
    result_df = pd.DataFrame(results)

    if os.path.exists(OUTPUT_FILE):
        existing_df = pd.read_excel(OUTPUT_FILE)
        result_df = pd.concat([existing_df, result_df], ignore_index=True)

    result_df.to_excel(OUTPUT_FILE, index=False)
    print(f"\n📁 Results saved to {OUTPUT_FILE}")
else:
    print("⚠️ No valid CSV files processed")

