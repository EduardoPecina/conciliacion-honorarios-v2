"""Validación y exportación en memoria para Customer Services."""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from io import BytesIO
from uuid import UUID
from zipfile import ZipFile

import pandas as pd
from openpyxl import Workbook, load_workbook

from .entradas import leer_catalogo, leer_cfdi
from .config import TOLERANCIA_IMPUESTOS
from .reglas import validar_xml
from .estado_sat import consultar_estados
from .utilidades import normalizar_id

COLUMNAS = ("Fecha", "ID Proveedor", "Folio", "Monto", "X", "Tax", "1",
            "Centro de Costo", "Cuenta Contable", "PM")
AUXILIARES = ("Nombre del médico", "RFC", "Referencia")


def leer_archivos(archivos):
    facturas, errores = [], []

    def agregar(nombre, datos):
        try:
            facturas.append(leer_cfdi(BytesIO(datos), nombre=nombre))
        except Exception as error:
            errores.append({"ArchivoXML": nombre, "Resultado": "Rechazar", "Motivos": str(error)})

    for archivo in archivos:
        if archivo.name.lower().endswith(".xml"):
            agregar(archivo.name, archivo.getvalue())
            continue
        try:
            with ZipFile(BytesIO(archivo.getvalue())) as zip_xml:
                miembros = [m for m in zip_xml.infolist()
                            if not m.is_dir() and m.filename.lower().endswith(".xml")]
                if sum(m.file_size for m in miembros) > 500 * 1024**2:
                    raise ValueError("Los XML del ZIP superan 500 MB descomprimidos")
                for miembro in miembros:
                    agregar(f"{archivo.name}/{miembro.filename}", zip_xml.read(miembro))
        except Exception as error:
            errores.append({"ArchivoXML": archivo.name, "Resultado": "Rechazar", "Motivos": str(error)})
    return facturas, errores


def leer_historial(datos):
    tabla = pd.read_csv(BytesIO(datos), dtype=str, encoding="utf-8-sig", keep_default_na=False)
    if not {"UUID", "Periodo"} <= set(tabla.columns):
        raise ValueError("El historial debe contener UUID y Periodo (AAAA-MM).")
    historial = defaultdict(list)
    for fila in tabla.to_dict("records"):
        uuid = fila["UUID"].strip().upper()
        if not uuid:
            raise ValueError("Hay un UUID vacío en el historial.")
        date.fromisoformat(fila["Periodo"] + "-01")
        historial[uuid].append(fila)
    return historial


APTOS = {"✓ Apto", "Apto (Duplicado)"}


def validar(facturas, periodo, historial, consultar, progreso_sat=lambda *_: None,
            progreso_xml=lambda *_: None, resumen_sat=lambda *_: None):
    anio, mes = map(int, periodo.split("-"))
    estados = {}
    if consultar:
        estados, resumen = consultar_estados(facturas, progreso=progreso_sat, avisar=lambda *_: None)
        resumen_sat(resumen)
    repeticiones = Counter(f["UUID"] for f in facturas)
    contexto = dict(periodo=periodo, anio=anio, mes=mes, historial=None, estados_sat=estados,
                    uuids={})
    filas = []
    for factura in facturas:
        uuid = factura["UUID"]
        rechazo, observaciones, detenido, _ = validar_xml(factura, contexto)
        if uuid:
            try:
                if str(UUID(uuid)).upper() != uuid:
                    raise ValueError
            except ValueError:
                rechazo.append("El folio fiscal tiene formato inválido.")
        if any(abs(valor) > TOLERANCIA_IMPUESTOS for clave, valor in factura.items()
               if clave.startswith(("DifTraslados", "DifRetenciones"))):
            detenido.append("Los impuestos de los conceptos o sus totales declarados no cuadran con el XML.")
        if factura["Moneda"] != "MXN":
            detenido = [m for m in detenido if not m.startswith("Moneda ")]
            detenido.append("La moneda del CFDI debe ser MXN.")
        previos = sorted({f["Periodo"] for f in (historial or {}).get(uuid, [])})
        if previos:
            detenido.append("UUID ya aprobado o pagado en el periodo " + ", ".join(previos))
        duplicado = bool(uuid and repeticiones[uuid] > 1)
        if duplicado:
            observaciones.append("Eliminar el XML repetido de la carpeta")
        if historial is None:
            observaciones.append("Historial de periodos anteriores sin verificar.")
        estado = (estados.get(uuid) or {}).get("Estado") or ""
        if not consultar:
            observaciones = [m for m in observaciones if not m.startswith("No se pudo consultar")]
        resultado = ("Rechazar" if rechazo else "Detener" if detenido else
                     "Pendiente SAT" if consultar and estado != "Vigente" else
                     "Pendiente historial" if historial is None else "✓ Apto")
        if duplicado and resultado == "✓ Apto":
            resultado = "Apto (Duplicado)"
        fila = {k: v for k, v in factura.items() if isinstance(v, (str, Decimal))}
        filas.append(dict(fila, Resultado=resultado, SAT=estado or ("Sin respuesta" if consultar else "Sin consulta"),
                          Motivos=" | ".join(rechazo + detenido), Observaciones=" | ".join(observaciones)))
        progreso_xml(len(filas), len(facturas))
    return filas


