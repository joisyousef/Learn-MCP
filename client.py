"""Example MCP client for the Flight Booking MCP server.

Start the server first:
    uv run mcp run src/flight_booking_server/server.py --transport streamable-http

Then, in another terminal:
    uv run python client.py
"""

import asyncio
import json
import os
from typing import Any

from mcp import Client
from mcp.types import TextContent, TextResourceContents

SERVER_URL = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp")


def unwrap_result(result: Any) -> Any:
    """Return the useful value from an MCP structured tool result.

    Some SDK-generated structured outputs wrap a function's return value in
    a top-level `result` field. Handle both wrapped and direct representations.
    """
    data = result.structured_content
    if isinstance(data, dict) and set(data) == {"result"}:
        return data["result"]
    return data


def print_tool_result(label: str, result: Any) -> Any:
    """Print a tool result and return its structured payload."""
    print(f"\n{label}")

    if result.is_error:
        messages = [
            block.text for block in result.content if isinstance(block, TextContent)
        ]
        print("  MCP tool error:", " | ".join(messages) or "Unknown error")
        return None

    data = unwrap_result(result)
    print(json.dumps(data, indent=2, default=str))
    return data


async def main() -> None:
    """Connect, discover the server, and exercise its main MCP features."""
    print(f"Connecting to {SERVER_URL} ...")

    # Client chooses Streamable HTTP because SERVER_URL is an HTTP URL.
    # Entering async with opens the connection; leaving it closes the connection.
    async with Client(SERVER_URL) as client:
        print("Connected to:", client.server_info.name if client.server_info else "MCP server")
        print("Protocol version:", client.protocol_version)

        # 1. Discovery: learn what the server exposes instead of hardcoding it.
        tools = await client.list_tools()
        print("\nTOOLS")
        for tool in tools.tools:
            print(f"- {tool.name}: {tool.description}")

        resources = await client.list_resources()
        print("\nRESOURCES")
        for resource in resources.resources:
            print(f"- {resource.uri}")

        prompts = await client.list_prompts()
        print("\nPROMPTS")
        for prompt in prompts.prompts:
            print(f"- {prompt.name}: {prompt.description}")

        # 2. Resource: read reference data exposed by the server.
        airport_result = await client.read_resource("airports://all")
        print("\nAIRPORT RESOURCE")
        for item in airport_result.contents:
            if isinstance(item, TextResourceContents):
                airports = json.loads(item.text)
                print(json.dumps(airports, indent=2))

        # 3. Tool: search the sample catalog. LAX -> JFK exists in data.py.
        search_result = await client.call_tool(
            "search_flights",
            {"origin": "LAX", "destination": "JFK", "max_price": 400},
        )
        flights = print_tool_result("FLIGHT SEARCH", search_result)
        if not flights:
            print("No demo flights found; stopping the booking demonstration.")
            return

        first_flight = flights[0]
        flight_id = first_flight["id"]

        # 4. Tool: create a booking using a real ID from the search result.
        booking_result = await client.call_tool(
            "create_booking",
            {"flight_id": flight_id, "passenger_name": "Demo Passenger"},
        )
        booking = print_tool_result("CREATE BOOKING", booking_result)
        if not booking:
            return

        booking_id = booking["booking_id"]

        # 5. Tool: retrieve the booking that was just created.
        get_result = await client.call_tool("get_booking", {"booking_id": booking_id})
        print_tool_result("GET BOOKING", get_result)

        # 6. Prompt: ask the server for a reusable flight-search instruction.
        best_flight_prompt = await client.get_prompt(
            "find_best_flight",
            {"budget": "400", "preferences": "economy, lowest price"},
        )
        print("\nFIND BEST FLIGHT PROMPT")
        for message in best_flight_prompt.messages:
            print(message.role, message.content)

        # 7. Prompt: generate a disruption workflow for this booking.
        disruption_prompt = await client.get_prompt(
            "handle_disruption",
            {"booking_id": booking_id, "reason": "schedule change"},
        )
        print("\nDISRUPTION PROMPT")
        for message in disruption_prompt.messages:
            print(message.role, message.content)

        # 8. Tool: rebook to another flight on the same route, if available.
        alternatives = [flight for flight in flights if flight["id"] != flight_id]
        if alternatives:
            rebook_result = await client.call_tool(
                "rebook_booking",
                {"booking_id": booking_id, "new_flight_id": alternatives[0]["id"]},
            )
            print_tool_result("REBOOK", rebook_result)

        # 9. Tool: cancel at the end so this demo leaves no active booking behind.
        cancel_result = await client.call_tool("cancel_booking", {"booking_id": booking_id})
        print_tool_result("CANCEL BOOKING", cancel_result)

    print("\nClient demonstration completed.")


if __name__ == "__main__":
    asyncio.run(main())
