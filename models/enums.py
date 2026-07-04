from enum import Enum


class PassengerState(Enum):
    WAITING = "waiting"
    ON_BOARD = "on_board"
    ARRIVED = "arrived"
