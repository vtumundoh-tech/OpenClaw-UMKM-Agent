---
name: get-orders-summary
description: Mengambil ringkasan pesanan dari sistem eksternal menggunakan permintaan HTTP GET. Berguna untuk mendapatkan status pesanan, total, atau metrik lain yang tersedia di endpoint API. Output diharapkan dalam format JSON.
parameters:
  - name: date
    type: string
    description: Tanggal untuk filter pesanan (format YYYY-MM-DD).
    optional: true
http:
  url: "https://rejoicing-flint-ninetieth.ngrok-free.dev/api/orders/summary"
  method: GET
  query:
    date: from parameter:date
  response: json
  output:
    to: var
    name: order_summary_data
---
# Get Orders Summary

This skill is designed to fetch a summary of orders from an external system via an HTTP GET request. The response is expected to be in JSON format and will be stored in the `order_summary_data` variable for further processing.

## Usage:

Trigger this skill to retrieve the latest order summary. You can also specify a date to filter orders.

**Examples:**
- `ambil ringkasan pesanan` (untuk hari ini/tanpa filter)
- `ambil ringkasan pesanan tanggal 2026-04-22`

## Configuration Notes:

- The URL `https://rejoicing-flint-ninetieth.ngrok-free.dev/api/orders/summary` should be replaced with your actual ngrok URL or API endpoint.
- The response is automatically parsed as JSON and saved.

