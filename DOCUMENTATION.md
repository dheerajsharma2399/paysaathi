# Paysaathi - Integration Service Documentation

## Overview

So I built this little integration service for a take-home assignment. The basic idea was to pull data from an external accounting system, store it locally, and expose some useful financial endpoints. Nothing too fancy but it works.

## Why This Architecture

### Python + FastAPI
I went with FastAPI because it's quick to set up and automatically generates docs. Plus it plays nice with SQLAlchemy which I used for the ORM. Could have used Flask or Django but FastAPI felt right for this size of project.

### SQLite
For the database I chose SQLite because:
1. Zero configuration needed - it's just a file
2. Good enough for this use case since we're not dealing with millions of records
3. Easy to inspect the data manually if needed

The assignment said we're "free to choose" so I picked what seemed simplest.

### Why Not Real-time Sync?
I went with a manual sync approach (you call POST /sync) instead of always hitting the external API. Reasons:
- The external API might go down - we still want to work with cached data
- Fewer API calls = less chance of hitting rate limits
- User has control over when data gets updated

## How The Pieces Fit Together

### database.py
This is just the boilerplate for SQLAlchemy. Sets up the engine, creates a session maker, and gives us a dependency function for FastAPI. The `check_same_thread=False` is needed because FastAPI runs things in different threads.

### models.py
Three simple models:
- **Customer** - id, name, email. Not much to it.
- **Invoice** - links to customer, has amount, status (paid/unpaid/overdue), and due_date. Status is just a string, maybe should have used an enum but whatever.
- **Payment** - links to invoice, has amount and date

The relationships are straightforward: customer has many invoices, invoice has many payments.

### sync.py
This is where the magic happens. It fetches from the external API and stuffs it in our DB.

Main functions:
- `fetch_from_api(endpoint)` - grabs data from the mock API. Has error handling for when the API is down or returns junk.
- `sync_customers()` - wipes existing customers and reloads from API
- `sync_invoices()` - same thing for invoices
- `sync_payments()` - same for payments
- `sync_all()` - runs all three in sequence

I chose to delete and re-insert rather than do upserts. Simpler code, works fine for this assignment. Would need proper upserts in production though.

### main.py
The FastAPI app with all the endpoints:

| Endpoint | What it does |
|----------|-------------|
| GET / | Root endpoint, just confirms we're running |
| GET /health | Health check |
| POST /sync | Calls sync_all() to pull data |
| GET /customers/{id}/outstanding-balance | Sum of unpaid + overdue for a customer |
| GET /customers/{id}/overdue-invoices | List of overdue invoices |
| GET /summary | Total receivables across all customers |

## Edge Cases I Thought About

### External API Down
If the API at localhost:8001 isn't running, sync will fail with a 503 error. The error message actually tells you to check if the mock API is running - helpful for debugging.

### Empty Database
If you call the insight endpoints before ever running /sync, you get a 404 because there's no customer. I added a check in /summary that returns zeros with a helpful message instead of an error. For the customer-specific endpoints, it still 404s but the message suggests running /sync first.

### Invalid Customer ID
FastAPI validates that customer_id is an integer. If you pass something weird you get a validation error automatically. If the ID is valid but doesn't exist in our DB, we return 404 with a message.

### No Outstanding Balance
If a customer has no unpaid/overdue invoices, the sum returns None. I handled this by doing `outstanding or 0.0` so we return 0 instead of null. Minor but important for clients consuming this API.

## Things That Could Be Better

Honestly this is pretty basic. Some things I'd change in production:

1. **Proper upserts** - currently we delete everything and reload. Works but inefficient.
2. **Retry logic** - if the external API is slow or temporarily down
3. **Partial sync** - maybe you only want to sync invoices, not everything
4. **Timestamp tracking** - when did we last sync?
5. **Logging** - right now errors just go to console
6. **Pagination** - what if there are 10,000 invoices?

But for the assignment scope, this seemed appropriate.

## Running It

```bash
# Terminal 1 - start the mock API
python -m uvicorn src.mock_api:app --port 8001

# Terminal 2 - start our app
python -m uvicorn main:app --port 8000

# Sync data
curl -X POST http://localhost:8000/sync

# Test endpoints
curl http://localhost:8000/customers/1/outstanding-balance
curl http://localhost:8000/summary
```

## Tech Stack

- Python 3.13
- FastAPI (web framework)
- SQLAlchemy (ORM)
- SQLite (database)
- httpx (HTTP client for API calls)

All pretty standard stuff. No fancy frameworks or controversial choices.
