"""
K-Moda MMM · Página Atribución
Descomposición del valor y ROAS por canal (escenario actual).
"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from utils import (
    cargar_atribucion, cargar_descomposicion,
    COLORES_CANAL, PALETA_COMPONENTES
)

st.title("Atribución por canal")
st.markdown(
    """
    <div style="color: #b8c1d9; font-size: 1rem; margin-top: -0.5rem;">
        Descomposición del valor histórico y ROAS del reparto actual
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()

# ─── Cargar datos ────────────────────────────────────────────────────
atrib = cargar_atribucion()
descomp = cargar_descomposicion()

venta_total = descomp['M€'].sum()
total_mkt = atrib['venta_atrib_M'].sum()
total_inv = atrib['inversion_bruta_M'].sum()
roas_global = total_mkt / total_inv

# ─── KPIs ────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Resultados de la atribución (5 años)</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Venta total (5 años)", f"{venta_total:.0f} M€")
c2.metric("Atribuido a marketing", f"{total_mkt:.0f} M€",
          delta=f"{100*total_mkt/venta_total:.1f}% del total")
c3.metric("Inversión total", f"{total_inv:.0f} M€")
c4.metric("ROAS global", f"{roas_global:.2f}x",
          help="€ de venta atribuidos por cada € invertido en publicidad")

