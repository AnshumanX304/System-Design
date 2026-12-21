import threading
from datetime import datetime
from typing import Optional
from uuid import uuid4

from ..enums import PaymentMode, PaymentStatus
from ..models.parking_floor import ParkingFloor
from ..models.parking_spot import ParkingSpot
from ..models.ticket import Ticket
from ..models.vehicle import Vehicle
from ..repos.floor_repo import FloorRepo
from ..repos.ticket_repo import TicketRepo
from ..strategies.pricing_strategy import PricingStrategy
from .payment_service import PaymentService


class ParkingService:
    """Parks and unparks vehicles. The data lives in the repos, the logic lives here."""

    def __init__(
        self,
        floor_repo: FloorRepo,
        ticket_repo: TicketRepo,
        payment_service: PaymentService,
        pricing_strategy: PricingStrategy,
    ):
        # Everything is passed in (dependency injection), so nothing can be
        # missing at exit time, and tests can pass in fakes.
        self._floor_repo = floor_repo
        self._ticket_repo = ticket_repo
        self._payment_service = payment_service

        # Calculates the fee at exit. Typed as the PricingStrategy
        # interface, not TimeBasedStrategy/EventBasedStrategy, so any
        # strategy can be plugged in or swapped later (Strategy pattern).
        self._pricing_strategy = pricing_strategy

        # Guards the spots and the ticket repo. Parking and unparking each
        # run as one step, so two gates can't get the same free spot, and
        # the same ticket can't be used to exit twice.
        self._lock = threading.Lock()

    def add_floor(self, floor: ParkingFloor) -> None:
        with self._lock:
            self._floor_repo.add(floor)

    def set_pricing_strategy(self, pricing_strategy: PricingStrategy) -> None:
        self._pricing_strategy = pricing_strategy

    def park_vehicle(self, vehicle: Vehicle, entry_time: datetime) -> Optional[Ticket]:
        with self._lock:
            for floor in self._floor_repo.get_all():
                spot = floor.find_available_spot(vehicle.vehicle_type)
                if spot is not None and spot.try_occupy(vehicle):
                    ticket = Ticket(
                        ticket_id=uuid4(),
                        entry_time=entry_time,
                        floor_id=floor.floor_id,
                        spot_id=spot.spot_id,
                        vehicle=vehicle,
                    )
                    self._ticket_repo.add(ticket)
                    return ticket
        return None

    def unpark_vehicle(
        self, ticket: Ticket, exit_time: datetime, payment_mode: PaymentMode
    ) -> bool:
        with self._lock:
            if self._ticket_repo.get(ticket.ticket_id) is None:
                raise ValueError("Ticket is not active: unknown, or already used")

            spot = self._find_spot(ticket.floor_id, ticket.spot_id)

            fee = self._pricing_strategy.calculate_fees(
                ticket.vehicle.vehicle_type, ticket.entry_time, exit_time
            )
            if not self._payment_service.make_payment(fee, payment_mode):
                return False

            ticket.payment_status = PaymentStatus.COMPLETE
            spot.vacate()
            self._ticket_repo.remove(ticket.ticket_id)
            return True

    def _find_spot(self, floor_id: str, spot_id: str) -> ParkingSpot:
        floor = self._floor_repo.get(floor_id)
        spot = floor.get_spot(spot_id) if floor is not None else None
        if spot is None:
            raise ValueError(f"Spot {spot_id} on floor {floor_id} not found")
        return spot
