from asyncio import to_thread

from fastapi import HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from app.models import Client, Membership, Plan, Visit
from datetime import date, timedelta, datetime


def get_all_plans(db: Session):
    return db.execute(select(Plan)).scalars().all()


def create_client(name: str, phone: str, db: Session):
    check_phone = db.execute(select(Client).where(Client.phone == phone)).scalar_one_or_none()

    if check_phone is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Клиент с таким телефоном уже есть")

    new_client = Client(
        name=name,
        phone=phone,
    )

    db.add(new_client)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(new_client)
    return new_client


def get_active_membership(db: Session, client_id: int):
    today = date.today()
    return db.execute(
        select(Membership).where(
            Membership.client_id == client_id,
            Membership.start_date <= today,
            Membership.end_date >= today,
            or_(
                Membership.remaining_visits.is_(None),
                Membership.remaining_visits > 0,
            ),
        )
    ).scalar_one_or_none()


def check_client_existence(client_id: int, db: Session):
    db_cl = db.get(Client, client_id)

    if db_cl is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Клиент не найден")

    return db_cl


def get_client(client_id: int, db: Session):
    db_cl = check_client_existence(client_id, db)

    membership = get_active_membership(db, client_id)

    return {
        "id": db_cl.id,
        "name": db_cl.name,
        "phone": db_cl.phone,
        "active_membership": membership,
    }


def create_membership(client_id: int, plan_id: int, db: Session):
    plan = db.get(Plan, plan_id)

    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="План не найден")

    check_client_existence(client_id, db)

    membership = get_active_membership(db, client_id)
    if membership is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Уже есть активный абонемент")

    today = date.today()
    new_membership = Membership(
        client_id=client_id,
        plan_id=plan_id,
        start_date=today,
        end_date=today + timedelta(days=plan.duration_days),
        remaining_visits=plan.visits,
    )

    db.add(new_membership)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(new_membership)
    return new_membership


def record_visit(client_id, db: Session):
    check_client_existence(client_id, db)

    membership = get_active_membership(db, client_id)

    if membership is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Нет активного абонемента")

    if membership.remaining_visits is not None:
        membership.remaining_visits -= 1

    visit = Visit(
        client_id=client_id,
        membership_id=membership.id,
        visited_at=datetime.now(),
    )

    db.add(visit)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(membership)
    return membership.remaining_visits


def get_visits(client_id: int, db: Session):
    check_client_existence(client_id, db)

    visits = db.execute(select(Visit).where(Visit.client_id == client_id).order_by(Visit.visited_at)).scalars().all()

    return visits


def get_clients_by_phone(phone, db: Session):
    client = db.execute(select(Client).where(Client.phone == phone)).scalar_one_or_none()

    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Клиент не найден")

    return client


