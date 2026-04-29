from sqlmodel import SQLModel

from shapely import LineString

from src.db import engine, get_session
from models.schemas import Combi, Route, WorkDay

WAYPOINTS = [
    (19.443969, -99.268095),
    (19.445218, -99.264471),
    (19.444417, -99.261984),
    (19.444355, -99.260589),
    (19.447343, -99.248345),
    (19.449462, -99.247398),
    (19.457415, -99.237706),
    (19.458570, -99.226034),
    (19.453108, -99.218717),
    (19.458088, -99.217056),
]

NUM_COMBIS = 10

def buffer_generator(waypoints: list[tuple[float, float]]) -> str:
    line = LineString(waypoints)
    polygon = line.buffer(0.004504) # ~500 metros de margen
    return polygon.wkt

def insert_route(wkt_polygon: str) -> None:
    route = Route(id_route=0, polygon=wkt_polygon)
    with get_session() as session:
        session.add(route)
        session.commit()


def insert_combi(num_combis: int) -> None:
    with get_session() as session:
        for id in range(num_combis):
            combi = Combi(id=id)
            session.add(combi)
        session.commit()


def insert_workday(num_combis: int) -> None:
    with get_session() as session:
        for id in range(num_combis):
            workday = WorkDay(id_combi=id, id_route=0)
            session.add(workday)
        session.commit()

def main() -> None:
    wkt_polygon = buffer_generator(WAYPOINTS)
    insert_route(wkt_polygon)
    insert_combi(NUM_COMBIS)
    insert_workday(NUM_COMBIS)

if __name__ == '__main__':
    main()