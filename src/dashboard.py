import pandas as pd
import pydeck as pdk
import streamlit as st
import base64
from sqlalchemy import text
from src.db import get_session

STATEMENT = """
SELECT id_combi, lon, lat
FROM (
    SELECT id_combi, ST_X(location) AS lon, ST_Y(location) AS lat,
           ROW_NUMBER() OVER (PARTITION BY id_combi ORDER BY timestamp DESC) AS rn
    FROM telemetry
) ranked
WHERE rn = 1
"""

COLORS = [
    [231, 76, 60],    # rojo
    [52, 152, 219],   # azul
    [46, 204, 113],   # verde
    [155, 89, 182],   # morado
    [241, 196, 15],   # amarillo
    [230, 126, 34],   # naranja
    [26, 188, 156],   # turquesa
    [52, 73, 94],     # gris oscuro
    [236, 112, 99],   # salmón
    [88, 214, 141],   # verde claro
]

@st.cache_data
def get_icon_url(path: str) -> str:
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"

ICON_URL = get_icon_url("src/assets/icon_combi.png")


def get_latest_locations() -> list:
    with get_session() as session:
        result = session.execute(text(STATEMENT))
        return result.fetchall()

@st.fragment(run_every=2)
def render_metrics():
    st.subheader("KPIs")


@st.fragment(run_every=2)
def render_map():
    locations = get_latest_locations()
    if not locations:
        st.warning("No data available.")
        return

    df = pd.DataFrame(locations, 
                      columns=["id_combi", 
                               "lon", 
                               "lat"])
    
    df["icon_data"] = [
        {"url": ICON_URL, 
         "width": 72, "height": 72, 
         "anchorY": 72, "mask": True}] * len(df)
    
    df["color"] = df["id_combi"].apply(
        lambda x: COLORS[x % len(COLORS)])

    if st.session_state.view_state is None:
        st.session_state.view_state = pdk.ViewState(
            latitude=df["lat"].mean(),
            longitude=df["lon"].mean(),
            zoom=13
        )

    st.pydeck_chart(pdk.Deck(
        map_style="road",
        layers=[
            pdk.Layer(
                "IconLayer",
                data=df,
                get_position=["lon", "lat"],
                get_icon="icon_data",
                get_size=40,
                get_color="color",
                size_scale=1,
                pickable=True
            )
        ],
        tooltip={"text": "Combi ID: {id_combi}"},
        initial_view_state=st.session_state.view_state
    ))

def main():
    st.set_page_config(layout="wide", page_title="Rosetta Dashboard")
    st.title("Latest Combi Locations")

    if "view_state" not in st.session_state:
        st.session_state.view_state = None

    col_map, col_metrics = st.columns([3, 1])

    with col_map:
        render_map()

    with col_metrics:
        render_metrics()

if __name__ == "__main__":  
    main()