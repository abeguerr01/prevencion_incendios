import os
import json
import joblib
import numpy as np
import pandas as pd

from lightgbm import LGBMClassifier
from catboost import CatBoostClassifier
from sklearn.metrics import roc_auc_score, average_precision_score

# =========================
# RUTAS
# =========================
DATA_PATH = "Output/Dataset/dataset_features.csv"
OUT_DIR = "Output/modelo"
os.makedirs(OUT_DIR, exist_ok=True)

LGBM_PATH = os.path.join(OUT_DIR, "modelo_incendios_lgbm.pkl")
CAT_PATH  = os.path.join(OUT_DIR, "modelo_incendios_catboost.cbm")
FEAT_PATH = os.path.join(OUT_DIR, "features_modelo.json")

MAX_DATE = "2022-12-31"
TRAIN_FRAC = 0.70
VALID_FRAC = 0.15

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

# =========================
# 3) FEATURES / TARGET
# =========================
TARGET = "inicio_incendio"
DROP_COLS = ["fecha", "nombre", "provincia", TARGET, "incendio"]  # evitar leakage

def make_Xy(d):
    X = d.drop(columns=[c for c in DROP_COLS if c in d.columns], errors="ignore")
    y = d[TARGET].astype(int)

    # solo numéricas
    X = X.select_dtypes(include=[np.number]).copy()
    return X, y

X_train, y_train = make_Xy(train)
X_valid, y_valid = make_Xy(valid)
X_test,  y_test  = make_Xy(test)

# alinear columnas
X_valid = X_valid.reindex(columns=X_train.columns, fill_value=0)
X_test  = X_test.reindex(columns=X_train.columns, fill_value=0)

# guardar features
with open(FEAT_PATH, "w", encoding="utf-8") as f:
    json.dump(list(X_train.columns), f, ensure_ascii=False, indent=2)

print("Nº features:", X_train.shape[1])

# pesos de clase (desbalanceo)
pos = int(y_train.sum())
neg = int((y_train == 0).sum())
scale_pos_weight = float(neg / max(pos, 1))
print("scale_pos_weight =", scale_pos_weight)

# =========================
# 4) LIGHTGBM
# =========================
lgbm = LGBMClassifier(
    boosting_type="gbdt",
    n_estimators=1500,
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

lgbm.fit(X_train, y_train)

pred_valid_lgbm = lgbm.predict_proba(X_valid)[:, 1]
pred_test_lgbm  = lgbm.predict_proba(X_test)[:, 1]

print("\n=== LIGHTGBM ===")
print("VALID ROC-AUC:", roc_auc_score(y_valid, pred_valid_lgbm))
print("VALID PR-AUC :", average_precision_score(y_valid, pred_valid_lgbm))
print("TEST  ROC-AUC:", roc_auc_score(y_test, pred_test_lgbm))
print("TEST  PR-AUC :", average_precision_score(y_test, pred_test_lgbm))

# guardar lgbm
joblib.dump(lgbm, LGBM_PATH)
print("✅ Guardado:", LGBM_PATH)

# =========================
# 5) CATBOOST
# =========================
# CatBoost maneja bien el desbalanceo con class_weights
class_weights = [1.0, scale_pos_weight]

cat = CatBoostClassifier(
    iterations=2000,
    learning_rate=0.03,
    depth=6,
    loss_function="Logloss",
    eval_metric="AUC",
    class_weights=class_weights,
    random_seed=42,
    verbose=200
)

cat.fit(X_train, y_train, eval_set=(X_valid, y_valid), use_best_model=True)

pred_valid_cat = cat.predict_proba(X_valid)[:, 1]
pred_test_cat  = cat.predict_proba(X_test)[:, 1]

print("\n=== CATBOOST ===")
print("VALID ROC-AUC:", roc_auc_score(y_valid, pred_valid_cat))
print("VALID PR-AUC :", average_precision_score(y_valid, pred_valid_cat))
print("TEST  ROC-AUC:", roc_auc_score(y_test, pred_test_cat))
print("TEST  PR-AUC :", average_precision_score(y_test, pred_test_cat))

# guardar cat
cat.save_model(CAT_PATH)
print("✅ Guardado:", CAT_PATH)

# =========================
# 6) ENSEMBLE (PROMEDIO)
# =========================
pred_valid_ens = 0.5 * pred_valid_lgbm + 0.5 * pred_valid_cat
pred_test_ens  = 0.5 * pred_test_lgbm  + 0.5 * pred_test_cat

print("\n=== ENSEMBLE (0.5 LGBM + 0.5 CAT) ===")
print("VALID ROC-AUC:", roc_auc_score(y_valid, pred_valid_ens))
print("VALID PR-AUC :", average_precision_score(y_valid, pred_valid_ens))
print("TEST  ROC-AUC:", roc_auc_score(y_test, pred_test_ens))
print("TEST  PR-AUC :", average_precision_score(y_test, pred_test_ens))


# =========================
# 7) BUSCAR MEJOR PESO ENSEMBLE (OPTIMIZANDO PR-AUC EN VALID)
# =========================
best_w = None
best_pr = -1

for w in np.linspace(0, 1, 21):  # 0.00, 0.05, ..., 1.00
    pred_valid_w = w * pred_valid_cat + (1 - w) * pred_valid_lgbm
    pr = average_precision_score(y_valid, pred_valid_w)
    if pr > best_pr:
        best_pr = pr
        best_w = w

print("\n=== BUSQUEDA PESO ENSEMBLE ===")
print("Mejor peso para CatBoost (valid):", best_w)
print("Mejor PR-AUC en VALID:", best_pr)

# evaluar ese peso en test
pred_test_w = best_w * pred_test_cat + (1 - best_w) * pred_test_lgbm

print("\n=== ENSEMBLE OPTIMO ===")
print("VALID PR-AUC:", average_precision_score(y_valid, best_w * pred_valid_cat + (1 - best_w) * pred_valid_lgbm))
print("TEST  PR-AUC:", average_precision_score(y_test, pred_test_w))
print("VALID ROC-AUC:", roc_auc_score(y_valid, best_w * pred_valid_cat + (1 - best_w) * pred_valid_lgbm))
print("TEST  ROC-AUC :", roc_auc_score(y_test, pred_test_w))