# Figure inventory dan audit visual

Tanggal audit: 2026-11-25. Dokumen: `paper/draft.docx` (6 halaman).

## Gambar baru dan penempatan

Semua PNG baru 320 DPI. Gambar 1–5 dimasukkan secara inline, lebar 16 cm, dengan caption langsung di bawahnya. Gambar 6–7 hanya pendukung.

| Figure No. | Filename | Description | Paper Section | Source Data | Verification Status |
|---|---|---|---|---|---|
| 1 | `figures/fig01_research_workflow.png` | Alur data, split, model fit sekali, pemilihan RF dan evaluasi | 2. METODE, hlm. 2 | data/processed/daily_energy_calendar.csv; results/predictions_week3.csv; results/baseline_predictions_common_dates.csv; results/metrics_with_baselines_week3.csv | Implementasi dan jumlah harian terverifikasi; tahap data mentah hanya ditelusuri dari kode. |
| 2 | `figures/fig02_daily_energy_series.png` | Deret energi harian dengan celah NaN dan penanda split | 3. HASIL DAN ANALISIS, hlm. 4 | data/processed/daily_energy_calendar.csv | Terverifikasi terhadap CSV; tidak mengaudit ulang agregasi menit. |
| 3 | `figures/fig03_actual_vs_predicted_test.png` | Lima panel aktual vs prediksi pada tanggal test identik | 3. HASIL DAN ANALISIS, hlm. 4 | results/predictions_week3.csv; results/baseline_predictions_common_dates.csv; data/processed/daily_energy_calendar.csv | Tanggal/aktual/lag baseline diverifikasi; celah evaluasi dipertahankan. |
| 4 | `figures/fig04_error_metrics_comparison.png` | Empat panel MAE/RMSE validation/test | 3. HASIL DAN ANALISIS, hlm. 5 | results/metrics_with_baselines_week3.csv; results/predictions_week3.csv; results/baseline_predictions_common_dates.csv | Seluruh metrik dihitung ulang dari prediksi tersimpan; selisih ≤10⁻⁶ kWh. |
| 5 | `figures/fig05_residual_diagnostics_test.png` | RF C: residual waktu, histogram, dan terhadap prediksi | 3. HASIL DAN ANALISIS, hlm. 5 | results/predictions_week3.csv; results/metrics_with_baselines_week3.csv | RF C dipilih menurut MAE validation; diagnostik deskriptif, tanpa uji normalitas. |
| 6 | `figures/fig06_daily_coverage.png` | Coverage harian dari valid_minutes, ambang 95% | Pendukung; tidak dimasukkan ke paper | data/processed/daily_energy_calendar.csv | Kolom olahan terverifikasi; audit missing value menit mentah belum dapat diverifikasi. |
| 7 | `figures/fig07_temporal_distribution.png` | Boxplot distribusi target valid menurut split kronologis | Pendukung; tidak dimasukkan ke paper | data/processed/daily_energy_calendar.csv | Terverifikasi pada seluruh target valid per split; tidak menyatakan uji distribusi/signifikansi. |

## Periode, jumlah observasi, kode, dan caption final

### Gambar 1 — `figures/fig01_research_workflow.png`

- Periode: 2006-12-16–2010-11-26.
- Observasi: 1.442 tanggal; target valid 1.417; train 991/972/921 (A/B/C); validation/test bersama 185 masing-masing.
- Kode: `notebooks/01_data_audit.ipynb; notebooks/02_preprocessing.ipynb; src/preprocessing.py; src/feature_engineering.py; src/validation.py; src/run_experiments.py; src/visualization.py`.
- Ukuran: 2272×1600 piksel, 320 DPI.
- Caption: Gambar 1. Alur metodologi penelitian peramalan energi listrik harian. Tahap menit ditelusuri dari kode karena data mentah tidak tersedia; Random Forest dilatih sekali pada train.

### Gambar 2 — `figures/fig02_daily_energy_series.png`

