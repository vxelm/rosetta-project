from geopy.distance import geodesic
from models.enums import PassengerState
from src.combi import Combi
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

