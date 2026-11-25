"""Feature engineering for daily electricity forecasting.

Berisi:
- build_features: konstruksi fitur lengkap yang aman dari kebocoran data
  (leakage-safe), meliputi fitur kalender, lag, dan rolling mean.
- add_lag_rolling_features: fungsi khusus fitur lag dan rolling mean
  (dicadangkan untuk eksperimen Week 3).
"""
import pandas as pd


def _add_lag_rolling(out, target_col):
    """Tambahkan fitur lag dan rolling mean ke DataFrame yang sudah terurut.

    Memodifikasi `out` secara langsung dan mengembalikannya. Semua fitur
    hanya memakai nilai target sebelum hari ini (shift(1)), sehingga aman
    dari kebocoran data.
    """
    out["lag_1"] = out[target_col].shift(1)
    out["lag_7"] = out[target_col].shift(7)
    past = out[target_col].shift(1)
    out["rolling_mean_7"] = past.rolling(7, min_periods=7).mean()
    out["rolling_mean_14"] = past.rolling(14, min_periods=14).mean()
    return out


def build_features(calendar_df, target_col="daily_energy_kwh"):
    out = calendar_df.sort_values("date").copy()
    out["date"] = pd.to_datetime(out["date"])
    out["day_of_week"] = out["date"].dt.dayofweek
    out["month"] = out["date"].dt.month
    return _add_lag_rolling(out, target_col)


def add_lag_rolling_features(df, target_col="daily_energy_kwh"):
    out = df.sort_values("date").copy()
    return _add_lag_rolling(out, target_col)
