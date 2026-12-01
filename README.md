# Portal de honorarios · Customer Services

## Instalación en Windows

1. Descarga y extrae el ZIP. Ejecuta **INSTALAR.bat** desde la carpeta extraída.
2. El instalador copia el programa a **Escritorio → Validador de Honorarios - Customer Services**, incluidas las carpetas `portal`, `honorarios` y `_Configuracion`. Al actualizar conserva el catálogo y el historial de esa instalación.
3. Abre **Validador de Honorarios** desde el acceso directo del escritorio.

Al terminar, abre **Escritorio → Validador de Honorarios - Customer Services → Instalacion.txt** para consultar o compartir el registro del último intento. Cada actualización lo reemplaza. Si Windows impide copiarlo al escritorio, el instalador indica la ruta de respaldo en `%LOCALAPPDATA%\Validador de Honorarios`.

Consulta el [changelog](CHANGELOG.md) para ver los cambios de esta edición.

## Uso del portal

1. En **Validar y extraer XML**, carga XML o ZIP y elige el mes. El portal consulta el historial local de UUID. Para incorporar pagos, entra a **Historial de pagos** desde el menú lateral, selecciona el ZIP y el mes, y pulsa **Confirmar y registrar pagos**.
2. En **Generar TXT**, sigue las instrucciones de captura, descarga la plantilla vacía si la necesitas y sube el Excel completado y descarga el TXT cuando pase las validaciones.
3. En **Administrar carpeta de XML**, carga un ZIP, indica los archivos que quieres quitar y descarga un ZIP nuevo.

Guarda el catálogo en `_Configuracion/CatalogoProveedoresTM26.xlsx`. El historial de pagos se conserva en esa misma carpeta. Los XML se procesan en memoria. [Configuración del catálogo y del historial](_Configuracion/README.md)
