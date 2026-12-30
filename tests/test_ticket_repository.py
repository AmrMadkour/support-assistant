import pytest

from app.repositories.ticket_repository import TicketRepository
from app.schemas.ticket import TicketCreate, TicketStatus, TicketType


@pytest.fixture
def repo() -> TicketRepository:
    return TicketRepository()


def make_ticket(message: str = "Where is my order?") -> TicketCreate:
    return TicketCreate(message=message, type=TicketType.QUESTION)


def test_create_sets_first_id_and_open_status(repo: TicketRepository) -> None:
    # Act
    ticket = repo.create(make_ticket())

    # Assert
    assert ticket.id == 1
    assert ticket.status == TicketStatus.OPEN


def test_create_gives_next_id_to_second_ticket(repo: TicketRepository) -> None:
    # Arrange
    repo.create(make_ticket())

    # Act
    second = repo.create(make_ticket())

    # Assert
    assert second.id == 2


def test_get_returns_ticket_when_id_exists(repo: TicketRepository) -> None:
    # Arrange
    created = repo.create(make_ticket("Broken item"))

    # Act
    found = repo.get(created.id)

    # Assert
    assert found == created


def test_get_returns_none_when_id_does_not_exist(repo: TicketRepository) -> None:
    # Act
    found = repo.get(99)

    # Assert
    assert found is None


def test_list_all_returns_all_created_tickets(repo: TicketRepository) -> None:
    # Arrange
    first = repo.create(make_ticket("First"))
    second = repo.create(make_ticket("Second"))

    # Act
    tickets = repo.list_all()

    # Assert
    assert tickets == [first, second]


def test_update_status_saves_new_status(repo: TicketRepository) -> None:
    # Arrange
    created = repo.create(make_ticket())

    # Act
    repo.update_status(created.id, TicketStatus.IN_PROGRESS)

    # Assert
    assert repo.get(created.id).status == TicketStatus.IN_PROGRESS


def test_update_status_returns_none_when_id_does_not_exist(repo: TicketRepository) -> None:
    # Act
    result = repo.update_status(99, TicketStatus.CLOSED)

    # Assert
    assert result is None