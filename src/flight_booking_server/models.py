from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Airport(BaseModel):
    code: str
    name: str
    city: str


class Flight(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    origin: str
    destination: str
    airline: str
    departure: str
    arrival: str
    price: int = Field(ge=0)


class Booking(BaseModel):
    booking_id: str
    flight_id: str
    passenger_name: str
    status: Literal["confirmed", "cancelled"]
    created_at: str
