# DukaanFlow API

Base URL: `http://localhost:8000`

Authenticate with `Authorization: Bearer <token>` except for register, login, health, and AI status.

## Auth

- `POST /api/auth/register` `{ email, password, full_name, business_name }`
- `POST /api/auth/login` `{ email, password }`
- `GET /api/auth/me`

## Dashboard and insights

- `GET /api/dashboard/summary`
- `GET /api/insights/summary`

## AI

- `GET /api/ai/status`
- `POST /api/ai/message` `{ text, conversation_id?, language? }`
- `POST /api/ai/extract-order` `{ text, language? }`
- `POST /api/ai/confirm` `{ conversation_id, message_id, extraction? }`
- `POST /api/ai/transcribe` multipart audio file
- `GET /api/ai/conversations`

## Orders

- `GET /api/orders?status=&customer_id=&date_from=&date_to=`
- `POST /api/orders`
- `GET /api/orders/{id}`
- `PATCH /api/orders/{id}`
- `POST /api/orders/{id}/confirm`
- `POST /api/orders/{id}/cancel`

## Inventory

- `GET /api/products`
- `POST /api/products`
- `GET /api/products/{id}`
- `PATCH /api/products/{id}`
- `DELETE /api/products/{id}` archives the product
- `GET /api/inventory/movements`
- `POST /api/inventory/adjustments`

## Customers and payments

- `GET /api/customers`
- `POST /api/customers`
- `GET /api/customers/{id}`
- `PATCH /api/customers/{id}`
- `GET /api/customers/{id}/balance`
- `GET /api/payments`
- `POST /api/payments`

## Reminders and settings

- `GET /api/reminders`
- `POST /api/reminders`
- `PATCH /api/reminders/{id}`
- `GET /api/settings`
- `PATCH /api/settings`

## Errors

Failed requests return JSON `{ "detail": ... }`. Insufficient stock returns HTTP 409. Missing auth returns 401. Cross-business records return 404.
