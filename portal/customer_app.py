"""Portal independiente de Customer Services."""

from datetime import date
import base64
import os
import sys
from threading import Timer
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import html as mostrar_html

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from honorarios import customer, registro_pagos
from honorarios.resumen_customer import preparar_resumen, identificar, revisar_ids_sin_rfc
from honorarios.reporte_customer import reporte_validacion


def historial_pagos():
    st.title("Historial de pagos")
    st.write("Usa esta sección cuando las facturas ya estén aprobadas o pagadas. Así el portal podrá avisarte si vuelven a presentarse.")
    pagados = st.file_uploader("1. Selecciona el ZIP con los XML aprobados o pagados", type=["zip"])
    fecha = st.date_input("2. Elige una fecha del mes en que se aprobaron o pagaron")
    periodo = fecha.strftime("%Y-%m")
    if pagados:
        st.write(f"Vas a registrar {pagados.name} en el periodo {fecha:%m/%Y}.")
    if st.button("3. Confirmar y registrar pagos", type="primary", disabled=pagados is None):
        try:
            nuevos, repetidos = registro_pagos.registrar_zip(pagados.name, pagados.getvalue(), periodo)
            st.session_state.pop("revision", None)
            st.success(f"Registro completado. Facturas nuevas: {nuevos}. Repetidas que se omitieron: {repetidos}.")
        except Exception as error:
            st.error(f"No se pudo registrar el ZIP. {error}")


