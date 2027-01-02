# Rango automatico desde Twitch

Necesitas Python y ffmpeg. Ejecuta todo desde la carpeta del proyecto.

1. `pip install -r docs/requirements.txt`
2. Con el directo encendido: `python docs/rango_twitch.py romg20 capturar` (Ctrl+C para parar)
3. Recorta las insignias de `capturas/` y guardalas en `docs/plantillas/`
   (`plata_1.png`, `plata_2.png`, `oro_3.png`, `campeon.png`...)
4. `python docs/rango_twitch.py romg20`
5. API: http://127.0.0.1:8000/rango
6. OBS: fuente de navegador > archivo local > `docs/overlay-rango.html`
