from __future__ import annotations

import threading
from datetime import datetime
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from Python.problem_statements.parking_lot.controllers.gate import EntryGate, ExitGate

from Python.problem_statements.parking_lot.enums import PaymentMode, PaymentStatus
from Python.problem_statements.parking_lot.models.parking_floor import ParkingFloor
from Python.problem_statements.parking_lot.models.parking_spot import ParkingSpot
from Python.problem_statements.parking_lot.models.ticket import Ticket
from Python.problem_statements.parking_lot.models.vehicle import Vehicle
from Python.problem_statements.parking_lot.services.payment_processor import PaymentProcessor
from Python.problem_statements.parking_lot.strategies.pricing_strategy import PricingStrategy
from uuid import UUID, uuid4

class ParkingLot:

    _INSTANCE: Optional["ParkingLot"] = None
    _LOCK = threading.Lock()
    _initialized: bool = False

    def __new__(cls) -> "ParkingLot":
        # __new__ is responsible for creating and returning an object.
        # It receives cls (the class itself), because the object doesn't exist yet.
        # super().__new__(cls) actually creates a new ParkingLot object.

        if cls._INSTANCE is None:
            with cls._LOCK:
                # Double-check to prevent multiple threads creating instances.
                if cls._INSTANCE is None:
                    cls._INSTANCE = super().__new__(cls)

        # Return the existing object if already created.
        return cls._INSTANCE

    def __init__(self):
        # __init__ receives the object returned by __new__ as self.
        # It initializes the object's instance variables.

        if self._initialized:
            return

        with ParkingLot._LOCK:

            # Ensure initialization happens only once.
            if self._initialized:
                return

            self.parking_floors: list[ParkingFloor] = []
            self.active_tickets: dict[UUID, Ticket] = {}
            self.entry_gate: Optional[EntryGate] = None
            self.exit_gate: Optional[ExitGate] = None
            self.payment_processor = None

            # Calculates the fee at exit. Typed as the PricingStrategy
            # interface, not TimeBasedStrategy/EventBasedStrategy, so any
            # strategy can be plugged in or swapped later (Strategy pattern).
            # None until one is set.
            self.pricing_strategy: Optional[PricingStrategy] = None

            # Guards the spots and active_tickets. Parking and unparking each
            # run as one step, so two gates can't get the same free spot, and
            # the same ticket can't be used to exit twice.
            self._spots_lock = threading.Lock()

            self._initialized = True

    def add_floor(self,floor:ParkingFloor):
        self.parking_floors.append(floor)

    def set_pricing_strategy(self,pricing_strategy:PricingStrategy):
        self.pricing_strategy=pricing_strategy

    def set_payment_processor(self,payment_processor:PaymentProcessor):
        self.payment_processor=payment_processor

    def set_gates(self,entry_gate:EntryGate,exit_gate:ExitGate):
        self.entry_gate=entry_gate
        self.exit_gate=exit_gate

    def park_vehicle(self, vehicle: Vehicle, entry_time: datetime) -> Optional[Ticket]:
        with self._spots_lock:
            for floor in self.parking_floors:
                spot = floor.find_available_spot(vehicle.vehicle_type)
                if spot is not None and spot.try_occupy(vehicle):
                    ticket = Ticket(
                        ticket_id=uuid4(),
                        entry_time=entry_time,
                        floor_id=floor.floor_id,
                        spot_id=spot.spot_id,
                        vehicle=vehicle,
                    )
                    self.active_tickets[ticket.ticket_id] = ticket
                    return ticket
        return None

    def unpark_vehicle(
        self, ticket: Ticket, exit_time: datetime, payment_mode: PaymentMode
    ) -> bool:
        if self.pricing_strategy is None or self.payment_processor is None:
            raise RuntimeError("Set the pricing strategy and payment processor first")

        with self._spots_lock:
            if ticket.ticket_id not in self.active_tickets:
                raise ValueError("Ticket is not active: unknown, or already used")

            spot = self._find_spot(ticket.floor_id, ticket.spot_id)

            fee = self.pricing_strategy.calculate_fees(
                ticket.vehicle.vehicle_type, ticket.entry_time, exit_time
            )
            if not self.payment_processor.make_payment(fee, payment_mode):
                return False

            ticket.payment_status = PaymentStatus.COMPLETE
            spot.vacate()
            del self.active_tickets[ticket.ticket_id]
            return True

    def _find_spot(self, floor_id: str, spot_id: str) -> ParkingSpot:
        for floor in self.parking_floors:
            if floor.floor_id == floor_id:
                spot = floor.get_spot(spot_id)
                if spot is not None:
                    return spot
        raise ValueError(f"Spot {spot_id} on floor {floor_id} not found")


    
# Object creation order:
# 1. ParkingLot() calls __new__(cls).
# 2. __new__ creates an object (if one doesn't exist) and returns it.
# 3. Python passes that returned object to __init__(self).
# 4. __init__ initializes its instance variables (only once).
# 5. The initialized object is assigned to the variable.
