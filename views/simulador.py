"""
K-Moda MMM · Página Simulador
Reparto óptimo del presupuesto en 3 escenarios: Actual, Realista (λ=0.20) y Matemático.
"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from utils import (
    cargar_simulador, cargar_reparto, cargar_roas_comp,
    cargar_reparto_3esc, cargar_roas_3esc,
    COLORES_CANAL
)

st.title("Simulador de reasignación")
st.markdown(
    """
    <div style="color: #b8c1d9; font-size: 1rem; margin-top: -0.5rem;">
        Optimización del presupuesto de 12 M€/año · 3 escenarios comparados
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()

# ─── Cargar datos ────────────────────────────────────────────────────
sim = cargar_simulador()
reparto_3 = cargar_reparto_3esc()
roas_3    = cargar_roas_3esc()

ventas_actual      = sim['ventas_actual']
ventas_real        = sim['ventas_optimo_realista']
ventas_mat         = sim['ventas_optimo']
uplift_real        = ventas_real - ventas_actual
uplift_mat         = ventas_mat  - ventas_actual
uplift_real_pct    = 100 * uplift_real / ventas_actual
uplift_mat_pct     = 100 * uplift_mat  / ventas_actual
lambda_usado       = sim['lambda_realista']

# ─── Intro: los 3 escenarios ─────────────────────────────────────────
st.markdown('<div class="section-header">Tres escenarios sobre la mesa</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="box-explain">
    El optimizador matemático, sin restricciones, recomienda movimientos muy agresivos
    (triplicar prensa, casi eliminar paid_search). Es <b>matemáticamente óptimo</b> pero
    operacionalmente inviable: los equipos, contratos y capacidad de inventario no
    soportan cambios tan bruscos.<br><br>
    Por eso presentamos también un <b>óptimo realista</b> que penaliza los movimientos
    grandes mediante un término <b>λ·‖Δ‖²</b> en la función objetivo (técnica estándar
    en optimización de portfolios con costes de transacción). El resultado es un reparto
    defendible ante el comité ejecutivo.
    </div>
    """,
    unsafe_allow_html=True,
)

col_act, col_real, col_mat = st.columns(3)

with col_act:
    st.markdown(
        f"""
        <div style="background: rgba(251, 191, 36, 0.08); border: 1px solid rgba(251, 191, 36, 0.4);
                    border-radius: 12px; padding: 18px; text-align: center;">
            <div style="color: #fbbf24; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600;">
                ACTUAL
            </div>
            <div style="color: #e8ecf4; font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 700; margin: 8px 0;">
                {ventas_actual:.1f} M€
            </div>
            <div style="color: #b8c1d9; font-size: 0.9rem;">
                ROAS {ventas_actual/12:.2f}x
            </div>
            <div style="color: #8a94b0; font-size: 0.78rem; margin-top: 8px;">
                Reparto histórico · Punto de partida
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_real:
    st.markdown(
        f"""
        <div style="background: rgba(74, 222, 128, 0.12); border: 2px solid #4ade80;
                    border-radius: 12px; padding: 18px; text-align: center; position: relative;">
            <div style="position: absolute; top: -10px; right: 12px; background: #4ade80;
                        color: #0a0e1a; padding: 2px 10px; border-radius: 12px;
                        font-size: 0.7rem; font-weight: 700;">RECOMENDADO</div>
            <div style="color: #4ade80; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600;">
                ÓPTIMO REALISTA
            </div>
            <div style="color: #e8ecf4; font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 700; margin: 8px 0;">
                {ventas_real:.1f} M€
            </div>
            <div style="color: #b8c1d9; font-size: 0.9rem;">
                ROAS {ventas_real/12:.2f}x · <b style="color:#4ade80">+{uplift_real:.1f} M€ ({uplift_real_pct:+.1f}%)</b>
            </div>
            <div style="color: #8a94b0; font-size: 0.78rem; margin-top: 8px;">
                λ = {lambda_usado:.2f} · Defendible ante comité
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_mat:
    st.markdown(
        f"""
        <div style="background: rgba(96, 165, 250, 0.08); border: 1px solid rgba(96, 165, 250, 0.4);
                    border-radius: 12px; padding: 18px; text-align: center;">
            <div style="color: #60a5fa; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600;">
                ÓPTIMO MATEMÁTICO
            </div>
            <div style="color: #e8ecf4; font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 700; margin: 8px 0;">
                {ventas_mat:.1f} M€
            </div>
            <div style="color: #b8c1d9; font-size: 0.9rem;">
                ROAS {ventas_mat/12:.2f}x · <b style="color:#60a5fa">+{uplift_mat:.1f} M€ ({uplift_mat_pct:+.1f}%)</b>
            </div>
            <div style="color: #8a94b0; font-size: 0.78rem; margin-top: 8px;">
                λ = 0 · Techo teórico (no viable)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="box-success">
    <b>La propuesta al comité:</b> aplicar el <b>Óptimo Realista</b>.
    Genera <b>+{uplift_real:.1f} M€/año</b> ({uplift_real_pct:+.1f}%) sin movimientos bruscos,
    capturando el <b>{100*uplift_real/uplift_mat:.0f}%</b> del uplift teórico máximo
    con cambios más aceptables operacionalmente. El óptimo matemático se presenta
    como referencia del <i>techo teórico</i>, no como recomendación.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Metodología: por qué penalizar ──────────────────────────────────
with st.expander("¿Cómo se calcula el óptimo realista? Técnica de penalización λ·‖Δ‖²"):
    col_met1, col_met2 = st.columns([2, 3])
    with col_met1:
        st.markdown(
            """
            <div class="box-info">
            El optimizador ya no maximiza solo las ventas, sino que incluye un
            <b>término de penalización</b> proporcional a lo lejos que el reparto
            propuesto esté del actual:
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.latex(r"""
        \max_{\vec{x}} \; V(\vec{x}) \cdot \left(1 - \lambda \cdot
        \frac{1}{N}\sum_{i=1}^{N}\left(\frac{x_i - x_{i,\text{actual}}}{x_{i,\text{actual}}}\right)^2\right)
        """)
    with col_met2:
        st.markdown(
            f"""
            <div class="box-explain">
            <b>Interpretación económica de λ:</b><br>
            λ modela el <b>coste implícito del cambio</b> — riesgo operacional,
            rescisión de contratos, curva de aprendizaje de los equipos,
            saturación de canales de inventario limitado.<br><br>
            • λ = 0 → óptimo matemático puro (ignora coste de cambio).<br>
            • λ = 0.20 (<b>nuestra elección</b>) → equilibra uplift y viabilidad.<br>
            • λ → ∞ → reparto idéntico al actual (coste de cambio prohibitivo).<br><br>
            Esta técnica es <b>estándar en optimización de portfolios</b> con costes
            de transacción (Markowitz extended framework).
            </div>
            """,
            unsafe_allow_html=True,
        )

# ─── Comparación de los 3 repartos ───────────────────────────────────
st.markdown('<div class="section-header">Reparto de los 12 M€ · comparativa triple</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtle-label">% del presupuesto que recibe cada canal en cada escenario</div>',
    unsafe_allow_html=True,
)

col_graf, col_exp = st.columns([3, 2])

with col_graf:
    canales = reparto_3['canal'].tolist()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    y_pos = np.arange(len(canales))
    width = 0.27
    ax.barh(y_pos - width, reparto_3['actual_pct'],    width, label='Actual',    color='#fbbf24')
    ax.barh(y_pos,         reparto_3['realista_pct'],  width, label='Realista',  color='#4ade80')
    ax.barh(y_pos + width, reparto_3['matematico_pct'], width, label='Matemático', color='#60a5fa')

    for i, (a, r, m) in enumerate(zip(reparto_3['actual_pct'],
                                       reparto_3['realista_pct'],
                                       reparto_3['matematico_pct'])):
        ax.text(a+0.3,  i - width, f'{a:.1f}%', va='center', fontsize=8)
        ax.text(r+0.3,  i,         f'{r:.1f}%', va='center', fontsize=8)
        ax.text(m+0.3,  i + width, f'{m:.1f}%', va='center', fontsize=8)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(canales)
    ax.set_xlabel('% del presupuesto')
    ax.set_xlim(0, max(reparto_3['matematico_pct'].max(), reparto_3['actual_pct'].max()) * 1.18)
    ax.legend(loc='lower right')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

with col_exp:
    st.markdown(
        """
        <div class="box-info">
        <b>Cómo leer las tres barras:</b><br><br>
        🟡 <b>Amarillo = Actual</b><br>
        Lo que K-Moda hace hoy.<br><br>
        🟢 <b>Verde = Realista</b><br>
        La recomendación. Movimientos progresivos respecto al amarillo.<br><br>
        🔵 <b>Azul = Matemático</b><br>
        El techo teórico. Movimientos drásticos respecto al amarillo.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="box-warn">
        <b>Nota importante:</b> el <b>Realista</b> siempre está <i>entre</i> el Actual y
        el Matemático, nunca los sobrepasa. Es una versión suavizada del óptimo puro.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Cambio recomendado por canal ────────────────────────────────────
st.markdown('<div class="section-header">Cambio porcentual sobre el reparto actual</div>', unsafe_allow_html=True)

col_graf2, col_exp2 = st.columns([3, 2])

with col_graf2:
    delta_ord = reparto_3.sort_values('delta_realista_eur', ascending=True).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    y_pos = np.arange(len(delta_ord))
    width = 0.38

    ax.barh(y_pos - width/2, delta_ord['cambio_realista_pct'],
            width, label='Realista',   color='#4ade80')
    ax.barh(y_pos + width/2, delta_ord['cambio_matematico_pct'],
            width, label='Matemático', color='#60a5fa', alpha=0.6)

    for i, (r, m) in enumerate(zip(delta_ord['cambio_realista_pct'],
                                    delta_ord['cambio_matematico_pct'])):
        off_r = 6 if r >= 0 else -6
        off_m = 6 if m >= 0 else -6
        ax.text(r + off_r, i - width/2, f'{r:+.0f}%',
                va='center', ha='left' if r>=0 else 'right', fontsize=8)
        ax.text(m + off_m, i + width/2, f'{m:+.0f}%',
                va='center', ha='left' if m>=0 else 'right', fontsize=8)

    ax.axvline(0, color='black', lw=0.6)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(delta_ord['canal'])
    ax.set_xlabel('Cambio % sobre el reparto actual')
    max_abs = max(abs(delta_ord['cambio_matematico_pct'].max()),
                  abs(delta_ord['cambio_matematico_pct'].min()))
    ax.set_xlim(-max_abs*1.35, max_abs*1.35)
    ax.legend(loc='lower right')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

with col_exp2:
    canal_top_real = delta_ord.iloc[-1]
    canal_bot_real = delta_ord.iloc[0]
    st.markdown(
        f"""
        <div class="box-success">
        <b>Realista · movimientos defendibles:</b><br><br>
        📈 <b>{canal_top_real['canal']}</b>: {canal_top_real['cambio_realista_pct']:+.0f}%<br>
        📉 <b>{canal_bot_real['canal']}</b>: {canal_bot_real['cambio_realista_pct']:+.0f}%<br><br>
        Los cambios oscilan entre <b>{delta_ord['cambio_realista_pct'].min():+.0f}%</b> y
        <b>{delta_ord['cambio_realista_pct'].max():+.0f}%</b> — movimientos progresivos
        que un comité puede aprobar sin resistencias operacionales significativas.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="box-warn">
        <b>Matemático · movimientos agresivos:</b><br><br>
        Los cambios llegan hasta <b>{delta_ord['cambio_matematico_pct'].max():+.0f}%</b>
        y <b>{delta_ord['cambio_matematico_pct'].min():+.0f}%</b>. Triplicar prensa o
        eliminar paid_search son decisiones demasiado drásticas para ejecutar en un solo año.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Curvas de saturación con los 3 puntos ───────────────────────────
st.markdown('<div class="section-header">Curvas de saturación · posición de los 3 escenarios</div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="box-explain">
    Cada curva muestra cuánta venta atribuida genera un canal en función de su inversión anual.
    Los puntos marcan las 3 posiciones: <b>○ Actual</b>, <b>■ Realista</b>, <b>▲ Matemático</b>.
    Observa que el Realista está siempre <i>entre</i> Actual y Matemático sobre la curva.
    </div>
    """,
    unsafe_allow_html=True,
)

betas_log = sim['betas_log']
ks = sim['ks']
priors_adstock = sim['priors_adstock']
reparto_actual_dict  = sim['reparto_actual']
reparto_real_dict    = sim['reparto_optimo_realista']
reparto_mat_dict     = sim['reparto_optimo']

canales_inv = list(betas_log.keys())
inv_grid = np.linspace(0, 6e6, 300)

fig, ax = plt.subplots(figsize=(13, 6.5))

for c_inv in canales_inv:
    nombre = c_inv.replace('inv_', '')
    alpha_ads, _ = priors_adstock[c_inv]
    factor = 1 / (1 - alpha_ads)

    inv_ads_grid = inv_grid * factor
    if ks[c_inv] > 0:
        ventas_curva = betas_log[c_inv] * np.log(1 + inv_ads_grid / ks[c_inv])
    else:
        ventas_curva = np.zeros_like(inv_ads_grid)

    color = COLORES_CANAL.get(nombre, '#7f8c8d')
    ax.plot(inv_grid / 1e6, ventas_curva / 1e6,
            label=nombre, lw=1.6, color=color)

    for inv_pt, marker, color_m in [
        (reparto_actual_dict[c_inv], 'o', '#fbbf24'),
        (reparto_real_dict[c_inv],   's', '#4ade80'),
        (reparto_mat_dict[c_inv],    '^', '#60a5fa'),
    ]:
        inv_ads_pt = inv_pt * factor
        if ks[c_inv] > 0:
            v_pt = betas_log[c_inv] * np.log(1 + inv_ads_pt / ks[c_inv])
        else:
            v_pt = 0
        ax.scatter(inv_pt / 1e6, v_pt / 1e6,
                   color=color_m, s=60, zorder=5,
                   edgecolors=color, linewidths=1.3, marker=marker)

ax.set_xlabel('Inversión anual (M€)')
ax.set_ylabel('Venta atribuida anual (M€)')
ax.grid(alpha=0.3)
ax.spines[['top', 'right']].set_visible(False)

leg_canales = ax.legend(loc='lower right', fontsize=9, ncol=2)
ax.add_artist(leg_canales)

leg_extra = [
    Line2D([0], [0], marker='o', color='w', markerfacecolor='#fbbf24', markersize=10, label='Actual'),
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#4ade80', markersize=10, label='Realista'),
    Line2D([0], [0], marker='^', color='w', markerfacecolor='#60a5fa', markersize=10, label='Matemático'),
]
ax.legend(handles=leg_extra, loc='upper left', fontsize=9, title='Escenarios')

plt.tight_layout()
st.pyplot(fig)

st.divider()

# ─── Convergencia de ROAS marginales ─────────────────────────────────
st.markdown('<div class="section-header">ROAS marginal por canal · 3 escenarios</div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="box-info">
    En el óptimo, los ROAS marginales <b>convergen</b>. Observa cómo la dispersión
    disminuye progresivamente: el Actual tiene un rango enorme, el Realista lo reduce,
    y el Matemático lo comprime al máximo.
    </div>
    """,
    unsafe_allow_html=True,
)

roas_ord = roas_3.sort_values('roas_actual', ascending=True).reset_index(drop=True)

fig, ax = plt.subplots(figsize=(13, 5.5))
y_pos = np.arange(len(roas_ord))
width = 0.27
ax.barh(y_pos - width, roas_ord['roas_actual'],    width, label='Actual',    color='#fbbf24')
ax.barh(y_pos,         roas_ord['roas_realista'],  width, label='Realista',  color='#4ade80')
ax.barh(y_pos + width, roas_ord['roas_matematico'], width, label='Matemático', color='#60a5fa')

for i, (a, r, m) in enumerate(zip(roas_ord['roas_actual'],
                                    roas_ord['roas_realista'],
                                    roas_ord['roas_matematico'])):
    ax.text(a + 0.2, i - width, f'{a:.2f}x', va='center', fontsize=8)
    ax.text(r + 0.2, i,         f'{r:.2f}x', va='center', fontsize=8)
    ax.text(m + 0.2, i + width, f'{m:.2f}x', va='center', fontsize=8)

ax.set_yticks(y_pos)
ax.set_yticklabels(roas_ord['canal'])
ax.set_xlabel('ROAS (x)')
ax.legend(loc='lower right')
ax.grid(alpha=0.3, axis='x')
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
st.pyplot(fig)

rango_act  = roas_3['roas_actual'].max()    - roas_3['roas_actual'].min()
rango_real = roas_3['roas_realista'].max()  - roas_3['roas_realista'].min()
rango_mat  = roas_3['roas_matematico'].max() - roas_3['roas_matematico'].min()

col_r1, col_r2, col_r3 = st.columns(3)
with col_r1:
    st.markdown(
        f"""
        <div class="box-warn">
        <b>Actual:</b> rango {rango_act:.1f}x<br>
        {roas_3['roas_actual'].min():.2f}x → {roas_3['roas_actual'].max():.2f}x<br>
        <i>Desigualdad máxima</i>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_r2:
    st.markdown(
        f"""
        <div class="box-success">
        <b>Realista:</b> rango {rango_real:.1f}x<br>
        {roas_3['roas_realista'].min():.2f}x → {roas_3['roas_realista'].max():.2f}x<br>
        <i>Convergencia parcial</i>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_r3:
    st.markdown(
        f"""
        <div class="box-info">
        <b>Matemático:</b> rango {rango_mat:.1f}x<br>
        {roas_3['roas_matematico'].min():.2f}x → {roas_3['roas_matematico'].max():.2f}x<br>
        <i>Convergencia total</i>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Tabla detallada ─────────────────────────────────────────────────
st.markdown('<div class="section-header">Tabla detallada · 3 escenarios</div>', unsafe_allow_html=True)

tabla = reparto_3.copy()
tabla['actual_eur']          = tabla['actual_eur'].map(lambda x: f"{x/1e6:.2f} M€")
tabla['realista_eur']        = tabla['realista_eur'].map(lambda x: f"{x/1e6:.2f} M€")
tabla['matematico_eur']      = tabla['matematico_eur'].map(lambda x: f"{x/1e6:.2f} M€")
tabla['cambio_realista_pct'] = tabla['cambio_realista_pct'].map(lambda x: f"{x:+.0f}%")
tabla['cambio_matematico_pct'] = tabla['cambio_matematico_pct'].map(lambda x: f"{x:+.0f}%")
tabla = tabla[['canal','actual_eur','realista_eur','cambio_realista_pct',
               'matematico_eur','cambio_matematico_pct']].rename(columns={
    'canal':                 'Canal',
    'actual_eur':            'Actual',
    'realista_eur':          'Realista',
    'cambio_realista_pct':   'Δ Realista',
    'matematico_eur':        'Matemático',
    'cambio_matematico_pct': 'Δ Matemático',
})
st.dataframe(tabla, use_container_width=True, hide_index=True)

# ─── Recomendación final ─────────────────────────────────────────────
st.divider()
st.markdown(
    f"""
    <div class="box-success">
    <b>Recomendación ejecutiva:</b> ejecutar el <b>Óptimo Realista</b> (λ={lambda_usado:.2f})
    con una <b>reasignación progresiva a lo largo de 2-3 trimestres</b>.<br><br>
    Genera <b>+{uplift_real:.1f} M€/año</b> ({uplift_real_pct:+.1f}%) con cambios
    máximos del ±80% por canal — manejable contractual y operacionalmente.
    El <b>Óptimo Matemático</b> se presenta como <i>techo teórico de referencia</i>:
    marca el límite superior de lo que sería posible si no hubiera fricciones,
    pero no es una recomendación ejecutable.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="box-warn">
    <b>Plan de implementación sugerido:</b><br>
    • <b>Q1</b>: aumentar prensa y exterior en ~30% (primera fase defendible).<br>
    • <b>Q2</b>: reducir paid_search gradualmente, reasignar a canales con mayor ROAS marginal.<br>
    • <b>Q3</b>: revisar resultados con datos reales y recalibrar el modelo MMM.<br>
    • <b>Monitorizar</b>: visitas, pedidos, CAC por canal semanalmente.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ══════════════════════════════════════════════════════════════════════
# SIMULADOR INTERACTIVO · SLIDERS MANUALES
# ══════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">🎛️ Simulador interactivo · diseña tu propio reparto</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="box-explain">
    ¿Quieres explorar un reparto propio? Mueve los sliders para ajustar el porcentaje
    de presupuesto de cada canal. La app calculará <b>en tiempo real</b> las ventas
    esperadas, el ROAS resultante y el uplift vs el reparto actual.<br><br>
    <b>Casos de uso:</b><br>
    • "¿Y si el CFO me pide no tocar paid_search?" → déjalo en su nivel actual y ajusta el resto.<br>
    • "¿Cuánto pierdo si no subo prensa?" → mantén prensa baja y observa el uplift.<br>
    • Comprobar que la solución Realista es robusta frente a pequeñas desviaciones.
    </div>
    """,
    unsafe_allow_html=True,
)

# Función para calcular ventas de un reparto arbitrario
def calcular_ventas_reparto(reparto_dict):
    total = 0
    for c_inv, inv in reparto_dict.items():
        alpha_ads, _ = priors_adstock[c_inv]
        factor = 1 / (1 - alpha_ads)
        inv_ads = inv * factor
        if ks[c_inv] > 0:
            total += betas_log[c_inv] * np.log(1 + inv_ads / ks[c_inv])
    return total

# ─── Botones de preset ───────────────────────────────────────────────
st.markdown(
    '<div class="subtle-label" style="margin-top: 1rem;">Presets: carga un escenario conocido como punto de partida</div>',
    unsafe_allow_html=True,
)

PRESUPUESTO = 12_000_000
canales_inv = list(betas_log.keys())

# Inicialización ÚNICA de los valores de los sliders en session_state
# Se hace con las keys específicas de los sliders
for c_inv in canales_inv:
    slider_key = f"slider_{c_inv}"
    if slider_key not in st.session_state:
        st.session_state[slider_key] = float(100 * reparto_actual_dict[c_inv] / PRESUPUESTO)

def aplicar_preset(reparto_dict_origen):
    """Actualiza los valores de los sliders ANTES de que se pinten."""
    for c_inv in canales_inv:
        st.session_state[f"slider_{c_inv}"] = float(100 * reparto_dict_origen[c_inv] / PRESUPUESTO)

col_p1, col_p2, col_p3, col_p4 = st.columns(4)

if col_p1.button("🟡 Cargar Actual", use_container_width=True):
    aplicar_preset(reparto_actual_dict)
    st.rerun()

if col_p2.button("🟢 Cargar Realista", use_container_width=True):
    aplicar_preset(reparto_real_dict)
    st.rerun()

if col_p3.button("🔵 Cargar Matemático", use_container_width=True):
    aplicar_preset(reparto_mat_dict)
    st.rerun()

if col_p4.button("🔄 Reparto uniforme (12.5% c/u)", use_container_width=True):
    for c_inv in canales_inv:
        st.session_state[f"slider_{c_inv}"] = 12.5
    st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ─── Sliders ─────────────────────────────────────────────────────────
col_sliders, col_resultado = st.columns([3, 2])

with col_sliders:
    st.markdown(
        '<div class="subtle-label">Ajusta el % de cada canal (total debe sumar ~100%)</div>',
        unsafe_allow_html=True,
    )

    pesos_slider = {}
    for c_inv in canales_inv:
        nombre = c_inv.replace('inv_', '')
        pct_actual = 100 * reparto_actual_dict[c_inv] / PRESUPUESTO
        pct_realista = 100 * reparto_real_dict[c_inv] / PRESUPUESTO

        # El slider lee DIRECTAMENTE de session_state a través de la key,
        # sin pasarle `value=` (eso sobrescribiría el preset)
        pesos_slider[c_inv] = st.slider(
            f"**{nombre}** · actual: {pct_actual:.1f}% · realista: {pct_realista:.1f}%",
            min_value=0.0,
            max_value=50.0,
            step=0.5,
            key=f"slider_{c_inv}",
            format="%.1f%%",
        )

    # Actualizar session_state
    st.session_state.slider_values = dict(pesos_slider)

with col_resultado:
    suma_pcts = sum(pesos_slider.values())

    # Normalizar a 100% para el cálculo real
    if suma_pcts > 0:
        pesos_norm = {c: v / suma_pcts for c, v in pesos_slider.items()}
    else:
        pesos_norm = {c: 1.0/len(canales_inv) for c in canales_inv}

    reparto_usuario = {c: pesos_norm[c] * PRESUPUESTO for c in canales_inv}
    ventas_usuario = calcular_ventas_reparto(reparto_usuario) / 1e6
    roas_usuario = ventas_usuario / 12
    uplift_usuario = ventas_usuario - ventas_actual
    uplift_usuario_pct = 100 * uplift_usuario / ventas_actual

    # Comparación con benchmarks
    vs_real = ventas_usuario - ventas_real
    vs_mat = ventas_usuario - ventas_mat

    # Indicador de suma
    if abs(suma_pcts - 100) < 0.5:
        suma_color = "#4ade80"
        suma_texto = "✓ Suma = 100%"
    else:
        suma_color = "#fbbf24"
        suma_texto = f"⚠️ Suma = {suma_pcts:.1f}% (se normaliza a 100%)"

    st.markdown(
        f"""
        <div style="background: rgba(212, 175, 55, 0.08); border: 2px solid #d4af37;
                    border-radius: 12px; padding: 20px; text-align: center;">
            <div style="color: #d4af37; font-size: 0.85rem; text-transform: uppercase;
                        letter-spacing: 0.1em; font-weight: 700;">
                TU REPARTO
            </div>
            <div style="color: #e8ecf4; font-family: 'Playfair Display', serif;
                        font-size: 2.8rem; font-weight: 800; margin: 10px 0;">
                {ventas_usuario:.1f} M€
            </div>
            <div style="color: #b8c1d9; font-size: 1rem;">
                ROAS <b style="color: #d4af37;">{roas_usuario:.2f}x</b>
            </div>
            <div style="margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(212, 175, 55, 0.2);">
                <div style="color: {'#4ade80' if uplift_usuario >= 0 else '#f87171'};
                            font-size: 1.1rem; font-weight: 700;">
                    {uplift_usuario:+.2f} M€ ({uplift_usuario_pct:+.1f}%)
                </div>
                <div style="color: #8a94b0; font-size: 0.8rem;">
                    vs reparto actual
                </div>
            </div>
            <div style="margin-top: 10px; color: {suma_color}; font-size: 0.82rem;">
                {suma_texto}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Comparativa con escenarios de referencia
    st.markdown(
        f"""
        <div class="box-info" style="font-size: 0.85rem;">
        <b>Comparativa con escenarios de referencia:</b><br><br>
        🟢 vs Realista ({ventas_real:.1f} M€):
        <b style="color: {'#4ade80' if vs_real >= 0 else '#f87171'};">{vs_real:+.2f} M€</b><br>
        🔵 vs Matemático ({ventas_mat:.1f} M€):
        <b style="color: {'#4ade80' if vs_mat >= 0 else '#f87171'};">{vs_mat:+.2f} M€</b>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─── Gráfico comparativo del reparto del usuario ─────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    '<div class="subtle-label">Tu reparto vs los escenarios de referencia</div>',
    unsafe_allow_html=True,
)

pct_user = [pesos_norm[c] * 100 for c in canales_inv]
pct_act  = [100 * reparto_actual_dict[c] / PRESUPUESTO for c in canales_inv]
pct_real = [100 * reparto_real_dict[c] / PRESUPUESTO for c in canales_inv]
nombres_canales = [c.replace('inv_', '') for c in canales_inv]

fig, ax = plt.subplots(figsize=(13, 4.5))
y_pos = np.arange(len(canales_inv))
width = 0.27
ax.barh(y_pos - width, pct_act,  width, label='Actual',   color='#fbbf24', alpha=0.7)
ax.barh(y_pos,         pct_real, width, label='Realista', color='#4ade80', alpha=0.7)
ax.barh(y_pos + width, pct_user, width, label='Tu reparto', color='#d4af37')

for i, (a, r, u) in enumerate(zip(pct_act, pct_real, pct_user)):
    ax.text(a + 0.3, i - width, f'{a:.1f}%', va='center', fontsize=8)
    ax.text(r + 0.3, i,         f'{r:.1f}%', va='center', fontsize=8)
    ax.text(u + 0.3, i + width, f'{u:.1f}%', va='center', fontsize=8, fontweight='bold')

ax.set_yticks(y_pos)
ax.set_yticklabels(nombres_canales)
ax.set_xlabel('% del presupuesto')
max_val = max(max(pct_act), max(pct_real), max(pct_user))
ax.set_xlim(0, max_val * 1.20)
ax.legend(loc='lower right')
ax.grid(alpha=0.3, axis='x')
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
st.pyplot(fig)

st.markdown(
    """
    <div class="box-warn" style="margin-top: 1rem;">
    <b>Nota técnica:</b> los sliders NO tienen restricción de suma exacta (como sí tenían
    los optimizadores). Si tu reparto no suma 100%, la app lo <b>normaliza automáticamente</b>
    antes de calcular las ventas. Esto permite explorar libremente sin preocuparte del ajuste fino.
    </div>
    """,
    unsafe_allow_html=True,
)