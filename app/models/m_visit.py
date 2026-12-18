from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Visit(Base):
    __tablename__ = "visits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    membership_id: Mapped[int] = mapped_column(
        ForeignKey("memberships.id"),
        nullable=False,
    )
    visited_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    client: Mapped["Client"] = relationship(back_populates="visits")
    membership: Mapped["Membership"] = relationship(back_populates="visits")