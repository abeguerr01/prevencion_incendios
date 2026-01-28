import json

def identificador(provincia):
    with open("estaciones.json", "r", encoding="utf-8") as f:
        estaciones = json.load(f)

    string_estaciones = ""
    for estacion in estaciones:
        if estacion.get("provincia") == provincia:
            string_estaciones +=  estacion.get("indicativo") + "," 
    return string_estaciones[:-1]
