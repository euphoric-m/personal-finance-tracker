
import csv
from io import StringIO
from decimal import Decimal
from typing import Literal

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app import models, schemas


# Create database tables
models.Base.metadata.create_all(bind=engine)


# Create FastAPI application
app = FastAPI(
    title="Makena Dev Studio - Personal Finance Tracker",
    description="Track income and expenses.",
    version="1.0.0"
)


# Home endpoint
@app.get("/")
def home():
    return {"message": "Welcome to Personal Finance Tracker!"}


# Health check endpoint
@app.get("/health")
def health():
    return {"status": "healthy"}


# Create a transaction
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


# Get all transactions with optional filters and pagination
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


# Export transactions to CSV
# Keep this route before /transactions/{transaction_id}
@app.get("/transactions/export")
def export_transactions(db: Session = Depends(get_db)):
    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Title",
        "Amount",
        "Type",
        "Category",
        "Description",
        "Date"
    ])

    transactions = db.query(models.Transaction).order_by(
        models.Transaction.date.desc()
    ).all()

    for transaction in transactions:
        writer.writerow([
            transaction.id,
            transaction.title,
            transaction.amount,
            transaction.transaction_type,
            transaction.category,
            transaction.description,
            transaction.date.strftime("%Y-%m-%d %H:%M:%S")
            if transaction.date else ""
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=transactions.csv"
        }
    )


# Get one transaction by ID
@app.get(
    "/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse
)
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


# Update a transaction
@app.put(
    "/transactions/{transaction_id}",
    response_model=schemas.TransactionResponse
)
def update_transaction(
    transaction_id: int,
    transaction_data: schemas.TransactionCreate,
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

    update_data = transaction_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(transaction, key, value)

    db.commit()
    db.refresh(transaction)

    return transaction


# Delete a transaction
@app.delete("/transactions/{transaction_id}")
def delete_transaction(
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

    db.delete(transaction)
    db.commit()

    return {"message": "Transaction deleted successfully"}


# Get financial summary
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
