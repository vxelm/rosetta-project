import random
import math
from geopy.distance import geodesic
from models.enums import PassengerState, CombiState
from uuid import UUID, uuid4


class Passenger:
    # Provisional: tolerancia GPS, recalibrar.
    PICKUP_RADIUS_METERS: float = 80.0
    DROPOFF_RADIUS_METERS: float = 20.0

    def __init__(self,
                 origin: tuple[float, float],
                 destination: tuple[float, float],
                 route_id: int,
                 direction: int,
                 id: UUID | None = None):
        self.id: UUID = id or uuid4()
        self.position  = origin
        self.destination = destination
        self.route_id = route_id
        self.state = PassengerState.WAITING
        self.combi = None
        self.direction = direction
        
    def is_near(self, combi: "Combi") -> bool:
        distance = geodesic(self.position, combi.position).meters
        return (distance < self.PICKUP_RADIUS_METERS)

    def board(self, combi: "Combi") -> bool:
        is_waiting = self.state == PassengerState.WAITING
        same_route = self.route_id == combi.route_id

        if is_waiting and same_route and combi.has_capacity():

            if self.direction == combi._direction:
                self.state = PassengerState.ON_BOARD
                combi.board_passenger()
                self.combi = combi
                return True
        return False


    def has_arrived(self) -> bool:
        distance = geodesic(self.destination, self.combi.position).meters
        return distance < self.DROPOFF_RADIUS_METERS
    

    def alight(self) -> bool:
        is_onboard = self.state == PassengerState.ON_BOARD
        if is_onboard and self.has_arrived():
            self.state = PassengerState.ARRIVED
            self.combi.alight_passenger()
            return True
        return False

    def snapshot(self) -> dict:
        return {
            "id_passenger": self.id,
            "state": self.state.value,
            "lat": self.position[0],
            "lng": self.position[1]
        }


class Combi:
    MAX_PASSENGER_CAPACITY = 19
    BASE_WAYPOINT_INDEX = 0

    def __init__(self, id_combi: int, position: tuple[float, float], route_linestring: list[tuple[float, float]], 
                 route_polygon: list[tuple[float, float]], route_id: int):
        
        self.id_combi = id_combi
        self.passengers = 0
        self.position = position
        self.route_linestring = route_linestring
        self.route_polygon = route_polygon
        self.route_id = route_id
        self._direction = 1
        self._current_index = route_linestring.index(position)
        self.heading = 0
        self._completed_rounds = 0
        self._state = CombiState.AT_BASE

    @property
    def state(self) -> CombiState:
        return self._state
    
    def advance(self) -> None:
        """ Devuelve la siguiente posicion de la combi"""
        at_end = (self._current_index == len(self.route_linestring) -1)
        at_start = (self._current_index == 0)

        if (at_end and self._direction == 1) or (at_start and self._direction == -1):
            self._direction *= -1
            next_index = self._current_index
        else:
            next_index = self._current_index + self._direction
        n_position = self.route_linestring[next_index]
        self.position = n_position
        self._current_index = next_index

        self._calculate_heading()

        if self._current_index == self.BASE_WAYPOINT_INDEX and self._direction == -1:
            self._completed_rounds += 1

    def _calculate_heading(self) -> None:
        """Calcula el heading en grados (0-360) basado en el waypoint actual y el siguiente
        en la dirección de movimiento. No recalcula en los extremos de la ruta para evitar
        IndexError — conserva el último heading válido."""
        at_extreme = self._current_index == 0 or self._current_index == len(self.route_linestring) - 1
        if at_extreme:
            return

        dy = self.route_linestring[self._current_index][0] - self.route_linestring[self._current_index + self._direction][0]
        dx = self.route_linestring[self._current_index][1] - self.route_linestring[self._current_index + self._direction][1]
        self.heading = int(math.degrees(math.atan2(dy, dx)) % 360)
        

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
        return self.passengers < self.MAX_PASSENGER_CAPACITY

    def board_passenger(self) -> None:
        """Increments self.passengers by 1."""
        self.passengers = min(self.passengers + 1, self.MAX_PASSENGER_CAPACITY)

    def alight_passenger(self) -> None:
        """Decrements self.passengers by 1."""
        self.passengers = max(0, self.passengers - 1)

    def snapshot(self) -> dict:
        """Devuelve el estado actual de la combi como dict"""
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
