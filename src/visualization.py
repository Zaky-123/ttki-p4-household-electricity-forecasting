"""Create paper figures from saved data and predictions, without fitting models.

Run from the repository root: python -B -m src.visualization
Only fig01--fig07 and their documentation are written. Legacy figures and
experiment outputs are never overwritten. Missing calendar dates stay NaN.
"""
from pathlib import Path
import hashlib
import json
import os
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "ttki_mpl"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
import numpy as np
import pandas as pd

from src.feature_engineering import build_features
from src.validation import chronological_split

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
DOCS = ROOT / "docs"
COLORS = ["#E69F00", "#777777", "#0072B2", "#009E73", "#CC79A7"]
MODELS = ["Naive_t_minus_1", "Seasonal_Naive_t_minus_7", "A_calendar",
          "B_calendar_lags", "C_calendar_lags_rolling"]
LABELS = ["Naïve", "Seasonal naïve", "RF A", "RF B", "RF C"]
NAMES = ["fig01_research_workflow.png", "fig02_daily_energy_series.png",
         "fig03_actual_vs_predicted_test.png", "fig04_error_metrics_comparison.png",
         "fig05_residual_diagnostics_test.png", "fig06_daily_coverage.png",
         "fig07_temporal_distribution.png"]
SOURCES = ["data/processed/daily_energy_calendar.csv", "results/predictions_week3.csv",
           "results/baseline_predictions_common_dates.csv",
           "results/metrics_with_baselines_week3.csv", "src/preprocessing.py",
           "src/feature_engineering.py", "src/run_experiments.py", "src/validation.py",
           "notebooks/01_data_audit.ipynb", "notebooks/02_preprocessing.ipynb"]


def hashes():
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCES}


def load_and_verify():
    """Check stored predictions, date alignment, and metrics before plotting."""
    cal = pd.read_csv(ROOT / SOURCES[0], parse_dates=["date"]).sort_values("date")
    rf = pd.read_csv(ROOT / SOURCES[1], parse_dates=["date"])
    base = pd.read_csv(ROOT / SOURCES[2], parse_dates=["date"])
    metrics = pd.read_csv(ROOT / SOURCES[3])
    full = pd.date_range(cal.date.min(), cal.date.max(), freq="D")
    if cal.date.duplicated().any() or not pd.DatetimeIndex(cal.date).equals(full):
        raise ValueError("Daily calendar is duplicated, unsorted, or incomplete")
    if not np.array_equal(cal.daily_energy_kwh.notna(), cal.valid_minutes / 1440 >= .95):
        raise ValueError("Target availability does not match the coverage threshold")
    if rf.duplicated(["split", "scenario", "date"]).any():
        raise ValueError("Duplicate Random Forest predictions")
    if base.duplicated(["split", "date"]).any():
        raise ValueError("Duplicate baseline predictions")
    train, validation, test = chronological_split(cal[cal.daily_energy_kwh.notna()])
    splits = {"train": train, "validation": validation, "test": test}
    features = build_features(cal)
    complete = features.dropna(subset=["daily_energy_kwh", "lag_1", "lag_7",
                                             "rolling_mean_7", "rolling_mean_14"])
    source_target = cal.set_index("date").daily_energy_kwh
    comparisons, wide = [], {}
    for split in ["validation", "test"]:
        b = base[base.split == split].sort_values("date").set_index("date")
        expected = pd.DatetimeIndex(complete.loc[complete.date.isin(splits[split].date), "date"])
        if not b.index.equals(expected):
            raise ValueError(f"Common {split} dates do not match complete historical features")
        w = b[["actual_kwh"] + MODELS[:2]].copy()
        if not np.allclose(w.actual_kwh, source_target.loc[w.index], atol=1e-7, rtol=0):
            raise ValueError("Stored actual targets do not match the daily CSV")
        for model, lag in zip(MODELS[:2], [1, 7]):
            wanted = source_target.reindex(w.index - pd.Timedelta(days=lag)).to_numpy()
            if not np.allclose(w[model], wanted, atol=1e-7, rtol=0):
                raise ValueError(f"Incorrect calendar lag for {model}")
        for model in MODELS[2:]:
            p = rf[(rf.split == split) & (rf.scenario == model)].sort_values("date").set_index("date")
            if not p.index.equals(w.index) or not np.allclose(p.actual_kwh, w.actual_kwh, atol=1e-7, rtol=0):
                raise ValueError(f"Dates/actual values differ for {model}")
            w[model] = p.predicted_kwh
        if not np.isfinite(w.to_numpy()).all():
            raise ValueError("Nonfinite predictions on the common evaluation dates")
        for model in MODELS:
            row = metrics[(metrics.split == split) & (metrics.model == model)]
            if len(row) != 1:
                raise ValueError("Metric row missing or duplicated")
            row = row.iloc[0]
            residual = w.actual_kwh - w[model]
            mae, rmse = float(residual.abs().mean()), float(np.sqrt((residual ** 2).mean()))
            if int(row.n_evaluated) != len(w) or max(abs(mae-row.MAE_kWh), abs(rmse-row.RMSE_kWh)) > 1e-6:
                raise ValueError(f"Metrics do not reconcile: {split} {model}")
            comparisons.append({"split": split, "model": model, "n": len(w),
                                "MAE_from_saved_predictions": mae, "RMSE_from_saved_predictions": rmse})
        wide[split] = w
    chosen = metrics[(metrics.split == "validation") & metrics.model.isin(MODELS[2:])].sort_values("MAE_kWh").iloc[0].model
    return cal, splits, wide, metrics, chosen, comparisons


