import logging

from datetime import datetime
from typing import Any, Sequence

from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.exc import SQLAlchemyError

from stp_database.models.Stats.metrics import Metrics
from stp_database.repo.base import BaseRepo


logger = logging.getLogger(__name__)


class MetricsRepo(BaseRepo):
    """Репозиторий для работы с метриками сервисов."""

    async def add_metrics(
        self,
        rows: Sequence[dict[str, Any]],
    ) -> None:
        """
        Пакетное добавление метрик.

        Существующие события не обновляются.
        Дубли автоматически пропускаются.
        """

        if not rows:
            return

        batch_size = 500

        try:
            for offset in range(
                0,
                len(rows),
                batch_size,
            ):
                batch = list(
                    rows[offset:offset + batch_size]
                )

                statement = insert(Metrics).values(
                    batch
                )

                statement = (
                    statement.on_duplicate_key_update(
                        uuid=Metrics.uuid,
                    )
                )

                await self.session.execute(
                    statement
                )

            await self.session.commit()

        except SQLAlchemyError:
            await self.session.rollback()

            logger.exception(
                "[Metrics] Ошибка записи метрик"
            )

            raise

    async def get_metrics(
        self,
        date_start: datetime,
        date_end: datetime,
        event: str | None = None,
        source: str | None = None,
        user_id: int | None = None,
    ) -> list[Metrics]:
        """Получение метрик по заданным фильтрам."""

        query = select(Metrics).where(
            Metrics.created_at >= date_start,
            Metrics.created_at < date_end,
        )

        if event is not None:
            query = query.where(
                Metrics.event == event
            )

        if source is not None:
            query = query.where(
                Metrics.source == source
            )

        if user_id is not None:
            query = query.where(
                Metrics.user_id == user_id
            )

        query = query.order_by(
            Metrics.created_at.desc(),
            Metrics.uuid.desc(),
        )

        try:
            result = await self.session.execute(
                query
            )

            return list(
                result.scalars().all()
            )

        except SQLAlchemyError:
            logger.exception(
                "[Metrics] Ошибка получения метрик"
            )

            raise