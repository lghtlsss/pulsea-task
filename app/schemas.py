import re
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SClientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=10, max_length=16)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Имя не должно быть пустым")
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        value = value.strip()
        if not re.fullmatch(r"\+?[0-9]{10,15}", value):
            raise ValueError("Неверный формат телефона")
        return value


class SPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    visits: int | None
    duration_days: int
    price: int


class SMembershipCreate(BaseModel):
    plan_id: int = Field(gt=0)


class SMembershipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    plan_id: int
    start_date: date
    end_date: date
    remaining_visits: int | None


class SClientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str


class SClientDetailResponse(SClientResponse):
    active_membership: SMembershipResponse | None


class SVisitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    membership_id: int
    visited_at: datetime


class SVisitCreateResponse(SVisitResponse):
    remaining_visits: int | None
