"""
Main FastAPI application for Paysaathi integration service.
"""
from fastapi import FastAPI
from database import init_db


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
