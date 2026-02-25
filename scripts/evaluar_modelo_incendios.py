import pandas as pd
import numpy as np
import json
from catboost import CatBoostClassifier

# Columnas que nunca entran al modelo (mismas que en entrenamiento)
DROP_COLS = ["fecha", "nombre", "provincia", "inicio_incendio", "incendio"]

def preparar_features(df, features_path):
    # cargar lista exacta de columnas usadas por el modelo
    with open(features_path, "r", encoding="utf-8") as f:
        features = json.load(f)

    # quitar columnas no válidas
    X = df.drop(columns=[c for c in DROP_COLS if c in df.columns], errors="ignore")

    # solo numéricas
    X = X.select_dtypes(include=[np.number]).copy()

    # eliminar columnas relacionadas con incendios (anti-leakage)
    cols_inc = [c for c in X.columns if "incend" in c.lower()]
    X = X.drop(columns=cols_inc, errors="ignore")

    # reordenar EXACTAMENTE como entrenado
    X = X.reindex(columns=features, fill_value=0)

    return X

def evaluar(dataset, modelo_path, features_path, salida, threshold):
    # cargar datos
    df = pd.read_csv(dataset, parse_dates=["fecha"])

    # cargar modelo
    model = CatBoostClassifier()
    model.load_model(modelo_path)

    # preparar X
    X = preparar_features(df, features_path)

    # probabilidades
    prob = model.predict_proba(X)[:, 1]

    # predicción binaria
    pred = (prob >= threshold).astype(int)

    # verdad real
    if "inicio_incendio" not in df.columns:
        raise ValueError("El dataset no contiene la columna 'inicio_incendio' (target real).")
    y_real = df["inicio_incendio"].astype(int)

    # dataframe resultado
    resultado = pd.DataFrame({
        "fecha": df["fecha"].dt.strftime("%Y-%m-%d"),
        "estacion": df["estacion"],
        "hubo_incendio": y_real,
        "prediccion_modelo": pred,
        "porcentaje_dado_modelo": prob,
        "acierta_modelo": (pred == y_real).astype(int)
    })

    resultado.to_csv(salida, index=False)

    # =======================
    # MÉTRICAS (lo que pedías)
    # =======================
    TP = ((pred == 1) & (y_real == 1)).sum()
    TN = ((pred == 0) & (y_real == 0)).sum()
    FP = ((pred == 1) & (y_real == 0)).sum()
    FN = ((pred == 0) & (y_real == 1)).sum()

    total = len(y_real)
    accuracy = (TP + TN) / total * 100

    # % de veces que acierta cuando hay incendio (RECALL)
    recall_incendio = TP / (TP + FN) * 100 if (TP + FN) > 0 else 0.0

    # % de veces que falla cuando no hay incendio (False Positive Rate)
    falla_sin_incendio = FP / (FP + TN) * 100 if (FP + TN) > 0 else 0.0

    # Extra útil: precisión cuando predice incendio
    precision_incendio = TP / (TP + FP) * 100 if (TP + FP) > 0 else 0.0

    print("\n========== RESULTADOS ==========")
    print(f"Threshold: {threshold}")
    print(f"Accuracy global: {accuracy:.2f}%")

    print("\n--- Lo que pedías ---")
    print(f"% acierta cuando hay incendio (RECALL): {recall_incendio:.2f}%")
    print(f"% falla cuando NO hay incendio (FPR): {falla_sin_incendio:.2f}%")

    print("\n--- Extra (recomendado) ---")
    print(f"Fiabilidad cuando alerta (PRECISION): {precision_incendio:.2f}%")

    print("\n--- Matriz de confusión ---")
    print(f"TP (detecta incendio): {TP}")
    print(f"FN (no detecta incendio): {FN}")
    print(f"FP (falsa alarma): {FP}")
    print(f"TN (acierto sin incendio): {TN}")

    print(f"\nArchivo generado: {salida}")

if __name__ == "__main__":
    dataset = "Output/Dataset/dataset_filtrado.csv"
    modelo = "Output/modelo/modelo_incendios_catboost.cbm"
    features = "Output/modelo/features_modelo.json"
    salida = "Output/resultados/test1.csv"
    threshold = 0.4

    evaluar(dataset, modelo, features, salida, threshold)