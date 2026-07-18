import pytest
from src.combi import Combi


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
        route_polygon=[],
        route_id=0
    )
    combi._direction = 1
    combi._current_index = 0
    return combi


@pytest.fixture
def combi_final() -> Combi:
    """Combi instanciada en el último waypoint, dirección +1 (está a punto de invertir)."""
    combi = Combi(
        id_combi=1,
        position=WAYPOINTS_TEST[-1],
        route_linestring=WAYPOINTS_TEST,
        route_polygon=[],
        route_id=0
    )
    combi._direction = 1
    combi._current_index = len(WAYPOINTS_TEST) - 1
    return combi


def test_advance_invierte_direccion_y_retrocede_al_llegar_al_final(combi_final: Combi) -> None:
    """
    Verifica que al estar en el último waypoint con dirección +1, advance()
    invierte la dirección a -1 y retrocede un índice de manera segura.
    """
    # 2. ACT
    combi_final.advance()

    # 3. ASSERT
    assert combi_final._direction == -1
    assert combi_final._current_index == len(WAYPOINTS_TEST) - 2  # Debería bajar de 4 a 3
    assert combi_final.position == WAYPOINTS_TEST[-2]  # Debería ser el penúltimo punto