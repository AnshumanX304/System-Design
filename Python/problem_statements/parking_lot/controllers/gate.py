
from abc import ABC,abstractmethod
from datetime import datetime
from typing import Optional
from Python.problem_statements.parking_lot.enums import GateType, PaymentMode
from Python.problem_statements.parking_lot.models.ticket import Ticket
from Python.problem_statements.parking_lot.models.vehicle import Vehicle
from Python.problem_statements.parking_lot.services.parking_lot import ParkingLot

class Gate(ABC):
    def __init__(self,id:str):
        self.id=id

    @abstractmethod
    def get_type(self)->GateType:
        pass


class EntryGate(Gate):


    def __init__(self,id):
        super().__init__(id)
    def get_type(self):
        return GateType.ENTRY

    # The gate doesn't park anything itself: it hands the vehicle to the one
    # ParkingLot (ParkingLot() always returns the same object).
    # Returns the ticket, or None if the lot has no spot for this vehicle type.
    def park_vehicle(self,vehicle:Vehicle,entry_time:datetime)->Optional[Ticket]:
        return ParkingLot().park_vehicle(vehicle, entry_time)

class ExitGate(Gate):


    def __init__(self,id):
        super().__init__(id)
    def get_type(self):
        return GateType.EXIT

    # True if paid and the spot is freed, False if the payment failed.
    def unpark_vehicle(self,ticket:Ticket,exit_time:datetime,payment_mode:PaymentMode)->bool:
        return ParkingLot().unpark_vehicle(ticket, exit_time, payment_mode)

    