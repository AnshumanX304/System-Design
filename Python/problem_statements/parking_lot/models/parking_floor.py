from typing import List, Optional

from ..enums import VehicleType
from .parking_spot import ParkingSpot

class ParkingFloor:
    def __init__(self, floor_id: str, spots: List[ParkingSpot]):
        self.floor_id = floor_id
        self.spots = spots

    def find_available_spot(self, vehicle_type: VehicleType) -> Optional[ParkingSpot]:
        for spot in self.spots:
            if spot.is_available_for(vehicle_type):
                return spot
        return None

    def get_spot(self,spot_id:str)->Optional[ParkingSpot]:
        for spot in self.spots:
            if spot.spot_id==spot_id:
                return spot
        return None