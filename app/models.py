from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey,
    DateTime, UniqueConstraint, CheckConstraint,
    event, select
)
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
# Main Quotation Table
class Quote(Base):
    __tablename__ = "quotes"

    id = Column(Integer, primary_key=True, index=True)

    customer_name = Column(String, nullable=False)

    service = Column(String, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # One quotation can have multiple versions
    versions = relationship(
        "QuoteVersion",
        back_populates="quote"
    )
class QuoteVersion(Base):
    __tablename__ = "quote_versions"

    id = Column(Integer, primary_key=True, index=True)

    quote_id = Column(
        Integer,
        ForeignKey("quotes.id"),
        nullable=False
    )

    version_number = Column(Integer, nullable=False)

    amount = Column(Float, nullable=False)

    description = Column(String, nullable=True)

    status = Column(String, default="Draft", nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    accepted_at = Column(DateTime, nullable=True)

    # Connect version to its main quotation
    quote = relationship(
        "Quote",
        back_populates="versions"
    )

    # Prevent duplicate version numbers
    __table_args__ = (
        UniqueConstraint(
            "quote_id",
            "version_number",
            name="unique_quote_version"
        ),
        CheckConstraint(
            "amount > 0",
            name="positive_amount"
        ),
        CheckConstraint(
            "version_number > 0",
            name="positive_version"
        )
    )
from sqlalchemy import event, inspect
@event.listens_for(QuoteVersion, "before_update")
def prevent_accepted_version_update(mapper, connection, target):

    saved_status = connection.execute(
        select(QuoteVersion.status).where(
            QuoteVersion.id == target.id
        )
    ).scalar_one()

    if saved_status == "Accepted":
        raise ValueError(
            "Accepted quotation versions cannot be modified"
        )
    
@event.listens_for(QuoteVersion, "before_delete")
def prevent_accepted_version_delete(mapper, connection, target):

    if target.status == "Accepted":
        raise ValueError(
            "Accepted quotation versions cannot be deleted"
        )