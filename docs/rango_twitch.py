"""Detecta tu rango de Stumble Guys en tu directo de Twitch y lo publica en una API.

Instalar:  pip install streamlink opencv-python numpy rapidocr onnxruntime fastapi uvicorn   (y tener ffmpeg)
Capturar:  python docs/rango_twitch.py romg20 capturar
Arrancar:  python docs/rango_twitch.py romg20
"""
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI
from rapidocr import RapidOCR

ANCHO, ALTO = 1280, 720
CONFIRMACIONES = 3   # lecturas seguidas iguales antes de cambiar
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


def contar_palos(zona):
    """Cuenta los palitos del número (I, II, III) al final del nombre."""
    blanco = (zona.min(axis=2) > 225).astype(np.uint8)
    _, _, cajas, _ = cv2.connectedComponentsWithStats(blanco)
    letras = sorted((x, w, h) for x, _, w, h, _ in cajas[1:] if h > 50 and w < 150)
    palos = 0
    for _, w, h in reversed(letras):
        if w / h >= 0.55:  # ya es una letra ancha
            break
        palos += 1
    return palos


def detectar(imagen, lector):
    """Lee el cartel del rango de la pantalla Competitivo."""
    zona = cv2.resize(imagen[395:447, 240:440], None, fx=4, fy=4,
                      interpolation=cv2.INTER_CUBIC)
    textos = lector(zona).txts or ()
    texto = (textos[0] if textos else "").upper().replace("Ó", "O").replace(" ", "")
    hallado = re.fullmatch("(" + "|".join(NOMBRES).upper() + r")[I1L|]*", texto)
    if not hallado:
        return None
    categoria = hallado.group(1).lower()
    if categoria == "campeon":
        return categoria
    palos = contar_palos(zona)
    return f"{categoria}_{palos}" if palos in (1, 2, 3) else None


def publicar():
    """Sube el rango nuevo al repo para que GitHub Pages lo muestre."""
    for orden in (["add", str(ESTADO), str(OVERLAY)], ["commit", "-m", "Actualizar rango"],
                  ["pull", "--rebase"], ["push"]):
        subprocess.run(["git", *orden], check=True)


def vigilar(canal, en_github=False):
    lector = RapidOCR()
    candidato, veces = None, 0
    while True:
        for imagen in fotogramas(canal):
            visto = detectar(imagen, lector)
            veces = veces + 1 if visto == candidato else 1
            candidato = visto
            if visto and veces >= CONFIRMACIONES and visto != estado["rango"]:
                estado["rango"] = visto
                ESTADO.write_text(json.dumps(estado))
                escribir_overlay(visto)
                print("Nuevo rango:", visto)
                if en_github:
                    publicar()
        if en_github:
            return  # sin directo: la siguiente ejecución volverá a mirar
        print("Directo no disponible. Reintento en 60 s.")
        time.sleep(60)


def capturar(canal):
    """Guarda imágenes del directo para comprobar qué ve el script."""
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
    elif sys.argv[2:] == ["github"]:
        vigilar(canal, en_github=True)
    else:
        threading.Thread(target=vigilar, args=(canal,), daemon=True).start()
        uvicorn.run(app, host="127.0.0.1", port=8000)
