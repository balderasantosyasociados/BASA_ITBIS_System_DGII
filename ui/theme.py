import streamlit as st


def apply_basa_light_theme() -> None:
    st.markdown(
        """
        <style>
            /* Fondo principal claro y texto oscuro legible */
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stHeader"],
            [data-testid="stToolbar"] {
                background-color: #F8FAFC !important;
                color: #111827 !important;
            }

            /* Barra lateral clara */
            [data-testid="stSidebar"],
            [data-testid="stSidebar"] > div {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                border-right: 1px solid #E2E8F0 !important;
            }

            /* Tipografía general en negro/gris oscuro (sin dorado ni blanco sobre fondo claro) */
            h1, h2, h3, h4, h5, h6, p, span, div, label, li,
            .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li {
                color: #111827 !important;
            }

            /* Enlaces visibles sobre fondo claro */
            a, a:visited {
                color: #1D4ED8 !important;
                text-decoration: underline;
            }

            /* Alertas y cajas de aviso (evita bloques azul marino/negro con texto oscuro) */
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

            /* Botones (incluyendo "Cerrar Aviso" y acciones de módulos) */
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

            /* Inputs, selectbox y áreas de texto */
            input,
            textarea,
            [data-baseweb="select"] > div,
            [data-baseweb="input"] > div {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                border-color: #CBD5E1 !important;
            }

            /* Tablas y dataframes */
            [data-testid="stDataFrame"],
            [data-testid="stTable"] {
                background-color: #FFFFFF !important;
                color: #111827 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
