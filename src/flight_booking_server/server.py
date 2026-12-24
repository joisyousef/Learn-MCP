"""MCP entry point: exposes flight and booking functionality to MCP clients."""

import json

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from flight_booking_server import database
from flight_booking_server.data import AIRPORTS, FLIGHTS
from flight_booking_server.models import Booking, Flight

mcp = MCPServer("Flight Booking Server")


@mcp.resource("airports://all", mime_type="application/json")
def get_airports() -> str:
    """Return the airports supported by this demo flight catalog."""
    airports = [airport.model_dump() for airport in AIRPORTS.values()]
    return json.dumps(airports, indent=2)


@mcp.tool()
def search_flights(origin: str, destination: str, max_price: int | None = None) -> list[Flight]:
    """Search demo flights by airport codes, optionally limiting the price."""
    origin = origin.strip().upper()
    destination = destination.strip().upper()

    if origin not in AIRPORTS:
        raise ToolError(f"Unknown origin airport: {origin}. Read airports://all for valid codes.")
    if destination not in AIRPORTS:
        raise ToolError(f"Unknown destination airport: {destination}. Read airports://all for valid codes.")
    if origin == destination:
        raise ToolError("Origin and destination must be different airports.")
    if max_price is not None and max_price < 0:
        raise ToolError("max_price cannot be negative.")

    matches = [
        flight
        for flight in FLIGHTS.values()
        if flight.origin == origin
        and flight.destination == destination
        and (max_price is None or flight.price <= max_price)
    ]
    return sorted(matches, key=lambda flight: flight.price)


@mcp.tool()
def get_flight(flight_id: str) -> Flight:
    """Get details for one flight using its flight ID."""
    flight = FLIGHTS.get(flight_id.strip().upper())
    if flight is None:
        raise ToolError(f"Flight {flight_id!r} was not found.")
    return flight


@mcp.tool()
def create_booking(flight_id: str, passenger_name: str) -> Booking:
    """Book an existing demo flight for a passenger."""
    flight_id = flight_id.strip().upper()
    passenger_name = passenger_name.strip()

    if flight_id not in FLIGHTS:
        raise ToolError(f"Flight {flight_id!r} does not exist. Search for flights first.")
    if not passenger_name:
        raise ToolError("Passenger name cannot be empty.")

    return Booking.model_validate(database.create_booking(flight_id, passenger_name))


@mcp.tool()
def get_booking(booking_id: str) -> Booking:
    """Retrieve a booking using its booking ID."""
    booking = database.get_booking(booking_id.strip().upper())
    if booking is None:
        raise ToolError(f"Booking {booking_id!r} was not found.")
    return Booking.model_validate(booking)


@mcp.tool()
def cancel_booking(booking_id: str) -> Booking:
    """Cancel a confirmed booking. A cancelled booking cannot be cancelled again."""
    booking_id = booking_id.strip().upper()
    booking = database.get_booking(booking_id)
    if booking is None:
        raise ToolError(f"Booking {booking_id!r} was not found.")
    if booking["status"] != "confirmed":
        raise ToolError(f"Booking {booking_id} is already {booking['status']}.")

    updated = database.update_booking(booking_id, status="cancelled")
    assert updated is not None  # It was just retrieved; protects the return type.
    return Booking.model_validate(updated)


@mcp.tool()
def rebook_booking(booking_id: str, new_flight_id: str) -> Booking:
    """Move a confirmed booking to another existing demo flight."""
    booking_id = booking_id.strip().upper()
    new_flight_id = new_flight_id.strip().upper()

    booking = database.get_booking(booking_id)
    if booking is None:
        raise ToolError(f"Booking {booking_id!r} was not found.")
    if booking["status"] != "confirmed":
        raise ToolError("Only confirmed bookings can be rebooked.")
    if new_flight_id not in FLIGHTS:
        raise ToolError(f"Flight {new_flight_id!r} does not exist.")

    original_flight = FLIGHTS.get(booking["flight_id"])
    replacement_flight = FLIGHTS[new_flight_id]
    if (
        original_flight is None
        or replacement_flight.origin != original_flight.origin
        or replacement_flight.destination != original_flight.destination
    ):
        raise ToolError("The replacement flight must use the same origin and destination.")

    updated = database.update_booking(booking_id, flight_id=new_flight_id)
    assert updated is not None
    return Booking.model_validate(updated)


@mcp.prompt()
def find_best_flight(budget: str, preferences: str = "economy") -> str:
    """Create a user prompt for finding the best flight within a budget."""
    return f"""Find the best available demo flight for this request.
Budget: {budget}
Preferences: {preferences}

Use search_flights with the requested route and max_price set to the budget.
Compare only the data returned by the tools: price, airline, departure, and arrival.
Do not invent flight duration, reputation, availability, or other details."""


@mcp.prompt()
def handle_disruption(booking_id: str, reason: str) -> str:
    """Create a safe rebooking workflow for a disrupted booking."""
    return f"""Help the passenger with this flight disruption.
Booking ID: {booking_id}
Reason: {reason}

1. Use get_booking to retrieve the booking.
2. Use get_flight to inspect the original flight.
3. Use search_flights to find alternatives on the same route.
4. Explain the options and ask the passenger to choose one.
5. Do not change the booking until the passenger explicitly confirms.
6. After confirmation, use rebook_booking.
Do not promise compensation; this demo has no compensation-policy data."""


if __name__ == "__main__":
    mcp.run()
