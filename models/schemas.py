from datetime import date, datetime, timezone

from sqlmodel import SQLModel, Field, Column, BigInteger
from typing import Any, Optional
from models.enums import PassengerState, CombiState

from geoalchemy2 import Geometry
from uuid import UUID, uuid4
from src.config import MAX_PASSENGER_CAPACITY

class Combi(SQLModel, table=True):
    id: int = Field(..., ge=0, primary_key=True)


class WorkDay(SQLModel, table=True):
    id_combi: int = Field(..., description="Unidad de transpote publico", primary_key=True, foreign_key="combi.id")
    id_route: int = Field(..., description="Id de la ruta a seguir en el dia por esa combi", foreign_key="route.id_route")
    fecha: date = Field(default_factory=lambda: datetime.now(timezone.utc).date(), primary_key=True)


class Telemetry(SQLModel, table=True):
    #  Optional[int] y default = None en una PK es pq primero se debe crear el objeto, pero se delega su llenado a la DB.
    id: Optional[int] = Field( 
        default = None,
        sa_column=Column(BigInteger(), primary_key=True)
    )
    id_combi: int = Field(..., description="Unidad de transpote publico", foreign_key="combi.id")
    location: Any = Field(
        sa_column=Column(Geometry('POINT', srid=4326))
    )
    passengers: int = Field(..., ge=0, le=MAX_PASSENGER_CAPACITY)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    heading: int = Field(..., ge=0, le=359, description="Compass sensor")


class Route(SQLModel, table=True):
    id_route: int = Field(..., description="", primary_key=True)
    polygon: Any = Field(
        sa_column=Column(Geometry('POLYGON', srid=4326))
    )


class Deviations(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, description="Id de la desviacion", primary_key=True)
    id_combi: int = Field(..., description="Unidad de transporte publico", foreign_key="combi.id")
    id_route: int = Field(..., description="Id de la ruta a seguir de esa combi", foreign_key="route.id_route")
    fecha: date = Field(default_factory=lambda: datetime.now(timezone.utc).date())
    location: Any = Field(
        sa_column=Column(Geometry('POINT', srid=4326))
    )
    id_telemetry: int = Field(foreign_key="telemetry.id")


class Passengers(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, description="ID del pasajero", primary_key=True)
    origin: Any = Field(
        sa_column=Column(Geometry('POINT', srid=4326))
    )
    destination: Any = Field(
        sa_column=Column(Geometry('POINT', srid=4326))
    )
    route_id: int = Field(..., description="Ruta que tomara", foreign_key="route.id_route")
    direction: int = Field(..., description="Direccion hacia la que va el pasajero")


class PassengerEvent(SQLModel, table=True):
    __tablename__ = "passenger_events"
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    id_passenger: UUID = Field(..., description="Llave foranea al ID del pasajero", foreign_key="passengers.id")
    state: PassengerState = Field(..., description="Estado resultante del evento: waiting/on_board/arrived")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    id_combi: int | None = Field(default=None, nullable=True, description="ID de la combi que lo recojio", foreign_key="combi.id")


class CombiEvent(SQLModel, table=True):
    __tablename__ = "combi_events"
    id: Optional[int] = Field(
        default=None,
        sa_column=Column(BigInteger, primary_key=True)
    )
    id_combi: int = Field(..., description="Id de la combi", foreign_key="combi.id")
    status: CombiState = Field(..., description="Estado resultante de la combi: IN_SERVICE/AT_BASE")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
