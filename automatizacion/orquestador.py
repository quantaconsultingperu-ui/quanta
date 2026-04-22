"""
orquestador.py - Pipeline SIRE -> Google Sheets
Arquitectura: 1 archivo Preliminar por mes, con pestanas fijas COMPRAS y VENTAS.
NO crea nuevas pestanas. Solo escribe datos en las existentes desde la fila 2.
Autenticacion: OAuth2 token_drive.json (cuenta del usuario).
"""
import sys
import os
import json
import yaml
import pandas as pd
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))

# ── Google APIs ──────────────────────────────────────────────
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKEN_PATH = os.path.join(BASE_DIR, 'token_drive.json')
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive',
]

def _sheets_service():
    creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    return build('sheets', 'v4', credentials=creds)


# ── Config ───────────────────────────────────────────────────
def load_config(md_path):
    """Carga el frontmatter YAML del archivo .md de configuracion."""
    try:
        with open(md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        if content.startswith('---'):
            parts = content.split('---')
            if len(parts) >= 3:
                return yaml.safe_load(parts[1])
        raise ValueError("Sin bloque YAML valido (---)")
    except Exception as e:
        print(f"[ERROR] Config: {e}")
        sys.exit(1)


# ── TXT SIRE ─────────────────────────────────────────────────
def cargar_txt_sire(ruta):
    """
    Carga el TXT exportado por SIRE (separado por tabulacion).
    El TXT del SIRE tiene headers en la fila 1 y datos desde la fila 2.
    """
    if not os.path.exists(ruta):
        print(f"[ERROR] Archivo no encontrado: {ruta}")
        sys.exit(1)
    try:
        df = pd.read_csv(ruta, sep='\t', encoding='latin1', dtype=str)
        df.columns = df.columns.str.strip()
        df = df.fillna('')
        # Quitar filas completamente vacias
        df = df[df.apply(lambda r: r.str.strip().any(), axis=1)]
        print(f"  Cargado: {os.path.basename(ruta)} -> {len(df)} filas")
        return df
    except Exception as e:
        print(f"[ERROR] Leyendo TXT {ruta}: {e}")
        sys.exit(1)


# ── IA ───────────────────────────────────────────────────────
def clasificar_con_ia(df, tipo, industria):
    """
    Llama a OpenAI para clasificar contablemente las operaciones.
    Agrega columnas CUENTA, GLOSA (y DESTINO para Compras) al DataFrame.
    """
    try:
        from openai import OpenAI
        client_ai = OpenAI()
    except Exception as e:
        print(f"[WARN] OpenAI no disponible: {e}. Se omite clasificacion IA.")
        df['CUENTA'] = ''
        df['GLOSA'] = ''
        if tipo == 'COMPRAS':
            df['DESTINO'] = ''
        return df

    print(f"  IA clasificando {len(df)} registros de {tipo}...")

    # Detectar columna de Razon Social
    col_rs = next(
        (c for c in df.columns if 'Apellidos Nombres' in c or 'Razon Social' in c.replace('ó','o')),
        df.columns[10] if len(df.columns) > 10 else df.columns[0]
    )

    entidades = [e for e in df[col_rs].unique().tolist() if e.strip()]

    prompt = f"""
Eres un contador experto peruano con el PCGE Modificado 2019.
Empresa del sector: "{industria}".
Clasifica contablemente estas entidades para {tipo}. Cuentas a 5 digitos.

Reglas:
- Compras clase 60 (no 609) -> destino: "20111"
- Compras clase 62,63,64,65 -> destino: "94111" (adm) o "95111" (ventas)
- Compras clase 33 (activos) -> destino: ""
- Ventas: destino siempre ""
- Glosa en MAYUSCULAS, empieza con "POR LA COMPRA/VENTA DE..."

Devuelve SOLO JSON valido (sin markdown):
{{
  "ENTIDAD": {{"cuenta": "XXXXX", "glosa": "XXXXX", "destino": "XXXXX"}}
}}

Entidades:
{json.dumps(entidades, ensure_ascii=False)}
"""

    try:
        response = client_ai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Asistente contable peruano. Solo devuelve JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0
        )
        texto = response.choices[0].message.content.strip()
        # Limpiar markdown si el LLM lo incluye
        if texto.startswith("```"):
            texto = texto.split("```")[1]
            if texto.startswith("json"):
                texto = texto[4:]
        clasificacion = json.loads(texto)

        df['CUENTA'] = df[col_rs].map(lambda x: clasificacion.get(x, {}).get('cuenta', ''))
        df['GLOSA']  = df[col_rs].map(lambda x: clasificacion.get(x, {}).get('glosa', ''))
        if tipo == 'COMPRAS':
            df['DESTINO'] = df[col_rs].map(lambda x: clasificacion.get(x, {}).get('destino', ''))

        print(f"  IA OK para {tipo}")
        return df

    except Exception as e:
        print(f"  [WARN] IA fallo ({e}). Columnas de IA quedaran vacias.")
        df['CUENTA'] = ''
        df['GLOSA'] = ''
        if tipo == 'COMPRAS':
            df['DESTINO'] = ''
        return df


