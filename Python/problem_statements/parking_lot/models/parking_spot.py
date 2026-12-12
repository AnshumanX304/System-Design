from typing import Optional

from ..enums import VehicleType
from .vehicle import Vehicle


class ParkingSpot:
    def __init__(self, spot_id: str, allowed_type: VehicleType):
        self.spot_id = spot_id
        self.allowed_type = allowed_type
        self.vehicle: Optional[Vehicle] = None

    def is_occupied(self) -> bool:
        return self.vehicle is not None

    def is_available_for(self, vehicle_type: VehicleType) -> bool:
        return not self.is_occupied() and vehicle_type == self.allowed_type

    def try_occupy(self, vehicle: Vehicle) -> bool:
        if not self.is_available_for(vehicle.vehicle_type):
            return False
        self.vehicle = vehicle
        return True

    def vacate(self) -> None:
        self.vehicle = None
