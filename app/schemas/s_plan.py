from pydantic import BaseModel, ConfigDict


class SPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    visits: int | None
    duration_days: int
    price: int
