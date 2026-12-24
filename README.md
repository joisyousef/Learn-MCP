# Flight Booking MCP Server and Client

An educational **Model Context Protocol (MCP)** project using the official Python SDK v2. It contains both sides of MCP:

- **Server:** exposes flight and booking functionality through tools, a resource, and prompts.
- **Client:** connects to the server over Streamable HTTP, discovers its capabilities, and calls them.

> **Demo only:** flights and prices are static sample data. Bookings are saved locally in SQLite. This project does not connect to airlines, process payments, or make real reservations.

## What it demonstrates

| MCP feature | What it does in this project |
|---|---|
| Tools | Search flights, get flight details, create/retrieve/rebook/cancel bookings |
| Resource | Read the airport catalog at `airports://all` |
| Prompts | Generate flight recommendation and disruption-handling instructions |
| Client | Discover tools/resources/prompts, read a resource, call tools, and retrieve prompts |
| Transport | Streamable HTTP at `http://127.0.0.1:8000/mcp` |
| Persistence | SQLite stores bookings between server runs |
| Tests | pytest exercises the MCP server through an in-process client |

## Requirements

- Python 3.11+
- [`uv`](https://docs.astral.sh/uv/)

## Setup

```bash
git clone https://github.com/joisyousef/Learn-MCP.git
cd flight-booking-mcp
uv sync --all-groups
```

## Run the server and client

Open **Terminal 1** and start the server over Streamable HTTP:

```bash
uv run mcp run src/flight_booking_server/server.py --transport streamable-http
```

The server listens at `http://127.0.0.1:8000/mcp`.

Open **Terminal 2** and run the example client:

```bash
uv run python client.py
```

The client connects, discovers tools/resources/prompts, reads the airport resource, searches for LAX → JFK flights, creates a booking, retrieves it, requests both prompts, rebooks to another flight on the same route when available, and cancels the booking.

To use another server URL:

```bash
MCP_SERVER_URL=http://127.0.0.1:8000/mcp uv run python client.py
```

## Test with MCP Inspector

```bash
uv run mcp dev src/flight_booking_server/server.py
```

Use the Inspector to inspect and call the server's tools, resources, and prompts.

## Run automated tests

```bash
uv run pytest -v
```

Tests use an in-memory MCP client connection and a temporary SQLite database. They do not require the Inspector or a running network server.

## Project structure

```text
flight-booking-mcp/
├── client.py                         # Example Streamable HTTP MCP client
├── src/flight_booking_server/
│   ├── __init__.py
│   ├── data.py                       # Demo airports and flights
│   ├── database.py                   # SQLite booking persistence
│   ├── models.py                     # Pydantic data models
│   └── server.py                     # MCP tools, resource, and prompts
├── tests/
│   └── test_server.py
├── data/                             # SQLite database is generated here
├── .gitignore
├── pyproject.toml
└── README.md
```

## Important concepts

- **Tools** are operations the client/AI can ask the server to perform.
- **Resources** are read-only context the client can retrieve.
- **Prompts** are reusable message templates. Creating a prompt does not execute tools or call an LLM.
- **Client discovery** means asking the server which tools, resources, and prompts it exposes. A client should not assume names without checking.
- **Streamable HTTP** is the transport used by this example to carry MCP messages between two separate processes.
- **SQLite** persists bookings; the sample flight catalog is hardcoded in Python.

## About Roots, Sampling, and Elicitation

The uploaded learning example included client callbacks for Roots, Sampling, and Elicitation. They are not required for a client that only discovers and calls this server's current tools/resources/prompts. The current flight server does not send those requests, so those callbacks would never run in this project as written. Add them only when you add a server feature that actually requests one of those capabilities. Roots and Sampling are deprecated in the newer protocol revision; keep them as protocol-history exercises rather than presenting them as production requirements.

## Limitations and next steps

This is a local learning project, not a production booking platform. A real service would need a live flight provider, travel dates and passenger rules, authentication/authorization, payment integration, concurrency-safe inventory, audit logging, and deployment/monitoring.
