# Estado del Proyecto: Automatización SIRE - "Paso 0"

Este documento resume el progreso, arquitectura y obstáculos actuales en la construcción de los robots de extracción de SUNAT SIRE para la operación contable.

## 🎯 Objetivo de Negocio: El "Paso 0"
Crear un **ETL (Extract, Transform, Load) Híbrido** completamente automatizado que elimine la carga manual de descargar comprobantes de SUNAT.
Esto incluye dos fases clave:
1. **Robot Base de Datos (`extractor_sire.py`):** Navegación oculta hasta el módulo SIRE "Ventas", exportación del tabulado nativo (TXT/ZIP), limpieza y volcado automático a una matriz en **Google Sheets**.
2. **Robot Dossier (`descargador_pdfs.py`):** Iterador que lee cada fila del Google Sheets resultante, navega al validador de SUNAT, extrae documento por documento el archivo PDF físico, y lo almacena de forma ordenada en disco.

---

## 🚀 Avances Logrados y Resueltos

1. **Auto-Login Persistente (Bypass de Captcha):**
   - Implementado en `login_sunat.py`. Utiliza captura de *Cookies* de red (`sunat_session.json`) para que una vez que el humano supera la barrera, el bot herede la identidad sin interactuar en la UI.
2. **Infraestructura de Navegación Ultrasónica:**
   - La librería nativa de Playwright falla por el HTML mal formateado de SUNAT. Construimos un módulo propio `click_visible()` que inyecta código nativo Javascript para realizar clics precisos (indiferente a tildes o variaciones) en los enlaces reales interactivos.
3. **Validación y Puente a Google Sheets:**
   - Conectividad `gspread` establecida. Credenciales operativas. El robot es capaz de detectar la descarga emitida por el servidor y subir la información procesada al Excel sin usar clicks visuales.
4. **Navegación del Menú Primario:**
   - El robot logra transitar la nueva estructura de forma exitosa de lado izquierdo de la aplicación: `Empresas` ➡️ `Sistema Integrado de Registros` ➡️ `Registros Electronicos`.

---

## 🛑 Problemas Actuales y Bloqueos (Cuello de Botella)

Aquí es donde estamos atrapados actualmente debido al entorno hostil desarrollado por SUNAT.

### 1. El Abismo del IFRAME en "Registro de Ventas e Ingresos"
Cuando se hace clic en *Registros Electrónicos*, SUNAT **abre una pequeña sub-aplicación independiente incrustada en medio de la pantalla**. 
- Esta aplicación interior suele operar bajo un `iframe` (posiblemente `#iframeApplication`). 
- Por reglas de seguridad en los navegadores web modernos, un robot que escanea la "Ventana Principal" es incapaz de ver el contenido o los botones dentro de ese *Iframe* hasta que no logra saltar el contexto hacia el Iframe mismo.
- **Consecuencia actual:** El robot busca los botones de la pantalla de Ventas pero estos "no existen" visualmente en su dimensión, resultando en el `❌ FATAL: Nunca apareció un botón con el texto...`.

### 2. Estructura Reactiva Sensible
Para solucionar el Iframe o botones ocultos, a veces los programadores implementan limpiadores en bloque de pop-ups (ej. los modales de encuestas de SUNAT que estorban los clics). Sin embargo, el último intento demostró que **si modificamos el DOM para forzar visibilidad, el código React/Angular antiguo de SUNAT colapsa y desconfigura las plantillas visuales de todo el dashboard**, volviendo la página de color blanco y rompiendo el CSS.

### 3. Modificaciones Dinámicas
El script base original `sire_pdf_scraper.py` de *Contax* fue construido para la interfaz de menú anterior (`Libros Electrónicos -> SIRE`). A mediados de la nueva migración del RVIE, SUNAT mudó las pantallas, dificultando reciclar dicho código exacto.

---

## 🔍 Vectores sugeridos de Investigación

Para resolver estos desafíos sin volver locos los scripts ciegos:

1. **Mapeo Pasivo de IFrame:** Debemos entender claramente el _id_ del Iframe donde renderizan la tabla visual del SIRE. Si sabemos que el iFrame carga desde un sub-dominio diferente, el inyector JS puede enfocarse 100% en ese `contentWindow`.
2. **Request Sniffing:** SUNAT utiliza XHR (Requests en segundo plano) para popular las tablas del SIRE. En lugar de hacer clics visuales intentando emular a un humano con el ratón... se podría ordenar al robot a interceptar directamente la *Petición de Red* y descargar el archivo final pasando de la interfaz visual.
3. **Pausas Humanas Activas:** Explorar cuánto tarda orgánicamente en responder el servidor al desplegar "Registro de Ventas e Ingresos". Quizás el problema no es que esté oculto, sino que la capa requiere un estímulo intermedio de *scroll* o confirmación visual para ser renderizada en el DOM.
