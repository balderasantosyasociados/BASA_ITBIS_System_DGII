from datetime import datetime
import hashlib
from io import BytesIO
import json

import numpy as np
import pandas as pd
from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import streamlit as st

# =============================================================================
# 1. CONFIGURACIÓN ÚNICA DE PÁGINA Y TEMA CLARO DE ALTO CONTRASTE
# =============================================================================
st.set_page_config(
    page_title="BASA20 - Tusrdia | Audit Intelligence Global Suite",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def aplicar_tema_claro_basa() -> None:
    st.markdown(
        """
        <style>
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stHeader"],
            [data-testid="stToolbar"] {
                background-color: #F8FAFC !important;
                color: #111827 !important;
            }

            [data-testid="stSidebar"],
            [data-testid="stSidebar"] > div {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                border-right: 1px solid #E2E8F0 !important;
            }

            h1, h2, h3, h4, h5, h6, p, span, div, label, li,
            .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li {
                color: #111827 !important;
            }

            a, a:visited {
                color: #1D4ED8 !important;
                text-decoration: underline;
            }

            .basa-header {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                padding: 18px 22px;
                border-radius: 10px;
                border: 1px solid #CBD5E1;
                border-left: 6px solid #1E3A8A;
                margin-bottom: 18px;
            }

            .basa-header h2, .basa-header p {
                color: #111827 !important;
                margin: 4px 0;
            }

            .basa-card {
                background-color: #FFFFFF !important;
                border: 1px solid #CBD5E1;
                padding: 18px;
                border-radius: 10px;
                margin-bottom: 16px;
                color: #111827 !important;
            }

            .basa-notice-ok {
                background-color: #F0FDF4 !important;
                border: 1px solid #86EFAC;
                padding: 14px 16px;
                border-radius: 8px;
                margin-bottom: 14px;
                color: #111827 !important;
            }

            [data-testid="stAlert"],
            [data-testid="stNotification"],
            div[role="alert"],
            .stAlert {
                background-color: #EFF6FF !important;
                color: #111827 !important;
                border: 1px solid #93C5FD !important;
                border-radius: 8px !important;
            }

            [data-testid="stAlert"] *,
            [data-testid="stNotification"] *,
            div[role="alert"] * {
                color: #111827 !important;
            }

            button,
            [data-testid="baseButton-secondary"],
            [data-testid="baseButton-primary"],
            .stButton > button,
            .stDownloadButton > button {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                border: 1px solid #94A3B8 !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
                width: 100%;
                opacity: 1 !important;
            }

            button:hover,
            [data-testid="baseButton-secondary"]:hover,
            [data-testid="baseButton-primary"]:hover,
            .stButton > button:hover,
            .stDownloadButton > button:hover {
                background-color: #E2E8F0 !important;
                color: #0F172A !important;
                border-color: #475569 !important;
            }

            input,
            textarea,
            [data-baseweb="select"] > div,
            [data-baseweb="input"] > div {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                border-color: #CBD5E1 !important;
            }

            [data-testid="stDataFrame"],
            [data-testid="stTable"] {
                background-color: #FFFFFF !important;
                color: #111827 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


aplicar_tema_claro_basa()

# =============================================================================
# 2. BASE DE DATOS RELACIONAL (SQLAlchemy + SQLite)
# =============================================================================
Base = declarative_base()


class RegistroTransaccion(Base):
    __tablename__ = "transacciones_financieras"
    id = Column(Integer, primary_key=True, autoincrement=True)
    pais = Column(String(50), nullable=False)
    entidad_rnc = Column(String(20), nullable=False)
    documento_id = Column(String(50), nullable=False)
    tipo_registro = Column(String(30), nullable=False)
    monto_bruto = Column(Float, nullable=False)
    impuesto_calculado = Column(Float, nullable=False)
    retencion_aplicada = Column(Float, default=0.0)
    detalles_json = Column(Text, nullable=False)
    fecha_registro = Column(DateTime, default=datetime.utcnow)
    firma_hash = Column(String(64), nullable=True)


class UsuarioERP(Base):
    __tablename__ = "usuarios_erp"
    id = Column(Integer, primary_key=True, autoincrement=True)
    login_id = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(64), nullable=False)
    nombre_completo = Column(String(100), nullable=False)
    rol = Column(String(30), nullable=False)
    pais = Column(String(50), default="República Dominicana (DGII)")
    moneda = Column(String(30), default="DOP")
    rnc_asociado = Column(String(20), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    telefono = Column(String(20), nullable=False)
    estado = Column(String(20), default="Aprobado")
    reset_solicitado = Column(Integer, default=0)
    created_at = Column(String(30), nullable=False)


class ActivoFijoORM(Base):
    __tablename__ = "activos_fijos"
    id = Column(Integer, primary_key=True, autoincrement=True)
    rnc_empresa = Column(String(20), nullable=False)
    codigo_activo = Column(String(50), unique=True, nullable=False)
    nombre_activo = Column(String(150), nullable=False)
    categoria_niif = Column(String(100), nullable=False)
    costo_adquisicion = Column(Float, nullable=False)
    valor_residual = Column(Float, default=0.0)
    vida_util_anios = Column(Integer, default=5)
    depreciacion_anual = Column(Float, default=0.0)
    valor_en_libros = Column(Float, nullable=False)
    created_at = Column(String(30), nullable=False)


class Compra606ORM(Base):
    __tablename__ = "purchases_606_oficial"
    id = Column(Integer, primary_key=True, autoincrement=True)
    rnc_empresa = Column(String(20), nullable=False)
    periodo = Column(String(10), nullable=False)
    rnc_suplidor = Column(String(20), nullable=False)
    nombre_suplidor = Column(String(150), nullable=False)
    ncf_comprobante = Column(String(30), nullable=False)
    total_monto_facturado = Column(Float, nullable=False)
    itbis_facturado = Column(Float, default=0.0)
    retencion_isr = Column(Float, default=0.0)
    estatus = Column(String(40), default="Correcto y Validado DGII")
    created_at = Column(String(30), nullable=False)


engine = create_engine(
    "sqlite:///audit_intelligence_global_100.db",
    connect_args={"check_same_thread": False},
    echo=False,
)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)
db_session = SessionLocal()


def inicializar_datos_sistema() -> None:
    try:
        if db_session.query(UsuarioERP).count() == 0:
            pass_default = hashlib.sha256("Wilfrida7".encode()).hexdigest()
            u_admin = UsuarioERP(
                login_id="admin",
                password_hash=pass_default,
                nombre_completo="Baldera Santos y Asociados, SRL",
                rol="Administrador / CPA Auditor Forense",
                pais="República Dominicana (DGII)",
                moneda="DOP",
                rnc_asociado="101782307",
                email="licpedrobaldera@gmail.com",
                telefono="829-771-7390",
                estado="Aprobado",
                created_at=datetime.utcnow().isoformat(),
            )
            db_session.add(u_admin)
            db_session.commit()
    except Exception:
        db_session.rollback()


inicializar_datos_sistema()

defaults_sesion = {
    "usuario_autenticado": "admin",
    "rol_usuario": "Administrador / CPA Auditor Forense",
    "rnc_usuario": "101782307",
    "nombre_usuario": "Baldera Santos y Asociados, SRL",
    "pais_usuario": "República Dominicana (DGII)",
    "moneda_usuario": "DOP",
    "mostrar_aviso_inicial": True,
    "titulo_app": "BASA20 - Tusrdia",
    "subtitulo_app": "Baldera Santos y Asociados, SRL | Cumplimiento y Gobernanza",
    "correo_soporte": "licpedrobaldera@gmail.com",
}
for k, v in defaults_sesion.items():
    if k not in st.session_state:
        st.session_state[k] = v


# =============================================================================
# 3. MOTORES FISCALES, FINANCIEROS Y CRIPTOGRÁFICOS
# =============================================================================
class MotorImpuestosGlobal:
    @staticmethod
    def obtener_configuracion_pais(pais: str) -> dict:
        configuraciones = {
            "República Dominicana (DGII)": {
                "impuesto_nombre": "ITBIS",
                "moneda": "DOP",
                "tasa_general": 0.18,
                "tasas_reducidas": [0.16, 0.00],
                "requiere_ncf": True,
                "regimenes": ["Régimen Ordinario", "RST - Ingresos", "RST - Compras"],
            },
            "Estados Unidos (IRS / State Tax)": {
                "impuesto_nombre": "Sales Tax",
                "moneda": "USD",
                "tasa_general": 0.07,
                "tasas_reducidas": [0.00],
                "requiere_ncf": False,
                "regimenes": ["Federal Income Tax LLC", "C-Corp Standard"],
            },
            "España (AEAT)": {
                "impuesto_nombre": "IVA",
                "moneda": "EUR",
                "tasa_general": 0.21,
                "tasas_reducidas": [0.10, 0.04, 0.00],
                "requiere_ncf": False,
                "regimenes": ["Régimen General", "Simplificado", "Criterio de Caja"],
            },
            "México (SAT)": {
                "impuesto_nombre": "IVA",
                "moneda": "MXN",
                "tasa_general": 0.16,
                "tasas_reducidas": [0.08, 0.00],
                "requiere_ncf": False,
                "regimenes": ["Régimen General Personas Morales", "RESICO (Simplificado)"],
            },
            "Colombia (DIAN)": {
                "impuesto_nombre": "IVA",
                "moneda": "COP",
                "tasa_general": 0.19,
                "tasas_reducidas": [0.05, 0.00],
                "requiere_ncf": False,
                "regimenes": ["Responsable de IVA", "Régimen Simple de Tributación (RST)"],
            },
        }
        return configuraciones.get(
            pais,
            {
                "impuesto_nombre": "Tax / IVA Global",
                "moneda": "USD",
                "tasa_general": 0.15,
                "tasas_reducidas": [0.00],
                "requiere_ncf": False,
                "regimenes": ["Standard Global Corporate Tax"],
            },
        )

    @staticmethod
    def calcular_impuestos(monto: float, pais: str, sub_regimen: str, tipo_gasto_servicio: str) -> dict:
        cfg = MotorImpuestosGlobal.obtener_configuracion_pais(pais)
        monto_arr = np.array([monto], dtype=float)
        tasa = cfg["tasa_general"]
        impuesto_calculado = monto_arr * tasa
        retencion_isr = np.array([0.0], dtype=float)
        retencion_impuesto = np.array([0.0], dtype=float)

        if pais == "República Dominicana (DGII)":
            if tipo_gasto_servicio == "Servicios Profesionales (Honorarios)":
                retencion_isr = monto_arr * 0.10
                retencion_impuesto = impuesto_calculado * 1.00
            elif tipo_gasto_servicio == "Alquileres de Bienes Muebles/Inmuebles":
                retencion_isr = monto_arr * 0.10
                retencion_impuesto = impuesto_calculado * 0.30
            elif sub_regimen == "RST - Compras":
                retencion_isr = monto_arr * 0.02
        elif "Simplificado" in sub_regimen or "RST" in sub_regimen:
            retencion_isr = monto_arr * 0.015

        total_bruto = float(monto_arr[0] + impuesto_calculado[0])
        total_retenciones = float(retencion_isr[0] + retencion_impuesto[0])
        neto_a_pagar = total_bruto - total_retenciones

        return {
            "base_imponible": round(float(monto_arr[0]), 2),
            "impuesto_nominal": round(float(impuesto_calculado[0]), 2),
            "retencion_isr": round(float(retencion_isr[0]), 2),
            "retencion_impuesto": round(float(retencion_impuesto[0]), 2),
            "total_facturado": round(total_bruto, 2),
            "neto_a_pagar": round(neto_a_pagar, 2),
        }


class MotorFinancieroCorporativo:
    @staticmethod
    def calcular_depreciacion(costo: float, residual: float, vida_util: int, norma: str, valor_razonable: float) -> dict:
        costo_arr = np.array([costo], dtype=float)
        residual_arr = np.array([residual], dtype=float)
        base_depreciable = np.maximum(costo_arr - residual_arr, 0.0)
        depreciacion_anual = np.true_divide(base_depreciable, max(vida_util, 1))
        valor_en_libros = costo_arr - depreciacion_anual

        perdida_deterioro = 0.0
        if valor_razonable > 0 and valor_razonable < valor_en_libros[0]:
            perdida_deterioro = float(valor_en_libros[0] - valor_razonable)
            valor_en_libros[0] = valor_razonable

        return {
            "depreciacion_anual": round(float(depreciacion_anual[0]), 2),
            "valor_en_libros_final": round(float(valor_en_libros[0]), 2),
            "perdida_por_deterioro": round(perdida_deterioro, 2),
            "norma_aplicada": norma,
        }

    @staticmethod
    def calcular_amortizacion_seguros(prima: float, meses_cobertura: int, meses_devengados: int) -> dict:
        prima_arr = np.array([prima], dtype=float)
        gasto_mensual = np.true_divide(prima_arr, max(meses_cobertura, 1))
        meses_efectivos = min(meses_devengados, meses_cobertura)
        acumulado_devengado = gasto_mensual * meses_efectivos
        activo_diferido = prima_arr - acumulado_devengado

        return {
            "gasto_mensual": round(float(gasto_mensual[0]), 2),
            "meses_evaluados": int(meses_efectivos),
            "gasto_acumulado_devengado": round(float(acumulado_devengado[0]), 2),
            "activo_pagado_por_anticipado": round(float(activo_diferido[0]), 2),
        }


class CriptografiaAuditoria:
    @staticmethod
    def generar_firma_electronica(datos: dict, credencial_auditor: str) -> str:
        cadena_datos = json.dumps(datos, sort_keys=True, default=str)
        hash_objeto = hashlib.sha256(f"{cadena_datos}||{credencial_auditor}".encode("utf-8"))
        return f"SIG-ID-{hash_objeto.hexdigest()[:24].upper()}"


def registrar_transaccion_global(
    pais: str,
    rnc: str,
    doc_id: str,
    tipo: str,
    bruto: float,
    impuesto: float,
    retencion: float,
    detalles: dict,
    credencial: str,
) -> str:
    firma = CriptografiaAuditoria.generar_firma_electronica(detalles, credencial)
    tx = RegistroTransaccion(
        pais=pais,
        entidad_rnc=rnc,
        documento_id=doc_id,
        tipo_registro=tipo,
        monto_bruto=bruto,
        impuesto_calculado=impuesto,
        retencion_aplicada=retencion,
        detalles_json=json.dumps(detalles, default=str),
        firma_hash=firma,
    )
    db_session.add(tx)
    db_session.commit()
    return firma


# =============================================================================
# 4. BARRA LATERAL Y NAVEGACIÓN DE MÓDULOS
# =============================================================================
with st.sidebar:
    st.markdown("### ⚙️ Editor y Personalización Pro")
    st.session_state.titulo_app = st.text_input("Título Principal", value=st.session_state.titulo_app)
    st.session_state.subtitulo_app = st.text_input("Subtítulo Institucional", value=st.session_state.subtitulo_app)
    st.session_state.correo_soporte = st.text_input("Correo de Soporte", value=st.session_state.correo_soporte)
    st.file_uploader("📂 Cargar Logotipo (PNG/JPG)", type=["png", "jpg", "jpeg"])

    st.divider()
    st.markdown("### 🌍 Región Fiscal Activa")
    paises_lista = [
        "República Dominicana (DGII)",
        "Estados Unidos (IRS / State Tax)",
        "España (AEAT)",
        "México (SAT)",
        "Colombia (DIAN)",
    ]
    idx_pais = paises_lista.index(st.session_state.pais_usuario) if st.session_state.pais_usuario in paises_lista else 0
    pais_seleccionado = st.selectbox("Región Fiscal:", paises_lista, index=idx_pais)
    cfg_fiscal = MotorImpuestosGlobal.obtener_configuracion_pais(pais_seleccionado)
    st.session_state.pais_usuario = pais_seleccionado
    st.session_state.moneda_usuario = cfg_fiscal["moneda"]

    st.caption(f"Impuesto base: {cfg_fiscal['impuesto_nombre']} ({cfg_fiscal['tasa_general'] * 100:.0f}%) | Moneda: {cfg_fiscal['moneda']}")

# =============================================================================
# 5. ENCABEZADO, AVISO DE CUMPLIMIENTO Y PANEL DE NAVEGACIÓN
# =============================================================================
st.markdown(
    f"""
    <div class="basa-header">
        <h2>⚖️ {st.session_state.titulo_app}</h2>
        <p>{st.session_state.subtitulo_app}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.mostrar_aviso_inicial:
    st.info(
        f"**AVISO DE CUMPLIMIENTO INICIAL:** Sistema Non-Custodial activo 100/100 online. "
        f"Soporte oficial: {st.session_state.correo_soporte}"
    )
    if st.button("Cerrar Aviso", key="btn_cerrar_aviso_prod"):
        st.session_state.mostrar_aviso_inicial = False
        st.rerun()

st.subheader("🧭 Panel de Navegación Adaptable")
menu_modulo = st.selectbox(
    "Seleccione la Fase Operativa",
    [
        "🏠 Inicio & Apps Oficiales",
        "📊 Dashboard General & Consolidado",
        "🛒 Compras & Registros 606 Oficial (DGII)",
        "🏛️ Activos Fijos (NIIF / NIC 16 / NICSP)",
        "🛡️ Contratos de Seguros (NIIF 17)",
        "📋 Evaluación y Control Interno (NOBACI / COSO)",
        "🚀 Facturador Gratuito & Multicertificado e-CF",
        "🖨️ Centro de Reportes Independientes (Segregados)",
    ],
)

# =============================================================================
# 6. MÓDULOS OPERATIVOS
# =============================================================================
if menu_modulo == "🏠 Inicio & Apps Oficiales":
    st.markdown(
        f"""
        <div class="basa-card">
            <h3>Gobernanza Tecnológica y Multiplataforma</h3>
            <p>Ecosistema seguro, trazable y verificado para <b>{st.session_state.subtitulo_app}</b>.</p>
            <p>Soporte y cumplimiento coordinado a través de <b>{st.session_state.correo_soporte}</b>.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        st.markdown("**🍏 iPhone / iOS**")
        st.button("App Store", key="btn_ios")
    with col_p2:
        st.markdown("**🤖 Android**")
        st.button("Google Play", key="btn_android")
    with col_p3:
        st.markdown("**💻 Web / PWA**")
        st.button("Abrir Web Online", key="btn_web")

    st.markdown(
        """
        <div class="basa-notice-ok">
            <h4>Fundamentos Jurídicos y Estándares Aplicados</h4>
            <ul>
                <li><b>Estándares Internacionales:</b> GAFI / FATF 40 Recomendaciones, NIIF / NIC / NICSP.</li>
                <li><b>Jurisdicción RD:</b> Ley 155-17 contra el Lavado de Activos, Ley 126-02 y normativa DGII / NOBACI.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

elif menu_modulo == "📊 Dashboard General & Consolidado":
    total_tx = db_session.query(RegistroTransaccion).filter(RegistroTransaccion.entidad_rnc == st.session_state.rnc_usuario).count()
    total_compras = db_session.query(Compra606ORM).filter(Compra606ORM.rnc_empresa == st.session_state.rnc_usuario).count()
    total_activos = db_session.query(ActivoFijoORM).filter(ActivoFijoORM.rnc_empresa == st.session_state.rnc_usuario).count()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transacciones Indexadas", f"{total_tx}")
    c2.metric("Registros 606 Oficiales", f"{total_compras}")
    c3.metric("Activos Fijos (NIC 16)", f"{total_activos}")
    c4.metric("Estado Operativo", "100/100 Activo")

    tx_recientes = (
        db_session.query(RegistroTransaccion)
        .filter(RegistroTransaccion.entidad_rnc == st.session_state.rnc_usuario)
        .order_by(RegistroTransaccion.id.desc())
        .limit(10)
        .all()
    )
    if tx_recientes:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "ID": t.id,
                        "Fecha": t.fecha_registro.strftime("%Y-%m-%d %H:%M"),
                        "Módulo": t.tipo_registro,
                        "Documento": t.documento_id,
                        "Monto Bruto": t.monto_bruto,
                        "Impuesto": t.impuesto_calculado,
                        "Retención": t.retencion_aplicada,
                        "Firma SHA-256": t.firma_hash,
                    }
                    for t in tx_recientes
                ]
            ),
            use_container_width=True,
        )
    else:
        st.info("Aún no hay transacciones registradas en la base de datos.")

