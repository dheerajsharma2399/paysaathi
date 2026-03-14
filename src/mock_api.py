"""
Mock External Accounting API Service
Simulates external system with customers, invoices, payments endpoints.
"""
from datetime import date, timedelta
from fastapi import FastAPI

app = FastAPI()

# Sample data
customers = [
    {"id": 1, "name": "Acme Corp", "email": "billing@acme.com"},
    {"id": 2, "name": "TechStart Inc", "email": "accounts@techstart.io"},
    {"id": 3, "name": "Global Services", "email": "ap@globalservices.com"},
    {"id": 4, "name": "Delta Solutions", "email": "finance@deltasolutions.com"},
    {"id": 5, "name": "Omega Technologies", "email": "accounts@omegatech.io"},
    {"id": 6, "name": "Pinnacle Consulting", "email": "billing@pinnacleconsulting.com"},
    {"id": 7, "name": "Quantum Dynamics", "email": "ap@quantumdyn.com"},
    {"id": 8, "name": "Stellar Industries", "email": "finance@stellarind.com"},
    {"id": 9, "name": "Apex Logistics", "email": "billing@apexlogistics.com"},
    {"id": 10, "name": "Vertex Media", "email": "accounts@vertexmedia.com"},
]

today = date.today()

invoices = [
    # Customer 1 - Acme Corp
    {"id": 101, "customer_id": 1, "amount": 1500.00, "status": "paid", "due_date": (today - timedelta(days=10)).isoformat()},
    {"id": 102, "customer_id": 1, "amount": 2500.00, "status": "overdue", "due_date": (today - timedelta(days=35)).isoformat()},
    {"id": 106, "customer_id": 1, "amount": 3200.00, "status": "unpaid", "due_date": (today + timedelta(days=15)).isoformat()},

    # Customer 2 - TechStart Inc
    {"id": 103, "customer_id": 2, "amount": 800.00, "status": "unpaid", "due_date": (today + timedelta(days=5)).isoformat()},
    {"id": 104, "customer_id": 2, "amount": 3200.00, "status": "overdue", "due_date": (today - timedelta(days=60)).isoformat()},

    # Customer 3 - Global Services
    {"id": 105, "customer_id": 3, "amount": 500.00, "status": "paid", "due_date": (today - timedelta(days=20)).isoformat()},
    {"id": 107, "customer_id": 3, "amount": 1800.00, "status": "overdue", "due_date": (today - timedelta(days=45)).isoformat()},

    # Customer 4 - Delta Solutions
    {"id": 108, "customer_id": 4, "amount": 4200.00, "status": "paid", "due_date": (today - timedelta(days=30)).isoformat()},
    {"id": 109, "customer_id": 4, "amount": 6500.00, "status": "paid", "due_date": (today - timedelta(days=15)).isoformat()},
    {"id": 110, "customer_id": 4, "amount": 2800.00, "status": "unpaid", "due_date": (today + timedelta(days=20)).isoformat()},

    # Customer 5 - Omega Technologies
    {"id": 111, "customer_id": 5, "amount": 9500.00, "status": "overdue", "due_date": (today - timedelta(days=90)).isoformat()},
    {"id": 112, "customer_id": 5, "amount": 1500.00, "status": "overdue", "due_date": (today - timedelta(days=25)).isoformat()},
    {"id": 113, "customer_id": 5, "amount": 2200.00, "status": "unpaid", "due_date": (today + timedelta(days=10)).isoformat()},

    # Customer 6 - Pinnacle Consulting
    {"id": 114, "customer_id": 6, "amount": 3500.00, "status": "paid", "due_date": (today - timedelta(days=5)).isoformat()},
    {"id": 115, "customer_id": 6, "amount": 4100.00, "status": "paid", "due_date": (today - timedelta(days=12)).isoformat()},
    {"id": 116, "customer_id": 6, "amount": 1800.00, "status": "unpaid", "due_date": (today + timedelta(days=25)).isoformat()},

    # Customer 7 - Quantum Dynamics
    {"id": 117, "customer_id": 7, "amount": 7200.00, "status": "overdue", "due_date": (today - timedelta(days=55)).isoformat()},
    {"id": 118, "customer_id": 7, "amount": 1500.00, "status": "paid", "due_date": (today - timedelta(days=8)).isoformat()},

    # Customer 8 - Stellar Industries
    {"id": 119, "customer_id": 8, "amount": 2800.00, "status": "paid", "due_date": (today - timedelta(days=40)).isoformat()},
    {"id": 120, "customer_id": 8, "amount": 3200.00, "status": "unpaid", "due_date": (today + timedelta(days=3)).isoformat()},

    # Customer 9 - Apex Logistics
    {"id": 121, "customer_id": 9, "amount": 5500.00, "status": "overdue", "due_date": (today - timedelta(days=70)).isoformat()},
    {"id": 122, "customer_id": 9, "amount": 1200.00, "status": "paid", "due_date": (today - timedelta(days=2)).isoformat()},

    # Customer 10 - Vertex Media
    {"id": 123, "customer_id": 10, "amount": 4800.00, "status": "paid", "due_date": (today - timedelta(days=18)).isoformat()},
    {"id": 124, "customer_id": 10, "amount": 2100.00, "status": "paid", "due_date": (today - timedelta(days=25)).isoformat()},
]

