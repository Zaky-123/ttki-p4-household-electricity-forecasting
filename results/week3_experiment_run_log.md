# Baseline & Experiment Run Log — Minggu 3

## Konfigurasi
- Hari target valid: 1417.
- Split: train 991, validation 213, test 213 hari.
- Tanggal evaluasi bersama: validation 185, test 185.
- Random Forest: 300 trees, max_features=1.0, min_samples_leaf=2, random_state=42.
- Parameter tidak dituning menggunakan test.

## Hasil test
| Model | MAE (kWh) | RMSE (kWh) |
|---|---:|---:|
| C_calendar_lags_rolling | 3.9757 | 5.2769 |
| B_calendar_lags | 4.1376 | 5.5825 |
| A_calendar | 4.3540 | 5.7753 |
| Naive_t_minus_1 | 4.4176 | 6.4125 |
| Seasonal_Naive_t_minus_7 | 5.3171 | 7.0779 |

## Interpretasi awal
- Penambahan lag (B dibanding A) mengubah MAE test sebesar 4.97% lebih rendah.
- Penambahan rolling mean (C dibanding B) mengubah MAE test sebesar 3.91% lebih rendah.
- Skenario C dibanding A menghasilkan MAE 8.69% lebih rendah.
- Skenario C juga memiliki MAE validation terendah (4.8879 kWh), sehingga dipilih berdasarkan validation, bukan karena melihat hasil test.
- Kesimpulan hanya berlaku untuk dataset/periode yang diuji; bukan jaminan pada rumah tangga lain.

## Reproduksi
Dari root repository: `python -m src.run_experiments` atau jalankan `notebooks/04_experiments.ipynb`.
