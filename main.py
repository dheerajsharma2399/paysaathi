"""
Main FastAPI application for Paysaathi integration service.
"""
from datetime import date
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import init_db, get_db
from sync import sync_all
from models import Customer, Invoice, Payment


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


@app.get("/customers/{customer_id}/outstanding-balance")
def get_outstanding_balance(customer_id: int, db: Session = Depends(get_db)):
    """
    Get outstanding balance for a customer.
    Returns sum of unpaid and overdue invoices.
    """
    # Check if customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Calculate outstanding balance (unpaid + overdue invoices)
    outstanding = db.query(func.sum(Invoice.amount)).filter(
        Invoice.customer_id == customer_id,
        Invoice.status.in_(["unpaid", "overdue"])
    ).scalar()

    return {
        "customer_id": customer_id,
        "customer_name": customer.name,
        "outstanding_balance": outstanding or 0.0
    }


@app.get("/customers/{customer_id}/overdue-invoices")
def get_overdue_invoices(customer_id: int, db: Session = Depends(get_db)):
    """
    Get list of overdue invoices for a customer.
    """
    # Check if customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    today = date.today()

    # Get overdue invoices (status is 'overdue' OR due_date < today with status 'unpaid')
    overdue = db.query(Invoice).filter(
        Invoice.customer_id == customer_id,
        (Invoice.status == "overdue") | (
            Invoice.status == "unpaid" & (Invoice.due_date < today)
        )
    ).all()

    return {
        "customer_id": customer_id,
        "customer_name": customer.name,
        "overdue_invoices": [
            {
                "id": inv.id,
                "amount": inv.amount,
                "due_date": inv.due_date.isoformat(),
                "status": inv.status
            }
            for inv in overdue
        ]
    }


@app.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    """
    Get financial summary of all receivables.
    """
    # Total outstanding (all unpaid/overdue invoices)
    total_outstanding = db.query(func.sum(Invoice.amount)).filter(
        Invoice.status.in_(["unpaid", "overdue"])
    ).scalar() or 0.0

    # Total overdue
    today = date.today()
    total_overdue = db.query(func.sum(Invoice.amount)).filter(
        (Invoice.status == "overdue") | (
            Invoice.status == "unpaid" & (Invoice.due_date < today)
        )
    ).scalar() or 0.0

    # Count by status
    status_counts = db.query(Invoice.status, func.sum(Invoice.amount)).group_by(
        Invoice.status
    ).all()

    return {
        "total_outstanding": total_outstanding,
        "total_overdue": total_overdue,
        "by_status": {status: amount for status, amount in status_counts}
    }
