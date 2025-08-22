from database import SessionLocal
from models import User, Transaction
from datetime import datetime

db = SessionLocal()
users = [
    User(name="Alice", balance=1000),
    User(name="Bob", balance=500),
    User(name="Charlie", balance=2000)
]
for u in users:
    db.add(u)
db.commit()

transactions = [
    Transaction(from_user_id=1, to_user_id=2, amount=100, category="food", description="lunch", created_at=datetime.utcnow()),
    Transaction(from_user_id=2, to_user_id=3, amount=200, category="gift", description="present", created_at=datetime.utcnow()),
    Transaction(from_user_id=3, to_user_id=1, amount=150, category="salary", description="payment", created_at=datetime.utcnow()),
]
for t in transactions:
    db.add(t)
db.commit()
db.close()
