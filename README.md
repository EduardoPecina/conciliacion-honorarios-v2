# Portal de honorarios · Customer Services

## Instalación en Windows

1. Descarga y extrae el ZIP. Ejecuta **INSTALAR.bat** desde la carpeta extraída.
2. El instalador copia el programa a **Escritorio → Validador de Honorarios - Customer Services**, incluidas las carpetas `portal`, `honorarios` y `_Configuracion`. Al actualizar conserva el catálogo y el historial de esa instalación.
3. Abre **Validador de Honorarios** desde el acceso directo del escritorio.

Consulta el [changelog](CHANGELOG.md) para ver los cambios de esta edición.

## Uso del portal

1. En **Validar y extraer XML**, carga XML o ZIP y elige el mes. El portal consulta el historial local de UUID. Para incorporar pagos, entra a **Historial de pagos** desde el menú lateral, selecciona el ZIP y el mes, y pulsa **Confirmar y registrar pagos**. El CSV adicional es opcional.
2. En **Generar TXT**, carga el catálogo de proveedores con la misma tabla de la versión de Finanzas. Descarga el avance en Excel, completa los datos administrativos y vuelve a subirlo para descargar el TXT. El folio es el UUID. La referencia de quincena es auxiliar y se calcula con la fecha que indiques antes de descargar el avance.
3. En **Administrar carpeta de XML**, carga un ZIP, indica los archivos que quieres quitar y descarga un ZIP nuevo.

Guarda el catálogo en `_Configuracion/CatalogoProveedoresTM26.xlsx`. El historial de pagos se conserva en esa misma carpeta. Los XML se procesan en memoria. [Configuración del catálogo y del historial](_Configuracion/README.md)
