"""
K-Moda MMM · Página Modelo
Detalle técnico del Ridge entrenado: especificación, métricas y coeficientes.
"""
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from utils import cargar_modelo, cargar_coeficientes, cargar_df_modelable, COLORES_CANAL

st.title("Modelo Ridge")
st.markdown(
    """
    <div style="color: #b8c1d9; font-size: 1rem; margin-top: -0.5rem;">
        Especificación técnica, validación y coeficientes del MMM
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()

# ══════════════════════════════════════════════════════════════════════
# METODOLOGÍA · decisiones del modelo
# ══════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">Metodología MMM</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="box-explain">
    Antes de entrar en la especificación técnica del modelo, resumimos las
    <b>decisiones metodológicas clave</b> que hemos tomado. Estas decisiones son tan
    importantes como el propio algoritmo — dos analistas con los mismos datos pueden
    obtener resultados muy distintos según los criterios que apliquen. Documentarlas
    es lo que hace auditable y defendible un modelo MMM.
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Tabla de decisiones ─────────────────────────────────────────────
with st.expander("Decisiones metodológicas del pipeline completo", expanded=False):
    decisiones = pd.DataFrame([
        {"Decisión": "Granularidad", "Elección": "Nacional + Semanal",
         "Justificación": "Suficiente resolución para capturar estacionalidad sin fragmentar la serie."},
        {"Decisión": "Periodo", "Elección": "2020-01-06 a 2024-12-23 (260 semanas)",
         "Justificación": "5 años completos, excluyendo la semana parcial de 2024-12-30."},
        {"Decisión": "Inversión publicitaria", "Elección": "10 ciudades agregadas a nivel nacional",
         "Justificación": "Las ventas solo se registran en 5 ciudades; agregación nacional evita ruido."},
        {"Decisión": "Producto", "Elección": "Ignorado (SKU_GENERIC único)",
         "Justificación": "El dataset no distingue entre líneas de producto."},
        {"Decisión": "Crecimiento estructural", "Elección": "Dummies anuales (2021-2024)",
         "Justificación": "Captura saltos escalonados de ventas sin atribuirlos al marketing."},
        {"Decisión": "Transformación de inversión", "Elección": "Adstock geométrico + Lag",
         "Justificación": "Modela memoria publicitaria y efectos retardados según priors por canal."},
        {"Decisión": "Algoritmo de regresión", "Elección": "Ridge (L2 pura)",
         "Justificación": "Reparte el crédito entre canales colineales en vez de purgar variables."},
        {"Decisión": "Validación", "Elección": "TimeSeriesSplit (5 folds)",
         "Justificación": "Respeta el orden temporal; nunca predice el pasado con el futuro."},
        {"Decisión": "Atribución", "Elección": "Contrafactual (anular canal → medir caída)",
         "Justificación": "Robusto ante colinealidad; mide efecto incremental real."},
        {"Decisión": "Optimización", "Elección": "Muestreo Dirichlet + penalización λ·‖Δ‖²",
         "Justificación": "Propone reparto realista penalizando movimientos agresivos."},
    ])
    st.dataframe(decisiones, use_container_width=True, hide_index=True)

st.divider()

# ─── Priors de adstock ───────────────────────────────────────────────
st.markdown('<div class="section-header">Priors de adstock por canal</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="box-info">
    El <b>adstock geométrico</b> modela la "memoria publicitaria": cuánto persiste el efecto
    de un anuncio en semanas posteriores. Se controla con dos parámetros:<br><br>
    • <b>α (decay)</b> — fracción del efecto que se arrastra a la semana siguiente. Un α alto (0.6)
      significa memoria larga (branding); un α bajo (0.1) significa efecto inmediato (performance).<br>
    • <b>lag</b> — retardo en semanas entre la inversión y su efecto sobre las ventas.<br><br>
    <b>Estimar α por canal</b> mediante optimización bayesiana (como hace Meta Robyn o Google
    Lightweight MMM) sería el estándar de producción, pero añade complejidad. En este caso
    académico fijamos los priors basándonos en <b>convenciones del sector y lógica de negocio</b>
    por tipo de canal.
    </div>
    """,
    unsafe_allow_html=True,
)

