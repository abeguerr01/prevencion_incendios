fichero = "\Output\pruebas_text.json"
import json
from datetime import datetime, timedelta

fecha_str = "2025-12-31"

# Convertir string → fecha
fecha = datetime.strptime(fecha_str, "%Y-%m-%d")

# Restar 7 días
fecha_menos_7 = fecha - timedelta(days=7)

# Volver a string
resultado = fecha_menos_7.strftime("%Y-%m-%d")

#print(resultado)


def precipitaciones(indicativo, fecha, provincia):
    # "2025-01-22"
    fecha_date = datetime.strptime(fecha, "%Y-%m-%d")
    fecha_date_menos_7 = fecha_date - timedelta(days=7)
    fecha_menos_7 = fecha_date_menos_7.strftime("%Y-%m-%d")

    lista_f = fecha.split("-")
    lista_f_7 = fecha_menos_7.split("-")

    #Caso distintos ficheros
    #           (año distinto)                 
    if (lista_f[0] != lista_f_7[0]):
        #json_original_indice = 1
        #json_original_7d = 2
        fichero_a_buscar = [f"{lista_f[0]}_{provincia}_1" ,
                            f"{lista_f_7[0]}_{provincia}_2" ]
    # julio y junio
    elif (lista_f[1] == "07" and lista_f_7[1] == "06" ):
        #json_original_indice = 2
        #json_original_7d = 1
        fichero_a_buscar = [f"{lista_f[0]}_{provincia}_2" ,
                            f"{lista_f_7[0]}_{provincia}_1" ]

    #Caso mismo fichero
    else:
        if (lista_f[1] <= "6" ):
            #json_original_indice = 1
            #json_original_7d = 1
            fichero_a_buscar = [f"{lista_f[0]}_{provincia}_1"]
        else:
            #json_original_indice = 2
            #json_original_7d = 2
            fichero_a_buscar = [f"{lista_f[0]}_{provincia}_2"]            
    
    return ""



#print(precipitaciones("indicativo", "2025-07-10", "provincia"))
'''
# Abrir y leer el fichero JSON
with open("datos.json", "r", encoding="utf-8") as f:
    datos = json.load(f)


# Recorrer cada elemento e imprimir hrMax
for i, elemento in enumerate(datos, start=1):
    indicativo = elemento.get("indicativo")
    fecha = elemento.get("fecha")

    print(f"Elemento {i} - hrMax: {hr_max}")



with open(f"Output/AEMET/{anyo_str}_{provincia}_1.json", "", encoding="utf-8") as f:
    json.dump(response_1, f, ensure_ascii=False, indent=2)


elemento["prueba"] = "hola"
'''