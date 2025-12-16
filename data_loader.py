import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier


DATA_PATH = "data/DataMahasiswa_clean.csv"


def load_data():
    df = pd.read_csv(DATA_PATH)

    # Pastikan tipe data numerik
    num_cols = [
        "ipk_sem1", "ipk_sem2", "ipk_rata2",
        "kehadiran_rata2", "umur_masuk",
        "dropout", "ipk_turun"
    ]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    # Pastikan label kategori string
    cat_cols = [
        "prodi", "jenis_kelamin",
        "penerima_beasiswa", "punya_tunggakan",
        "bayaran_lancar", "status_studi"
    ]
    for c in cat_cols:
        df[c] = df[c].astype(str)

    return df


def train_models(df):
    feature_cols = [
        "ipk_sem1", "ipk_sem2", "ipk_rata2",
        "kehadiran_rata2", "umur_masuk",
        "beasiswa_bin", "tunggakan_bin", "bayar_lancar_bin"
    ]

    # encode biner
    df["beasiswa_bin"] = (df["penerima_beasiswa"] == "Ya").astype(int)
    df["tunggakan_bin"] = (df["punya_tunggakan"] == "Ya").astype(int)
    df["bayar_lancar_bin"] = (df["bayaran_lancar"] == "Ya").astype(int)

    X = df[feature_cols]

    # ===== Model Dropout =====
    y_do = df["dropout"]
    Xtr, Xte, ytr, yte = train_test_split(
        X, y_do, test_size=0.2, random_state=42, stratify=y_do
    )

    model_dropout = RandomForestClassifier(
        n_estimators=250, random_state=42, class_weight="balanced"
    )
    model_dropout.fit(Xtr, ytr)

    # ===== Model IPK Turun =====
    y_ipk = df["ipk_turun"]
    Xtr2, Xte2, ytr2, yte2 = train_test_split(
        X, y_ipk, test_size=0.2, random_state=42, stratify=y_ipk
    )

    model_ipk = RandomForestClassifier(
        n_estimators=250, random_state=42, class_weight="balanced"
    )
    model_ipk.fit(Xtr2, ytr2)

    return feature_cols, model_dropout, model_ipk
