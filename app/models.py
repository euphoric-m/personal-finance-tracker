
from sqlalchemy import Column, Integer, String, Numeric, DateTime
from datetime import datetime, timezone

from app.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    transaction_type = Column(String(20), nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(String(255), nullable=True)
    date = Column(DateTime, default=lambda: datetime.now(timezone.utc))
