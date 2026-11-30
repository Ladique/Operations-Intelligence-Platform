from pathlib import Path
import pandas as pd

BASE_DIR = Path(r"C:\Users\HomePC\Documents\Aradel OIP")
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

wb_file = RAW_DIR / "Flare-volume-and-intensity-estimates-2012-2025.xlsx"
oil_file = PROCESSED_DIR / "oil_production_clean.csv"


def extract_nigeria_sheet(filepath: Path, sheet_name: str, value_col_name: str) -> pd.DataFrame:
    """Extracts the Nigeria row from a wide year-column World Bank sheet and melts to long format."""
    df = pd.read_excel(filepath, sheet_name=sheet_name)
    first_col = df.columns[0]

    ng_row = df[df[first_col].astype(str).str.strip().str.lower() == "nigeria"]
    if ng_row.empty:
        raise ValueError(f"Could not find 'Nigeria' in sheet '{sheet_name}'")

    # Keep only year columns (2012..2025)
    year_cols = [c for c in df.columns if str(c).strip().isdigit()]
    melted = ng_row[year_cols].melt(var_name="year", value_name=value_col_name)
    melted["year"] = melted["year"].astype(int)
    melted[value_col_name] = pd.to_numeric(melted[value_col_name], errors="coerce")
    return melted


# 1. Extract Nigeria flaring & benchmark columns from World Bank Excel
flare_vol_df = extract_nigeria_sheet(wb_file, "Flare volume", "wb_flare_volume_bcm")
flare_int_df = extract_nigeria_sheet(wb_file, "Flaring intensity", "wb_flare_intensity_m3_bbl")
wb_oil_df = extract_nigeria_sheet(wb_file, "Oil production", "wb_oil_prod_kbbl_day")

wb_nigeria = (
    flare_vol_df
    .merge(flare_int_df, on="year", how="outer")
    .merge(wb_oil_df, on="year", how="outer")
    .sort_values("year")
    .reset_index(drop=True)
)

# Year-over-year flare volume change (%)
wb_nigeria["wb_flare_yoy_pct"] = wb_nigeria["wb_flare_volume_bcm"].pct_change() * 100

# 2. Load cleaned monthly NUPRC oil dataset
oil_df = pd.read_csv(oil_file)
oil_df["period"] = pd.to_datetime(oil_df["period"])
oil_df["year"] = oil_df["year"].astype(int)

# 3. Merge annual World Bank context onto monthly oil data by year
master_df = oil_df.merge(wb_nigeria, on="year", how="left")
master_df = master_df.sort_values("period").reset_index(drop=True)

# Save master dataset for Power BI
master_path = PROCESSED_DIR / "oil_and_flaring_master.csv"
master_df.to_csv(master_path, index=False)
wb_nigeria.to_csv(PROCESSED_DIR / "worldbank_nigeria_flaring_2012_2025.csv", index=False)

print(f"Saved master dataset ({len(master_df)} rows, {len(master_df.columns)} cols) to:")
print(f"  {master_path}")
print("\nWorld Bank Nigeria Summary (2020-2025):")
print(wb_nigeria[wb_nigeria["year"] >= 2020].to_string(index=False))