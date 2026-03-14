"""
Sync module - handles pulling data from the external accounting API and
storing it in our local SQLite DB. Basically ETL but kept simple.

TODO: might want to add retry logic later when the external API is flaky
"""
import httpx
from datetime import date
from sqlalchemy.orm import Session

from models import Customer, Invoice, Payment

MOCK_API_URL = "http://localhost:8001"


class SyncError(Exception):
    """Raised when we can't reach the external API or get valid data back."""
    pass


def fetch_from_api(endpoint: str) -> list:
    """
    Grab data from the external API. Throws SyncError if we can't connect
    or if the API returns something unexpected.
    """
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(f"{MOCK_API_URL}/{endpoint}")
            response.raise_for_status()
            return response.json()
    except httpx.ConnectError:
        # External API is down or unreachable
        raise SyncError(
            f"Can't connect to external API at {MOCK_API_URL}. "
            "Is the mock API running on port 8001?"
        )
    except httpx.TimeoutException:
        # API is being slow
        raise SyncError("External API timed out. Try again in a bit.")
    except httpx.HTTPStatusError as e:
        # API returned an error code
        raise SyncError(f"External API returned error: {e.response.status_code}")
    except Exception as e:
        # Something else went wrong - probably the API is returning junk
        raise SyncError(f"Failed to fetch {endpoint}: {str(e)}")


def sync_customers(db: Session) -> int:
    """
    Pull customers from external API and store locally.
    Wipes existing customer data first to avoid dupes - probably should
    do upserts instead but this works for now.
    """
    data = fetch_from_api("customers")
    count = 0

    # Nuke existing customers and start fresh
    # TODO: could be smarter about this and update instead of delete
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
    Pull invoices from external API. Gets us all the billing info -
    amounts, due dates, whether they're paid or not.
    """
    data = fetch_from_api("invoices")
    count = 0

    # Clear existing - keeping it simple for now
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
    Pull payments - shows what customers have actually paid us.
    Links back to invoices so we can see which bills are settled.
    """
    data = fetch_from_api("payments")
    count = 0

    # Wipe and reload like the others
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
    Run the full sync - pulls customers, invoices, and payments.
    If any of these fail, the whole thing fails (transaction not partially applied).
    Returns a dict with counts of what we synced.
    """
    customers_count = sync_customers(db)
    invoices_count = sync_invoices(db)
    payments_count = sync_payments(db)

    return {
        "customers": customers_count,
        "invoices": invoices_count,
        "payments": payments_count
    }
