import pytest

from models.enums import CombiState
from src.combi import Combi
from src.config import DEFAULT_SPEED_KM_PER_HOUR
from src.route_path import RoutePath


WAYPOINTS = [
    (19.4326, -99.1332),
    (19.4330, -99.1330),
    (19.4335, -99.1325),
    (19.4340, -99.1320),
]

SPEED_M_P_S = (DEFAULT_SPEED_KM_PER_HOUR * 1000) / 3600


@pytest.fixture
def route_path() -> RoutePath:
    return RoutePath(waypoints=WAYPOINTS)


@pytest.fixture
def combi(route_path: RoutePath) -> Combi:
    return Combi(
        id_combi=1,
        position=WAYPOINTS[0],
        route_id=1,
        route_path=route_path,
    )


def test_advance_forward_increments_odometer_by_speed_m_p_s(combi, route_path):
    combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    assert combi.odometer == pytest.approx(SPEED_M_P_S)
    assert combi._direction == 1


def test_advance_accumulates_odometer_across_multiple_ticks(combi, route_path):
    for _ in range(3):
        combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    assert combi.odometer == pytest.approx(SPEED_M_P_S * 3)


def test_advance_updates_position_from_route_path(combi, route_path):
    combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    expected_position = route_path.position_at(combi.odometer)

    assert combi.position == expected_position


def test_advance_beyond_end_bounces_back_and_flips_direction(combi, route_path):
    route_leght_m = route_path.total_length_m
    combi.odometer = route_leght_m - 1.0

    combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    assert combi._direction == -1
    assert combi.odometer == pytest.approx(route_leght_m + 1.0 - SPEED_M_P_S)
    # Debe rebotar cerca del final de la ruta, no teletransportarse al inicio.
    assert combi.odometer == pytest.approx(route_leght_m, abs=SPEED_M_P_S)
    assert 0 <= combi.odometer <= route_leght_m


def test_advance_beyond_start_wraps_flips_direction_and_completes_round(combi, route_path):
    combi._direction = -1
    combi.odometer = 1.0

    combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    assert combi._direction == 1
    assert combi._completed_rounds == 1
    assert combi.odometer == pytest.approx(SPEED_M_P_S - 1.0)


def test_advance_odometer_stays_within_route_bounds(combi, route_path):
    for _ in range(50):
        combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)
        assert 0 <= combi.odometer <= route_path.total_length_m


def test_advance_two_combis_spawned_apart_do_not_overlap(route_path):
    combi_a = Combi(id_combi=1, position=route_path.position_at(20.0), route_id=1, route_path=route_path)
    combi_b = Combi(id_combi=2, position=route_path.position_at(150.0), route_id=1, route_path=route_path)

    combi_a.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)
    combi_b.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    assert combi_a.position != combi_b.position


def test_advance_does_not_change_combi_state(combi, route_path):
    combi.advance(speed=DEFAULT_SPEED_KM_PER_HOUR, route_path=route_path)

    assert combi.state == CombiState.AT_BASE
