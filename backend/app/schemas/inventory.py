"""Validated inventory adjustment schemas."""

from pydantic import BaseModel, ConfigDict, Field, StrictInt

class AddSeatsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seats: StrictInt = Field(gt=0)
