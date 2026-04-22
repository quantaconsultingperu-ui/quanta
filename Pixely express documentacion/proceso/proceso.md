# Proceso Contable Mensual — Quanta

Este documento detalla el flujo de trabajo estándar que ejecuta Quanta para cada cliente en cada periodo mensual. El proceso se divide en dos grandes bloques que corren en paralelo: **Impuestos** (contabilidad y obligaciones tributarias) y **Planilla** (nómina y obligaciones laborales). Al final, ambos bloques convergen en un entregable unificado para el cliente.

---

## Visión General del Flujo

```
INICIO DEL PERIODO
        │
        ├──────────────────────────────────┐
        │                                  │
   BLOQUE A: IMPUESTOS              BLOQUE B: PLANILLA
   (Contabilidad Tributaria)         (Nómina y Aportes)
        │                                  │
  ┌─────┴─────┐                     ┌──────┴──────┐
  │  Pasos    │                     │   Pasos     │
  │  0 al 6   │                     │   7 al 9    │
  └─────┬─────┘                     └──────┬──────┘
        │                                  │
        ├──────────────────────────────────┘
        │
  PASO 10: Pagos del Periodo
  PASO 11: Honorarios Quanta
        │
  ENTREGABLE FINAL AL CLIENTE
```

---

## Bloque A: Impuestos (Contabilidad Tributaria)

Este bloque abarca desde la recopilación de comprobantes hasta la declaración de impuestos ante SUNAT. Debe completarse **antes de la fecha de vencimiento** según el cronograma de obligaciones tributarias de SUNAT (varía según el último dígito del RUC del cliente).

---

### Paso 0 — Preliminar en Excel (Revisión de Oficina)

**¿Qué es?**
Es la hoja de trabajo preliminar donde se consolidan las operaciones del mes. Se revisa en oficina para tener un panorama general antes de iniciar el registro formal.

**Pasos Específicos del Preliminar:**
1. **Entrar al SIRE** compras y ventas.
2. **Pegar en el formato** del preliminar xls (pestañas ventas y compras) las compras y ventas extraídas del SIRE.
3. El formato del preliminar jala las compras y ventas automáticamente a la pestaña **PRELIMINAR**.
4. **Verificar** que los datos acumulados o suma de compras y ventas de la pestaña PRELIMINAR concuerden con el SIRE. Solicitar bancarizaciones en caso la transacción supere los 2000 soles.
5. **Chequear detracciones** en ventas y comprobarlas con el depósito bancario a la cuenta de detracciones. Adicionalmente, hacer el descuento del IGV en la pestaña PRELIMINAR con las detracciones acumuladas en caso haya. Enviar dicho cuadro al cliente para que sepa qué monto pagaría por su declaración mensual.
6. **Clasificar** en el cuadro del preliminar cada compra y venta por su asiento contable, la cuenta de origen y la descripción.

**Notas:**
Dentro del directorio de carpetas:
* **La carpeta de compras** se llena en: `Comprobantes de pagos > consultas de comprobantes` > cada factura se extrae o comprueba del preliminar.
* **La carpeta de ventas** se extrae de: `SEE > Facturas ó boletas`, igualmente se comprueban desde el preliminar.

> Hasta este punto se considera culminado el preliminar, así como el llenado de la carpeta de compras y de ventas.

---

### Paso 1 — Comprobantes de Compra

**¿Qué es?**
Recopilación y archivo de todos los comprobantes de compra del periodo: facturas de proveedores, recibos por honorarios recibidos, notas de crédito, tickets, etc.

**¿Qué se hace?**
- Recolectar todos los comprobantes de compra del cliente
- Verificar que estén correctos (RUC, montos, detracción si aplica)
- Organizar cronológicamente
- **Filtrar gastos no deducibles** según Art. 44 de la LIR

**Control de deducibilidad (Art. 44 LIR):**
Durante la revisión de comprobantes, se debe identificar y separar aquellos que podrían constituir gastos no deducibles para la determinación de la renta neta de tercera categoría:
- ❌ Gastos personales y de sustento del contribuyente o sus familiares
- ❌ Multas, recargos e intereses moratorios previstos en el Código Tributario
- ❌ Donaciones y liberalidades no autorizadas por la ley
- ❌ Gastos sin comprobante de pago válido o que no cumplan requisitos del Reglamento
- ❌ Provisiones no admitidas por la ley

> Los comprobantes que no superen este filtro se documentan por separado y se notifican al cliente para su corrección o conocimiento. Esto protege al contribuyente ante una eventual fiscalización de SUNAT.

---

### Paso 2 — Comprobantes de Venta

**¿Qué es?**
Recopilación y archivo de todos los comprobantes de venta emitidos por el cliente durante el periodo: facturas, boletas, notas de crédito emitidas.

**¿Qué se hace?**
- Recolectar todos los comprobantes de venta del periodo
- Verificar correlatividad y validez
- Organizar cronológicamente

---

### Paso 3 — Registro en el Sistema Contable (Aplicativos Contables)

**¿Qué es?**
Teniendo el preliminar listo y contrastado, queda llenar el libro de compras y de ventas, compra por compra y venta por venta siguiendo el formato prestablecido por el aplicativo contable (Llenar el formulario modelo .xls).

