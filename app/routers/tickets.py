from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.dependencies import get_ticket_service
from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatusUpdate
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])

TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_ticket(data: TicketCreate, service: TicketServiceDep) -> TicketResponse:
    return service.create(data)


@router.get("")
async def list_tickets(service: TicketServiceDep) -> list[TicketResponse]:
    return service.list_all()


@router.get("/{ticket_id}")
async def get_ticket(ticket_id: int, service: TicketServiceDep) -> TicketResponse:
    return service.get(ticket_id)


@router.patch("/{ticket_id}/status")
async def change_ticket_status(
    ticket_id: int, data: TicketStatusUpdate, service: TicketServiceDep
) -> TicketResponse:
    return service.change_status(ticket_id, data.status)
