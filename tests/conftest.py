import pytest
from sqlmodel import create_engine, text
from models.schemas import Combi, WorkDay, Telemetry, Route, Deviations, Passengers, PassengerEvent, CombiEvent
from src.db import build_url_engine
from src.route_path import RoutePath
from scripts.seed_db import WAYPOINTS
from sqlmodel import Session, SQLModel

@pytest.fixture
def db_session():
    url_db = build_url_engine().set(database="rosetta_test")
    engine = create_engine(url_db)
    assert engine.url.database == "rosetta_test"
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))

    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    SQLModel.metadata.drop_all(engine)
    engine.dispose()

@pytest.fixture
def route_path() -> RoutePath:
    return RoutePath(waypoints=WAYPOINTS)