**¿Qué se obtiene como Output?**
1. **TXT** que se utilizará en los siguientes pasos
2. **Excel** del libro de compras
3. **Excel** del libro de ventas

**Clasificación de cuentas contables:**
- **Ventas:** Cuentas 70121, 70321, 70XXX (según tipo de ingreso)
- **Compras:** Cuentas correspondientes según naturaleza (mercaderías, suministros, repuestos, materiales auxiliares, almacenables, etc.)

**Notas para la Automatización:**
* Dicho sistema contable tiene un modelo `.xls` el cual tendría que ser tomado en cuenta para solo copiar y pegar los datos. Aún no se realizarán cambios estructurales.
* Ya no necesitamos los sistemas de chroma y automatización de clicks. El sistema actual será **manual/automático** enfocado en el procesamiento de datos.
* Aún no vamos a ejecutar código, solo estamos planeando una automatización hasta la Fase 3, y para esto necesitamos completa maniobrabilidad en archivos Excel.

---

### Paso 4 — Registro de Libros Electrónicos en el Sistema PLE

**¿Qué es?**
Después de generar los libros contables en el paso anterior, se registran los **libros electrónicos** a través del sistema **PLE** (Programa de Libros Electrónicos) de SUNAT.

**¿Qué se registra?**
- **Libro Diario** — Se envía y se obtiene la constancia de envío y registro

**Entregable de este paso:**
- Constancia de envío del Libro Diario
- Constancia de registro del Libro Diario

---

### Paso 5 — Registro de Compras y Ventas en el Sistema SIRE

**¿Qué es?**
A través del sistema **SIRE** (Sistema Integrado de Registros Electrónicos) de SUNAT, se envían y registran los libros de compras y ventas. El sistema genera una **propuesta** que debe ser revisada y aceptada.

**¿Qué se hace?**
1. Revisar la propuesta generada por SIRE para el Libro de Compras
2. Revisar la propuesta generada por SIRE para el Libro de Ventas
3. Aceptar o ajustar las propuestas
4. Confirmar el envío

**Entregable de este paso:**
- Constancia de envío y registro del Libro de Compras (SIRE)
- Constancia de envío y registro del Libro de Ventas (SIRE)

> Este paso se ejecuta **antes de la declaración** (paso 6), siguiendo el cronograma de SUNAT.

---

### Paso 6 — Declaración Jurada de Impuestos (PDT 621)

**¿Qué es?**
Es la **Declaración Jurada Mensual** donde se determinan los impuestos a pagar. Se realiza a través de la plataforma de SUNAT, tomando como base las compras y ventas ya registradas por el sistema SIRE en el paso anterior.

**¿Qué se determina?**
- **IGV** (Impuesto General a las Ventas): 18% sobre ventas - crédito fiscal de compras
- **Impuesto a la Renta**: Pago a cuenta mensual
- **Saldo a favor** para el siguiente periodo (si aplica)

**Documentación del sistema de pago a cuenta (Art. 85 LIR):**
En cada declaración se debe registrar explícitamente:
- **Sistema aplicado:** Coeficiente (Art. 85-a) o Porcentaje 2% (Art. 85-b)
- **Coeficiente utilizado** y su cálculo (Impuesto calculado del ejercicio anterior ÷ Ingresos netos del mismo ejercicio)
- **Modificación semestral:** Si corresponde, ajustar el coeficiente con base en el balance del primer semestre (julio)

> **Nota:** El sistema a) se aplica cuando existe impuesto calculado en el ejercicio anterior. El sistema b) se aplica a empresas nuevas o que no obtuvieron renta imponible previamente. El contribuyente elige el sistema con la declaración de enero.

**Plazo:** Desde el día 8 del mes siguiente hasta la fecha de vencimiento según cronograma SUNAT.

**Entregable:** Constancia de la declaración jurada con detalle de impuestos determinados y sistema de pago a cuenta aplicado.

---

## Bloque B: Planilla (Nómina y Aportes Laborales)

Este bloque gestiona todo lo relacionado con los trabajadores del cliente: sueldos, aportes previsionales y contribuciones sociales. Debe completarse **antes del día 5 del mes** (o según cronograma SUNAT).

---

### Paso 7 — Registro y Declaración AFP

**¿Qué es?**
Se registra a los trabajadores que aportan a una AFP (Administradora de Fondo de Pensiones) en el **sistema AFP** correspondiente. De aquí se generan las plantillas de declaración y los medios de pago.

**¿Qué se hace?**
1. Actualización del Excel de trabajadores (altas, bajas, cambios)
2. Registro de los trabajadores en el sistema AFP
3. Generación de las plantillas de declaración
4. Generación de los medios de pago (para que el cliente pague las AFP)

**Entregable de este paso:**
- Plantillas de declaración AFP
- Medios de pago AFP

---

### Paso 8 — Declaración de Planilla en el sistema T-REGISTRO y PLAME (PDT 601)

**¿Qué es?**
Se declara la planilla completa de trabajadores a través del sistema **PLAME** (Planilla Mensual de Pagos) de SUNAT. Esto incluye sueldos, aportes a EsSalud, ONP y retenciones.