elif menu_modulo == "🛒 Compras & Registros 606 Oficial (DGII)":
    tab_reg, tab_hist, tab_exp = st.tabs(["➕ Registrar Compra", "📋 Histórico 606", "📥 Exportar 606"])
    with tab_reg:
        with st.form("form_nuevo_606_prod"):
            col_a, col_b = st.columns(2)
            with col_a:
                periodo_ing = st.text_input("Período Fiscal (AAAAMM):", value=datetime.now().strftime("%Y%m"))
                rnc_suplidor_ing = st.text_input("RNC / Tax ID del Suplidor:", value="130123456")
                nombre_supl_ing = st.text_input("Nombre o Razón Social:", value="Suplidor Corporativo SRL")
                ncf_ing = st.text_input("NCF / Comprobante:", value="E310000000550")
            with col_b:
                sub_regimen = st.selectbox("Régimen Tributario:", cfg_fiscal["regimenes"])
                tipo_gasto = st.selectbox(
                    "Naturaleza del Gasto / Servicio:",
                    [
                        "Compra de Bienes / Mercancías",
                        "Servicios Profesionales (Honorarios)",
                        "Alquileres de Bienes Muebles/Inmuebles",
                    ],
                )
                monto_neto_ing = st.number_input(
                    f"Monto Base Imponible ({st.session_state.moneda_usuario}):",
                    min_value=0.0,
                    value=50000.0,
                    step=100.0,
                )

            if st.form_submit_button("🛒 Calcular y Registrar Compra 606", type="primary"):
                try:
                    calc_fiscal = MotorImpuestosGlobal.calcular_impuestos(
                        monto_neto_ing, pais_seleccionado, sub_regimen, tipo_gasto
                    )
                    nueva_compra = Compra606ORM(
                        rnc_empresa=st.session_state.rnc_usuario,
                        periodo=periodo_ing.strip(),
                        rnc_suplidor=rnc_suplidor_ing.strip(),
                        nombre_suplidor=nombre_supl_ing.strip(),
                        ncf_comprobante=ncf_ing.strip(),
                        total_monto_facturado=calc_fiscal["total_facturado"],
                        itbis_facturado=calc_fiscal["impuesto_nominal"],
                        retencion_isr=calc_fiscal["retencion_isr"] + calc_fiscal["retencion_impuesto"],
                        created_at=datetime.utcnow().isoformat(),
                    )
                    db_session.add(nueva_compra)
                    db_session.commit()
                    firma = registrar_transaccion_global(
                        pais=pais_seleccionado,
                        rnc=st.session_state.rnc_usuario,
                        doc_id=ncf_ing.strip(),
                        tipo="Compra 606",
                        bruto=calc_fiscal["total_facturado"],
                        impuesto=calc_fiscal["impuesto_nominal"],
                        retencion=calc_fiscal["retencion_isr"] + calc_fiscal["retencion_impuesto"],
                        detalles=calc_fiscal,
                        credencial=st.session_state.usuario_autenticado,
                    )
                    st.success(f"Compra `{ncf_ing}` registrada. Firma: `{firma}`")
                    st.json(calc_fiscal)
                except Exception as ex:
                    db_session.rollback()
                    st.error(f"Error al registrar compra: {ex}")

    with tab_hist:
        compras_db = db_session.query(Compra606ORM).filter(Compra606ORM.rnc_empresa == st.session_state.rnc_usuario).all()
        if compras_db:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": c.id,
                            "Período": c.periodo,
                            "RNC Suplidor": c.rnc_suplidor,
                            "Suplidor": c.nombre_suplidor,
                            "NCF": c.ncf_comprobante,
                            "Total Facturado": c.total_monto_facturado,
                            "Impuesto": c.itbis_facturado,
                            "Retenciones": c.retencion_isr,
                            "Estatus": c.estatus,
                        }
                        for c in compras_db
                    ]
                ),
                use_container_width=True,
            )
        else:
            st.info("No hay compras registradas.")

    with tab_exp:
        compras_db = db_session.query(Compra606ORM).filter(Compra606ORM.rnc_empresa == st.session_state.rnc_usuario).all()
        if compras_db:
            df_exp = pd.DataFrame(
                [
                    {
                        "RNC_Suplidor": c.rnc_suplidor,
                        "Periodo": c.periodo,
                        "NCF": c.ncf_comprobante,
                        "Total_Facturado": c.total_monto_facturado,
                        "ITBIS_Facturado": c.itbis_facturado,
                        "Retenciones": c.retencion_isr,
                    }
                    for c in compras_db
                ]
            )
            txt_606 = "\n".join(
                [f"606|{st.session_state.rnc_usuario}|{c.periodo}|{len(compras_db)}"]
                + [
                    f"{c.rnc_suplidor}|02|{c.ncf_comprobante}||{c.periodo}01|{c.total_monto_facturado:.2f}|{c.itbis_facturado:.2f}|{c.retencion_isr:.2f}"
                    for c in compras_db
                ]
            )
            st.download_button(
                "📄 Descargar TXT Formato 606",
                data=txt_606.encode("utf-8"),
                file_name=f"DGII_F_606_{st.session_state.rnc_usuario}.txt",
                mime="text/plain",
            )
        else:
            st.info("No hay registros para exportar.")

