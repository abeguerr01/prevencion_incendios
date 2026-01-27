#!/bin/bash

# Colores para que se vea mejor la terminal
VERDE='\033[0;32m'
ROJO='\033[0;31m'
NC='\033[0m' # Sin color

echo -e "${VERDE}====================================================${NC}"
echo -e "   Instalador de Dependencias Python para Linux"
echo -e "${VERDE}====================================================${NC}"

# 1. Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo -e "${ROJO}[ERROR] Python3 no está instalado.${NC}"
    exit 1
fi

# 2. Verificar si el archivo requirements.txt existe
if [ ! -f "requirements.txt" ]; then
    echo -e "${ROJO}[ERROR] No se encontró requirements.txt en esta carpeta.${NC}"
    exit 1
fi

# 3. Actualizar pip
echo -e "\n[+] Actualizando pip..."
python3 -m pip install --upgrade pip

# 4. Instalar dependencias
echo -e "[+] Instalando librerías desde requirements.txt..."
if python3 -m pip install -r requirements.txt; then
    echo -e "\n${VERDE}[ÉXITO] Todas las librerías se instalaron correctamente.${NC}"
else
    echo -e "\n${ROJO}[!] Hubo errores durante la instalación.${NC}"
    exit 1
fi