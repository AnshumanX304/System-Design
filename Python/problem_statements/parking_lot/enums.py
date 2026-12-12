from enum import Enum


class VehicleType(Enum):
    CAR = "Car"
    BIKE = "Bike"
    BUS = "Bus"


class PaymentStatus(Enum):
    PENDING = "pending"
    COMPLETE = "complete"

class PaymentMode(Enum):
    CASH="cash"
    CARD="card"

class GateType(Enum):
    ENTRY="entry"
    EXIT="exit"