# Tabla de priors con justificación
priors_tabla = pd.DataFrame([
    {"Canal": "prensa",       "α": "0.55", "Lag": "1", "Tipo": "🎨 Branding",
     "Justificación": "Memoria larga: revistas y periódicos (impresos y digitales) se revisitan días después de publicados. Lag 1 porque la venta no es inmediata."},
    {"Canal": "exterior",     "α": "0.60", "Lag": "1", "Tipo": "🎨 Branding",
     "Justificación": "Máxima memoria: vallas, mobiliario urbano y transporte público generan recuerdo acumulado durante semanas. Lag 1 por efecto de saliencia diferido."},
    {"Canal": "radio_local",  "α": "0.50", "Lag": "0", "Tipo": "🎨 Branding",
     "Justificación": "Memoria media-alta: cuñas de radio generan recuerdo pero no soporte físico. Sin lag por impacto directo durante la escucha."},
    {"Canal": "video_online", "α": "0.45", "Lag": "0", "Tipo": "🎥 Mixto",
     "Justificación": "Anuncios producidos (YouTube, streaming) con mensaje elaborado pero consumo digital efímero. Memoria media."},
    {"Canal": "display",      "α": "0.30", "Lag": "0", "Tipo": "💻 Digital",
     "Justificación": "Banners en webs: baja retención, el usuario los ignora rápido. Memoria baja-media."},
    {"Canal": "social_paid",  "α": "0.25", "Lag": "0", "Tipo": "💻 Digital",
     "Justificación": "Anuncios en Meta/TikTok/Pinterest: feed rápido, bajo impacto duradero por anuncio individual."},
    {"Canal": "email_crm",    "α": "0.10", "Lag": "0", "Tipo": "⚡ Performance",
     "Justificación": "Email a base de datos: efecto casi instantáneo, sin memoria. Se abre y se actúa (o no) en el momento."},
    {"Canal": "paid_search",  "α": "0.10", "Lag": "0", "Tipo": "⚡ Performance",
     "Justificación": "Anuncios en buscadores: responden a intención de compra ya existente, efecto inmediato, sin memoria."},
])

st.dataframe(priors_tabla, use_container_width=True, hide_index=True)

st.markdown(
    """
    <div class="box-explain">
    <b>Lógica general aplicada:</b><br>
    • <b>Branding (α alto, 0.45-0.60)</b> — canales tradicionales con soporte persistente o mensaje elaborado que cala.<br>
    • <b>Digital media (α medio, 0.25-0.30)</b> — canales con consumo rápido pero cierta recurrencia de exposición.<br>
    • <b>Performance (α bajo, 0.10)</b> — canales de respuesta directa, sin memoria significativa.<br><br>
    Esta diferenciación por tipo de canal es la práctica estándar en la literatura de marketing
    analytics. Aplicar un α uniforme a todos los canales (p.ej. α=0.5 para todos) es un atajo
    habitual que <b>sobreestima</b> los canales de performance e <b>infraestima</b> los de branding.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Definición de canales ───────────────────────────────────────────
st.markdown('<div class="section-header">Definición de los canales</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="box-warn">
    El dataset proporciona únicamente los nombres de los canales sin documentación adicional.
    A continuación detallamos <b>qué asumimos que incluye cada uno</b> — estas interpretaciones
    son coherentes con la separación de categorías del CSV (p.ej. "display" y "video_online"
    están separados, por lo que suponemos que ninguno de los dos incluye al otro).
    </div>
    """,
    unsafe_allow_html=True,
)

definiciones = pd.DataFrame([
    {"Canal": "prensa",
     "Incluye": "Periódicos y revistas, tanto impresos como digitales. Suplementos de fin de semana, revistas de moda (Vogue, Elle, Harper's Bazaar), ediciones online de medios de calidad."},
    {"Canal": "exterior",
     "Incluye": "Publicidad Out-Of-Home: vallas publicitarias, mobiliario urbano (mupis), publicidad en metro, autobús, marquesinas, transporte, pantallas digitales en puntos físicos."},
    {"Canal": "radio_local",
     "Incluye": "Cuñas publicitarias y patrocinios en emisoras de radio nacional y autonómica (Cadena SER, COPE, Onda Cero, Los 40, etc.), incluyendo su consumo vía streaming."},
    {"Canal": "display",
     "Incluye": "Banners gráficos y anuncios display en webs, apps y portales (Google Display Network, banners directos en medios). NO incluye redes sociales ni video."},
    {"Canal": "video_online",
     "Incluye": "Anuncios en vídeo en YouTube, pre-rolls, mid-rolls, anuncios en plataformas de streaming con publicidad (Prime Video ads, Peacock, etc.)."},
    {"Canal": "social_paid",
     "Incluye": "Anuncios de pago en redes sociales: Meta Ads (Facebook e Instagram), TikTok Ads, Pinterest Ads, LinkedIn Ads. NO incluye orgánico ni influencer marketing."},
    {"Canal": "paid_search",
     "Incluye": "Anuncios en buscadores: Google Ads, Bing Ads. Keywords relacionadas con moda, marca, producto y términos de compra."},
    {"Canal": "email_crm",
     "Incluye": "Emails comerciales dirigidos a base de datos propia: newsletters, promociones a suscriptores, emails post-compra, remarketing vía email."},
])

st.dataframe(definiciones, use_container_width=True, hide_index=True)

st.divider()

# ─── Limitaciones ────────────────────────────────────────────────────
st.markdown('<div class="section-header">Limitaciones del modelo</div>', unsafe_allow_html=True)

col_lim1, col_lim2 = st.columns(2)

with col_lim1:
    st.markdown(
        """
        <div class="box-warn">
        <b>Limitaciones técnicas:</b><br><br>
        • <b>Dataset sintético</b>: los datos están generados con estructura escalonada artificial
          (saltos anuales cada 1 de enero), lo que puede inflar el R² y dificultar la estimación
          fina de efectos semanales.<br><br>
        • <b>Priors fijos</b>: los α de adstock no se optimizan; cambiarlos cambia los resultados.<br><br>
        • <b>Colinealidad alta</b>: los 8 canales se activan de forma sincronizada, lo que reduce
          la capacidad del modelo para distinguir el aporte individual de cada canal.<br><br>
        • <b>Linealidad</b>: Ridge asume respuesta lineal de ventas a inversión, pero la realidad
          tiene rendimientos decrecientes (por eso el simulador usa curvas log para saturación).
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_lim2:
    st.markdown(
        """
        <div class="box-warn">
        <b>Limitaciones de negocio:</b><br><br>
        • <b>Sin segmentación por producto</b>: el dataset usa SKU_GENERIC único, impidiendo analizar
          qué canal funciona mejor para qué categoría (básicos vs premium, p.ej.).<br><br>
        • <b>Sin segmentación geográfica</b>: las ventas solo cubren 5 ciudades, pero la inversión
          se distribuye en 10; hemos agregado a nivel nacional.<br><br>
        • <b>Sin medición de brand health</b>: el modelo solo ve ventas a corto plazo, no efectos
          sobre awareness, consideración o LTV.<br><br>
        • <b>Sin competencia</b>: no hay datos de inversión publicitaria de competidores, un factor
          crítico en el retail de moda.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="box-info">
    <b>Implicación ejecutiva:</b> estas limitaciones no invalidan el modelo, pero refuerzan
    la recomendación del <b>Óptimo Realista</b> sobre el matemático. Ante incertidumbre en los
    parámetros, conviene moverse de forma progresiva y medir antes de dar saltos grandes.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Cargar datos ────────────────────────────────────────────────────
mdl = cargar_modelo()
coefs = cargar_coeficientes()
metricas = mdl['metricas']
alpha = mdl['alpha']

# ─── Especificación ─────────────────────────────────────────────────
st.markdown('<div class="section-header">Especificación matemática</div>', unsafe_allow_html=True)

col_izq, col_der = st.columns([3, 2])
with col_izq:
    st.latex(r"""
    Y_t = \beta_0 + \sum_{m=1}^{8} \beta_m \cdot A_{t,m}
         + \sum_{j} \delta_j \cdot C_{t,j}
         + \sum_{k} \gamma_k \cdot D_{t,k} + \varepsilon_t
    """)
    st.markdown(
        r"""
        <div class="box-explain">
        <b>Componentes del modelo:</b><br>
        • $Y_t$ — <b>ventas netas semanales</b> (variable dependiente).<br>
        • $A_{t,m}$ — inversión del canal $m$ tras aplicar <b>lag</b> + <b>adstock geométrico</b>.<br>
        • $C_{t,j}$ — controles exógenos: festivos, rebajas, clima, tráfico turístico.<br>
        • $D_{t,k}$ — dummies anuales (2021-2024) para capturar el crecimiento estructural.<br>
        • $\beta_0$ — <i>Core Base</i>: ventas orgánicas de referencia (año 2020).
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_der:
    st.markdown(
        '<div class="subtle-label">Función de pérdida (Ridge, L2 pura)</div>',
        unsafe_allow_html=True,
    )
    st.latex(r"""
    \mathcal{L}(\beta) = \sum_{t=1}^{T} (Y_t - \hat{Y}_t)^2
                        + \lambda_2 \sum_m \beta_m^2
    """)
    st.markdown(
        """
        <div class="box-info">
        <b>¿Por qué Ridge y no Lasso?</b> Ridge es un caso particular de
        <b>Elastic Net con λ₁ = 0</b>. Penaliza coeficientes grandes pero
        nunca los lleva exactamente a cero, por lo que <b>reparte el crédito
        entre canales colineales</b> en lugar de elegir un único ganador.
        Crítico cuando los canales se mueven en sincronía.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Métricas ────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Métricas de validación</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("R²", f"{metricas['r2']:.4f}",
          help="Varianza explicada por el modelo.")
c2.metric("MAPE in-sample", f"{metricas['mape']:.2f}%",
          help="Error porcentual medio sobre todos los datos.")
c3.metric("MAPE cross-validation", f"{metricas['mape_cv']:.2f}%",
          help="MAPE medio en TimeSeriesSplit de 5 folds. Objetivo PDF ~12%.")
c4.metric("MAE", f"{metricas['mae']/1e3:.1f} k€",
          help="Error medio absoluto por semana.")

st.markdown(
    f"""
    <div class="box-success">
    <b>Hiperparámetro elegido por cross-validation:</b> α = <code>{alpha:.2f}</code><br><br>
    Seleccionado mediante <code>RidgeCV</code> probando 100 alphas en escala logarítmica
    con <code>TimeSeriesSplit(n_splits=5)</code> — nunca mezclar pasado y futuro en la validación
    de series temporales.<br><br>
    <b>Lectura:</b> el modelo explica el <b>{metricas['r2']*100:.1f}%</b> de la varianza
    semanal de ventas. El error en validación cruzada (<b>{metricas['mape_cv']:.1f}%</b>)
    está dentro del rango aceptable para MMM y por debajo de muchos modelos comerciales del sector.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Diagnóstico de colinealidad ─────────────────────────────────────
st.markdown('<div class="section-header">¿Por qué Ridge y no Elastic Net puro?</div>', unsafe_allow_html=True)
st.caption("Diagnóstico de colinealidad entre canales publicitarios")

df_mod_col = cargar_df_modelable()
canales_ads = mdl['canales_ads']

# Matriz de correlación
corr = df_mod_col[canales_ads].corr()
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
correlaciones_pares = corr.values[mask]
corr_media = correlaciones_pares.mean()
pares_altos = (correlaciones_pares > 0.9).sum()

# VIF
Xm = df_mod_col[canales_ads].values
vifs = []
for i, canal in enumerate(canales_ads):
    X_otros = np.delete(Xm, i, axis=1)
    r2 = LinearRegression().fit(X_otros, Xm[:, i]).score(X_otros, Xm[:, i])
    vif = 1 / (1 - r2) if r2 < 0.999999 else np.inf
    vifs.append({'canal': canal.replace('inv_', '').replace('_ads', ''), 'VIF': vif})
vifs_df = pd.DataFrame(vifs)

# KPIs
c1, c2, c3 = st.columns(3)
c1.metric("Correlación media entre canales", f"{corr_media:.3f}",
          help="Promedio de todas las correlaciones por pares entre canales adstock.")
c2.metric("Pares con correlación > 0.90", f"{pares_altos} de 28",
          help="Número de parejas de canales con correlación casi perfecta.")
c3.metric("Canales con VIF > 10",
          f"{(vifs_df['VIF'] > 10).sum()} de 8",
          help="VIF alto indica que un canal es casi combinación lineal de los demás.")

# Layout: heatmap + tabla VIF
col_hm, col_vif = st.columns([3, 2])

with col_hm:
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(corr.values, cmap='RdYlGn_r', vmin=0, vmax=1)
    ax.set_xticks(range(len(canales_ads)))
    ax.set_yticks(range(len(canales_ads)))
    nombres = [c.replace('inv_', '').replace('_ads', '') for c in canales_ads]
    ax.set_xticklabels(nombres, rotation=45, ha='right', fontsize=9)
    ax.set_yticklabels(nombres, fontsize=9)
    for i in range(len(canales_ads)):
        for j in range(len(canales_ads)):
            val = corr.iloc[i, j]
            ax.text(j, i, f'{val:.2f}', ha='center', va='center',
                    fontsize=8, color='white' if val > 0.7 else 'black')
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title('Matriz de correlación entre canales', fontweight='bold')
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        """
        <div class="box-info">
        <b>Cómo leer el heatmap:</b> cuanto más rojo el cuadro, mayor correlación entre los dos canales.
        En este dataset prácticamente toda la matriz está en tonos cálidos — los 8 canales
        se mueven sincronizadamente, lo que técnicamente se llama <b>colinealidad multivariante</b>.
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_vif:
    st.markdown('<div class="subtle-label">VIF por canal</div>', unsafe_allow_html=True)
    st.caption("Regla: VIF > 10 = colinealidad severa")
    vifs_show = vifs_df.sort_values('VIF', ascending=False).copy()
    vifs_show['estado'] = vifs_show['VIF'].apply(
        lambda v: '🔴' if v > 10 else '🟡' if v > 5 else '🟢'
    )
    vifs_show['VIF'] = vifs_show['VIF'].map(lambda x: f'{x:.2f}')
    vifs_show = vifs_show[['estado', 'canal', 'VIF']]
    st.dataframe(vifs_show, use_container_width=True, hide_index=True)

    st.markdown(
        """
        <div class="box-warn">
        <b>VIF (Variance Inflation Factor)</b><br>
        Mide cuánto se "infla" la varianza de un coeficiente debido a su correlación con los demás.
        Un VIF de 10 significa que la varianza de ese coeficiente es 10× mayor de lo que sería si
        el canal fuera independiente del resto.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    f"""
    <div class="box-explain">
    <b>Conclusión técnica:</b> la correlación media entre canales es de <b>{corr_media:.2f}</b> y
    <b>{(vifs_df['VIF'] > 10).sum()} de 8 canales</b> presentan VIF > 10 (colinealidad severa).
    En este escenario, un <b>Lasso puro</b> colapsaría asignando todo el crédito a un único
    canal "ganador" y purgando los demás — matemáticamente correcto, pero
    <b>inutilizable para la toma de decisiones</b> (¿cómo justificar que solo 1 canal de los 8 funciona?).<br><br>
    <b>Ridge (L2 pura)</b> resuelve el problema: no purga, solo encoge coeficientes,
    <b>repartiendo el crédito proporcionalmente</b> entre canales colineales.
    En la práctica, Ridge es un <b>caso particular de Elastic Net con λ₁ = 0</b>.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Coeficientes por tipo ───────────────────────────────────────────
st.markdown('<div class="section-header">Coeficientes estimados</div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="box-info">
    Los coeficientes están separados en tres grupos según su rol en el modelo.
    Cambia de pestaña para ver cada uno.
    </div>
    """,
    unsafe_allow_html=True,
)

tab_mkt, tab_anio, tab_ctl = st.tabs(["Marketing", "Dummies anuales", "Controles"])

with tab_mkt:
    mkt = coefs[coefs['tipo']=='MARKETING'].sort_values('coef_original', ascending=False).copy()
    mkt['canal'] = mkt['feature'].str.replace('inv_','').str.replace('_ads','')

    fig, ax = plt.subplots(figsize=(10, 4.5))
    colores = [COLORES_CANAL.get(c, '#7f8c8d') for c in mkt['canal']]
    ax.barh(mkt['canal'], mkt['coef_original'], color=colores)
    ax.axvline(0, color='black', lw=0.6)

    max_abs = max(abs(mkt['coef_original'].max()), abs(mkt['coef_original'].min()))
    ax.set_xlim(-max_abs * 1.25, max_abs * 1.25)

    for i, c in enumerate(mkt['coef_original']):
        if c >= 0:
            ax.text(c + max_abs*0.02, i, f'{c:+.3f}', va='center', ha='left', fontsize=9)
        else:
            ax.text(c - max_abs*0.02, i, f'{c:+.3f}', va='center', ha='right', fontsize=9)

    ax.invert_yaxis()
    ax.set_xlabel('Coeficiente β (€ venta por € adstock)')
    ax.set_title('Canales de marketing', fontweight='bold')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        """
        <div class="box-explain">
        <b>Cómo interpretar los coeficientes de marketing:</b><br>
        Cada β representa el <b>€ de venta adicional generado por cada € invertido</b> en ese canal,
        después de aplicar la transformación adstock (memoria publicitaria).<br><br>
        <b>Prensa</b> y <b>exterior</b> tienen los β más altos — son los más eficientes por euro invertido.
        El β ligeramente negativo de <b>email_crm</b> indica que, dados los demás canales,
        el modelo no encuentra impacto incremental medible (probablemente porque captura
        efectos ya recogidos por otros canales).
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_anio:
    anio = coefs[coefs['tipo']=='AÑO'].copy()
    anio['anio'] = anio['feature'].str.replace('anio_','')

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.bar(anio['anio'], anio['coef_original']/1e6, color='#60a5fa')
    for i, c in enumerate(anio['coef_original']):
        ax.text(i, c/1e6 + 0.03, f'+{c/1e6:.2f} M€', ha='center', fontsize=9, fontweight='bold')
    ax.set_ylabel('M€/semana adicionales vs 2020')
    ax.set_title('Crecimiento estructural anual', fontweight='bold')
    ax.grid(alpha=0.3, axis='y')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        f"""
        <div class="box-info">
        <b>¿Qué representan estas dummies?</b><br>
        Son el "viento de cola" del negocio: el crecimiento estructural que ocurre
        <b>independientemente del marketing</b>. Captura factores como expansión del
        ecommerce, nuevas aperturas, inflación, fidelización orgánica o crecimiento
        del mercado total.<br><br>
        <b>Base de referencia</b> (año 2020): {mdl['modelo'].intercept_/1e6:.2f} M€/semana.
        Cada año posterior añade su crecimiento sobre esta base.
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_ctl:
    ctl = coefs[coefs['tipo']=='CONTROL'].sort_values('coef_original', ascending=False).copy()

    fig, ax = plt.subplots(figsize=(10, 4.5))
    colores = ['#4ade80' if c >= 0 else '#f87171' for c in ctl['coef_original']]
    ax.barh(ctl['feature'], ctl['coef_original']/1e3, color=colores)
    ax.axvline(0, color='black', lw=0.6)

    max_abs = max(abs(ctl['coef_original'].max()), abs(ctl['coef_original'].min())) / 1e3
    ax.set_xlim(-max_abs * 1.30, max_abs * 1.30)

    for i, c in enumerate(ctl['coef_original']):
        v = c / 1e3
        if v >= 0:
            ax.text(v + max_abs*0.02, i, f'{v:+.1f}k€',
                    va='center', ha='left', fontsize=9)
        else:
            ax.text(v - max_abs*0.02, i, f'{v:+.1f}k€',
                    va='center', ha='right', fontsize=9)

    ax.invert_yaxis()
    ax.set_xlabel('Coeficiente (k€/semana)')
    ax.set_title('Controles exógenos', fontweight='bold')
    ax.grid(alpha=0.3, axis='x')
    ax.spines[['top', 'right']].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown(
        """
        <div class="box-warn">
        <b>Sobre los signos negativos:</b><br>
        Algunos signos pueden parecer contraintuitivos (Navidad, rebajas o Black Friday con coeficiente negativo).
        Esto refleja la <b>estructura plana de las ventas en el dataset sintético</b> — no tienen interpretación
        económica directa. Lo importante es que el modelo <b>los descuenta</b> antes de atribuir el impacto al
        marketing, garantizando que el ROAS de los canales no incluye efectos que vendrían de calendario o clima.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ─── Serie temporal: real vs predicho ─────────────────────────────────
st.markdown('<div class="section-header">Ajuste del modelo: real vs predicho</div>', unsafe_allow_html=True)
st.caption("Comparativa semana a semana de las ventas reales y la predicción Ridge")

df_mod = cargar_df_modelable()
X = df_mod[mdl['features']].values
X_scaled = mdl['scaler'].transform(X)
y_real = df_mod['ventas_netas_eur'].values
y_pred = mdl['modelo'].predict(X_scaled)

fig, ax = plt.subplots(figsize=(13, 4.5))
ax.plot(df_mod['semana_inicio'], y_real/1e6,
        label='Real', color='#60a5fa', lw=1.8)
ax.plot(df_mod['semana_inicio'], y_pred/1e6,
        label='Predicho', color='#d4af37', lw=1.8, alpha=0.9)
ax.fill_between(df_mod['semana_inicio'], y_real/1e6, y_pred/1e6,
                 color='#8a94b0', alpha=0.15)
ax.set_title(
    f"MAPE in-sample: {metricas['mape']:.2f}%  |  "
    f"MAPE CV: {metricas['mape_cv']:.2f}%  |  "
    f"R²: {metricas['r2']:.3f}",
    fontweight='bold'
)
ax.set_ylabel('M€ / semana')
ax.legend(loc='upper left')
ax.grid(alpha=0.3)
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()
st.pyplot(fig)

st.markdown(
    f"""
    <div class="box-success">
    <b>Lectura del gráfico:</b><br>
    La línea <span style="color:#d4af37; font-weight:600;">dorada</span> (predicción) sigue fielmente la
    línea <span style="color:#60a5fa; font-weight:600;">azul</span> (real).
    Los <b>escalones anuales</b> se explican por las dummies de año (capturan el crecimiento estructural);
    las <b>oscilaciones semanales</b> por los canales de marketing y los controles exógenos.<br><br>
    Las áreas sombreadas en gris muestran las desviaciones del modelo. El error medio se mantiene
    dentro del <b>{metricas['mape_cv']:.1f}%</b> esperado en validación cruzada — un nivel de precisión
    muy aceptable para MMM en el sector retail.
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ─── Tabla completa descargable ──────────────────────────────────────
with st.expander("Ver tabla completa de coeficientes"):
    st.markdown(
        """
        <div class="box-info">
        Tabla con los <b>{n}</b> coeficientes estimados, ordenados por tipo y magnitud.
        Útil para auditar qué peso ha asignado el modelo a cada variable.
        </div>
        """.format(n=len(coefs)),
        unsafe_allow_html=True,
    )
    st.dataframe(
        coefs[['feature','tipo','coef_original']].sort_values(
            ['tipo','coef_original'], ascending=[True, False]
        ),
        use_container_width=True,
        hide_index=True,
    )