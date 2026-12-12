from dataclasses import dataclass
from datetime import datetime

from ..enums import PaymentStatus
from .vehicle import Vehicle
from uuid import UUID


@dataclass
class Ticket:
    ticket_id: UUID
    entry_time: datetime
    floor_id: str
    spot_id: str
    vehicle: Vehicle
    payment_status: PaymentStatus = PaymentStatus.PENDING