from sqlmodel import SQLModel

from shapely import LineString

from src.db import engine, get_session
from models.schemas import Combi, Route, WorkDay

WAYPOINTS = [
    (19.443969, -99.268095),
    (19.444047, -99.267432),
    (19.444096, -99.266964),
    (19.444169, -99.266540),
    (19.444490, -99.266575),
    (19.444577, -99.265991),
    (19.444938, -99.265104),

    (19.445218, -99.264471),
    (19.445557, -99.263713),
    (19.445946, -99.262651),
    (19.445162, -99.262334),

    (19.444417, -99.261984),
    (19.444869, -99.260832),

    (19.444355, -99.260589),
    (19.445125, -99.258851),
    (19.445432, -99.256976),
    (19.445714, -99.255618),
    (19.446149, -99.253771),
    (19.446541, -99.252127),
    (19.446943, -99.250188),
    (19.447126, -99.249230),

    (19.447343, -99.248345),
    (19.447821, -99.248466),
    (19.448291, -99.248577),
    (19.448883, -99.248356),

    (19.449462, -99.247398),
    (19.449958, -99.246570),
    (19.450366, -99.245940),
    (19.451150, -99.244978),
    (19.451927, -99.244286),
    (19.452610, -99.243576),
    (19.453387, -99.242611),
    (19.454126, -99.241671),
    (19.454706, -99.240748),
    (19.455217, -99.240029),
    (19.455854, -99.239455),
    (19.456519, -99.238916),
    (19.456957, -99.238293),



    (19.457415, -99.237706),
    (19.458570, -99.226034),
    (19.457855, -99.225378),
    (19.457140, -99.224722),
    (19.456425, -99.224066),
    (19.455710, -99.223410),
    (19.454995, -99.222754),
    (19.454280, -99.222098),
    (19.453565, -99.221441),
    (19.452862, -99.220785),


    (19.453108, -99.218717),
    (19.453866, -99.217255),
    (19.454291, -99.216886),
    (19.454370, -99.216811),
    (19.454465, -99.216725),


    (19.458088, -99.217056),
]

NUM_COMBIS = 10

def buffer_generator(waypoints: list[tuple[float, float]]) -> str:
    line = LineString([(lng, lat) for lat, lng in waypoints])
    polygon = line.buffer(0.0001) # ~11 metros de margen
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