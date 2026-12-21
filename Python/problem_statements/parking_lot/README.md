# Parking Lot

UML: [Parkinglot.png](../../../Problem%20Statements/ParkingLot/Parkinglot.png)

## Requirements
- The lot has multiple floors; each floor has spots, and each spot fits one vehicle type (car, bike, bus).
- A vehicle enters through an entry gate and gets a ticket; it leaves through an exit gate after paying.
- The fee calculation can be swapped: time-based or event-based.
- The payment method is chosen at the exit gate: cash or card.

## Structure
Each layer only calls the layers below it: gate → service → repo → model.

| Folder | What it holds |
|---|---|
| `models/` | Entities: `Vehicle`, `ParkingSpot`, `ParkingFloor`, `Ticket` |
| `repos/` | In-memory storage: `FloorRepo` (floors), `TicketRepo` (tickets of parked vehicles) |
| `services/` | Logic: `ParkingService` (park, unpark), `PaymentService` |
| `strategies/` | Swappable rules: pricing, payment |
| `controllers/` | Entry points: `EntryGate`, `ExitGate` |

`main.py` creates each object once and passes it to the ones that need it.

## Patterns
- Strategy: pricing, payment
- Dependency injection: services get their repos and strategies through the constructor
