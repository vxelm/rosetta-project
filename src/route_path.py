from shapely import intersects_xy, LineString
from geopy.distance import geodesic
from src.config import DEFAULT_SPEED_KM_PER_HOUR

class RoutePath:
    def __init__(self, waypoints: list[tuple[float, float]]):
        self._waypoints = waypoints
        self._accumulatives = []

    @staticmethod
    def _distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
        distance = geodesic(a, b).meters
        return distance


    def accumulative_distances(self, waypoints: list[tuple[float, float]]) -> None:
        d = 0.0
        for i, w in enumerate(waypoints):
            self._accumulatives.append(d)
            if i < len(waypoints)-1:
                d += self._distance_m(w, waypoints[i+1])


    def position_at(self, distance: float) -> tuple[float, float]:
        for i, length in enumerate(self._accumulatives):
            if len(self._accumulatives)-1 > i:
                if distance >= length and distance <= self._accumulatives[i+1]:
                    min_idx = i
                    max_idx = i+1
                    min_distance = self._accumulatives[min_idx]
                    max_distance = self._accumulatives[max_idx]
                    min_waypoint = self._waypoints[min_idx]
                    max_waypoint = self._waypoints[max_idx]

                    distance_from_min_waypoint = distance - min_distance
                    total_distance = max_distance - min_distance
                    segment_percentage = (100 * distance_from_min_waypoint)/(total_distance)

                    lat_grades_diff = max_waypoint[0] - min_waypoint[0]
                    lon_grades_diff = max_waypoint[1] - min_waypoint[1]

                    at_lat = ((segment_percentage*lat_grades_diff)/100) + self._waypoints[min_idx][0]
                    at_lon = (segment_percentage*lon_grades_diff)/100 + self._waypoints[min_idx][1]

                    return at_lat, at_lon
        raise RuntimeError(f"Distancia fuera de la polilinea de la ruta: {distance}")


    def distance_at(self, coordinates: tuple[float, float]) -> float:
        for i, coord in enumerate(self._waypoints):
            if len(self._waypoints)-1 > i:
                lat_between = (coord[0] >= coordinates[0] or coordinates[0] <= self._waypoints[i+1][0])
                lon_between = (coord[1] >= coordinates[1] or coordinates[1] <= self._waypoints[i+1][1])
                if lat_between and lon_between:
                    min_idx = i
                    min_coords = self._waypoints[min_idx]
                    distance_min_coords_to_coords = self._distance_m(min_coords, coordinates)
                    distance = self._accumulatives[min_idx] + distance_min_coords_to_coords
                    return distance
        raise RuntimeError(f"Coordenadas fuera de la polilinea de la ruta: {coordinates}")