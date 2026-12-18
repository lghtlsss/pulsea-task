from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SVisitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    membership_id: int
    visited_at: datetime


class SVisitCreateResponse(SVisitResponse):
    remaining_visits: int | None
