"""Instala el acceso directo del portal de Customer Services en Windows."""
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


if __name__ == "__main__":
    escritorio = Path(shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOPDIRECTORY, 0, 0))
    print("Acceso directo creado:", crear(escritorio, Path(__file__).resolve().parent))
