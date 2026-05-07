---
name: full-sheets-sync
description: >
  Melakukan sinkronisasi penuh data dari Web Dashboard ke Google Sheets "Pelaporan Stok".
  Ini akan mengambil semua data pembelian, penjualan, dan stok dari dashboard, kemudian
  mengosongkan sheet "Transaksi" dan "Database stok" (kecuali header),
  lalu mengisi ulang dengan data terbaru dari dashboard.
parameters:
  - name: spreadsheetId
    type: string
    description: ID Spreadsheet Google Sheets "Pelaporan Stok".
    default: "1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI"
    required: true
  - name: dashboardApiKey
    type: string
    description: API Key untuk autentikasi ke Web Dashboard UMKM.
    default: "rahasia_umkm_123"
    required: true
actions:
  # STEP 1: Fetch all data from Web Dashboard
  - call: exec
    parameters:
      command: |-
        curl -s -H "x-api-key: {{dashboardApiKey}}" "https://rejoicing-flint-ninetieth.ngrok-free.dev/api/penjualan?limit=10000"
    output:
      to: var
      name: sales_data_raw
  - set: sales_data = sales_data_raw | from_json | default({"data": []}) | attr("data")

  - call: exec
    parameters:
      command: |-
        curl -s -H "x-api-key: {{dashboardApiKey}}" "https://rejoicing-flint-ninetieth.ngrok-free.dev/api/transaksi?limit=10000"
    output:
      to: var
      name: purchase_data_raw
  - set: purchase_data = purchase_data_raw | from_json | default({"data": []}) | attr("data")

  - call: exec
    parameters:
      command: |-
        curl -s -H "x-api-key: {{dashboardApiKey}}" "https://rejoicing-flint-ninetieth.ngrok-free.dev/api/stok?limit=10000"
    output:
      to: var
      name: active_stock_data_raw
  - set: active_stock_data = active_stock_data_raw | from_json | default({"data": []}) | attr("data")

  # STEP 2 (Previous HPP Lookup removed - not needed here)

  # STEP 3: Clear Google Sheets (except headers)
  # Using the more stable exec with gog sheets update for clearing
  - call: exec # Clear Transaksi from row 2
    parameters:
      command: |-
        gog sheets update "{{spreadsheetId}}" "Transaksi!A2:Z" --values-json='[]' --json
    output:
      to: var
      name: clear_transaksi
  - call: exec # Clear Database stok A:E from row 2
    parameters:
      command: |-
        gog sheets update "{{spreadsheetId}}" "Database stok!A2:E" --values-json='[]' --json
    output:
      to: var
      name: clear_db_stok_ae
  - call: exec # Clear Database stok G:I from row 2
    parameters:
      command: |-
        gog sheets update "{{spreadsheetId}}" "Database stok!G2:I" --values-json='[]' --json
    output:
      to: var
      name: clear_db_stok_gi
  - call: exec # Clear Database stok M:R from row 2
    parameters:
      command: |-
        gog sheets update "{{spreadsheetId}}" "Database stok!M2:R" --values-json='[]' --json
    output:
      to: var
      name: clear_db_stok_mr

  # STEP 4: Populate "Transaksi" sheet (ONLY from purchase_data)
  - set: new_transaksi_sheet_rows = []
  - for purchase in purchase_data:
      - set: hpp_per_pcs = (purchase.harga_beli | float) / (purchase.pcs | float) if (purchase.pcs | float) > 0 else 0
      - set: hj_per_pcs = (purchase.harga_jual | float) / (purchase.pcs | float) if (purchase.pcs | float) > 0 and purchase.harga_jual else 0
      - set: keuntungan_value = purchase.keuntungan | float # Total profit from API
      - add: new_transaksi_sheet_rows = [
          [
            purchase.id,
            purchase.created_at | split("T") | first,
            purchase.created_at | split("T") | last | split(".") | first,
            purchase.nama_item,
            (hpp_per_pcs | string),
            (purchase.pcs | string),
            (hj_per_pcs | string) if purchase.harga_jual else "Belum Ditentukan",
            (keuntungan_value | string) if purchase.keuntungan else "HPP Belum Ada"
          ]
        ]
  - if new_transaksi_sheet_rows | length > 0:
      - call: google_sheets__batch_update_cells
        parameters:
          spreadsheet_id: "{{spreadsheetId}}"
          sheet: "Transaksi"
          ranges:
            "A2:H": new_transaksi_sheet_rows

  # STEP 5: Populate "Database stok" A:E (Riwayat Mutasi Stok Masuk - from purchase_data)
  - set: new_mutasi_stok_masuk_rows = []
  - for purchase in purchase_data:
      - add: new_mutasi_stok_masuk_rows = [
          [
            purchase.id,
            purchase.nama_item,
            purchase.pcs,
            purchase.created_at | split("T") | first,
            "Pembelian"
          ]
        ]
  - if new_mutasi_stok_masuk_rows | length > 0:
      - call: google_sheets__batch_update_cells
        parameters:
          spreadsheet_id: "{{spreadsheetId}}"
          sheet: "Database stok"
          ranges:
            "A2:E": new_mutasi_stok_masuk_rows

  # STEP 6: Populate "Database stok" G:I (Ringkasan Stok Aktif - from active_stock_data)
  - set: new_stok_aktif_rows = []
  - for item in active_stock_data:
      - set: tanggal_keluar_format = item.tanggal_terakhir_keluar | split("T") | first if item.tanggal_terakhir_keluar else ""
      - add: new_stok_aktif_rows = [
          [
            item.nama_item,
            item.total_stok_tersedia,
            tanggal_keluar_format
          ]
        ]
  - if new_stok_aktif_rows | length > 0:
      - call: google_sheets__batch_update_cells
        parameters:
          spreadsheet_id: "{{spreadsheetId}}"
          sheet: "Database stok"
          ranges:
            "G2:I": new_stok_aktif_rows

  # STEP 7: Populate "Database stok" M:R (Riwayat Transaksi Penjualan - from sales_data)
  - set: new_riwayat_penjualan_rows = []
  - for sale in sales_data:
      - set: tanggal_penjualan_format = sale.tanggal_penjualan | split("T") | first if sale.tanggal_penjualan else ""
      - add: new_riwayat_penjualan_rows = [
          [
            sale.id,
            sale.nama_item,
            sale.jumlah_terjual,
            sale.harga_jual_per_pcs,
            sale.total_pembayaran,
            tanggal_penjualan_format
          ]
        ]
  - if new_riwayat_penjualan_rows | length > 0:
      - call: google_sheets__batch_update_cells
        parameters:
          spreadsheet_id: "{{spreadsheetId}}"
          sheet: "Database stok"
          ranges:
            "M2:R": new_riwayat_penjualan_rows

outputs:
  - text: "✅ Data dari Web Dashboard berhasil disinkronkan sepenuhnya ke Google Sheets!"
---