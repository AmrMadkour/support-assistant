from app.repositories.ticket_repository import TicketRepository
from app.services.ticket_service import TicketService

# One shared instance for the whole app: the repository keeps tickets in memory,
# so a new instance per request would start empty (like a singleton in C# DI).
_ticket_service = TicketService(TicketRepository())


def get_ticket_service() -> TicketService:
    return _ticket_service
