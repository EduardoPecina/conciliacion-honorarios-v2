# Portal de honorarios · Customer Services

## Instalación en Windows

1. Descarga y extrae el ZIP del repositorio en la carpeta donde quieras conservar el portal.
2. Con Python 3 instalado, ejecuta **INSTALAR.bat** con doble clic. Instala las dependencias para tu usuario y crea en el escritorio el acceso directo **Honorarios - Customer Services**.
3. En adelante, abre el portal desde ese acceso directo. Si mueves la carpeta del programa, vuelve a ejecutar el instalador desde la nueva ubicación. `ABRIR_CUSTOMER_SERVICES.bat` también permite abrir el portal desde la carpeta.

Consulta el [changelog](CHANGELOG.md) para ver los cambios de esta edición.

## Uso del portal

1. En **Validar y extraer XML**, carga XML individuales o ZIP y elige el mes de revisión. La consulta al SAT viene activada. Para verificar pagos anteriores, carga un CSV con las columnas `UUID` y `Periodo` en formato `AAAA-MM`. Usa el registro de periodos efectivamente procesados. Si es el primer periodo, marca la confirmación correspondiente.
2. En **Generar TXT**, carga el catálogo de proveedores con la misma tabla de la versión de Finanzas. Descarga el avance en Excel, completa los datos administrativos y vuelve a subirlo para descargar el TXT. El folio es el UUID. La referencia de quincena es auxiliar y se calcula con la fecha que indiques antes de descargar el avance.
3. En **Administrar carpeta de XML**, carga un ZIP, indica los archivos que quieres quitar y descarga un ZIP nuevo.

La revisión dura lo que dure la sesión del navegador. Los archivos de trabajo se procesan en memoria y los resultados se guardan donde elijas al descargarlos.
