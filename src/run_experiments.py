"""Reproduce Week 3 Random Forest feature-ablation experiments."""
from pathlib import Path
import pandas as pd, numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from src.feature_engineering import build_features
ROOT=Path(__file__).resolve().parents[1]
cal=pd.read_csv(ROOT/"data/processed/daily_energy_calendar.csv",parse_dates=["date"])
f=build_features(cal)
vd=cal.loc[cal.daily_energy_kwh.notna(),"date"].reset_index(drop=True)
n=len(vd); i1=int(n*.70); i2=int(n*.85)
tr=set(vd.iloc[:i1]); va=set(vd.iloc[i1:i2]); te=set(vd.iloc[i2:])
sc={"A_calendar":["day_of_week","month"],"B_calendar_lags":["day_of_week","month","lag_1","lag_7"],"C_calendar_lags_rolling":["day_of_week","month","lag_1","lag_7","rolling_mean_7","rolling_mean_14"]}
common=f.dropna(subset=["daily_energy_kwh"]+sc["C_calendar_lags_rolling"])
vdays=sorted(set(common.loc[common.date.isin(va),"date"])); tdays=sorted(set(common.loc[common.date.isin(te),"date"]))
params=dict(n_estimators=300,max_features=1.0,min_samples_leaf=2,random_state=42,n_jobs=-1)
rows=[]; pred=[]
for name,cols in sc.items():
 train=f.loc[f.date.isin(tr)].dropna(subset=["daily_energy_kwh"]+cols)
 model=RandomForestRegressor(**params).fit(train[cols],train.daily_energy_kwh)
 for split,dates in [("validation",vdays),("test",tdays)]:
  part=f.loc[f.date.isin(dates)].dropna(subset=["daily_energy_kwh"]+cols)
  y=part.daily_energy_kwh.to_numpy(); p=model.predict(part[cols])
  rows.append(dict(split=split,model=name,n_evaluated=len(y),MAE_kWh=mean_absolute_error(y,p),RMSE_kWh=mean_squared_error(y,p)**.5))
  pred.append(pd.DataFrame({"split":split,"scenario":name,"date":part.date.dt.strftime("%Y-%m-%d"),"actual_kwh":y,"predicted_kwh":p}))
# Baselines on exactly the common evaluation dates.
idx=cal.set_index("date"); b=[]
for split,dates in [("validation",vdays),("test",tdays)]:
 for d in dates:
  b.append({"split":split,"date":d.strftime("%Y-%m-%d"),"actual_kwh":idx.loc[d,"daily_energy_kwh"],"Naive_t_minus_1":idx.loc[d-pd.Timedelta(days=1),"daily_energy_kwh"],"Seasonal_Naive_t_minus_7":idx.loc[d-pd.Timedelta(days=7),"daily_energy_kwh"]})
base=pd.DataFrame(b)
for split,g in base.groupby("split"):
 for name,col in [("Naive_t_minus_1","Naive_t_minus_1"),("Seasonal_Naive_t_minus_7","Seasonal_Naive_t_minus_7")]:
  rows.append(dict(split=split,model=name,n_evaluated=len(g),MAE_kWh=mean_absolute_error(g.actual_kwh,g[col]),RMSE_kWh=mean_squared_error(g.actual_kwh,g[col])**.5))
(ROOT/"results").mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(ROOT/"results/metrics_with_baselines_week3.csv",index=False)
pd.concat(pred).to_csv(ROOT/"results/predictions_week3.csv",index=False)
base.to_csv(ROOT/"results/baseline_predictions_common_dates.csv",index=False)
print(pd.DataFrame(rows).sort_values(["split","MAE_kWh"]).to_string(index=False))
