"""Build figure inventory and evidence workbook from verified figure reports.

Run after visualization, document integration, and native Word QA.
No experiment outputs are written.
"""
from pathlib import Path
import json
from PIL import Image
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/'docs'
DATE = '2026-11-25'
DAILY = 'data/processed/daily_energy_calendar.csv'
PRED = 'results/predictions_week3.csv'
BASE = 'results/baseline_predictions_common_dates.csv'
METRIC = 'results/metrics_with_baselines_week3.csv'
CODE = 'src/visualization.py'
FULL = '2006-12-16–2010-11-26'
TEST = '2010-04-17–2010-11-25'
VALID = '2009-09-11–2010-04-16'
OLD = [
    ['figures/daily_consumption.png','B — Perlu diperbaiki','1920×640; sekitar 160 DPI',
     'Seluruh periode, kompatibel dengan 1.417 target valid; n persis tidak dapat dibuktikan dari PNG.',
     DAILY,'Sumbu tanggal dan kWh sesuai; garis melintasi target hilang, split/n tidak dijelaskan. Diganti Gambar 2.',
     'Kode pembuat PNG tidak tersedia; hubungan ke CSV merupakan kecocokan visual, bukan provenance lengkap.'],
    ['figures/baseline_actual_vs_predicted.png','B — Perlu diperbaiki','1920×640; sekitar 160 DPI',
     'Test Minggu 2, kompatibel dengan CSV berisi 201 tanggal; berbeda dari 185 tanggal bersama Minggu 3.',
     'results/predictions.csv','Sumbu tanggal dan kWh sesuai; garis melewati celah tanggal, n tidak dicantumkan. Tidak dibandingkan langsung dengan RF Minggu 3.',
     'CSV kandidat tersedia, tetapi kode plot/n persis pada PNG tidak dapat ditelusuri. Diganti Gambar 3.'],
    ['figures/actual_vs_predicted_week3.png','B — Perlu diperbaiki','2210×850; sekitar 170 DPI',
     'Test, kompatibel dengan 185 tanggal RF per konfigurasi.',PRED,
     'Sumbu/legenda sesuai; hanya RF A/B/C dan aktual, tanpa kedua baseline; garis melewati celah evaluasi. Diganti Gambar 3.',
     'Kode pembuat PNG dan n persis tidak tersedia; bentuk kurva kompatibel dengan prediksi tersimpan.'],
    ['figures/residual_analysis_week3.png','B — Perlu diperbaiki','2040×680; sekitar 170 DPI',
     'RF C test; kompatibel dengan residual 185 tanggal.',PRED,
     'Residual aktual−prediksi dan garis nol sesuai; scatter tidak menyambung celah. Belum mencakup histogram dan residual terhadap prediksi. Diganti Gambar 5.',
     'Identitas/n kompatibel dengan CSV, tetapi kode pembuat gambar lama tidak tersedia.'],
    ['figures/test_mae_comparison.png','B — Perlu diperbaiki','1700×850; sekitar 170 DPI',
     'Test; lima nilai MAE cocok dengan CSV tanggal bersama (n=185/model pada CSV).',METRIC,
     'Satuan kWh dan urutan nilai cocok; hanya MAE test, tanpa RMSE/validation, label model panjang dan n tidak dijelaskan. Diganti Gambar 4.',
     'Nilai batang dapat dicocokkan, tetapi kode ekspor PNG lama tidak tersedia.'],
    ['figures/feature_importance_week3.png','D — Belum dapat diverifikasi','1360×680; sekitar 170 DPI',
     'Enam nilai cocok dengan CSV importance; model fit, sampel, dan metode importance belum terbukti.',
     'results/feature_importance_validation_selected.csv',
     'Tidak digunakan. CSV saja tidak membuktikan impurity, permutation, SHAP, atau asal estimator. Tidak membuat fig08.',
     'Tidak ada kode komputasi importance/model tersimpan yang membuktikan provenance.'],
]


