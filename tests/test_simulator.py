import pytest
from src.simulator import Combi


WAYPOINTS_TEST = [
    (19.443969, -99.268095),
    (19.444047, -99.267432),
    (19.444096, -99.266964),
    (19.444169, -99.266540),
    (19.444490, -99.266575),
]


@pytest.fixture
def combi_inicio() -> Combi:
    """Combi instanciada en el primer waypoint, dirección +1."""
    combi = Combi(
        id_combi=1,
        position=WAYPOINTS_TEST[0],
        route_linestring=WAYPOINTS_TEST,
        route_polygon=[]
    )
    combi.direction = 1
    combi.current_index = 0
    return combi


@pytest.fixture
def combi_final() -> Combi:
    """Combi instanciada en el último waypoint, dirección +1 (está a punto de invertir)."""
    combi = Combi(
        id_combi=1,
        position=WAYPOINTS_TEST[-1],
        route_linestring=WAYPOINTS_TEST,
        route_polygon=[]
    )
    combi.direction = 1
    combi.current_index = len(WAYPOINTS_TEST) - 1
    return combi


def test_advance_no_sale_de_rango_en_extremo_final(combi_final: Combi) -> None:
    """
    Verifica que advance() no lanza IndexError al llegar al último waypoint.
    Después de avanzar, current_index debe seguir dentro de [0, len-1].
    """
    combi_final.advance()
    assert 0 <= combi_final.current_index <= len(WAYPOINTS_TEST) - 1
