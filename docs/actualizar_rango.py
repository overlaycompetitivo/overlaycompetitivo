
import json
import pathlib
import sys
import requests

URL = "https://stumblelabs.net/api/live/users/search"
USER_ID = "63401856"

SALIDA = pathlib.Path(__file__).with_name("rango.js")

NOMBRES = {
    "wood": "Madera",
    "bronze": "Bronce",
    "silver": "Plata",
    "gold": "Oro",
    "platinum": "Platino",
    "master": "Maestro",
    "champion": "Campeón"
}

try:
    respuesta = requests.post(
        URL,
        json={"userid": USER_ID},
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        timeout=30
    )

    respuesta.raise_for_status()
    resultado = respuesta.json()

    if not resultado.get("success"):
        raise ValueError("Stumble Labs no ha devuelto datos válidos.")

    jugador = resultado["data"]
    ranked = jugador.get("ranked")

    if not ranked or not ranked.get("name"):
        raise ValueError("No se ha encontrado el rango.")

    nombre = ranked["name"].strip()
    partes = nombre.split()

    categoria = partes[0].lower()
    division = partes[1].upper() if len(partes) > 1 else ""

    if categoria not in NOMBRES:
        raise ValueError(f"Rango desconocido: {nombre}")

    datos = {
        "rango": NOMBRES[categoria],
        "nivel": division
    }

    SALIDA.write_text(
        "window.DATOS=" + json.dumps(datos, ensure_ascii=False) + ";",
        encoding="utf-8"
    )

    print("Rango actualizado:", nombre)
    print("Nivel:", jugador.get("xpRoadInfo", {}).get("level", "Desconocido"))

except Exception as e:
    print("Error consultando Stumble Labs:", e)
    sys.exit(1)
