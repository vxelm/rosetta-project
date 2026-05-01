import pandas as pd
import pydeck as pdk
import streamlit as st
import base64
import time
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


def get_icon_url(path: str) -> str:
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"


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
    ICON_URL = get_icon_url("src/assets/icon_combi.png")
    df["icon_data"] = [{"url": ICON_URL, "width": 72, "height": 72, "anchorY": 72, "mask": False}] * len(df)


    st.pydeck_chart(pdk.Deck(
        layers=[
            pdk.Layer(
                "IconLayer",
                data=df,
                get_position=["lon", "lat"],
                get_icon="icon_data",
                get_size=40,
                size_scale=1,
                pickable=True
            )
        ],
        initial_view_state=pdk.ViewState(
                latitude=df["lat"].mean(),
                longitude=df["lon"].mean(),
                zoom=10
        )
    ))

    time.sleep(5)
    st.rerun()
    
if __name__ == "__main__":  
    main()