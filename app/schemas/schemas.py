from typing import Optional, List
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserRole(str, Enum):
    viewer = "viewer"
    analyst = "analyst"
    admin = "admin"

class RecordType(str, Enum):
    income = "income"
    expense = "expense"

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.viewer

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class RecordCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Amount must be greater than 0")
    type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    date: datetime
    notes: Optional[str] = Field(None, max_length=1000)

class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=1000)

class RecordResponse(BaseModel):
    id: int
    amount: float
    type: RecordType
    category: str
    date: datetime
    notes: Optional[str]
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    model_config = ConfigDict(from_attributes=True)

class PaginatedRecords(BaseModel):
    total: int
    page: int
    page_size: int
    records: List[RecordResponse]

class CategoryTotal(BaseModel):
    category: str
    total: float
    count: int

class MonthlyTrend(BaseModel):
    month: str
    income: float
    expense: float
    net: float

class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    record_count: int
    category_totals: List[CategoryTotal]
    monthly_trends: List[MonthlyTrend]
    recent_records: List[RecordResponse]
