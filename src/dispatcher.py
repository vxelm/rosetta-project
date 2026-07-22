from collections import deque
from src.combi import Combi
from src.demand import demand
from src.config import MAX_ARRIVAL_RATE, TICK_SECONDS, MAX_PASSENGER_CAPACITY

class Dispatcher:

    def __init__(self, id: int, route_id: int, combis: list[Combi],
                 min_headway: float, max_headway: float, load_factor: float) -> None:
        self.id = id
        self.route_id = route_id
        self.base = deque(combis)          # la base como cola FIFO
        self.min_headway = min_headway
        self.max_headway = max_headway
        self.load_factor = load_factor

    def _current_headway(self, hour: int) -> float:
        ticks_per_hour = 3600 / TICK_SECONDS
        expected_passengers_per_hour = MAX_ARRIVAL_RATE * demand(hour) * ticks_per_hour
        departures_per_hour = expected_passengers_per_hour / (MAX_PASSENGER_CAPACITY * self.load_factor)

        if departures_per_hour == 0:
            return self.max_headway

        headway_calculated = 3600 / departures_per_hour
        headway = max(self.min_headway, min(self.max_headway, headway_calculated))
        return headway

    def try_dispatch(self, combi: Combi):   # stub — falta la lógica real, la vemos después
        combi.dispatch()
