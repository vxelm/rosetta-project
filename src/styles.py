import streamlit as st

_CSS = """
<style>
/* PRUEBA TEMPORAL: fuentes del sistema en vez de Overpass/IBM Plex Mono,
   para comparar cuánto aporta la tipografía vs. el resto del rediseño. */

/* Paleta propia de Rosetta: sala de control de flota, no "dark mode
   default + un acento". Tres acentos con significado propio en vez de
   uno solo repetido en todas partes.
   Tipografía: Overpass (nace de la señalética de autopistas de EE.UU.,
   coherente con un dashboard de transporte) para títulos/etiquetas, e
   IBM Plex Mono para toda cifra — lectura tipo instrumento/telemetría
   con números realmente tabulares. */
:root {
    --bg: #0a0e16;
    --surface: #121926;
    --surface-raised: #19202e;
    --border: #232d3d;
    --text: #e8edf4;
    --text-dim: #7a879c;
    --accent: #2dd4bf;    /* teal — en vivo / mapa */
    --warn: #e8824a;      /* ámbar-coral — desviaciones */
    --revenue: #c9a24e;   /* oro apagado — ingresos */
    --font-display: system-ui, sans-serif;
    --font-mono: ui-monospace, monospace;
}

@keyframes rosetta-pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.35; }
}

@media (prefers-reduced-motion: reduce) {
    h1::after { animation: none !important; }
}

/* ── Fondo general de la app ─────────────────────────────── */
html, body, .stApp, .stAppViewContainer, .stMain {
    height: 100vh;
    overflow: hidden;
}

body, .stApp {
    font-family: var(--font-display);
}

.stAppViewContainer {
    background-color: var(--bg);
}

/* Se oculta la barra superior de Streamlit (deploy/menu) para recuperar
   esa franja de alto y dejar que el mapa llegue hasta el borde. */
.stAppHeader {
    display: none;
}

/* ── Contenedor principal: sin padding, a pantalla completa ─ */
.stMainBlockContainer {
    padding: 0.75rem 1rem !important;
    max-width: 100% !important;
    height: 100vh !important;
    box-sizing: border-box;
}

.stMainBlockContainer > .stVerticalBlock {
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 0.5rem !important;
}

/* El último elemento del bloque raíz (la fila mapa+panel) absorbe
   todo el espacio vertical que dejan libre el título y los pills.
   Streamlit inyecta su propio CSS (emotion) con flex-grow:0 sobre estos
   mismos divs genéricos después del nuestro, así que forzamos !important
   en toda la cadena para ganar el empate de especificidad. */
.stMainBlockContainer > .stVerticalBlock > *:last-child {
    flex: 1 1 auto !important;
    min-height: 0 !important;
    display: flex !important;
    flex-direction: column !important;
    height: 100% !important;
}

/* Cualquier bloque/columna/fila que contenga el mapa (pydeck) se
   estira para ocupar el espacio vertical restante tras título y pills. */
.stVerticalBlock:has(.stDeckGlJsonChart),
.stColumn:has(.stDeckGlJsonChart),
.stElementContainer:has(.stDeckGlJsonChart) {
    flex: 1 1 auto !important;
    min-height: 0 !important;
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

.stHorizontalBlock:has(.stDeckGlJsonChart) {
    flex: 1 1 auto !important;
    min-height: 0 !important;
    height: 100% !important;
    /* El mapa sigue siendo la columna ancha (ratio 3:1 definido en
       dashboard.py), solo se invierte el lado visual: panel a la
       izquierda, mapa a la derecha. El orden en el DOM no cambia, así
       que los selectores :first-of-type/:last-of-type de abajo siguen
       apuntando a la columna correcta. */
    flex-direction: row-reverse !important;
}

/* Los divs anónimos que Streamlit usa como envoltorio de cada bloque
   también deben propagar el alto hacia el mapa. Nota: ":has()" anidado
   (":has(> x:has(y))") no es un selector válido en este navegador y se
   descarta en silencio, por eso aquí se usa un solo nivel de ":has()". */
.stMainBlockContainer *:has(> .stHorizontalBlock) {
    flex: 1 1 auto !important;
    min-height: 0 !important;
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
}

.stDeckGlJsonChart,
.stDeckGlJsonChart > div:last-of-type {
    height: 100% !important;
}

/* El panel lateral también ocupa todo el alto disponible, con scroll
   propio si el contenido no cabe. */
.stColumn:last-of-type {
    height: 100%;
    overflow-y: auto;
}

/* ── Título principal ────────────────────────────────────── */
h1 {
    font-family: var(--font-display) !important;
    font-size: 1.3rem !important;
    font-weight: 800 !important;
    color: var(--text) !important;
    letter-spacing: -0.3px;
    text-transform: uppercase;
    padding-bottom: 0.3rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 0.75rem !important;
}

/* Punto "en vivo" pulsante junto al título — puramente decorativo,
   generado con CSS (::after), sin tocar el markup de dashboard.py. */
h1::after {
    content: "";
    display: inline-block;
    width: 7px;
    height: 7px;
    margin-left: 0.6rem;
    margin-bottom: 2px;
    border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 6px var(--accent);
    vertical-align: middle;
    animation: rosetta-pulse 2s ease-in-out infinite;
}

/* ── Control segmentado "En vivo / Registros del dia" ──────
   Streamlit expone el estado vía atributos estables
   (data-testid=stBaseButton-pillsActive / -pills), no clases con hash,
   así que nos apoyamos en ellos en vez de las clases generadas. */
.stButtonGroup {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 3px;
    gap: 3px !important;
}

.stButtonGroup [data-testid^="stBaseButton-"] {
    font-family: var(--font-display) !important;
    font-weight: 600 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.3px;
    border-radius: 5px !important;
    transition: background-color 0.15s ease, color 0.15s ease;
}

.stButtonGroup [data-testid="stBaseButton-pills"] {
    background: transparent !important;
    border-color: transparent !important;
    color: var(--text-dim) !important;
}

.stButtonGroup [data-testid="stBaseButton-pillsActive"] {
    background: rgba(45, 212, 191, 0.12) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
}

/* ── Mapa: borde y esquinas consistentes con el panel ──────── */
.stDeckGlJsonChart {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

/* ── Panel de métricas — columna derecha ─────────────────── */
.stColumn:last-of-type {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem;
}

/* ── Subheader KPIs ──────────────────────────────────────── */
.stColumn:last-of-type .stHeading h3 {
    font-family: var(--font-display) !important;
    color: var(--text-dim) !important;
    font-size: 0.72rem !important;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 1.1rem !important;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border);
}

/* ── Tarjeta de métrica ──────────────────────────────────── */
.stColumn:last-of-type .stMetric {
    background-color: var(--surface-raised);
    border-radius: 8px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.6rem;
    border-left: 3px solid var(--accent);
}

/* Tres acentos con significado en vez de uno solo repetido: alterna
   ámbar/teal/oro por posición, así ninguna tarjeta es un color suelto
   sin motivo y el panel no depende de leer la etiqueta para orientarse. */
.stColumn:last-of-type .stMetric:nth-of-type(3n+1) { border-left-color: var(--warn); }
.stColumn:last-of-type .stMetric:nth-of-type(3n+2) { border-left-color: var(--accent); }
.stColumn:last-of-type .stMetric:nth-of-type(3n+3) { border-left-color: var(--revenue); }

/* ── Label de métrica ────────────────────────────────────── */
.stColumn:last-of-type .stMetric label {
    font-family: var(--font-display) !important;
    color: var(--text-dim) !important;
    font-size: 0.68rem !important;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

/* ── Valor de métrica: tipografía tabular tipo instrumento ──── */
.stColumn:last-of-type .stMetric [data-testid="stMetricValue"] {
    font-family: var(--font-mono) !important;
    font-variant-numeric: tabular-nums;
    color: var(--text) !important;
    font-size: 1.5rem !important;
    font-weight: 600;
}
</style>
"""


def apply_styles() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)
