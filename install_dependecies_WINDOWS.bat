@echo off
title Instalador de Dependencias Python
setlocal enabledelayedexpansion

:: 1. Verificar si Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python no esta instalado o no se encuentra en el PATH.
    pause
    exit /b
)

:: 2. Verificar si el archivo requirements.txt existe
if not exist requirements.txt (
    echo [ERROR] No se encontro el archivo requirements.txt en esta carpeta.
    pause
    exit /b
)

echo ====================================================
echo   Iniciando instalacion de dependencias...
echo ====================================================

:: 3. Opcional: Actualizar pip para evitar problemas de compatibilidad
echo [+] Actualizando pip...
python -m pip install --upgrade pip

:: 4. Ejecutar la instalacion
echo [+] Instalando librerias desde requirements.txt...
pip install -r requirements.txt

if %errorlevel% equ 0 (
    echo.
    echo ====================================================
    echo   [EXITO] Todas las librerias se instalaron bien.
    echo ====================================================
) else (
    echo.
    echo [!] Hubo algunos errores durante la instalacion.
)

pause