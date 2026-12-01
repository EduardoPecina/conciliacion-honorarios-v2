"""Abre una sola instancia del validador local en Windows."""
import ctypes
import msvcrt
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

RAIZ = Path(__file__).resolve().parents[1]
RUTA = "validador-honorarios-customer-services"
HTTP = build_opener(ProxyHandler({}))


def disponible(url):
    try:
        with HTTP.open(url + "_stcore/health", timeout=0.35) as respuesta:
            return respuesta.read(4) == b"ok"
    except OSError:
        return False


def abrir():
    # Windows libera el bloqueo al cerrar el proceso, incluso tras un error.
    with open(Path(tempfile.gettempdir()) / (RUTA + ".lock"), "a+b") as bloqueo:
        bloqueo.seek(0)
        try:
            msvcrt.locking(bloqueo.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return
        puerto_libre = None
        for puerto in range(18651, 18661):
            url = f"http://127.0.0.1:{puerto}/{RUTA}/"
            with socket.socket() as prueba:
                try:
                    prueba.bind(("127.0.0.1", puerto))
                except OSError:
                    if disponible(url):
                        os.startfile(url)
                        return
                else:
                    if puerto_libre is None:
                        puerto_libre = puerto
        if puerto_libre is None:
            raise RuntimeError("Los puertos locales del validador están ocupados.")
        url = f"http://127.0.0.1:{puerto_libre}/{RUTA}/"
        python = Path(sys.executable).with_name("python.exe")
        with tempfile.TemporaryFile() as salida:
            proceso = subprocess.Popen([
                str(python), "-B", "-m", "streamlit", "run", str(RAIZ / "portal/customer_app.py"),
                "--server.headless=true", "--server.address=127.0.0.1",
                f"--server.port={puerto_libre}", f"--server.baseUrlPath={RUTA}",
                "--browser.gatherUsageStats=false", "--server.fileWatcherType=none",
            ], cwd=RAIZ, stdin=subprocess.DEVNULL, stdout=salida, stderr=subprocess.STDOUT,
               creationflags=subprocess.CREATE_NO_WINDOW)
            limite = time.monotonic() + 40
            while time.monotonic() < limite and proceso.poll() is None:
                if disponible(url):
                    os.startfile(url)
                    return
                time.sleep(0.2)
            if proceso.poll() is None:
                proceso.terminate()
                proceso.wait()
            salida.seek(0)
            detalle = salida.read().decode(errors="replace").strip()
            raise RuntimeError(detalle[-1200:] or "El servidor local no respondió a tiempo.")


if __name__ == "__main__":
    try:
        abrir()
    except Exception as error:
        ctypes.windll.user32.MessageBoxW(None, str(error), "Validador de Honorarios", 0x10)
