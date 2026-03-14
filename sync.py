"""
Sync module for fetching data from external accounting API and storing in local DB.
"""
import httpx
from datetime import date
from sqlalchemy.orm import Session

from models import Customer, Invoice, Payment

MOCK_API_URL = "http://localhost:8001"


def fetch_from_api(endpoint: str) -> list:
    """Fetch data from external API endpoint."""
    with httpx.Client() as client:
        response = client.get(f"{MOCK_API_URL}/{endpoint}")
        response.raise_for_status()
        return response.json()


def sync_customers(db: Session) -> int:
    """
    Sync customers from external API.
    Returns count of synced customers.
    """
    data = fetch_from_api("customers")
    count = 0

    # Clear existing customers to avoid duplicates
    db.query(Customer).delete()

    for item in data:
        customer = Customer(
            id=item["id"],
            name=item["name"],
            email=item.get("email")
        )
        db.add(customer)
        count += 1

    db.commit()
    return count


def sync_invoices(db: Session) -> int:
    """
    Sync invoices from external API.
    Returns count of synced invoices.
    """
    data = fetch_from_api("invoices")
    count = 0

    # Clear existing invoices to avoid duplicates
    db.query(Invoice).delete()

    for item in data:
        invoice = Invoice(
            id=item["id"],
            customer_id=item["customer_id"],
            amount=item["amount"],
            status=item.get("status", "unpaid"),
            due_date=date.fromisoformat(item["due_date"])
        )
        db.add(invoice)
        count += 1

    db.commit()
    return count


def sync_payments(db: Session) -> int:
    """
    Sync payments from external API.
    Returns count of synced payments.
    """
    data = fetch_from_api("payments")
    count = 0

    # Clear existing payments to avoid duplicates
    db.query(Payment).delete()

    for item in data:
        payment = Payment(
            id=item["id"],
            invoice_id=item["invoice_id"],
            amount=item["amount"],
            date=date.fromisoformat(item["date"])
        )
        db.add(payment)
        count += 1

    db.commit()
    return count


def sync_all(db: Session) -> dict:
    """
    Perform full sync of all data from external API.
    Returns summary of synced records.
    """
    customers_count = sync_customers(db)
    invoices_count = sync_invoices(db)
    payments_count = sync_payments(db)

    return {
        "customers": customers_count,
        "invoices": invoices_count,
        "payments": payments_count
    }
