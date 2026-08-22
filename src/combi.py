import random

from models.enums import CombiState
from src.config import MAX_PASSENGER_CAPACITY
from src.route_path import RoutePath


class Combi:
    BASE_WAYPOINT_INDEX = 0

    def __init__(self, id_combi: int, position: tuple[float, float], route_id: int, route_path: RoutePath):

        self.id_combi = id_combi
        self.passengers = 0
        self.position = position
        self.route_id = route_id
        self.heading = 0
        self._direction = 1
        self._completed_rounds = 0
        self._state = CombiState.AT_BASE
        self.odometer = route_path.meters_at(position)


    @property
    def state(self) -> CombiState:
        return self._state


    @staticmethod
    def get_speed_mts_p_sec(speed: float) -> float:
        return (speed*1000)/(3600)



    def advance(self, speed: float, route_path: RoutePath):
        speed_m = self.get_speed_mts_p_sec(speed) * self._direction
        self.odometer += speed_m

        beyond_start = (self.odometer < 0)
        beyond_end = (self.odometer > route_path.total_length_m)

        if beyond_start:
            self.odometer *= self._direction
            self._completed_rounds += 1
            self._direction *= -1

        elif beyond_end:
            self.odometer = route_path.total_length_m - (self.odometer - route_path.total_length_m)
            self._direction *= -1

        self.position = route_path.position_at(self.odometer)
        self.heading = route_path.heading_at(self.odometer, self._direction)



    def inject_route_deviation(self) -> None:
        lat_offset = random.uniform(-0.004504, 0.004504)
        long_offset = random.uniform(-0.004504, 0.004504)
        new_position = (self.position[0] + lat_offset, self.position[1] + long_offset)
        self.position = new_position


    def inject_chaos(self) -> None:
        chaos_p = random.random()
        if chaos_p < 0.01:
            self.inject_route_deviation()


    def has_capacity(self) -> bool:
        """Returns True if the combi has at least one available seat."""
        return self.passengers < MAX_PASSENGER_CAPACITY


    def board_passenger(self) -> None:
        """Increments self.passengers by 1."""
        self.passengers = min(self.passengers + 1, MAX_PASSENGER_CAPACITY)


    def alight_passenger(self) -> None:
        """Decrements self.passengers by 1."""
        self.passengers = max(0, self.passengers - 1)


    def snapshot(self) -> dict:
        """Returns the current state of the combi as dict"""
        return {
            "id_combi": self.id_combi,
            "lat": self.position[0],
            "lng": self.position[1],
            "passengers": self.passengers,
            "heading": self.heading,
        }


    def dispatch(self) -> None:
        if self._state is CombiState.AT_BASE:
            self._state = CombiState.IN_SERVICE
            self._direction = 1
            self._current_index = self.BASE_WAYPOINT_INDEX
        else:
            raise ValueError(f"No se puede despachar la combi {self.id_combi}: estado {self._state}")


    def arrive_at_base(self) -> None:
        if self._state is CombiState.IN_SERVICE:
            self._state = CombiState.AT_BASE
        else:
            raise ValueError(f"No puede entrar a la base la combi {self.id_combi}: estado {self._state}")


    def has_returned_to_base(self) -> bool:
        at_base = self._current_index == self.BASE_WAYPOINT_INDEX
        going_back = self._direction == -1
        in_service = self.state == CombiState.IN_SERVICE

        return at_base and going_back and in_service

