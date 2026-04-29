from sqlalchemy import text
from src.db import get_session
from typing import Any, List

query = """
SELECT location FROM Telemetry
JOIN Workday ON Telemetry.id_combi = Workday.id_combi
JOIN Route on Workday.id_route = Route.id_route
WHERE NOT ST_Within(Telemetry.location, Route.polygon)
"""

def get_location_outta_polygon() -> List[Any]:
    with get_session() as session:
        result = session.execute(text(query))
        return [row[0] for row in result]

