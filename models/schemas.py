from datetime import date, datetime

from sqlmodel import SQLModel, Field, Column
from typing import Any

from geoalchemy2 import Geometry
from uuid import UUID, uuid4

class Combis(SQLModel, table=True):
    id: int = Field(..., gt=0, primary_key=True)


class WorkDay(SQLModel, table=True):
    id_combi: int = Field(..., description="Unidad de transpote publico", primary_key=True, foreign_key="combis.id")
    id_route: int = Field(..., description="Id de la ruta a seguir en el dia por esa combi", foreign_key="routes.id_route")
    fecha: date = Field(default_factory=date.today, primary_key=True)


class Telemetry(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    id_combi: int = Field(..., description="Unidad de transpote publico", foreign_key="combis.id")
    location: Any = Field(
        sa_column=Column(Geometry('POINT', srid=4326))
    )
    passengers: int = Field(..., ge=0, le=19)
    timestamp: datetime = Field(default_factory=datetime.now)


class Routes(SQLModel, table=True):
    id_route: int = Field(..., description="", primary_key=True)
    polygon: Any = Field(
        sa_column=Column(Geometry('POLYGON', srid=4326))
    )
