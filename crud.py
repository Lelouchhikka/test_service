from sqlalchemy.orm import Session
import models
from fastapi import HTTPException
from sqlalchemy import or_, and_
from datetime import datetime, timedelta

def create_user(db: Session, user: models.UserCreate):
    db_user = models.User(name=user.name, balance=user.balance)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def update_user(db: Session, user_id: int, user: models.UserUpdate):
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.name:
        db_user.name = user.name
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(db_user)
    db.commit()
    return {"ok": True}

def create_transaction(db: Session, tx: models.TransactionCreate):
    from_user = get_user(db, tx.from_user_id)
    to_user = get_user(db, tx.to_user_id)
    if not from_user or not to_user:
        raise HTTPException(status_code=404, detail="User not found")
    if from_user.balance < tx.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    # Атомарность
    from_user.balance -= tx.amount
    to_user.balance += tx.amount
    db_tx = models.Transaction(
        from_user_id=tx.from_user_id,
        to_user_id=tx.to_user_id,
        amount=tx.amount,
        category=tx.category,
        description=tx.description,
        created_at=datetime.utcnow()
    )
    db.add(db_tx)
    db.commit()
    db.refresh(db_tx)
    return db_tx

def get_user_transactions(db: Session, user_id: int, direction: str = None):
    q = db.query(models.Transaction)
    if direction == "in":
        q = q.filter(models.Transaction.to_user_id == user_id)
    elif direction == "out":
        q = q.filter(models.Transaction.from_user_id == user_id)
    else:
        q = q.filter(or_(models.Transaction.from_user_id == user_id, models.Transaction.to_user_id == user_id))
    return q.order_by(models.Transaction.created_at.desc()).all()

def get_transactions_for_report(db: Session, user_id: int, period: str):
    # Пример: last_30d
    since = datetime.utcnow() - timedelta(days=30)
    return db.query(models.Transaction).filter(
        and_(models.Transaction.created_at >= since,
             or_(models.Transaction.from_user_id == user_id, models.Transaction.to_user_id == user_id))
    ).all()