def validar_xml():
    st.title("Validar y extraer XML")
    hoy = date.today()
    nombres = "Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre".split()
    col_anio, col_mes = st.columns(2)
    anio = col_anio.selectbox("Año", [hoy.year - 1, hoy.year], index=1)
    meses = list(range(1, (hoy.month if anio == hoy.year else 12) + 1))
    if st.session_state.get("mes_revision") not in meses:
        st.session_state.mes_revision = meses[-1]
    mes = col_mes.selectbox("Mes", meses, key="mes_revision", format_func=lambda n: nombres[n - 1])
    periodo = f"{anio}-{mes:02d}"
    st.caption(f"Hoy es {hoy.day} de {nombres[hoy.month - 1].lower()} de {hoy.year}.")
    confirmado = True
    if (anio, mes) != (hoy.year, hoy.month):
        st.warning(f"{nombres[mes - 1]} de {anio} no es el mes vigente.")
        confirmado = st.checkbox(f"Sí, quiero revisar {nombres[mes - 1].lower()} de {anio}", key=f"confirmar-{periodo}")
    archivos = st.file_uploader("Facturas XML o ZIP", type=["xml", "zip"], accept_multiple_files=True)
    st.page_link(pagina_historial, label="Registrar un ZIP de facturas ya aprobadas o pagadas")
    consultar = st.checkbox("Consultar estado en el SAT", value=True)
    if st.button("Validar facturas", type="primary", disabled=not archivos or not confirmado):
        st.session_state.pop("revision", None)
        st.session_state.pop("filas_para_avance", None)
        try:
            registro = registro_pagos.registrados()
            with st.spinner("Validando facturas…"):
                facturas, errores = customer.leer_archivos(archivos)
                barra_sat = st.progress(0, text="Consulta al SAT") if consultar else None
                barra_xml = st.progress(0, text="Validación de facturas")

                def avance_sat(hechas, total):
                    barra_sat.progress(hechas / total, text=f"Consulta al SAT: {hechas}/{total} UUID")

                def avance_xml(hechas, total):
                    if hechas == total or hechas % max(1, total // 100) == 0:
                        barra_xml.progress(hechas / total, text=f"Validación de facturas: {hechas}/{total}")

                def fin_sat(resumen):
                    barra_sat.empty()
                    st.caption(resumen)

                filas = customer.validar(facturas, periodo, registro, consultar,
                                         avance_sat, avance_xml, fin_sat) + errores
                if not facturas:
                    barra_xml.empty()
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
    try:
        catalogo = customer.proveedores(registro_pagos.CATALOGO.read_bytes())
    except Exception as error:
        catalogo = None
        st.warning(f"No se pudo leer el catálogo de proveedores. Los ID quedarán vacíos. {error}")
    filas, conteo, incidencias = preparar_resumen(filas, catalogo)
    st.session_state.filas_para_avance = filas
    st.subheader("Resumen de la revisión")
    st.caption(f"Periodo {mes} · Conteo por archivo XML")
    tarjetas = st.columns(5)
    aptos = sum(conteo[estado] for estado in customer.APTOS)
    for tarjeta, (etiqueta, valor) in zip(tarjetas, (
        ("XML revisados", len(filas)), ("✅ Aptos", aptos),
        ("⛔ Rechazar", conteo["Rechazar"]), ("✋ Detener", conteo["Detener"]),
        ("⏳ Pendientes", sum(n for estado, n in conteo.items() if estado.startswith("Pendiente"))),
    )):
        tarjeta.metric(etiqueta, valor)
    if conteo["Apto (Duplicado)"]:
        st.caption(f"Entre los aptos hay {conteo['Apto (Duplicado)']} archivos marcados como duplicados.")
    if incidencias:
        st.subheader("Aclaraciones del catálogo")
        st.caption("Revisa estos RFC antes de asignar el IDProveedor del pago.")
        st.dataframe([{"RFC del médico": rfc, "Aclaración": aviso}
                      for rfc, aviso in sorted(incidencias.items())], hide_index=True)
    if catalogo and catalogo.get(""):
        with st.expander(f"IDProveedor sin RFC en el catálogo ({len(catalogo[''])})"):
            st.dataframe([{"IDProveedor": proveedor, "Nombre en catálogo": nombre}
                          for proveedor, nombre in catalogo[""]], hide_index=True)
    reporte = reporte_validacion(filas)
    st.download_button("Descargar resultados en Excel", reporte, f"validacion-{mes}.xlsx")
    st.subheader("Detalle por XML")
    columnas = list(dict.fromkeys(["Resultado", "ArchivoXML", "UUID", "IDProveedor", "RFCEmisor", "NombreEmisor", "Total",
                                  "SAT", "Motivos", "Observaciones"] + [k for fila in filas for k in fila]))
    st.dataframe([{k: fila.get(k) for k in columnas} for fila in filas], hide_index=True)



def generar_txt():
    st.title("Generar TXT")
    st.caption("Prepara el Excel de las facturas listas para pagar y súbelo aquí para generar el TXT.")
    with st.expander("¿Cómo armo el Excel?", expanded=True):
        st.markdown(
            "1. Valida los XML y descarga el **avance con folios fiscales**, o usa la plantilla vacía para capturar las filas.\n"
            "2. Conserva los encabezados de A a J y usa una fila por factura aprobada. El **Folio** es el UUID completo. "
            "Revisa el ID del proveedor y el monto, y completa Fecha, Tax, Centro de Costo y Cuenta Contable.\n"
            "3. Las columnas fijas llevan **X**, **001** y **T**. Guarda el Excel y súbelo en **Excel completado**. "
            "El TXT exporta las diez columnas autorizadas. El nombre del médico, RFC y referencia del avance son auxiliares."
        )
    st.download_button("Descargar plantilla vacía", customer.plantilla_txt(),
                       file_name="Plantilla_TXT_Customer_Services.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    revision = st.session_state.get("revision")
    aprobadas = [f for f in st.session_state.get("filas_para_avance", []) if f["Resultado"] in customer.APTOS]
    if revision and aprobadas:
        st.caption(f"Facturas aptas de la revisión {revision[0]}")
        ruta = registro_pagos.CATALOGO
        st.caption(f"Catálogo de proveedores: _Configuracion/{ruta.name}")
        catalogo = st.file_uploader("Usar otro catálogo en esta sesión (opcional)", type=["xlsx"])
        fecha = st.date_input("Fecha de pago (opcional para el avance)", value=None)
        if catalogo or ruta.is_file():
            try:
                proveedores = customer.proveedores(catalogo.getvalue() if catalogo else ruta.read_bytes())
                sin_id = sorted({f["RFCEmisor"] for f in aprobadas
                                 if not identificar(proveedores, f["RFCEmisor"])[0]})
                if sin_id:
                    st.warning("Estos médicos quedan fuera del avance porque su IDProveedor no se pudo confirmar.")
                    st.dataframe([{"RFC del médico": rfc, "Aclaración": identificar(proveedores, rfc)[1]}
                                  for rfc in sin_id], hide_index=True)
                st.download_button("Descargar avance con folios fiscales",
                                   customer.avance(aprobadas, proveedores, fecha), "avance-txt.xlsx")
            except Exception as error:
                st.error(str(error))
        else:
            st.info("Coloca el catálogo en _Configuracion o selecciónalo arriba.")
    else:
        st.info("Valida los XML para preparar un avance con las facturas aptas.")
    st.caption("Completa en Excel la fecha, Tax, Centro de Costo y Cuenta Contable antes de generar el TXT.")
    completo = st.file_uploader("Excel completado", type=["xlsx"], key="excel-completado")
    if completo:
        try:
            txt = customer.txt_final(completo.getvalue())
            revisar_ids_sin_rfc(txt, customer.proveedores(registro_pagos.CATALOGO.read_bytes()))
            historial_pago = registro_pagos.registrados()
            if any(linea.split("\t")[2] in historial_pago for linea in txt.decode("cp1252").splitlines()):
                raise ValueError("El Excel contiene un UUID que ya fue aprobado o pagado. Revisa el lote.")
            st.download_button("Descargar TXT", txt, "honorarios.txt", mime="text/plain")
        except Exception as error:
            st.error(str(error))


logo = Path(__file__).resolve().parent / "recursos" / "logo.png"
st.set_page_config(page_title="Validador de Honorarios", page_icon=str(logo), layout="wide")
st.logo(str(logo), icon_image=str(logo))

pagina_historial = st.Page(historial_pagos, title="Historial de pagos")
pagina = st.navigation([
    st.Page(validar_xml, title="Validar y extraer XML", default=True),
    st.Page(generar_txt, title="Generar TXT"),
    st.Page("paginas/administrar_xml.py", title="Administrar carpeta de XML"),
    pagina_historial,
])
if st.sidebar.button("Cerrar portal"):
    st.session_state.confirmar_cierre = True
if st.session_state.get("confirmar_cierre"):
    st.warning("Se cerrará Customer Services en todas las pestañas de esta PC. Descarga lo que quieras conservar.")
    confirmar, cancelar = st.columns(2)
    if confirmar.button("Sí, cerrar portal", type="primary"):
        mostrar_html((logo.parent / "cierre.html").read_text(encoding="utf-8"), height=320)
        Timer(1.5, os._exit, args=(0,)).start()
    if cancelar.button("Seguir trabajando"):
        st.session_state.pop("confirmar_cierre", None)
        st.rerun()
    st.stop()

imagen = base64.b64encode(logo.read_bytes()).decode("ascii")
st.html(
    f'<img src="data:image/png;base64,{imagen}" alt="Logo de la empresa" '
    'style="width:220px;max-width:100%;height:auto;background:white;border-radius:6px">',
)
pagina.run()
