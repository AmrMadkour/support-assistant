from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_ticket_service
from app.main import app
from app.repositories.ticket_repository import TicketRepository
from app.services.ticket_service import TicketService


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Each test gets its own empty service, so no test sees another test's tickets.
    service = TicketService(TicketRepository())
    app.dependency_overrides[get_ticket_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()


def create_ticket(client: TestClient, message: str = "My order arrived broken") -> dict:
    response = client.post("/tickets", json={"message": message, "type": "complaint"})
    return response.json()


def test_create_ticket_returns_201_with_open_ticket(client: TestClient) -> None:
    # Act
    response = client.post("/tickets", json={"message": "Where is my order?", "type": "question"})

    # Assert
    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["status"] == "open"


def test_create_ticket_returns_422_when_message_is_empty(client: TestClient) -> None:
    # Act
    response = client.post("/tickets", json={"message": "   ", "type": "question"})

    # Assert
    assert response.status_code == 422


def test_list_tickets_returns_created_tickets(client: TestClient) -> None:
    # Arrange
    first = create_ticket(client, "First")
    second = create_ticket(client, "Second")

    # Act
    response = client.get("/tickets")

    # Assert
    assert response.status_code == 200
    assert response.json() == [first, second]


def test_get_ticket_returns_200_when_ticket_exists(client: TestClient) -> None:
    # Arrange
    created = create_ticket(client)

    # Act
    response = client.get(f"/tickets/{created['id']}")

    # Assert
    assert response.status_code == 200
    assert response.json() == created


def test_get_ticket_returns_404_when_ticket_does_not_exist(client: TestClient) -> None:
    # Act
    response = client.get("/tickets/99")

    # Assert
    assert response.status_code == 404


def test_change_status_returns_200_with_new_status_when_allowed(client: TestClient) -> None:
    # Arrange
    created = create_ticket(client)

    # Act
    response = client.patch(f"/tickets/{created['id']}/status", json={"status": "in_progress"})

    # Assert
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"


def test_change_status_returns_409_when_not_allowed(client: TestClient) -> None:
    # Arrange
    created = create_ticket(client)

    # Act
    response = client.patch(f"/tickets/{created['id']}/status", json={"status": "closed"})

    # Assert
    assert response.status_code == 409


def test_change_status_returns_422_when_status_not_in_ticket_status(client: TestClient) -> None:
    # Arrange
    created = create_ticket(client)

    # Act
    response = client.patch(f"/tickets/{created['id']}/status", json={"status": "done"})

    # Assert
    assert response.status_code == 422


def test_change_status_returns_404_when_ticket_does_not_exist(client: TestClient) -> None:
    # Act
    response = client.patch("/tickets/99/status", json={"status": "in_progress"})

    # Assert
    assert response.status_code == 404
