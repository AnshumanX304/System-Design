from typing import Dict, List, Optional

from ..models.parking_floor import ParkingFloor


class FloorRepo:
    """Stores the lot's floors in memory, keyed by floor id."""

    def __init__(self):
        # A dict keeps insertion order, so floors are searched in the order added.
        self._floors: Dict[str, ParkingFloor] = {}

    def add(self, floor: ParkingFloor) -> None:
        if floor.floor_id in self._floors:
            raise ValueError(f"Floor {floor.floor_id} already exists")
        self._floors[floor.floor_id] = floor

    def get(self, floor_id: str) -> Optional[ParkingFloor]:
        return self._floors.get(floor_id)

    def get_all(self) -> List[ParkingFloor]:
        return list(self._floors.values())
