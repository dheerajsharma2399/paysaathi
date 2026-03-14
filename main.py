"""
Main FastAPI application for Paysaathi integration service.
"""
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database import init_db, get_db
from sync import sync_all


app = FastAPI(
    title="Paysaathi",
    description="Integration service for accounting system"
)


@app.on_event("startup")
def startup():
    """Initialize database on startup."""
    init_db()


@app.get("/")
def root():
    """Root endpoint."""
    return {"message": "Paysaathi API running"}


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/sync")
def sync(db: Session = Depends(get_db)):
    """
    Sync all data from external accounting API.
    Returns count of synced records.
    """
    result = sync_all(db)
    return {"message": "Sync completed", **result}
