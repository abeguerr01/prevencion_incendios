import pandas as pd
import argparse

def procesar_csv(archivo_entrada, salida_limpio, salida_incendios):

    # Leer CSV
    df = pd.read_csv(archivo_entrada)

    # --------- 1. Crear CSV limpio (sin columnas incendio) ----------
    columnas_a_eliminar = ["incendio", "inicio_incendio"]
    df_limpio = df.drop(columns=columnas_a_eliminar, errors="ignore")

    df_limpio.to_csv(salida_limpio, index=False)
    print(f"CSV limpio guardado en: {salida_limpio}")

    # --------- 2. Crear CSV solo incendios ----------
    df_incendios = df[df["incendio"] == 1][["fecha", "estacion"]]

    df_incendios.to_csv(salida_incendios, index=False)
    print(f"CSV incendios guardado en: {salida_incendios}")

    # Info útil
    print("\nResumen:")
    print(f"Total registros: {len(df)}")
    print(f"Días con incendio: {len(df_incendios)}")



archivo_entrada = "Output/Dataset/dataset_filtrado.csv"
salida_limpio = "Output/Dataset/dataset_test_sin_info.csv"
salida_incendio = "Output/Dataset/incendios_test.csv"

procesar_csv(archivo_entrada, salida_limpio, salida_incendio)