# 🚀 Quanta Consulting - Sistema de Automatización Contable y Financiera

Este repositorio contiene la arquitectura y el código fuente del ecosistema operativo de **Quanta Consulting**, diseñado para agilizar, automatizar y estandarizar el procesamiento de información contable utilizando inteligencia artificial (OpenAI) y herramientas de Google Workspace (Drive, Sheets).

---

## 🎯 Objetivo del Sistema

El objetivo principal es **eliminar el trabajo manual** en la digitación, clasificación y estructuración de los registros de compras y ventas descargados desde la SUNAT (Sistema Integrado de Registros Electrónicos - SIRE). 

El sistema busca:
1. Extraer masivamente la información de TXTs contables.
2. Identificar y asignar automáticamente las cuentas del Plan Contable General Empresarial (PCGE 2019) según la glosa y la industria del cliente usando IA.
3. Inyectar estos datos limpios en plantillas maestras ("Preliminares") en Google Sheets, garantizando que se conserven todas las fórmulas de cálculos de impuestos, retenciones y planillas.
4. Proveer un **Dashboard Interactivo** donde el equipo contable puede gestionar clientes y periodos de forma visual y con un solo clic.

---

## 🏗️ Arquitectura del Proyecto

El proyecto está diseñado bajo un enfoque modular, dividiendo la interfaz de usuario de los motores de procesamiento en segundo plano:

### 1. Interfaz de Usuario (Dashboard)
- **Tecnología:** Streamlit (`app.py`).
- **Función:** Actúa como panel de control. Los analistas contables seleccionan el cliente, el año y el mes a trabajar.
- **Acciones:** Desde aquí se crean las carpetas en Drive, se generan los archivos de configuración en Markdown (`input_MM_YYYY.md`) y se da la orden de disparar el "Preliminar".

### 2. Motor de Orquestación y APIs de Google
- **Tecnología:** Python (`utils.py`, `google_drive_utils.py`), Google Drive API v3, Google Sheets API v4.
- **Función:** Generación de infraestructura "On-Demand".
- **Flujo:** Cuando un usuario ingresa a un mes nuevo en el Dashboard, el sistema clona automáticamente un `TEMPLATE MAESTRO` (que contiene +500 fórmulas complejas) en la carpeta del cliente en Drive, y renombra las pestañas y variables (ej. "Preliminar - Pixelito JULIO 2026").

### 3. Pipeline ETL y Motor de Inteligencia Artificial
- **Tecnología:** Python (`orquestador.py`, `open_ai.py`), Pandas, OpenAI GPT-4o-mini.
- **Función:** El "Cerebro" contable.
- **Flujo de Ejecución:**
  1. **Lectura:** Carga los archivos `.txt` de Compras y Ventas del SIRE.
  2. **Clasificación IA:** Analiza cada transacción. Evalúa la industria del cliente y el detalle del gasto para predecir la cuenta PCGE a utilizar, junto con una justificación ("Glosa").
  3. **Limpieza y Escritura:** Se conecta al Google Sheet generado, borra la data basura (preservando las fórmulas originales de la SUNAT y de liquidación) e inyecta los nuevos registros a partir de la fila 2.
  4. **Fórmulas Dinámicas:** Inyecta fórmulas sumatorias dinámicas (`=SUM()`) exactamente en la base de los nuevos datos insertados, asegurando que las integraciones numéricas del archivo sigan funcionando a la perfección.

---

## ⚙️ Funcionamiento del Sistema (Paso a Paso)

1. **Creación del Cliente y Periodo:**
   - El analista usa el **Dashboard (Streamlit)** para navegar a `Cliente X -> Año 2026 -> Mes de Enero`.
   - Si la carpeta de "Enero" no existe en Google Drive, el script (`utils.py`) la crea, duplica el template de preliminar contable y genera un `input_01_2026.md` local donde se vincula el ID del Sheet recién creado.

2. **Carga de Archivos SIRE:**
   - El equipo descarga de SUNAT los `.txt` de compras y ventas, y los guarda en la carpeta local correspondiente del mes.

3. **Ejecución del Preliminar:**
   - Desde el Dashboard, el usuario hace clic en el botón **"🚀 Realizar Preliminar"**.
   - Esto desencadena el `orquestador.py`, que lee los `.txt` locales.

4. **Procesamiento de IA e Inyección:**
   - La IA clasifica los cientos de registros en minutos.
   - La API de Google Sheets inyecta la data bruta en las pestañas `COMPRAS` y `VENTAS`, y los resultados analizados por IA en la pestaña `PRELIMINAR MENSUAL1`.

5. **Revisión Final:**
   - El archivo de Google Sheets queda listo. El equipo entra al enlace generado, revisa que los cálculos preliminares (IGV, Renta, etc.) hayan integrado los datos de las compras y ventas correctamente mediante las fórmulas ya programadas.

---

## 🔒 Seguridad y Credenciales

Por seguridad, los siguientes archivos **NO** se incluyen en este repositorio (y están excluidos vía `.gitignore`):
- `token_drive.json` (Tokens de OAuth2 de sesión de usuario)
- `credenciales_google.json` (Llaves de cuenta de servicio)
- `.env` (Claves de API de OpenAI)
- Datos reales de clientes (`.txt`, `.pdf`)

Para ejecutar el proyecto en un entorno nuevo, es necesario recrear estos archivos de credenciales en el directorio raíz y en la carpeta `/automatizacion`.
