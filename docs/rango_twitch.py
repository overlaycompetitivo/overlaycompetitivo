"""Detecta tu rango de Stumble Guys en tu directo de Twitch y lo publica en una API.

Instalar:  pip install streamlink opencv-python numpy fastapi uvicorn   (y tener ffmpeg)
Capturar:  python docs/rango_twitch.py romg20 capturar
Arrancar:  python docs/rango_twitch.py romg20
"""
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI

ANCHO, ALTO = 1280, 720
UMBRAL = 0.96        # parecido mínimo (0 a 1)
CONFIRMACIONES = 3   # lecturas seguidas iguales antes de cambiar
PLANTILLAS = Path(__file__).with_name("plantillas")
ESTADO = Path(__file__).with_name("rango.json")
OVERLAY = Path(__file__).with_name("rango.js")  # lo lee overlay-rango.html
NOMBRES = {"madera": "Madera", "bronce": "Bronce", "plata": "Plata", "oro": "Oro",
           "platino": "Platino", "maestro": "Maestro", "campeon": "Campeón"}

def escribir_overlay(visto):
    """plata_2 -> {"rango": "Plata", "nivel": "II"}"""
    categoria, _, numero = visto.partition("_")
    datos = {"rango": NOMBRES[categoria],
             "nivel": {"1": "I", "2": "II", "3": "III"}.get(numero, "")}
    OVERLAY.write_text("window.DATOS=" + json.dumps(datos, ensure_ascii=False) + ";",
                       encoding="utf-8")


app = FastAPI()
estado = json.loads(ESTADO.read_text()) if ESTADO.exists() else {"rango": None}


@app.get("/rango")
def ver_rango():
    return estado


def fotogramas(canal):
    """Devuelve una imagen del directo cada 2 segundos."""
    sl = subprocess.Popen(
        ["streamlink", "--stdout", f"https://twitch.tv/{canal}", "720p60,720p,best"],
        stdout=subprocess.PIPE,
    )
    ff = subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-an",
         "-vf", f"fps=0.5,scale={ANCHO}:{ALTO}",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"],
        stdin=sl.stdout, stdout=subprocess.PIPE,
    )
    try:
        tam = ANCHO * ALTO * 3
        while len(datos := ff.stdout.read(tam)) == tam:
            yield np.frombuffer(datos, np.uint8).reshape(ALTO, ANCHO, 3)
    finally:
        sl.kill()
        ff.kill()


def cargar_plantillas():
    plantillas = {p.stem: cv2.imread(str(p)) for p in PLANTILLAS.glob("*.png")}
    if any(n.partition("_")[0] not in NOMBRES for n in plantillas):
        sys.exit("Nombra los recortes como plata_1.png, oro_3.png, campeon.png...")
    if not plantillas:
        sys.exit("No hay recortes en la carpeta 'plantillas'.")
    return plantillas


def detectar(imagen, plantillas):
    mejor, nota = None, UMBRAL
    for nombre, plantilla in plantillas.items():
        puntos = cv2.matchTemplate(imagen, plantilla, cv2.TM_CCOEFF_NORMED).max()
        if puntos >= nota:
            mejor, nota = nombre, puntos
    return mejor


def vigilar(canal):
    plantillas = cargar_plantillas()
    candidato, veces = None, 0
    while True:
        for imagen in fotogramas(canal):
            visto = detectar(imagen, plantillas)
            veces = veces + 1 if visto == candidato else 1
            candidato = visto
            if visto and veces >= CONFIRMACIONES and visto != estado["rango"]:
                estado["rango"] = visto
                ESTADO.write_text(json.dumps(estado))
                escribir_overlay(visto)
                print("Nuevo rango:", visto)
        print("Directo no disponible. Reintento en 60 s.")
        time.sleep(60)


def capturar(canal):
    """Guarda imágenes del directo para recortar las insignias."""
    carpeta = Path("capturas")
    carpeta.mkdir(exist_ok=True)
    for imagen in fotogramas(canal):
        cv2.imwrite(str(carpeta / f"{int(time.time())}.png"), imagen)
        print("Captura guardada. Ctrl+C para parar.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    canal = sys.argv[1]
    if sys.argv[2:] == ["capturar"]:
        capturar(canal)
    else:
        cargar_plantillas()
        threading.Thread(target=vigilar, args=(canal,), daemon=True).start()
        uvicorn.run(app, host="127.0.0.1", port=8000)
