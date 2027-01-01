# Overlay de rango, todo en GitHub (sin Netlify)

## Como funciona

- **`docs/overlay-rango.html` + `docs/iconos-rango/`** -> el overlay en si.
  Lo publica **GitHub Pages**, que es el propio GitHub sirviendo archivos
  estaticos (gratis, sin crear cuenta en ningun otro sitio).
- **`docs/actualizar_rango.py`** -> el scraper. Lo ejecuta automaticamente
  **GitHub Actions** cada 10 minutos, y si tu rango cambio, hace commit de
  `docs/rango.js` al repo. GitHub Pages detecta el cambio y republica solo.

Todo vive en un unico repositorio de GitHub. No hace falta conectar nada mas.

## Pasos

### 1. Subir los archivos al repo

Sube **todo el contenido de esta carpeta** a tu repo de GitHub, respetando
la estructura exacta:

```
tu-repo/
├── docs/
│   ├── overlay-rango.html
│   ├── requirements.txt
│   ├── actualizar_rango.py
│   └── iconos-rango/
│       ├── bronce.png
│       ├── plata.png
│       └── ... (resto de iconos)
├── .github/
│   └── workflows/
│       └── actualizar-rango.yml
└── README.md
```

La forma mas facil: en GitHub, **Add file -> Upload files**, y arrastra la
carpeta `docs` entera y la carpeta `.github` entera (asi GitHub respeta las
subcarpetas). Si ya tienes algo distinto en el repo de antes (como un
`actualizar_rango.py` suelto en la raiz, o una carpeta `Overlay`), borralo
primero para no liarte con archivos duplicados.

### 2. Activar GitHub Pages

1. En el repo, ve a **Settings** (pestaña de arriba).
2. En el menu de la izquierda, pulsa **Pages**.
3. En "Build and deployment" -> "Source", elige **Deploy from a branch**.
4. Branch: **main**, carpeta: **/docs**. Guarda.
5. En un minuto te dara la URL, algo como:
   `https://tu-usuario.github.io/tu-repo/overlay-rango.html`

### 3. Lanzar la GitHub Action

1. Pestaña **Actions** del repo.
2. Entra en el workflow "Actualizar rango".
3. Pulsa **Run workflow** para probarlo a mano la primera vez.
4. Comprueba que termine en verde. Si falla, mira el log y pegamelo.

A partir de ahi se ejecuta solo cada 10 minutos, actualizando `docs/rango.js`
y con ello el overlay publicado en GitHub Pages.

### 4. En OBS

Browser Source -> la URL de GitHub Pages del paso 2:
`https://tu-usuario.github.io/tu-repo/overlay-rango.html`

## Notas

- Repo **publico** = GitHub Actions y Pages gratis sin limite practico. Si es
  privado, Pages necesita un plan de pago y Actions tiene minutos limitados
  al mes.
- GitHub no permite cron de menos de 5 minutos; 10 va sobrado.
- Si solo vas a usar el overlay en tu propio PC con OBS, ni falta que te
  compliques con GitHub Pages: apunta el Browser Source al archivo local y
  deja el script de Python (version con bucle, si la tenias) corriendo en
  tu maquina. GitHub Pages solo merece la pena si quieres una URL publica.
