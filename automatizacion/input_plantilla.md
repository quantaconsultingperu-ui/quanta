---
# ==========================================
# DATOS DEL CLIENTE Y PERIODO
# ==========================================
ruc: "20123456789"
empresa: "INDUSTRIAS EXPLOSIVAS ACME S.A.C."
industria: "Comercio de Explosivos"
mes: "04"
anio: "2026"

# ==========================================
# RUTAS DE LOS ARCHIVOS TXT DEL SIRE
# ==========================================
# (Puedes usar rutas relativas o absolutas)
txt_compras: "./data/compras_sire_042026.txt"
txt_ventas: "./data/ventas_sire_042026.txt"

# ==========================================
# URLS DE LOS GOOGLE SHEETS
# ==========================================
# Importante: El correo de la credencial (Service Account) debe tener permiso de EDITOR en estos sheets.
url_preliminar: "https://docs.google.com/spreadsheets/d/..."
url_libro_compras: "https://docs.google.com/spreadsheets/d/..."
url_libro_ventas: "https://docs.google.com/spreadsheets/d/..."
---

# Instrucciones de Uso

1. **Duplicar:** Copia este archivo y nómbralo según el periodo, por ejemplo `input_abril_2026.md`.
2. **Llenar datos:** Reemplaza los valores dentro del bloque superior (entre los `---`) respetando las comillas `""`.
3. **Validar TXTs:** Asegúrate de que los archivos TXT descargados del SIRE se encuentren en la ruta especificada.
4. **Ejecutar:** Abre tu terminal y corre el orquestador referenciando tu nuevo archivo:
   
   ```bash
   python orquestador.py input_abril_2026.md
   ```
