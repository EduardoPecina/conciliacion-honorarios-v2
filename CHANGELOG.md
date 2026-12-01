# Cambios · Customer Services

## 1.0.2 · 2026-12-01

- Instalacion.txt queda en la carpeta del programa del escritorio después de instalar o actualizar. Se conserva el diagnóstico de respaldo si el escritorio no está disponible.

## 1.0.1 · 2026-12-01

- El instalador reemplaza Instalacion.txt en cada intento y muestra dónde encontrar el diagnóstico si falla.

## 1.0.0 · 2026-12-01

- Primera versión numerada de Customer Services. El menú lateral muestra la versión instalada para identificarla en los reportes de errores.

## 2026-12-01 · Periodo de revisión y controles azules

- La validación recuerda comprobar que los XML correspondan al mes seleccionado. El instalador incluye la configuración de Streamlit con el azul del portal y el límite de carga de 500 MB por archivo.

## 2026-12-01 · Instrucciones para llenar la plantilla

- Generar TXT muestra los pasos de captura junto a la descarga de la plantilla y la carga del Excel terminado.

## 2026-12-01 · Plantilla descargable

- Generar TXT vuelve a ofrecer la plantilla vacía junto a la carga del Excel completado.

## 2026-12-01 · Generar TXT desde el Excel completado

- La pestaña muestra una sola carga de Excel y habilita la descarga del TXT cuando el archivo pasa las validaciones.

## 2026-12-01 · IDProveedor sin RFC

- Se identifican en el catálogo los ID sin RFC. Una coincidencia por nombre sirve para aclarar la incidencia y no autoriza un pago. El TXT también verifica los ID sin RFC antes de descargar.

## 2026-12-01 · IDProveedor obligatorio para aprobar

- Una factura fiscalmente apta queda detenida si el catálogo no permite confirmar un único IDProveedor. El resumen, el reporte y el avance de pagos aplican esta regla.

## 2026-12-01 · Plantilla de Generar TXT

- Se recuperaron las instrucciones de captura y el Excel vacío descargable con las diez columnas autorizadas. La exportación conserva los ceros iniciales en los códigos capturados como texto.

## 2026-12-01 · Resumen y aclaraciones del catálogo

- La revisión presenta totales por estatus antes de la descarga. Los RFC con varios ID muestran los números en conflicto en el portal y en las observaciones del Excel.

## 2026-12-01 · Duplicados e IDProveedor

- La validación utiliza el historial local de pagos. Los XML aptos repetidos se identifican como Apto (Duplicado) y generan un solo renglón por UUID en el avance. El Excel incluye el IDProveedor del catálogo junto al RFC del emisor.

## 2026-12-01 · Excel de validación

- El reporte agrupa los datos fiscales y los importes, calcula la base después de descuento y usa colores por Status. Motivos y Observaciones cierran cada fila.

## 2026-12-01 · Periodo y avance de la revisión

- Se recuperaron los selectores de año y mes y la confirmación de periodos anteriores. La revisión muestra el avance de la consulta al SAT y el número de facturas validadas.

## 2026-12-01 · Aviso final de cierre

- Al confirmar el cierre, la pestaña muestra cómo volver a abrir el Validador de Honorarios desde el escritorio. El mensaje permanece visible al detenerse el servidor.

## 2026-12-01 · Actualización desde el ZIP

- La instalación actualiza el portal del escritorio sin copiar ni sobrescribir los archivos de lotes en esa carpeta. El acceso directo abre el programa mediante Python.

## 2026-12-01 · Cerrar portal

- La barra lateral permite cerrar el servidor local de Customer Services desde cualquier página, con confirmación para proteger el trabajo en curso.

## 2026-12-01 · Arranque desde el escritorio

- El acceso directo y el BAT esperan a que el servidor local responda, abren el navegador y reutilizan la instancia existente. Los fallos de arranque se muestran en una ventana.

## 2026-12-01 · Identidad visual

- El acceso directo usa un icono de Windows generado a partir del logo de la empresa. Las cuatro páginas comparten el logo en la cabecera, el menú y la pestaña.

## 2026-12-01 · Carpeta del programa en el escritorio

- El instalador copia el portal y su configuración al escritorio, conserva los datos existentes y apunta el acceso directo a la copia instalada.

## 2026-12-01 · Validador de Honorarios en el escritorio

- El instalador crea automáticamente el acceso directo de Customer Services con la API de Windows, incluso cuando PowerShell opera en modo restringido.

## 2026-12-01 · Instalación con PowerShell restringido

- Cuando Windows restringe la creación automática del acceso directo, el instalador confirma que las dependencias están instaladas y abre el Explorador para terminar desde el menú contextual.

## 2026-12-01 · Historial de pagos en el menú lateral

- El registro de pagos tiene una pantalla propia con tres pasos para cargar el ZIP, elegir el mes y confirmar. La pantalla muestra cuántas facturas se agregaron y cuántas estaban repetidas.

## 2026-12-01 · Catálogo e historial local

- El generador lee el catálogo de proveedores de `_Configuracion` para obtener el ID y nombre por RFC del emisor.
- Los ZIP de facturas aprobadas o pagadas se registran por acción del analista en una base de UUID. Los duplicados se omiten y los pagos registrados se comprueban al validar y al generar el TXT.

## 2026-12-01 · Instalación en Windows

- Se agregó `INSTALAR.bat` para instalar las dependencias de Python y crear el acceso directo **Honorarios - Customer Services** en el escritorio del usuario.
- Se agregaron las instrucciones de instalación y de apertura desde el escritorio.

## 2026-12-01 · Primera edición de Customer Services

- Se sustituyó el conciliador por un validador y extractor de CFDI 4.0 a partir de XML o ZIP. La revisión clasifica las facturas, muestra los motivos y permite descargar los resultados en Excel.
- Se retiraron el cruce contra el TXT y la integración con SAP. Se conservó la configuración de la consulta al SAT. El historial de UUID se carga por CSV para revisar periodos anteriores.
- Se agregó el avance de TXT en Excel con folio fiscal, monto y proveedor identificado por RFC. El TXT final exporta las diez columnas autorizadas.
- Se conservó la administración de XML en ZIP. Los archivos de trabajo se procesan en memoria y las salidas se descargan desde el navegador.
