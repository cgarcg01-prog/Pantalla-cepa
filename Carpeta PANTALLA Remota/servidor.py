#!/usr/bin/env python3
"""Servidor local ligero para Pantalla Remota.

- Sirve index.html, controlador.html, config.json y la carpeta fotos/
- GET  /api/fotos       -> lista todas las imágenes dentro de fotos/ (recursivo)
- GET  /api/estado      -> estado del PC (IP, fotos, espacio libre, reloadToken)
- POST /api/config      -> guarda config.json en disco
- POST /api/subir-foto  -> guarda una imagen subida en fotos/ (cabecera X-Filename)
- POST /api/comando     -> acciones remotas: reload, reiniciar_pc, apagar_pc
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
FOTOS_DIR = BASE_DIR / "fotos"
EXTS_IMAGEN = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".bmp"}
PUERTO = int(os.environ.get("PORT", "8080"))

RELOAD_TOKEN = int(time.time())


def obtener_ip_local() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


def listar_fotos() -> list[str]:
    if not FOTOS_DIR.exists():
        return []
    rutas = []
    for path in sorted(FOTOS_DIR.rglob("*")):
        if path.is_file() and path.suffix.lower() in EXTS_IMAGEN:
            rel = path.relative_to(BASE_DIR).as_posix()
            rutas.append(urllib.parse.quote(rel, safe="/"))
    return rutas


def espacio_libre_gb() -> float:
    try:
        usage = shutil.disk_usage(BASE_DIR)
        return round(usage.free / (1024 ** 3), 2)
    except Exception:
        return 0.0


def nombre_seguro(nombre: str) -> str:
    base = Path(urllib.parse.unquote(nombre or "foto.jpg")).name
    limpio = "".join(c for c in base if c.isalnum() or c in "._- ").strip()
    if not limpio:
        limpio = f"foto_{int(time.time())}.jpg"
    ext = Path(limpio).suffix.lower()
    if ext not in EXTS_IMAGEN:
        limpio += ".jpg"
    return limpio


class PantallaHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def end_headers(self):
        path_limpio = self.path.split("?", 1)[0]
        if path_limpio in ("/config.json", "/api/fotos", "/api/config", "/api/estado", "/api/comando"):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def enviar_json(self, codigo: int, payload: object):
        datos = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        ruta = self.path.split("?", 1)[0]
        if ruta == "/api/fotos":
            self.enviar_json(200, listar_fotos())
            return
        if ruta == "/api/estado":
            self.enviar_json(200, {
                "ok": True,
                "ip": obtener_ip_local(),
                "puerto": PUERTO,
                "fotosDetectadas": len(listar_fotos()),
                "espacioLibreGB": espacio_libre_gb(),
                "reloadToken": RELOAD_TOKEN,
                "plataforma": sys.platform,
            })
            return
        super().do_GET()

    def do_POST(self):
        global RELOAD_TOKEN
        ruta = self.path.split("?", 1)[0]

        if ruta == "/api/config":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length)
                parsed = json.loads(raw.decode("utf-8"))
                tmp_path = BASE_DIR / "config.json.tmp"
                tmp_path.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
                tmp_path.replace(CONFIG_PATH)
                self.enviar_json(200, {"ok": True})
            except Exception as exc:
                self.enviar_json(400, {"ok": False, "error": str(exc)})
            return

        if ruta == "/api/subir-foto":
            try:
                FOTOS_DIR.mkdir(parents=True, exist_ok=True)
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 50 * 1024 * 1024:
                    self.enviar_json(400, {"ok": False, "error": "Tamaño no válido"})
                    return
                nombre = nombre_seguro(self.headers.get("X-Filename", ""))
                destino = FOTOS_DIR / nombre
                datos = self.rfile.read(length)
                destino.write_bytes(datos)
                rel = urllib.parse.quote(f"fotos/{nombre}", safe="/")
                self.enviar_json(200, {"ok": True, "ruta": rel})
            except Exception as exc:
                self.enviar_json(400, {"ok": False, "error": str(exc)})
            return

        if ruta == "/api/comando":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                accion = body.get("accion")
                if accion == "reload":
                    RELOAD_TOKEN += 1
                    self.enviar_json(200, {"ok": True, "reloadToken": RELOAD_TOKEN})
                elif accion == "reiniciar_pc" and sys.platform.startswith("win"):
                    subprocess.Popen(["shutdown", "/r", "/t", "5"])
                    self.enviar_json(200, {"ok": True, "mensaje": "Reiniciando en 5 segundos"})
                elif accion == "apagar_pc" and sys.platform.startswith("win"):
                    subprocess.Popen(["shutdown", "/s", "/t", "5"])
                    self.enviar_json(200, {"ok": True, "mensaje": "Apagando en 5 segundos"})
                else:
                    self.enviar_json(400, {"ok": False, "error": "Acción no soportada"})
            except Exception as exc:
                self.enviar_json(400, {"ok": False, "error": str(exc)})
            return

        self.send_error(404, "Endpoint no encontrado")


if __name__ == "__main__":
    FOTOS_DIR.mkdir(parents=True, exist_ok=True)
    ip = obtener_ip_local()
    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer(("0.0.0.0", PUERTO), PantallaHandler)
    print("=" * 64)
    print("  PANTALLA REMOTA ACTIVA")
    print(f"  Pantalla (en este PC):       http://localhost:{PUERTO}/")
    print(f"  Controlador (desde otro PC): http://{ip}:{PUERTO}/controlador.html")
    print(f"  Fotos detectadas en fotos/:  {len(listar_fotos())}")
    print("=" * 64)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
