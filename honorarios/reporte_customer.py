"""Reporte de validación para Customer Services."""
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# Cada bloque comparte color de encabezado. Los campos de trazabilidad quedan antes de los importes.
BLOQUES = (
    ("305496", (("Resultado", "Status"), ("SAT", "Estado SAT"), ("UUID", "Folio fiscal (UUID)"),
                ("ArchivoXML", "Archivo XML"))),
    ("176B72", (("IDProveedor", "IDProveedor"), ("RFCEmisor", "RFC del emisor"), ("NombreEmisor", "Nombre del emisor"),
                ("RegimenEmisor", "Régimen del emisor"), ("RFCReceptor", "RFC del receptor"),
                ("NombreReceptor", "Nombre del receptor"), ("RegimenReceptor", "Régimen del receptor"),
                ("CPReceptor", "CP del receptor"))),
    ("495879", (("FechaXML", "Fecha de factura"), ("Version", "Versión CFDI"),
                ("TipoComprobante", "Tipo de comprobante"), ("UsoCFDI", "Uso de CFDI"),
                ("MetodoPago", "Método de pago"), ("FormaPago", "Forma de pago"), ("Moneda", "Moneda"),
                ("IVAExento", "IVA exento"), ("SelloFinal", "Terminación del sello"),
                ("TotalTexto", "Total original (texto XML)"))),
    ("216546", (("SubTotal", "Subtotal"), ("Descuento", "Descuento"), ("Base", "Base después de descuento"),
                ("IVA", "IVA trasladado"), ("ImporteConIVA", "Base más IVA"), ("RetISR", "ISR retenido"),
                ("RetIVA", "IVA retenido"), ("OtrosImpuestos", "Otros impuestos"), ("Total", "Total de factura"))),
    ("635486", (("SumaConceptos", "Suma de conceptos"), ("DifTotalXML", "Diferencia del total"),
                ("DifTrasladosConceptos", "Diferencia de traslados en conceptos"),
                ("DifRetencionesConceptos", "Diferencia de retenciones en conceptos"),
                ("DifTrasladosDeclarados", "Diferencia de traslados declarados"),
                ("DifRetencionesDeclarados", "Diferencia de retenciones declaradas"))),
    ("305496", (("Motivos", "Motivos"), ("Observaciones", "Observaciones"))),
)
COLORES = {"Apto (Duplicado)": "C6EFCE", "✓ Apto": "C6EFCE", "Detener": "F8CBAD", "Rechazar": "FFC7CE",
           "Pendiente SAT": "FFEB9C", "Pendiente historial": "FFEB9C",
           "Vigente": "C6EFCE", "Cancelado": "FFC7CE", "No encontrado": "FFEB9C",
           "Sin consulta": "FFEB9C", "Sin respuesta": "FFEB9C"}


def reporte_validacion(filas):
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Validación XML"
    hoja.freeze_panes = "B2"
    hoja.sheet_view.showGridLines = False
    claves = []
    anchos = []
    monetarios = {clave for _, bloque in BLOQUES[3:5] for clave, _ in bloque}
    for color, bloque in BLOQUES:
        for clave, titulo in bloque:
            claves.append(clave)
            celda = hoja.cell(1, len(claves), titulo)
            celda.fill = PatternFill("solid", fgColor=color)
            celda.font = Font(bold=True, color="FFFFFF")
            anchos.append(len(titulo) + 5)
    hoja.row_dimensions[1].height = 28
    for numero, original in enumerate(filas, 2):
        fila = dict(original)
        if fila.get("SubTotal") is not None and fila.get("Descuento") is not None:
            fila["Base"] = fila["SubTotal"] - fila["Descuento"]
        for indice, clave in enumerate(claves):
            valor = fila.get(clave)
            celda = hoja.cell(numero, indice + 1, valor)
            if isinstance(valor, str):
                celda.data_type = "s"
            if clave in monetarios:
                celda.number_format = "#,##0.00;[Red](#,##0.00);0.00"
            if clave in ("Motivos", "Observaciones"):
                celda.alignment = Alignment(wrap_text=True, vertical="top")
            color = COLORES.get(valor) if clave in ("Resultado", "SAT") else None
            if color or numero % 2 == 0:
                celda.fill = PatternFill("solid", fgColor=color or "F1F5FA")
            anchos[indice] = max(anchos[indice], min(60, len(str(valor or "")) + 3))
    for indice, ancho in enumerate(anchos, 1):
        hoja.column_dimensions[get_column_letter(indice)].width = max(12, ancho)
    hoja.auto_filter.ref = hoja.dimensions
    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()
