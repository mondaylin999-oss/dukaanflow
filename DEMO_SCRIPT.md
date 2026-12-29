# Five-minute demo script

Use the seeded Raj Grocery Store. Demo login: `owner@rajgrocery.demo` / `DukaanFlow123!`

## Step 1 — Introduce the business (45 seconds)

Open the dashboard. Show today's sales, pending orders, low-stock potatoes, outstanding customer balances, recent orders, and upcoming deliveries. Point out the demo-mode banner if no live AI key is configured.

## Step 2 — Create an order from language (60 seconds)

Open Assistant and send:

`Tomorrow, send 20 kg of rice and 10 kg of onions to Raj.`

Show the extracted customer, items, delivery date, stock check, and JSON preview.

## Step 3 — Confirm the order (45 seconds)

Click **Confirm and save**. Open Orders and Inventory. Rice and onions should decrease only after confirmation. The dashboard pending/sales figures should refresh on reload.

## Step 4 — Record a payment (45 seconds)

Send:

`Raj paid 2,000 rupees today.`

Confirm the extracted payment. Open Raj's customer page and show the updated outstanding balance.

## Step 5 — Ask a business question (45 seconds)

Ask:

`Which products are running low, and how much money do customers owe me?`

The answer is calculated from current stock and payment records.

## Step 6 — Explain the pipeline (40 seconds)

Show that speech upload is available, extraction is structured, backend validation runs, confirmation is required, and the database transaction happens only after confirm. Mention that demo mode is labeled when no live API is configured.

## Optional clarification check

Send `Send 20 rice to Raj.` The assistant should ask for the unit and should not create an order.
