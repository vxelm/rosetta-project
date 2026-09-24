from sqlmodel import SQLModel

# Importar modelos para registrarlos en SQLModel.metadata
from models.schemas import Combi, WorkDay, Telemetry, Route, Deviations, Passengers, PassengerEvent, CombiEvent

from src.db import get_engine

def main() -> None:
    SQLModel.metadata.create_all(get_engine())

if __name__ == '__main__':
    main()