# Prediksi Harga Sewa Kos di Jabodetabek (Random Forest Regression, Berbasis Web)

Tugas Besar Machine Learning – Part 3
Wedha Tama Putra (NPM 202343501526) – Teknik Informatika, Universitas Indraprasta PGRI

Aplikasi web untuk memprediksi harga sewa kos per bulan di Jabodetabek berdasarkan wilayah, kecamatan,
tipe kos, luas kamar, listrik, dan fasilitas. Model dilatih dari data listing Mamikos
(`data/Mamikos_Jabodetabek_Data.xlsx`, 2.485 data) dan sudah disertakan di folder `model/`.

| Model | R² uji | MAE | RMSE | MAPE |
|---|---|---|---|---|
| Random Forest | 0,800 | Rp232.897 | Rp328.008 | 15,1% |
| Gradient Boosting | 0,820 | Rp226.667 | Rp311.682 | 14,7% |

## Cara menjalankan
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000
atau buka https://tugas-besar-machine-learning.vercel.app/

## Struktur folder
```
app.py                 # server Flask + endpoint /api/meta dan /api/predict
ml_pipeline.py         # preprocessing & definisi model (sama dengan notebook Part 2)
train_model.py         # melatih ulang model -> model/model_harga_kos.joblib
model/                 # file model (sudah masuk source code)
data/                  # dataset Mamikos
templates/index.html   # tampilan (Vue.js)
public/static/         # css, js, Vue.js (di public/ supaya bisa di-hosting di Vercel)
vercel.json            # pengaturan deploy Vercel
buat_laporan.py        # membuat PDF laporan Part 3 dari screenshot
```

## Catatan versi scikit-learn
File model hanya bisa dimuat oleh versi scikit-learn yang sama dengan saat model disimpan (`1.9.1`).
Kalau muncul error saat memuat model, jalankan `python train_model.py` untuk membuat ulang file model
dengan versi di komputermu. Kalau memakai model hasil download dari Google Colab, samakan versi
scikit-learn di `requirements.txt` dengan versi yang dicetak sel download di Colab.

## Upload ke GitHub
```bash
git init
git add .
git commit -m "Aplikasi prediksi harga sewa kos Jabodetabek"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPO.git
git push -u origin main
```
