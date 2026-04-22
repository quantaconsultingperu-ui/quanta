import os
import json
import shutil
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLIENTES_DIR = os.path.join(BASE_DIR, "clientes")

# Estructura de carpetas según proceso.md
SUBCARPETAS = [
    "00_Preliminar",
    "01_Compras",
    "02_Ventas",
    "03_LibrosContables",
    "04_ConstanciasPLE",
    "05_ConstanciasSIRE",
    "06_DeclaracionJurada",
    "07_PlantillasAFP",
    "08_Boletas",
    "09_ConstanciasPlanilla",
    "10_Vouchers",
    "11_ReciboQuanta"
]

def init_system():
    if not os.path.exists(CLIENTES_DIR):
        os.makedirs(CLIENTES_DIR)

def get_clientes():
    clientes = []
    if not os.path.exists(CLIENTES_DIR):
        return clientes
    
    for nombre in os.listdir(CLIENTES_DIR):
        ruta_cliente = os.path.join(CLIENTES_DIR, nombre)
        if os.path.isdir(ruta_cliente):
            info_path = os.path.join(ruta_cliente, "info.json")
            if os.path.exists(info_path):
                with open(info_path, 'r', encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                        clientes.append(data)
                    except:
                        pass
    return clientes

def get_cliente_by_nombre(nombre):
    info_path = os.path.join(CLIENTES_DIR, nombre, "info.json")
    if os.path.exists(info_path):
        with open(info_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

import google_drive_utils

def crear_cliente(nombre, ruc, industria, logo_bytes=None, logo_name=None):
    ruta_cliente = os.path.join(CLIENTES_DIR, nombre)
    os.makedirs(ruta_cliente, exist_ok=True)

    # Save Logo
    logo_path = None
    if logo_bytes and logo_name:
        logo_path = os.path.join(ruta_cliente, logo_name)
        with open(logo_path, 'wb') as f:
            f.write(logo_bytes)

    info = {
        "nombre": nombre,
        "ruc": ruc,
        "industria": industria,
        "logo_name": logo_name
    }

    with open(os.path.join(ruta_cliente, "info.json"), 'w', encoding='utf-8') as f:
        json.dump(info, f, indent=4, ensure_ascii=False)

def get_anios_meses(nombre_cliente):
    ruta_cliente = os.path.join(CLIENTES_DIR, nombre_cliente)
    resultado = {}
    if not os.path.exists(ruta_cliente):
        return resultado
        
    for anio in os.listdir(ruta_cliente):
        ruta_anio = os.path.join(ruta_cliente, anio)
        if os.path.isdir(ruta_anio) and anio.isdigit():
            meses = []
            for mes in os.listdir(ruta_anio):
                ruta_mes = os.path.join(ruta_anio, mes)
                if os.path.isdir(ruta_mes) and mes.isdigit():
                    meses.append(mes)
            if meses:
                resultado[anio] = sorted(meses)
                
    return resultado

def crear_anio(nombre_cliente, anio):
    """Crea solo la estructura local de carpetas. Los Sheets se crean por mes."""
    info = get_cliente_by_nombre(nombre_cliente)
    if not info:
        return False, "Cliente no encontrado."

    ruta_anio = os.path.join(CLIENTES_DIR, nombre_cliente, anio)
    if os.path.exists(ruta_anio):
        return False, "El año ya existe."

    os.makedirs(ruta_anio)

    # Solo crear carpeta raíz en Drive (sin Sheets aún)
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(BASE_DIR, '..', 'automatizacion', '.env'))
        root_id = os.getenv("DRIVE_ROOT_FOLDER_ID", "")
        if root_id:
            google_drive_utils.crear_carpeta(f"{info['nombre']} {anio}", root_id)
    except Exception as e:
        print(f"[Drive] Carpeta no creada: {e}")

    # Crear los 12 meses localmente SIN Sheets (se crearán on-demand)
    for mes in range(1, 13):
        mes_str = f"{mes:02d}"
        ruta_mes = os.path.join(ruta_anio, mes_str)
        os.makedirs(ruta_mes)
        for subcarpeta in SUBCARPETAS:
            os.makedirs(os.path.join(ruta_mes, subcarpeta))
        # MD vacío, sin URLs todavía
        md_content = f"""---
ruc: "{info['ruc']}"
empresa: "{info['nombre']}"
industria: "{info.get('industria', '')}"
mes: "{mes_str}"
anio: "{anio}"
txt_compras: "./compras.txt"
txt_ventas: "./ventas.txt"
url_preliminar: ""
url_libro_compras: ""
url_libro_ventas: ""
---
"""
        ruta_preliminar = os.path.join(ruta_mes, "00_Preliminar")
        with open(os.path.join(ruta_preliminar, f"input_{mes_str}_{anio}.md"), 'w', encoding='utf-8') as f:
            f.write(md_content)

    return True, f"Año {anio} creado. Los Sheets se generarán al abrir cada mes."


def crear_sheets_mes(nombre_cliente, anio, mes):
    """
    Crea los 3 Sheets en Drive para un mes específico (on-demand).
    Se llama desde el dashboard cuando el usuario accede a un mes por primera vez.
    Actualiza el MD con las URLs generadas.
    """
    info = get_cliente_by_nombre(nombre_cliente)
    if not info:
        return False, "Cliente no encontrado."

    config = get_mes_config(nombre_cliente, anio, mes)
    if config and config.get('url_preliminar'):
        return True, "Los Sheets ya existen para este mes."

    MESES_ES = ["","ENERO","FEBRERO","MARZO","ABRIL","MAYO","JUNIO",
                "JULIO","AGOSTO","SEPTIEMBRE","OCTUBRE","NOVIEMBRE","DICIEMBRE"]
    mes_int = int(mes)
    mes_nombre = MESES_ES[mes_int] if 1 <= mes_int <= 12 else mes

    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(BASE_DIR, '..', 'automatizacion', '.env'))
        root_id = os.getenv("DRIVE_ROOT_FOLDER_ID", "")

        # Reutilizar carpeta del año (ya existe)
        folder_name = f"{info['nombre']} {anio}"
        folder_id = google_drive_utils.crear_carpeta(folder_name, root_id)

        # Crear los 3 Sheets con nombre que incluye mes
        label = f"{info['nombre']} {mes_nombre} {anio}"
        url_pre  = google_drive_utils.duplicar_template(
            google_drive_utils.TEMPLATE_PRELIMINAR, f"Preliminar - {label}", folder_id)
        url_comp = google_drive_utils.duplicar_template(
            google_drive_utils.TEMPLATE_COMPRAS,    f"Compras - {label}",    folder_id)
        url_vent = google_drive_utils.duplicar_template(
            google_drive_utils.TEMPLATE_VENTAS,     f"Ventas - {label}",     folder_id)

        # Personalizar Preliminar con nombre, RUC y periodo
        pre_id = url_pre.split("/d/")[1].split("/")[0]
        google_drive_utils.personalizar_preliminar(
            pre_id, info['nombre'], info['ruc'], mes, anio)

    except Exception as e:
        return False, f"Error creando Sheets en Drive: {e}"

    # Actualizar el MD con las URLs
    md_content = f"""---
ruc: "{info['ruc']}"
empresa: "{info['nombre']}"
industria: "{info.get('industria', '')}"
mes: "{mes}"
anio: "{anio}"
txt_compras: "./compras.txt"
txt_ventas: "./ventas.txt"
url_preliminar: "{url_pre}"
url_libro_compras: "{url_comp}"
url_libro_ventas: "{url_vent}"
---
"""
    ruta_md = os.path.join(CLIENTES_DIR, nombre_cliente, anio, mes, "00_Preliminar", f"input_{mes}_{anio}.md")
    with open(ruta_md, 'w', encoding='utf-8') as f:
        f.write(md_content)

    return True, f"Sheets creados para {mes_nombre} {anio}."

