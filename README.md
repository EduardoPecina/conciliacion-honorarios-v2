# Portal de honorarios · Customer Services

## Instalación en Windows

1. Descarga y extrae el ZIP del repositorio en la carpeta donde quieras conservar el portal.
2. Con Python 3 instalado, ejecuta **INSTALAR.bat** con doble clic. Instala las dependencias para tu usuario y crea en el escritorio el acceso directo **Honorarios - Customer Services**.
3. En adelante, abre el portal desde ese acceso directo. Si mueves la carpeta del programa, vuelve a ejecutar el instalador desde la nueva ubicación. `ABRIR_CUSTOMER_SERVICES.bat` también permite abrir el portal desde la carpeta.

Si Windows restringe la creación automática del acceso directo, el instalador abre el Explorador con `ABRIR_CUSTOMER_SERVICES.bat` seleccionado. Haz clic derecho y elige **Mostrar más opciones → Enviar a → Escritorio (crear acceso directo)**. En Windows 10, **Enviar a** suele aparecer directamente.

Consulta el [changelog](CHANGELOG.md) para ver los cambios de esta edición.

## Uso del portal

1. En **Validar y extraer XML**, carga XML o ZIP y elige el mes. El portal consulta el historial local de UUID. Para incorporar pagos, entra a **Historial de pagos** desde el menú lateral, selecciona el ZIP y el mes, y pulsa **Confirmar y registrar pagos**. El CSV adicional es opcional.
2. En **Generar TXT**, carga el catálogo de proveedores con la misma tabla de la versión de Finanzas. Descarga el avance en Excel, completa los datos administrativos y vuelve a subirlo para descargar el TXT. El folio es el UUID. La referencia de quincena es auxiliar y se calcula con la fecha que indiques antes de descargar el avance.
3. En **Administrar carpeta de XML**, carga un ZIP, indica los archivos que quieres quitar y descarga un ZIP nuevo.

Guarda el catálogo en `_Configuracion/CatalogoProveedoresTM26.xlsx`. El historial de pagos se conserva en esa misma carpeta. Los XML se procesan en memoria. [Configuración del catálogo y del historial](_Configuracion/README.md)
