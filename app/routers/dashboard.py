from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta, timezone
from app.database import get_db
from app.models.models import FinancialRecord, RecordType, User
from app.schemas.schemas import DashboardSummary, CategoryTotal, MonthlyTrend
from app.middleware.auth import require_analyst_or_admin, require_any_role

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    date_from: Optional[datetime] = Query(None, description="Start date for summary"),
    date_to: Optional[datetime] = Query(None, description="End date for summary"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role),
):
    base_query = db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)
    if date_from:
        base_query = base_query.filter(FinancialRecord.date >= date_from)
    if date_to:
        base_query = base_query.filter(FinancialRecord.date <= date_to)

    income_total = db.query(func.coalesce(func.sum(FinancialRecord.amount), 0)).filter(
        FinancialRecord.is_deleted == False,
        FinancialRecord.type == RecordType.income,
        *( [FinancialRecord.date >= date_from] if date_from else [] ),
        *( [FinancialRecord.date <= date_to] if date_to else [] ),
    ).scalar()

    expense_total = db.query(func.coalesce(func.sum(FinancialRecord.amount), 0)).filter(
        FinancialRecord.is_deleted == False,
        FinancialRecord.type == RecordType.expense,
        *( [FinancialRecord.date >= date_from] if date_from else [] ),
        *( [FinancialRecord.date <= date_to] if date_to else [] ),
    ).scalar()

    record_count = base_query.count()

    category_rows = (
        db.query(
            FinancialRecord.category,
            func.sum(FinancialRecord.amount).label("total"),
            func.count(FinancialRecord.id).label("count"),
        )
        .filter(FinancialRecord.is_deleted == False)
        .group_by(FinancialRecord.category)
        .all()
    )
    category_totals = [
        CategoryTotal(category=str(r.category), total=round(float(r.total), 2), count=int(r.count))
        for r in category_rows
    ]

    six_months_ago = datetime.now(timezone.utc) - timedelta(days=180)
    monthly_rows = (
        db.query(
            func.strftime("%Y-%m", FinancialRecord.date).label("month"),
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label("total"),
        )
        .filter(
            FinancialRecord.is_deleted == False,
            FinancialRecord.date >= six_months_ago,
        )
        .group_by("month", FinancialRecord.type)
        .order_by("month")
        .all()
    )

    monthly_map = {}
    for row in monthly_rows:
        month = str(row.month) if row.month else "unknown"
        if month not in monthly_map:
            monthly_map[month] = {"income": 0.0, "expense": 0.0}
        type_str = getattr(row.type, "value", str(row.type))
        monthly_map[month][type_str] = round(float(row.total), 2)

    monthly_trends = [
        MonthlyTrend(
            month=m,
            income=vals["income"],
            expense=vals["expense"],
            net=round(vals["income"] - vals["expense"], 2),
        )
        for m, vals in sorted(monthly_map.items())
    ]

    recent = (
        db.query(FinancialRecord)
        .filter(FinancialRecord.is_deleted == False)
        .order_by(FinancialRecord.date.desc())
        .limit(5)
        .all()
    )

    return DashboardSummary(
        total_income=round(float(income_total), 2),
        total_expenses=round(float(expense_total), 2),
        net_balance=round(float(income_total) - float(expense_total), 2),
        record_count=record_count,
        category_totals=category_totals,
        monthly_trends=monthly_trends,
        recent_records=recent,
    )

@router.get("/insights", tags=["Dashboard"])
def get_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_admin),
):
    top_expense_cat = (
        db.query(
            FinancialRecord.category,
            func.sum(FinancialRecord.amount).label("total"),
        )
        .filter(FinancialRecord.is_deleted == False, FinancialRecord.type == RecordType.expense)
        .group_by(FinancialRecord.category)
        .order_by(func.sum(FinancialRecord.amount).desc())
        .first()
    )

    top_income_cat = (
        db.query(
            FinancialRecord.category,
            func.sum(FinancialRecord.amount).label("total"),
        )
        .filter(FinancialRecord.is_deleted == False, FinancialRecord.type == RecordType.income)
        .group_by(FinancialRecord.category)
        .order_by(func.sum(FinancialRecord.amount).desc())
        .first()
    )

    avg_amount = db.query(func.avg(FinancialRecord.amount)).filter(
        FinancialRecord.is_deleted == False
    ).scalar()

    now = datetime.now(timezone.utc)
    this_month = f"{now.year}-{now.month:02d}"
    last_month_dt = (now.replace(day=1) - timedelta(days=1))
    last_month = f"{last_month_dt.year}-{last_month_dt.month:02d}"

    def month_net(month_str: str) -> float:
        rows = (
            db.query(FinancialRecord.type, func.sum(FinancialRecord.amount).label("total"))
            .filter(
                FinancialRecord.is_deleted == False,
                func.strftime("%Y-%m", FinancialRecord.date) == month_str,
            )
            .group_by(FinancialRecord.type)
            .all()
        )
        totals = {getattr(r.type, "value", str(r.type)): float(r.total) for r in rows}
        return round(totals.get("income", 0.0) - totals.get("expense", 0.0), 2)

    return {
        "top_expense_category": {
            "category": top_expense_cat.category if top_expense_cat else None,
            "total": round(float(top_expense_cat.total), 2) if top_expense_cat else 0,
        },
        "top_income_category": {
            "category": top_income_cat.category if top_income_cat else None,
            "total": round(float(top_income_cat.total), 2) if top_income_cat else 0,
        },
        "average_transaction_amount": round(float(avg_amount or 0), 2),
        "this_month_net": month_net(this_month),
        "last_month_net": month_net(last_month),
    }
