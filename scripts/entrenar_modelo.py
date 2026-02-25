import json
import joblib
import numpy as np
import pandas as pd

from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score, average_precision_score

# =========================
# RUTAS
# =========================
DATA_PATH = "Output/Dataset/dataset_features.csv"
MODEL_PATH = "Output/modelo/modelo_incendios_lgbm.pkl"
FEATURES_PATH = "Output/modelo/features_modelo.json"

MAX_DATE = "2022-12-31"
TRAIN_FRAC = 0.70
VALID_FRAC = 0.15

REMOVE_ALL_INCEND_FEATURES = False

# =========================
# 1) CARGAR
# =========================
df = pd.read_csv(DATA_PATH, parse_dates=["fecha"])
df = df[df["fecha"] <= MAX_DATE].copy()
df = df.sort_values("fecha").reset_index(drop=True)

# =========================
# 2) SPLIT TEMPORAL
# =========================
cut1 = int(len(df) * TRAIN_FRAC)
cut2 = int(len(df) * (TRAIN_FRAC + VALID_FRAC))

train = df.iloc[:cut1].copy()
valid = df.iloc[cut1:cut2].copy()
test  = df.iloc[cut2:].copy()

# evitar solape valid/test
min_test_date = test["fecha"].min()
valid = valid[valid["fecha"] < min_test_date]

print("Rango TRAIN:", train["fecha"].min(), "->", train["fecha"].max())
print("Rango VALID:", valid["fecha"].min(), "->", valid["fecha"].max())
print("Rango TEST :", test["fecha"].min(),  "->", test["fecha"].max())

print("Train positives:", train["inicio_incendio"].mean())
print("Valid positives:", valid["inicio_incendio"].mean())
print("Test positives :", test["inicio_incendio"].mean())

if train["inicio_incendio"].sum() == 0 or valid["inicio_incendio"].sum() == 0 or test["inicio_incendio"].sum() == 0:
    raise ValueError("Alguna partición no tiene positivos. Cambia el split.")

# =========================
# 3) FEATURES / TARGET
# =========================
TARGET = "inicio_incendio"
#DROP_COLS = ["fecha", "nombre", "provincia", TARGET, "incendio"]  # 🚨 quitar incendio
#DROP_COLS = ["fecha", "nombre", "provincia", TARGET, "incendio", "dir", "racha","noches_tropicales_5d","anomalia_tmax_mes","indice_combustibilidad","racha_p90_estacion","racha_relativa_p90","viento_fuerte","x_utm","y_utm","incendios_7d_radio"]
#DROP_COLS = ["fecha", "nombre", "provincia", TARGET, "incendio"]

def make_Xy(d):
    X = d.drop(columns=[c for c in DROP_COLS if c in d.columns], errors="ignore")
    y = d[TARGET].astype(int)

    X = X.select_dtypes(include=[np.number]).copy()

    if REMOVE_ALL_INCEND_FEATURES:
        cols_inc = [c for c in X.columns if "incend" in c.lower()]
        if cols_inc:
            print("⚠️ Quitando columnas con 'incend':", cols_inc)
            X = X.drop(columns=cols_inc)

    return X, y

X_train, y_train = make_Xy(train)
X_valid, y_valid = make_Xy(valid)
X_test,  y_test  = make_Xy(test)

X_valid = X_valid.reindex(columns=X_train.columns, fill_value=0)
X_test  = X_test.reindex(columns=X_train.columns, fill_value=0)

print("Nº features:", X_train.shape[1])

with open(FEATURES_PATH, "w", encoding="utf-8") as f:
    json.dump(list(X_train.columns), f, ensure_ascii=False, indent=2)

# =========================
# 4) MODELO (SIN EARLY STOPPING)
# =========================
pos = int(y_train.sum())
neg = int((y_train == 0).sum())
scale_pos_weight = float(neg / max(pos, 1))
print("scale_pos_weight =", scale_pos_weight)

model = LGBMClassifier(
    boosting_type="gbdt",
    n_estimators=1200,        # fijo (sin early stopping)
    learning_rate=0.02,

    num_leaves=64,
    max_depth=-1,
    min_child_samples=20,

    subsample=0.8,
    colsample_bytree=0.8,
    reg_lambda=1.0,

    scale_pos_weight=scale_pos_weight,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# =========================
# 5) EVALUACIÓN
# =========================
pred_valid = model.predict_proba(X_valid)[:, 1]
pred_test  = model.predict_proba(X_test)[:, 1]

print("\n=== VALID ===")
print("ROC-AUC:", roc_auc_score(y_valid, pred_valid))
print("PR-AUC :", average_precision_score(y_valid, pred_valid))

print("\n=== TEST ===")
print("ROC-AUC:", roc_auc_score(y_test, pred_test))
print("PR-AUC :", average_precision_score(y_test, pred_test))

# =========================
# 6) GUARDAR
# =========================
joblib.dump(model, MODEL_PATH)
print(f"\n✅ Modelo guardado en: {MODEL_PATH}")
print(f"✅ Features guardadas en: {FEATURES_PATH}")

importances = pd.Series(model.feature_importances_, index=X_train.columns).sort_values(ascending=False)
print("\nTop 20 features:")
print(importances.head(20).to_string())