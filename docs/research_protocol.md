# Research Protocol — Minggu 2

## Tujuan
Menguji apakah penambahan fitur historis (lag dan rolling mean) meningkatkan prediksi energi listrik harian dibandingkan baseline sederhana.

## Target dan unit observasi
- Unit: satu rumah tangga per hari.
- Target: `daily_energy_kwh` (kWh), dihitung dari `Global_active_power` (kW) pada interval satu menit.
- Hari dengan coverage minimal 95% dipakai; hari di bawah ambang tetap berada di kalender dengan target NaN.

## Baseline
- Naïve: ŷ(t) = y(t−1).
- Seasonal naïve: ŷ(t) = y(t−7).
- Evaluasi one-step-ahead walk-forward. Nilai aktual yang telah terjadi boleh digunakan untuk prediksi hari berikutnya.
- Perbandingan kedua baseline memakai tanggal evaluasi bersama.

## Split
Kronologis berdasarkan jumlah hari target valid: 70% train, 15% validation, 15% test. Rincian tanggal:
- Train: 2006-12-17 – 2009-09-10
- Validation: 2009-09-11 – 2010-04-16
- Test: 2010-04-17 – 2010-11-25

## Metrik
MAE sebagai metrik utama dan RMSE sebagai metrik tambahan, keduanya dalam kWh.

## Leakage prevention
Lag/rolling hanya boleh memakai observasi sebelum tanggal prediksi. Kalender tanggal tidak boleh dihapus sebelum membentuk lag. Test hanya untuk evaluasi akhir setelah protokol dibekukan.