payments = [
    # Payments for Customer 1 - Acme Corp
    {"id": 1, "invoice_id": 101, "amount": 1500.00, "date": (today - timedelta(days=5)).isoformat()},

    # Payments for Customer 3 - Global Services
    {"id": 2, "invoice_id": 105, "amount": 500.00, "date": (today - timedelta(days=15)).isoformat()},

    # Payments for Customer 4 - Delta Solutions
    {"id": 3, "invoice_id": 108, "amount": 4200.00, "date": (today - timedelta(days=25)).isoformat()},
    {"id": 4, "invoice_id": 109, "amount": 6500.00, "date": (today - timedelta(days=10)).isoformat()},

    # Payments for Customer 6 - Pinnacle Consulting
    {"id": 5, "invoice_id": 114, "amount": 3500.00, "date": (today - timedelta(days=3)).isoformat()},
    {"id": 6, "invoice_id": 115, "amount": 4100.00, "date": (today - timedelta(days=8)).isoformat()},

    # Payments for Customer 7 - Quantum Dynamics
    {"id": 7, "invoice_id": 118, "amount": 1500.00, "date": (today - timedelta(days=5)).isoformat()},

    # Payments for Customer 8 - Stellar Industries
    {"id": 8, "invoice_id": 119, "amount": 2800.00, "date": (today - timedelta(days=35)).isoformat()},

    # Payments for Customer 9 - Apex Logistics
    {"id": 9, "invoice_id": 122, "amount": 1200.00, "date": (today - timedelta(days=1)).isoformat()},

    # Payments for Customer 10 - Vertex Media
    {"id": 10, "invoice_id": 123, "amount": 4800.00, "date": (today - timedelta(days=15)).isoformat()},
    {"id": 11, "invoice_id": 124, "amount": 2100.00, "date": (today - timedelta(days=20)).isoformat()},
]


# Customers
@app.get("/customers")
def get_customers():
    return customers

@app.get("/customers/{customer_id}")
def get_customer(customer_id: int):
    return next((c for c in customers if c["id"] == customer_id), None)


# Invoices
@app.get("/invoices")
def get_invoices():
    return invoices

@app.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int):
    return next((i for i in invoices if i["id"] == invoice_id), None)


# Payments
@app.get("/payments")
def get_payments():
    return payments

@app.get("/payments/{payment_id}")
def get_payment(payment_id: int):
    return next((p for p in payments if p["id"] == payment_id), None)
