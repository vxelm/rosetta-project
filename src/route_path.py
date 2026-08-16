from geopy.distance import geodesic
from math import atan2, degrees, cos, radians

LATITUD_M = 110700
LONGITUDE_M_ECUADOR = 111320

class RoutePath:
    def __init__(self, waypoints: list[tuple[float, float]]):
        self._waypoints = waypoints
        avg_lat = sum(w[0] for w in self._waypoints) / len(self._waypoints)
        self._longitud_m = LONGITUDE_M_ECUADOR * cos(radians(avg_lat))
        self._accumulatives = self._build_cumulative()

    @staticmethod
    def _distance_m(a: tuple[float, float], b: tuple[float, float]) -> float:
        distance = geodesic(a, b).meters
        return distance


    def _build_cumulative(self) -> list[float]:
        accumulatives = []
        d = 0.0
        for idx, w in enumerate(self._waypoints):
            accumulatives.append(d)
            if idx < len(self._waypoints)-1:
                d += self._distance_m(w, self._waypoints[idx+1])
        return accumulatives


    def _segment_at(self, distance: float) -> tuple[int, int]:
        for idx, length in enumerate(self._accumulatives):
            if idx < len(self._waypoints)-1:
                min_length = length
                max_length = self._accumulatives[idx+1]

                if distance >= min_length and distance <= max_length:
                    min_idx = idx
                    max_idx = idx + 1

                    return min_idx, max_idx
        raise RuntimeError(f"Distancia fuera de la polilinea de la ruta: {distance}")


    @property
    def total_length_m(self) -> float:
        return self._accumulatives[-1]


    def position_at(self, distance: float) -> tuple[float, float]:
        min_idx, max_idx = self._segment_at(distance)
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


    def meters_at(self, coordinates: tuple[float, float]) -> float:
        for idx, coord in enumerate(self._waypoints):
            if len(self._waypoints)-1 > idx:
                lat_between = (coord[0] >= coordinates[0] or coordinates[0] <= self._waypoints[idx+1][0])
                lon_between = (coord[1] >= coordinates[1] or coordinates[1] <= self._waypoints[idx+1][1])
                if lat_between and lon_between:
                    min_idx = idx
                    min_coords = self._waypoints[min_idx]
                    distance_min_coords_to_coords = self._distance_m(min_coords, coordinates)
                    distance = self._accumulatives[min_idx] + distance_min_coords_to_coords
                    return distance
        raise RuntimeError(f"Coordenadas fuera de la polilinea de la ruta: {coordinates}")


    def heading_at(self, distance: float, direction: int) -> float:
        min_idx, max_idx = self._segment_at(distance)
        a = self._waypoints[min_idx]
        b = self._waypoints[max_idx]

        a_point_meters = a[0] * LATITUD_M, a[1] * self._longitud_m
        b_point_meters = b[0] * LATITUD_M, b[1] * self._longitud_m

        if direction == 1:
            dy = b_point_meters[0] - a_point_meters[0]
            dx = b_point_meters[1] - a_point_meters[1]

        else:
            dy = a_point_meters[0] - b_point_meters[0]
            dx = a_point_meters[1] - b_point_meters[1]

        return degrees(atan2(dx, dy)) % 360

        