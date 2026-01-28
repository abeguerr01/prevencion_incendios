import asyncio
import os
import zipfile
from playwright.async_api import async_playwright

async def run():
    anio_inicio = "2021"
    anio_fin = "2026"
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
                const d = document.getElementById('FechaDesde');
                const h = document.getElementById('FechaHasta');
                if(d) {{ d.value = '{anio_inicio}'; d.dispatchEvent(new Event('change')); }}
                if(h) {{ h.value = '{anio_fin}'; h.dispatchEvent(new Event('change')); }}
            }}""")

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