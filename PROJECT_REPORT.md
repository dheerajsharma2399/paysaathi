# Project Report: Paysaathi Integration Service

## Executive Summary

Built an integration service that syncs data from an external accounting API and exposes financial insights. Completed in approximately 2-3 hours of development time.

## Requirements Met

| Requirement | Status |
|-------------|--------|
| Integrate with external API endpoints | ✅ Done |
| Fetch and store customer/invoice/payment data | ✅ Done |
| Design database schema | ✅ Done |
| Expose financial insights APIs | ✅ Done |

## Decisions Made

### 1. Database Schema Design

**Choice:** SQLAlchemy ORM with SQLite

**Reasoning:**
- SQLAlchemy provides clean Python abstractions
- Relationships are easy to define and query
- SQLite requires zero setup - perfect for assignment/demo

**Trade-offs:**
- No migrations (just re-creates tables)
- Not ideal for concurrent writes in production
- For a real system I'd probably use PostgreSQL

### 2. Sync Strategy

**Choice:** Manual full-sync (delete + reinsert)

**Reasoning:**
- Simplest to implement
- Avoids complex delta detection
- No risk of stale data

**Trade-offs:**
- Not efficient for large datasets
- Brief window where DB is empty during sync
- Would need change detection for production

### 3. API Design

**Choice:** RESTful endpoints with clear resource-based URLs

**Reasoning:**
- Follows standard conventions
- Self-documenting URLs
- Easy to understand what each does

**Endpoints:**
- `/sync` - manual trigger (not automatic on startup)
- `/customers/{id}/outstanding-balance` - specific customer insight
- `/customers/{id}/overdue-invoices` - detailed view
- `/summary` - overall view

### 4. Error Handling

**Choice:** Graceful degradation with helpful messages

**Reasoning:**
- Users shouldn't see stack traces
- Error messages should suggest how to fix
- External API failures shouldn't crash our service

## Implementation Details

### Files Created

| File | Purpose |
|------|---------|
| database.py | SQLAlchemy setup and session management |
| models.py | ORM models (Customer, Invoice, Payment) |
| sync.py | ETL logic for external API |
| main.py | FastAPI app and endpoints |
| src/mock_api.py | Mock external API for testing |

### Git History

Clean, incremental commits:

1. Initial commit - .gitignore
2. Phase 1 - Database models and FastAPI skeleton
3. Phase 2 - Sync functionality
4. Phase 3 - Financial insights endpoints
5. Expanded mock data
6. Refactored code with error handling

## Testing

All endpoints tested with curl:

- Health check works
- Sync pulls 10 customers, 24 invoices, 11 payments
- Outstanding balance calculations correct
- Overdue invoice detection working
- Summary shows totals by status

## Edge Cases Handled

1. **External API unavailable** - Returns 503 with helpful message
2. **Empty database** - Summary returns zeros with message, customer endpoints return 404
3. **Invalid customer ID** - FastAPI validates type, we validate existence
4. **No outstanding balance** - Returns 0 instead of null

## What I'd Do Different

In a production environment:

1. Use proper migrations (Alembic)
2. Implement incremental sync (not full delete)
3. Add request logging
4. Add rate limiting
5. Use PostgreSQL instead of SQLite
6. Add authentication
7. Add pagination for large result sets

## Conclusion

The service fulfills all core requirements in a clean, understandable way. Code is organized with clear separation of concerns. Error handling makes it usable even when things go wrong.
