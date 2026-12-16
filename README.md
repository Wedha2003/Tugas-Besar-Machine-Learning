# KosKira 🏠

**Estimasi harga sewa kos bulanan di Jabodetabek** — Tugas Besar Machine Learning  
Wedha Tama Putra · 202343501526 · Teknik Informatika, Universitas Indraprasta PGRI

KosKira membantu pengguna memperoleh gambaran harga kos berdasarkan lokasi, tipe dan luas kamar, listrik, serta fasilitas. Aplikasi menggunakan dua model regresi, **Random Forest** dan **Gradient Boosting**, yang dapat dipilih pengguna melalui antarmuka web.

**Demo:** https://tugas-besar-machine-learning.vercel.app/  
**Notebook Colab:** https://colab.research.google.com/drive/1nX3CXK9PEzQz0bfp6PO30McTUIqe5AWA

> Hasil aplikasi merupakan **perkiraan berdasarkan data historis**, bukan harga resmi atau jaminan harga kos yang tersedia saat ini.

## Ringkasan

| Aspek | Keterangan |
|---|---|
| Masalah | Regresi harga sewa kos per bulan dalam rupiah |
| Data | Listing Mamikos Jabodetabek di `data/Mamikos_Jabodetabek_Data.xlsx` |
| Data setelah preprocessing | 2.302 baris pada model yang disertakan |
| Cakupan | Wilayah Jakarta, Bogor, Depok, Tangerang, Tangerang Selatan, dan Bekasi yang tersedia dalam data |
| Fitur | Wilayah, kecamatan, tipe kos, luas kamar, listrik, jumlah fasilitas, dan fasilitas terpilih |
| Algoritma | Random Forest Regression dan Gradient Boosting Regression |
| Evaluasi | Pembagian latih/uji 80:20; R², MAE, RMSE, dan MAPE |
| Model deployment | Kedua model disimpan bersama metadata dalam `model/model_harga_kos.joblib` |
| Web app | Flask + Vue.js; inferensi dilakukan di server melalui API |

## Fitur aplikasi

- Form lokasi, kecamatan, tipe kos, dan luas kamar dari **4 sampai 60 m²**.
- Pilihan listrik termasuk dan fasilitas, dilengkapi pencarian fasilitas.
- Pilihan model Random Forest atau Gradient Boosting.
- Estimasi harga per bulan, kisaran berbasis MAE, dan median harga berdasarkan wilayah.
- Halaman penjelasan algoritma dan perbandingan performa pada data uji.
- Tampilan responsif untuk desktop dan perangkat seluler.

## Struktur repositori

```text
Tugas-Besar-Machine-Learning/
├── app.py                         # Flask: halaman dan endpoint API
├── ml_pipeline.py                 # preprocessing dan definisi pipeline model
├── train_model.py                 # pelatihan dan penyimpanan model
├── buat_laporan.py                # pembuatan laporan PDF
├── requirements.txt               # dependensi Python
├── vercel.json                    # konfigurasi fungsi Vercel
├── data/
│   └── Mamikos_Jabodetabek_Data.xlsx
├── model/
│   └── model_harga_kos.joblib     # model dan metadata untuk aplikasi
├── templates/
│   └── index.html                 # antarmuka aplikasi
└── public/static/
    ├── css/style.css
    ├── js/app.js                  # interaksi Vue dan pemanggilan API
    ├── js/vue.global.prod.js      # Vue yang disertakan secara lokal
    └── images/                    # logo dan gambar antarmuka
```

## Alur implementasi

```text
Data listing Mamikos (Excel)
           │
           ▼
Preprocessing dan pembentukan fitur
           │
           ▼
Pembagian data 80:20 → pelatihan dua model → evaluasi data uji
           │
           ▼
model/model_harga_kos.joblib
           │
           ▼
Flask API ← input pengguna dari antarmuka Vue.js
           │
           ▼
Estimasi harga bulanan + kisaran berbasis MAE + median wilayah
```

## Data dan preprocessing

