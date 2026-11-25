# Metodologi Eksperimen Minggu 3

## Tujuan
Menguji apakah penambahan fitur historis (lag dan rolling mean) meningkatkan prediksi energi listrik harian dibandingkan fitur kalender dan baseline sederhana.

## Skenario terkontrol
- **A — Calendar only:** `day_of_week`, `month`.
- **B — Calendar + lag:** fitur A ditambah `lag_1`, `lag_7`.
- **C — Calendar + lag + rolling:** fitur B ditambah `rolling_mean_7`, `rolling_mean_14`.

Semua skenario memakai `RandomForestRegressor(n_estimators=300, max_features=1.0, min_samples_leaf=2, random_state=42, n_jobs=-1)`.

## Split kronologis
Berdasarkan tanggal dengan target valid: 70% train, 15% validation, 15% test.
- Train: 2006-12-17 – 2009-09-10 (991 hari target valid).
- Validation: 2009-09-11 – 2010-04-16 (213 hari target valid).
- Test: 2010-04-17 – 2010-11-25 (213 hari target valid).

Ketiga skenario dan baseline dinilai pada tanggal bersama: 185 validation dan 185 test.

## Kontrol leakage
1. Lag memakai `shift(1)` dan `shift(7)`.
2. Rolling memakai `target.shift(1).rolling(window, min_periods=window)`, sehingga target tanggal prediksi tidak masuk fitur.
3. Kalender penuh dipertahankan; target tanggal tidak valid menjadi NaN.
4. Model dilatih hanya pada train; validation untuk pemilihan skenario; test untuk evaluasi akhir.
5. Evaluasi bersifat one-step-ahead: nilai aktual yang sudah terjadi dapat dipakai untuk memprediksi tanggal berikutnya, tidak ada nilai masa depan yang digunakan.

## Metrik
MAE metrik utama dan RMSE metrik tambahan, dalam kWh/hari.

## Keterbatasan
Dataset hanya mewakili satu rumah tangga. Ambang coverage 95% dan normalisasi target pada hari dengan data hilang memiliki asumsi representativitas. Syarat riwayat penuh 14 hari juga mengurangi jumlah tanggal evaluasi.
