
from fastapi import FastAPI
from app.database import engine, Base
from app import models
from app.routes import router

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI(
    title="Quotation API",
    description="API for creating quotations, managing versions, and accepting quotations.",
    version="1.0.0"
)

# Register quotation routes
app.include_router(router)


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Quotation API",
        "status": "Running successfully",
        "database": "Connected"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Quotation API is working properly"
    }
