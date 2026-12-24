"""Small, clearly-labelled demo data; this is not a live airline feed."""

from .models import Airport, Flight

AIRPORTS: dict[str, Airport] = {
    "LAX": Airport(code="LAX", name="Los Angeles International", city="Los Angeles"),
    "JFK": Airport(code="JFK", name="John F. Kennedy International", city="New York"),
    "LHR": Airport(code="LHR", name="London Heathrow", city="London"),
    "CAI": Airport(code="CAI", name="Cairo International", city="Cairo"),
}

FLIGHTS: dict[str, Flight] = {
    "FL123": Flight(
        id="FL123", origin="LAX", destination="JFK", airline="Demo Air",
        departure="2027-01-15T08:00:00Z", arrival="2027-01-15T16:20:00Z", price=299,
    ),
    "FL124": Flight(
        id="FL124", origin="LAX", destination="JFK", airline="Sky Example",
        departure="2027-01-15T12:30:00Z", arrival="2027-01-15T20:40:00Z", price=349,
    ),
    "FL220": Flight(
        id="FL220", origin="JFK", destination="LHR", airline="Demo Air",
        departure="2027-01-16T19:00:00Z", arrival="2027-01-17T07:10:00Z", price=520,
    ),
    "FL310": Flight(
        id="FL310", origin="CAI", destination="LHR", airline="Nile Demo",
        departure="2027-01-18T09:15:00Z", arrival="2027-01-18T13:20:00Z", price=280,
    ),
}
