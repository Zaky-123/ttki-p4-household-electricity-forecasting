# TTKI P4 — Household Electricity Consumption Forecasting

**Anggota Kelompok :** 
1. Zaky Madilau Barus (3124600103)
2. Fadhil Muhammad Daffa (3124600118)

**Judul:** Evaluating Lag-Based Feature Engineering for Short-Term Household Electricity Consumption Forecasting

Proyek ini menguji kontribusi fitur lag dan rolling mean untuk memprediksi energi listrik rumah tangga pada hari berikutnya.

## Status proyek

**Minggu 2**
- Audit dataset CSV dan dokumentasi kualitas data.
- Environment Python dan dependensi dicatat.
- Baseline naïve (t-1) dan seasonal naïve (t-7) berhasil direproduksi.
- Evaluasi menggunakan pemisahan waktu 70% train, 15% validation, 15% test.
- Baseline dibandingkan pada tanggal evaluasi yang sama.

**Minggu 3**
- Eksperimen Random Forest skenario A, B, C.
- Kontrol leakage pada lag dan rolling.
- Split kronologis dan validasi.
- CSV metrik/prediksi, gambar hasil, dan notebook reproducible.

## Dataset
Individual Household Electric Power Consumption — [Kaggle](https://www.kaggle.com/datasets/uciml/electric-power-consumption-data-set). Letakkan file asli `household_power_consumption.txt` di `data/raw/`. Jangan commit data mentah ke GitHub; ikuti petunjuk di `data/README.md`.

Dataset harian hasil preprocessing berada di `data/processed/daily_energy_calendar.csv`. Baris tanggal tetap dipertahankan; target untuk hari dengan coverage daya kurang dari 95% dibuat kosong (NaN).

## Struktur utama
- `notebooks/`: audit, preprocessing, baseline, dan eksperimen (`04_experiments.ipynb`).
- `src/`: fungsi preprocessing, split waktu, evaluasi, dan feature engineering.
- `results/`: metrik dan prediksi hasil run baseline dan eksperimen.
- `figures/`: visualisasi data, baseline, dan hasil eksperimen.
- `docs/`: protokol dan progres mingguan.

## Menjalankan proyek
Semua perintah dijalankan dari root repo.

**1. Siapkan environment (Windows PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip freeze > environment-freeze.txt
```
Jika PowerShell memblokir aktivasi, jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` pada terminal tersebut, lalu aktifkan kembali environment.

**2. Jalankan baseline (Minggu 2)**
```powershell
python -m src.run_baseline
```

**3. Jalankan eksperimen Random Forest (Minggu 3)**
```powershell
python -m src.run_experiments
```
Notebook eksperimen: `notebooks/04_experiments.ipynb`.

## Reproduksibilitas dan metodologi
- Split kronologis: 991 hari train, 213 hari validation, 213 hari test berdasarkan hari target valid.
- Fitur lag dan rolling hanya memakai data sebelum tanggal target untuk mencegah leakage.
- Seed belum diperlukan untuk baseline deterministik (tidak ada proses random).
- Baseline test dievaluasi secara one-step-ahead walk-forward menggunakan observasi aktual yang tersedia sebelum tanggal target.
- Tanggal test yang digunakan sama untuk kedua baseline agar perbandingan adil.

## Hasil utama (Minggu 3)
Test MAE: A = 4.3540, B = 4.1376, C = 3.9757 kWh. Skenario C memperoleh MAE validation terendah. Rincian lengkap ada di `results/week3_experiment_run_log.md`.