**¿Qué se hace?**
1. Registro/actualización de trabajadores en T-REGISTRO
2. Declaración de la planilla en PLAME (PDT 601)
3. Generación de boletas de pago de los trabajadores
4. Generación de formatos resumen de lo declarado

**Entregable de este paso:**
- Boletas de pago de cada trabajador
- Formatos resumen del sistema PLAME
- Constancia de declaración PDT 601

---

### Paso 9 — Constancia de Registro de Planilla y Medios de Pago

**¿Qué es?**
Paso final del bloque de planilla. Se obtienen las constancias de registro y se generan los medios de pago para que el cliente pueda cumplir con sus aportes laborales.

**Entregable de este paso:**
- Constancia de registro de la planilla
- Medios de pago para EsSalud
- Medios de pago para ONP

---

## Cierre del Periodo

---

### Paso 10 — Archivo de Pagos Realizados

**¿Qué es?**
Se archivan todos los comprobantes y constancias de los pagos efectivamente realizados durante el periodo: impuestos (IGV, Renta), tributos y aportes laborales (EsSalud, ONP, AFP).

**Control acumulado de créditos tributarios (Art. 88 LIR):**
Además de archivar los vouchers, se debe mantener un registro acumulado periodo a periodo de:
- **Retenciones de IGV** sufridas por el cliente (como proveedor)
- **Percepciones de IGV** sufridas por el cliente (como comprador)
- **Saldo a favor del periodo anterior** (si aplica)
- **Pagos a cuenta de Renta** acumulados en el ejercicio

> Este registro es esencial para la **Declaración Jurada Anual**, donde se liquida el impuesto definitivo y se aplican estos créditos contra el impuesto. La falta de este control puede resultar en pagos en exceso o pérdida de créditos a favor del contribuyente.

**Entregable:** Archivo completo de los pagos del periodo con sus respectivos vouchers + registro acumulado de créditos tributarios.

---

### Paso 11 — Honorarios de Quanta

**¿Qué es?**
Se adjunta el Recibo por Honorarios emitido por Quanta correspondiente al servicio contable del periodo. Este es el documento de cobranza al cliente.

---

### Entregable Final

Una vez completados todos los pasos (0 al 11), se consolida toda la información en un **entregable unificado** para el cliente. Este entregable contiene:

| Carpeta | Contenido |
|---------|-----------|
| **00** | Preliminar Excel (resumen de operaciones) |
| **01** | Comprobantes de compra |
| **02** | Comprobantes de venta |
| **03** | Libros contables (Diario, Compras, Ventas) del sistema contable |
| **04** | Constancias PLE — Libro Diario (envío y registro) |
| **05** | Constancias SIRE — Libros de Compras y Ventas (envío y registro) |
| **06** | Declaración Jurada — PDT 621 (impuestos determinados) |
| **07** | Plantillas y medios de pago AFP |
| **08** | Boletas de trabajadores y resúmenes PLAME |
| **09** | Constancias de planilla y medios de pago EsSalud/ONP |
| **10** | Vouchers de pagos realizados (impuestos, tributos, aportes) |
| **11** | Recibo por Honorarios de Quanta |

> El entregable se organiza en carpetas numeradas del 00 al 11 y se comparte con el cliente como cierre formal del periodo contable.

---

## Calendario de Obligaciones (Referencia)

| Obligación | Plazo | Sistema |
|-----------|-------|---------|
| Declaración de Planilla / AFP | Hasta el **5 del mes** siguiente | AFP Net / PLAME |
| Libros electrónicos (PLE) | Según cronograma SUNAT | PLE |
| Registro SIRE (Compras/Ventas) | Antes de la declaración jurada | SIRE |
| Declaración Jurada PDT 621 | Desde el **8 del mes** hasta fecha de vencimiento (cronograma SUNAT) | SUNAT Virtual |
| Declaración Planilla PDT 601 | Desde el **8 del mes** hasta fecha de vencimiento (cronograma SUNAT) | PLAME |

> Las fechas exactas de vencimiento varían según el **último dígito del RUC** del cliente, de acuerdo al cronograma anual publicado por SUNAT.

---

## Sistemas Utilizados

| Sistema | Propósito |
|---------|-----------|
| **Excel** | Control preliminar y consolidación de datos |
| **Aplicativos Contables** | Registro de compras, ventas y generación de libros contables |
| **PLE** (Programa de Libros Electrónicos) | Envío del Libro Diario a SUNAT |
| **SIRE** (Sistema Integrado de Registros Electrónicos) | Registro de Libros de Compras y Ventas ante SUNAT |
| **SUNAT Virtual / PDT 621** | Declaración Jurada Mensual de Impuestos (IGV + Renta) |
| **AFP Net** | Registro y declaración de aportes a AFP |
| **T-REGISTRO** | Registro de trabajadores ante SUNAT |
| **PLAME / PDT 601** | Declaración mensual de planilla (sueldos, EsSalud, ONP) |
| **PCGE** | Plan Contable General Empresarial (clasificación de cuentas) |
