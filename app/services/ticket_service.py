import logging

from app.repositories.ticket_repository import TicketRepository
from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatus, TicketType

logger = logging.getLogger(__name__)

ALLOWED_TRANSITIONS: dict[TicketStatus, set[TicketStatus]] = {
    TicketStatus.OPEN: {TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED},
    TicketStatus.IN_PROGRESS: {TicketStatus.CLOSED, TicketStatus.CANCELLED},
    TicketStatus.CLOSED: set(),
    TicketStatus.CANCELLED: set(),
}


class TicketNotFoundError(Exception):
    def __init__(self, ticket_id: int) -> None:
        super().__init__(f"Ticket {ticket_id} not found")
        self.ticket_id = ticket_id


class InvalidStatusTransitionError(Exception):
    def __init__(self, current: TicketStatus, requested: TicketStatus) -> None:
        super().__init__(f"Cannot change status from {current} to {requested}")
        self.current = current
        self.requested = requested


def should_send_webhook(ticket: TicketResponse) -> bool:
    return ticket.type == TicketType.COMPLAINT and ticket.status == TicketStatus.CLOSED


class TicketService:
    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    def create(self, data: TicketCreate) -> TicketResponse:
        ticket = self._repository.create(data)
        logger.info("Ticket %s created (type=%s)", ticket.id, ticket.type)
        return ticket

    def get(self, ticket_id: int) -> TicketResponse:
        ticket = self._repository.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    def list_all(self) -> list[TicketResponse]:
        return self._repository.list_all()

    def change_status(self, ticket_id: int, new_status: TicketStatus) -> TicketResponse:
        ticket = self.get(ticket_id)
        if new_status not in ALLOWED_TRANSITIONS[ticket.status]:
            raise InvalidStatusTransitionError(ticket.status, new_status)

        updated = self._repository.update_status(ticket_id, new_status)
        if updated is None:
            raise TicketNotFoundError(ticket_id)
        logger.info("Ticket %s status changed: %s -> %s", ticket_id, ticket.status, new_status)

        if should_send_webhook(updated):
            logger.info("Ticket %s: complaint closed, webhook due", ticket_id)
        return updated
