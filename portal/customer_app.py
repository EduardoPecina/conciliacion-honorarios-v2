"""Portal independiente de Customer Services."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from honorarios import customer


def validar_xml():
    st.title("Validar y extraer XML")
    archivos = st.file_uploader("Facturas XML o ZIP", type=["xml", "zip"], accept_multiple_files=True)
    periodo = st.date_input("Mes de revisión (elige cualquier día del mes)").strftime("%Y-%m")
    historial = st.file_uploader("Historial de UUID de periodos anteriores", type=["csv"])
    primer_periodo = st.checkbox("Confirmo que no hay periodos anteriores registrados", disabled=historial is not None)
    consultar = st.checkbox("Consultar estado en el SAT", value=True)
    if st.button("Validar facturas", type="primary", disabled=not archivos):
        st.session_state.pop("revision", None)
        try:
            registro = customer.leer_historial(historial.getvalue()) if historial else {} if primer_periodo else None
            with st.spinner("Validando facturas…"):
                facturas, errores = customer.leer_archivos(archivos)
                filas = customer.validar(facturas, periodo, registro, consultar) + errores
        except Exception as error:
            st.error(str(error))
            return
        st.session_state.revision = (periodo, filas, registro is not None, consultar)
    if "revision" not in st.session_state:
        return
    mes, filas, con_historial, con_sat = st.session_state.revision
    st.caption(f"Resultado de la última revisión · {mes}")
    if not con_historial:
        st.warning("No se verificaron UUID de periodos anteriores. Carga el historial para comprobar duplicados.")
    if not con_sat:
        st.warning("Revisión sin consulta al SAT.")
    if not filas:
        st.info("Los archivos seleccionados no contienen facturas XML.")
        return
    columnas = list(dict.fromkeys(["Resultado", "ArchivoXML", "UUID", "RFCEmisor", "NombreEmisor", "Total",
                                  "SAT", "Motivos", "Observaciones"] + [k for fila in filas for k in fila]))
    st.dataframe([{k: fila.get(k) for k in columnas} for fila in filas], hide_index=True)
    reporte = customer.excel(columnas, [tuple(fila.get(k) for k in columnas) for fila in filas], "Validación XML")
    st.download_button("Descargar resultados", reporte, f"validacion-{mes}.xlsx")


def generar_txt():
    st.title("Generar TXT")
    revision = st.session_state.get("revision")
    if revision and any(f["Resultado"] == "✓ Apto" for f in revision[1]):
        st.caption(f"Facturas aptas de la revisión {revision[0]}")
        catalogo = st.file_uploader("Catálogo de proveedores", type=["xlsx"])
        fecha = st.date_input("Fecha de pago (opcional para el avance)", value=None)
        if catalogo:
            try:
                proveedores = customer.proveedores(catalogo.getvalue())
                sin_id = sorted({f["RFCEmisor"] for f in revision[1] if f["Resultado"] == "✓ Apto"
                                 and len(proveedores.get(f["RFCEmisor"], [])) != 1})
                if sin_id:
                    st.warning("Completa el ID en Excel para los RFC sin coincidencia única: " + ", ".join(sin_id))
                st.download_button("Descargar avance con folios fiscales",
                                   customer.avance(revision[1], proveedores, fecha), "avance-txt.xlsx")
            except Exception as error:
                st.error(str(error))
    else:
        st.info("Valida los XML para preparar un avance con las facturas aptas.")
    st.caption("Completa en Excel la fecha, Tax, Centro de Costo y Cuenta Contable antes de generar el TXT.")
    completo = st.file_uploader("Excel completado", type=["xlsx"], key="excel-completado")
    if completo:
        try:
            txt = customer.txt_final(completo.getvalue())
            st.download_button("Descargar TXT", txt, "honorarios.txt", mime="text/plain")
        except Exception as error:
            st.error(str(error))


st.set_page_config(page_title="Honorarios · Customer Services", page_icon="🩺", layout="wide")
st.navigation([
    st.Page(validar_xml, title="Validar y extraer XML", icon="✅", default=True),
    st.Page(generar_txt, title="Generar TXT", icon="📄"),
    st.Page("paginas/administrar_xml.py", title="Administrar carpeta de XML", icon="🗂️"),
]).run()
