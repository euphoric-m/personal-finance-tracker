
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class TransactionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    transaction_type: Literal["income", "expense"]
    category: str = Field(min_length=1, max_length=50)
    description: str | None = None
    date: datetime | None = None


class TransactionResponse(BaseModel):
    id: int
    title: str
    amount: Decimal
    transaction_type: str
    category: str
    description: str | None
    date: datetime

    model_config = ConfigDict(from_attributes=True)