- Periode: 2006-12-16–2010-11-26.
- Observasi: 1.442 tanggal; 1.417 nilai valid; 25 NaN.
- Kode: `src/visualization.py; src/validation.py`.
- Ukuran: 2272×848 piksel, 320 DPI.
- Caption: Gambar 2. Deret waktu energi harian pada 16 Desember 2006–26 November 2010: 1.417 target valid dan 25 target NaN. Latar menandai split; garis terputus pada target yang tidak tersedia.

### Gambar 3 — `figures/fig03_actual_vs_predicted_test.png`

- Periode: 2010-04-17–2010-11-25.
- Observasi: 185 tanggal per model; lima model.
- Kode: `src/visualization.py`.
- Ukuran: 2272×1536 piksel, 320 DPI.
- Caption: Gambar 3. Energi aktual dan prediksi lima model pada 185 tanggal test yang sama, 17 April–25 November 2010. Celah garis menandai tanggal yang tidak dievaluasi.

### Gambar 4 — `figures/fig04_error_metrics_comparison.png`

- Periode: Validation 2009-09-11–2010-04-16; test 2010-04-17–2010-11-25.
- Observasi: 185 per model per split; 10 baris metrik.
- Kode: `src/visualization.py`.
- Ukuran: 2272×1200 piksel, 320 DPI.
- Caption: Gambar 4. MAE dan RMSE lima model pada 185 tanggal bersama di masing-masing split validation dan test. Nilai dalam kWh mengikuti CSV hasil eksperimen.

### Gambar 5 — `figures/fig05_residual_diagnostics_test.png`

- Periode: 2010-04-17–2010-11-25.
- Observasi: 185 residual; 77 positif; 108 negatif.
- Kode: `src/visualization.py`.
- Ukuran: 2272×1376 piksel, 320 DPI.
- Caption: Gambar 5. Diagnostik residual RF C pada 185 tanggal test: (a) terhadap waktu, (b) distribusi, dan (c) terhadap prediksi. Residual = aktual − prediksi; positif berarti underprediction dan negatif overprediction.

### Gambar 6 — `figures/fig06_daily_coverage.png`

- Periode: 2006-12-16–2010-11-26.
- Observasi: 1.442 tanggal; 1.358 hari lengkap; 59 parsial diterima; 25 ditolak.
- Kode: `src/visualization.py`.
- Ukuran: 2272×800 piksel, 320 DPI.
- Caption: Pendukung: coverage harian dari data olahan; data mentah tidak tersedia.

### Gambar 7 — `figures/fig07_temporal_distribution.png`

- Periode: Train 2006-12-17–2009-09-10; validation 2009-09-11–2010-04-16; test 2010-04-17–2010-11-25.
- Observasi: Train 991; validation 213; test 213 (bukan subset evaluasi 185).
- Kode: `src/visualization.py; src/validation.py`.
- Ukuran: 2080×896 piksel, 320 DPI.
- Caption: Pendukung: distribusi energi harian pada seluruh target valid train, validation, dan test.

## Audit seluruh gambar lama

Kategori: **A** layak dipakai langsung; **B** perlu diperbaiki; **C** tidak relevan; **D** bukti belum dapat diverifikasi. Tidak ada gambar lama yang dipakai langsung atau ditimpa. Tidak ditemukan kategori C; ketiadaan kategori A mengacu pada standar paper ≥300 DPI dan kebutuhan analisis yang diminta.

