from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import (
    Integer,
    String,
    JSON,
    Index,
    UniqueConstraint,
)
from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.orm import Mapped, mapped_column

from stp_database.models.base import Base


class Metrics(Base):
    """Метрики использования сервисов."""

    __tablename__ = "Metrics"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "event",
            "source",
            "created_at",
            name="uq_metrics_event",
        ),
        Index(
            "ix_metrics_created_at",
            "created_at",
        ),
        Index(
            "ix_metrics_event_date",
            "event",
            "created_at",
        ),
        Index(
            "ix_metrics_source_date",
            "source",
            "created_at",
        ),
        Index(
            "ix_metrics_user_date",
            "user_id",
            "created_at",
        ),
        {
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_bin",
        },
    )

    uuid: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    event: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    source: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    data: Mapped[Any] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME(fsp=6),
        nullable=False,
    )