elif menu_modulo == "🏛️ Activos Fijos (NIIF / NIC 16 / NICSP)":
    tab_af_ver, tab_af_reg = st.tabs(["📋 Listado", "➕ Registrar Activo"])
    with tab_af_ver:
        activos_db = db_session.query(ActivoFijoORM).filter(ActivoFijoORM.rnc_empresa == st.session_state.rnc_usuario).all()
        if activos_db:
            df_af = pd.DataFrame(
                [
                    {
                        "Código": a.codigo_activo,
                        "Nombre": a.nombre_activo,
                        "Categoría": a.categoria_niif,
                        "Costo": a.costo_adquisicion,
                        "Residual": a.valor_residual,
                        "Vida Útil": a.vida_util_anios,
                        "Depreciación Anual": a.depreciacion_anual,
                        "Valor en Libros": a.valor_en_libros,
                    }
                    for a in activos_db
                ]
            )
            st.dataframe(df_af, use_container_width=True)
        else:
            st.info("No hay activos fijos registrados.")

    with tab_af_reg:
        with st.form("form_activo_prod"):
            col_a1, col_a2 = st.columns(2)
            with col_a1:
                cod_af = st.text_input("Código del Activo:", value=f"AF-{datetime.now().strftime('%Y%m%d-%H%M')}")
                nombre_af = st.text_input("Descripción del Activo:", value="Equipo de Cómputo Auditoría")
                cat_niif = st.selectbox(
                    "Categoría Normativa:",
                    [
                        "Propiedades, Planta y Equipo (NIC 16)",
                        "Propiedades, Planta y Equipo Sector Público (NICSP 17)",
                        "Activos Intangibles (NIC 38)",
                    ],
                )
                costo_adq = st.number_input("Costo de Adquisición:", min_value=0.0, value=250000.0)
            with col_a2:
                val_res = st.number_input("Valor Residual:", min_value=0.0, value=25000.0)
                vida_util = st.number_input("Vida Útil (Años):", min_value=1, value=5)
                val_razonable = st.number_input("Valor de Mercado / Recuperable:", min_value=0.0, value=220000.0)

            if st.form_submit_button("🏛️ Guardar Activo Fijo", type="primary"):
                res_dep = MotorFinancieroCorporativo.calcular_depreciacion(
                    costo_adq, val_res, int(vida_util), cat_niif, val_razonable
                )
                try:
                    nuevo_af = ActivoFijoORM(
                        rnc_empresa=st.session_state.rnc_usuario,
                        codigo_activo=cod_af.strip(),
                        nombre_activo=nombre_af.strip(),
                        categoria_niif=cat_niif,
                        costo_adquisicion=costo_adq,
                        valor_residual=val_res,
                        vida_util_anios=int(vida_util),
                        depreciacion_anual=res_dep["depreciacion_anual"],
                        valor_en_libros=res_dep["valor_en_libros_final"],
                        created_at=datetime.utcnow().isoformat(),
                    )
                    db_session.add(nuevo_af)
                    db_session.commit()
                    registrar_transaccion_global(
                        pais=pais_seleccionado,
                        rnc=st.session_state.rnc_usuario,
                        doc_id=cod_af.strip(),
                        tipo="Activo Fijo NIC 16",
                        bruto=costo_adq,
                        impuesto=0.0,
                        retencion=0.0,
                        detalles=res_dep,
                        credencial=st.session_state.usuario_autenticado,
                    )
                    st.success(f"Activo `{cod_af}` registrado.")
                    st.json(res_dep)
                except Exception as ex:
                    db_session.rollback()
                    st.error(f"Error al guardar activo: {ex}")

