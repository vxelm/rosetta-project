import time
import random
from datetime import datetime, timezone
import numpy as np

from sqlmodel import select, text, Session, literal
from sqlalchemy.dialects.postgresql import insert
from shapely import Point, to_wkt
from src.db import get_session
from src.etl import get_location_outta_polygon
from models.schemas import Combi as CombiModel, Telemetry, WorkDay, Passengers, PassengerEvent, CombiEvent
from models.enums import PassengerState, CombiState
from src.demand import demand_params, demand
from src.dispatcher import Dispatcher
from scripts.seed_db import WAYPOINTS
from src.combi import Combi
from src.passenger import Passenger
from src.config import MAX_ARRIVAL_RATE, TICK_SECONDS, DEFAULT_ROUTE_ID, DEFAULT_SPEED_KM_PER_HOUR, MIN_HEADWAY, MAX_HEADWAY, LOAD_FACTOR
from src.route_path import RoutePath
from src.repository import LAST_COMBI_DATA


def persist_telemetry(session: Session, snapshots: list[dict]) -> None:
    for s in snapshots:
        telemetry = Telemetry(
            id_combi=s["id_combi"],
            location=to_wkt(Point(s["lng"], s["lat"])),
            passengers=s["passengers"],
            heading=s["heading"]
        )
        session.add(telemetry)

def orchestrador(session: Session, combi_list: list[Combi], route_path: RoutePath) -> None:
    snapshots = []
    for combi in combi_list:
        combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)
        combi.inject_chaos()
        snapshots.append(combi.snapshot())
    persist_telemetry(session, snapshots)


def insert_workday_log(session: Session) -> None:
    utc_today = datetime.now(timezone.utc).date()

    insert_stmt = (
        insert(WorkDay).from_select(
            ['id_combi','id_route','fecha'],
            select(CombiModel.id, literal(DEFAULT_ROUTE_ID), literal(utc_today))
        )
        .on_conflict_do_nothing(index_elements=["id_combi", "fecha"])
    )
    
    session.execute(insert_stmt)

def spawn_passengers(demand_params: dict,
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

def persist_passengers(session: Session, passengers: list[Passenger]) -> None:
    for passenger in passengers:
        p = Passengers(
            id = passenger.id,
            origin = to_wkt(Point(passenger.position[1], passenger.position[0])),
            destination = to_wkt(Point(passenger.destination[1], passenger.destination[0])),
            route_id = passenger.route_id,
            direction=passenger.direction
        )
        session.add(p)
        
def persist_passenger_events(session: Session, events: list[dict]) -> None:
    for e in events:
        event = PassengerEvent(
            id_passenger = e['id_passenger'],
            state = e['state'],
            id_combi = e['id_combi']
        )
        session.add(event)

def orchestrador_passengers(session: Session, combis: list[Combi], passengers: list[Passenger]) -> list[Passenger]:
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
    
    persist_passenger_events(session, events=events)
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

def load_waiting_passengers(session: Session) -> list[Passenger]:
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

def retrive_last_data(session: Session) -> list:
    return session.execute(text(LAST_COMBI_DATA)).fetchall()

def split_last_combi_data(rows: list) -> tuple[list, list]:
    at_base_rows = [r for r in rows if r.status == CombiState.AT_BASE.name]
    in_service_rows = [r for r in rows if r.status == CombiState.IN_SERVICE.name]    
    return at_base_rows, in_service_rows

def build_at_base(rows: list, route_path: RoutePath) -> list[Combi]:
    combis = []
    for r in rows:
        combi = Combi(
            id_combi=r.id_combi,
            position=route_path.position_at(0.0),
            route_id=r.id_route,
            route_path=route_path,
        )
        combis.append(combi)

    return combis


def build_in_service_combis(rows: list, route_path: RoutePath) -> list[Combi]:
    combis = []
    for r in rows:
        position = (r.lat, r.lng) if r.lat is not None else route_path.position_at(0.0)
        combi = Combi.from_snapshot(
            id_combi=r.id_combi,
            position=position,
            route_id=r.id_route,
            route_path=route_path,
            state=CombiState.IN_SERVICE
        )
        combis.append(combi)
    return combis


def main() -> None:
    route_path = RoutePath(waypoints=WAYPOINTS)

    with get_session() as session: 
        insert_workday_log(session)
       
        rows = retrive_last_data(session)
        at_base_rows, in_service_rows = split_last_combi_data(rows)
        combis_at_base = build_at_base(at_base_rows, route_path)
        persist_telemetry(session, [c.snapshot() for c in combis_at_base])
        combis_in_service = build_in_service_combis(in_service_rows, route_path)


        dispatcher = Dispatcher(
            id=DEFAULT_ROUTE_ID,
            route_id=DEFAULT_ROUTE_ID,
            combis=combis_at_base,
            min_headway=MIN_HEADWAY,
            max_headway=MAX_HEADWAY,
            load_factor=LOAD_FACTOR
        )

        passengers = load_waiting_passengers(session)
        session.commit()

    while True:
        get_location_outta_polygon()
        with get_session() as session:
            nueva = dispatcher.maybe_dispatch(datetime.now())
            if nueva is not None:
                combis_in_service.append(nueva)
                session.add(CombiEvent(
                                        id_combi=nueva.id_combi, 
                                        status=CombiState.IN_SERVICE))

            
            new_passengers = spawn_passengers(demand_params, route_id=DEFAULT_ROUTE_ID)
            persist_passengers(session, new_passengers)
            session.flush()
            spawn_events = [{'id_passenger': p.id, 'state': p.state, 'id_combi': None} for p in new_passengers]
            persist_passenger_events(session, spawn_events)
            passengers = passengers + new_passengers
            passengers = orchestrador_passengers(session, combis_in_service, passengers)

            orchestrador(session, combis_in_service, route_path)

            still_in_service = []
            for combi in combis_in_service:
                if combi.just_returned:
                    dispatcher.return_to_base(combi)
                    session.add(CombiEvent(
                        id_combi=combi.id_combi, 
                        status=CombiState.AT_BASE))
                else:
                    still_in_service.append(combi)    
            combis_in_service = still_in_service
            session.commit()
        time.sleep(TICK_SECONDS)

if __name__ == '__main__':
    main()