# ── Sheets ───────────────────────────────────────────────────
def get_sheet_id(svc, spreadsheet_id, nombre_pestana):
    """Obtiene el sheetId de una pestana por nombre."""
    meta = svc.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    for s in meta['sheets']:
        if s['properties']['title'] == nombre_pestana:
            return s['properties']['sheetId']
    raise ValueError(f"Pestana '{nombre_pestana}' no encontrada en el Sheets.")


def limpiar_pestana_datos(svc, spreadsheet_id, nombre_pestana, fila_inicio=2):
    """
    Borra solo los datos (sin tocar la fila de headers).
    Limpia desde fila_inicio hasta el final del rango de datos.
    """
    sheet_id = get_sheet_id(svc, spreadsheet_id, nombre_pestana)
    requests = [{
        "updateCells": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": fila_inicio - 1,  # 0-indexed
                "endRowIndex": 2000,
                "startColumnIndex": 0,
                "endColumnIndex": 100,
            },
            "fields": "userEnteredValue"
        }
    }]
    svc.spreadsheets().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body={"requests": requests}
    ).execute()
    print(f"  Datos limpiados en '{nombre_pestana}' (filas {fila_inicio}+)")


def escribir_datos(svc, spreadsheet_id, nombre_pestana, df, fila_inicio=2, cols_numericas=None):
    """
    Escribe el DataFrame en la pestana indicada desde fila_inicio.
    Las columnas en cols_numericas (indices) se convierten a float para que Sheets no las tome como texto.
    """
    if df.empty:
        print(f"  [SKIP] Sin datos para '{nombre_pestana}'")
        return

    if cols_numericas is None: cols_numericas = []

    valores = df.fillna('').values.tolist()
    valores_limpios = []
    for fila in valores:
        fila_limpia = []
        for i, v in enumerate(fila):
            val = str(v).strip()
            if i in cols_numericas and val != '':
                try:
                    val = float(val.replace(',', ''))
                except ValueError:
                    pass
            fila_limpia.append(val)
        valores_limpios.append(fila_limpia)

    range_name = f"'{nombre_pestana}'!A{fila_inicio}"

    svc.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption='USER_ENTERED',
        body={"values": valores_limpios}
    ).execute()
    print(f"  Escritos {len(df)} registros en '{nombre_pestana}' desde fila {fila_inicio}")

def aplicar_totales(svc, spreadsheet_id, nombre_pestana, num_filas, columnas_letras):
    """
    Agrega fórmulas =SUM() al final de las columnas especificadas, de forma dinámica.
    """
    if num_filas == 0: return
    fila_totales = num_filas + 2
    updates = []
    for letra in columnas_letras:
        formula = f"=SUM({letra}2:{letra}{fila_totales-1})"
        updates.append({
            "range": f"'{nombre_pestana}'!{letra}{fila_totales}",
            "values": [[formula]]
        })
    svc.spreadsheets().values().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body={"valueInputOption": "USER_ENTERED", "data": updates}
    ).execute()
    print(f"  Totales dinámicos aplicados en '{nombre_pestana}' fila {fila_totales} {columnas_letras}")



