import time
import random
from datetime import datetime, timezone
import numpy as np

from sqlmodel import select, text
from shapely import Point, to_wkt
from src.db import get_session
from src.etl import get_location_outta_polygon
from models.schemas import Combi as CombiModel, Telemetry, WorkDay, Passengers, PassengerEvent
from models.enums import PassengerState
from src.demand import demand_params, demand

from scripts.seed_db import WAYPOINTS
from src.combi import Combi
from src.passenger import Passenger

from src.config import MAX_ARRIVAL_RATE, TICK_SECONDS

def select_combis() -> list[tuple[CombiModel, int]]:
    utc_today = datetime.now(timezone.utc).date()
    with get_session() as session:
        statement = select(CombiModel, WorkDay.id_route).join(WorkDay).where(WorkDay.fecha == utc_today)
        return list(session.exec(statement).all())

def spawn_combis(combis_db: list[tuple[CombiModel, int]]) -> list[Combi]:
    combis = []
    for combi_db, route_id in combis_db:
        spawn_idx = random.randint(0, len(WAYPOINTS) - 1)
        combi = Combi(
            id_combi=combi_db.id,
            position=WAYPOINTS[spawn_idx],
            route_linestring=WAYPOINTS,
            route_polygon=[],
            route_id=route_id
        )
        combis.append(combi)
    return combis

def persist(snapshots: list[dict]) -> None:
    with get_session() as session:
        for s in snapshots:
            telemetry = Telemetry(
                id_combi=s["id_combi"],
                location=to_wkt(Point(s["lng"], s["lat"])),
                passengers=s["passengers"],
                heading=s["heading"]
            )
            session.add(telemetry)
        session.commit()

def orchestrador(combi_list: list[Combi]) -> None:
    snapshots = []
    for combi in combi_list:
        combi.advance()
        combi.inject_chaos()
        snapshots.append(combi.snapshot())
    persist(snapshots)

def insert_workday_log() -> None:
    utc_today = datetime.now(timezone.utc).date()
    with get_session() as session:
        insert_stmt = """
            INSERT INTO workday (id_combi, id_route, fecha)
            SELECT id, 0, :today FROM combi
            ON CONFLICT DO NOTHING;
        """
        session.execute(text(insert_stmt), {"today":utc_today})
        session.commit()

def spawn_passengers(demand_params: dict,
                     waypoints: list[tuple[float, float]],
                     route_id: int) -> list[Passenger]:
    now = datetime.now()
    hour = now.hour + now.minute / 60
    lam = MAX_ARRIVAL_RATE * demand(hour=hour, demand_params=demand_params)
    n = np.random.poisson(lam)
    passenger_list = []
    for _ in range(n):
        origin_idx, destination_idx = random.sample(range(len(WAYPOINTS)), 2)
        origin, destination = WAYPOINTS[origin_idx], WAYPOINTS[destination_idx]
        direction = 1 if destination_idx > origin_idx else -1
        passenger = Passenger(origin=origin, destination=destination, route_id=route_id, direction=direction)
        passenger_list.append(passenger)
    return passenger_list

def persist_passengers(passengers: list[Passenger]) -> None:
    with get_session() as session:
        for passenger in passengers:
            p = Passengers(
                id = passenger.id,
                origin = to_wkt(Point(passenger.position[1], passenger.position[0])),
                destination = to_wkt(Point(passenger.destination[1], passenger.destination[0])),
                route_id = passenger.route_id,
                direction=passenger.direction
            )
            session.add(p)
        session.commit()
        
def persist_passenger_events(events: list[dict]) -> None:
    with get_session() as session:
        for e in events:
            event = PassengerEvent(
                id_passenger = e['id_passenger'],
                state = e['state'],
                id_combi = e['id_combi']
            )
            session.add(event)
        session.commit()

def orchestrador_passengers(combis: list[Combi], passengers: list[Passenger]) -> list[Passenger]:
    events = []
    for combi in combis:
        for passenger in passengers:
            if passenger.state == PassengerState.WAITING and passenger.is_near(combi):
                if passenger.board(combi):
                    events.append({
                        'id_passenger': passenger.id,
                        'state': passenger.state,
                        'id_combi': combi.id_combi
                    })

    for passenger in passengers:
        if passenger.state == PassengerState.ON_BOARD:
            if passenger.alight():
                events.append({
                        'id_passenger': passenger.id,
                        'state': passenger.state,
                        'id_combi': passenger.combi.id_combi
                    })
    
    persist_passenger_events(events=events)
    return [passenger for passenger in passengers if passenger.state != PassengerState.ARRIVED]


LOAD_WAITING_STATEMENT = """
    SELECT p.id,
            ST_Y(p.origin) AS origin_lat, ST_X(p.origin) AS origin_lon,
            ST_Y(p.destination) AS dest_lat, ST_X(p.destination) AS dest_lon,
            p.route_id, p.direction
    FROM passengers p
    WHERE NOT EXISTS (
        SELECT 1 FROM passenger_events e
        WHERE e.id_passenger = p.id AND e.state <> 'WAITING'
    )
"""

def load_waiting_passengers() -> list[Passenger]:
    with get_session() as session:
        rows = session.execute(text(LOAD_WAITING_STATEMENT)).fetchall()
    passengers = []
    for r in rows:
        p = Passenger(
            origin=(r.origin_lat, r.origin_lon),
            destination=(r.dest_lat, r.dest_lon),
            route_id=r.route_id,
            direction=r.direction,
            id = r.id,
        )
        passengers.append(p)
    return passengers

def main() -> None:
    insert_workday_log()
    combis_db = select_combis()
    combis = spawn_combis(combis_db)
    get_location_outta_polygon()

    passengers = load_waiting_passengers()

    while True:

        nuevos_passengers = spawn_passengers(demand_params, waypoints=WAYPOINTS, route_id=combis[0].route_id)
        persist_passengers(nuevos_passengers)
        spawn_events = [{'id_passenger': p.id, 'state': p.state, 'id_combi': None} for p in nuevos_passengers]
        persist_passenger_events(spawn_events)
        passengers = passengers + nuevos_passengers
        passengers = orchestrador_passengers(combis, passengers)

        orchestrador(combis)
        time.sleep(TICK_SECONDS)

if __name__ == '__main__':
    main()