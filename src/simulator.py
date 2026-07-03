import random
import math
from enum import Enum
from geopy.distance import geodesic


class PassengerState(Enum):
    WAITING = "waiting"
    ON_BOARD = "on_board"
    ARRIVED = "arrived"

class Passenger:
    # Provisional: tolerancia GPS, recalibrar.
    PICKUP_RADIUS_METERS: float = 80.0
    DROPOFF_RADIUS_METERS: float = 20.0
    _id_counter = 0

    def __init__(self,
                 origin: tuple[float, float],
                 destination: tuple[float, float],
                 route_id: int):
        self.id = Passenger._id_counter
        self.position = origin
        self.destination = destination
        self.route_id = route_id
        self.state = PassengerState.WAITING
        
        Passenger._id_counter += 1

    def is_near(self, combi: "Combi") -> bool:
        distance = geodesic(self.position, combi.position).meters
        return (distance < self.PICKUP_RADIUS_METERS)

    def board(self, combi: "Combi") -> None:
        is_waiting = self.state == PassengerState.WAITING
        same_route = self.route_id == combi.route_id

        if is_waiting and same_route and combi.has_capacity():

            passenger_index = combi.route_linestring.index(self.position)
            destination_index = combi.route_linestring.index(self.destination)

            passenger_direction = destination_index - passenger_index

            if (passenger_direction * combi._direction) > 0:
                self.state = PassengerState.ON_BOARD
                combi.board_passenger()


    def has_arrived(self, combi: "Combi") -> bool:
        distance = geodesic(self.destination, combi.position).meters
        return distance < self.DROPOFF_RADIUS_METERS
    

    def alight(self, combi: "Combi") -> None:
        is_onboard = self.state == PassengerState.ON_BOARD
        if is_onboard and self.has_arrived(combi):
            self.state = PassengerState.ARRIVED
            combi.alight_passenger()

    def snapshot(self) -> dict:
        return {
            "id_passenger": self.id,
            "state": self.state.value,
            "lat": self.position[0],
            "lng": self.position[1]
        }

class Combi:
    MAX_PASSENGER_CAPACITY = 19

    def __init__(self, 
                 id_combi: int, 
                 position: tuple[float, float], 
                 route_linestring: list[tuple[float, float]], 
                 route_polygon: list[tuple[float, float]],
                 route_id: int):
        
        self.id_combi = id_combi
        self.passengers = random.randint(0, self.MAX_PASSENGER_CAPACITY)
        self.position = position
        self.route_linestring = route_linestring
        self.route_polygon = route_polygon
        self.route_id = route_id
        self._direction = random.choice([-1,1])
        self._current_index = route_linestring.index(position)
        self.heading = 0

    def advance(self) -> None:
        """
        Devuelve la siguiente posicion de la combi
        
        1. Si el indice actual es la ultima posicion en la ruta o esta en la primera posicion y la direccion es negativa:
            direction *= -1
        2. Calcula la siguiente posicion
        3. Actualiza self.position y self.current_index
        """
        at_end = (self._current_index == len(self.route_linestring) -1)
        at_start = (self._current_index == 0)

        if (at_end and self._direction == 1) or (at_start and self._direction == -1):
            self._direction *= -1

        next_index = self._current_index + self._direction
        n_position = self.route_linestring[next_index]
        self.position = n_position
        self._current_index = next_index

        self._calculate_heading()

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

    def inject_passenger_change(self) -> None:
        """
        Simula un cambio aleatorio en el número de pasajeros de la unidad.

        Restricciones de negocio:
        - El total nunca puede ser menor a 0 (no pueden bajar más de los que hay).
        - El total nunca puede superar 19 (capacidad máxima de la unidad).

        Lógica esperada:
        1. Generar un delta aleatorio (positivo = suben pasajeros, negativo = bajan).
        2. Calcular el nuevo total: self.passengers + delta.
        3. Aplicar las restricciones de negocio antes de actualizar self.passengers.
        4. Actualizar self.passengers con el valor válido.

        # PISTA: Considera usar la función built-in max() y min() para clampear el valor
        #        sin necesidad de múltiples if/else.
        """
        current_passengers = self.passengers
        delta = random.randint(-19, 19)
        self.passengers = max(0, min(self.MAX_PASSENGER_CAPACITY, current_passengers + delta))            


    def inject_route_deviation(self) -> None:
        lat_offset = random.uniform(-0.004504, 0.004504)
        long_offset = random.uniform(-0.004504, 0.004504)
        new_position = (self.position[0] + lat_offset, self.position[1] + long_offset)
        self.position = new_position

    def inject_chaos(self) -> None:
        chaos_p = random.random()
        if chaos_p < 0.01:
            self.inject_route_deviation()

        passengers_p = random.random()
        if passengers_p < 0.90:
            self.inject_passenger_change()

    def has_capacity(self) -> bool:
        """
        Returns True if the combi has at least one available seat.

        # PISTA: Compara self.passengers contra la capacidad máxima (19).
        """
        return self.passengers < self.MAX_PASSENGER_CAPACITY

    def board_passenger(self) -> None:
        """
        Increments self.passengers by 1.

        Constraint: cannot exceed 19.
        # PISTA: Usa clamping con min().
        """
        self.passengers = min(self.passengers + 1, self.MAX_PASSENGER_CAPACITY)

    def alight_passenger(self) -> None:
        """
        Decrements self.passengers by 1.

        Constraint: cannot go below 0.
        # PISTA: Usa clamping con max().
        """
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