| Figure No. | Filename | Description | Paper Section | Source Data | Verification Status |
|---|---|---|---|---|---|
| Lama | `figures/daily_consumption.png` | Sumbu tanggal dan kWh sesuai; garis melintasi target hilang, split/n tidak dijelaskan. Diganti Gambar 2. | Arsip; tidak dipakai | data/processed/daily_energy_calendar.csv | B — Perlu diperbaiki; 1920×640; sekitar 160 DPI. Kode pembuat PNG tidak tersedia; hubungan ke CSV merupakan kecocokan visual, bukan provenance lengkap. |
| Lama | `figures/baseline_actual_vs_predicted.png` | Sumbu tanggal dan kWh sesuai; garis melewati celah tanggal, n tidak dicantumkan. Tidak dibandingkan langsung dengan RF Minggu 3. | Arsip; tidak dipakai | results/predictions.csv | B — Perlu diperbaiki; 1920×640; sekitar 160 DPI. CSV kandidat tersedia, tetapi kode plot/n persis pada PNG tidak dapat ditelusuri. Diganti Gambar 3. |
| Lama | `figures/actual_vs_predicted_week3.png` | Sumbu/legenda sesuai; hanya RF A/B/C dan aktual, tanpa kedua baseline; garis melewati celah evaluasi. Diganti Gambar 3. | Arsip; tidak dipakai | results/predictions_week3.csv | B — Perlu diperbaiki; 2210×850; sekitar 170 DPI. Kode pembuat PNG dan n persis tidak tersedia; bentuk kurva kompatibel dengan prediksi tersimpan. |
| Lama | `figures/residual_analysis_week3.png` | Residual aktual−prediksi dan garis nol sesuai; scatter tidak menyambung celah. Belum mencakup histogram dan residual terhadap prediksi. Diganti Gambar 5. | Arsip; tidak dipakai | results/predictions_week3.csv | B — Perlu diperbaiki; 2040×680; sekitar 170 DPI. Identitas/n kompatibel dengan CSV, tetapi kode pembuat gambar lama tidak tersedia. |
| Lama | `figures/test_mae_comparison.png` | Satuan kWh dan urutan nilai cocok; hanya MAE test, tanpa RMSE/validation, label model panjang dan n tidak dijelaskan. Diganti Gambar 4. | Arsip; tidak dipakai | results/metrics_with_baselines_week3.csv | B — Perlu diperbaiki; 1700×850; sekitar 170 DPI. Nilai batang dapat dicocokkan, tetapi kode ekspor PNG lama tidak tersedia. |
| Lama | `figures/feature_importance_week3.png` | Tidak digunakan. CSV saja tidak membuktikan impurity, permutation, SHAP, atau asal estimator. Tidak membuat fig08. | Arsip; tidak dipakai | results/feature_importance_validation_selected.csv | D — Belum dapat diverifikasi; 1360×680; sekitar 170 DPI. Tidak ada kode komputasi importance/model tersimpan yang membuktikan provenance. |

Nama CSV pada gambar lama menunjukkan sumber yang kompatibel, bukan bukti bahwa file PNG dibuat persis dari CSV tersebut. Periode/n pada PNG tidak dapat dipastikan secara independen karena kode ekspor tidak tersedia. Hanya nilai batang MAE dan importance yang dapat dicocokkan secara langsung secara visual dengan CSV.

Keempat notebook (`01_data_audit`, `02_preprocessing`, `03_baseline`, `04_experiments`) memiliki nol output tersimpan dan tidak memuat kode plotting. Notebook 04 hanya merujuk folder `figures/`; tidak ada gambar notebook tambahan untuk diklasifikasikan.

## Verifikasi angka dan kebijakan tanggal

