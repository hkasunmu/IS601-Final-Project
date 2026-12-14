"""Authenticated statistics for the user's own saved calculations."""
from collections import Counter
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.jwt_routes import get_current_user
from app.models import Calculation
from app.users import get_session

router = APIRouter(prefix="/reports", tags=["Reports"])
OPERATIONS = ("Add", "Sub", "Multiply", "Divide")


class CalculationReport(BaseModel):
    total_calculations: int = Field(ge=0)
    average_first_operand: float | None = None
    average_second_operand: float | None = None
    average_result: float | None = None
    operation_counts: dict[str, int]
    most_used_operation: str | None = None


def build_report(calculations: list[Any]) -> CalculationReport:
    """Pure reporting logic, separately testable without a database."""
    total = len(calculations)
    counts = Counter(item.type for item in calculations)
    operation_counts = {operation: counts.get(operation, 0) for operation in OPERATIONS}

    if total == 0:
        return CalculationReport(
            total_calculations=0,
            operation_counts=operation_counts,
        )

    results = [item.result for item in calculations if item.result is not None]
    most_used = max(OPERATIONS, key=lambda operation: operation_counts[operation])

    return CalculationReport(
        total_calculations=total,
        average_first_operand=round(sum(item.a for item in calculations) / total, 2),
        average_second_operand=round(sum(item.b for item in calculations) / total, 2),
        average_result=round(sum(results) / len(results), 2) if results else None,
        operation_counts=operation_counts,
        most_used_operation=most_used,
    )


@router.get("/summary", response_model=CalculationReport)
def get_calculation_report(
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    # SECURITY: every query must be filtered to the authenticated user.
    records = session.scalars(
        select(Calculation).where(Calculation.user_id == current_user["id"])
    ).all()
    return build_report(records)