def guardar_txt(nombre_cliente, anio, mes, tipo, contenido):
    """Guarda el contenido pegado en compras.txt o ventas.txt dentro de 00_Preliminar"""
    ruta_preliminar = os.path.join(CLIENTES_DIR, nombre_cliente, anio, mes, "00_Preliminar")
    os.makedirs(ruta_preliminar, exist_ok=True) # Asegurar que el directorio exista
    
    nombre_archivo = "compras.txt" if tipo == "compras" else "ventas.txt"
    ruta_archivo = os.path.join(ruta_preliminar, nombre_archivo)
    
    with open(ruta_archivo, 'w', encoding='utf-8') as f:
        f.write(contenido)
    return True

def obtener_txt(nombre_cliente, anio, mes, tipo):
    """Devuelve el contenido de compras.txt o ventas.txt si existe"""
    ruta_preliminar = os.path.join(CLIENTES_DIR, nombre_cliente, anio, mes, "00_Preliminar")
    nombre_archivo = "compras.txt" if tipo == "compras" else "ventas.txt"
    ruta_archivo = os.path.join(ruta_preliminar, nombre_archivo)
    
    if os.path.exists(ruta_archivo):
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            return f.read()
    return ""

def estado_archivos_mes(nombre_cliente, anio, mes):
    ruta_preliminar = os.path.join(CLIENTES_DIR, nombre_cliente, anio, mes, "00_Preliminar")
    compras_ok = os.path.exists(os.path.join(ruta_preliminar, "compras.txt"))
    ventas_ok = os.path.exists(os.path.join(ruta_preliminar, "ventas.txt"))
    return compras_ok, ventas_ok

