# DukaanFlow Architecture

## Overview

DukaanFlow is a full-stack prototype with a Next.js frontend and a FastAPI backend. The backend owns authentication, business isolation, validation, and all database writes.

## Request flow

1. The browser stores a JWT after login.
2. API routes resolve the current user and business membership.
3. Queries always filter by `business_id`.
4. Assistant requests go through extraction, validation, and confirmation before any mutation.

## Backend layers

- `app/api`: HTTP routes and status codes
- `app/schemas`: Pydantic request and response models
- `app/services`: orders, inventory, payments, reminders, dashboard, AI pipeline
- `app/models`: SQLAlchemy entities
- `alembic`: migrations

## AI boundary

The LLM or demo extractor returns structured JSON only. `validate_extraction` matches names to this business's customers and products. `confirm_action` is the only assistant path that creates orders, changes stock, or records payments.

## Inventory safety

Confirming an order checks stock first. If any item is short, confirmation fails with HTTP 409. Successful confirmation sets `inventory_deducted=true` so a second confirm cannot deduct again. Cancellation restores stock only if it was deducted.

## Money

Rupee amounts are converted to integer paise. Totals and outstanding balances are integer arithmetic.

## Multi-tenant isolation

A user belongs to a business through `business_members`. Customer, product, order, payment, reminder, and conversation lookups include the current business id. Cross-business ids return 404.

## Demo and live modes

`DEMO_MODE` or a missing API key selects the rule-based provider. Live mode uses an OpenAI-compatible API. The UI banner always shows which mode is active.