st.markdown(
    f"""
    <div class="box-explain">
    <b>Lectura ejecutiva:</b> en 5 años K-Moda facturó <b>{venta_total:.0f} M€</b>, de los cuales
    <b>{total_mkt:.0f} M€ ({100*total_mkt/venta_total:.1f}%)</b> son atribuibles directamente al marketing.
    Con una inversión publicitaria de <b>{total_inv:.0f} M€</b>, el <b>ROAS global de {roas_global:.2f}x</b>
    sitúa a K-Moda en el rango saludable del retail textil (benchmark sector: 3-7x).
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Metodología ─────────────────────────────────────────────────────
with st.expander("¿Cómo se calcula la atribución?"):
    col_met1, col_met2 = st.columns([2, 3])
    with col_met1:
        st.markdown(
            """
            <div class="box-info">
            Usamos <b>atribución contrafactual</b>: predecir las ventas con la inversión real,
            luego predecirlas poniendo a cero la columna del canal $m$, y la diferencia es
            la venta atribuida a ese canal.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.latex(r"V_m = \hat{Y}_{\text{real}} - \hat{Y}_{m=0}")
    with col_met2:
        st.markdown(
            """
            <div class="box-explain">
            <b>¿Por qué este método?</b><br><br>
            El método clásico (multiplicar coeficiente por inversión) <b>falla en presencia de
            colinealidad severa</b> entre canales. El contrafactual mide el <b>efecto incremental
            real</b> de cada canal asumiendo que los demás siguen activos.<br><br>
            Es el estándar en MMM moderno (Meta MMM, Google Lightweight MMM, Robyn de Meta).
            </div>
            """,
            unsafe_allow_html=True,
        )

# ─── Fila 1: Descomposición + Venta atribuida ────────────────────────
col_izq, col_der = st.columns(2)

with col_izq:
    st.markdown('<div class="section-header">Descomposición del negocio</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="subtle-label">Desglose de los {venta_total:.0f} M€ facturados en 5 años</div>',
        unsafe_allow_html=True,
    )

    fig, ax = plt.subplots(figsize=(7, 4.5))
    colores = [PALETA_COMPONENTES.get(c, '#7f8c8d') for c in descomp['componente']]
    barras = ax.bar(descomp['componente'], descomp['M€'], color=colores)
    for bar, m, p in zip(barras, descomp['M€'], descomp['pct']):
        offset = venta_total * 0.015
        ax.text(bar.get_x() + bar.get_width()/2, m + np.sign(m)*offset,
                f'{m:.0f} M€\n({p:.1f}%)', ha='center',
                fontsize=9, fontweight='bold')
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
        <b>Cómo leer este desglose:</b><br>
        • <b>Core Base</b> — lo que K-Moda vendería sin gastar en marketing (clientes recurrentes, marca consolidada).<br>
        • <b>Crecimiento anual</b> — efecto del paso del tiempo (digitalización, inflación, expansión).<br>
        • <b>Marketing</b> — aporte directo y medible de los 8 canales publicitarios.<br>
        • <b>Controles</b> — calendario, clima, festivos.<br><br>
        El marketing aporta <b>casi la mitad del negocio</b>: una métrica potente para defender
        el presupuesto ante el CFO.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_der:
    st.markdown('<div class="section-header">Venta atribuida por canal</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtle-label">Contribución de cada canal a los 351 M€ de marketing</div>',
        unsafe_allow_html=True,
    )

    atrib_ord = atrib.sort_values('venta_atrib_M', ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    colores = [COLORES_CANAL.get(c, '#7f8c8d') for c in atrib_ord['canal']]
    ax.barh(atrib_ord['canal'], atrib_ord['venta_atrib_M'], color=colores)
    for i, (v, p) in enumerate(zip(atrib_ord['venta_atrib_M'], atrib_ord['peso_%'])):
        ax.text(v + atrib_ord['venta_atrib_M'].max()*0.02, i,
                f'{v:.1f} M€  ({p:.1f}%)', va='center', fontsize=9)
    ax.set_xlabel('M€')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    top_canal = atrib_ord.iloc[-1]
    bot_canal = atrib_ord.iloc[0]
    st.markdown(
        f"""
        <div class="box-success">
        <b>Ranking de canales por aporte:</b><br>
        🥇 <b>{top_canal['canal']}</b> lidera con <b>{top_canal['venta_atrib_M']:.1f} M€</b>
        ({top_canal['peso_%']:.1f}% del marketing total).<br>
        🔻 <b>{bot_canal['canal']}</b> cierra el ranking con <b>{bot_canal['venta_atrib_M']:.1f} M€</b>.<br><br>
        Esta diferencia abismal (más de 30×) indica que <b>no todos los canales merecen el mismo trato</b>.
        El simulador propondrá una reasignación basada en estas atribuciones.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Fila 2: ROAS + comparación inversión vs atribución ──────────────
col_izq2, col_der2 = st.columns(2)

with col_izq2:
    st.markdown('<div class="section-header">ROAS por canal</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtle-label">€ de venta atribuidos por cada € invertido</div>',
        unsafe_allow_html=True,
    )

    atrib_roas = atrib.sort_values('ROAS', ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    colores = ['#4ade80' if r >= 1 else '#f87171' for r in atrib_roas['ROAS']]
    ax.barh(atrib_roas['canal'], atrib_roas['ROAS'], color=colores)
    ax.axvline(1, color='black', linestyle='--', lw=1, alpha=0.6, label='Break-even')
    for i, r in enumerate(atrib_roas['ROAS']):
        ax.text(r + atrib_roas['ROAS'].max()*0.02, i, f'{r:.2f}x',
                va='center', fontsize=9)
    ax.set_xlabel('ROAS (x)')
    ax.legend(loc='lower right')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        f"""
        <div class="box-warn">
        <b>Rango muy amplio: {atrib['ROAS'].min():.2f}x → {atrib['ROAS'].max():.2f}x</b><br><br>
        Esta dispersión es la <b>señal de que el reparto actual NO está optimizado</b>.
        En un mix óptimo, los ROAS marginales convergerían (la diferencia se reduciría
        drásticamente). Que prensa esté en 18× y email_crm en 0× indica que hay margen
        enorme para mover dinero entre canales sin gastar más.<br><br>
        <b>Línea negra discontinua</b> = break-even (ROAS = 1×). Por debajo, el canal
        no recupera ni lo invertido.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_der2:
    st.markdown('<div class="section-header">¿Invertimos donde mejor retorna?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtle-label">Comparativa del % de inversión vs el % de atribución</div>',
        unsafe_allow_html=True,
    )

    pct_inv = 100 * atrib['inversion_bruta_M'] / atrib['inversion_bruta_M'].sum()
    comp = pd.DataFrame({
        'canal': atrib['canal'],
        'pct_inv': pct_inv.values,
        'pct_atr': atrib['peso_%'].values,
    }).sort_values('pct_inv', ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    x_pos = np.arange(len(comp))
    ax.barh(x_pos - 0.2, comp['pct_inv'], 0.4, label='% Inversión', color='#fbbf24')
    ax.barh(x_pos + 0.2, comp['pct_atr'], 0.4, label='% Atribución', color='#60a5fa')
    ax.set_yticks(x_pos)
    ax.set_yticklabels(comp['canal'])
    ax.set_xlabel('% del total')
    ax.legend(loc='lower right')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        """
        <div class="box-info">
        <b>Cómo leer la comparativa:</b><br>
        • <span style="color:#fbbf24"><b>Naranja</b></span> = % del presupuesto que recibe ese canal.<br>
        • <span style="color:#60a5fa"><b>Azul</b></span> = % de las ventas que genera ese canal.<br><br>
        Cuando la <b>barra azul es más larga que la naranja</b> (prensa, exterior),
        el canal está <b>infrautilizado</b> — recibe poca inversión pero retorna mucho.<br><br>
        Cuando la <b>naranja es más larga que la azul</b> (paid_search, social_paid),
        el canal está <b>sobreinvertido</b> — recibe mucha inversión pero retorna poco.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Tabla completa ──────────────────────────────────────────────────
st.markdown('<div class="section-header">Tabla detallada</div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="box-info">
    Detalle numérico completo de la atribución por canal: inversión bruta acumulada,
    coeficiente Ridge estimado, venta atribuida, ROAS y peso relativo en el mix.
    Útil para auditar y justificar cada cifra ante el comité.
    </div>
    """,
    unsafe_allow_html=True,
)

tabla = atrib.copy()
tabla['inversion_bruta_M'] = tabla['inversion_bruta_M'].map(lambda x: f"{x:.2f} M€")
tabla['venta_atrib_M'] = tabla['venta_atrib_M'].map(lambda x: f"{x:.2f} M€")
tabla['ROAS'] = tabla['ROAS'].map(lambda x: f"{x:.2f}x")
tabla['peso_%'] = tabla['peso_%'].map(lambda x: f"{x:.1f}%")
tabla['beta_original'] = tabla['beta_original'].map(lambda x: f"{x:+.3f}")
tabla = tabla.rename(columns={
    'canal': 'Canal',
    'inversion_bruta_M': 'Inversión (5a)',
    'beta_original': 'β',
    'venta_atrib_M': 'Venta atribuida',
    'ROAS': 'ROAS',
    'peso_%': 'Peso',
})
st.dataframe(tabla, use_container_width=True, hide_index=True)

# ─── Tesis resumen ───────────────────────────────────────────────────
st.divider()
st.markdown(
    f"""
    <div class="box-success">
    <b>Tesis para el comité:</b> el marketing aportó <b>{total_mkt:.0f} M€</b> de venta incremental
    sobre un presupuesto acumulado de <b>{total_inv:.0f} M€</b> en 5 años. El ROAS global de
    <b>{roas_global:.2f}x</b> sitúa a K-Moda en el rango saludable del retail textil (benchmark: 3-7x).<br><br>
    Sin embargo, el <b>desequilibrio de ROAS por canal</b> (de 0× a 18×) indica una oportunidad clara
    de reasignación. En la página <b>Simulador</b> se cuantifica el uplift esperado bajo dos escenarios:
    <span style="color:#4ade80;"><b>Óptimo Realista</b></span> (la recomendación, +12.8 M€/año con movimientos progresivos)
    y <span style="color:#60a5fa;"><b>Óptimo Matemático</b></span> (el techo teórico, +20.1 M€/año pero operacionalmente inviable).
    </div>
    """,
    unsafe_allow_html=True,
)