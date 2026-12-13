
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# Request schema for creating a quotation
class QuoteCreate(BaseModel):
    customer_name: str = Field(
        min_length=2,
        max_length=100
    )

    service: str = Field(
        min_length=2,
        max_length=200
    )

    amount: float = Field(gt=0)

    description: Optional[str] = None


# Response schema for quotation version
class QuoteVersionResponse(BaseModel):
    id: int
    quote_id: int
    version_number: int
    amount: float
    description: Optional[str]
    status: str
    created_at: datetime
    accepted_at: Optional[datetime]

    model_config = {"from_attributes": True}


# Response schema for quotation
class QuoteResponse(BaseModel):
    id: int
    customer_name: str
    service: str
    created_at: datetime

    model_config = {"from_attributes": True}


# Request schema for creating a new quotation version
class QuoteRevisionCreate(BaseModel):

    amount: float = Field(gt=0)

    description: Optional[str] = None
