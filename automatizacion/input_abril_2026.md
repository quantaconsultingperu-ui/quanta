---
# ==========================================
# DATOS DEL CLIENTE Y PERIODO
# ==========================================
ruc: "20600373065"
empresa: "BABILONIA S.A.C."
industria: "Servicios Generales y Construcción"
mes: "04"
anio: "2026"

# ==========================================
# RUTAS DE LOS ARCHIVOS TXT DEL SIRE
# ==========================================
txt_compras: "./compras.txt"
txt_ventas: "./ventas.txt"

# ==========================================
# URLS DE LOS GOOGLE SHEETS
# ==========================================
url_preliminar: "https://docs.google.com/spreadsheets/d/1HqogkIjR55KpE0jwG65x-d8a4U9H5VCtzuKETBGl89s/edit"
url_libro_compras: "https://docs.google.com/spreadsheets/d/1vdW_TC37ufzBNAQugjIclWMsyW9TT-25z5fScTTn5uc/edit"
url_libro_ventas: "https://docs.google.com/spreadsheets/d/1QTCXUUo-CM6Us-7a5_IDizNtJ8MNVhT02vyr3KQ-1-E/edit"
---

# Instrucciones de Uso

1. **Validar TXTs:** Asegúrate de que los archivos `compras.txt` y `ventas.txt` descargados del SIRE se encuentren en esta misma carpeta.
2. **Ejecutar:** Abre tu terminal y corre el orquestador referenciando este archivo:
   
   ```bash
   python orquestador.py input_abril_2026.md
   ```
