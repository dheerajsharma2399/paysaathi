# Paysaathi - Accounting Integration Service

An integration service that syncs financial data from an external accounting system and exposes useful insights APIs.

## Overview

This service:
- Integrates with an external accounting API (customers, invoices, payments)
- Stores data locally in SQLite for offline access
- Exposes financial insights APIs (outstanding balances, overdue invoices, summary)

## Tech Stack

- **Python** with FastAPI
- **SQLAlchemy** for ORM
- **SQLite** for local storage

## Setup

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Install dependencies
pip install fastapi uvicorn sqlalchemy httpx

# The mock API is included in src/mock_api.py
```

### Running the Services

1. **Start the Mock API** (simulates external accounting system):
```bash
python -m uvicorn src.mock_api:app --reload --port 8001
```

2. **Start the Main App**:
```bash
python -m uvicorn main:app --reload --port 8000
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint |
| `GET` | `/health` | Health check |
| `POST` | `/sync` | Sync data from external API |
| `GET` | `/customers/{id}/outstanding-balance` | Get customer's outstanding balance |
| `GET` | `/customers/{id}/overdue-invoices` | Get customer's overdue invoices |
| `GET` | `/summary` | Get total receivables summary |

## Usage Examples

### 1. Sync Data from External API

```bash
curl -X POST http://localhost:8000/sync
```

Response:
```json
{
  "message": "Sync completed",
  "customers": 3,
  "invoices": 5,
  "payments": 2
}
```

### 2. Get Customer Outstanding Balance

```bash
curl http://localhost:8000/customers/1/outstanding-balance
```

Response:
```json
{
  "customer_id": 1,
  "customer_name": "Acme Corp",
  "outstanding_balance": 2500.0
}
```

### 3. Get Customer Overdue Invoices

```bash
curl http://localhost:8000/customers/1/overdue-invoices
```

### 4. Get Financial Summary

```bash
curl http://localhost:8000/summary
```

## Project Structure

```
paysaathi/
├── main.py          # FastAPI app and endpoints
├── models.py        # SQLAlchemy models
├── database.py      # Database configuration
├── sync.py          # External API sync logic
├── src/
│   └── mock_api.py  # Mock external API (for testing)
└── README.md
```

## Design Decisions

### Database Schema

- **Customer**: Stores customer information (id, name, email)
- **Invoice**: Tracks invoices with amount, status, and due date
- **Payment**: Records payments linked to invoices

### Sync Strategy

The `/sync` endpoint performs a full sync:
1. Fetches all data from external API
2. Clears existing local data
3. Inserts fresh data

This approach ensures data consistency and avoids complex delta tracking.

### Date Handling

Dates from the external API are ISO format strings. They are converted to Python `date` objects for storage and comparison.

## Git History

The project was built in phases with clean commits:

1. `Initial commit` - .gitignore setup
2. `Phase 1` - Database models and FastAPI skeleton
3. `Phase 2` - Sync functionality for external API
4. `Phase 3` - Financial insights endpoints
