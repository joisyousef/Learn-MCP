import json

import pytest
from mcp import Client

from flight_booking_server import database
from flight_booking_server.server import mcp


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client(tmp_path, monkeypatch):
    # Give every test its own database, so tests do not affect each other.
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test_bookings.db")
    async with Client(mcp, raise_exceptions=True) as connected_client:
        yield connected_client


@pytest.mark.anyio
async def test_search_flights_returns_matching_results(client):
    result = await client.call_tool(
        "search_flights",
        {"origin": "lax", "destination": "jfk", "max_price": 320},
    )

    assert result.is_error is False
    flights = result.structured_content["result"]
    assert len(flights) == 1
    assert flights[0]["id"] == "FL123"


@pytest.mark.anyio
async def test_airports_resource(client):
    result = await client.read_resource("airports://all")
    airports = json.loads(result.contents[0].text)

    assert any(airport["code"] == "CAI" for airport in airports)


@pytest.mark.anyio
async def test_search_rejects_unknown_airport(client):
    result = await client.call_tool(
        "search_flights", {"origin": "XXX", "destination": "JFK"}
    )

    assert result.is_error is True
    assert "Unknown origin airport" in result.content[0].text


@pytest.mark.anyio
async def test_booking_lifecycle(client):
    created = await client.call_tool(
        "create_booking",
        {"flight_id": "FL123", "passenger_name": "Yousef Ramadan"},
    )
    assert created.is_error is False
    booking = created.structured_content
    booking_id = booking["booking_id"]
    assert booking["status"] == "confirmed"

    fetched = await client.call_tool("get_booking", {"booking_id": booking_id})
    assert fetched.structured_content["passenger_name"] == "Yousef Ramadan"

    rebooked = await client.call_tool(
        "rebook_booking", {"booking_id": booking_id, "new_flight_id": "FL124"}
    )
    assert rebooked.structured_content["flight_id"] == "FL124"

    cancelled = await client.call_tool("cancel_booking", {"booking_id": booking_id})
    assert cancelled.structured_content["status"] == "cancelled"

    repeated_cancel = await client.call_tool("cancel_booking", {"booking_id": booking_id})
    assert repeated_cancel.is_error is True