elif menu_modulo == "🛡️ Contratos de Seguros (NIIF 17)":
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        poliza_id = st.text_input("Número de Póliza:", value="POL-2026-001")
        prima = st.number_input(f"Prima Total ({st.session_state.moneda_usuario}):", min_value=0.0, value=120000.0)
    with col_s2:
        meses_cobertura = st.slider("Vigencia (Meses):", 1, 36, 12)
        meses_devengados = st.number_input("Meses Devengados:", min_value=0, max_value=36, value=3)

    if st.button("⚡ Calcular Devengo NIIF 17", type="primary"):
        res_seg = MotorFinancieroCorporativo.calcular_amortizacion_seguros(prima, meses_cobertura, int(meses_devengados))
        firma = registrar_transaccion_global(
            pais=pais_seleccionado,
            rnc=st.session_state.rnc_usuario,
            doc_id=poliza_id.strip(),
            tipo="Seguro NIIF 17",
            bruto=prima,
            impuesto=0.0,
            retencion=0.0,
            detalles=res_seg,
            credencial=st.session_state.usuario_autenticado,
        )
        st.success(f"Cálculo indexado. Firma: `{firma}`")
        st.json(res_seg)

elif menu_modulo == "📋 Evaluación y Control Interno (NOBACI / COSO)":
    v1 = st.selectbox("1. Ambiente de Control: ¿Código de ética vigente?", ["Sí", "No", "En Proceso"])
    v2 = st.selectbox("2. Actividades de Control: ¿Separación de funciones?", ["Sí", "No", "En Proceso"])
    v3 = st.selectbox("3. Evaluación de Riesgos: ¿Matriz de riesgos periódica?", ["Sí", "No", "En Proceso"])
    v4 = st.selectbox("4. Información y Comunicación: ¿Registros trazables?", ["Sí", "No", "En Proceso"])
    v5 = st.selectbox("5. Monitoreo: ¿Auditorías internas periódicas?", ["Sí", "No", "En Proceso"])

    if st.button("🔐 Sellar Evaluación con SHA-256", type="primary"):
        puntaje = sum(20 if r == "Sí" else (10 if r == "En Proceso" else 0) for r in [v1, v2, v3, v4, v5])
        matriz = {
            "ambiente_control": v1,
            "actividades_control": v2,
            "evaluacion_riesgos": v3,
            "informacion_comunicacion": v4,
            "monitoreo": v5,
            "madurez_pct": puntaje,
        }
        firma = registrar_transaccion_global(
            pais=pais_seleccionado,
            rnc=st.session_state.rnc_usuario,
            doc_id=f"NOBACI-{datetime.now().strftime('%Y%m%d')}",
            tipo="Control NOBACI/COSO",
            bruto=float(puntaje),
            impuesto=0.0,
            retencion=0.0,
            detalles=matriz,
            credencial=st.session_state.usuario_autenticado,
        )
        st.success(f"Evaluación registrada ({puntaje}%). Firma: `{firma}`")

