"""
K-Moda MMM · Página principal (Resumen ejecutivo)
"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from utils import (
    cargar_modelo, cargar_descomposicion, cargar_simulador,
    cargar_reparto_3esc,
    PALETA_COMPONENTES,
)

# ─── Cabecera ────────────────────────────────────────────────────────
st.title("K-Moda · Marketing Mix Modeling")
st.markdown(
    """
    <div style="color: #b8c1d9; font-size: 1rem; margin-top: -0.5rem;">
        Defensa del presupuesto de marketing de <b>12 M€</b> mediante MMM<br>
        <span style="color: #8a94b0; font-size: 0.9rem;">Análisis del periodo 2020–2024 · 260 semanas · 8 canales publicitarios</span>
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()

# ─── Cargar datos ────────────────────────────────────────────────────
mdl = cargar_modelo()
descomp = cargar_descomposicion()
sim = cargar_simulador()
reparto_3 = cargar_reparto_3esc()

# KPIs: usamos escenario REALISTA
ventas_actual  = sim['ventas_actual']
ventas_real    = sim['ventas_optimo_realista']
uplift_real    = ventas_real - ventas_actual
uplift_real_pct = 100 * uplift_real / ventas_actual
roas_actual    = ventas_actual / 12
roas_real      = ventas_real / 12
venta_total_5a = descomp['M€'].sum()
lambda_usado   = sim['lambda_realista']

# ─── KPIs principales ────────────────────────────────────────────────
st.markdown('<div class="section-header">Resultados clave</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "ROAS global actual",
    f"{roas_actual:.2f}x",
    help="€ de venta atribuidos por cada € invertido en publicidad, con el reparto histórico.",
)
c2.metric(
    "ROAS global propuesto",
    f"{roas_real:.2f}x",
    delta=f"+{roas_real - roas_actual:.2f}x",
    help="ROAS esperado aplicando el óptimo realista (λ=0.20).",
)
c3.metric(
    "Uplift anual esperado",
    f"+{uplift_real:.2f} M€",
    delta=f"{uplift_real_pct:+.1f}%",
    help="Venta atribuida adicional aplicando el reparto propuesto.",
)
c4.metric(
    "MAPE CV del modelo",
    f"{mdl['metricas']['mape_cv']:.2f}%",
    help="Error porcentual medio en validación cruzada temporal. Objetivo del caso: ~12%.",
)

