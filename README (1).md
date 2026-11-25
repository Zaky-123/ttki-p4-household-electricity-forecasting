# TTKI P4 — Household Electricity Consumption Forecasting

**Judul:** Evaluating Lag-Based Feature Engineering for Short-Term Household Electricity Consumption Forecasting

Proyek ini menguji kontribusi fitur lag dan rolling mean untuk memprediksi energi listrik rumah tangga pada hari berikutnya.

## Status Minggu 2
- Audit dataset CSV dan dokumentasi kualitas data.
- Environment Python dan dependensi dicatat.
- Baseline naïve (t-1) dan seasonal naïve (t-7) berhasil direproduksi.
- Evaluasi menggunakan pemisahan waktu 70% train, 15% validation, 15% test.
- Baseline dibandingkan pada tanggal evaluasi yang sama.

## Dataset
Individual Household Electric Power Consumption — [Kaggle](https://www.kaggle.com/datasets/uciml/electric-power-consumption-data-set). Letakkan file asli `household_power_consumption.txt` di `data/raw/`. Jangan commit data mentah ke GitHub; ikuti petunjuk di `data/README.md`.

Dataset harian hasil preprocessing berada di `data/processed/daily_energy_calendar.csv`. Baris tanggal tetap dipertahankan; target untuk hari dengan coverage daya kurang dari 95% dibuat kosong (NaN).

## Menjalankan proyek (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip freeze > environment-freeze.txt
python -m src.run_baseline
```
Jika PowerShell memblokir aktivasi, jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` pada terminal tersebut, lalu aktifkan kembali environment.

## Struktur utama
- `notebooks/`: audit, preprocessing, dan baseline.
- `src/`: fungsi preprocessing, split waktu, evaluasi, dan feature engineering.
- `results/`: metrik dan prediksi hasil run baseline.
- `figures/`: visualisasi data dan baseline.
- `docs/`: protokol dan progres mingguan.

## Reproduksibilitas
- Split kronologis: 991 hari train, 213 hari validation, 213 hari test berdasarkan hari target valid.
- Seed belum diperlukan untuk baseline deterministik (tidak ada proses random).
- Baseline test dievaluasi secara one-step-ahead walk-forward menggunakan observasi aktual yang tersedia sebelum tanggal target.
- Tanggal test yang digunakan sama untuk kedua baseline agar perbandingan adil.
