# Baseline Run Log — Minggu 2

## Konfigurasi
- Target: `daily_energy_kwh` (kWh).
- Unit observasi: satu hari kalender.
- Dataset harian kalender: 1442 tanggal.
- Hari target valid (coverage >=95%): 1417.
- Split kronologis berdasarkan urutan hari target valid: 70% train / 15% validation / 15% test.
- Train: 2006-12-17 s.d. 2009-09-10 (991 hari).
- Validation: 2009-09-11 s.d. 2010-04-16 (213 hari).
- Test: 2010-04-17 s.d. 2010-11-25 (213 hari).
- Baseline naïve: prediksi hari t = target aktual pada t-1 hari kalender.
- Seasonal naïve: prediksi hari t = target aktual pada t-7 hari kalender.
- Evaluasi one-step-ahead walk-forward: nilai aktual sebelumnya boleh digunakan setelah hari tersebut terjadi.
- Untuk perbandingan yang adil, kedua baseline dinilai pada tanggal yang sama ketika target, t-1, dan t-7 semuanya valid.
- Tidak ada parameter tuning atau random seed karena baseline deterministik.

## Hasil aktual
| Split | Model | Jumlah tanggal evaluasi | MAE (kWh) | RMSE (kWh) |
|---|---|---:|---:|---:|
| validation | Naive (t-1) | 206 | 6.6803 | 8.5291 |
| validation | Seasonal Naive (t-7) | 206 | 6.2568 | 8.3937 |
| test | Naive (t-1) | 201 | 4.4416 | 6.3358 |
| test | Seasonal Naive (t-7) | 201 | 5.4057 | 7.1036 |

## Interpretasi awal
Pada test set yang sama, baseline naïve menghasilkan MAE dan RMSE lebih rendah daripada seasonal naïve. Hasil ini hanya menjadi titik acuan awal; belum membuktikan bahwa model Random Forest atau fitur lag/rolling akan lebih baik. Perbedaan performa antara validation dan test juga perlu dibahas setelah eksperimen lanjutan.

## Catatan audit
Hari dengan coverage `Global_active_power` di bawah 95% tidak dipakai sebagai target maupun sumber lag. Kalender tanggal tidak dihapus, sehingga `t-1` dan `t-7` benar-benar menunjuk hari kalender sebelumnya. Hari yang tidak memiliki target valid pada t-1 atau t-7 tidak dievaluasi. Jumlah tanggal evaluasi baseline lebih sedikit daripada jumlah hari test karena aturan ini.

## Artefak
- `results/metrics.csv`
- `results/predictions.csv`
- `results/validation_predictions.csv`
- `figures/daily_consumption.png`
- `figures/baseline_actual_vs_predicted.png`
