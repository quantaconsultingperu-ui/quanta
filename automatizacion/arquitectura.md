# Arquitectura de Automatización Contable (Fase 1 a 3)

## Visión General
Esta carpeta contiene los scripts y configuraciones necesarios para automatizar el llenado de los formatos en Google Sheets (Preliminar, Libro de Compras y Libro de Ventas) a partir de los reportes TXT descargados desde el portal SIRE de SUNAT.

## Componentes

### 1. `input_mes_año.md`
Es el archivo de configuración base que el usuario creará para cada declaración. Actúa como el puente de comunicación entre el humano y el script. Contendrá metadatos como:
- URLs de los 3 Google Sheets a trabajar.
- Rutas locales de los archivos TXT (Ventas y Compras) descargados del SIRE.
- Variables del mes, año y RUC de la empresa.

### 2. `orquestador.py`
Script desarrollado en Python encargado de ejecutar el flujo ETL (Extract, Transform, Load):
- **Extract:** Lee el `.md` para obtener las rutas y abre los TXT de SUNAT y se autentica contra la API de Google Sheets usando las `credenciales_google.json`.
- **Transform:** Procesa las columnas del SIRE (usando `pandas`), limpiando nulos, formateando fechas y ajustando la estructura para que coincida exactamente con las columnas esperadas en las plantillas.
- **Load:** Inserta la data ya transformada de forma masiva en las pestañas correspondientes de los Google Sheets.

## Flujo de Ejecución Esperado
1. El contador descarga los `.txt` del SIRE de manera manual o a través del script existente.
2. El contador duplica el archivo `input_plantilla.md` y lo renombra como `input_022026.md`, llenando los links de los Sheets correspondientes a esa empresa y mes.
3. El contador ejecuta el comando `python orquestador.py input_022026.md`.
4. El orquestador notifica el progreso en consola y llena automáticamente los Google Sheets sin desconfigurar sus fórmulas o estilos visuales.
