"""
google_drive_utils.py
Usa OAuth2 del usuario (token_drive.json) para crear archivos en su Drive.
La service account solo se usa para LEER los templates (no consume cuota de creacion).

PRIMERA VEZ: ejecutar scratch/auth_google.py para generar token_drive.json
"""

import os
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from googleapiclient.discovery import build

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.join(BASE_DIR, "..")

load_dotenv(os.path.join(ROOT_DIR, 'automatizacion', '.env'))
load_dotenv(os.path.join(ROOT_DIR, '.env'))

# Credenciales de service account (solo para leer templates)
_CRED_CANDIDATES = [
    r"D:\0.-Quanta\automatizacion\credenciales_google.json",
    r"D:\0.-Quanta\credenciales_google.json",
    os.path.join(ROOT_DIR, "automatizacion", "credenciales_google.json"),
]
CRED_PATH = next((p for p in _CRED_CANDIDATES if os.path.exists(p)), None)

# Token OAuth del usuario (para crear archivos)
TOKEN_PATH = os.path.join(ROOT_DIR, "automatizacion", "token_drive.json")

# IDs de los templates
TEMPLATE_PRELIMINAR = "1YKNpimXySd11FkbQYMB8U_8IsYC-I5fz7HlzPzJoZMs"  # Template limpio del usuario
TEMPLATE_COMPRAS    = "1vdW_TC37ufzBNAQugjIclWMsyW9TT-25z5fScTTn5uc"
TEMPLATE_VENTAS     = "1QTCXUUo-CM6Us-7a5_IDizNtJ8MNVhT02vyr3KQ-1-E"

SCOPES = [
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/spreadsheets',
]


def _user_creds():
    """Carga y refresca el token OAuth del usuario."""
    if not os.path.exists(TOKEN_PATH):
        raise FileNotFoundError(
            f"No se encontro token_drive.json en {TOKEN_PATH}.\n"
            "Ejecuta primero: python sistema/scratch/auth_google.py"
        )
    creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open(TOKEN_PATH, 'w') as f:
            f.write(creds.to_json())
    return creds


def _sa_creds():
    """Credenciales de service account (solo lectura de templates)."""
    return service_account.Credentials.from_service_account_file(CRED_PATH, scopes=SCOPES)


def _user_drive():
    return build('drive', 'v3', credentials=_user_creds())


def _user_sheets():
    return build('sheets', 'v4', credentials=_user_creds())


def _sa_sheets():
    return build('sheets', 'v4', credentials=_sa_creds())


def _get_root_folder_id():
    fid = os.getenv("DRIVE_ROOT_FOLDER_ID", "").strip()
    if not fid:
        raise EnvironmentError("Falta DRIVE_ROOT_FOLDER_ID en el .env.")
    return fid


def crear_carpeta(nombre, parent_id):
    """Crea o reutiliza una carpeta en el Drive del usuario."""
    svc = _user_drive()
    # Escapar comillas simples para evitar query inválida en Drive API
    nombre_q = nombre.replace("\\", "\\\\").replace("'", "\\'")
    q = (
        f"name='{nombre_q}' "
        f"and mimeType='application/vnd.google-apps.folder' "
        f"and '{parent_id}' in parents "
        f"and trashed=false"
    )
    res = svc.files().list(q=q, spaces='drive', fields='files(id)').execute()
    items = res.get('files', [])
    if items:
        print(f"[Drive] Carpeta '{nombre}' ya existe.")
        return items[0]['id']

    meta = {
        'name': nombre,
        'mimeType': 'application/vnd.google-apps.folder',
        'parents': [parent_id],
    }
    folder = svc.files().create(body=meta, fields='id').execute()
    print(f"[Drive] Carpeta '{nombre}' creada (id={folder['id']})")
    return folder['id']


