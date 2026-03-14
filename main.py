"""
FastAPI app for Paysaathi - our little integration service that talks to the
external accounting system. Keeps local copies of customers, invoices, and
payments so we can run some financial queries without hitting the external API
every single time.
"""
from datetime import date
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import init_db, get_db
from sync import sync_all, SyncError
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
    Grab all the data from the external API and stuff it into our local DB.
    Returns counts so we know what got synced. If the external API is down,
    we'll get a friendly error back.
    """
    try:
        result = sync_all(db)
        return {"message": "Sync completed", **result}
    except SyncError as e:
        # API probably down or returning garbage
        raise HTTPException(status_code=503, detail=str(e))


@app.get("/customers/{customer_id}/outstanding-balance")
def get_outstanding_balance(customer_id: int, db: Session = Depends(get_db)):
    """
    Get outstanding balance for a customer.
    Returns sum of unpaid and overdue invoices - basically what they still owe us.
    """
    # Check if customer exists - can't give balance for someone we don't know
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=404,
            detail=f"Hmm, customer {customer_id} doesn't exist in our system. "
                   "Maybe try /sync first to pull in some data?"
        )

    # Calculate outstanding balance (unpaid + overdue invoices)
    # If there are no invoices, sum() returns None, so we default to 0.0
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
    Returns both explicitly overdue ones AND unpaid ones past their due date.
    """
    # Make sure this customer actually exists in our DB
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=404,
            detail=f"Customer {customer_id} not found. Have you synced the data yet?"
        )

    today = date.today()

    # Get overdue invoices (status is 'overdue' OR (status is 'unpaid' AND due_date < today))
    overdue = db.query(Invoice).filter(
        Invoice.customer_id == customer_id,
        (Invoice.status == "overdue") | (
            (Invoice.status == "unpaid") & (Invoice.due_date < today)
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
    Shows total outstanding, total overdue, and breakdown by status.
    """
    # Check if we have any data at all - user might be calling this before syncing
    customer_count = db.query(Customer).count()
    if customer_count == 0:
        # Return a helpful message instead of error - they just need to sync first
        return {
            "total_outstanding": 0.0,
            "total_overdue": 0.0,
            "by_status": {},
            "message": "No data in DB yet. Hit /sync to pull data from the external API!"
        }

    # Total outstanding (all unpaid/overdue invoices)
    total_outstanding = db.query(func.sum(Invoice.amount)).filter(
        Invoice.status.in_(["unpaid", "overdue"])
    ).scalar() or 0.0

    # Total overdue
    today = date.today()
    total_overdue = db.query(func.sum(Invoice.amount)).filter(
        (Invoice.status == "overdue") | (
            (Invoice.status == "unpaid") & (Invoice.due_date < today)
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
