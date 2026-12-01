"""Instala el acceso directo del portal de Customer Services en Windows."""
import os
import shutil
import tempfile
import sqlite3
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps
import pythoncom
from win32com.shell import shell, shellcon


def crear(escritorio, carpeta):
    aplicacion = carpeta / "portal" / "customer_app.py"
    if not aplicacion.is_file():
        raise FileNotFoundError(aplicacion)
    python = Path(sys.executable)
    sin_consola = python.with_name("pythonw.exe")
    destino = sin_consola if sin_consola.is_file() else python
    argumentos = subprocess.list2cmdline(["-B", str(carpeta / "portal" / "abrir_validador.py")])
    ruta = escritorio / "Validador de Honorarios.lnk"
    enlace = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None,
                                        pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)
    enlace.SetPath(str(destino))
    enlace.SetArguments(argumentos)
    enlace.SetWorkingDirectory(str(carpeta))
    recursos = carpeta / "portal" / "recursos"
    icono = recursos / "validador-honorarios.ico"
    with Image.open(recursos / "logo.png") as original:
        imagen = original.convert("RGBA")
        imagen = imagen.crop(imagen.getbbox())
        imagen = ImageOps.contain(imagen, (256, 256))
        lienzo = Image.new("RGBA", (256, 256))
        lienzo.alpha_composite(imagen, ((256 - imagen.width) // 2, (256 - imagen.height) // 2))
        lienzo.save(icono, format="ICO", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
    enlace.SetIconLocation(str(icono), 0)
    enlace.SetDescription("Validador de Honorarios de Customer Services")
    enlace.QueryInterface(pythoncom.IID_IPersistFile).Save(str(ruta), 1)
    return ruta


def instalar(escritorio, origen):
    destino = escritorio / "Validador de Honorarios - Customer Services"
    if origen.resolve() != destino.resolve():
        destino.mkdir(exist_ok=True)
        (destino / ".streamlit").mkdir(exist_ok=True)
        shutil.copy2(origen / ".streamlit" / "config.toml", destino / ".streamlit" / "config.toml")
        for nombre in ("portal", "honorarios"):
            shutil.copytree(origen / nombre, destino / nombre, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        # El instalador se ejecuta desde el ZIP extraído. El acceso directo abre el portal con Python.
        for nombre in ("README.md", "CHANGELOG.md", "LICENSE"):
            shutil.copy2(origen / nombre, destino / nombre)
        config = destino / "_Configuracion"
        config.mkdir(exist_ok=True)
        for archivo in (origen / "_Configuracion").iterdir():
            copia = config / archivo.name
            if not archivo.is_file() or copia.exists() or archivo.name.endswith(("-wal", "-shm", "-journal")):
                continue
            if archivo.name == "HistorialUUID.sqlite":
                from contextlib import closing
                with closing(sqlite3.connect(archivo.as_uri() + "?mode=ro", uri=True)) as fuente:
                    with closing(sqlite3.connect(copia)) as nueva:
                        fuente.backup(nueva)
            else:
                shutil.copy2(archivo, copia)
    return crear(escritorio, destino)


if __name__ == "__main__":
    escritorio = Path(shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOPDIRECTORY, 0, 0))
    if len(sys.argv) == 3 and sys.argv[1] == "--guardar-registro":
        ruta = escritorio / "Validador de Honorarios - Customer Services" / "Instalacion.txt"
        with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as temporal:
            copia = Path(temporal.name)
        try:
            shutil.copyfile(sys.argv[2], copia)
            os.replace(copia, ruta)
        finally:
            copia.unlink(missing_ok=True)
        print("Registro en la carpeta del escritorio:", ruta)
    else:
        print("Acceso directo creado:", instalar(escritorio, Path(__file__).resolve().parent))
