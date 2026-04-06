from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.models.models import FinancialRecord, User
from app.schemas.schemas import RecordCreate, RecordUpdate, RecordResponse, PaginatedRecords
from app.middleware.auth import require_analyst_or_admin, require_admin, require_any_role

router = APIRouter(prefix="/records", tags=["Financial Records"])

def get_record_or_404(record_id: int, db: Session) -> FinancialRecord:
    record = db.query(FinancialRecord).filter(
        FinancialRecord.id == record_id,
        FinancialRecord.is_deleted == False
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record

@router.post("/", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_admin),
):
    record = FinancialRecord(
        **payload.model_dump(),
        created_by=current_user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

@router.get("/", response_model=PaginatedRecords)
def list_records(
    type: Optional[str] = Query(None, description="Filter by type: income or expense"),
    category: Optional[str] = Query(None, description="Filter by category"),
    date_from: Optional[datetime] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[datetime] = Query(None, description="Filter to date (ISO format)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Records per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role),
):
    query = db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)

    if type:
        if type not in ["income", "expense"]:
            raise HTTPException(status_code=400, detail="type must be 'income' or 'expense'")
        query = query.filter(FinancialRecord.type == type)

    if category:
        query = query.filter(FinancialRecord.category.ilike(f"%{category}%"))

    if date_from:
        query = query.filter(FinancialRecord.date >= date_from)

    if date_to:
        query = query.filter(FinancialRecord.date <= date_to)

    total = query.count()
    records = query.order_by(FinancialRecord.date.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return PaginatedRecords(total=total, page=page, page_size=page_size, records=records)

@router.get("/{record_id}", response_model=RecordResponse)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role),
):
    return get_record_or_404(record_id, db)

@router.patch("/{record_id}", response_model=RecordResponse)
def update_record(
    record_id: int,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_admin),
):
    record = get_record_or_404(record_id, db)

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record

@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    record = get_record_or_404(record_id, db)
    record.is_deleted = True
    db.commit()