- Seluruh 10 baris metrik (lima model × dua split) dihitung ulang dari prediksi tersimpan dan cocok dengan CSV pada toleransi 10⁻⁶ kWh. Nilai yang dicetak pada grafik mengikuti enam desimal CSV. Rincian ada pada sheet `Metric_Verification`.
- Validation dan test masing-masing memakai 185 tanggal bersama. Kalender valid sebelum seleksi fitur memiliki 213 target pada masing-masing split. Baseline Minggu 2 menggunakan tanggal berbeda dan tidak dicampurkan ke perbandingan ini.
- Gambar 2 memakai seluruh 1.442 tanggal dan mempertahankan 25 target NaN. Gambar 3 direindeks ke kalender harian test sehingga dua celah evaluasi tetap terputus; tidak mengisi target atau prediksi.
- Residual RF C dihitung sebagai aktual − prediksi: 77 positif, 108 negatif, rata-rata −0,5644909622 kWh. Positif berarti underprediction. Histogram bukan hasil uji normalitas.
- Gambar 6 adalah pemeriksaan kolom `valid_minutes` olahan, **bukan audit ulang data mentah**. Tahap menit dan sumber Kaggle/UCI pada workflow ditelusuri dari dokumentasi/kode; raw lokal tidak tersedia.
- RF dilatih sekali per konfigurasi; tidak ada expanding-window retraining. Riwayat aktual sebelum hari target dipakai untuk prediksi satu hari ke depan. Sampel train A/B/C berbeda (991/972/921), sehingga tidak dibuat klaim efek kausal fitur.
- `fig08_feature_importance.png` tidak dibuat: metode dan estimator asal importance belum terlacak. Tidak ada klaim SHAP, permutation, atau impurity yang diasumsikan.

## Reproduksi dan integritas

Dari root repository:

```powershell
python -B -m src.visualization
```

Perintah tersebut hanya membaca data/hasil tersimpan, menulis tujuh PNG baru dan `docs/figure_statistics.json`, serta memverifikasi tanggal, target, baseline lag, dan metrik. Tidak memanggil pelatihan model. SHA256 sumber dan keluaran dicatat dalam JSON.

Pemeriksaan akhir SHA256 atas 60 berkas asli yang dapat dibaca menunjukkan tidak ada perubahan. Seluruh 23 paragraf draf sumber tetap ada pada salinan; lima PNG yang tertanam di Word identik byte demi byte dengan PNG di folder figures. Berkas lock sementara Excel tidak dibaca. Rincian: `docs/figure_integrity_check.json`. Tidak dilakukan git commit atau push.

Salinan Word dapat dibangun ulang dengan `python -B -m src.build_illustrated_draft`. Perintah ini menimpa salinan hasil `paper/draft.docx`, sehingga perubahan manual pada salinan perlu disimpan terlebih dahulu. Draf sumber tidak ditimpa. Setelah membangun ulang, perbarui field dan lakukan render/QA Word kembali. `python -B -m src.figure_documentation` memperbarui inventaris dan workbook dari laporan verifikasi.

## QA dokumen Word

- Render native Microsoft Word ke PDF sementara; seluruh **6 halaman** diperiksa secara visual.
- Kelima gambar tampil utuh, tanpa crop/distorsi/overlap. Sumbu, legenda, nilai metrik, dan panel residual terbaca pada ukuran halaman.
- Caption hitam 9 pt; nomor otomatis SEQ Gambar 1–5 berurutan, bersebelahan dengan gambar, pada halaman yang sama. Setiap gambar disebut dalam paragraf.
- Font isi sumber 10 pt dipertahankan. Font referensi pada salinan diperbesar menjadi 9 pt. Pemisah halaman berlebihan dihapus agar tidak ada halaman kosong atau halaman yang hanya memuat catatan.
- Penempatan akhir: Gambar 1 hlm. 2; Gambar 2–3 hlm. 4; Gambar 4–5 hlm. 5. Hasil ini mengikuti pengaturan A4/margin draf sumber; template dosen lain belum tersedia untuk diperbandingkan.
- Teks Introduction, identitas penulis, referensi, dan catatan draf penulis dipertahankan. Methods dan Results/analisis ditambahkan untuk menjelaskan gambar. Ini belum dinyatakan sebagai naskah IMRAD final: abstrak, kesimpulan, dan pemeriksaan akhir bibliografi masih memerlukan pengerjaan tersendiri.

Pemetaan terstruktur: `docs/paper_evidence_map.xlsx`. Data QA native: `docs/word_visual_qa.json`. Caption mesin: `docs/figure_document_map.json`.
