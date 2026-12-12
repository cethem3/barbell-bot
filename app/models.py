
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    phone_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        index=True,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    records: Mapped[list["OneRM"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    unit: Mapped[str] = mapped_column(
        String(2),
        default="kg",
        nullable=False,
    )

    bar_type: Mapped[str] = mapped_column(
        String(10),
        default="male",
        nullable=False,
    )


class OneRM(Base):
    __tablename__ = "one_rm_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    exercise: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    weight: Mapped[float] = mapped_column(
        Numeric(7, 2),
        nullable=False,
    )
    unit: Mapped[str] = mapped_column(
        String(5),
        default="kg",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship(
        back_populates="records",
    )

class PendingRMConfirmation(Base):
    __tablename__ = "pending_rm_confirmations"

    id: Mapped[int] = mapped_column(primary_key=True)
    phone_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        index=True,
        nullable=False,
    )
    exercise: Mapped[str] = mapped_column(String(50), nullable=False)
    weight: Mapped[float] = mapped_column(Numeric(7, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(5), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )