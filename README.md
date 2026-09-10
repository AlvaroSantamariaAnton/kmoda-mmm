# K-Moda · Marketing Mix Modeling

Dashboard interactivo de un modelo MMM (Marketing Mix Modeling) desarrollado para defender el presupuesto anual de marketing de 12 M€ de K-Moda, una marca de moda ficticia del caso práctico UAX.

## Dashboard

**Dashboard interactivo:** [proyecto-dwh-salud-alvaro-santamaria.streamlit.app](https://kmoda-mmm-alvaro-santamaria.streamlit.app/)

## Contenido

- **Resumen ejecutivo** — KPIs principales, descomposición de ventas y reasignación propuesta.
- **Modelo** — metodología MMM, especificación Ridge, métricas de validación y diagnóstico de colinealidad.
- **Atribución** — descomposición del valor histórico y ROAS por canal (contrafactual).
- **Simulador** — 3 escenarios de reparto (Actual, Realista, Matemático) + sliders interactivos.

## Stack técnico

- Python + scikit-learn (Ridge regression + TimeSeriesSplit CV)
- Streamlit multipage con `st.navigation`
- Matplotlib para visualizaciones custom
- Optimización: muestreo Dirichlet + penalización λ·‖Δ‖²

## Ejecutar localmente

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Autor

**Álvaro Santamaría Antón** · Caso práctico K-Moda MMM · UAX · 2026
