"""Resumen fiscal y aclaraciones del catálogo para la revisión."""
from collections import Counter


def identificar(catalogo, rfc):
    ids = sorted({identificador for identificador, _ in catalogo.get(rfc, []) if identificador})
    if len(ids) == 1:
        return ids[0], ""
    if not ids:
        return "", "RFC sin registro en el catálogo"
    cantidad = "dos" if len(ids) == 2 else str(len(ids))
    return "", f"RFC con {cantidad} números de ID: {', '.join(ids)}. Revisar el catálogo de proveedores."


def preparar_resumen(filas, catalogo):
    detalle, incidencias = [], {}
    conteo = Counter()
    for original in filas:
        fila = dict(original)
        rfc = fila.get("RFCEmisor")
        identificador, aviso = identificar(catalogo, rfc) if catalogo is not None and rfc else ("", "")
        fila["IDProveedor"] = identificador
        if aviso:
            incidencias[rfc] = aviso
            fila["Observaciones"] = " | ".join(filter(None, (fila.get("Observaciones"), aviso)))
        conteo[fila["Resultado"]] += 1
        detalle.append(fila)
    return detalle, conteo, incidencias
