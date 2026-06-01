import streamlit as st

_CSS = """
<style>
/* Paleta: Mapbox Dark + acentos cyan/teal
   Fondo app:   #0e1117  (casi negro azulado)
   Superficie:  #1a1f2e  (azul pizarra oscuro)
   Tarjeta:     #212736  (un tono más claro)
   Acento:      #38bdf8  (cyan eléctrico)
   Texto dim:   #64748b
   Texto claro: #e2e8f0
*/

/* ── Fondo general de la app ─────────────────────────────── */
.stAppViewContainer {
    background-color: #0e1117;
}

.stAppHeader {
    background-color: #0e1117;
}

/* ── Título principal ────────────────────────────────────── */
h1 {
    font-size: 1.4rem !important;
    font-weight: 700;
    color: #ffffff !important;
    letter-spacing: -0.5px;
    padding-bottom: 0.25rem;
    border-bottom: 2px solid #38bdf8;
    margin-bottom: 1rem !important;
}

/* ── Panel de métricas — columna derecha ─────────────────── */
.stColumn:last-of-type {
    background-color: #1a1f2e;
    border-radius: 12px;
    padding: 1rem;
}

/* ── Subheader KPIs ──────────────────────────────────────── */
.stColumn:last-of-type .stHeading h3 {
    color: #e2e8f0 !important;
    font-size: 0.75rem !important;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 1.25rem !important;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #2d3748;
}

/* ── Tarjeta de métrica ──────────────────────────────────── */
.stColumn:last-of-type .stMetric {
    background-color: #212736;
    border-radius: 8px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.65rem;
    border-left: 3px solid #38bdf8;
}

/* ── Label de métrica ────────────────────────────────────── */
.stColumn:last-of-type .stMetric label {
    color: #64748b !important;
    font-size: 0.7rem !important;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── Valor de métrica ────────────────────────────────────── */
.stColumn:last-of-type .stMetric [data-testid="stMetricValue"] {
    color: #e2e8f0 !important;
    font-size: 1.5rem !important;
    font-weight: 700;
}
</style>
"""


def apply_styles() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
