from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Plan(Base):
    __tablename__ = "plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    visits: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)

    memberships: Mapped[list[Membership]] = relationship(back_populates="plan")


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)

    memberships: Mapped[list[Membership]] = relationship(back_populates="client")
    visits: Mapped[list[Visit]] = relationship(back_populates="client")


class Membership(Base):
    __tablename__ = "memberships"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id"), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    remaining_visits: Mapped[int | None] = mapped_column(Integer, nullable=True)

    client: Mapped[Client] = relationship(back_populates="memberships")
    plan: Mapped[Plan] = relationship(back_populates="memberships")
    visits: Mapped[list[Visit]] = relationship(back_populates="membership")


class Visit(Base):
    __tablename__ = "visits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    membership_id: Mapped[int] = mapped_column(
        ForeignKey("memberships.id"),
        nullable=False,
    )
    visited_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    client: Mapped[Client] = relationship(back_populates="visits")
    membership: Mapped[Membership] = relationship(back_populates="visits")
