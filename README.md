# Operations Intelligence Platform: Production & Flaring Monitor

An interactive oil and gas production and flaring monitoring tool built with **Python** and **Power BI**, designed around Nigerian upstream/midstream operational data to support engineering review and decision-making.

🔗 **[Launch Live Interactive Dashboard (Power BI)](https://app.powerbi.com/view?r=eyJrIjoiMTE5YWVkODktNjczMS00MzBmLThkY2YtYzk2NGY4NTVhMDJlIiwidCI6IjM3MmNmNmE1LTQ0ZTQtNDA5Ny1iODczLWU2NjZjODQzMDMzNiJ9)**

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Dashboard Views](#dashboard-views)
3. [Architecture & Data Flow](#architecture--data-flow)
4. [Datasets & Sources](#datasets--sources)
5. [Step-by-Step Build Walkthrough](#step-by-step-build-walkthrough)
   - [Step 1: Inspect & Standardize NUPRC Monthly Oil Data](#step-1-inspect--standardize-nuprc-monthly-oil-data)
   - [Step 2: Clean Data, Compute KPIs & Flag Anomalies](#step-2-clean-data-compute-kpis--flag-anomalies)
   - [Step 3: Integrate World Bank Nigeria Gas Flaring Data](#step-3-integrate-world-bank-nigeria-gas-flaring-data)
   - [Step 4: Build Interactive Power BI Views & Decision Log](#step-4-build-interactive-power-bi-views--decision-log)
6. [Engineering Decision Log & KPI Logic](#engineering-decision-log--kpi-logic)
7. [How to Run](#how-to-run)
8. [Limitations & Future Improvements](#limitations--future-improvements)
9. [Repository Structure](#repository-structure)

---

## Project Overview

In oil and gas operations, raw production tables and flaring reports are often reviewed in silos—making it harder to spot sudden output drops, track terminal/stream availability, or compare production trends against gas flaring intensity over time.

This project provides a practical **Operations Intelligence Platform** combining Python data preparation with a multi-page Power BI report to monitor historical Nigerian oil production and flaring indicators.

### Key Capabilities
- **Automated Data Cleaning & Standardization:** Converts raw monthly production records and annual flaring tables into a clean, analysis-ready CSV dataset (`data/processed/oil_and_flaring_master.csv`).
- **Operational KPIs & Rolling Baselines:** Computes daily oil/condensate rates (`bopd`), Month-over-Month (`MoM`) and Year-over-Year (`YoY`) percentage changes, 3-month and 6-month rolling moving averages, and terminal availability percentages.
- **Statistical Anomaly Detection:** Flags unusual monthly production shifts using a Z-score threshold against a 6-month rolling baseline.
- **Engineering Decision Log:** Generates plainspoken, rule-based operational observations explaining notable output drops, surges, or availability dips rather than showing charts alone.

---

## Dashboard Views

### Executive Overview
![Executive Overview](screenshots/01_executive_overview.png)

### Flaring & Availability
![Flaring & Availability](screenshots/02_flaring_availability.png)

---

## Architecture & Data Flow

Rather than loading messy raw files directly into Power BI, preprocessing, rolling statistics, anomaly flags, and decision notes are computed in Python first, then visualized in Power BI Desktop:

```text
[Raw Public Datasets: data/raw/]
  ├── nigeria_oil_monthly.csv (NUPRC monthly series via Dataminal, Jan 2020 – Oct 2026)
  └── Flare-volume-and-intensity-estimates-2012-2025.xlsx (World Bank GGFR, 2012–2025)
           │
           ▼  script/prepare_data.py
[Cleaned Monthly Oil & KPIs: data/processed/oil_production_clean.csv]
           │
           ▼  script/combined_dataset.py
[Master Analytical Table: data/processed/oil_and_flaring_master.csv]
           │
           ▼  Power BI Desktop (dashboard/Operations_Intel.pbix)
[Interactive Pages: Executive Overview | Flaring & Availability]
```

---

## Datasets & Sources

All data used in this project comes from legitimate public sources without fabrication:

- **Nigerian Upstream Petroleum Regulatory Commission (NUPRC) — Monthly Crude Oil & Condensate Production (Jan 2020 – Oct 2026)**
  Normalized monthly series (`nigeria_oil_monthly.csv`, 82 monthly records) covering crude oil, blended/unblended condensate, total barrels/daily averages (`bopd`), reporting/producing terminals, and release metadata.

- **World Bank Global Gas Flaring Reduction Partnership (GGFR) — Flare Volume and Flaring Intensity Estimates (2012–2025)**
  Excel workbook (`Flare-volume-and-intensity-estimates-2012-2025.xlsx`) filtered to the Nigeria series across Flare volume (`bcm`), Flaring intensity (`m³/bbl`), and Oil production (`kbbl/day`), merged by year onto the monthly oil dataset.

---

## Step-by-Step Build Walkthrough

### Step 1: Inspect & Standardize NUPRC Monthly Oil Data
Ran `script/header_checker.py` to inspect column headers, date formats, and sample rows from `data/raw/nigeria_oil_monthly.csv` before writing transformation logic.

### Step 2: Clean Data, Compute KPIs & Flag Anomalies
Built `script/prepare_data.py` to:
- Parse `period` into a proper datetime column and sort chronologically from oldest to newest.
- Coerce numeric fields safely and calculate `mom_change_pct`, `yoy_change_pct`, `rolling_3m_bopd`, `rolling_6m_bopd`, `terminal_availability_pct`, and `offline_terminals`.
- Compute a 6-month rolling Z-score on `total_bopd` to classify months as `Abnormal Drop`, `Abnormal Surge`, or `Normal`, and generate `engineering_decision_note` entries.
- Export `data/processed/oil_production_clean.csv`.

### Step 3: Integrate World Bank Nigeria Gas Flaring Data
Ran `script/inspect_worldbank.py` to verify sheet names and Nigeria rows, then built `script/combined_dataset.py` to reshape the wide year columns (2012–2025) into tidy long format, calculate annual flaring YoY change, and left-join onto the monthly oil table to produce `data/processed/oil_and_flaring_master.csv`.

### Step 4: Build Interactive Power BI Views & Decision Log
Loaded `oil_and_flaring_master.csv` into Power BI Desktop (`dashboard/Operations_Intel.pbix`) and built two report pages:
- **Executive Overview:** Features KPI cards (`Latest Daily Output (bopd)`, `Avg Terminal Availability %`, `Latest Flare Intensity (m3/bbl)`), a trend line comparing monthly daily output against the 3-month rolling average, interactive slicers, and the Engineering Decision Log table.
- **Flaring & Availability:** Pairs annual World Bank gas flaring volume (`bcm`) and flaring intensity (`m³/bbl`) with monthly terminal availability (`%`) across time.

---

## Engineering Decision Log & KPI Logic

- **Terminal Availability (%):** `(terminals_producing / terminals_reporting) * 100` (stored on a 0–100 scale in Python, so Power BI measures average it directly without multiplying by 100).
- **Rolling Baselines & Z-Score:** Each month's `total_bopd` is compared against a 6-month rolling mean and standard deviation (`|Z| >= 1.8` flags an abnormal drop or surge).
- **Decision Log Rules:** Deterministic rules flag months with abnormal production drops/surges or terminal availability below `82%`, outputting concise operational notes in plain engineering language rather than opaque predictions.

---

## How to Run

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Prepare monthly NUPRC oil data, KPIs, anomalies, and decision notes
python script/prepare_data.py

# 3. Merge World Bank Nigeria flaring data into the master dataset
python script/combined_dataset.py

# 4. Open dashboard/Operations_Intel.pbix in Power BI Desktop and click Refresh
```

---

## Limitations & Future Improvements

- **Limitations:** Monthly NUPRC figures reflect aggregated national/terminal reporting rather than daily field or wellhead SCADA telemetry, and World Bank flaring intensity values are annual through 2025.
- **Future Improvements:** Expand coverage to asset/terminal-level breakdowns, add automated scheduled data refresh workflows, and refine visual formatting and drill-through views as new monthly releases become available.

---

## Repository Structure

```text
Operations-Intelligence-Platform/
├── data/
│   ├── raw/
│   │   ├── nigeria_oil_monthly.csv
│   │   └── Flare-volume-and-intensity-estimates-2012-2025.xlsx
│   └── processed/
│       ├── oil_production_clean.csv
│       ├── worldbank_nigeria_flaring_2012_2025.csv
│       └── oil_and_flaring_master.csv
├── script/
│   ├── header_checker.py
│   ├── prepare_data.py
│   ├── inspect_worldbank.py
│   └── combined_dataset.py
├── dashboard/
│   └── Operations_Intel.pbix
├── screenshots/
│   ├── 01_executive_overview.png
│   └── 02_flaring_availability.png
├── requirements.txt
└── README.md
```
