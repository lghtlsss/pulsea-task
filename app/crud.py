from datetime import date, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import or_, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Client, Membership, Plan, Visit


def initialize_plans(db: Session) -> None:
    plans = (
        Plan(id=1, name="Разовое", visits=1, duration_days=7, price=1000),
        Plan(id=2, name="8 занятий", visits=8, duration_days=30, price=6000),
        Plan(id=3, name="Безлимит", visits=None, duration_days=30, price=9000),
    )

    try:
        db.execute(text("BEGIN IMMEDIATE"))
        for plan in plans:
            if db.get(Plan, plan.id) is None:
                db.add(plan)
        db.commit()
    except Exception:
        db.rollback()
        raise


def get_all_plans(db: Session) -> list[Plan]:
    return db.execute(select(Plan).order_by(Plan.id)).scalars().all()


def create_client(name: str, phone: str, db: Session) -> Client:
    new_client = Client(name=name, phone=phone)
    db.add(new_client)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Клиент с таким телефоном уже есть",
        ) from exc
    except Exception:
        db.rollback()
        raise

    db.refresh(new_client)
    return new_client


def get_active_membership(db: Session, client_id: int) -> Membership | None:
    today = date.today()
    return db.execute(
        select(Membership).where(
            Membership.client_id == client_id,
            Membership.start_date <= today,
            Membership.end_date > today,
            or_(
                Membership.remaining_visits.is_(None),
                Membership.remaining_visits > 0,
            ),
        )
    ).scalar_one_or_none()


def check_client_existence(client_id: int, db: Session) -> Client:
    db_cl = db.get(Client, client_id)

    if db_cl is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Клиент не найден")

    return db_cl


def get_client(client_id: int, db: Session) -> dict[str, object]:
    db_cl = check_client_existence(client_id, db)

    membership = get_active_membership(db, client_id)

    return {
        "id": db_cl.id,
        "name": db_cl.name,
        "phone": db_cl.phone,
        "active_membership": membership,
    }


def create_membership(client_id: int, plan_id: int, db: Session) -> Membership:
    try:
        db.execute(text("BEGIN IMMEDIATE"))
        plan = db.get(Plan, plan_id)
        if plan is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="План не найден",
            )

        check_client_existence(client_id, db)

        if get_active_membership(db, client_id) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Уже есть активный абонемент",
            )

        today = date.today()
        new_membership = Membership(
            client_id=client_id,
            plan_id=plan_id,
            start_date=today,
            end_date=today + timedelta(days=plan.duration_days),
            remaining_visits=plan.visits,
        )
        db.add(new_membership)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(new_membership)
    return new_membership


def record_visit(client_id: int, db: Session) -> dict[str, int | None]:
    try:
        db.execute(text("BEGIN IMMEDIATE"))
        check_client_existence(client_id, db)

        membership = get_active_membership(db, client_id)
        if membership is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нет активного абонемента",
            )

        if membership.remaining_visits is not None:
            membership.remaining_visits -= 1

        visit = Visit(
            client_id=client_id,
            membership_id=membership.id,
            visited_at=datetime.now(),
        )
        db.add(visit)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(membership)
    return {"remaining_visits": membership.remaining_visits}


def get_visits(client_id: int, db: Session) -> list[Visit]:
    check_client_existence(client_id, db)

    visits = db.execute(
        select(Visit)
        .where(Visit.client_id == client_id)
        .order_by(Visit.visited_at.desc(), Visit.id.desc())
    ).scalars().all()

    return visits


def get_clients_by_phone(phone: str, db: Session) -> Client:
    client = db.execute(select(Client).where(Client.phone == phone)).scalar_one_or_none()

    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Клиент не найден")

    return client
