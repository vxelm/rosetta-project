from enum import Enum


class PassengerState(Enum):
    WAITING = "waiting"
    ON_BOARD = "on_board"
    ARRIVED = "arrived"

class CombiState(Enum):
    IN_SERVICE = "in_service"
    AT_BASE = "at_base"