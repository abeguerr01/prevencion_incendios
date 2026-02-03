import asyncio
import os
import zipfile
import json
import pandas as pd
from playwright.async_api import async_playwright

async def run():
    with open("data/config_EGIF.json", "r") as f:
        dataScrapper = json.load(f)

    anio_inicio = dataScrapper["anio_inicio"]
    anio_fin = dataScrapper["anio_fin"]
    comunidadAutonoma = dataScrapper["ComunidadAutonoma"]
    provincia = dataScrapper["Provincia"]
    municipio = dataScrapper["Municipio"]
    comarcaIsla = dataScrapper["ComarcaIsla"]

    output_dir = "Output/EGIF"
    path_zip = os.path.join(output_dir, "Xlsx.zip")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            print("Navegando al sitio...")
            await page.goto("https://servicio.mapa.gob.es/incendios/Search/Publico", wait_until="networkidle")

            # 1. Forzamos los valores directamente en el DOM y disparamos el evento de cambio
            # Esto ignora si el panel está colapsado o si el input es invisible
            print(f"Inyectando años mediante JS: {anio_inicio} - {anio_fin}")
            await page.evaluate(f"""() => {{
                const d = document.getElementById('txtNumAnioDesde');
                const h = document.getElementById('txtNumAnioHasta');
                if(d) {{ d.value = '{anio_inicio}'; d.dispatchEvent(new Event('change')); }}
                if(h) {{ h.value = '{anio_fin}'; h.dispatchEvent(new Event('change')); }}
            }}""")

            # 2. Seleccion de region
            print(f"Seleccionando datos de la region\nComunidad Autonoma = {comunidadAutonoma}\nProvincia = {provincia}\nMunicipio = {municipio}\nComarca/Isla = {comarcaIsla}")
            
            #Comunidad Autonoma
            if comunidadAutonoma and str(comunidadAutonoma).strip():
                await page.locator('input.default').nth(0).fill(comunidadAutonoma)
                await page.locator('input.default').nth(0).fill(comunidadAutonoma)
                await page.locator('input.default').nth(0).press('ArrowLeft')
                await page.locator('input.default').nth(0).press('Enter')
            print("comunidad obtenida")
            #Provincia
            if provincia and str(provincia).strip():
                await page.locator('input.default').nth(0).fill(provincia)
                await page.locator('input.default').nth(0).fill(provincia)
                await page.locator('input.default').nth(0).press('ArrowLeft')
                await page.locator('input.default').nth(0).press('Enter')
            print("provincia filtrado")

            #Municipio
            if municipio and str(municipio).strip():
                await page.locator('input.default').nth(0).fill(municipio)
                #time.sleep(1)
                await page.locator('input.default').nth(0).fill(municipio)
                await page.locator('input.default').nth(0).press('ArrowLeft')
                await page.locator('input.default').nth(0).press('Enter')
            print("municipio filtrado")

            if comarcaIsla and str(comarcaIsla).strip():
                await page.locator('input.default').nth(0).fill(comarcaIsla)
                await page.locator('input.default').nth(0).fill(comarcaIsla)
                await page.locator('input.default').nth(0).press('ArrowLeft')
                await page.locator('input.default').nth(0).press('Enter')
            print("comarca filtrado")

            # 3. Click en Buscar
            print("Ejecutando búsqueda...")
            await page.click("#btnBusqueda")
            #time.sleep(5)
            print("Esperando carga...")
            await page.wait_for_load_state("networkidle")
            await page.click("#idExportacionDatos")
            
            print("Seleccionando opcion...")
            await page.click("label[for='idTipoExportacionExcelResumen']")
            await page.wait_for_load_state("networkidle")

            print("Exportando...")
            await page.click("#btnExportarDatosFullxmlCapitulosZip")
            await page.wait_for_load_state("networkidle")

            print("Descargando...")
            async with page.expect_download() as download_info:
                await page.click("#btnDescargaXmlCapitulos")

            download = await download_info.value



            # Guardar el archivo donde quieras
            await download.save_as(path_zip) #download.suggested_filename)
            
            # 5. Descomprimir
            print("Descomprimiendo...")
            with zipfile.ZipFile(path_zip, 'r') as zip_ref:
                zip_ref.extractall(output_dir)
            print(f"Proceso finalizado. Datos en carpeta '{output_dir}'.")
            
            df = pd.read_excel("EGIFXlsx.xlsx")
            # Convertir a CSV y guardar
            df.to_csv("archivo.csv", index=False, encoding="utf-8")

            # Convertir a JSON y guardar
            json_data = df.to_json(orient='records', indent=4, ensure_ascii=False)
            with open("archivo.json", "w", encoding="utf-8") as f:
                f.write(json_data)

        except Exception as e:
            print(f"Error: {e}")
            await page.screenshot(path="error.png")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run())