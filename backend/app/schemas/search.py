"""Typed and validated event search query parameters."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventSearchParams(BaseModel):
    """Optional filters; blank form values are treated as omitted filters."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, max_length=200)
    venue: str | None = Field(default=None, max_length=200)
    category: str | None = Field(default=None, max_length=80)
    start_date: date | None = None
    end_date: date | None = None
    min_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    max_price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)

    @field_validator("name", "venue", "category", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: Any) -> str | None | Any:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("start_date", "end_date", "min_price", "max_price", mode="before")
    @classmethod
    def ignore_blank_optional_values(cls, value: Any) -> Any:
        if isinstance(value, str) and not value.strip():
            return None
        return value
