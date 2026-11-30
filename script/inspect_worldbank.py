from pathlib import Path
import pandas as pd

BASE_DIR = Path(r"C:\Users\HomePC\Documents\Aradel OIP")
RAW_DIR = BASE_DIR / "data" / "raw"

wb_files = [
    "Flare-volume-and-intensity-estimates-2012-2025.xlsx",
    "Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx",
]

for fname in wb_files:
    fpath = RAW_DIR / fname
    print("=" * 70)
    print("FILE:", fname)
    xl = pd.ExcelFile(fpath)
    print("Sheet names:", xl.sheet_names)

    for sheet in xl.sheet_names:
        df = pd.read_excel(fpath, sheet_name=sheet)
        print(f"\n--- Sheet: {sheet} (rows: {len(df)}, cols: {len(df.columns)}) ---")
        print("Columns:", df.columns.tolist())

        # Search for Nigeria in text columns if present
        nigeria_mask = df.apply(
            lambda r: r.astype(str).str.contains("Nigeria", case=False, na=False).any(),
            axis=1,
        )
        ng_df = df[nigeria_mask]
        print(f"Rows matching 'Nigeria': {len(ng_df)}")
        if not ng_df.empty:
            print(ng_df.head(5))