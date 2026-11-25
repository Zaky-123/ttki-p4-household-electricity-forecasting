from pathlib import Path
import pandas as pd
from src.validation import chronological_split
from src.evaluation import make_baseline_predictions, evaluate_predictions

ROOT = Path(__file__).resolve().parents[1]
calendar_path = ROOT / "data" / "processed" / "daily_energy_calendar.csv"
calendar = pd.read_csv(calendar_path, parse_dates=["date"])
valid = calendar.loc[calendar["daily_energy_kwh"].notna()].copy()
train, validation, test = chronological_split(valid, 0.70, 0.15)

val_pred = make_baseline_predictions(calendar, validation["date"])
test_pred = make_baseline_predictions(calendar, test["date"])
metrics = evaluate_predictions(val_pred, "validation") + evaluate_predictions(test_pred, "test")

(ROOT / "results").mkdir(exist_ok=True)
pd.DataFrame(metrics).to_csv(ROOT / "results" / "metrics.csv", index=False)
val_pred.to_csv(ROOT / "results" / "validation_predictions.csv", index=False)
test_pred.to_csv(ROOT / "results" / "predictions.csv", index=False)
print(pd.DataFrame(metrics).to_string(index=False))
