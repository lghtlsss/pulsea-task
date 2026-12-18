from datetime import date

from pydantic import BaseModel, ConfigDict, Field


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
