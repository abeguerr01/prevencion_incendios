import asyncio
import os
import zipfile
import json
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

    output_dir = "EGIF"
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
            print(f"inyectando datos de la region\nComunidad Autonoma = {comunidadAutonoma}\nProvincia = {provincia}\nMunicipio = {municipio}\nComarca/Isla = {comarcaIsla}")
            # campo = page.locator('input.default').nth(0)
            # await campo.fill(comunidadAutonoma)

            # Rellenar Comunidad Autónoma y seleccionar la opción coincidente
            await page.wait_for_selector('input.default', timeout=10000)
            await page.locator('input.default').nth(0).fill(comunidadAutonoma)
            # esperar a que aparezca la opción con el texto exacto y clickarla; si falla, usar teclado
            try:
                await page.wait_for_selector(f'text="{comunidadAutonoma}"', timeout=5000)
                await page.locator(f'text="{comunidadAutonoma}"').first.click()
            except Exception:
                await page.locator('input.default').nth(0).press('ArrowDown')
                await page.locator('input.default').nth(0).press('Enter')

            # Rellenar Provincia y seleccionar la opción coincidente
            await page.locator('input.default').nth(1).fill(provincia)
            try:
                await page.wait_for_selector(f'text="{provincia}"', timeout=5000)
                await page.locator(f'text="{provincia}"').first.click()
            except Exception:
                await page.locator('input.default').nth(1).press('ArrowDown')
                await page.locator('input.default').nth(1).press('Enter')

            # 2. Click en Buscar
            print("Ejecutando búsqueda...")
            await page.click("#btnBuscar")
            
            # Esperamos a que el spinner desaparezca
            await page.wait_for_selector("#waiting", state="hidden", timeout=30000)
            await page.wait_for_timeout(2000) # Pausa de seguridad

            # 3. Abrir Modal de Exportación
            print("Abriendo menú de exportación...")
            await page.click("#btnExportar")

            # 4. Descarga final (ID btnExportarDatos dentro del modal)
            print("Iniciando descarga...")
            async with page.expect_download() as download_info:
                await page.click("#btnExportarDatos")
            
            download = await download_info.value
            await download.save_as(path_zip)
            print(f"Archivo guardado en: {path_zip}")

            # 5. Descomprimir
            print("Descomprimiendo...")
            with zipfile.ZipFile(path_zip, 'r') as zip_ref:
                zip_ref.extractall(output_dir)
            print(f"Proceso finalizado. Datos en carpeta '{output_dir}'.")

        except Exception as e:
            print(f"Error: {e}")
            await page.screenshot(path="error_fatal.png")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run())