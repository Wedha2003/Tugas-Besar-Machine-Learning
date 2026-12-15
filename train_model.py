"""Melatih ulang model dan menyimpannya ke model/model_harga_kos.joblib.
Jalankan:  python train_model.py
Hasil file ini sama formatnya dengan file yang dibuat sel 'Simpan & Download Model' di notebook Colab."""
import joblib, sklearn
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, mean_absolute_percentage_error
from ml_pipeline import load_clean, build_features, make_model

d = load_clean("data/Mamikos_Jabodetabek_Data.xlsx")
X, y, labels, freq = build_features(d)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

models, metrics = {}, {}
for name in ["Random Forest", "Gradient Boosting"]:
    m = make_model(name, X).fit(X_train, y_train); p = m.predict(X_test)
    models[name] = m
    metrics[name] = dict(MAE=float(mean_absolute_error(y_test, p)), RMSE=float(np.sqrt(mean_squared_error(y_test, p))),
                         R2=float(r2_score(y_test, p)), MAPE=float(mean_absolute_percentage_error(y_test, p) * 100))
    print(name, {k: round(v, 3) for k, v in metrics[name].items()})

bundle = dict(
    models=models, columns=list(X.columns), facilities=labels, facility_freq=freq, metrics=metrics,
    regions=sorted(d["region"].unique()), tipe_kos=sorted(d["tipe_kos"].unique()),
    kecamatan_by_region={r: sorted(g["kecamatan"].unique()) for r, g in d.groupby("region")},
    median_by_region={r: float(v) for r, v in d.groupby("region")["harga"].median().items()},
    n_data=int(len(d)), sklearn_version=sklearn.__version__)
joblib.dump(bundle, "model/model_harga_kos.joblib", compress=3)
print("Tersimpan: model/model_harga_kos.joblib | scikit-learn", sklearn.__version__)
