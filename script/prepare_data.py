from pathlib import Path
import numpy as np
import pandas as pd

# 1. Define file paths cleanly
BASE_DIR = Path(r"C:\Users\HomePC\Documents\Aradel OIP")
RAW_FILE = BASE_DIR / "data" / "raw" / "nigeria_oil_monthly.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# 2. Load and sort chronologically (oldest to newest)
df = pd.read_csv(RAW_FILE)
df["period"] = pd.to_datetime(df["period"])
df = df.sort_values("period").reset_index(drop=True)

# 3. Ensure numeric columns are clean floats
numeric_cols = [
    "crude_oil_bbl", "condensate_bbl", "total_bbl",
    "crude_oil_bopd", "condensate_bopd", "total_bopd",
    "crude_share_pct", "terminals_reporting", "terminals_producing"
]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# 4. Feature Engineering & Operational KPIs
# Month-over-Month (MoM) production change (%)
df["mom_change_pct"] = df["total_bopd"].pct_change() * 100

# Year-over-Year (YoY) production change (%)
df["yoy_change_pct"] = df["total_bopd"].pct_change(periods=12) * 100

# Rolling 3-month and 6-month moving averages
df["rolling_3m_bopd"] = df["total_bopd"].rolling(window=3, min_periods=1).mean()
df["rolling_6m_bopd"] = df["total_bopd"].rolling(window=6, min_periods=1).mean()

# Terminal Availability % (producing terminals vs. reporting terminals)
df["terminal_availability_pct"] = np.where(
    df["terminals_reporting"] > 0,
    (df["terminals_producing"] / df["terminals_reporting"]) * 100,
    0
)
df["offline_terminals"] = df["terminals_reporting"] - df["terminals_producing"]

# 5. Simple Z-Score Anomaly Detection (comparing each month to its 6-month rolling baseline)
rolling_std = df["total_bopd"].rolling(window=6, min_periods=2).std().fillna(0)
df["z_score"] = np.where(
    rolling_std > 0,
    (df["total_bopd"] - df["rolling_6m_bopd"]) / rolling_std,
    0
)

df["operational_status"] = np.select(
    [df["z_score"] <= -1.8, df["z_score"] >= 1.8],
    ["Abnormal Drop", "Abnormal Surge"],
    default="Normal"
)

# 6. Automated Engineering Decision Log (rule-based observations)
def build_decision_note(row):
    notes = []
    if row["operational_status"] == "Abnormal Drop":
        notes.append(
            f"Significant output drop ({row['mom_change_pct']:.1f}% MoM; Z-score {row['z_score']:.2f}) "
            f"below 6-month baseline—review export terminal outages and trunkline availability."
        )
    elif row["operational_status"] == "Abnormal Surge":
        notes.append(
            f"Output surged ({row['mom_change_pct']:+.1f}% MoM) above 6-month baseline—verify "
            f"stream restarts or deferred volume recovery."
        )

    if row["terminal_availability_pct"] < 82.0:
        notes.append(
            f"Terminal availability dipped to {row['terminal_availability_pct']:.1f}% "
            f"({int(row['offline_terminals'])} of {int(row['terminals_reporting'])} streams offline)—"
            f"assess maintenance or evacuation bottlenecks."
        )

    if not notes:
        notes.append(
            f"Production stable at {row['total_bopd']:,.0f} bopd with "
            f"{row['terminal_availability_pct']:.1f}% stream availability."
        )

    return " ".join(notes)

df["engineering_decision_note"] = df.apply(build_decision_note, axis=1)

# 7. Save cleaned dataset for Power BI
output_file = PROCESSED_DIR / "oil_production_clean.csv"
df.to_csv(output_file, index=False)

print(f"Done! Saved {len(df)} rows to: {output_file}")
print("\nSample Engineering Decision Notes (Latest 3 Months):")
for _, r in df.tail(3).iterrows():
    print(f"- {r['period'].strftime('%Y-%m')}: [{r['operational_status']}] {r['engineering_decision_note']}")