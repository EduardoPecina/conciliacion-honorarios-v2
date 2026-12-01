# Portal de honorarios · Customer Services

Con Python instalado, ejecuta `python -m pip install -r requirements-customer.txt` una vez. Abre el portal con `ABRIR_CUSTOMER_SERVICES.bat`.

1. En **Validar y extraer XML**, carga XML individuales o ZIP y elige el mes de revisión. La consulta al SAT viene activada. Para verificar pagos anteriores, carga un CSV con las columnas `UUID` y `Periodo` en formato `AAAA-MM`. Usa el registro de periodos efectivamente procesados. Si es el primer periodo, marca la confirmación correspondiente.
2. En **Generar TXT**, carga el catálogo de proveedores con la misma tabla de la versión de Finanzas. Descarga el avance en Excel, completa los datos administrativos y vuelve a subirlo para descargar el TXT. El folio es el UUID. La referencia de quincena es auxiliar y se calcula con la fecha que indiques antes de descargar el avance.
3. En **Administrar carpeta de XML**, carga un ZIP, indica los archivos que quieres quitar y descarga un ZIP nuevo.

La revisión dura lo que dure la sesión del navegador. Los archivos de trabajo se procesan en memoria y los resultados se guardan donde elijas al descargarlos.
