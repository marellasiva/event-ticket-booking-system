"""Validated event create/update and response schemas."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictInt, model_validator


EventCode = Annotated[str, Field(min_length=1, max_length=40)]
EventName = Annotated[str, Field(min_length=1, max_length=200)]
VenueName = Annotated[str, Field(min_length=1, max_length=200)]
EventCategory = Annotated[str, Field(min_length=1, max_length=80)]
TicketPrice = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]
AvailableSeats = Annotated[StrictInt, Field(ge=0)]


def _normalize_code(value: str) -> str:
    normalized = value.strip().upper()
    if not normalized:
        raise ValueError("Event code cannot be blank")
    return normalized


def _normalize_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError(f"{field_name} cannot be blank")
    return normalized


class EventCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_code: EventCode
    name: EventName
    venue: VenueName
    category: EventCategory
    starts_at: AwareDatetime
    ticket_price: TicketPrice
    available_seats: AvailableSeats

    @model_validator(mode="after")
    def normalize_text_fields(self) -> EventCreateRequest:
        self.event_code = _normalize_code(self.event_code)
        self.name = _normalize_text(self.name, "Event name")
        self.venue = _normalize_text(self.venue, "Venue")
        self.category = _normalize_text(self.category, "Category")
        return self


class EventUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_code: EventCode | None = None
    name: EventName | None = None
    venue: VenueName | None = None
    category: EventCategory | None = None
    starts_at: AwareDatetime | None = None
    ticket_price: TicketPrice | None = None
    available_seats: AvailableSeats | None = None

    @model_validator(mode="after")
    def validate_changes(self) -> EventUpdateRequest:
        if not self.model_fields_set:
            raise ValueError("At least one event field must be provided")
        for field_name in self.model_fields_set:
            value = getattr(self, field_name)
            if value is None:
                raise ValueError(f"{field_name} cannot be null")
            if field_name == "event_code":
                setattr(self, field_name, _normalize_code(value))
            elif field_name in {"name", "venue", "category"}:
                labels = {"name": "Event name", "venue": "Venue", "category": "Category"}
                setattr(self, field_name, _normalize_text(value, labels[field_name]))
        return self


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: Decimal
    available_seats: int

    model_config = ConfigDict(from_attributes=True)
