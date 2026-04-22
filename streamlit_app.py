"""
K-Moda · Marketing Mix Modeling
Navegación principal de la app con st.navigation + estilos globales.
"""
import streamlit as st

# ─── Configuración global ────────────────────────────────────────────
st.set_page_config(
    page_title="K-Moda · MMM",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS GLOBAL · Paleta dashboard ejecutivo ─────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --bg-main: #0a0e1a;
    --bg-card: #131826;
    --bg-card-hover: #1a2034;
    --border-soft: #1f2738;
    --border-accent: #2a3550;
    --text-primary: #e8ecf4;
    --text-secondary: #b8c1d9;
    --text-muted: #8a94b0;
    --accent-gold: #d4af37;
    --accent-gold-bright: #f4cf65;
    --navy-deep: #0f1729;
    --navy-medium: #1e2c4f;
    --green: #4ade80;
    --red: #f87171;
    --amber: #fbbf24;
    --blue: #60a5fa;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.02em;
}
h1 { font-weight: 800 !important; }
h2 { font-weight: 700 !important; }
h3 { font-weight: 600 !important; }

/* Fondo principal */
.main { background-color: var(--bg-main); }
[data-testid="stAppViewContainer"] { background-color: var(--bg-main); }

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--navy-deep);
    border-right: 1px solid var(--border-soft);
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] li a {
    color: var(--text-secondary);
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] li a:hover {
    color: var(--accent-gold) !important;
}

/* KPI cards (st.metric) */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, var(--bg-card) 0%, var(--navy-medium) 100%);
    border: 1px solid var(--border-accent);
    border-radius: 12px;
    padding: 18px 22px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3);
}
[data-testid="stMetric"] > div:first-child {  /* label */
    color: var(--text-secondary) !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 500 !important;
}
[data-testid="stMetricValue"] {
    color: var(--accent-gold-bright) !important;
    font-family: 'Playfair Display', serif !important;
    font-weight: 700 !important;
    font-size: 2rem !important;
    line-height: 1.1 !important;
}
[data-testid="stMetricDelta"] {
    color: var(--green) !important;
    font-size: 0.85rem !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card);
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    font-weight: 500;
    color: var(--text-secondary);
}
.stTabs [aria-selected="true"] {
    background: var(--accent-gold) !important;
    color: var(--navy-deep) !important;
    font-weight: 700;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border-radius: 10px;
    border: 1px solid var(--border-soft);
    overflow: hidden;
}

/* Expanders */
[data-testid="stExpander"] {
    background: var(--bg-card);
    border: 1px solid var(--border-soft);
    border-radius: 10px;
}
[data-testid="stExpander"] summary {
    color: var(--accent-gold) !important;
    font-weight: 600;
}

/* Divider más sutil */
hr {
    border-color: var(--border-soft) !important;
    margin: 1.5rem 0 !important;
}

/* Caption más legible */
[data-testid="stCaptionContainer"] {
    color: var(--text-muted) !important;
    font-style: italic;
}

/* === CAJAS PERSONALIZADAS ============================================ */
.box-info, .box-warn, .box-success, .box-explain {
    border-radius: 10px;
    padding: 14px 18px;
    margin: 10px 0;
    font-size: 0.88rem;
    line-height: 1.55;
    color: var(--text-secondary);
}
.box-info {
    background: rgba(96, 165, 250, 0.08);
    border-left: 3px solid var(--blue);
}
.box-warn {
    background: rgba(251, 191, 36, 0.08);
    border-left: 3px solid var(--amber);
}
.box-success {
    background: rgba(74, 222, 128, 0.08);
    border-left: 3px solid var(--green);
}
.box-explain {
    background: rgba(212, 175, 55, 0.06);
    border-left: 3px solid var(--accent-gold);
}
.box-info b, .box-warn b, .box-success b, .box-explain b {
    color: var(--text-primary);
}

/* Section header dorado */
.section-header {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--accent-gold);
    margin: 1.5rem 0 0.8rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border-accent);
}

/* Subtítulos secundarios */
.subtle-label {
    color: var(--text-muted);
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)

# ─── Definición de páginas ───────────────────────────────────────────
pg_resumen = st.Page(
    "views/resumen.py",
    title="Resumen ejecutivo",
    icon="📊",
    default=True,
)
pg_modelo = st.Page(
    "views/modelo.py",
    title="Modelo",
    icon="📈",
)
pg_atribucion = st.Page(
    "views/atribucion.py",
    title="Atribución",
    icon="🎯",
)
pg_simulador = st.Page(
    "views/simulador.py",
    title="Simulador",
    icon="🔧",
)

# Navegación
nav = st.navigation([pg_resumen, pg_modelo, pg_atribucion, pg_simulador])
nav.run()

# ─── Pie del sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style="
            margin-top: 0rem;
            padding-top: 0rem;
            border-top: none;
            font-size: 0.82rem;
            color: rgba(232, 236, 244, 0.5);
            line-height: 1.6;
        ">
            <strong style="color: #d4af37; font-family: 'Playfair Display', serif; font-size: 0.95rem;">Álvaro Santamaría Antón</strong><br>
            <span style="font-size: 0.78rem;">Caso práctico · K-Moda MMM</span><br>
            <span style="font-size: 0.78rem;">UAX · 2026</span>
        </div>
        """,
        unsafe_allow_html=True,
    )