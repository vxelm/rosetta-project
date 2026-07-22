import os
from dotenv import load_dotenv

from contextlib import contextmanager
from sqlmodel import create_engine, Session
from typing import Generator
from sqlalchemy import Engine
from sqlalchemy.engine import URL

from config import ECHO_LOGGING_ENGINE

load_dotenv()

def credentials_validation() -> None:
    required = ["POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB", "POSTGRES_HOST", "POSTGRES_PORT"]
    missing = [var for var in required if var not in os.environ]
    if missing:
        raise RuntimeError(f"Variable de entorno faltante: {missing}")

def get_engine() -> Engine:
    credentials_validation()
    user = os.environ["POSTGRES_USER"]
    passwd = os.environ["POSTGRES_PASSWORD"]
    db = os.environ["POSTGRES_DB"]
    host = os.environ["POSTGRES_HOST"]
    port = os.environ["POSTGRES_PORT"]

    url_db = URL.create(
        drivername="postgresql+psycopg2",
        username=user,
        password=passwd,
        host=host,
        port=int(port),
        database=db
    )

    return create_engine(url=url_db)

engine = get_engine()
    
@contextmanager
def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
