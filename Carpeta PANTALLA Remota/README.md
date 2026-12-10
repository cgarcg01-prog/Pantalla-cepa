# Panel Informativo del Pasillo

Proyecto de cartelería digital ligera en HTML/CSS/JS para mostrar fotos y avisos informativos en una pantalla situada en el pasillo del centro educativo.

## Contexto y restricciones del entorno

- **Ubicación física:** La pantalla está en el pasillo y conectada a un PC situado en la habitación contigua (sin acceso público a teclado ni ratón).
- **Red y dominio:** El PC tiene una imagen corporativa de la administración educativa y debe mantenerse en su red y dominio habituales para evitar problemas de inicio de sesión y cumplir las políticas del centro.
- **Permisos:** No es posible instalar programas nuevos en ese PC (ni herramientas de control remoto como AnyDesk/TeamViewer).
- **Conectividad disponible:** Acceso normal a Internet, Microsoft 365 y Google Drive.

## Archivos del proyecto

- **[index.html](index.html)**: La pantalla que se proyecta en el pasillo (en modo pantalla completa `F11` o quiosco). Incluye fondo ambiental difuminado para fotos verticales u horizontales, efecto suave de movimiento, contador de fotos, Wake Lock para no apagar la pantalla y buffer de 2 diapositivas para soportar **miles de fotos** sin consumir RAM.
- **[controlador.html](controlador.html)**: Panel de control visual con paginación y buscador (para miles de fotos), importación masiva, avisos parpadeantes y vista previa en vivo.
- **[servidor.py](servidor.py)**, **[preparar_pc_remoto.bat](preparar_pc_remoto.bat)** y **[iniciar_kiosk.bat](iniciar_kiosk.bat)**: Servidor local sin dependencias, configurador inicial (Firewall + energía + arranque automático) y lanzador en modo quiosco para un PC dedicado siempre encendido. Escanea automáticamente toda la carpeta `fotos/` y permite subir fotos, recargar la pantalla, reiniciar o apagar el PC desde el controlador.
- **[config.json](config.json)**: Archivo de configuración externa que lee `index.html`.
- **`fotos/`**: Carpeta donde puedes guardar cientos o miles de imágenes para el álbum.

## Opción recomendada para PC sin imagen corporativa en red privada

1. Copia la carpeta completa en ese PC (asegúrate de tener **Python 3** instalado) y mete tus fotos iniciales en **`fotos/`**.
2. Haz clic derecho en **`preparar_pc_remoto.bat`** → **Ejecutar como administrador** (una sola vez). Esto abre el puerto `8080` en el Firewall de Windows, evita que se suspenda o apague la pantalla, crea el arranque automático con Windows y te muestra la URL exacta del controlador (`http://IP-DEL-PC:8080/controlador.html`).
3. Haz doble clic en **`iniciar_kiosk.bat`** para arrancar el servidor y abrir la pantalla a pantalla completa.
4. Desde **este PC** (conectado a la misma red privada o por Tailscale si está en otra red), abre `http://IP-DEL-PC:8080/controlador.html`. Desde ahí podrás cambiar avisos, subir cientos de fotos directamente a `fotos/`, forzar recarga de pantalla, o reiniciar/apagar el PC remotamente.

## Cómo añadir un álbum con cientos de fotos

1. Copia todas tus fotos (por ejemplo 200 o 500 imágenes) dentro de la carpeta **`fotos/`**.
2. Abre `controlador.html`, pulsa **+ Importar carpeta fotos/** y selecciona todas las imágenes de golpe.
3. Marca **Orden aleatorio** si quieres que no empiece siempre por la misma foto, y pulsa **Guardar config.json**.
4. Sube la carpeta completa (incluida `fotos/`) a Netlify, GitHub Pages o Cloudflare Pages. También puedes pegar cientos de enlaces externos de golpe con **+ Pegar URLs**.

## Formas de proyectar y controlar la pantalla

### Opción 1: Control remoto desde cualquier PC o móvil (GitHub Gist)
Ideal cuando gestionas el contenido desde otro ordenador, tablet o móvil sin tocar el PC del pasillo:
1. Publica esta carpeta en un alojamiento estático gratuito (GitHub Pages, Netlify o Cloudflare Pages).
2. Abre `controlador.html` en tu navegador.
3. En el apartado **Control Remoto (GitHub Gist)**, pega un Token de GitHub con permiso de `gist` (se guarda solo en tu navegador, nunca en `config.json`) y pulsa **Publicar en Gist**.
4. Copia la URL generada (`index.html?gist=ID_DEL_GIST`) y ábrela una sola vez en el PC del pasillo pulsando `F11`.
5. A partir de ese momento, cada vez que pulses **Publicar en Gist** desde el controlador, la pantalla del pasillo recogerá los cambios en ~20 segundos.

### Opción 2: Mismo PC con pantalla extendida (proyección local instantánea)
Si el PC está conectado directamente a la pantalla del pasillo como segundo monitor:
1. Abre `controlador.html` en el monitor de control.
2. Pulsa **Abrir pantalla ↗**, arrastra esa ventana a la pantalla del pasillo y pulsa `F11`.
3. Al editar o pulsar **Proyectar ahora (local)**, los cambios aparecen al instante mediante `BroadcastChannel` y `localStorage`.

### Opción 3: Carpeta compartida o subida manual de `config.json`
1. Edita todo en `controlador.html`.
2. Pulsa **Guardar config.json** para sobrescribir o descargar `config.json` en la carpeta del proyecto (junto a `index.html`).
3. Si está en un servidor web o carpeta compartida, `index.html` detectará el nuevo `config.json` automáticamente cada 20 segundos.

## Configuración recomendada en el PC del pasillo

- Abrir la URL de `index.html` en el navegador y pulsar `F11`.
- Comprobar en Windows que el equipo **no se suspenda, no apague la pantalla ni bloquee la sesión** por inactividad.
