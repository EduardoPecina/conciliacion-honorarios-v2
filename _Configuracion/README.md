# Configuración de Customer Services

Coloca aquí el archivo local `CatalogoProveedoresTM26.xlsx`. Debe contener una tabla de Excel llamada `Catalogo` con las columnas `RFC`, `IDProveedor` y `Nombre`. El portal busca el RFC del emisor en esa tabla para obtener el ID y el nombre del médico.

El botón **Registrar estos UUID en el historial** crea o actualiza `HistorialUUID.sqlite` en esta carpeta. Conserva ese archivo entre actualizaciones. El historial pertenece a esta instalación.
