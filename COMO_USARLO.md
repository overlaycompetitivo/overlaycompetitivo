# Rango automatico desde Twitch

Necesitas Python y ffmpeg. Ejecuta todo desde la carpeta del proyecto.

1. `pip install -r docs/requirements.txt`
2. `python docs/rango_twitch.py romg20`
3. Muestra en el directo la pantalla Competitivo (juego a pantalla completa).
4. API: http://127.0.0.1:8000/rango
5. OBS: fuente de navegador > archivo local > `docs/overlay-rango.html`

Para ver que recibe el script: `python docs/rango_twitch.py romg20 capturar`

## En GitHub (sin tener el PC ejecutando nada)

1. Settings > Pages: rama `main`, carpeta `/docs`.
2. Al empezar el directo: Actions > Actualizar rango > Run workflow.
3. OBS: `https://overlaycompetitivo.github.io/overlaycompetitivo/overlay-rango.html`
4. El rango tambien se puede consultar en `.../overlaycompetitivo/rango.json`