Dataset mentah di repositori berisi **2.485 baris**; model yang disertakan mencatat **2.302 baris setelah preprocessing**. Kode preprocessing dapat dilihat di `ml_pipeline.py`:

1. Mengubah harga dan ukuran kamar menjadi nilai numerik serta menormalkan nama kecamatan.
2. Memisahkan daftar fasilitas dan mengisi nilai luas atau listrik yang kosong menggunakan median atau modus.
3. Menghapus duplikat berdasarkan identitas dan atribut listing tertentu.
4. Menyaring harga ekstrem dengan batas atas `Q3 + 3 × IQR` dan mempertahankan luas kamar 4–60 m².
5. Membentuk fitur indikator untuk fasilitas yang muncul pada setidaknya 5% data yang telah dibersihkan. Bundle yang disertakan memuat 46 fasilitas tersebut.
6. Membagi data latih dan uji sebesar 80:20 dengan `random_state=42`.

Di dalam pipeline model, fitur kategori di-*one-hot encode*, fitur numerik distandardisasi, dan fitur biner diteruskan. Target harga ditransformasi menggunakan `log1p` dan hasil prediksi dikembalikan ke rupiah dengan `expm1`.

**Catatan evaluasi:** pembersihan, imputasi awal, dan pemilihan fasilitas dilakukan sebelum pembagian data pada skrip saat ini. Hal ini dapat menyebabkan informasi dari data uji memengaruhi preprocessing; hasil evaluasi sebaiknya ditafsirkan dengan keterbatasan tersebut.

## Model dan performa

Kedua model mempelajari hubungan antara atribut kos dan harga sewa:

- **Random Forest** menggabungkan prediksi banyak pohon keputusan dan mengambil rata-ratanya.
- **Gradient Boosting** membangun pohon secara bertahap untuk memperbaiki kesalahan prediksi sebelumnya.

Hasil berikut berasal dari metadata model yang disertakan, dievaluasi pada data uji:

| Model | R² | MAE | RMSE | MAPE |
|---|---:|---:|---:|---:|
| Random Forest | 0,800 | Rp232.897 | Rp328.008 | 15,1% |
| Gradient Boosting | 0,820 | Rp226.667 | Rp311.682 | 14,7% |

**R²** mengukur kecocokan prediksi terhadap variasi harga; **MAE** dan **RMSE** mengukur kesalahan dalam rupiah; **MAPE** menunjukkan rata-rata kesalahan persentase. Hasil dapat berubah apabila model dilatih ulang dengan data atau versi dependensi yang berbeda.

Parameter model yang ditentukan di `ml_pipeline.py`:

| Parameter | Random Forest | Gradient Boosting |
|---|---:|---:|
| `n_estimators` | 100 | 300 |
| `max_depth` | 20 | 3 |
| `max_features` | 0,5 | Bawaan scikit-learn |
| `min_samples_leaf` | 1 | Bawaan scikit-learn |
| `learning_rate` | — | 0,1 |
| `subsample` | — | 0,8 |
| `random_state` | 42 | 42 |

## Cara membaca hasil

- **Estimasi harga:** hasil prediksi model untuk kombinasi input yang dipilih, ditampilkan dalam rupiah per bulan.
- **Kisaran estimasi:** prediksi dikurangi dan ditambah MAE model pada data uji; batas bawah tidak kurang dari nol. Ini adalah panduan kasar, **bukan interval prediksi statistik atau jaminan harga**.
- **Median wilayah:** nilai tengah harga listing pada wilayah terkait dalam data yang digunakan, sebagai pembanding; bukan harga pasar real-time.

Angka rupiah di antarmuka dibulatkan ke ribuan terdekat. Perbedaan kondisi kamar, lokasi spesifik, waktu pengambilan data, dan kebijakan pemilik dapat menyebabkan harga sebenarnya berbeda.

## Menjalankan secara lokal

Prasyarat: Python, `pip`, dan dependensi dalam `requirements.txt`.

```bash
# Dari root repositori
python -m venv .venv
```