elif menu_modulo == "🚀 Facturador Gratuito & Multicertificado e-CF":
    with st.form("form_ecf_prod"):
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            tipo_ecf = st.selectbox(
                "Tipo de Comprobante:",
                [
                    "E31 - Factura de Crédito Fiscal",
                    "E32 - Factura de Consumo",
                    "E44 - Regímenes Especiales",
                    "E45 - Gubernamental",
                ],
            )
            secuencia = st.text_input("Secuencia e-NCF:", value="E310000000100")
            rnc_cliente = st.text_input("RNC / ID Receptor:", value="101010101")
        with col_f2:
            sub_reg_ecf = st.selectbox("Régimen Emisor:", cfg_fiscal["regimenes"])
            monto_neto = st.number_input(f"Monto Neto ({st.session_state.moneda_usuario}):", min_value=0.0, value=150000.0)

        if st.form_submit_button("⚡ Emitir y Firmar e-CF", type="primary"):
            calc_ecf = MotorImpuestosGlobal.calcular_impuestos(
                monto_neto, pais_seleccionado, sub_reg_ecf, "Compra de Bienes / Mercancías"
            )
            payload_ecf = {
                "tipo_ecf": tipo_ecf,
                "secuencia": secuencia,
                "emisor_rnc": st.session_state.rnc_usuario,
                "receptor_rnc": rnc_cliente,
                **calc_ecf,
            }
            firma_ecf = registrar_transaccion_global(
                pais=pais_seleccionado,
                rnc=st.session_state.rnc_usuario,
                doc_id=secuencia.strip(),
                tipo="Emisión e-CF",
                bruto=calc_ecf["total_facturado"],
                impuesto=calc_ecf["impuesto_nominal"],
                retencion=0.0,
                detalles=payload_ecf,
                credencial=st.session_state.usuario_autenticado,
            )
            st.success(f"Comprobante `{secuencia}` firmado. Hash: `{firma_ecf}`")
            st.json(payload_ecf)

