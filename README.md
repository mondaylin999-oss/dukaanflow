# DukaanFlow

**Your Business Speaks. AI Gets the Work Done.**

DukaanFlow is an AI-powered operating assistant for small businesses. It turns voice messages, customer orders, inventory updates, payment records, and shop conversations into organized operations.

This repository is a hackathon prototype for the India AI Fest problem statement **AI Operating Layer for Small Businesses — DukaanFlow**.

## Problem statement

Small grocery shops, retailers, wholesalers, and distributors still run daily work through phone calls, WhatsApp-style messages, notebooks, and memory. Orders, stock, and unpaid balances get mixed together. Many owners prefer speaking over using complicated software, and some work with limited connectivity or prefer Hindi over English.

## Proposed solution

A shop owner can type or speak a natural instruction such as:

> Tomorrow, send 20 kg of rice and 10 kg of onions to Raj.

DukaanFlow extracts the order, checks stock, asks for missing details, shows a structured preview, and only then saves the order after confirmation. Inventory and customer balances update from backend transactions, not from the language model.

## Key features

- Business dashboard with sales, orders, low stock, outstanding payments, and a daily summary
- Text, audio upload, and browser microphone assistant
- Structured extraction for orders, stock, payments, and shop questions
- Clarification when units or other required fields are missing
- Order review, confirmation, status tracking, and history
- Inventory with auditable stock movements and no silent negative stock
- Customer profiles, payment recording, and outstanding balances
- In-app reminders for deliveries, pending orders, payments, and low stock
- Insights calculated from database records
- English and Hindi interface labels
- Clearly labeled demo mode when no live AI key is configured

## System architecture

```
Browser (Next.js)
    -> FastAPI REST API
        -> Auth / business isolation
        -> AI extraction provider (live LLM or labeled demo fallback)
        -> Pydantic validation
        -> User confirmation
        -> SQLAlchemy transaction
        -> PostgreSQL or SQLite
```

The language model never writes to the database.

## Technology stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS, Lucide
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic
- Database: PostgreSQL, with SQLite as a local fallback
- AI: OpenAI-compatible chat API and Whisper-compatible transcription, plus a demo fallback
- Packaging: Docker Compose, `.env.example`

## AI architecture

1. User text or transcribed speech
2. Intent classification and entity extraction
3. Structured JSON validated by Pydantic
4. Backend matching against customers, products, stock, and balances
5. Clarification or confirmation
6. Database transaction

If `OPENAI_API_KEY` is empty or `DEMO_MODE=true`, the assistant uses a deterministic rule-based extractor and labels every result as demo mode.

## Database architecture

Tables: `users`, `businesses`, `business_members`, `business_settings`, `customers`, `products`, `orders`, `order_items`, `inventory_movements`, `payments`, `reminders`, `ai_conversations`, `ai_messages`.

Money is stored as integer paise. Every business record is scoped by `business_id`. Schema changes are applied with Alembic migrations.

## Project directory structure

```
DUKAANFLOW/
  backend/           FastAPI app, migrations, tests, seed script
  frontend/          Next.js app and UI tests
  ARCHITECTURE.md
  API_DOCUMENTATION.md
  AI_DESIGN.md
  DEMO_SCRIPT.md
  HACKATHON_PRESENTATION.md
  docker-compose.yml
  .env.example
```

## Prerequisites

- Python 3.10+
- Node.js 20+
- Optional: PostgreSQL 16
- Optional: Docker and Docker Compose

## Installation

```bash
cd DUKAANFLOW
copy .env.example .env
```

On macOS or Linux use `cp .env.example .env`.

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m scripts.seed
uvicorn app.main:app --reload --port 8000
```

On macOS or Linux, activate with `source .venv/bin/activate`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

## Environment configuration

Copy `.env.example` to `.env`.

- `DATABASE_URL`: SQLite by default, PostgreSQL optional
- `SECRET_KEY`: change this for any shared deployment
- `OPENAI_API_KEY`: leave empty for demo mode
- `DEMO_MODE=true`: forces the labeled fallback
- `NEXT_PUBLIC_API_URL`: backend URL used by the frontend

## Docker setup

```bash
copy .env.example .env
docker compose up --build
```

The Compose file starts PostgreSQL, the API, and the frontend.

## Local development setup

SQLite is the default in `.env.example`, so the app can run without PostgreSQL:

```
DATABASE_URL=sqlite:///./dukaanflow.db
```

To use local PostgreSQL:

```
DATABASE_URL=postgresql+psycopg://dukaanflow:dukaanflow@localhost:5432/dukaanflow
```

## Database migrations

```bash
cd backend
alembic upgrade head
```

The API also creates tables on startup for local convenience. Migrations remain the source of schema history.

## Demo account

- Email: `owner@rajgrocery.demo`
- Password: `DukaanFlow123!`
- Business: Raj Grocery Store

Seeded customers: Raj, Priya, Amit, Neha  
Seeded products: Rice, Wheat Flour, Onions, Potatoes, Milk, Cooking Oil, Sugar

## Tests

Backend:

```bash
cd backend
pytest -q
```

Frontend:

```bash
cd frontend
npm test
npm run lint
npm run typecheck
npm run build
```

## Enable a real AI provider

1. Set `OPENAI_API_KEY` in `.env`
2. Set `DEMO_MODE=false`
3. Optionally change `OPENAI_BASE_URL`, `OPENAI_MODEL`, and `WHISPER_MODEL`
4. Restart the backend

Any OpenAI-compatible chat and transcription endpoint can be used. If the live request fails, the API falls back to demo mode and says so.

## Known limitations

- Demo mode uses rules, not a live model, and is labeled as such
- Speech-to-text needs a configured Whisper-compatible provider
- Hindi UI labels are included; live multilingual quality depends on the configured model
- Reminders stay inside the app; SMS and WhatsApp are not sent
- No real payment gateway is connected
- Offline sync, forecasting, and extra Indian languages are not in this prototype
- Docker was not available in the original build environment; Compose files are included but were not executed there

## Future improvements

- More Indian languages
- Offline-first sync for low connectivity
- Optional WhatsApp intake after a real integration is tested
- Stronger forecasting once enough real shop history exists

## GitHub Pages demo

The docs/ folder is a static export of the DukaanFlow frontend for GitHub Pages. It runs in the browser without a separate FastAPI server: the unchanged FastAPI backend runs inside the browser through Pyodide (Python compiled to WebAssembly), in demo mode with the seeded Raj Grocery Store. Log in with the prefilled demo account (owner@rajgrocery.demo). The dashboard, assistant (order, payment, stock, and question messages, with confirmation), orders, inventory, customers, payments, reminders, insights, and settings work in the browser. Data is stored in this browser (IndexedDB), and Reset demo in the bottom banner clears it.

Known limits of the static demo: the first load downloads about 25 MB of runtime files; speech-to-text is not available, as in demo mode without a live AI key, so type the message instead.

The export uses the base path /dukaanflow, which matches https://mondaylin999-oss.github.io/dukaanflow/. Set Pages to deploy from the main branch and the /docs folder.

To rebuild the static demo after frontend UI changes:

```bash
cd frontend
npm run export:pages
cd ..
node scripts/assemble-github-pages.mjs
```

The Next.js and FastAPI source at the repository root is unchanged and still runs locally as described above.
