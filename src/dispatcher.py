from collections import deque
from datetime import datetime, time
from src.combi import Combi
from src.demand import demand
from src.config import MAX_ARRIVAL_RATE, TICK_SECONDS, MAX_PASSENGER_CAPACITY, OPERATION_BEGING_TIME

class Dispatcher:

    def __init__(self, id: int, route_id: int, combis: list[Combi],
                 min_headway: float, max_headway: float, load_factor: float) -> None:
        self.id = id
        self.route_id = route_id
        self.base = deque(combis)          # la base como cola FIFO
        self.min_headway = min_headway
        self.max_headway = max_headway
        self.load_factor = load_factor
        self._last_dispatch_at: datetime | None = None

    def current_headway(self, hour: int) -> float:
        ticks_per_hour = 3600 / TICK_SECONDS
        expected_passengers_per_hour = MAX_ARRIVAL_RATE * demand(hour) * ticks_per_hour
        departures_per_hour = expected_passengers_per_hour / (MAX_PASSENGER_CAPACITY * self.load_factor)

        if departures_per_hour == 0:
            return self.max_headway

        headway_calculated = 3600 / departures_per_hour
        headway = max(self.min_headway, min(self.max_headway, headway_calculated))
        return headway

    def dispatch_combi(self) -> Combi | None:
        if self.base:
            combi = self.base.popleft()
            combi.dispatch()
            return combi

    def return_to_base(self, combi: Combi) -> None:
        if combi.just_returned:
            combi.arrive_at_base()
            combi.just_returned = False
            self.base.append(combi)

    def maybe_dispatch(self, now: datetime) -> Combi | None:
        hour = now.hour + now.minute / 60
        if hour < OPERATION_BEGING_TIME:
            return None
        
        headway = self.current_headway(hour=hour)
        if self._last_dispatch_at is not None and (now - self._last_dispatch_at).total_seconds() < headway:
            return None

        combi = self.dispatch_combi()
        if combi is not None:
            self._last_dispatch_at = now
        return combi