def save(fig, name):
    if name not in NAMES:
        raise ValueError("Only the new figure filenames may be written")
    fig.savefig(FIGURES / name, dpi=320, facecolor="white")
    plt.close(fig)


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#D9DFE4", linewidth=.45)
    ax.set_axisbelow(True)


def date_axis(ax, interval=1):
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=interval))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))


def workflow():
    fig, ax = plt.subplots(figsize=(7.1, 5.0))
    ax.set(xlim=(0, 1), ylim=(0, 1)); ax.axis("off")
    def box(x, y, text, w=.215, h=.092, raw=False, color="#EDF3F7"):
        ax.add_patch(FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle="round,pad=0.009,rounding_size=0.009",
                                   facecolor=color, edgecolor="#516573", linewidth=.9,
                                   linestyle="--" if raw else "-"))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.6)
    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10,
                                    linewidth=.9, color="#516573"))
    xs = [.125, .375, .625, .875]
    first = ["Dataset Kaggle\n(sumber UCI)", "Audit data\nmentah*", "Pemrosesan\ntimestamp*", "Penilaian\nmissing value*"]
    second = ["Rekayasa fitur\nkalender / lag / rolling", "Dataset harian\n1.442 tanggal", "Konversi kW → kWh*\nnormalisasi coverage", "Agregasi menit\nmenjadi hari*"]
    for x, text in zip(xs, first): box(x, .92, text, raw=True)
    for x, text in zip(xs, second): box(x, .75, text, raw=x>.5)
    for a,b in zip(xs[:-1], xs[1:]): arrow((a+.113,.92),(b-.113,.92))
    arrow((.875,.865),(.875,.805))
    for a,b in zip(xs[:0:-1],xs[-2::-1]): arrow((a-.113,.75),(b+.113,.75))
    box(.24,.535,"Split kronologis target valid\nTrain 991 | Validation 213 | Test 213",w=.43,h=.105)
    box(.76,.535,"RF A / B / C: fit sekali pada train\n991 / 972 / 921 baris\nNaïve t−1 / seasonal t−7: tanpa fit",w=.43,h=.105)
    arrow((.125,.695),(.125,.598)); arrow((.465,.535),(.535,.535))
    box(.76,.335,"Validation: 185 tanggal bersama\nLima model; RF C dipilih\nmenurut MAE validation",w=.43,h=.105)
    box(.24,.335,"Test: 185 tanggal bersama\nLima model pada tanggal identik\nParameter RF tetap",w=.43,h=.105)
    arrow((.76,.474),(.76,.398)); arrow((.535,.335),(.465,.335))
    box(.50,.16,"Evaluasi MAE dan RMSE (kWh)\nPrediksi satu hari ke depan dengan riwayat aktual sebelum target",w=.88,h=.09)
    arrow((.24,.272),(.35,.212)); arrow((.76,.272),(.65,.212))
    ax.text(.5,.035,"*Tahap menit ditelusuri dari kode; raw tidak tersedia untuk audit ulang.\nTidak ada expanding-window retraining.",
            ha="center",va="center",fontsize=8.6,color="#45545E")
    fig.subplots_adjust(left=.02,right=.98,bottom=.01,top=.99)
    save(fig,NAMES[0])


