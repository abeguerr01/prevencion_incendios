import requests
import json
import time
from collections import defaultdict
from datetime import datetime
import math

def precipitacion_efectiva():
    """
    P(t) = P₀ * e ^ ( -k ( t - t₀ ) ) 

    Donde:

    P₀ es la precipitación inicial,
    k es una constante de decaimiento,
    t es el tiempo,
    t₀ es un tiempo de referencia. 
    """

def prec_a_float(prec):
    if prec is None:
        return 0.0
    prec = prec.strip()
    if prec.lower() == "ip" or prec == "":
        return 0.0
    return float(prec.replace(",", "."))



def añadir_prec_ultimos_3_dias(datos):
    """
    datos: lista de diccionarios (JSON de AEMET)
    Modifica la lista añadiendo el campo 'prec_ultimos_3_dias'
    """

    # Agrupar por estación
    estaciones = defaultdict(list)
    for d in datos:
        estaciones[d["indicativo"]].append(d)

    # Procesar cada estación
    for indicativo, registros in estaciones.items():
        # Ordenar por fecha
        registros.sort(key=lambda x: datetime.strptime(x["fecha"], "%Y-%m-%d"))

        # Precipitaciones ya convertidas
        precs = [prec_a_float(r.get("prec")) for r in registros]

        for i, registro in enumerate(registros):
            # Ventana de 3 días (se puede cambiar en funcion d la formula, los dias que se quieran, etc...)
            inicio = max(0, i - 2)
            lluvia_3d = sum(precs[inicio:i + 1])

            # Añadimos el nuevo campo
            registro["prec_ultimos_3_dias"] = round(lluvia_3d, 2)

    return datos


def identificadores(provincia):
    """
    provincia: "GUADALAJARA" | "TOLEDO" | "CIUDADAD REAL" | "CUENCA" | "ALBACETE" 
    """
    with open("data/estaciones.json", "r", encoding="utf-8") as f:
        estaciones = json.load(f)

    string_estaciones = ""
    for estacion in estaciones:
        if estacion.get("provincia") == provincia:
            string_estaciones +=  estacion.get("indicativo") + "," 
    return string_estaciones[:-1] # DEVUELVE UNA STRING: "4007Y,4091Y,4096Y,7066Y,7067Y,7072Y,7096B,7103Y,8175,8177A,8178D,8198Y"


def solicitud(fecha_ini, fecha_fin, id_estaciones, api):
    """
    fecha_ini: "AAAA-MM-DD"
    fecha_fin: "AAAA-MM-DD"
    id_estaciones: "identificacion1,identificacion2,...."
    """
    #CREACION DE URL
    url = "https://opendata.aemet.es/opendata/api/valores/climatologicos/diarios/datos/fechaini/"
    url += fecha_ini + "T00%3A00%3A00UTC/fechafin/" + fecha_fin + "T23%3A59%3A59UTC/estacion/" + id_estaciones

    #PONER VUESTRA API KEY
    mi_api_key = api
    querystring = {"api_key":mi_api_key}

    headers = {
        'cache-control': "no-cache"
        }

    #OBTENEMOS RESPUESTA
    response = requests.request("GET", url, headers=headers, params=querystring)
    response = response.json()

    #VOLVEMOS A HACER LA SOLICITUD EN CASO DE QUE NO HAYA SIDO EXISTOSA
    while (response["estado"] != 200):
        response = requests.request("GET", url, headers=headers, params=querystring)
        response = response.json()


    url_datos= response["datos"]

    response = requests.request("GET", url_datos, headers=headers)


    return response.json() # Devuelve cadena json

def printear(mensaje):
    print(mensaje)



####################################### INICIO EJECUCION #######################################

def run():

    #Todas las escaciones de la provincia (lo ideal es cogerlas de un fichero filtado de estaciones.json)
    provincia = "GUADALAJARA"
    id_estaciones = identificadores(provincia)

    with open("data/APIs.json", "r") as archivo:
        japi = json.load(archivo)
    api = japi["Daniel"] #Aqui podemos ajustar mas facilmente la api que queremos usar


    #Fecha de inicio
    anyo_inicio = "2015"
    anyo_actual = "2025"
    anyo = int(anyo_inicio)

    while anyo <= int(anyo_actual):
        anyo_str = str(anyo)

        enero = anyo_str + "-01-01"
        junio = anyo_str + "-06-30"
        julio = anyo_str + "-07-01"
        diciembre = anyo_str + "-12-31"


        response_1 = solicitud(enero, junio, id_estaciones, api)
        time.sleep(10)

        response_2 = solicitud(julio, diciembre, id_estaciones, api)
        time.sleep(10)

        response_1 = añadir_prec_ultimos_3_dias(response_1)
        response_2 = añadir_prec_ultimos_3_dias(response_2)

        with open(f"Output/AEMET/{anyo_str}_{provincia}_1.json", "w", encoding="utf-8") as f:
            json.dump(response_1, f, ensure_ascii=False, indent=2)

        with open(f"Output/AEMET/{anyo_str}_{provincia}_2.json", "w", encoding="utf-8") as f:
            json.dump(response_2, f, ensure_ascii=False, indent=2)

        anyo += 1