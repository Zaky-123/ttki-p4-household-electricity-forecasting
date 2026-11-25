"""Feature engineering functions reserved for Week 3 experiments."""
import pandas as pd

def add_lag_rolling_features(df, target_col="daily_energy_kwh"):
    out = df.sort_values("date").copy()
    out["lag_1"] = out[target_col].shift(1)
    out["lag_7"] = out[target_col].shift(7)
    past = out[target_col].shift(1)
    out["rolling_mean_7"] = past.rolling(7, min_periods=7).mean()
    out["rolling_mean_14"] = past.rolling(14, min_periods=14).mean()
    return out
