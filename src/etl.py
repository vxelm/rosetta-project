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

deviations_stmnt = """
SELECT telemetry.id_combi, workday.id_route, telemetry.location, telemetry.id
FROM telemetry
JOIN Workday ON (
    (telemetry.id_combi = Workday.id_combi) AND
    (DATE(Telemetry.timestamp) = Workday.fecha))
JOIN Route ON Workday.id_route = Route.id_route
LEFT JOIN deviations ON telemetry.id = deviations.id_telemetry
WHERE NOT ST_Within(Telemetry.location, Route.polygon) AND (deviations.id IS NULL)
"""

def get_location_outta_polygon() -> None:
    with get_session() as session:
        result = session.execute(text(deviations_stmnt)).fetchall()
        for row in result:
            desviation = Deviations(
                id_combi=row[0],
                id_route=row[1],
                location=row[2],
                id_telemetry=row[3]
            )
            session.add(desviation)
        session.commit()

if __name__ == "__main__":
    get_location_outta_polygon()