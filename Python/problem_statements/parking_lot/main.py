"""Parking lot demo: sets up the lot, then parks and unparks a few vehicles.

Run from the repo root (System-Design/):
    python3 -m Python.problem_statements.parking_lot.main
"""
from datetime import datetime, timedelta
from typing import Optional

from Python.problem_statements.parking_lot.controllers.gate import EntryGate, ExitGate
from Python.problem_statements.parking_lot.enums import PaymentMode, VehicleType
from Python.problem_statements.parking_lot.models.parking_floor import ParkingFloor
from Python.problem_statements.parking_lot.models.parking_spot import ParkingSpot
from Python.problem_statements.parking_lot.models.ticket import Ticket
from Python.problem_statements.parking_lot.models.vehicle import Bike, Bus, Car, Vehicle
from Python.problem_statements.parking_lot.repos.floor_repo import FloorRepo
from Python.problem_statements.parking_lot.repos.ticket_repo import TicketRepo
from Python.problem_statements.parking_lot.services.parking_service import ParkingService
from Python.problem_statements.parking_lot.services.payment_service import PaymentService
from Python.problem_statements.parking_lot.strategies.payment_strategy import CardPayment, CashPayment
from Python.problem_statements.parking_lot.strategies.pricing_strategy import (
    EventBasedStrategy,
    TimeBasedStrategy,
)


def set_up_lot() -> tuple[ParkingService, EntryGate, ExitGate]:
    # Wiring: build each object once and pass it to the ones that need it.
    # Repos -> services -> gates (the entry points).
    payment_service = PaymentService({
        PaymentMode.CASH: CashPayment(),
        PaymentMode.CARD: CardPayment(),
    })
    parking_service = ParkingService(
        floor_repo=FloorRepo(),
        ticket_repo=TicketRepo(),
        payment_service=payment_service,
        pricing_strategy=TimeBasedStrategy(),
    )

    parking_service.add_floor(ParkingFloor("F1", [
        ParkingSpot("F1-S1", VehicleType.CAR),
        ParkingSpot("F1-S2", VehicleType.BIKE),
    ]))
    parking_service.add_floor(ParkingFloor("F2", [
        ParkingSpot("F2-S1", VehicleType.CAR),
        ParkingSpot("F2-S2", VehicleType.BUS),
    ]))

    entry_gate = EntryGate("E1", parking_service)
    exit_gate = ExitGate("X1", parking_service)
    return parking_service, entry_gate, exit_gate


def park(gate: EntryGate, vehicle: Vehicle, at: datetime) -> Optional[Ticket]:
    ticket = gate.park_vehicle(vehicle, at)
    if ticket is None:
        print(f"  {vehicle.vehicle_number}: no free {vehicle.vehicle_type.value} spot")
    else:
        print(f"  {vehicle.vehicle_number}: parked at {ticket.floor_id} / {ticket.spot_id}")
    return ticket


def unpark(gate: ExitGate, ticket: Ticket, at: datetime, mode: PaymentMode) -> None:
    number = ticket.vehicle.vehicle_number
    try:
        if gate.unpark_vehicle(ticket, at, mode):
            print(f"  {number}: left, ticket {ticket.payment_status.value}")
        else:
            print(f"  {number}: payment failed, still parked")
    except ValueError as error:
        print(f"  {number}: rejected ({error})")


def main() -> None:
    parking_service, entry_gate, exit_gate = set_up_lot()
    opening = datetime(2026, 12, 13, 10, 0)

    print("1. Vehicles arrive")
    car_1 = park(entry_gate, Car("KA-01-1111"), opening)
    park(entry_gate, Car("KA-02-2222"), opening)                 
    park(entry_gate, Car("KA-03-3333"), opening)      
    bike = park(entry_gate, Bike("KA-04-4444"), opening)
    bus = park(entry_gate, Bus("KA-05-5555"), opening)

    print("\n2. Vehicles leave (time-based: Rs. per started hour)")
    if car_1:
        unpark(exit_gate, car_1, opening + timedelta(hours=2, minutes=30), PaymentMode.CARD)
    if bike:
        unpark(exit_gate, bike, opening + timedelta(minutes=45), PaymentMode.CASH)    
    print("\n3. The third car tries again, now that a car spot is free")
    park(entry_gate, Car("KA-03-3333"), opening + timedelta(hours=3))
    print("\n4. Event day: swap the pricing strategy (flat fee, any duration)")
    parking_service.set_pricing_strategy(EventBasedStrategy())
    if bus:
        unpark(exit_gate, bus, opening + timedelta(hours=5), PaymentMode.CASH)     

    print("\n5. Someone reuses a ticket that was already paid")
    if car_1:
        unpark(exit_gate, car_1, opening + timedelta(hours=6), PaymentMode.CASH)


if __name__ == "__main__":
    main()
