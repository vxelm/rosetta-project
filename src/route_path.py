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
        for i, l in enumerate(self._accumulatives):
            if len(self._accumulatives)-1 > i:
                if distance >= l and distance <= self._accumulatives[i+1]:
                    min_idx = i
                    max_idx = i+1
                    return min_idx, max_idx
        raise RuntimeError(f"Distancia fuera de la polilinea de la ruta: {distance}")