Aktifkan lingkungan virtual:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Instal dependensi dan jalankan aplikasi:

```bash
pip install -r requirements.txt
python app.py
```

Buka **http://127.0.0.1:5000** di browser. Aplikasi memerlukan file model di `model/model_harga_kos.joblib` saat dijalankan; model disertakan di repositori.

## Melatih ulang atau mengganti model

Untuk melatih kembali kedua model dari dataset lokal:

```bash
python train_model.py
```

Skrip membaca file Excel, melatih kedua model, mencetak metrik, dan **menimpa** `model/model_harga_kos.joblib` dengan bundle baru. Bundle memuat model, kolom fitur, fasilitas, metrik, wilayah, median wilayah, dan metadata lainnya yang diperlukan aplikasi.

Model yang disertakan disimpan dengan **scikit-learn 1.9.1**, sesuai versi yang dipatok di `requirements.txt`. Untuk model dari lingkungan lain, samakan versi scikit-learn antara saat menyimpan dan memuat, atau latih ulang di lingkungan yang akan digunakan. Pastikan model, metrik, dan data yang dilaporkan berasal dari proses pelatihan yang sama.

## API

| Endpoint | Metode | Keterangan |
|---|---|---|
| `/` | GET | Menampilkan aplikasi web |
| `/api/meta` | GET | Mengambil pilihan wilayah, tipe, fasilitas, model, dan metrik |
| `/api/predict` | POST | Menghitung estimasi berdasarkan data kos |

Contoh body JSON untuk `/api/predict`:

```json
{
  "region": "Depok",
  "kecamatan": "Sawangan",
  "tipe_kos": "Kos Campur",
  "luas_kamar": 9,
  "listrik": true,
  "fasilitas": [],
  "model": "Random Forest"
}
```

Nilai wilayah, tipe kos, model, dan kunci fasilitas mengikuti respons `/api/meta`. Respons prediksi mencakup `prediksi`, `prediksi_rp`, `bawah_rp`, `atas_rp`, `median_wilayah_rp`, dan `model`. Input tidak valid menghasilkan respons HTTP 400.

## Deployment di Vercel

1. Hubungkan repository GitHub ini ke Vercel dan import sebagai proyek.
2. Gunakan root repository sebagai direktori proyek; `app.py`, `requirements.txt`, `templates/`, `model/`, dan `vercel.json` diperlukan untuk deployment.
3. Deploy dan periksa log build serta status deployment di dashboard Vercel.
4. Jika integrasi GitHub aktif, push ke branch produksi yang dikonfigurasi di Vercel biasanya memicu deployment produksi baru. Pull Request dapat menghasilkan preview deployment.

File statis berada di `public/static/`; konfigurasi fungsi pada `vercel.json` mengecualikan dataset mentah dan file statis dari bundle fungsi. Pastikan versi dependensi dan file model sesuai jika terjadi kegagalan saat memuat aplikasi.

## Keterbatasan

- Dataset berasal dari listing Mamikos yang tersedia di repositori, bukan data harga real-time atau seluruh kos di Jabodetabek.
- Akurasi dapat berbeda menurut wilayah, fasilitas, dan karakteristik listing yang jarang muncul dalam data.
- Kecamatan di luar data yang dikenal model tetap dapat diisi; kategori yang tidak dikenal diabaikan oleh encoder, sehingga hasilnya perlu ditafsirkan dengan hati-hati.
- Kisaran berbasis MAE bukan jaminan harga. Lakukan riset dan verifikasi langsung sebelum mengambil keputusan.
- Tahapan preprocessing tertentu dilakukan sebelum pemisahan data latih dan uji, sebagaimana dijelaskan di atas.

## Teknologi

- **Pengolahan data dan machine learning:** Python, pandas, NumPy, scikit-learn, joblib, dan openpyxl.
- **Web:** Flask, Vue.js, HTML, dan CSS.
- **Deployment:** Vercel.

## Penulis

**Wedha Tama Putra** — NPM 202343501526  
Teknik Informatika, Universitas Indraprasta PGRI.
