from typing import Annotated
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.deps import require_role
from app.services.metrics_service import MetricsService

router = APIRouter(prefix="/metrics", tags=["Metrics"])


@router.get(
    "/tickets-by-status",
    dependencies=[Depends(require_role("admin", "agent"))],
)
def tickets_by_status(
    db: Annotated[Session, Depends(get_db)],
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
):
    return MetricsService.tickets_by_status(db, date_from=date_from, date_to=date_to)


@router.get(
    "/avg-resolution-time",
    dependencies=[Depends(require_role("admin", "agent"))],
)
def avg_resolution_time_seconds(
    db: Annotated[Session, Depends(get_db)],
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
):
    return {
        "avg_resolution_time_seconds": MetricsService.avg_resolution_time_seconds(
            db, date_from=date_from, date_to=date_to
        )
    }


@router.get(
    "/tickets-by-agent",
    dependencies=[Depends(require_role("admin", "agent"))],
)
def tickets_by_agent(
    db: Annotated[Session, Depends(get_db)],
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
):
    return MetricsService.tickets_by_agent(db, date_from=date_from, date_to=date_to)
