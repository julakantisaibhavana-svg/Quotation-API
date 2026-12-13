from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
router = APIRouter(
    prefix="/api/quotes",
    tags=["Quotations"]
)


# 1. Create a new quotation
@router.post("/", response_model=schemas.QuoteVersionResponse)
def create_quote(
    quote_data: schemas.QuoteCreate,
    db: Session = Depends(get_db)
):
    try:
        # Create main quotation
        new_quote = models.Quote(
            customer_name=quote_data.customer_name,
            service=quote_data.service
        )

        db.add(new_quote)
        db.flush()

        # Create first version
        new_version = models.QuoteVersion(
            quote_id=new_quote.id,
            version_number=1,
            amount=quote_data.amount,
            description=quote_data.description,
            status="Draft"
        )

        db.add(new_version)
        db.commit()
        db.refresh(new_version)

        return new_version

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create quotation"
        )


# 2. Retrieve all quotations
@router.get("/", response_model=list[schemas.QuoteResponse])
def get_all_quotes(db: Session = Depends(get_db)):

    quotes = db.query(models.Quote).all()

    return quotes


# 3. Retrieve one quotation
@router.get("/{quote_id}", response_model=schemas.QuoteResponse)
def get_quote(
    quote_id: int,
    db: Session = Depends(get_db)
):

    quote = db.query(models.Quote).filter(
        models.Quote.id == quote_id
    ).first()

    if quote is None:
        raise HTTPException(
            status_code=404,
            detail="Quotation not found"
        )

    return quote


# 4. Retrieve all versions of a quotation
@router.get(
    "/{quote_id}/versions",
    response_model=list[schemas.QuoteVersionResponse]
)
def get_quote_versions(
    quote_id: int,
    db: Session = Depends(get_db)
):

    quote = db.query(models.Quote).filter(
        models.Quote.id == quote_id
    ).first()

    if quote is None:
        raise HTTPException(
            status_code=404,
            detail="Quotation not found"
        )

    versions = db.query(models.QuoteVersion).filter(
        models.QuoteVersion.quote_id == quote_id
    ).order_by(
        models.QuoteVersion.version_number
    ).all()

    return versions 


from datetime import datetime


# 5. Create a new quotation version
@router.post(
    "/{quote_id}/revise",
    response_model=schemas.QuoteVersionResponse
)
def revise_quote(
    quote_id: int,
    revision_data: schemas.QuoteRevisionCreate,
    db: Session = Depends(get_db)
):

    # Check whether quotation exists
    quote = db.query(models.Quote).filter(
        models.Quote.id == quote_id
    ).first()

    if quote is None:
        raise HTTPException(
            status_code=404,
            detail="Quotation not found"
        )

    # Find the latest version number
    latest_version = db.query(models.QuoteVersion).filter(
        models.QuoteVersion.quote_id == quote_id
    ).order_by(
        models.QuoteVersion.version_number.desc()
    ).first()

    # Generate the next version number
    next_version = latest_version.version_number + 1

    # Create a separate version
    new_version = models.QuoteVersion(
        quote_id=quote_id,
        version_number=next_version,
        amount=revision_data.amount,
        description=revision_data.description,
        status="Draft"
    )

    db.add(new_version)
    db.commit()
    db.refresh(new_version)

    return new_version


# 6. Accept a particular quotation version
@router.post(
    "/{quote_id}/versions/{version_number}/accept",
    response_model=schemas.QuoteVersionResponse
)
def accept_quote(
    quote_id: int,
    version_number: int,
    db: Session = Depends(get_db)
):

    # Find the requested version
    version = db.query(models.QuoteVersion).filter(
        models.QuoteVersion.quote_id == quote_id,
        models.QuoteVersion.version_number == version_number
    ).first()

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Quotation version not found"
        )

    # Preserve an already accepted version
    if version.status == "Accepted":
        return version

    # Mark the selected version as accepted
    version.status = "Accepted"
    version.accepted_at = datetime.utcnow()

    db.commit()
    db.refresh(version)

    return version

