import random
from datetime import datetime, timedelta, timezone
from app.database import SessionLocal, engine
from app.models.models import Base, User, FinancialRecord, UserRole, RecordType
from app.middleware.auth import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

db.query(FinancialRecord).delete()
db.query(User).delete()
db.commit()

users = [
    User(name="Admin User", email="admin@finance.com", hashed_password=hash_password("admin123"), role=UserRole.admin),
    User(name="Alice Analyst", email="analyst@finance.com", hashed_password=hash_password("analyst123"), role=UserRole.analyst),
    User(name="Bob Viewer", email="viewer@finance.com", hashed_password=hash_password("viewer123"), role=UserRole.viewer),
]

db.add_all(users)
db.commit()

for u in users:
    db.refresh(u)

admin = users[0]

categories_income = ["Salary", "Freelance", "Investment", "Bonus", "Rental Income"]
categories_expense = ["Rent", "Groceries", "Utilities", "Travel", "Subscriptions", "Healthcare"]

records = []
base_date = datetime.now(timezone.utc)

for i in range(30):
    record_type = random.choice([RecordType.income, RecordType.expense])
    if record_type == RecordType.income:
        category = random.choice(categories_income)
        amount = round(random.uniform(500, 5000), 2)
    else:
        category = random.choice(categories_expense)
        amount = round(random.uniform(50, 1500), 2)

    records.append(FinancialRecord(
        amount=amount,
        type=record_type,
        category=category,
        date=base_date - timedelta(days=random.randint(0, 180)),
        notes=f"Sample {record_type.value} record for {category}",
        created_by=admin.id,
    ))

db.add_all(records)
db.commit()
db.close()

print("✅ Seed complete!")
print("\n📋 Demo credentials:")
print("  Admin   → admin@finance.com    / admin123")
print("  Analyst → analyst@finance.com  / analyst123")
print("  Viewer  → viewer@finance.com   / viewer123")
