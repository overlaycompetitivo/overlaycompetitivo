import re, json, pathlib, sys
from playwright.sync_api import sync_playwright

URL = "https://stumblelabs.net/players/profile/63401856"
SALIDA = pathlib.Path(__file__).with_name("rango.js")
NOMBRES = {"wood": "Madera", "bronze": "Bronce", "silver": "Plata", "gold": "Oro",
           "platinum": "Platino", "master": "Maestro", "champion": "Campeón"}
PATRON = re.compile(r"Current Rank\s+(Wood|Bronze|Silver|Gold|Platinum|Master|Champion)(?:\s+(III|II|I)\b)?", re.I)

# Esta version se ejecuta UNA SOLA VEZ (ya no tiene el bucle "while True").
# El bucle lo hace ahora el cron de GitHub Actions (ver .github/workflows/actualizar-rango.yml),
# que llama a este script cada pocos minutos.

with sync_playwright() as p:
    navegador = p.chromium.launch()
    pagina = navegador.new_page(locale="en-US")
    try:
        pagina.goto(URL, timeout=60000)
        m = None
        for _ in range(30):  # la web tarda en cargar los datos
            m = PATRON.search(pagina.inner_text("body"))
            if m:
                break
            pagina.wait_for_timeout(1000)
        if m:
            datos = {"rango": NOMBRES[m[1].lower()], "nivel": (m[2] or "").upper()}
            SALIDA.write_text("window.DATOS=" + json.dumps(datos) + ";", encoding="utf-8")
            print("Rango actual:", datos["rango"], datos["nivel"])
        else:
            print("No he encontrado el rango; se queda el anterior.")
            print("Titulo de la pagina:", pagina.title())
            print("Texto que ve el script:", pagina.inner_text("body")[:2000])
            sys.exit(0)  # no hacemos fallar el workflow, simplemente no hay cambios
    except Exception as e:
        print("Error:", e)
        sys.exit(1)
    finally:
        navegador.close()
