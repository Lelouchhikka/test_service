from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import models
import crud
import database
import llm
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# User CRUD
@app.post("/users")
def create_user(user: models.UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db, user)

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.patch("/users/{user_id}")
def update_user(user_id: int, user: models.UserUpdate, db: Session = Depends(get_db)):
    return crud.update_user(db, user_id, user)

@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    return crud.delete_user(db, user_id)

# Transactions
@app.post("/transactions")
def create_transaction(tx: models.TransactionCreate, db: Session = Depends(get_db)):
    return crud.create_transaction(db, tx)

@app.get("/users/{user_id}/transactions")
def get_user_transactions(user_id: int, direction: str = None, db: Session = Depends(get_db)):
    return crud.get_user_transactions(db, user_id, direction)

# LLM Report
@app.get("/reports/summary")
def get_report(user_id: int, period: str = "last_30d", db: Session = Depends(get_db)):
    txs = crud.get_transactions_for_report(db, user_id, period)
    return llm.generate_report(txs)
