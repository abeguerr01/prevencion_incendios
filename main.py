#import scripts.obtenerDatosEGIF as egif
import scripts.obtenerDatosAEMET as aemet
print("---AEMET---")
import scripts.creador_prec_7 as prec7
print("---PRECIPITACION7---")
import scripts.conversion_lat_long as c_latlon
print("---LATITUD Y LONGITUD---")
import scripts.creador_incendios_v2 as civ2
print("---CREADOR DE INCENDIOS---")
import scripts.crearDataset as cDataset
print("---DATASET---")
import scripts.anadir_formulas_dataset_final as afdf
print("---DATASET FINAL---")
import scripts.entrenar_modelo_catboost as entrenarModelo
print("---CATBOOST---")
import scripts.filtrar_fecha as ff
print("---FILTRAT FECHA---")
import scripts.predictor_analizador as predictor
print("---PREDICADOR---")

def main():
    print("--- Iniciando proceso secuencial ---")

    # 1. Datos AEMET y Geolocalización
    print(" [1/8] Configurando estaciones y obteniendo datos AEMET...")
    c_latlon.crear_estaciones_v2("data/estaciones.json")
    aemet.run()
    prec7.crear_v2()

    # 2. Web incendios
    print(" [2/8] Procesando datos de incendios...")
    # egif.run() # Descomentar si es necesario
    civ2.crear_incendios_unico()

    # 3. Dataset
    print(" [3/8] Creando el Dataset base...")
    cDataset.crearDataset()

    # 4. Fórmulas
    print(" [4/8] Aplicando fórmulas al dataset final...")
    afdf.run()

    # 5. Entrenamiento
    print(" [5/8] Entrenando el modelo CatBoost...")
    # NOTA: Asegúrate de llamar a la FUNCIÓN dentro del módulo (ej. .run() o .entrenar())
    entrenarModelo.run() 

    # 6. Filtrado
    print(" [6/8] Filtrando por fecha...")
    ff.run() # Ajusta el nombre de la función interna si es distinto

    # 7. Predicción
    print(" [7/8] Ejecutando predictor analizador...")
    predictor.predecir()

    print("--- Proceso finalizado con éxito ---")

#Ejecutar
if __name__ == "__main__":
    main()