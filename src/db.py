import os
from dotenv import load_dotenv

from contextlib import contextmanager
from typing import Any
from sqlmodel import create_engine, Session
from typing import Generator
from sqlalchemy import Engine
from sqlalchemy.engine import URL

load_dotenv()

def credentials_validation() -> None:
    required = ["POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_HOST", "POSTGRES_PORT"]
    missing = [var for var in required if var not in os.environ]
    if missing:
        raise RuntimeError(f"Variable de entorno faltante: {missing}")


engine = None

def build_url_engine() -> Any:
    credentials_validation()
    user = os.environ["POSTGRES_USER"]
    passwd = os.environ["POSTGRES_PASSWORD"]
    db = os.environ["POSTGRES_DB"]
    host = os.environ["POSTGRES_HOST"]
    port = os.environ["POSTGRES_PORT"]

    return URL.create(
        drivername="postgresql+psycopg2",
        username=user,
        password=passwd,
        host=host,
        port=int(port),
        database=db
    )

def get_engine() -> Engine:
    global engine
    if engine is not None:
        return engine

    engine = create_engine(build_url_engine())
    return engine

    
@contextmanager
def get_session() -> Generator[Session, None, None]:
    with Session(get_engine()) as session:
        yield session
