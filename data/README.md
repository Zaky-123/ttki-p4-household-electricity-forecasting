# Dataset

Sumber: Individual Household Electric Power Consumption  
Kaggle: https://www.kaggle.com/datasets/uciml/electric-power-consumption-data-set

Simpan file unduhan asli sebagai `data/raw/household_power_consumption.txt`.

Catat tanggal unduh, pemilik dataset, versi/varian Kaggle, dan lisensi sesuai metadata halaman Kaggle yang benar-benar digunakan. Jangan mengarang versi atau lisensi. Data mentah tidak dimasukkan ke GitHub karena ukurannya besar; gunakan instruksi pengunduhan ini.

File `data/processed/daily_energy_calendar.csv` mempertahankan kalender harian penuh. Target energi hanya diisi untuk hari dengan minimal 95% pembacaan `Global_active_power` valid; target pada hari di bawah ambang menjadi NaN. Ini penting agar lag satu hari dan tujuh hari tetap mengacu pada jarak kalender yang benar.
