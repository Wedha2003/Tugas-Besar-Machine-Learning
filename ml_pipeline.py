"""Pipeline data + model untuk prediksi harga sewa kos (sama persis dengan notebook Part 2)."""
import numpy as np, pandas as pd
from sklearn.preprocessing import OneHotEncoder, StandardScaler, MultiLabelBinarizer
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

CAT = ["region", "kecamatan", "tipe_kos"]
NUM = ["luas_kamar", "jumlah_fasilitas"]

# Hyperparameter terbaik hasil GridSearchCV (Part 2)
BEST_PARAMS = {
    "Random Forest": dict(n_estimators=100, max_depth=20, max_features=0.5, min_samples_leaf=1, random_state=42, n_jobs=-1),
    "Gradient Boosting": dict(n_estimators=300, learning_rate=0.1, max_depth=3, subsample=0.8, random_state=42),
}

def _luas(s):
    try:
        a = str(s).lower().replace("meter", "").replace(",", ".").split("x")
        return float(a[0]) * float(a[1])
    except Exception:
        return np.nan

def load_clean(path):
    d = pd.read_excel(path)
    d["harga"] = d["price"].str.replace(r"\D", "", regex=True).astype(float)
    d["luas_kamar"] = d["room_size"].apply(_luas)
    d["listrik_termasuk"] = d["is_electricity_included"].map({"Termasuk listrik (implied)": 1, "Tidak termasuk listrik": 0})
    d["kecamatan"] = d["location"].str.replace("Kecamatan ", "", regex=False).str.strip().str.title()
    d["fasilitas"] = d["all_facilities_bs"].fillna("").apply(lambda s: [x.strip() for x in s.split(";") if x.strip()])
    d["fasilitas"] = d["fasilitas"].apply(lambda L: [x for x in L if "meter" not in x.lower() and "listrik" not in x.lower()])
    d["jumlah_fasilitas"] = d["fasilitas"].apply(len)
    d["luas_kamar"] = d["luas_kamar"].fillna(d["luas_kamar"].median())
    d["listrik_termasuk"] = d["listrik_termasuk"].fillna(d["listrik_termasuk"].mode()[0])
    d = d.drop_duplicates(subset=["room_name", "region", "location", "room_size", "price", "tipe_kos"])
    q1, q3 = d["harga"].quantile([.25, .75]); batas = q3 + 3 * (q3 - q1)
    d = d[(d["harga"] <= batas) & (d["luas_kamar"].between(4, 60))].reset_index(drop=True)
    return d

def build_features(d):
    mlb = MultiLabelBinarizer()
    F = pd.DataFrame(mlb.fit_transform(d["fasilitas"]), columns=mlb.classes_)
    F = F.loc[:, F.mean() >= 0.05]
    labels = {"f_" + c.replace(" ", "_").replace(".", "").replace("&", "dan"): c for c in F.columns}
    freq = F.mean().to_dict()
    F.columns = list(labels.keys())
    X = pd.concat([d[["region", "kecamatan", "tipe_kos", "luas_kamar", "listrik_termasuk", "jumlah_fasilitas"]], F], axis=1)
    freq = {k: float(v) for k, v in zip(labels.keys(), freq.values())}
    return X, d["harga"], labels, freq

def make_model(name, X):
    bin_cols = [c for c in X.columns if c not in CAT + NUM]
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=10, sparse_output=False), CAT),
        ("num", StandardScaler(), NUM),
        ("bin", "passthrough", bin_cols)])
    est = RandomForestRegressor(**BEST_PARAMS[name]) if name == "Random Forest" else GradientBoostingRegressor(**BEST_PARAMS[name])
    return TransformedTargetRegressor(Pipeline([("pre", pre), ("m", est)]), func=np.log1p, inverse_func=np.expm1)
