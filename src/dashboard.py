import pandas as pd
import pydeck as pdk
import streamlit as st
import base64
from sqlalchemy import text
from src.db import get_session
from scripts.seed_db import WAYPOINTS
from src.styles import apply_styles

LASTEST_LOCATION_STATEMENT = """
SELECT id_combi, lon, lat, heading, passengers
FROM (
    SELECT id_combi, ST_X(location) AS lon, ST_Y(location) AS lat, heading, passengers,
           ROW_NUMBER() OVER (PARTITION BY id_combi ORDER BY timestamp DESC) AS rn
    FROM telemetry
) ranked
WHERE rn = 1
"""

TODAYS_DEVIATIONS_STATEMENT = """
SELECT COUNT(*) 
FROM deviations 
WHERE fecha >= CURRENT_DATE;
"""

ACTIVE_COMBIS_STATEMENT = """
SELECT COUNT(DISTINCT id_combi) AS active_combis
FROM telemetry
WHERE timestamp > NOW() - INTERVAL '5 minutes';
"""

DELTA_PASSENGERS_STATEMENT = """
WITH prev_pass AS (
    SELECT id_combi, passengers, GREATEST(
    passengers - COALESCE(LAG(passengers) OVER (PARTITION BY id_combi ORDER BY timestamp), passengers), 0) AS delta_pass,
    timestamp
    FROM telemetry WHERE DATE(timestamp) = CURRENT_DATE
    ORDER BY timestamp)
SELECT SUM(delta_pass) FROM prev_pass;
"""

LASTEST_PASSENGER_LOCATION_STATEMENT = """
    SELECT p.id AS id_passenger,
            ST_X(p.origin) AS lon,
            ST_Y(p.origin) AS lat,
            p.route_id,
            p.direction
    FROM passengers p
    JOIN (
        SELECT id_passenger, state,
            ROW_NUMBER() OVER (PARTITION BY id_passenger ORDER BY timestamp DESC) AS rn
        FROM passenger_events
    ) latest ON latest.id_passenger = p.id
    WHERE latest.rn = 1 AND latest.state = 'WAITING';
"""

TARIFA = 14  # tarifa fija por pasajero
MAX_NUM_PASSENGERS = 19

@st.cache_data
def get_icon_url(path: str) -> str:
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"

ICON_URL = get_icon_url("src/assets/icon_combi_back.png")


def get_latest_locations() -> list:
    with get_session() as session:
        result = session.execute(text(LASTEST_LOCATION_STATEMENT))
        return result.fetchall()

def get_waiting_passengers() -> list:
    with get_session() as session:
        waiting_passengers = session.execute(text(LASTEST_PASSENGER_LOCATION_STATEMENT))
        return waiting_passengers.fetchall()

@st.fragment(run_every=30)
def render_metrics():
    st.subheader("KPIs")
    with get_session() as session:
        deviations_result = session.execute(text(TODAYS_DEVIATIONS_STATEMENT)).scalar()
        active_combis_result = session.execute(text(ACTIVE_COMBIS_STATEMENT)).scalar()
        delta_passengers_result = session.execute(text(DELTA_PASSENGERS_STATEMENT)).scalar()
    
    if delta_passengers_result is None:
        delta_passengers_result = 0

    st.metric("Desviaciones de hoy: ", deviations_result)
    st.metric("Combis activas (ultimos 5 min): ", active_combis_result)
    st.metric("Ingresos de hoy: ", f"${round(delta_passengers_result) * TARIFA:,}")


@st.fragment(run_every=5)
def render_map():
    locations = get_latest_locations()
    waiting_passengers = get_waiting_passengers()

    if not locations:
        st.warning("No data available.")
        return

    df = pd.DataFrame(locations, 
                      columns=["id_combi", 
                               "lon", 
                               "lat",
                               "heading",
                               "passengers"])
    
    path_df = pd.DataFrame([{"path": 
                             [[lng, lat] for lat, lng in WAYPOINTS]}])
    
    passengers_df = pd.DataFrame(waiting_passengers,
                                 columns=[
                                     "id_passenger",
                                     "lon", 
                                     "lat",
                                     "route_id",
                                     "direction"
                                 ])
    passengers_df = passengers_df.dropna(subset=["lon", "lat"])


    df["icon_data"] = [
        {"url": ICON_URL, 
         "width": 72, "height": 72, 
         "anchorY": 36, "mask": False}] * len(df)
    

    df["info"] = ("Combi " + df["id_combi"].astype(str) + " | Asientos disp: " + (MAX_NUM_PASSENGERS - df["passengers"]).astype(str))

    passengers_df["info"] = "Ruta " + passengers_df["route_id"].astype(str) + " | Direccion: " + passengers_df["direction"].astype(str)

    if st.session_state.view_state is None:
        st.session_state.view_state = pdk.ViewState(
            latitude=df["lat"].mean(),
            longitude=df["lon"].mean(),
            zoom=13
        )


    layers = [
                pdk.Layer("PathLayer", 
                    data=path_df, 
                    get_path="path", 
                    get_width=3, 
                    get_color=[255, 0, 0]),
                    
                pdk.Layer(
                    "IconLayer",
                    data=df,
                    get_position=["lon", "lat"],
                    get_angle="heading",
                    get_icon="icon_data",
                    get_size=40,
                    size_scale=1,
                    pickable=True
            )]

    if not passengers_df.empty:
            layers.append(pdk.Layer(
                "ScatterplotLayer",
                data=passengers_df,
                get_position=["lon", "lat"],
                get_radius=20,
                get_fill_color=[67, 229, 116],
                pickable=True
            ))
            

    st.pydeck_chart(pdk.Deck(
        map_style="dark",
        layers=layers,
        tooltip={"text": "{info}"},
        initial_view_state=st.session_state.view_state
    ))

def main():
    st.set_page_config(layout="wide", page_title="Rosetta Dashboard")
    apply_styles()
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