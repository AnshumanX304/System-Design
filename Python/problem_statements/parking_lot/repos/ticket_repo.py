from typing import Dict, Optional
from uuid import UUID

from ..models.ticket import Ticket


class TicketRepo:
    """Stores the tickets of vehicles that are parked right now.

    A ticket is removed when its vehicle leaves, so a used ticket can't be found again.
    """

    def __init__(self):
        self._active_tickets: Dict[UUID, Ticket] = {}

    def add(self, ticket: Ticket) -> None:
        self._active_tickets[ticket.ticket_id] = ticket

    def get(self, ticket_id: UUID) -> Optional[Ticket]:
        return self._active_tickets.get(ticket_id)

    def remove(self, ticket_id: UUID) -> None:
        del self._active_tickets[ticket_id]
