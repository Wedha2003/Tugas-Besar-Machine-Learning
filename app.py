"""Aplikasi web prediksi harga sewa kos Jabodetabek (Flask + Vue.js).
Jalankan:  python app.py   lalu buka http://127.0.0.1:5000"""
import os, joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE, "model", "model_harga_kos.joblib")
app = Flask(__name__, static_folder="public/static", static_url_path="/static")  # static ada di public/ agar kompatibel dengan Vercel

try:
    BUNDLE = joblib.load(MODEL_PATH)   # model sudah ikut di dalam source code (folder model/)
except Exception as e:                  # biasanya karena versi scikit-learn berbeda
    raise SystemExit(f"Gagal memuat model: {e}\nJalankan dulu:  python train_model.py")

MODELS, COLUMNS = BUNDLE["models"], BUNDLE["columns"]
FAC = BUNDLE["facilities"]              # {"f_AC": "AC", ...}

def rupiah(x):
    return "Rp" + f"{int(round(x, -3)):,}".replace(",", ".")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/meta")
def meta():
    fac = sorted(FAC.items(), key=lambda kv: -BUNDLE["facility_freq"][kv[0]])
    return jsonify(regions=BUNDLE["regions"], tipe_kos=BUNDLE["tipe_kos"],
                   kecamatan_by_region=BUNDLE["kecamatan_by_region"],
                   facilities=[{"key": k, "label": v} for k, v in fac],
                   metrics=BUNDLE["metrics"], n_data=BUNDLE["n_data"],
                   models=list(MODELS.keys()))

@app.route("/api/predict", methods=["POST"])
def predict():
    j = request.get_json(silent=True) or {}
    try:
        region, tipe = j["region"], j["tipe_kos"]
        luas = float(j["luas_kamar"])
        model_name = j.get("model", "Random Forest")
        if region not in BUNDLE["regions"] or tipe not in BUNDLE["tipe_kos"] or model_name not in MODELS:
            raise ValueError("Pilihan tidak valid.")
        if not 4 <= luas <= 60:
            raise ValueError("Luas kamar harus antara 4 dan 60 m².")
    except (KeyError, TypeError, ValueError) as e:
        return jsonify(error=str(e) if isinstance(e, ValueError) else "Data input belum lengkap."), 400

    chosen = set(j.get("fasilitas", [])) & set(FAC)
    row = {c: 0 for c in COLUMNS}
    row.update(region=region, kecamatan=(j.get("kecamatan") or "").strip().title(), tipe_kos=tipe,
               luas_kamar=luas, listrik_termasuk=1 if j.get("listrik") else 0, jumlah_fasilitas=len(chosen))
    for k in chosen:
        row[k] = 1
    X = pd.DataFrame([row], columns=COLUMNS)
    price = float(MODELS[model_name].predict(X)[0])
    mae = BUNDLE["metrics"][model_name]["MAE"]
    return jsonify(prediksi=price, prediksi_rp=rupiah(price),
                   bawah_rp=rupiah(max(price - mae, 0)), atas_rp=rupiah(price + mae),
                   median_wilayah_rp=rupiah(BUNDLE["median_by_region"][region]), model=model_name)

if __name__ == "__main__":
    app.run(debug=True)
