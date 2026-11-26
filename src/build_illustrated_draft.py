"""Insert verified figures into a copy of the authors' Word draft.

Uses the source DOCX as the template; never overwrites it. No model is fitted.
Run after python -B -m src.visualization. Native Word rendering is a separate QA step.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
import re
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "paper/TTKI_Kelompok02_TopikP4_DRAFT.docx"
DEST = ROOT / "paper/draft.docx"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NAMES = ["fig01_research_workflow.png", "fig02_daily_energy_series.png",
         "fig03_actual_vs_predicted_test.png", "fig04_error_metrics_comparison.png",
         "fig05_residual_diagnostics_test.png"]
CAPTIONS = [
    "Alur metodologi penelitian peramalan energi listrik harian. Tahap menit ditelusuri dari kode karena data mentah tidak tersedia; Random Forest dilatih sekali pada train.",
    "Deret waktu energi harian pada 16 Desember 2006–26 November 2010: 1.417 target valid dan 25 target NaN. Latar menandai split; garis terputus pada target yang tidak tersedia.",
    "Energi aktual dan prediksi lima model pada 185 tanggal test yang sama, 17 April–25 November 2010. Celah garis menandai tanggal yang tidak dievaluasi.",
    "MAE dan RMSE lima model pada 185 tanggal bersama di masing-masing split validation dan test. Nilai dalam kWh mengikuti CSV hasil eksperimen.",
    "Diagnostik residual RF C pada 185 tanggal test: (a) terhadap waktu, (b) distribusi, dan (c) terhadap prediksi. Residual = aktual − prediksi; positif berarti underprediction dan negatif overprediction.",
]


def paragraph(text, style="Normal", before=False):
    page = '<w:pageBreakBefore/>' if before else ''
    run_format = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/>'
                  '<w:b/><w:color w:val="000000"/><w:sz w:val="21"/></w:rPr>') if style == 'Heading2' else ''
    return (f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{page}'
            '<w:widowControl/></w:pPr><w:r>' + run_format + '<w:t xml:space="preserve">'
            + escape(text) + '</w:t></w:r></w:p>')


def image_and_caption(i):
    name = NAMES[i-1]
    with Image.open(ROOT / "figures" / name) as im:
        width, height = im.size
    # 16 cm wide within the source A4 template; preserve the raster aspect ratio.
    cx = 5760000
    cy = round(cx * height / width)
    p = f'''<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="70" w:after="20" w:line="240" w:lineRule="auto"/><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{100+i}" name="Gambar {i}" descr="{escape(CAPTIONS[i-1])}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="0" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rIdFigure{i}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'''
    p += (f'<w:p><w:pPr><w:pStyle w:val="Caption"/><w:keepLines/><w:keepNext w:val="0"/>'
          '<w:spacing w:before="0" w:after="100" w:line="240" w:lineRule="auto"/>'
          '<w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr>'
          '<w:r><w:rPr><w:color w:val="000000"/><w:b w:val="0"/><w:sz w:val="18"/></w:rPr><w:t xml:space="preserve">Gambar </w:t></w:r>'
          f'<w:fldSimple w:instr=" SEQ Gambar \\* ARABIC "><w:r><w:rPr><w:color w:val="000000"/><w:b w:val="0"/><w:sz w:val="18"/></w:rPr><w:t>{i}</w:t></w:r></w:fldSimple>'
          '<w:r><w:rPr><w:color w:val="000000"/><w:b w:val="0"/><w:sz w:val="18"/></w:rPr><w:t xml:space="preserve">. '
          + escape(CAPTIONS[i-1]) + '</w:t></w:r></w:p>')
    return p


def new_body():
    parts = []
    def add(text, style="Normal", before=False):
        parts.append(paragraph(text, style, before))
    add("2. METODE", "Heading1")
    add("Penelitian menggunakan desain perbandingan tiga konfigurasi fitur Random Forest terhadap dua baseline pada target energi harian satu rumah tangga. Alur pada Gambar 1 membedakan tahap preprocessing yang ditelusuri dari kode, pembagian kronologis, pelatihan model, dan evaluasi pada tanggal bersama. Visualisasi disusun dari data olahan serta prediksi yang telah tersimpan; tidak ada pelatihan ulang untuk menghasilkan gambar.")
    parts.append(image_and_caption(1))
    add("2.1. Target harian dan kelengkapan data", "Heading2")
    add("Kode preprocessing membaca pengukuran satu menit, mengubah penanda '?' menjadi nilai hilang, membentuk timestamp dari tanggal dan waktu, serta mengonversi Global_active_power menjadi numerik. Baris tanpa timestamp valid dikeluarkan sebelum pengelompokan harian. Dataset mentah tidak tersedia dalam repository; karena itu jumlah duplikasi menit, penanganan timestamp asli, dan kesesuaian setiap agregat dengan pengukuran mentah belum dapat diverifikasi ulang.")
    add("Untuk hari d dengan n_d pengukuran daya aktif valid, coverage dihitung sebagai n_d/1.440. Implementasi membentuk E_d = (Σ P_d,m / 60) × (1.440/n_d), dengan P dalam kW dan E dalam kWh. Faktor 1/60 mengintegrasikan daya per menit, sedangkan faktor 1.440/n_d menormalisasi hari parsial. Target hanya diterima jika coverage ≥95%; hari lain tetap NaN pada kalender penuh. Normalisasi mengasumsikan menit yang tersedia mewakili konsumsi pada menit yang hilang dan tidak sama dengan pengukuran energi lengkap tanpa asumsi.")
    add("Kalender olahan berisi 1.442 tanggal, dengan 1.417 target valid dan 25 target NaN. Sebanyak 1.358 hari memiliki 1.440 menit valid, sedangkan 59 hari parsial memenuhi ambang penerimaan. Nilai hilang tidak diinterpolasi untuk visualisasi atau pembentukan fitur. Pemakaian kalender penuh menjaga lag satu dan tujuh hari tetap merujuk hari kalender yang tepat.")
    add("2.2. Fitur dan model pembanding", "Heading2")
    add("Konfigurasi A memakai hari dalam minggu dan bulan sebagai fitur numerik. Konfigurasi B menambahkan energi pada t−1 dan t−7. Konfigurasi C menambahkan rata-rata bergerak tujuh dan empat belas hari. Kedua rolling mean dihitung setelah target digeser satu hari, dengan seluruh jendela historis harus tersedia. Dengan demikian, target pada hari yang diprediksi tidak masuk ke fitur historis hari itu.")
    add("Baseline naïve menggunakan prediksi E_(t−1), sedangkan seasonal naïve menggunakan E_(t−7). Setiap Random Forest menggunakan 300 pohon, max_features=1,0, min_samples_leaf=2, dan random_state=42. Model dilatih sekali pada data train yang lengkap untuk masing-masing konfigurasi. Jumlah baris train A, B, dan C berturut-turut 991, 972, dan 921; akibatnya perbandingan konfigurasi juga dipengaruhi perbedaan ketersediaan data latih.")
    add("2.3. Pembagian waktu dan evaluasi", "Heading2")
    add("Sebanyak 1.417 tanggal dengan target valid dibagi berurutan menjadi 70% train (991 hari; 17 Desember 2006–10 September 2009), 15% validation (213 hari; 11 September 2009–16 April 2010), dan 15% test (213 hari; 17 April–25 November 2010). Setelah syarat riwayat penuh konfigurasi C diterapkan, kelima model dievaluasi pada 185 tanggal validation dan 185 tanggal test yang identik antar-model. Riwayat aktual yang telah terjadi dapat digunakan untuk prediksi satu hari berikutnya; parameter model tetap selama validation dan test. Implementasi ini tidak melakukan expanding-window retraining.")
    add("MAE = (1/n)Σ|E_t − Ê_t| digunakan sebagai metrik utama dan RMSE = √[(1/n)Σ(E_t − Ê_t)²] sebagai metrik tambahan, keduanya dalam kWh. Konfigurasi RF dipilih berdasarkan MAE validation terendah sebelum interpretasi test. Nilai metrik diverifikasi ulang dari prediksi tersimpan dengan toleransi 10⁻⁶ kWh untuk menampung pembulatan CSV. Diagnosis residual memakai e_t = E_t − Ê_t; nilai positif menunjukkan underprediction, sedangkan nilai negatif menunjukkan overprediction.")
    add("3. HASIL DAN ANALISIS", "Heading1")
    add("3.1. Karakteristik deret energi harian", "Heading2")
    add("Gambar 2 menampilkan seluruh kalender olahan beserta batas train, validation, dan test. Tingkat konsumsi berubah sepanjang waktu dan beberapa interval menunjukkan konsumsi yang lebih rendah. Tanda pada dasar sumbu menunjukkan 25 tanggal tanpa target yang diterima, termasuk hari batas pencatatan. Garis tidak disambungkan melewati target NaN. Pola ini merupakan deskripsi data satu rumah tangga; penyebab perubahan perilaku atau cuaca tidak dapat ditetapkan dari deret energi saja.")
    parts.append(image_and_caption(2))
    add("3.2. Prediksi pada tanggal pengujian bersama", "Heading2")
    add("Gambar 3 membandingkan aktual dan prediksi naïve, seasonal naïve, serta RF A, B, dan C pada 185 tanggal test yang sama. Setiap panel memakai skala energi dan rentang tanggal identik. Tanggal yang tidak memenuhi syarat target atau riwayat diberi celah pada kedua kurva. Dengan demikian, bagian kosong tidak ditafsirkan sebagai prediksi kontinu atau konsumsi nol. Prediksi RF C masih menyimpang pada beberapa lonjakan dan penurunan aktual; kedekatan visual perlu dinilai bersama metrik agregat.")
    parts.append(image_and_caption(3))
    add("3.3. Perbandingan galat", "Heading2")
    add("Gambar 4 menunjukkan bahwa RF C mempunyai MAE validation terendah di antara tiga konfigurasi RF, yaitu 4,887913 kWh, dengan RMSE 6,441025 kWh. Oleh karena itu, konfigurasi ini digunakan untuk diagnosis residual test. Pada test, MAE/RMSE RF A sebesar 4,354004/5,775255 kWh; RF B sebesar 4,137620/5,582457 kWh; dan RF C sebesar 3,975746/5,276916 kWh. Naïve menghasilkan 4,417605/6,412494 kWh, sedangkan seasonal naïve menghasilkan 5,317065/7,077929 kWh. Angka tersebut berlaku pada himpunan tanggal bersama, bukan pada jumlah tanggal evaluasi baseline Minggu 2 yang berbeda.")
    parts.append(image_and_caption(4))
    add("Urutan MAE A > B > C pada validation dan test sejalan secara deskriptif dengan H1 dan H2. Namun, jumlah baris train antar-konfigurasi berbeda dan belum ada pengujian signifikansi maupun pengendalian pada sampel train yang identik. Karena itu, hasil ini menunjukkan kinerja konfigurasi dalam eksperimen yang tersedia, tanpa membuktikan besarnya efek kausal penambahan fitur atau keunggulan yang berlaku umum. MAE test yang lebih rendah daripada validation juga tidak langsung membuktikan perbaikan model karena keduanya mencakup periode konsumsi berbeda.")
    add("3.4. Diagnosis residual model terpilih", "Heading2")
    add("Gambar 5 memperlihatkan residual RF C terhadap waktu, distribusinya, dan hubungannya dengan nilai prediksi. Dari 185 tanggal test, terdapat 77 hari underprediction dan 108 hari overprediction, dengan rata-rata residual −0,5645 kWh. Rata-rata negatif menunjukkan kecenderungan prediksi melebihi aktual pada periode ini, sementara kedua ekor distribusi tetap memuat galat besar. Underprediction terbesar terjadi pada 18 Oktober 2010 (+20,571294 kWh), sedangkan overprediction terbesar pada 21 November 2010 (−18,471777 kWh).")
    parts.append(image_and_caption(5))
    add("Titik residual pada sebagian rentang akhir Juli–awal Agustus cenderung berada di bawah nol ketika konsumsi aktual rendah. Pengamatan tersebut menjadi petunjuk pemeriksaan lanjutan, bukan bukti pola musiman residual atau autokorelasi yang signifikan. Tidak dilakukan uji normalitas, autokorelasi, atau heteroskedastisitas dalam penyusunan visualisasi ini. Histogram dan sebaran terhadap prediksi dipakai sebagai diagnosis deskriptif; residual tidak dinyatakan berdistribusi normal.")
    add("3.5. Batas interpretasi", "Heading2")
    add("Generalisasi dibatasi satu rumah tangga, satu pembagian waktu, normalisasi hari parsial, dan pengurangan tanggal evaluasi akibat syarat riwayat lengkap. Prediksi memakai riwayat aktual sebelum setiap target sehingga hasil tidak mewakili peramalan banyak hari sekaligus tanpa pembaruan observasi. Data mentah dan jejak komputasi feature importance belum tersedia untuk audit lengkap; visualisasi importance tidak dimasukkan. Seluruh gambar hasil dibuat ulang dari CSV tersimpan tanpa mengubah angka eksperimen.")
    return ''.join(parts)


def main():
    with ZipFile(SOURCE) as z:
        files = {n: z.read(n) for n in z.namelist()}
    xml = files['word/document.xml'].decode('utf-8')
    paragraphs = list(re.finditer(r'<w:p(?:\s[^>]*)?>.*?</w:p>', xml, flags=re.S))
    target = None
    for match in paragraphs:
        p = ET.fromstring('<root xmlns:w="'+W+'">'+match.group()+'</root>')
        text = ''.join(t.text or '' for t in p.iter('{'+W+'}t'))
        if text == 'DAFTAR PUSTAKA':
            target = match.start()
            break
    if target is None:
        raise ValueError('Reference heading not found; refusing to alter an unexpected draft')
    xml = xml[:target] + new_body() + xml[target:]
    ET.fromstring(xml)
    files['word/document.xml'] = xml.encode('utf-8')
    rels = files['word/_rels/document.xml.rels'].decode('utf-8')
    for i, name in enumerate(NAMES, 1):
        rels = rels.replace('</Relationships>', f'<Relationship Id="rIdFigure{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
        files['word/media/'+name] = (ROOT/'figures'/name).read_bytes()
    files['word/_rels/document.xml.rels'] = rels.encode('utf-8')
    types = files['[Content_Types].xml'].decode('utf-8')
    if 'Extension="png"' not in types:
        types = types.replace('</Types>', '<Default Extension="png" ContentType="image/png"/></Types>')
    files['[Content_Types].xml'] = types.encode('utf-8')
    # Improve bibliography readability while retaining the authors' reference text.
    styles = files['word/styles.xml'].decode('utf-8')
    styles = re.sub(r'(<w:style[^>]*w:styleId="ReferenceEntry".*?</w:style>)',
                    lambda m: re.sub(r'<w:sz w:val="15"/>', '<w:sz w:val="18"/>', m.group()), styles, flags=re.S)
    styles = re.sub(r'(<w:style[^>]*w:styleId="Caption".*?</w:style>)',
                    lambda m: re.sub(r'<w:color[^>]*/>', '<w:color w:val="000000"/>', m.group()), styles, flags=re.S)
    files['word/styles.xml'] = styles.encode('utf-8')
    with ZipFile(DEST, 'w', ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    report = {'source':str(SOURCE.relative_to(ROOT)), 'output':str(DEST.relative_to(ROOT)),
              'figures':[{'number':i,'filename':'figures/'+name,'caption':'Gambar '+str(i)+'. '+CAPTIONS[i-1],
                          'section':'2. METODE' if i==1 else '3. HASIL DAN ANALISIS'}
                         for i,name in enumerate(NAMES,1)],
              'original_intro_and_reference_text':'Preserved',
              'bibliography_font':'9 pt in the illustrated copy', 'images':'inline; caption immediately after image; keep with next'}
    (ROOT/'docs/figure_document_map.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(DEST),'figures':len(NAMES)},ensure_ascii=False))


if __name__ == '__main__':
    main()
