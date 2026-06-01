import time
import random

from sqlmodel import select, text
from src.db import get_session
from src.etl import get_location_outta_polygon

from scripts.seed_db import WAYPOINTS
from simulator import Combi
from models.schemas import Combi as CombiModel

def select_combis() -> list[CombiModel]:
    with get_session() as session:
        statement = select(CombiModel)
        return list(session.exec(statement).all())

def spawn_combis(combis_db: list[CombiModel]) -> list[Combi]:
    combis = []
    for combi_db in combis_db:
        spawn_idx = random.randint(0, len(WAYPOINTS) - 1)
        combi = Combi(
            id_combi=combi_db.id,
            position=WAYPOINTS[spawn_idx],
            route_linestring=WAYPOINTS,
            route_polygon=[]
            )
        combis.append(combi)
    return combis

def orchestrador(combi_list: list[Combi]) -> None:
    for combi in combi_list:
        combi.advance()
        combi.inject_chaos()
        combi.emit()

def insert_workday_log(combi_list: list[Combi]) -> None:
    with get_session() as session:
        for combi in combi_list:
            insert_stmt = """INSERT INTO Workday VALUES 
                (:id_combi, 0, CURRENT_DATE) ON CONFLICT DO NOTHING"""
            session.execute(text(insert_stmt), {"id_combi":combi.id_combi})
        session.commit()
            

def main() -> None:
    combis_db = select_combis()
    combis = spawn_combis(combis_db)
    insert_workday_log(combi_list=combis)
    get_location_outta_polygon()

    while True:
        orchestrador(combis)
        time.sleep(3)

if __name__ == '__main__':
    main()