import pytest

from src.route_path import RoutePath

def test_total_length_m(route_path):
    assert route_path.total_length_m == pytest.approx(7384, abs=1)

def test_initial_position_at(route_path):
    assert route_path.position_at(distance=0.0) == pytest.approx((19.443969, -99.268095))

def test_position_at(route_path):
    assert route_path.position_at(distance=2410.3312482277934) == pytest.approx((19.447821, -99.248466))

def test_position_at_total_length(route_path):
    assert route_path.position_at(distance=7384.677186712171) == pytest.approx((19.457604, -99.215896))

def test_position_at_invalid_length(route_path):
    with pytest.raises(RuntimeError):
        route_path.position_at(distance=10000)

def test_meters_at(route_path):
    coordinates = (19.447821, -99.248466)
    assert route_path.meters_at(coordinates) == pytest.approx(2410, abs=1)

def test_meters_at_invalid_point(route_path):
    invalid_coordinates = (19.447821, 99.248466)
    with pytest.raises(RuntimeError):
        route_path.meters_at(invalid_coordinates)

def test_meters_and_position_at(route_path):
    distance_m = 50
    position = route_path.position_at(distance_m)
    meters = route_path.meters_at(position)
    assert meters == pytest.approx(distance_m)

def test_total_length_m_one_degree_at_equator():
    route = RoutePath(waypoints=[(0, 0), (0, 1)])
    assert route.total_length_m == pytest.approx(111319, abs=1)

def test_total_length_m_one_degree_at_pole():
    route = RoutePath(waypoints=[(89,0), (90,0)])
    assert route.total_length_m == pytest.approx(111694, abs=1)