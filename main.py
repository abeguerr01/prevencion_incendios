import scripts.obtenerDatosEGIF as egif
import scripts.obtenerDatosAEMET as aemet
import scripts.creador_prec_7 as prec7
import scripts.conversion_lat_long as c_latlon

import scripts.creador_incendios_v2 as civ2

import scripts.crearDataset as cDataset

import scripts.anadir_formulas_dataset_final as afdf

import scripts.entrenar_modelo_catboost as entrenarModelo
import scripts.predictor_analizador as predictor

#Datos AEMET
aemet.run()
prec7.crear_v2()
c_latlon.crear_estaciones_v2()

#Crear incendios
civ2.crear_incendios_unico()

#Dataset
cDataset.crearDataset()

#Formulas
afdf.run()

entrenarModelo()
predictor.predecir()