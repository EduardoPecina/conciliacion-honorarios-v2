from contextlib import closing
from pathlib import Path
import sqlite3
from uuid import UUID

from portal.archivos import leer_zip

CARPETA = Path(__file__).resolve().parents[1] / "_Configuracion"
CATALOGO = CARPETA / "CatalogoProveedoresTM26.xlsx"
BASE = CARPETA / "HistorialUUID.sqlite"


def registrados():
    if not BASE.exists():
        return {}
    with closing(sqlite3.connect(BASE.as_uri() + "?mode=ro", uri=True)) as db:
        return {uuid: [{"Periodo": periodo}] for uuid, periodo in db.execute("SELECT uuid, periodo FROM pagos")}


def registrar_zip(nombre, datos, periodo):
    archivo, filas = leer_zip(nombre, datos)
    archivo.close()
    if not filas:
        raise ValueError("El ZIP no contiene XML.")
    uuids = set()
    for fila in filas:
        folio = fila["UUID"]
        try:
            if str(UUID(folio)).upper() != folio:
                raise ValueError
        except ValueError:
            raise ValueError(f"Folio fiscal inválido en {fila['Ruta']}. No se registró el lote.")
        uuids.add(folio)
    with closing(sqlite3.connect(BASE, timeout=15)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS pagos (uuid TEXT PRIMARY KEY, periodo TEXT NOT NULL)")
        db.executemany("INSERT OR IGNORE INTO pagos VALUES (?, ?)", ((u, periodo) for u in uuids))
        return db.total_changes, len(filas) - db.total_changes