# ── Main ─────────────────────────────────────────────────────
def main():
    if len(sys.argv) < 2:
        print("Uso: python orquestador.py <archivo_configuracion.md>")
        sys.exit(1)

    config_file = sys.argv[1]
    print(f"\n{'='*60}")
    print(f" ORQUESTADOR QUANTA - SIRE -> SHEETS")
    print(f"{'='*60}")
    print(f" Config: {config_file}")

    config = load_config(config_file)
    empresa  = config.get('empresa', 'N/A')
    ruc      = config.get('ruc', '')
    mes      = config.get('mes', '')
    anio     = config.get('anio', '')
    industria = config.get('industria', 'General')

    print(f" Cliente : {empresa} (RUC {ruc})")
    print(f" Periodo : {mes}/{anio}")
    print(f" Industria: {industria}")
    print(f"{'='*60}\n")

    # ── Rutas TXT ─────────────────────────────────────────────
    # Las rutas en el MD son relativas al directorio del MD
    md_dir = os.path.dirname(os.path.abspath(config_file))

    ruta_compras = config.get('txt_compras', './compras.txt')
    ruta_ventas  = config.get('txt_ventas',  './ventas.txt')

    if not os.path.isabs(ruta_compras):
        ruta_compras = os.path.join(md_dir, ruta_compras)
    if not os.path.isabs(ruta_ventas):
        ruta_ventas = os.path.join(md_dir, ruta_ventas)

    print("[1/4] Cargando TXT del SIRE...")
    df_compras = cargar_txt_sire(ruta_compras)
    df_ventas  = cargar_txt_sire(ruta_ventas)

    # ── Clasificacion IA ──────────────────────────────────────
    print("\n[2/4] Clasificacion contable con IA...")
    df_compras = clasificar_con_ia(df_compras, 'COMPRAS', industria)
    df_ventas  = clasificar_con_ia(df_ventas,  'VENTAS',  industria)

    # ── Autenticar Sheets ─────────────────────────────────────
    print("\n[3/4] Conectando con Google Sheets...")
    svc = _sheets_service()

    url_pre = config.get('url_preliminar', '')
    if not url_pre or not url_pre.startswith('http'):
        print("[ERROR] 'url_preliminar' no configurada o invalida en el MD.")
        sys.exit(1)

    # Extraer spreadsheet_id de la URL
    try:
        spreadsheet_id = url_pre.split('/d/')[1].split('/')[0]
    except IndexError:
        print(f"[ERROR] URL invalida: {url_pre}")
        sys.exit(1)

    print(f"  Sheet ID: {spreadsheet_id}")

    # ── Escribir datos ────────────────────────────────────────
    print("\n[4/4] Escribiendo datos en Sheets...")

    # COMPRAS: pestana 'COMPRAS', datos desde fila 2 (fila 1 = headers SUNAT)
    limpiar_pestana_datos(svc, spreadsheet_id, 'COMPRAS', fila_inicio=2)
    # Solo escribir columnas de datos (sin CUENTA/GLOSA/DESTINO que van al Preliminar)
    cols_compras = [c for c in df_compras.columns if c not in ('CUENTA', 'GLOSA', 'DESTINO')]
    # En compras, los montos están de L(11) a V(21), y TipoCambio X(23)
    escribir_datos(svc, spreadsheet_id, 'COMPRAS', df_compras[cols_compras], fila_inicio=2, cols_numericas=list(range(11, 22)) + [23])
    # Aplicar totales a columnas de Compras L a V
    aplicar_totales(svc, spreadsheet_id, 'COMPRAS', len(df_compras), ['L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V'])

    # VENTAS: pestana 'VENTAS', datos desde fila 2
    limpiar_pestana_datos(svc, spreadsheet_id, 'VENTAS', fila_inicio=2)
    cols_ventas = [c for c in df_ventas.columns if c not in ('CUENTA', 'GLOSA', 'DESTINO')]
    # En ventas, los montos están de L(11) a X(23), y TipoCambio Z(25)
    escribir_datos(svc, spreadsheet_id, 'VENTAS', df_ventas[cols_ventas], fila_inicio=2, cols_numericas=list(range(11, 24)) + [25])
    # Aplicar totales a columnas de Ventas L a X
    aplicar_totales(svc, spreadsheet_id, 'VENTAS', len(df_ventas), ['L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X'])

    # PRELIMINAR MENSUAL1: inyectar clasificacion IA
    # Ventas: columnas S-T desde fila 7
    # Compras: columnas S-U desde fila 148
    # (Ajustar filas segun diseno real del template)
    if not df_ventas.empty and 'CUENTA' in df_ventas.columns:
        ventas_ia = df_ventas[['CUENTA', 'GLOSA']].fillna('').values.tolist()
        svc.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range=f"'PRELIMINAR MENSUAL1'!S7:T{6 + len(df_ventas)}",
            valueInputOption='USER_ENTERED',
            body={"values": ventas_ia}
        ).execute()
        print(f"  IA Ventas -> 'PRELIMINAR MENSUAL1' S7:T{6+len(df_ventas)}")

    if not df_compras.empty and 'CUENTA' in df_compras.columns:
        compras_ia = df_compras[['CUENTA', 'GLOSA', 'DESTINO']].fillna('').values.tolist()
        svc.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range=f"'PRELIMINAR MENSUAL1'!S148:U{147 + len(df_compras)}",
            valueInputOption='USER_ENTERED',
            body={"values": compras_ia}
        ).execute()
        print(f"  IA Compras -> 'PRELIMINAR MENSUAL1' S148:U{147+len(df_compras)}")

    print(f"\n{'='*60}")
    print(f" PRELIMINAR COMPLETADO EXITOSAMENTE")
    print(f" {empresa} | {mes}/{anio}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
