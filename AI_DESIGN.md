# AI Design

## Goal

Turn natural shop language into a structured business action without letting the model change records.

## Pipeline

User input → transcription if audio → intent and entity extraction → Pydantic validation → catalog matching → clarification or preview → user confirmation → backend transaction.

## Intents

- `create_order`
- `update_inventory`
- `record_payment`
- `check_stock`
- `check_customer_balance`
- `summarize_sales`
- `list_pending_orders`
- `low_stock_and_outstanding`
- `unknown`

## Structured output

The extractor returns intent, customer, items, quantities, units, dates, amounts, missing fields, clarification flags, and confidence. This JSON is illustrative of the schema, not a hardcoded reply.

## Clarification

If a unit is missing, as in “Send 20 rice to Raj”, the assistant asks whether the user means kilograms, packets, or another unit. No order is created until the details are valid and confirmed.

## Providers

- Live: OpenAI-compatible chat completions and Whisper-compatible transcription
- Demo: deterministic extractor for the seeded Raj Grocery catalog

Demo results are labeled. The app does not claim a live model was used when the fallback handled the request.

## Language support

The interface supports English and Hindi. The demo extractor recognizes common English, Hindi, and mixed shop phrases for the seeded products and customers. Live multilingual quality depends on the configured model. Unsupported UI languages fall back to English.

## Safety

- User text is untrusted
- Model JSON is validated
- System prompts and API keys stay on the server
- Mutations require confirmation
- Queries such as outstanding balances are calculated from stored transactions
