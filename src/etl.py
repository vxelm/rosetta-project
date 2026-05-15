from sqlalchemy import text
from src.db import get_session
from typing import Any, List
from models.schemas import Deviations

query = """
SELECT telemetry.id_combi, workday.id_route, telemetry.location FROM Telemetry
JOIN Workday ON (
    (Telemetry.id_combi = Workday.id_combi)
    AND (DATE(Telemetry.timestamp) = Workday.fecha))
JOIN Route on Workday.id_route = Route.id_route
WHERE NOT ST_Within(Telemetry.location, Route.polygon)
"""

"""
SELECT * 
FROM telemetry
LEFT JOIN deviations ON telemetry.id = deviations.id
WHERE deviations.id IS NULL
"""

def get_location_outta_polygon() -> None:
    with get_session() as session:
        result = session.execute(text(query)).fetchall()
        for row in result:
            desviation = Deviations(
                id_combi=row[0],
                id_route=row[1],
                location=row[2]
            )
            session.add(desviation)
        session.commit()

if __name__ == "__main__":
    get_location_outta_polygon()