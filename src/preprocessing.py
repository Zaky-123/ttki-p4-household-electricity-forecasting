"""Preprocessing utilities for the household electricity dataset."""
from pathlib import Path
import pandas as pd
import numpy as np

def load_minute_data(path):
    df = pd.read_csv(path, sep=";", na_values=["?"], low_memory=False)
    df["Timestamp"] = pd.to_datetime(
        df["Date"].astype(str) + " " + df["Time"].astype(str),
        format="%d/%m/%Y %H:%M:%S", errors="coerce"
    )
    df["Global_active_power"] = pd.to_numeric(df["Global_active_power"], errors="coerce")
    return df

def make_daily_calendar(df, min_coverage=0.95):
    """Create a continuous daily calendar; invalid target days remain NaN."""
    x = df.dropna(subset=["Timestamp"]).copy()
    x["date"] = x["Timestamp"].dt.floor("D")
    daily = x.groupby("date").agg(
        valid_minutes=("Global_active_power", "count"),
        power_sum=("Global_active_power", "sum"),
        mean_power_kw=("Global_active_power", "mean")
    )
    daily["coverage_ratio"] = daily["valid_minutes"] / 1440.0
    daily["daily_energy_kwh"] = (
        daily["power_sum"] / 60.0
        * (1440.0 / daily["valid_minutes"].replace(0, np.nan))
    )
    daily["accepted_95pct"] = daily["coverage_ratio"] >= min_coverage
    daily.loc[~daily["accepted_95pct"], "daily_energy_kwh"] = np.nan
    full_index = pd.date_range(daily.index.min(), daily.index.max(), freq="D", name="date")
    daily = daily.reindex(full_index)
    daily["day_of_week"] = daily.index.dayofweek
    daily["month"] = daily.index.month
    return daily.reset_index()
