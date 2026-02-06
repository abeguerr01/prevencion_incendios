import requests
import json
import time
from collections import defaultdict
from datetime import datetime
import math



def prec_a_float(prec):
    if prec is None:
        return 0.0
    prec = prec.strip()
    if prec.lower() == "ip" or prec == "":
        return 0.0
    return float(prec.replace(",", "."))


def añadir_prec_efectiva_7_dias(datos, alpha=0.4):
    """
    Calcula la precipitación efectiva de los últimos 7 días para cada registro de cada estación.

    Parámetros:
    - datos: lista de diccionarios con los datos de AEMET (cada diccionario = un día de una estación)
    - alpha: coeficiente de decaimiento exponencial (default=0.4)

    Añade un nuevo campo 'prec_efectiva_7_dias' a cada registro y devuelve la lista modificada.
    """

    # Creamos un diccionario donde cada clave es el identificador de la estación
    # y cada valor es una lista de sus registros diarios
    estaciones = defaultdict(list)
    for d in datos:
        estaciones[d["indicativo"]].append(d)

    # Procesamos cada estación por separado
    for indicativo, registros in estaciones.items():
        # Ordenamos los registros de la estación por fecha ascendente
        registros.sort(key=lambda x: datetime.strptime(x["fecha"], "%Y-%m-%d"))

        # Convertimos las precipitaciones a float, usando la función que maneja "IP", comas, etc.
        precs = [prec_a_float(r.get("prec")) for r in registros]

        # Calculamos la precipitación efectiva para cada día
        for i, registro in enumerate(registros):
            # Definimos el inicio de la ventana de 7 días
            # max(0, i-6) evita índices negativos al inicio de los registros
            inicio = max(0, i - 6)

            # Inicializamos la variable que acumulará la precipitación efectiva
            prec_efectiva = 0.0

            # Recorremos los días de la ventana de 7 días (día actual + 6 anteriores como máximo)
            for j in range(inicio, i + 1):
                # n = número de días hacia atrás respecto al día actual
                n = i - j
                # Aplicamos el decaimiento exponencial a cada precipitación y sumamos
                # Cuanto más antiguo es el día, menor peso tiene
                prec_efectiva += precs[j] * math.exp(-alpha * n)

            # Guardamos el resultado redondeado a 2 decimales en el diccionario
            registro["prec_efectiva_7_dias"] = round(prec_efectiva, 2)

    # Devolvemos la lista original modificada con el nuevo campo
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

def start():

    #Todas las escaciones de la provincia (lo ideal es cogerlas de un fichero filtado de estaciones.json)
    provincia = "GUADALAJARA"
    id_estaciones = identificadores(provincia)

    with open("data/APIs.json", "r") as archivo:
        japi = json.load(archivo)
    api = japi["Alejandro"] #Aqui podemos ajustar mas facilmente la api que queremos usar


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

        response_1 = añadir_prec_efectiva_7_dias(response_1)
        response_2 = añadir_prec_efectiva_7_dias(response_2)

        with open(f"Output/AEMET/{anyo_str}_{provincia}_1.json", "w", encoding="utf-8") as f:
            json.dump(response_1, f, ensure_ascii=False, indent=2)

        with open(f"Output/AEMET/{anyo_str}_{provincia}_2.json", "w", encoding="utf-8") as f:
            json.dump(response_2, f, ensure_ascii=False, indent=2)

        anyo += 1