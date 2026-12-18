import re

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.s_membership import SMembershipResponse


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


class SClientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str


class SClientMembershipResponse(SClientResponse):
    active_membership: SMembershipResponse | None
