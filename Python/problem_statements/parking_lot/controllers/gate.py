from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

from ..enums import GateType, PaymentMode
from ..models.ticket import Ticket
from ..models.vehicle import Vehicle
from ..services.parking_service import ParkingService


class Gate(ABC):
    # A gate is the entry point (the "client"): it holds no logic of its own and
    # forwards every request to the ParkingService it was given.
    def __init__(self, gate_id: str, parking_service: ParkingService):
        self.id = gate_id
        self._parking_service = parking_service

    @abstractmethod
    def get_type(self) -> GateType:
        pass


class EntryGate(Gate):
    def get_type(self) -> GateType:
        return GateType.ENTRY

    # Returns the ticket, or None if the lot has no spot for this vehicle type.
    def park_vehicle(self, vehicle: Vehicle, entry_time: datetime) -> Optional[Ticket]:
        return self._parking_service.park_vehicle(vehicle, entry_time)


class ExitGate(Gate):
    def get_type(self) -> GateType:
        return GateType.EXIT

    # True if paid and the spot is freed, False if the payment failed.
    def unpark_vehicle(self, ticket: Ticket, exit_time: datetime, payment_mode: PaymentMode) -> bool:
        return self._parking_service.unpark_vehicle(ticket, exit_time, payment_mode)
