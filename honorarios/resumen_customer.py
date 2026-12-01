"""Resumen fiscal y aclaraciones del catálogo para la revisión."""
from collections import Counter
from .customer import APTOS
from .utilidades import normalizar_nombre, normalizar_id


def identificar(catalogo, rfc):
    ids = sorted({identificador for identificador, _ in catalogo.get(rfc, []) if identificador})
    if len(ids) == 1:
        return ids[0], ""
    if not ids:
        return "", "No hay IDProveedor registrado para este RFC. Revisar el alta del médico en el catálogo antes de procesar el pago."
    cantidad = "dos" if len(ids) == 2 else str(len(ids))
    return "", f"RFC con {cantidad} números de ID: {', '.join(ids)}. Revisar el catálogo de proveedores."


def preparar_resumen(filas, catalogo):
    detalle, incidencias = [], {}
    conteo = Counter()
    sin_rfc_por_nombre = {}
    for proveedor, nombre in (catalogo or {}).get("", []):
        clave = normalizar_nombre(nombre)
        if clave:
            sin_rfc_por_nombre.setdefault(clave, set()).add(proveedor)
    for original in filas:
        fila = dict(original)
        rfc = fila.get("RFCEmisor")
        identificador, aviso = identificar(catalogo, rfc) if catalogo is not None and rfc else ("", "")
        if rfc and catalogo is not None and not catalogo.get(rfc):
            posibles = sin_rfc_por_nombre.get(normalizar_nombre(fila.get("NombreEmisor")), set())
            if posibles:
                aviso = ("IDProveedor sin RFC en el catálogo. Coincidencia por nombre con: "
                         + ", ".join(sorted(posibles))
                         + ". Confirmar la identidad y completar el RFC antes de procesar el pago.")
        fila["IDProveedor"] = identificador
        if not identificador and fila["Resultado"] in APTOS:
            fila["Resultado"] = "Detener"
            if not aviso:
                aviso = "No se pudo verificar el IDProveedor en el catálogo. Revisar el catálogo antes de procesar el pago."
            fila["Motivos"] = " | ".join(filter(None, (fila.get("Motivos"), "IDProveedor sin confirmar")))
        if aviso:
            incidencias[rfc] = aviso
            fila["Observaciones"] = " | ".join(filter(None, (fila.get("Observaciones"), aviso)))
        conteo[fila["Resultado"]] += 1
        detalle.append(fila)
    return detalle, conteo, incidencias


def revisar_ids_sin_rfc(txt, catalogo):
    sin_rfc = {normalizar_id(proveedor) for proveedor, _ in catalogo.get("", [])}
    for numero, linea in enumerate(txt.decode("cp1252").splitlines(), start=2):
        proveedor = linea.split("\t")[1]
        if normalizar_id(proveedor) in sin_rfc:
            raise ValueError(f"Fila {numero}: el IDProveedor {proveedor} no tiene RFC en el catálogo. "
                             "Completar el RFC antes de procesar el pago.")
