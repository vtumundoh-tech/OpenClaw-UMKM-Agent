---
name: telegram-laporan-command
description: Merespons command Telegram !laporan dengan ringkasan pesanan dari API eksternal. Skill ini memanggil HTTP skill `get-orders-summary`, memproses respons JSON-nya, dan memformat hasilnya menjadi pesan teks yang informatif untuk user. Jika tidak ada order, akan menampilkan pesan khusus.
parameters:
  - name: date
    type: string
    description: Tanggal untuk filter pesanan (format YYYY-MM-DD).
    optional: true
triggers:
  - on: "!laporan {{ date | optional }}"
actions:
  - call: get-orders-summary
    parameters:
      date: "{{ date }}"
  - call: update-sheets-with-orders
    parameters:
      order_summary_data: "{{ order_summary_data }}"
outputs:
  - text: >
      Estimasi Laporan Pesanan ({{ order_summary_data.date if order_summary_data.date else "Hari ini" }}):
      Total Pesanan: {{ order_summary_data.totalOrders }}
      Total Pendapatan: Rp {{ order_summary_data.totalRevenue | number_format(0, ',', '.') }}

      {% if order_summary_data.orders is not empty %}
      Detail Pesanan:
      {% for order in order_summary_data.orders %}
      - Customer: {{ order.customerName }}, Total: Rp {{ order.totalPrice | number_format(0, ',', '.') }}
      {% endfor %}
      {% else %}
      Belum ada pesanan untuk periode ini.
      {% endif %}
---
# Telegram !laporan Command

This skill responds to the `!laporan` Telegram command by fetching and formatting order summary data.

## Usage:

Simply type `!laporan` in the chat to get a summary of orders. To get a summary for a specific date, use `!laporan YYYY-MM-DD`.

## How it works:

1. Calls the `get-orders-summary` skill to fetch data from an external API.
2. Processes the JSON response.
3. Formats the data into a readable text message, including details about individual orders if available.