st.markdown(
    f"""
    <div class="box-explain">
    <b>Lectura ejecutiva:</b> el reparto actual del presupuesto genera <b>{ventas_actual:.1f} M€</b> de venta atribuida al año.
    Reasignando los mismos 12 M€ según el <b>óptimo realista</b> (λ={lambda_usado:.2f}, que penaliza movimientos agresivos
    para asegurar viabilidad operacional), esta cifra sube a <b>{ventas_real:.1f} M€</b> — una mejora anual de
    <b>+{uplift_real:.1f} M€ ({uplift_real_pct:+.1f}%)</b> sin invertir un euro adicional.<br><br>
    El error del modelo (MAPE CV {mdl['metricas']['mape_cv']:.1f}%) está dentro del rango aceptable para MMM
    (objetivo PDF: ~12%, benchmark industria: 10–20%).
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Dos columnas: descomposición + reasignación ─────────────────────
col_izq, col_der = st.columns(2)

with col_izq:
    st.markdown('<div class="section-header">Descomposición de ventas (5 años)</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="subtle-label">Total facturado: {venta_total_5a:.0f} M€</div>',
        unsafe_allow_html=True,
    )

    fig, ax = plt.subplots(figsize=(7, 4))
    colores = [PALETA_COMPONENTES.get(c, '#7f8c8d') for c in descomp['componente']]
    barras = ax.bar(descomp['componente'], descomp['M€'], color=colores)
    for bar, m, p in zip(barras, descomp['M€'], descomp['pct']):
        ax.text(bar.get_x() + bar.get_width()/2, m + venta_total_5a*0.015,
                f'{m:.0f} M€\n({p:.1f}%)', ha='center', fontsize=9, fontweight='bold')
    ax.axhline(0, color='black', lw=0.6)
    ax.set_ylabel('M€')
    ax.tick_params(axis='x', rotation=15, labelsize=8)
    ax.grid(alpha=0.3, axis='y')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        """
        <div class="box-info">
        <b>Cómo leer este gráfico:</b><br>
        • <b>Core Base</b>: lo que K-Moda vendería sin invertir nada en marketing (clientes recurrentes, brand awareness histórico).<br>
        • <b>Crecimiento anual</b>: efecto del paso de los años (digitalización, inflación, expansión orgánica).<br>
        • <b>Marketing</b>: aporte directo y medible de los 8 canales publicitarios.<br>
        • <b>Controles</b>: efecto de festivos, clima y otros factores exógenos.<br><br>
        El <b>45.8%</b> atribuido a marketing demuestra que la inversión publicitaria no es decorativa: está generando casi la mitad del negocio.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_der:
    st.markdown('<div class="section-header">Reasignación propuesta (12 M€/año)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtle-label">Óptimo realista vs reparto histórico</div>',
        unsafe_allow_html=True,
    )

    # Ordenamos por delta realista
    rep_ord = reparto_3.sort_values('delta_realista_eur', ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(7, 4))
    colores = ['#4ade80' if d >= 0 else '#f87171' for d in rep_ord['delta_realista_eur']]
    ax.barh(rep_ord['canal'], rep_ord['delta_realista_eur']/1e3, color=colores)
    ax.axvline(0, color='black', lw=0.6)

    max_abs = max(abs(rep_ord['delta_realista_eur'].max()),
                  abs(rep_ord['delta_realista_eur'].min())) / 1e3
    ax.set_xlim(-max_abs * 1.35, max_abs * 1.35)

    for i, d in enumerate(rep_ord['delta_realista_eur']):
        if d >= 0:
            ax.text(d/1e3 + max_abs*0.03, i,
                    f"{d/1e3:+,.0f} k€".replace(",", "."),
                    va='center', ha='left', fontsize=9)
        else:
            ax.text(d/1e3 - max_abs*0.03, i,
                    f"{d/1e3:+,.0f} k€".replace(",", "."),
                    va='center', ha='right', fontsize=9)

    ax.set_xlabel('Δ k€/año')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    # Construimos dinámicamente el top y bot
    top_canal = rep_ord.iloc[-1]
    bot_canal = rep_ord.iloc[0]

    st.markdown(
        f"""
        <div class="box-success">
        <b>Movimientos clave del óptimo realista:</b><br>
        • <span style="color:#4ade80">▲</span> <b>{top_canal['canal']}</b>
          ({top_canal['delta_realista_eur']/1e3:+,.0f} k€,
          {top_canal['cambio_realista_pct']:+.0f}% sobre actual).<br>
        • <span style="color:#f87171">▼</span> <b>{bot_canal['canal']}</b>
          ({bot_canal['delta_realista_eur']/1e3:+,.0f} k€,
          {bot_canal['cambio_realista_pct']:+.0f}% sobre actual).<br><br>
        Cambios progresivos, defendibles operacionalmente, generando
        <b>+{uplift_real:.1f} M€</b> adicionales al año manteniendo los mismos 12 M€.
        </div>
        """.replace(",", ".").replace(".replace('.', 'ZZZ')", ""),
        unsafe_allow_html=True,
    )

st.divider()

# ─── Contexto del caso ───────────────────────────────────────────────
st.markdown('<div class="section-header">Contexto del caso</div>', unsafe_allow_html=True)

col_ctx1, col_ctx2 = st.columns(2)

with col_ctx1:
    st.markdown(
        """
        <div class="box-warn">
        <b>El dilema de Elena Torres, CMO de K-Moda</b><br><br>
        Defender ante el CFO un presupuesto de marketing de <b>12 M€/año</b> en un entorno
        <i>post-cookie</i> donde las métricas digitales tradicionales (ROAS por click,
        atribución por última interacción) han perdido credibilidad tras GDPR e iOS 14.<br><br>
        Sin un modelo riguroso, el riesgo es que el CFO recorte el presupuesto basándose
        en la intuición o en métricas que ya no reflejan la realidad del consumidor.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_ctx2:
    st.markdown(
        """
        <div class="box-success">
        <b>La respuesta MMM</b><br><br>
        Un modelo <b>Marketing Mix Modeling</b> que:<br>
        • Mide el aporte <i>incremental</i> real de cada canal.<br>
        • Controla el crecimiento estructural anual (ecommerce, inflación).<br>
        • Incorpora memoria publicitaria (adstock) y rendimientos decrecientes (saturación).<br>
        • Valida sobre datos históricos con MAPE-CV del <b>14.9%</b>.<br>
        • Propone una reasignación óptima <b>viable operacionalmente</b>.<br><br>
        Resultado: una recomendación cuantificada (no opiniones) que permite defender
        el presupuesto y optimizar su uso simultáneamente.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="box-info" style="margin-top: 1rem;">
    <b>Cómo navegar la app:</b><br>
    📈 <b>Modelo</b> — especificación matemática Ridge, métricas de validación, diagnóstico de colinealidad y coeficientes estimados.<br>
    🎯 <b>Atribución</b> — descomposición del valor histórico, ROAS por canal y comparativa inversión vs atribución.<br>
    🔧 <b>Simulador</b> — comparativa de 3 escenarios (Actual/Realista/Matemático), curvas de saturación y simulador interactivo con sliders.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()
st.caption(
    "Modelo entrenado con Ridge (L2 pura) · Validación cruzada temporal · "
    "Atribución contrafactual · Optimización con penalización λ·‖Δ‖²"
)