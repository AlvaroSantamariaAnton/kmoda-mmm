"""
Utilidades comunes para la app Streamlit de K-Moda MMM.
Centraliza la carga de modelos/datos y funciones del simulador.
"""
from pathlib import Path
import pickle
import pandas as pd
import numpy as np
import streamlit as st

# Ruta a los datos (relativa a la raíz del app)
DATA_DIR = Path(__file__).parent / "data"

# ─── Carga cacheada de artefactos ────────────────────────────────────
@st.cache_data
def cargar_modelo():
    """Devuelve el dict con modelo, scaler, features, coeficientes, métricas."""
    with open(DATA_DIR / "modelo_ridge_conjunto.pkl", "rb") as f:
        return pickle.load(f)

@st.cache_data
def cargar_atribucion():
    return pd.read_csv(DATA_DIR / "atribucion_por_canal.csv")

@st.cache_data
def cargar_descomposicion():
    return pd.read_csv(DATA_DIR / "descomposicion_ventas.csv")

@st.cache_data
def cargar_reparto():
    return pd.read_csv(DATA_DIR / "reparto_optimo_vs_actual.csv")

@st.cache_data
def cargar_roas_comp():
    return pd.read_csv(DATA_DIR / "roas_actual_vs_optimo.csv")

@st.cache_data
def cargar_coeficientes():
    return pd.read_csv(DATA_DIR / "coeficientes_ridge_conjunto.csv")

@st.cache_data
def cargar_simulador():
    """Calibración del simulador (ks, betas_log, reparto óptimo, etc.)."""
    with open(DATA_DIR / "simulador_calibracion.pkl", "rb") as f:
        return pickle.load(f)
    
@st.cache_data
def cargar_reparto_3esc():
    return pd.read_csv(DATA_DIR / "reparto_3escenarios.csv")

@st.cache_data
def cargar_roas_3esc():
    return pd.read_csv(DATA_DIR / "roas_3escenarios.csv")

# ─── Constantes de presentación ──────────────────────────────────────
COLORES_CANAL = {
    'prensa':       '#8e44ad',
    'exterior':     '#2c3e50',
    'radio_local':  '#16a085',
    'display':      '#2980b9',
    'video_online': '#c0392b',
    'social_paid':  '#e67e22',
    'paid_search':  '#27ae60',
    'email_crm':    '#95a5a6',
}

PALETA_COMPONENTES = {
    'Core Base (β₀)':              '#34495e',
    'Crecimiento anual (dummies)': '#3498db',
    'Marketing':                   '#27ae60',
    'Controles (festivos, clima)': '#e67e22',
}

def format_eur(v, decimales=2):
    """Formatea números a M€ con separador de miles."""
    return f"{v:,.{decimales}f}".replace(",", ".")

@st.cache_data
def cargar_df_modelable():
    return pd.read_csv(DATA_DIR / "df_modelable.csv", parse_dates=['semana_inicio'])