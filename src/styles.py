import streamlit as st

_CSS = """
<style>
/* ── Título principal ────────────────────────────────────── */
h1 {
    font-size: 1.4rem !important;
    font-weight: 700;
    color: #1a1a2e;
    letter-spacing: -0.5px;
    padding-bottom: 0.25rem;
    border-bottom: 3px solid #3498db;
    margin-bottom: 1rem !important;
}

/* ── Panel de métricas — columna derecha ─────────────────── */
[data-testid="column"]:last-child {
    background-color: #1a1a2e;
    border-radius: 12px;
    padding: 1rem;
}

/* ── Subheader KPIs ──────────────────────────────────────── */
[data-testid="column"]:last-child h3 {
    color: #ecf0f1 !important;
    font-size: 0.75rem !important;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 1.25rem !important;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #2c3e6b;
}

/* ── Tarjeta de métrica ──────────────────────────────────── */
[data-testid="column"]:last-child [data-testid="stMetric"] {
    background-color: #16213e;
    border-radius: 8px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.65rem;
    border-left: 3px solid #3498db;
}

/* ── Label de métrica ────────────────────────────────────── */
[data-testid="column"]:last-child [data-testid="stMetricLabel"] p {
    color: #8899aa !important;
    font-size: 0.7rem !important;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── Valor de métrica ────────────────────────────────────── */
[data-testid="column"]:last-child [data-testid="stMetricValue"] {
    color: #ecf0f1 !important;
    font-size: 1.5rem !important;
    font-weight: 700;
}
</style>
"""


def apply_styles() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
