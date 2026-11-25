"""Simple one-step-ahead naive forecasting baselines."""
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

def make_baseline_predictions(calendar_df, target_dates):
    data = calendar_df.copy()
    data["date"] = pd.to_datetime(data["date"])
    data = data.sort_values("date").set_index("date")
    rows = []
    for dt in pd.to_datetime(target_dates):
        prev1, prev7 = dt - pd.Timedelta(days=1), dt - pd.Timedelta(days=7)
        if dt not in data.index:
            continue
        actual = data.loc[dt, "daily_energy_kwh"]
        y1 = data.loc[prev1, "daily_energy_kwh"] if prev1 in data.index else np.nan
        y7 = data.loc[prev7, "daily_energy_kwh"] if prev7 in data.index else np.nan
        # Shared evaluation dates keep the baseline comparison fair.
        if pd.notna(actual) and pd.notna(y1) and pd.notna(y7):
            rows.append({"date": dt, "actual_kwh": actual,
                         "naive_pred_kwh": y1, "seasonal_naive_pred_kwh": y7})
    return pd.DataFrame(rows)

def evaluate_predictions(predictions, split_name):
    y = predictions["actual_kwh"].to_numpy()
    rows = []
    for name, col in [("Naive (t-1)", "naive_pred_kwh"),
                      ("Seasonal Naive (t-7)", "seasonal_naive_pred_kwh")]:
        p = predictions[col].to_numpy()
        rows.append({"split": split_name, "model": name, "n_evaluated": len(y),
                     "MAE_kWh": mean_absolute_error(y, p),
                     "RMSE_kWh": mean_squared_error(y, p) ** 0.5})
    return rows
