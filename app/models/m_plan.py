from sqlalchemy import CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Plan(Base):
    __tablename__ = "plans"
    __table_args__ = (
        CheckConstraint("visits IS NULL OR visits > 0", name="ck_plans_visits_positive"),
        CheckConstraint("duration_days > 0", name="ck_plans_duration_positive"),
        CheckConstraint("price > 0", name="ck_plans_price_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    visits: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)

    memberships: Mapped[list["Membership"]] = relationship(back_populates="plan")