def proveedores(datos):
    archivo = BytesIO(datos)
    archivo.name = "catálogo.xlsx"
    por_rfc = defaultdict(list)
    for fila in leer_catalogo(archivo).itertuples():
        por_rfc[fila.RFC].append((fila.IDProveedor, fila.Nombre))
    return por_rfc


def referencia(proveedor, fecha):
    quincena = (fecha.month - 1) * 2 + (1 if fecha.day <= 15 else 2)
    return f"{proveedor}_Q{quincena:02d}-{fecha.year}"


def excel(columnas, filas, titulo):
    libro = Workbook()
    hoja = libro.active
    hoja.title = titulo
    for valores in [columnas, *filas]:
        hoja.append(valores)
        for celda in hoja[hoja.max_row]:
            if isinstance(celda.value, str):
                celda.data_type = "s"
    hoja.freeze_panes = "A2"
    hoja.auto_filter.ref = hoja.dimensions
    for celdas in hoja.columns:
        hoja.column_dimensions[celdas[0].column_letter].width = min(
            58, max(len(str(c.value or "")) for c in celdas) + 3)
    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()


def plantilla_txt():
    from openpyxl.styles import Font, PatternFill
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Generar TXT"
    hoja.append(COLUMNAS)
    hoja.freeze_panes = "A2"
    for celda in hoja[1]:
        columna = hoja.column_dimensions[celda.column_letter]
        columna.width = 40 if celda.value == "Folio" else 20
        columna.number_format = {"Fecha": "yyyy-mm-dd", "Monto": "#,##0.00"}.get(celda.value, "@")
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor="305496")
    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()


def avance(filas, catalogo, fecha):
    valores = []
    incluidos = set()
    for f in filas:
        if f["Resultado"] not in APTOS or f["UUID"] in incluidos:
            continue
        incluidos.add(f["UUID"])
        coincidencias = catalogo.get(f["RFCEmisor"], [])
        ids = {i for i, _ in coincidencias if i}
        if len(ids) != 1:
            continue
        proveedor = next(iter(ids))
        nombre = next(n for i, n in coincidencias if i == proveedor)
        valores.append((fecha, proveedor, f["UUID"], f["Total"], "X", "", "001", "", "", "T",
                        nombre, f["RFCEmisor"], referencia(proveedor, fecha) if proveedor and fecha else ""))
    return excel(COLUMNAS + AUXILIARES, valores, "Avance TXT")


def txt_final(datos):
    hoja = load_workbook(BytesIO(datos), read_only=True, data_only=True).active
    filas = hoja.values
    encabezados = tuple(str(v or "").strip() for v in next(filas, ())[:10])
    if encabezados != COLUMNAS:
        raise ValueError("Usa el Excel de avance y conserva el orden de las primeras diez columnas.")
    lineas, vistos = [], set()
    for numero, fila in enumerate(filas, 2):
        if not any(v is not None for v in fila[:10]):
            continue
        fecha, proveedor, folio, monto, _, tax, _, centro, cuenta, _ = fila[:10]
        try:
            if not isinstance(fecha, date):
                fecha = date.fromisoformat(str(fecha))
            proveedor, centro, cuenta = (v.strip() if isinstance(v, str) else normalizar_id(v)
                                        for v in (proveedor, centro, cuenta))
            tax, folio = str(tax or "").strip(), str(folio or "").strip().upper()
            if str(UUID(folio)).upper() != folio or folio in vistos:
                raise ValueError("folio fiscal inválido o repetido")
            importe = Decimal(str(monto))
            if not importe.is_finite() or importe <= 0:
                raise ValueError("monto inválido")
            if not all((proveedor, tax, centro, cuenta)):
                raise ValueError("faltan ID Proveedor, Tax, Centro de Costo o Cuenta Contable")
            campos = (fecha.strftime("%d.%m.%Y"), proveedor, folio, f"{importe:.2f}", "X",
                      tax, "001", centro, cuenta, "T")
            if any(any(c in campo for c in "\t\r\n") for campo in campos):
                raise ValueError("hay una tabulación o un salto de línea dentro de una celda")
            vistos.add(folio)
            lineas.append("\t".join(campos))
        except (ValueError, ArithmeticError) as error:
            raise ValueError(f"Fila {numero}: {error}") from error
    if not lineas:
        raise ValueError("El Excel está vacío.")
    return ("\r\n".join(lineas) + "\r\n").encode("cp1252")