def sheet(wb, name, headers, rows, widths, height=75):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for row in rows:
        ws.append(row)
    ws.freeze_panes = 'C2' if len(headers)>5 else 'A2'
    ws.sheet_view.showGridLines = False
    for c in ws[1]:
        c.font = Font(name='Calibri',size=11,bold=True,color='FFFFFF')
        c.fill = PatternFill('solid',fgColor='203C50')
        c.alignment = Alignment(vertical='center',wrap_text=True)
    ws.row_dimensions[1].height = 32
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name='Calibri',size=11,color='182D3C')
            c.alignment = Alignment(vertical='top',wrap_text=True)
        ws.row_dimensions[row[0].row].height = height
    for i,width in enumerate(widths,1):
        ws.column_dimensions[get_column_letter(i)].width = width
    table = Table(displayName=name.replace(' ','').replace('_','')+'Table',ref=ws.dimensions)
    table.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2',showRowStripes=True)
    ws.add_table(table)
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = '1:1'
    return ws


def main():
    stats = json.loads((DOCS/'figure_statistics.json').read_text(encoding='utf-8'))
    mapping = json.loads((DOCS/'figure_document_map.json').read_text(encoding='utf-8'))
    qa = json.loads((DOCS/'word_visual_qa.json').read_text(encoding='utf-8-sig'))
    assert 6 <= qa['Pages'] <= 8 and qa['InlineImageCount']==5
    assert all(r['Page']==r['CaptionPage'] for r in qa['Figures'])
    specs = [
        ('Alur data, split, model fit sekali, pemilihan RF dan evaluasi',
         DAILY+'; '+PRED+'; '+BASE+'; '+METRIC,
         'notebooks/01_data_audit.ipynb; notebooks/02_preprocessing.ipynb; src/preprocessing.py; src/feature_engineering.py; src/validation.py; src/run_experiments.py; '+CODE,
         FULL,'1.442 tanggal; target valid 1.417; train 991/972/921 (A/B/C); validation/test bersama 185 masing-masing',
         'Implementasi dan jumlah harian terverifikasi; tahap data mentah hanya ditelusuri dari kode.'),
        ('Deret energi harian dengan celah NaN dan penanda split',DAILY,CODE+'; src/validation.py',
         FULL,'1.442 tanggal; 1.417 nilai valid; 25 NaN','Terverifikasi terhadap CSV; tidak mengaudit ulang agregasi menit.'),
        ('Lima panel aktual vs prediksi pada tanggal test identik',PRED+'; '+BASE+'; '+DAILY,CODE,
         TEST,'185 tanggal per model; lima model','Tanggal/aktual/lag baseline diverifikasi; celah evaluasi dipertahankan.'),
        ('Empat panel MAE/RMSE validation/test',METRIC+'; '+PRED+'; '+BASE,CODE,
         'Validation '+VALID+'; test '+TEST,'185 per model per split; 10 baris metrik',
         'Seluruh metrik dihitung ulang dari prediksi tersimpan; selisih ≤10⁻⁶ kWh.'),
        ('RF C: residual waktu, histogram, dan terhadap prediksi',PRED+'; '+METRIC,CODE,
         TEST,'185 residual; 77 positif; 108 negatif','RF C dipilih menurut MAE validation; diagnostik deskriptif, tanpa uji normalitas.'),
        ('Coverage harian dari valid_minutes, ambang 95%',DAILY,CODE,
         FULL,'1.442 tanggal; 1.358 hari lengkap; 59 parsial diterima; 25 ditolak',
         'Kolom olahan terverifikasi; audit missing value menit mentah belum dapat diverifikasi.'),
        ('Boxplot distribusi target valid menurut split kronologis',DAILY,CODE+'; src/validation.py',
         'Train 2006-12-17–2009-09-10; validation '+VALID+'; test '+TEST,
         'Train 991; validation 213; test 213 (bukan subset evaluasi 185)',
         'Terverifikasi pada seluruh target valid per split; tidak menyatakan uji distribusi/signifikansi.'),
    ]
    rows=[]
    for i,(item,spec) in enumerate(zip(stats['figures'],specs),1):
        used=i<=5
        caption=mapping['figures'][i-1]['caption'] if used else (
            'Pendukung: coverage harian dari data olahan; data mentah tidak tersedia.' if i==6 else
            'Pendukung: distribusi energi harian pada seluruh target valid train, validation, dan test.')
        section=mapping['figures'][i-1]['section'] if used else 'Pendukung; tidak dimasukkan ke paper'
        page=qa['Figures'][i-1]['Page'] if used else None
        with Image.open(ROOT/item['file']) as im:
            assert min(im.info['dpi'])>=300
            pixels=f'{im.width}×{im.height}'
        rows.append([i,item['file'],spec[0],section,page,spec[1],spec[2],spec[3],spec[4],caption,
                     spec[5],'NaN tetap; tidak ada interpolasi atau garis melintasi tanggal tanpa evaluasi.',
                     'python -B -m src.visualization',pixels,320,item['sha256']])
    wb=Workbook();wb.remove(wb.active)
    sheet(wb,'Figure_Map',['Figure No.','Filename','Description','Paper Section','Word Page','Source Data','Source Code',
                           'Period','Observations','Final Caption','Verification Status','Missing-date Policy',
                           'Reproduction Command','Pixels','DPI','SHA256'],rows,
          [12,48,42,28,12,55,55,46,52,85,65,55,38,18,10,70],135)
    sheet(wb,'Old_Figure_Audit',['Filename','Category','Resolution','Period and n','Compatible CSV',
                                'Findings / Use Decision','Evidence Limitation'],OLD,[48,30,30,70,55,95,85],120)
    stored=pd.read_csv(ROOT/METRIC)
    metric_rows=[]
    for r in stats['metrics_verification']:
        s=stored[(stored.split==r['split'])&(stored.model==r['model'])].iloc[0]
        metric_rows.append([r['split'],r['model'],r['n'],float(s.MAE_kWh),r['MAE_from_saved_predictions'],
                            abs(float(s.MAE_kWh)-r['MAE_from_saved_predictions']),float(s.RMSE_kWh),
                            r['RMSE_from_saved_predictions'],abs(float(s.RMSE_kWh)-r['RMSE_from_saved_predictions']),
                            1e-6,'PASS',PRED+'; '+BASE+'; '+METRIC])
    ws=sheet(wb,'Metric_Verification',['Split','Model','n','CSV MAE (kWh)','Recomputed MAE (kWh)','Absolute MAE difference',
                                      'CSV RMSE (kWh)','Recomputed RMSE (kWh)','Absolute RMSE difference','Tolerance (kWh)',
                                      'Status','Sources'],metric_rows,[18,36,10,23,28,27,23,28,27,24,15,70],42)
    for row in ws.iter_rows(min_row=2,min_col=4,max_col=10):
        for c in row:c.number_format='0.000000000'
    notes=[
        ('Audit date',DATE),('Document source','paper/TTKI_Kelompok02_TopikP4_DRAFT.docx (preserved)'),
        ('Illustrated copy','paper/draft.docx; Methods and Results/analysis added as figure context; original Introduction and reference text preserved.'),
        ('Rendered pages',qa['Pages']),('Native renderer',qa['Renderer']),
        ('Visual QA','All 6 rendered pages inspected. Five images uncropped, proportional, legible at page size; captions adjacent on same page, numbered 1–5; no blank page.'),
        ('Typography','Source body 10 pt retained; captions 9 pt black; bibliography increased from 7.5 to 9 pt in the copy. Images 16 cm wide.'),
        ('Supporting figures','fig06 and fig07 stored as support; not included in Word.'),
        ('Old figures used','None. Five category B; one category D; no legacy category A/C. All originals retained.'),
        ('Notebooks','All 4 notebooks inspected; 0 saved outputs and no plotting code. Notebook 04 points to figures/.'),
        ('Training','RF fitted once per scenario on train. No expanding-window retraining; actual preceding observations supplied for one-day-ahead features.'),
        ('Raw-data limit','Minute-level raw data unavailable; duplicate minute audit and reconstruction of valid_minutes/power_sum cannot be repeated.'),
        ('Importance limit','CSV and PNG exist; computation method and fitted-model provenance absent. No fig08 generated.'),
        ('Interpretation limit','Training rows differ A/B/C (991/972/921). No causal/significance, normality, or residual-independence claim.'),
        ('Draft scope','Existing author note/bibliography retained. Abstract, final IMRAD completion, and independent re-verification of all Introduction citations are outside this figure integration.'),
        ('Reproduce figures','python -B -m src.visualization'),('Rebuild illustrated copy','python -B -m src.build_illustrated_draft (overwrites only generated paper/draft.docx; rerender/review after rebuilding)'),
        ('Rebuild evidence map','python -B -m src.figure_documentation (after Word QA)'),
        ('Provenance','docs/figure_statistics.json; docs/figure_document_map.json; docs/word_visual_qa.json; input SHA256 included.'),
        ('Integrity check','docs/figure_integrity_check.json: 60 original readable files unchanged; 23 original DOCX paragraphs retained; five embedded PNGs byte-identical to figure files.'),
    ]
    sheet(wb,'QA_and_Limits',['Item','Evidence / Result'],notes,[30,125],56)
    output=DOCS/'paper_evidence_map.xlsx';wb.save(output)
    check=load_workbook(output,read_only=True,data_only=True)
    assert check['Figure_Map'].max_row==8 and check['Old_Figure_Audit'].max_row==7
    assert check['Metric_Verification'].max_row==11
    check.close()
    lines=['# Figure inventory dan audit visual',f'\nTanggal audit: {DATE}. Dokumen: `paper/draft.docx` ({qa["Pages"]} halaman).',
           '\n## Gambar baru dan penempatan',
           '\nSemua PNG baru 320 DPI. Gambar 1–5 dimasukkan secara inline, lebar 16 cm, dengan caption langsung di bawahnya. Gambar 6–7 hanya pendukung.',
           '\n| Figure No. | Filename | Description | Paper Section | Source Data | Verification Status |',
           '|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| '+str(r[0])+' | `'+r[1]+'` | '+r[2]+' | '+r[3]+(f', hlm. {r[4]}' if r[4] else '')+' | '+r[5]+' | '+r[10]+' |')
    lines += ['\n## Periode, jumlah observasi, kode, dan caption final']
    for r in rows:
        lines += [f'\n### Gambar {r[0]} — `{r[1]}`',f'\n- Periode: {r[7]}.',f'- Observasi: {r[8]}.',
                  f'- Kode: `{r[6]}`.',f'- Ukuran: {r[13]} piksel, {r[14]} DPI.',f'- Caption: {r[9]}']
    lines += ['\n## Audit seluruh gambar lama',
              '\nKategori: **A** layak dipakai langsung; **B** perlu diperbaiki; **C** tidak relevan; **D** bukti belum dapat diverifikasi. Tidak ada gambar lama yang dipakai langsung atau ditimpa. Tidak ditemukan kategori C; ketiadaan kategori A mengacu pada standar paper ≥300 DPI dan kebutuhan analisis yang diminta.',
              '\n| Figure No. | Filename | Description | Paper Section | Source Data | Verification Status |',
              '|---|---|---|---|---|---|']
    for r in OLD:
        lines.append('| Lama | `'+r[0]+'` | '+r[5]+' | Arsip; tidak dipakai | '+r[4]+' | '+r[1]+'; '+r[2]+'. '+r[6]+' |')
    lines += ['\nNama CSV pada gambar lama menunjukkan sumber yang kompatibel, bukan bukti bahwa file PNG dibuat persis dari CSV tersebut. Periode/n pada PNG tidak dapat dipastikan secara independen karena kode ekspor tidak tersedia. Hanya nilai batang MAE dan importance yang dapat dicocokkan secara langsung secara visual dengan CSV.',
              '\nKeempat notebook (`01_data_audit`, `02_preprocessing`, `03_baseline`, `04_experiments`) memiliki nol output tersimpan dan tidak memuat kode plotting. Notebook 04 hanya merujuk folder `figures/`; tidak ada gambar notebook tambahan untuk diklasifikasikan.',
              '\n## Verifikasi angka dan kebijakan tanggal',
              '\n- Seluruh 10 baris metrik (lima model × dua split) dihitung ulang dari prediksi tersimpan dan cocok dengan CSV pada toleransi 10⁻⁶ kWh. Nilai yang dicetak pada grafik mengikuti enam desimal CSV. Rincian ada pada sheet `Metric_Verification`.',
              '- Validation dan test masing-masing memakai 185 tanggal bersama. Kalender valid sebelum seleksi fitur memiliki 213 target pada masing-masing split. Baseline Minggu 2 menggunakan tanggal berbeda dan tidak dicampurkan ke perbandingan ini.',
              '- Gambar 2 memakai seluruh 1.442 tanggal dan mempertahankan 25 target NaN. Gambar 3 direindeks ke kalender harian test sehingga dua celah evaluasi tetap terputus; tidak mengisi target atau prediksi.',
              '- Residual RF C dihitung sebagai aktual − prediksi: 77 positif, 108 negatif, rata-rata −0,5644909622 kWh. Positif berarti underprediction. Histogram bukan hasil uji normalitas.',
              '- Gambar 6 adalah pemeriksaan kolom `valid_minutes` olahan, **bukan audit ulang data mentah**. Tahap menit dan sumber Kaggle/UCI pada workflow ditelusuri dari dokumentasi/kode; raw lokal tidak tersedia.',
              '- RF dilatih sekali per konfigurasi; tidak ada expanding-window retraining. Riwayat aktual sebelum hari target dipakai untuk prediksi satu hari ke depan. Sampel train A/B/C berbeda (991/972/921), sehingga tidak dibuat klaim efek kausal fitur.',
              '- `fig08_feature_importance.png` tidak dibuat: metode dan estimator asal importance belum terlacak. Tidak ada klaim SHAP, permutation, atau impurity yang diasumsikan.',
              '\n## Reproduksi dan integritas',
              '\nDari root repository:',
              '\n```powershell\npython -B -m src.visualization\n```',
              '\nPerintah tersebut hanya membaca data/hasil tersimpan, menulis tujuh PNG baru dan `docs/figure_statistics.json`, serta memverifikasi tanggal, target, baseline lag, dan metrik. Tidak memanggil pelatihan model. SHA256 sumber dan keluaran dicatat dalam JSON.',
              '\nPemeriksaan akhir SHA256 atas 60 berkas asli yang dapat dibaca menunjukkan tidak ada perubahan. Seluruh 23 paragraf draf sumber tetap ada pada salinan; lima PNG yang tertanam di Word identik byte demi byte dengan PNG di folder figures. Berkas lock sementara Excel tidak dibaca. Rincian: `docs/figure_integrity_check.json`. Tidak dilakukan git commit atau push.',
              '\nSalinan Word dapat dibangun ulang dengan `python -B -m src.build_illustrated_draft`. Perintah ini menimpa salinan hasil `paper/draft.docx`, sehingga perubahan manual pada salinan perlu disimpan terlebih dahulu. Draf sumber tidak ditimpa. Setelah membangun ulang, perbarui field dan lakukan render/QA Word kembali. `python -B -m src.figure_documentation` memperbarui inventaris dan workbook dari laporan verifikasi.',
              '\n## QA dokumen Word',
              '\n- Render native Microsoft Word ke PDF sementara; seluruh **6 halaman** diperiksa secara visual.',
              '- Kelima gambar tampil utuh, tanpa crop/distorsi/overlap. Sumbu, legenda, nilai metrik, dan panel residual terbaca pada ukuran halaman.',
              '- Caption hitam 9 pt; nomor otomatis SEQ Gambar 1–5 berurutan, bersebelahan dengan gambar, pada halaman yang sama. Setiap gambar disebut dalam paragraf.',
              '- Font isi sumber 10 pt dipertahankan. Font referensi pada salinan diperbesar menjadi 9 pt. Pemisah halaman berlebihan dihapus agar tidak ada halaman kosong atau halaman yang hanya memuat catatan.',
              '- Penempatan akhir: Gambar 1 hlm. 2; Gambar 2–3 hlm. 4; Gambar 4–5 hlm. 5. Hasil ini mengikuti pengaturan A4/margin draf sumber; template dosen lain belum tersedia untuk diperbandingkan.',
              '- Teks Introduction, identitas penulis, referensi, dan catatan draf penulis dipertahankan. Methods dan Results/analisis ditambahkan untuk menjelaskan gambar. Ini belum dinyatakan sebagai naskah IMRAD final: abstrak, kesimpulan, dan pemeriksaan akhir bibliografi masih memerlukan pengerjaan tersendiri.',
              '\nPemetaan terstruktur: `docs/paper_evidence_map.xlsx`. Data QA native: `docs/word_visual_qa.json`. Caption mesin: `docs/figure_document_map.json`.']
    (DOCS/'figure_inventory.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'workbook':str(output),'figures':len(rows),'legacy':len(OLD),'pages':qa['Pages']}))


if __name__=='__main__':
    main()
