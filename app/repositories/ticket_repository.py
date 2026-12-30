from datetime import UTC, datetime

from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatus


class TicketRepository:
    def __init__(self) -> None:
        self._tickets: dict[int, TicketResponse] = {}
        self._next_id = 1

    def create(self, data: TicketCreate) -> TicketResponse:
        ticket = TicketResponse(
            id=self._next_id,
            message=data.message,
            type=data.type,
            status=TicketStatus.OPEN,
            created_at=datetime.now(UTC),
        )
        self._tickets[ticket.id] = ticket
        self._next_id += 1
        return ticket

    def get(self, ticket_id: int) -> TicketResponse | None:
        return self._tickets.get(ticket_id)

    def list_all(self) -> list[TicketResponse]:
        return list(self._tickets.values())

    def update_status(self, ticket_id: int, status: TicketStatus) -> TicketResponse | None:
        ticket = self._tickets.get(ticket_id)
        if ticket is None:
            return None
        updated = ticket.model_copy(update={"status": status})
        self._tickets[ticket_id] = updated
        return updated
