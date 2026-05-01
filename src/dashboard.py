import pandas as pd
import pydeck as pdk
import streamlit as st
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

def get_latest_locations() -> list:
    with get_session() as session:
        result = session.execute(text(STATEMENT))
        return result.fetchall()
    
def main():
    st.title("Latest Combi Locations")
    
    locations = get_latest_locations()
    if not locations:
        st.write("No data available.")
        return
    
    df = pd.DataFrame(locations, columns=["id_combi", "lon", "lat"])
    st.pydeck_chart(pdk.Deck(
        layers=[
            pdk.Layer(
                "ScatterplotLayer",
                data=df,
                get_position=["lon", "lat"],
                get_radius=30,
                get_fill_color=[255, 0, 0],
                pickable=True
            )
        ],
        initial_view_state=pdk.ViewState(
                latitude=df["lat"].mean(),
                longitude=df["lon"].mean(),
                zoom=10
        )
    ))

if __name__ == "__main__":  
    main()