elif menu_modulo == "🖨️ Centro de Reportes Independientes (Segregados)":
    tab_rf, tab_rfin, tab_raud = st.tabs(["📑 Fiscal", "📊 Financiero", "🕵️‍♂️ Auditoría"])
    with tab_rf:
        compras_db = db_session.query(Compra606ORM).filter(Compra606ORM.rnc_empresa == st.session_state.rnc_usuario).all()
        if compras_db:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Período": c.periodo,
                            "RNC Suplidor": c.rnc_suplidor,
                            "Nombre": c.nombre_suplidor,
                            "NCF": c.ncf_comprobante,
                            "Total": c.total_monto_facturado,
                            "Impuesto": c.itbis_facturado,
                            "Retención": c.retencion_isr,
                        }
                        for c in compras_db
                    ]
                ),
                use_container_width=True,
            )
        else:
            st.info("Sin registros fiscales.")

    with tab_rfin:
        activos_db = db_session.query(ActivoFijoORM).filter(ActivoFijoORM.rnc_empresa == st.session_state.rnc_usuario).all()
        if activos_db:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Código": a.codigo_activo,
                            "Nombre": a.nombre_activo,
                            "Norma": a.categoria_niif,
                            "Costo": a.costo_adquisicion,
                            "Depreciación": a.depreciacion_anual,
                            "Valor Libros": a.valor_en_libros,
                        }
                        for a in activos_db
                    ]
                ),
                use_container_width=True,
            )
        else:
            st.info("Sin activos fijos registrados.")

    with tab_raud:
        tx_aud = db_session.query(RegistroTransaccion).filter(RegistroTransaccion.entidad_rnc == st.session_state.rnc_usuario).all()
        if tx_aud:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": t.id,
                            "Fecha UTC": t.fecha_registro.strftime("%Y-%m-%d %H:%M:%S"),
                            "Tipo": t.tipo_registro,
                            "Documento": t.documento_id,
                            "Monto": t.monto_bruto,
                            "Hash SHA-256": t.firma_hash,
                        }
                        for t in tx_aud
                    ]
                ),
                use_container_width=True,
            )
        else:
            st.info("Sin bitácora de auditoría todavía.")