def duplicar_template(template_id, nombre_destino, parent_id):
    """
    Duplica un template usando la cuenta del usuario (su cuota, su Drive).
    1. El usuario copia el archivo (files().copy) — usa cuota del usuario
    2. El archivo queda en la carpeta 'parent_id'
    """
    svc = _user_drive()
    body = {'name': nombre_destino, 'parents': [parent_id]}
    copia = svc.files().copy(fileId=template_id, body=body).execute()
    file_id = copia['id']
    url = f"https://docs.google.com/spreadsheets/d/{file_id}/edit"
    print(f"[Drive] '{nombre_destino}' creado -> {url}")
    return url


def personalizar_preliminar(spreadsheet_id, nombre_cliente, ruc, mes, anio):
    """
    Tras duplicar el Preliminar, SOLO rellena las celdas de texto dinamico:
      - Nombre del cliente y RUC en cada pestana que lo requiere
      - Periodo (mes y anio)
    NO toca headers, NO borra datos, NO modifica estructura.
    """
    MESES_ES = [
        "", "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
        "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"
    ]
    mes_nombre = MESES_ES[int(mes)] if 1 <= int(mes) <= 12 else str(mes).upper()
    periodo_num = f"{anio}{int(mes):02d}"
    cliente_ruc = f"{nombre_cliente} - RUC: {ruc}"

    svc = _user_sheets()

    # Solo se escriben las celdas de encabezado de texto dinamico
    updates = [
        # PRELIMINAR MENSUAL1
        {"range": "'PRELIMINAR MENSUAL1'!B2", "values": [[f"PRELIMINAR CIERRE MENSUAL - {mes_nombre}"]]},
        {"range": "'PRELIMINAR MENSUAL1'!B3", "values": [[cliente_ruc]]},
        # PRELIMINAR
        {"range": "'PRELIMINAR'!B2", "values": [[f"CIERRE MENSUAL - {mes_nombre}"]]},
        {"range": "'PRELIMINAR'!B3", "values": [[cliente_ruc]]},
        # CUADRO DE OBLIGACIONES Y SALDOS
        {"range": "'CUADRO DE OBLIGACIONES Y SALDOS'!G3", "values": [[f"PERIODO {periodo_num}"]]},
        {"range": "'CUADRO DE OBLIGACIONES Y SALDOS'!C5", "values": [[f"PERIODO CONTABLE {mes_nombre} {anio}"]]},
        {"range": "'CUADRO DE OBLIGACIONES Y SALDOS'!C6", "values": [[cliente_ruc]]},
    ]

    svc.spreadsheets().values().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body={"valueInputOption": "USER_ENTERED", "data": updates}
    ).execute()

    print(f"[Sheets] Celdas dinamicas actualizadas: {nombre_cliente} | {mes_nombre} {anio}")


def inicializar_sheets_anio(nombre_cliente, anio, ruc="", mes=""):
    """
    Crea en el Drive del usuario:
      - Carpeta: "{nombre_cliente} {anio}"
      - Copia de Preliminar (personalizada con cliente/mes)
      - Copia de Compras
      - Copia de Ventas
    """
    root_id = _get_root_folder_id()
    folder_name = f"{nombre_cliente} {anio}"
    print(f"[Drive] Creando: {folder_name}")

    folder_id = crear_carpeta(folder_name, root_id)

    url_pre  = duplicar_template(TEMPLATE_PRELIMINAR, f"Preliminar - {nombre_cliente} {anio}", folder_id)
    url_comp = duplicar_template(TEMPLATE_COMPRAS,    f"Compras - {nombre_cliente} {anio}",    folder_id)
    url_vent = duplicar_template(TEMPLATE_VENTAS,     f"Ventas - {nombre_cliente} {anio}",     folder_id)

    # Personalizar el Preliminar con datos del cliente y periodo
    if ruc and mes:
        pre_id = url_pre.split("/d/")[1].split("/")[0]
        personalizar_preliminar(pre_id, nombre_cliente, ruc, mes, anio)

    print("[Drive] Listo.")
    return {
        "url_preliminar": url_pre,
        "url_compras":    url_comp,
        "url_ventas":     url_vent,
    }
