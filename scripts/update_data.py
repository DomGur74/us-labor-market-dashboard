
import pandas as pd
import requests
from datetime import datetime
from pathlib import Path

# BLS API settings
BLS_API_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# Retrieve the current year and previous two years
END_YEAR = datetime.now().year
START_YEAR = END_YEAR - 2

# Define project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_DIR / "data" / "labor_market_data.csv"

# Define selected BLS indicators
series = {
    "Civilian Employment": "LNS12000000",
    "Total Nonfarm Employment": "CES0000000001",
    "Unemployment Rate": "LNS14000000",
    "Average Hourly Earnings": "CES0500000003",
    "Average Weekly Hours": "CES0500000002",
    "Labor Productivity": "PRS85006092",
    "Consumer Price Index": "CUUR0000SA0"}

# Request recent observations from BLS
payload = {
    "seriesid": list(series.values()),
    "startyear": str(START_YEAR),
    "endyear": str(END_YEAR)}

print("Connecting to the BLS API...")

response = requests.post(BLS_API_URL, json=payload, timeout=60)
response.raise_for_status()

data = response.json()

if data.get("status") != "REQUEST_SUCCEEDED":
    raise RuntimeError(f"BLS API request failed: {data.get('message', 'Unknown error')}")

print("BLS API connection successful.")

# Process returned observations
records = []
skipped_observations = 0
series_names = {series_id: name for name, series_id in series.items()}

for result in data["Results"]["series"]:
    series_id = result["seriesID"]
    series_name = series_names.get(series_id, series_id)

    for item in result["data"]:
        year = int(item["year"])
        period = item["period"]

        if period.startswith("M") and period[1:].isdigit():
            month = int(period[1:])
            if not 1 <= month <= 12:
                continue
            observation_date = pd.Timestamp(year=year, month=month, day=1)
            frequency = "Monthly"

        elif period.startswith("Q") and period[1:].isdigit():
            quarter = int(period[1:])
            if not 1 <= quarter <= 4:
                continue
            observation_date = pd.Period(f"{year}Q{quarter}", freq="Q").start_time
            frequency = "Quarterly"

        else:
            continue

        try:
            value = float(item["value"])
        except (ValueError, TypeError):
            skipped_observations += 1
            continue

        footnotes = "; ".join(
            note.get("text", "")
            for note in item.get("footnotes", [])
            if note.get("text"))

        records.append({
            "date": observation_date,
            "year": year,
            "period": period,
            "series_name": series_name,
            "series_id": series_id,
            "frequency": frequency,
            "value": value,
            "footnotes": footnotes})

new_df = pd.DataFrame(records)

if new_df.empty:
    raise ValueError("The BLS API returned no usable observations.")

# Validate indicator coverage
returned_series = set(new_df["series_id"])
missing_series = set(series.values()) - returned_series

if missing_series:
    raise ValueError(f"Missing BLS indicators: {missing_series}")

# Load the existing historical dataset
if not DATA_FILE.exists():
    raise FileNotFoundError(f"Existing dataset not found: {DATA_FILE}")

existing_df = pd.read_csv(DATA_FILE, parse_dates=["date"])

required_columns = [
    "date", "year", "period", "series_name",
    "series_id", "frequency", "value", "footnotes"]

if not set(required_columns).issubset(existing_df.columns):
    raise ValueError("The existing CSV does not contain all required columns.")

print(f"Existing observations: {len(existing_df):,}")
print(f"New observations retrieved: {len(new_df):,}")

# Combine data and keep the newest values for revised observations
combined_df = pd.concat([existing_df, new_df], ignore_index=True)

combined_df = combined_df.drop_duplicates(
    subset=["date", "series_id"],
    keep="last")

combined_df = combined_df.sort_values(
    ["series_id", "date"]
).reset_index(drop=True)

# Validate the updated dataset
if combined_df["date"].isna().any() or combined_df["value"].isna().any():
    raise ValueError("The updated dataset contains missing dates or values.")

if combined_df.duplicated(subset=["date", "series_id"]).any():
    raise ValueError("Duplicate observations remain in the updated dataset.")

if set(combined_df["series_id"]) != set(series.values()):
    raise ValueError("The updated dataset does not contain all seven indicators.")

# Save the updated dataset
combined_df.to_csv(DATA_FILE, index=False)

print("\nDATASET UPDATE COMPLETE")
print(f"Total observations: {len(combined_df):,}")
print(f"Indicators: {combined_df['series_id'].nunique()}")
print(f"Skipped unavailable observations: {skipped_observations}")
print(f"Date coverage: {combined_df['date'].min().date()} to {combined_df['date'].max().date()}")
print(f"Updated file: {DATA_FILE}")
