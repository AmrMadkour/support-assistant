from datetime import UTC, datetime

import pytest

from app.repositories.ticket_repository import TicketRepository
from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatus, TicketType
from app.services.ticket_service import (
    InvalidStatusTransitionError,
    TicketNotFoundError,
    TicketService,
    should_send_webhook,
)

# The allowed steps that bring a new (open) ticket into each status.
STEPS_TO_STATUS: dict[TicketStatus, list[TicketStatus]] = {
    TicketStatus.OPEN: [],
    TicketStatus.IN_PROGRESS: [TicketStatus.IN_PROGRESS],
    TicketStatus.CLOSED: [TicketStatus.IN_PROGRESS, TicketStatus.CLOSED],
    TicketStatus.CANCELLED: [TicketStatus.CANCELLED],
}


@pytest.fixture
def service() -> TicketService:
    return TicketService(TicketRepository())


def create_ticket_in_status(service: TicketService, status: TicketStatus) -> TicketResponse:
    ticket = service.create(TicketCreate(message="My order arrived broken", type=TicketType.COMPLAINT))
    for step in STEPS_TO_STATUS[status]:
        ticket = service.change_status(ticket.id, step)
    return ticket


def make_ticket(ticket_type: TicketType, status: TicketStatus) -> TicketResponse:
    return TicketResponse(
        id=1,
        message="My order arrived broken",
        type=ticket_type,
        status=status,
        created_at=datetime.now(UTC),
    )


@pytest.mark.parametrize(
    ("current", "requested"),
    [
        (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
        (TicketStatus.OPEN, TicketStatus.CANCELLED),
        (TicketStatus.IN_PROGRESS, TicketStatus.CLOSED),
        (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
    ],
)
def test_change_status_saves_allowed_transition(
    service: TicketService, current: TicketStatus, requested: TicketStatus
) -> None:
    # Arrange
    ticket = create_ticket_in_status(service, current)

    # Act
    updated = service.change_status(ticket.id, requested)

    # Assert
    assert updated.status == requested


@pytest.mark.parametrize(
    ("current", "requested"),
    [
        (TicketStatus.OPEN, TicketStatus.CLOSED),
        (TicketStatus.OPEN, TicketStatus.OPEN),
        (TicketStatus.IN_PROGRESS, TicketStatus.OPEN),
        (TicketStatus.CLOSED, TicketStatus.OPEN),
        (TicketStatus.CANCELLED, TicketStatus.IN_PROGRESS),
    ],
)
def test_change_status_raises_for_forbidden_transition(
    service: TicketService, current: TicketStatus, requested: TicketStatus
) -> None:
    # Arrange
    ticket = create_ticket_in_status(service, current)

    # Act / Assert
    with pytest.raises(InvalidStatusTransitionError):
        service.change_status(ticket.id, requested)


def test_get_raises_when_ticket_does_not_exist(service: TicketService) -> None:
    # Act / Assert
    with pytest.raises(TicketNotFoundError):
        service.get(99)


def test_change_status_raises_when_ticket_does_not_exist(service: TicketService) -> None:
    # Act / Assert
    with pytest.raises(TicketNotFoundError):
        service.change_status(99, TicketStatus.IN_PROGRESS)


def test_should_send_webhook_is_true_for_closed_complaint() -> None:
    # Arrange
    ticket = make_ticket(TicketType.COMPLAINT, TicketStatus.CLOSED)

    # Act / Assert
    assert should_send_webhook(ticket) is True


@pytest.mark.parametrize(
    ("ticket_type", "status"),
    [
        (TicketType.QUESTION, TicketStatus.CLOSED),
        (TicketType.COMPLAINT, TicketStatus.CANCELLED),
        (TicketType.COMPLAINT, TicketStatus.IN_PROGRESS),
    ],
)
def test_should_send_webhook_is_false_unless_complaint_is_closed(
    ticket_type: TicketType, status: TicketStatus
) -> None:
    # Arrange
    ticket = make_ticket(ticket_type, status)

    # Act / Assert
    assert should_send_webhook(ticket) is False
