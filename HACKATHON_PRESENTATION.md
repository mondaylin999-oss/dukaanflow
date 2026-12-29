# DukaanFlow hackathon presentation

## Problem

Small businesses manage orders, stock, and unpaid balances through calls and messages. The work is fragmented, and many owners do not want complex software.

## Target users

Grocery shop owners, local retailers, small wholesalers, distributors, and small food businesses. The interface is built for people who prefer speaking, may use Hindi or mixed language, and may have limited connectivity.

## Proposed solution

DukaanFlow is an operating assistant. The owner speaks or types a shop instruction. The system extracts the work, checks inventory and customer records, asks for missing details, and waits for confirmation before saving.

## AI architecture

Speech or text enters an extraction provider. The result is structured JSON. Backend rules validate products, units, stock, and money. The owner confirms. Only then does a database transaction run. If no API key is configured, a labeled demo extractor keeps the prototype demonstrable.

## Feasibility

The prototype uses a conventional web stack: Next.js, FastAPI, and PostgreSQL or SQLite. It can run locally for a judging demo. Live AI is optional and configured through environment variables.

## Expected impact

The intended impact is less retyping, clearer order capture, visible stock, and fewer forgotten balances. This document does not claim measured adoption or real-world performance statistics.

## Demo workflow

1. Open Raj Grocery Store
2. Speak or type a rice and onion order for Raj
3. Confirm and show inventory change
4. Record a payment
5. Ask which products are low and how much customers owe

## Limitations and future scope

Demo extraction is rule-based. Live speech-to-text needs a provider key. Reminders are in-app only. There is no payment gateway, WhatsApp integration, or offline sync in this prototype. Future work can add more Indian languages and low-connectivity sync after the core workflow is proven.
