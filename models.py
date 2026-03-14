"""
SQLAlchemy models for Paysaathi - our local copy of the accounting data.

We've got three main entities:
- Customer: people/companies who owe us money
- Invoice: bills we've sent them
- Payment: what they've actually paid

The relationships are pretty straightforward - invoices belong to customers,
payments belong to invoices. Nothing fancy here.
"""
from datetime import date
from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Customer(Base):
    """
    Customer - the people/companies we're billing.
    Email is optional but we index it anyway since it's unique.
    """
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)

    # One customer can have many invoices
    invoices = relationship("Invoice", back_populates="customer")


class Invoice(Base):
    """
    Invoice - a bill we've sent to a customer.
    Status can be: paid, unpaid, or overdue. Overdue is set by the external
    system but we also calculate it locally based on due_date.
    """
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, default="unpaid")  # paid, unpaid, overdue
    due_date = Column(Date, nullable=False)

    customer = relationship("Customer", back_populates="invoices")
    # One invoice can have multiple payments (partial payments possible)
    payments = relationship("Payment", back_populates="invoice")


class Payment(Base):
    """
    Payment - money we've received for an invoice.
    Links back to the invoice so we know which bill was paid.
    """
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False)

    invoice = relationship("Invoice", back_populates="payments")
