from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, status
from app.database import get_db
from sqlalchemy.orm import Session
from app.schemas import SPlanResponse, SClientCreate, SClientResponse, SClientMembershipResponse, SMembershipCreate, \
    SVisitResponse, SMembershipResponse, SVisitCreateResponse
from app import crud
from app.database import Base, SessionLocal, engine
from app.models import Plan, Client, Visit, Membership


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        crud.initialize_plans(db)

    yield


app = FastAPI(lifespan=lifespan)


@app.get("/plans", response_model=list[SPlanResponse])
def get_plans(db: Session = Depends(get_db)):
    return crud.get_all_plans(db)


@app.post("/clients", response_model=SClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(data: SClientCreate, db: Session = Depends(get_db)):
    return crud.create_client(data.name, data.phone, db)


@app.get("/clients/{id}", response_model=SClientMembershipResponse)
def get_client(id: int, db: Session = Depends(get_db)):
    return crud.get_client(id, db)


@app.post("/clients/{id}/memberships", response_model=SMembershipResponse, status_code=status.HTTP_201_CREATED)
def create_membership(id: int, data: SMembershipCreate, db: Session = Depends(get_db)):
    return crud.create_membership(id, data.plan_id, db)


@app.post("/clients/{id}/visits", response_model=SVisitCreateResponse, status_code=status.HTTP_201_CREATED)
def record_visit(id: int, db: Session = Depends(get_db)):
    return crud.record_visit(id, db)


@app.get("/clients/{id}/visits", response_model=list[SVisitResponse])
def get_visits(id: int, db: Session = Depends(get_db)):
    return crud.get_visits(id, db)


@app.get("/clients", response_model=SClientResponse)
def get_clients_by_phone(phone: str, db: Session = Depends(get_db)):
    return crud.get_clients_by_phone(phone, db)
