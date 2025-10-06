from datetime import datetime
from typing import Iterable

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.enums import Status


class MetricsService:
    @staticmethod
    def _apply_date_range(stmt, date_from: datetime | None, date_to: datetime | None):
        if date_from:
            stmt = stmt.where(Ticket.created_at >= date_from)
        if date_to:
            stmt = stmt.where(Ticket.created_at < date_to)
        return stmt

    @staticmethod
    def tickets_by_status(
        db: Session, *, date_from: datetime | None = None, date_to: datetime | None = None
    ) -> dict[str, int]:
        stmt = select(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status)
        stmt = MetricsService._apply_date_range(stmt, date_from, date_to)
        rows = db.execute(stmt).all()

        result = {s.value: 0 for s in Status}
        for st, cnt in rows:
            result[st.value if isinstance(st, Status) else str(st)] = int(cnt)
        return result

    @staticmethod
    def avg_resolution_time_seconds(
        db: Session, *, date_from: datetime | None = None, date_to: datetime | None = None
    ) -> float:
        stmt = select(Ticket.created_at, Ticket.updated_at).where(
            Ticket.status.in_([Status.resolved, Status.closed])
        )
        stmt = MetricsService._apply_date_range(stmt, date_from, date_to)
        rows: Iterable[tuple[datetime | None, datetime | None]] = db.execute(stmt).all()

        diffs = []
        for created_at, updated_at in rows:
            if created_at and updated_at:
                diffs.append((updated_at - created_at).total_seconds())

        if not diffs:
            return 0.0
        return float(sum(diffs) / len(diffs))

    @staticmethod
    def tickets_by_agent(
        db: Session, *, date_from: datetime | None = None, date_to: datetime | None = None
    ) -> list[dict]:
        stmt = select(Ticket.assigned_to, func.count(Ticket.id)).where(Ticket.assigned_to.is_not(None))
        stmt = MetricsService._apply_date_range(stmt, date_from, date_to)
        stmt = stmt.group_by(Ticket.assigned_to)
        rows = db.execute(stmt).all()

        return [{"agent_id": int(agent_id), "count": int(cnt)} for agent_id, cnt in rows if agent_id is not None]