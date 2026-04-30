import pandas as pd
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
    st.map(df, latitude=df["lat"], longitude=df["lon"])

if __name__ == "__main__":  
    main()