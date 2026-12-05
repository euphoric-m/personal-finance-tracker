
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app import models, schemas

from typing import Literal

from decimal import Decimal
from sqlalchemy import func

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Makena Dev Studio - Personal Finance Tracker",
    description="Track income and expenses.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to Personal Finance Tracker!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/transactions", response_model=schemas.TransactionResponse)
def create_transaction(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(get_db)
):
    transaction_data = transaction.model_dump(exclude_unset=True)

    if transaction_data.get("date") is None:
        transaction_data.pop("date", None)

    new_transaction = models.Transaction(**transaction_data)

    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)

    return new_transaction


@app.get("/transactions", response_model=list[schemas.TransactionResponse])
def get_transactions(
    transaction_type: Literal["income", "expense"] | None = None,
    category: str | None = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    query = db.query(models.Transaction)

    if transaction_type:
        query = query.filter(
            models.Transaction.transaction_type == transaction_type
        )

    if category:
        query = query.filter(
            models.Transaction.category.ilike(f"%{category}%")
        )

    return query.order_by(
        models.Transaction.date.desc()
    ).offset(skip).limit(limit).all()

@app.get("/transactions/{transaction_id}", response_model=schemas.TransactionResponse)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction
@app.put("/transactions/{transaction_id}", response_model=schemas.TransactionResponse)
def update_transaction(
    transaction_id: int,
    transaction_data: schemas.TransactionCreate,
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")

    update_data = transaction_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(transaction, key, value)

    db.commit()
    db.refresh(transaction)

    return transaction


@app.delete("/transactions/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db)
):
    transaction = db.query(models.Transaction).filter(
        models.Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")

    db.delete(transaction)
    db.commit()

    return {"message": "Transaction deleted successfully"}


@app.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    total_income = db.query(
        func.sum(models.Transaction.amount)
    ).filter(
        models.Transaction.transaction_type == "income"
    ).scalar() or Decimal("0.00")

    total_expenses = db.query(
        func.sum(models.Transaction.amount)
    ).filter(
        models.Transaction.transaction_type == "expense"
    ).scalar() or Decimal("0.00")

    balance = total_income - total_expenses

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }
