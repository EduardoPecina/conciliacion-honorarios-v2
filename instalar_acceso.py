"""Instala el acceso directo del portal de Customer Services en Windows."""
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pythoncom
from win32com.shell import shell, shellcon


def crear(escritorio, carpeta):
    aplicacion = carpeta / "portal" / "customer_app.py"
    if not aplicacion.is_file():
        raise FileNotFoundError(aplicacion)
    python = Path(sys.executable)
    sin_consola = python.with_name("pythonw.exe")
    destino = sin_consola if sin_consola.is_file() else python
    argumentos = subprocess.list2cmdline([
        "-B", "-m", "streamlit", "run", str(aplicacion),
        "--server.address=127.0.0.1", "--browser.gatherUsageStats=false",
    ])
    ruta = escritorio / "Validador de Honorarios.lnk"
    enlace = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None,
                                        pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)
    enlace.SetPath(str(destino))
    enlace.SetArguments(argumentos)
    enlace.SetWorkingDirectory(str(carpeta))
    enlace.SetDescription("Validador de Honorarios de Customer Services")
    enlace.QueryInterface(pythoncom.IID_IPersistFile).Save(str(ruta), 1)
    return ruta


def instalar(escritorio, origen):
    destino = escritorio / "Validador de Honorarios - Customer Services"
    if origen.resolve() != destino.resolve():
        destino.mkdir(exist_ok=True)
        for nombre in ("portal", "honorarios"):
            shutil.copytree(origen / nombre, destino / nombre, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for nombre in ("INSTALAR.bat", "ABRIR_CUSTOMER_SERVICES.bat", "instalar_acceso.py",
                       "requirements-customer.txt", "README.md", "CHANGELOG.md", "LICENSE"):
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
    print("Acceso directo creado:", instalar(escritorio, Path(__file__).resolve().parent))
