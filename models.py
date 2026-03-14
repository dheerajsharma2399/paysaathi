"""
SQLAlchemy models for Paysaathi integration service.

Models:
    - Customer: Represents customers in the accounting system
    - Invoice: Represents invoices linked to customers
    - Payment: Represents payments linked to invoices
"""
from datetime import date
from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Customer(Base):
    """
    Customer model representing entities in the accounting system.
    """
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)

    invoices = relationship("Invoice", back_populates="customer")


class Invoice(Base):
    """
    Invoice model representing invoices linked to customers.
    """
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String, default="unpaid")  # paid, unpaid, overdue
    due_date = Column(Date, nullable=False)

    customer = relationship("Customer", back_populates="invoices")
    payments = relationship("Payment", back_populates="invoice")


class Payment(Base):
    """
    Payment model representing payments linked to invoices.
    """
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False)

    invoice = relationship("Invoice", back_populates="payments")
