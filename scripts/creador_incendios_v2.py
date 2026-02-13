import pandas as pd
import json
import math

def cargar_estaciones(ruta_json: str):
    with open(ruta_json, "r", encoding="utf-8") as f:
        estaciones = json.load(f)

    # Nos quedamos solo con estaciones con UTM válido
    estaciones_ok = []
    for e in estaciones:
        x = e.get("x_utm")
        y = e.get("y_utm")
        if x is None or y is None:
            continue
        try:
            e["x_utm"] = float(x)
            e["y_utm"] = float(y)
            estaciones_ok.append(e)
        except Exception:
            continue

    if not estaciones_ok:
        raise ValueError("No se encontraron estaciones con x_utm/y_utm válidos en el JSON.")
    return estaciones_ok


def estacion_mas_cercana(x: float, y: float, estaciones):
    min_dist = float("inf")
    mejor = None

    for e in estaciones:
        dx = e["x_utm"] - x
        dy = e["y_utm"] - y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist < min_dist:
            min_dist = dist
            mejor = e

    return mejor, min_dist


def añadir_estacion_mas_cercana_excel(
    ruta_excel_in: str,
    ruta_estaciones_json: str,
    ruta_excel_out: str,
    col_x: str = "CoordenadaX",
    col_y: str = "CoordenadaY",
):
    # Cargar excel y estaciones
    df = pd.read_excel(ruta_excel_in)
    estaciones = cargar_estaciones(ruta_estaciones_json) # estaciones = estaciones_v2.json

    # Comprobar columnas
    if col_x not in df.columns or col_y not in df.columns:
        raise ValueError(
            f"El Excel no tiene las columnas esperadas '{col_x}' y '{col_y}'. "
            f"Columnas disponibles: {list(df.columns)}"
        )

    estaciones_nombre = []
    estaciones_indicativo = []
    distancias_m = []

    # Calcular estación más cercana por fila
    for i, fila in df.iterrows():
        try:
            x = float(fila[col_x])
            y = float(fila[col_y])
        except Exception:
            estaciones_nombre.append(None)
            estaciones_indicativo.append(None)
            distancias_m.append(None)
            continue

        est, dist = estacion_mas_cercana(x, y, estaciones)
        estaciones_nombre.append(est.get("nombre"))
        estaciones_indicativo.append(est.get("indicativo"))
        distancias_m.append(round(dist, 1))  # metros

    # Añadir columnas nuevas
    df["estacion_mas_cercana"] = estaciones_nombre
    df["indicativo_estacion"] = estaciones_indicativo
    df["distancia_estacion_m"] = distancias_m

    # Guardar
    df.to_excel(ruta_excel_out, index=False)
    #print(f"✔ Guardado: {ruta_excel_out}")


def crear_incendios_v2(anyo_inicio: int, anyo_fin: int):
    """
    Genera los ficheros de incendios enriquecidos con estación más cercana
    para un rango de años (inclusive).
    """

    # Genera la lista de años automáticamente
    anyos = range(anyo_inicio, anyo_fin + 1)

    for anyo in anyos:
        print(f"Procesando año {anyo}...")

        añadir_estacion_mas_cercana_excel(
            ruta_excel_in=f"data/incendios/{anyo}_incendios.xlsx",
            ruta_estaciones_json="data/estaciones_v2.json",
            ruta_excel_out=f"data/incendios/{anyo}_incendios_v2.xlsx",
            col_x="CoordenadaX",
            col_y="CoordenadaY",
        )

    print("Proceso terminado para todos los años.")


crear_incendios_v2(2015, 2025)
