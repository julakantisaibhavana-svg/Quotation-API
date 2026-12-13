from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models
from app.database import Base, engine, get_db
from app.routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Quotation API",
    description="API for creating quotations, managing versions, and accepting quotations.",
    version="1.0.0",
)

app.include_router(router)


@app.get("/")
def home(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "message": "Welcome to Quotation API",
        "status": "Running successfully",
        "database": "Connected",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Quotation API is working properly",
    }