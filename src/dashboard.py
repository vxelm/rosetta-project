import pandas as pd
import pydeck as pdk
import streamlit as st
import base64
from sqlalchemy import text
from sqlmodel import Session
from src.db import get_session
from scripts.seed_db import WAYPOINTS
from src.styles import apply_styles
from src.config import MAX_PASSENGER_CAPACITY, TICK_SECONDS

TRANSITION_TIME = TICK_SECONDS * 1000 * 0.75

LATEST_LOCATION_STATEMENT = """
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

LATEST_PASSENGER_LOCATION_STATEMENT = """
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

SELECT_ORIGIN_DESTINATION = """
    SELECT ST_Y(p.origin) AS origin_lat, ST_X(p.origin) AS origin_lon,
        ST_Y(p.destination) AS dest_lat, ST_X(p.destination) AS dest_lon
    FROM passengers p
    JOIN passenger_events e ON e.id_passenger = p.id AND e.state = 'WAITING'
    WHERE DATE(e.timestamp) = CURRENT_DATE
"""

TARIFA = 14  # tarifa fija por pasajero
ROUTE_COLOR = [45, 212, 191, 190]   # --accent (teal) con transparencia — "en vivo"
ORIGIN_COLOR = [95, 184, 143]       # jade apagado — origen / dirección +1
DEST_COLOR = [196, 130, 90]         # terracota apagado — destino / dirección -1
MARKER_OUTLINE = [10, 14, 22]       # --bg — contorno sutil para separar del mapa


@st.cache_data
def get_icon_url(path: str) -> str:
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"

ICON_URL = get_icon_url("src/assets/icon_combi_back.png")
def get_latest_locations(session: Session) -> list:
    result = session.execute(text(LATEST_LOCATION_STATEMENT))
    return result.fetchall()


def get_waiting_passengers(session: Session) -> list:
    result = session.execute(text(LATEST_PASSENGER_LOCATION_STATEMENT))
    return result.fetchall()


def get_origin_dest(session: Session) -> list:
    result = session.execute(text(SELECT_ORIGIN_DESTINATION))
    return result.fetchall()          


def get_formated_time(df: pd.Series) -> str:
    td = df.loc[0]
    if pd.isna(td):
        return "0h 0min"
    minutos = int(td.total_seconds() // 60) if td is not None else 0
    tiempo = f"{minutos//60}h {minutos%60}min"
    return tiempo


def get_details_data(session: Session, selection) -> pd.DataFrame | None:
    if selection is None:
        return None
    if selection[0] == "combi":
        selection_query = """
                SELECT 
                    (SELECT COUNT(*)
                    FROM passenger_events
                    WHERE id_combi = :id AND state = 'ON_BOARD'
                    AND DATE(timestamp) = CURRENT_DATE) AS abordajes,

                    (SELECT NOW() - MIN(timestamp)
                    FROM telemetry
                    WHERE id_combi = :id
                    AND DATE(timestamp) = CURRENT_DATE) AS tiempo_trabajando
        """
        columns = ["abordajes", "tiempo_trabajando"]
        
    elif selection[0] == "passenger":
        selection_query = """
                SELECT
                    p.route_id,
                    ST_Y(p.origin) AS origin_lat,  ST_X(p.origin) AS origin_lon,
                    ST_Y(p.destination) AS dest_lat, ST_X(p.destination) AS dest_lon,
                    NOW() - e.timestamp AS lleva_esperando
                FROM passengers p
                JOIN passenger_events e ON e.id_passenger = p.id AND e.state = 'WAITING'
                WHERE p.id = :id
        """
        columns = ["route_id", "origin_lat", "origin_lon", "dest_lat", "dest_lon", "lleva_esperando"]
    
    details = session.execute(text(selection_query), {"id": selection[1]}).fetchall()
    return pd.DataFrame(details, columns=columns)
    

def get_metrics_data(session: Session):
    deviations_result = session.execute(text(TODAYS_DEVIATIONS_STATEMENT)).scalar()
    active_combis_result = session.execute(text(ACTIVE_COMBIS_STATEMENT)).scalar()
    delta_passengers_result = session.execute(text(DELTA_PASSENGERS_STATEMENT)).scalar()
    return deviations_result, active_combis_result, delta_passengers_result


def render_kpis_body(session: Session):
    st.subheader("KPIs")

    deviations_result, active_combis_result, delta_passengers_result = get_metrics_data(session)

    if delta_passengers_result is None:
        delta_passengers_result = 0

    st.metric("Desviaciones de hoy: ", deviations_result)
    st.metric("Combis activas (ultimos 5 min): ", active_combis_result)
    st.metric("Ingresos de hoy: ", f"${round(delta_passengers_result) * TARIFA:,}")


def render_details_body(session: Session, selection) -> None:
    st.subheader("Detalles")
    
    details = get_details_data(session, selection)

    try:
        if selection[0] == "combi":
            working_time = get_formated_time(details["tiempo_trabajando"])
            st.metric("ID de la combi: ", selection[1])
            st.metric("Pasajeros que ha transportado: ", details["abordajes"].loc[0])
            st.metric("Ingresos de hoy: ", f"${round(details["abordajes"].loc[0]) * TARIFA:,}")
            st.metric("Tiempo trabajado hoy: ", working_time)

        else:
            waiting_time = get_formated_time(details["lleva_esperando"])
            st.metric("ID del pasajero: ", selection[1])
            st.metric("Origen: ", f"Lat: {details["origin_lat"].loc[0]} Lon: {details["origin_lon"].loc[0]}")
            st.metric("Destino: ", f"Lat: {details["dest_lat"].loc[0]}, Lon: {details["dest_lon"].loc[0]}")
            st.metric("Ruta a abordar: ", details["route_id"].loc[0])
            st.metric("Tiempo esperando: ", waiting_time)

    except (AttributeError, KeyError, TypeError):
        st.info("Haz click sobre una combi o pasajero")


def _road_layer() -> pdk.Layer:
    """Retorna la ruta descrita por el Dataframe"""
    road_df = pd.DataFrame([{"road": [[lng, lat] for lat, lng in WAYPOINTS]}])
    return pdk.Layer(
        "PathLayer",
        data=road_df,
        get_path="road",
        get_width=3,
        width_units="pixels",
        width_min_pixels=2,
        get_color=ROUTE_COLOR,
    )

def build_daily_records_layer(locations: list) -> list[pdk.Layer]:
    if not locations:
        return []
    
    layers = []
    logs_df = pd.DataFrame(locations, columns=["origin_lat", "origin_lon", "dest_lat", "dest_lon"])
    layers.append(pdk.Layer(
        "ScatterplotLayer",
        data=logs_df,
        get_position=["origin_lon", "origin_lat"],
        get_radius=20,
        get_fill_color=ORIGIN_COLOR,
        stroked=True,
        get_line_color=MARKER_OUTLINE,
        line_width_min_pixels=1,
        pickable=True,
    ))
    layers.append(pdk.Layer(
        "ScatterplotLayer",
        data=logs_df,
        get_position=["dest_lon", "dest_lat"],
        get_radius=20,
        get_fill_color=DEST_COLOR,
        stroked=True,
        get_line_color=MARKER_OUTLINE,
        line_width_min_pixels=1,
        pickable=True,
    ))
    return layers

def _daily_records_layers(session: Session) -> list[pdk.Layer]:
    """Retorna los registros de origen y destino para la vista Registros del Dia"""
    layers = [_road_layer()]
    daily_locations = get_origin_dest(session)
    daily_layer = build_daily_records_layer(daily_locations)

    layers.extend(daily_layer)

    return layers    


def build_combi_layer(locations: list) -> list[pdk.Layer]:
    if not locations:
        return []
    
    df = pd.DataFrame(locations, columns=["id_combi", "lon", "lat", "heading", "passengers"])
    df['deck_angle'] = -df['heading']

    df["icon_data"] = [
        {"url": ICON_URL, "width": 72, "height": 72, "anchorY": 36, "mask": False}
    ] * len(df)

    df["info"] = (
        "Combi " + df["id_combi"].astype(str)
        + " | Asientos disp: " + (MAX_PASSENGER_CAPACITY - df["passengers"]).astype(str)
    )

    return [pdk.Layer(
        "IconLayer",
        data=df,
        id="combis",
        get_position=["lon", "lat"],
        get_angle="deck_angle",
        get_icon="icon_data",
        get_size=40,
        size_scale=1,
        pickable=True,
        transitions={
            "getPosition": TRANSITION_TIME,
            "getAngle": TRANSITION_TIME,
        }
    )]


def build_passengers_layer(passengers: list) -> list[pdk.Layer]:
    passengers_df = pd.DataFrame(
        passengers,
        columns=["id_passenger", "lon", "lat", "route_id", "direction"],
    ).dropna(subset=["lon", "lat"])

    if passengers_df.empty:
        return []

    passengers_df["info"] = (
        "Ruta " + passengers_df["route_id"].astype(str)
        + " | Direccion: " + passengers_df["direction"].astype(str)
    )

    DIRECTION_COLORS = {1: ORIGIN_COLOR, -1: DEST_COLOR}

    passengers_df["color"] = passengers_df["direction"].map(DIRECTION_COLORS)

    return [pdk.Layer(
        "ScatterplotLayer",
        data=passengers_df,
        id="waiting",
        get_position=["lon", "lat"],
        get_radius=20,
        get_fill_color="color",
        stroked=True,
        get_line_color=MARKER_OUTLINE,
        line_width_min_pixels=1,
        pickable=True,
    )]


def _live_layers(session: Session) -> list:
    layers = [_road_layer()]

    locations = get_latest_locations(session)
    layers.extend(build_combi_layer(locations))
    
    waiting_passengers = get_waiting_passengers(session)
    layers.extend(build_passengers_layer(waiting_passengers))

    return layers


def capture_selection(event) -> None:
    objs = event.selection.get("objects", {}) if event.selection else {}
    if objs.get("combis"):
        st.session_state.selected = ("combi", objs["combis"][0]["id_combi"])
    elif objs.get("waiting"):
        st.session_state.selected = ("passenger", objs["waiting"][0]["id_passenger"])
    else:
        st.session_state.selected = None


@st.fragment(run_every=TICK_SECONDS)
def render_view():
    with get_session() as session:
        if st.session_state.view_state is None:
            st.session_state.view_state = pdk.ViewState(
                latitude=sum(w[0] for w in WAYPOINTS) / len(WAYPOINTS),
                longitude=sum(w[1] for w in WAYPOINTS) / len(WAYPOINTS),
                zoom=13,
            )

        col_map, col_panel = st.columns([3, 1])

        with col_panel:
            st.title("Rosetta Project")
            st.pills(
                "Vista",
                ["En vivo", "Registros del dia"],
                default="En vivo",
                key="view",
                label_visibility="collapsed",
            )

        es_registros = st.session_state.view == "Registros del dia"

        with col_map:
            layers = _daily_records_layers(session) if es_registros else _live_layers(session)

            if not layers:
                st.warning("No data available."); return

            deck = pdk.Deck(
                map_style="dark",
                layers=layers,
                tooltip={"text":"{info}"},
                initial_view_state=st.session_state.view_state
            )

            if es_registros:
                st.pydeck_chart(deck)

            else:
                event = st.pydeck_chart(deck, on_select="rerun",
                                        selection_mode="single-object", key="live_map")
                capture_selection(event)

        with col_panel:
            if es_registros:
                st.subheader("Registros del dia")
            elif st.session_state.selected is None:
                render_kpis_body(session)
            else:
                render_details_body(session, st.session_state.selected)


def main():
    st.set_page_config(layout="wide", page_title="Rosetta Dashboard")
    apply_styles()

    if "view_state" not in st.session_state:
        st.session_state.view_state = None
    if "selected" not in st.session_state:
        st.session_state.selected = None

    render_view()


if __name__ == "__main__":
    main()