def daily_series(cal, splits):
    fig,ax=plt.subplots(figsize=(7.1,2.65))
    for key,c in zip(splits,["#0072B2","#009E73","#E69F00"]):
        d=splits[key].date
        ax.axvspan(d.min(),d.max()+pd.Timedelta(days=1),color=c,alpha=.055,lw=0)
        ax.text(d.iloc[len(d)//2],.96,key.capitalize(),transform=ax.get_xaxis_transform(),
                ha="center",va="top",fontsize=9,color="#44545E")
    ax.plot(cal.date,cal.daily_energy_kwh,color="#0072B2",lw=.65,label="Target valid (1.417 hari)")
    bad=cal.daily_energy_kwh.isna()
    ax.plot(cal.loc[bad,"date"],np.full(bad.sum(),.015),"|",color="#D55E00",markersize=5,
            transform=ax.get_xaxis_transform(),label="Target NaN (25 hari)")
    ax.set(xlabel="Tanggal",ylabel="Energi harian (kWh)",ylim=(0,90))
    date_axis(ax,6);clean(ax)
    ax.legend(loc="upper center",bbox_to_anchor=(.5,1.22),ncol=2,frameon=False,fontsize=9)
    fig.subplots_adjust(left=.085,right=.985,bottom=.22,top=.83)
    save(fig,NAMES[1])


def actual_predictions(wide, splits):
    w=wide["test"]
    days=pd.date_range(splits["test"].date.min(),splits["test"].date.max(),freq="D")
    shown=w.reindex(days)  # gaps in target/history must break both curves
    fig,axes=plt.subplots(3,2,figsize=(7.1,4.8),sharex=True,sharey=True)
    for i,(model,label) in enumerate(zip(MODELS,LABELS)):
        ax=axes.flat[i]
        ax.plot(days,shown.actual_kwh,color="#414141",lw=.85,label="Aktual")
        ax.plot(days,shown[model],color="#0072B2",lw=.8,ls="--",label="Prediksi")
        ax.set_title(f"({chr(97+i)}) {label}",loc="left",fontsize=10)
        ax.set_ylim(0,52);date_axis(ax,2);clean(ax)
        ax.tick_params(labelsize=8.8)
    axes.flat[-1].axis("off")
    axes.flat[-1].text(.03,.80,"Test 17 April–25 November 2010\n185 tanggal untuk setiap model\n\nCelah garis: tanggal tidak dievaluasi\nkarena target / riwayat tidak lengkap.",
                      va="top",fontsize=9.3,transform=axes.flat[-1].transAxes)
    handles,labels=axes.flat[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="upper center",ncol=2,frameon=False,bbox_to_anchor=(.5,1.0),fontsize=9.5)
    fig.supylabel("Energi harian (kWh)",x=.01,fontsize=10.5)
    fig.supxlabel("Tanggal",y=.005,fontsize=10.5)
    fig.subplots_adjust(left=.09,right=.985,top=.89,bottom=.12,hspace=.55,wspace=.15)
    save(fig,NAMES[2])


def metric_comparison(metrics):
    fig,axes=plt.subplots(2,2,figsize=(7.1,3.75))
    for ax,(split,metric,title) in zip(axes.flat,[
        ("validation","MAE_kWh","(a) MAE validation"),("validation","RMSE_kWh","(b) RMSE validation"),
        ("test","MAE_kWh","(c) MAE test"),("test","RMSE_kWh","(d) RMSE test")]):
        part=metrics[metrics.split==split].set_index("model").loc[MODELS]
        bars=ax.barh(np.arange(5),part[metric],color=COLORS,height=.63)
        ax.set_yticks(np.arange(5),LABELS,fontsize=9);ax.invert_yaxis()
        ax.set_xlim(0,11.8);ax.set_xticks([0,3,6,9]);ax.set_xlabel("Galat (kWh)",fontsize=9)
        ax.set_title(title,loc="left",fontsize=10)
        for bar,val in zip(bars,part[metric]):
            ax.text(val+.12,bar.get_y()+bar.get_height()/2,f"{val:.6f}",va="center",fontsize=8.5)
        clean(ax);ax.grid(axis="x",color="#E0E5E9",linewidth=.4);ax.grid(axis="y",visible=False)
    fig.subplots_adjust(left=.185,right=.985,bottom=.13,top=.94,hspace=.62,wspace=.53)
    save(fig,NAMES[3])


def residual_diagnostics(wide,chosen):
    w=wide["test"];r=w.actual_kwh-w[chosen]
    fig=plt.figure(figsize=(7.1,4.3));gs=fig.add_gridspec(2,2,height_ratios=[1,1.05])
    time=fig.add_subplot(gs[0,:]);hist=fig.add_subplot(gs[1,0]);fit=fig.add_subplot(gs[1,1])
    pos=r>0;colors=np.where(pos,"#D55E00","#0072B2")
    time.scatter(w.index,r,c=colors,s=10,alpha=.8,linewidths=0)
    time.axhline(0,color="#333333",lw=.7);clean(time);date_axis(time,1)
    time.set(ylabel="Residual (kWh)",ylim=(-24,25));time.set_title("(a) Residual terhadap waktu",loc="left",fontsize=10)
    time.text(.01,.97,f"RF C | n={len(r)} | underprediction: {int(pos.sum())} | overprediction: {int((r<0).sum())}",
              transform=time.transAxes,va="top",fontsize=9)
    hist.hist(r,bins=16,color="#56B4E9",edgecolor="white",linewidth=.6)
    hist.axvline(0,color="#333333",lw=.7);hist.axvline(r.mean(),color="#D55E00",ls="--",lw=1)
    hist.set(xlabel="Residual (kWh)",ylabel="Jumlah hari");clean(hist)
    hist.set_title("(b) Distribusi residual",loc="left",fontsize=10)
    hist.text(.97,.96,f"Rata-rata {r.mean():.4f} kWh",transform=hist.transAxes,ha="right",va="top",fontsize=9,
              bbox={"facecolor":"white","edgecolor":"none","alpha":.9,"pad":1.5})
    fit.scatter(w[chosen],r,c=colors,s=11,alpha=.7,linewidths=0)
    fit.axhline(0,color="#333333",lw=.7);clean(fit)
    fit.set(xlabel="Prediksi (kWh)",ylabel="Residual (kWh)")
    fit.set_title("(c) Residual terhadap prediksi",loc="left",fontsize=10)
    fig.subplots_adjust(left=.10,right=.985,bottom=.13,top=.94,hspace=.70,wspace=.35)
    save(fig,NAMES[4])
    return {"model":chosen,"split":"test","definition":"actual_kwh - predicted_kwh","n":len(r),
            "underprediction_days":int((r>0).sum()),"overprediction_days":int((r<0).sum()),
            "mean_kwh":float(r.mean()),"largest_underprediction_date":r.idxmax().strftime("%Y-%m-%d"),
            "largest_underprediction_kwh":float(r.max()),"largest_overprediction_date":r.idxmin().strftime("%Y-%m-%d"),
            "largest_overprediction_kwh":float(r.min()),"normality_test_performed":False}


def optional_figures(cal,splits):
    fig,ax=plt.subplots(figsize=(7.1,2.5));good=cal.valid_minutes/1440>=.95
    ax.scatter(cal.loc[good,"date"],100*cal.loc[good,"valid_minutes"]/1440,s=4,color="#0072B2",label="Coverage ≥95%")
    ax.scatter(cal.loc[~good,"date"],100*cal.loc[~good,"valid_minutes"]/1440,s=12,color="#D55E00",label="Coverage <95%")
    ax.axhline(95,color="#333333",ls="--",lw=.8);date_axis(ax,6);clean(ax)
    ax.set(xlabel="Tanggal",ylabel="Coverage harian (%)",ylim=(-3,105))
    ax.legend(loc="upper center",bbox_to_anchor=(.5,1.23),ncol=2,frameon=False,fontsize=9)
    fig.subplots_adjust(left=.10,right=.985,bottom=.23,top=.81);save(fig,NAMES[5])
    fig,ax=plt.subplots(figsize=(6.5,2.8))
    box=ax.boxplot([d.daily_energy_kwh.to_numpy() for d in splits.values()],patch_artist=True,
                   widths=.5,medianprops={"color":"#222222"},flierprops={"markersize":2,"markeredgecolor":"#555555"})
    for patch,c in zip(box["boxes"],["#56B4E9","#009E73","#E69F00"]):patch.set_facecolor(c);patch.set_alpha(.55)
    ax.set_xticks([1,2,3],[f"{key.capitalize()}\nn={len(d)}" for key,d in splits.items()])
    ax.set_ylabel("Energi harian (kWh)");clean(ax)
    fig.subplots_adjust(left=.12,right=.985,bottom=.23,top=.96);save(fig,NAMES[6])


def main():
    original=hashes()
    cal,splits,wide,metrics,chosen,checks=load_and_verify()
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.labelsize":10,
                         "xtick.labelsize":9,"ytick.labelsize":9,"axes.linewidth":.65})
    FIGURES.mkdir(exist_ok=True);DOCS.mkdir(exist_ok=True)
    workflow();daily_series(cal,splits);actual_predictions(wide,splits);metric_comparison(metrics)
    residual=residual_diagnostics(wide,chosen);optional_figures(cal,splits)
    if hashes()!=original:raise RuntimeError("An input changed while figures were created")
    report={"source_sha256":original,"generator":"src/visualization.py","png_dpi":320,
            "generator_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "libraries":{"matplotlib":matplotlib.__version__,"pandas":pd.__version__,"numpy":np.__version__},
            "raw_available":(ROOT/"data/raw/household_power_consumption.txt").exists(),
            "calendar_dates":len(cal),"valid_target_days":int(cal.daily_energy_kwh.notna().sum()),
            "invalid_target_days":int(cal.daily_energy_kwh.isna().sum()),
            "split_counts":{k:len(v) for k,v in splits.items()},
            "split_periods":{k:[v.date.min().strftime("%Y-%m-%d"),v.date.max().strftime("%Y-%m-%d")] for k,v in splits.items()},
            "training_complete_counts":{model:len(build_features(cal).loc[lambda f:f.date.isin(splits["train"].date)].dropna(subset=["daily_energy_kwh"]+cols))
                                        for model,cols in zip(MODELS[2:],[["day_of_week","month"],
                                          ["day_of_week","month","lag_1","lag_7"],
                                          ["day_of_week","month","lag_1","lag_7","rolling_mean_7","rolling_mean_14"]])},
            "common_evaluation_counts":{k:len(v) for k,v in wide.items()},
            "validation_selected_rf":chosen,"metrics_verification":checks,"residual":residual,
            "gap_policy":"Reindex onto a full daily calendar; keep unavailable dates NaN, without interpolation.",
            "figures":[{"file":"figures/"+name,"sha256":hashlib.sha256((FIGURES/name).read_bytes()).hexdigest()} for name in NAMES],
            "feature_importance":"Not generated: computation method/provenance absent from existing code."}
    (DOCS/"figure_statistics.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(json.dumps({"generated":NAMES,"n_test":len(wide["test"]),"selected":chosen,"residual":residual},ensure_ascii=False))


if __name__ == "__main__":
    main()
