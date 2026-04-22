import streamlit as st
import os
import time
import base64
from utils import (
    init_system, get_clientes, crear_cliente, get_cliente_by_nombre,
    get_anios_meses, crear_anio, crear_sheets_mes, estado_archivos_mes,
    ejecutar_orquestador, guardar_txt, obtener_txt, get_mes_config, CLIENTES_DIR
)

st.set_page_config(page_title="Quanta | SIRE Automator", layout="wide", page_icon="🚀")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');

    html, body, [class*="st-"] {
        font-family: 'Outfit', sans-serif;
    }

    .stApp {
        background-color: #000000 !important;
    }

    h1, h2, h3, h4, h5, h6, p, span, label, div, li {
        color: #ffffff !important;
    }

    .main-title {
        background: linear-gradient(90deg, #3a7bd5, #00d2ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 1rem;
    }

    .client-card {
        background: #111111;
        border-radius: 16px;
        padding: 18px 14px;
        border: 1px solid #2a2a2a;
        transition: all 0.3s ease;
        text-align: center;
        min-height: 120px;
        display: flex;
        flex-direction: row;
        align-items: center;
        gap: 12px;
    }

    .client-card:hover {
        border-color: #3a7bd5;
        background: #141414;
    }

    .client-logo {
        max-height: 48px;
        max-width: 80px;
        object-fit: contain;
        flex-shrink: 0;
    }

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        background-color: #111;
        color: #ffffff !important;
        border: 1px solid #333;
        transition: all 0.2s;
    }

    .stButton > button:hover {
        border-color: #3a7bd5;
        color: #3a7bd5 !important;
        background-color: #0a0a0a;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #3a7bd5, #00d2ff) !important;
        border: none !important;
        color: #ffffff !important;
    }

    .stTextArea textarea {
        background-color: #0d0d0d !important;
        color: #00ff88 !important;
        font-family: 'Courier New', monospace !important;
        border: 1px solid #333 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        background-color: #111 !important;
        border-radius: 10px;
        gap: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #888 !important;
        border-radius: 8px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }

    .info-bar {
        background-color: #0d1117;
        padding: 10px 16px;
        border-radius: 8px;
        border-left: 4px solid #3a7bd5;
        margin: 12px 0 20px 0;
        font-family: 'Courier New', monospace;
        font-size: 0.82rem;
        color: #666 !important;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Inicializar sistema
init_system()

# Estado de navegación
if "page" not in st.session_state:
    st.session_state.page = "dashboard"
if "cliente_actual" not in st.session_state:
    st.session_state.cliente_actual = None
if "anio_actual" not in st.session_state:
    st.session_state.anio_actual = None
if "mes_actual" not in st.session_state:
    st.session_state.mes_actual = None

def navegar(pagina, cliente=None, anio=None, mes=None):
    st.session_state.page = pagina
    if cliente: st.session_state.cliente_actual = cliente
    if anio: st.session_state.anio_actual = anio
    if mes: st.session_state.mes_actual = mes
    st.rerun()

# ─────────────────────────────────────────────
# VISTA: DASHBOARD
# ─────────────────────────────────────────────
if st.session_state.page == "dashboard":
    col_t, col_b = st.columns([8, 2])
    with col_t:
        st.markdown('<h1 class="main-title">🏢 Dashboard Quanta</h1>', unsafe_allow_html=True)
    with col_b:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Nuevo Cliente", use_container_width=True):
            navegar("nuevo_cliente")

    st.divider()

    clientes = get_clientes()
    if not clientes:
        st.info("No hay clientes registrados aún.")
    else:
        cols = st.columns(3)
        for i, cliente in enumerate(clientes):
            with cols[i % 3]:
                logo_html = ""
                if cliente.get("logo_name"):
                    logo_path = os.path.join(CLIENTES_DIR, cliente["nombre"], cliente["logo_name"])
                    if os.path.exists(logo_path):
                        with open(logo_path, "rb") as f:
                            b64 = base64.b64encode(f.read()).decode()
                        logo_html = f'<img src="data:image/png;base64,{b64}" class="client-logo">'

                st.markdown(f'<div class="client-card">{logo_html}</div>', unsafe_allow_html=True)
                if st.button(f"**{cliente['nombre']}**\n\nRUC: {cliente['ruc']}", key=f"btn_cliente_{i}", use_container_width=True):
                    navegar("detalles_cliente", cliente=cliente["nombre"])

# ─────────────────────────────────────────────
# VISTA: NUEVO CLIENTE
# ─────────────────────────────────────────────
elif st.session_state.page == "nuevo_cliente":
    if st.button("⬅ Volver"):
        navegar("dashboard")
    st.markdown('<h1 class="main-title">Registrar Nuevo Cliente</h1>', unsafe_allow_html=True)

    with st.form("form_nuevo_cliente"):
        nombre = st.text_input("Razón Social")
        ruc = st.text_input("RUC")
        industria = st.text_input("Industria (Ej: Retail, Servicios)")
        logo = st.file_uploader("Logo (Opcional)", type=["png", "jpg", "jpeg"])
        st.caption("💡 Los Google Sheets se crearán automáticamente al generar el año fiscal.")
        submit = st.form_submit_button("Guardar Cliente", use_container_width=True)

        if submit:
            if not nombre or not ruc:
                st.error("Razón Social y RUC son obligatorios.")
            else:
                logo_bytes = logo.read() if logo else None
                logo_name = logo.name if logo else None
                crear_cliente(nombre, ruc, industria, logo_bytes, logo_name)
                st.success("¡Cliente registrado!")
                time.sleep(1)
                navegar("dashboard")

# ─────────────────────────────────────────────
# VISTA: DETALLES DEL CLIENTE
# ─────────────────────────────────────────────
elif st.session_state.page == "detalles_cliente":
    cliente_nombre = st.session_state.cliente_actual
    info = get_cliente_by_nombre(cliente_nombre)

    col1, col2 = st.columns([1, 6])
    with col1:
        if st.button("⬅ Volver"):
            navegar("dashboard")
    with col2:
        st.markdown(f'<h1 class="main-title">{cliente_nombre}</h1>', unsafe_allow_html=True)
        st.caption(f"RUC: {info['ruc']} | {info.get('industria', '')}")

    st.divider()

    # Generar año
    col_anio, col_btn = st.columns([3, 1])
    with col_anio:
        anio_nuevo = st.text_input("Año Fiscal", placeholder="2026")
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕ Generar Año", use_container_width=True):
            if anio_nuevo:
                with st.spinner(f"Creando carpeta y Sheets en Drive para {anio_nuevo}..."):
                    ok, msg = crear_anio(cliente_nombre, anio_nuevo)
                if ok:
                    st.success(msg)
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.warning("Ingresa el año.")

    st.divider()

    # Listar años y meses
    estructura = get_anios_meses(cliente_nombre)
    if not estructura:
        st.info("No hay años registrados. Genera uno arriba.")
    else:
        for anio, meses in sorted(estructura.items(), reverse=True):
            st.markdown(f"### 📅 {anio}")
            cols = st.columns(6)
            for i, mes in enumerate(meses):
                with cols[i % 6]:
                    with st.container(border=True):
                        st.markdown(f"**{mes}**")
                        if st.button("Gestionar", key=f"btn_{anio}_{mes}", use_container_width=True):
                            navegar("detalles_mes", cliente=cliente_nombre, anio=anio, mes=mes)

# ─────────────────────────────────────────────
# VISTA: DETALLES DEL MES
# ─────────────────────────────────────────────
elif st.session_state.page == "detalles_mes":
    c = st.session_state.cliente_actual
    a = st.session_state.anio_actual
    m = st.session_state.mes_actual

    config_mes = get_mes_config(c, a, m)

    col_v, col_t = st.columns([1, 6])
    with col_v:
        if st.button("⬅ Volver"):
            navegar("detalles_cliente", cliente=c)
    with col_t:
        st.markdown(f'<h2 class="main-title">⚙️ {c} — {m}/{a}</h2>', unsafe_allow_html=True)

    # ── Bloque Sheets: Crear o Abrir
    sheets_existen = bool(config_mes and config_mes.get('url_preliminar', '').startswith('http'))

    if not sheets_existen:
        st.markdown("")
        col_crear, _ = st.columns([2, 3])
        with col_crear:
            if st.button("☁️ Crear Sheets en Drive", use_container_width=True, type="primary"):
                with st.spinner("Generando Preliminar, Compras y Ventas en Drive..."):
                    ok, msg = crear_sheets_mes(c, a, m)
                if ok:
                    st.success(msg)
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(msg)
    else:
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        with col_s1:
            url_pre = config_mes.get('url_preliminar', '')
            if url_pre:
                st.link_button("📊 Preliminar", url_pre, use_container_width=True)
        with col_s2:
            url_comp = config_mes.get('url_libro_compras', '')
            if url_comp:
                st.link_button("🛒 Compras", url_comp, use_container_width=True)
        with col_s3:
            url_vent = config_mes.get('url_libro_ventas', '')
            if url_vent:
                st.link_button("📈 Ventas", url_vent, use_container_width=True)

    st.markdown(f'<div class="info-bar">📁 .../clientes/{c}/{a}/{m}/00_Preliminar/</div>', unsafe_allow_html=True)

    compras_ok, ventas_ok = estado_archivos_mes(c, a, m)

    tab1, tab2, tab3 = st.tabs(["📄 Datos SIRE", "🚀 Preliminar", "📚 Libros"])

    # ── Tab 1: SIRE
    with tab1:
        st.markdown("### Ingreso de Datos SIRE")
        col_c, col_v2 = st.columns(2)
        with col_c:
            st.subheader("🛒 Compras")
            txt_compras = obtener_txt(c, a, m, "compras")
            nuevo_compras = st.text_area("Pega compras.txt:", value=txt_compras, height=300, key="ta_compras")
            if st.button("💾 Guardar Compras", use_container_width=True):
                guardar_txt(c, a, m, "compras", nuevo_compras)
                st.success("Guardado.")
                st.rerun()
        with col_v2:
            st.subheader("📈 Ventas")
            txt_ventas = obtener_txt(c, a, m, "ventas")
            nuevo_ventas = st.text_area("Pega ventas.txt:", value=txt_ventas, height=300, key="ta_ventas")
            if st.button("💾 Guardar Ventas", use_container_width=True):
                guardar_txt(c, a, m, "ventas", nuevo_ventas)
                st.success("Guardado.")
                st.rerun()

    # ── Tab 2: PRELIMINAR
    with tab2:
        st.markdown("### Control de Ejecución")
        c1, c2 = st.columns(2)
        with c1:
            if compras_ok: st.success("✅ compras.txt listo")
            else: st.warning("⚠️ Falta compras.txt")
        with c2:
            if ventas_ok: st.success("✅ ventas.txt listo")
            else: st.warning("⚠️ Falta ventas.txt")

        listo = compras_ok and ventas_ok
        if st.button("🚀 REALIZAR PRELIMINAR", type="primary", disabled=not listo, use_container_width=True):
            st.session_state.ejecutando = True

        if st.session_state.get("ejecutando", False):
            st.markdown("#### Logs:")
            log_box = st.empty()
            proceso = ejecutar_orquestador(c, a, m)
            if isinstance(proceso, str):
                st.error(f"Error: {proceso}")
            else:
                salida = ""
                for linea in iter(proceso.stdout.readline, ''):
                    salida += linea
                    log_box.code(salida)
                proceso.stdout.close()
                proceso.wait()
                if proceso.returncode == 0:
                    st.success("¡Preliminar completado!")
                    st.balloons()
                else:
                    st.error("Terminó con errores.")
            st.session_state.ejecutando = False

    # ── Tab 3: LIBROS
    with tab3:
        st.markdown("### 📚 Libros Contables")
        if config_mes:
            col_l1, col_l2 = st.columns(2)
            with col_l1:
                url_comp = config_mes.get('url_libro_compras', '')
                if url_comp:
                    st.link_button("🛒 Libro de Compras en Drive", url_comp, use_container_width=True)
            with col_l2:
                url_vent = config_mes.get('url_libro_ventas', '')
                if url_vent:
                    st.link_button("📈 Libro de Ventas en Drive", url_vent, use_container_width=True)
        st.info("Módulo contable en configuración. Próximamente: Libro Diario, Mayor y PLE.")