import yaml

def get_mes_config(nombre_cliente, anio, mes):
    ruta_md = os.path.join(CLIENTES_DIR, nombre_cliente, anio, mes, "00_Preliminar", f"input_{mes}_{anio}.md")
    if not os.path.exists(ruta_md):
        return None
    try:
        with open(ruta_md, 'r', encoding='utf-8') as f:
            content = f.read()
        if content.startswith('---'):
            parts = content.split('---')
            if len(parts) >= 3:
                return yaml.safe_load(parts[1])
    except:
        pass
    return None

def ejecutar_orquestador(nombre_cliente, anio, mes):
    ruta_mes = os.path.join(CLIENTES_DIR, nombre_cliente, anio, mes)
    ruta_preliminar = os.path.join(ruta_mes, "00_Preliminar")
    md_name = f"input_{mes}_{anio}.md"
    ruta_md = os.path.join(ruta_preliminar, md_name)
    
    # Asegurar que la estructura existe (por si es un cliente antiguo)
    if not os.path.exists(ruta_preliminar):
        os.makedirs(ruta_preliminar, exist_ok=True)
        for sub in SUBCARPETAS:
            os.makedirs(os.path.join(ruta_mes, sub), exist_ok=True)
            
    # Asegurar que el MD existe
    if not os.path.exists(ruta_md):
        info = get_cliente_by_nombre(nombre_cliente)
        if info:
            md_content = f"""---
# ==========================================
# DATOS DEL CLIENTE Y PERIODO
# ==========================================
ruc: "{info['ruc']}"
empresa: "{info['nombre']}"
industria: "{info['industria']}"
mes: "{mes}"
anio: "{anio}"

# ==========================================
# RUTAS DE LOS ARCHIVOS TXT DEL SIRE
# ==========================================
txt_compras: "./compras.txt"
txt_ventas: "./ventas.txt"

# ==========================================
# URLS DE LOS GOOGLE SHEETS
# ==========================================
url_preliminar: "{info['url_preliminar']}"
url_libro_compras: "{info['url_compras']}"
url_libro_ventas: "{info['url_ventas']}"
---
"""
            with open(ruta_md, 'w', encoding='utf-8') as f:
                f.write(md_content)

    script_path = os.path.abspath(os.path.join(BASE_DIR, "..", "automatizacion", "orquestador.py"))
    comando = ["python", script_path, md_name]
    
    try:
        proceso = subprocess.Popen(
            comando, 
            cwd=ruta_preliminar,
            stdout=subprocess.PIPE, 
            stderr=subprocess.STDOUT,
            text=True,
            encoding='latin-1' # Usamos latin-1 para evitar errores con tildes/eñes en Windows
        )
        return proceso
    except Exception as e:
        return str(e)
