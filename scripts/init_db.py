from sqlmodel import SQLModel

# Importar modelos para registrarlos en SQLModel.metadata
from models.schemas import Combi, WorkDay, Telemetry, Route, Deviations, Passengers, PassengerEvent

from src.db import engine

def main() -> None:
    SQLModel.metadata.create_all(engine)

if __name__ == '__main__':
    main()