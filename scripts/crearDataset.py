import pandas as pd
import glob
import json

def cargarArchivos():
    dfxl = pd.read_excel("data/Incendios/Incendios_v2.xlsx", sheet_name="Hoja1")

    # Obtener lista de archivos JSON
    archivos = glob.glob("ruta/*.json")

    # Leer cada archivo y almacenarlo en una lista de DataFrames
    dataframes = []
    for archivo in archivos:
        with open(archivo, 'r', encoding='utf-8') as f:
            datos = json.load(f)
        df = pd.DataFrame(datos)
        dataframes.append(df)

    # Concatenar todos los DataFrames
    dfjs = pd.concat(dataframes, ignore_index=True)
    return dfxl, dfjs

def encontrarCoincdendiaIncendio(dfxl, dfjs):
    print("hola")