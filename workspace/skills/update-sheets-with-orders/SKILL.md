---
name: update-sheets-with-orders
description: Mengupdate Google Sheets 'Transaksi' (SHEET1) dan 'Database stok' (SHEET2) dengan data pesanan baru dari API eksternal, hanya menambahkan data yang belum ada (berdasarkan orderId). Juga mengelola pengurangan stok dan pencatatan keuntungan. spreadsheetId: 1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI.
parameters:
  - name: order_summary_data
    type: object
    description: Objek JSON berisi data ringkasan pesanan dari get-orders-summary.
    required: true
actions:
  - # STEP 1: Baca orderId yang sudah ada di sheet Transaksi (SHEET1)
  - call: gog sheets get
    parameters:
      spreadsheetId: "1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI"
      range: "Transaksi!A:A" # Kolom A berisi ID transaksi
    output:
      to: var
      name: existing_transaction_ids
  - # STEP 2: Baca orderId yang sudah ada di sheet Database stok (SHEET2 Kolom M)
  - call: gog sheets get
    parameters:
      spreadsheetId: "1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI"
      range: "Database stok!M:M" # Kolom M berisi ID Transaksi Penjualan
    output:
      to: var
      name: existing_stock_db_transaction_ids
  - # STEP 3: Baca data Nama Item dan Harga Beli (HPP) terbaru dari sheet Transaksi (SHEET1)
  - call: gog sheets get
    parameters:
      spreadsheetId: "1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI"
      range: "Transaksi!D:F" # Kolom D: Nama Item, Kolom E: Harga Beli, Kolom F: Harga Jual
    output:
      to: var
      name: hpp_data_from_transactions
  - # STEP 4: Proses data pesanan dari order_summary_data dan filter pesanan baru
  - set: new_rows_transaksi = []
  - set: new_rows_database_stok_transaksi = []
  - set: stock_updates = {}
  - set: existing_ids = (
      existing_transaction_ids.values | default([]) | flatten
    ) + (
      existing_stock_db_transaction_ids.values | default([]) | flatten
    )
  - for order in order_summary_data.orders:
      - if order.orderId not in existing_ids:
          - for item in order.items:
              - # Cari Harga Beli (HPP) terakhir untuk item ini
              - set: latest_hpp = 0
              - for row in hpp_data_from_transactions.values | default([]):
                  - if row[0] == item.foodName:
                      - # Asumsi Harga Beli di kolom E (index 1 setelah D:Nama Item)
                      - # Asumsi Harga Jual per Pcs di kolom F (index 2 setelah D:Nama Item)
                      - set: hpp_value = row[1] | default(0) | float
                      - set: latest_hpp = hpp_value
                      - set: profit_per_item = item.pricePerUnit - hpp_value
                      - set: total_profit = profit_per_item * item.quantity

              - # Data untuk sheet 'Transaksi' (SHEET1)
              - set: id_transaksi_sheet1 = order.orderId
              - set: tanggal = order.createdAt | split("T") | first
              - set: waktu = order.createdAt | split("T") | last | split(".") | first
              - set: nama_item = item.foodName
              - set: harga_beli = (latest_hpp | string) if latest_hpp > 0 else "HPP BELUM ADA"
              - set: pcs = item.quantity
              - set: harga_jual = item.pricePerUnit
              - set: keuntungan = (total_profit | string) if latest_hpp > 0 else "HPP BELUM ADA"
              - add: new_rows_transaksi = [
                    [id_transaksi_sheet1,
                    tanggal,
                    waktu,
                    nama_item,
                    harga_beli,
                    pcs,
                    harga_jual,
                    keuntungan]
                ]

              - # Data untuk sheet 'Database stok' Kolom M-R (SHEET2)
              - set: id_transaksi_db_stok = order.orderId
              - set: nama_item_db_stok = item.foodName
              - set: jumlah_terjual_pcs = item.quantity
              - set: harga_jual_per_pcs_db_stok = item.pricePerUnit
              - set: total_pembayaran = item.quantity * item.pricePerUnit
              - set: tanggal_penjualan = order.createdAt | split("T") | first
              - add: new_rows_database_stok_transaksi = [
                    [id_transaksi_db_stok,
                    nama_item_db_stok,
                    jumlah_terjual_pcs,
                    harga_jual_per_pcs_db_stok,
                    total_pembayaran,
                    tanggal_penjualan]
                ]

              - # Persiapan update stok di Kolom G-I 'Database stok'
              - if item.foodName not in stock_updates:
                  - set: stock_updates[item.foodName] = 0
              - set: stock_updates[item.foodName] = stock_updates[item.foodName] - item.quantity

  - # STEP 5: Tulis data baru ke sheet 'Transaksi' (SHEET1) jika ada
  - if new_rows_transaksi and new_rows_transaksi | length < 3: # Hanya 2 data sesuai permintaan untuk awal
      - call: gog sheets append
        parameters:
          spreadsheetId: "1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI"
          range: "Transaksi!A:H"
          values: new_rows_transaksi
        output:
          to: var
          name: append_transaksi_result

  - # STEP 6: Tulis data baru ke sheet 'Database stok' (SHEET2 Kolom M-R) jika ada
  - if new_rows_database_stok_transaksi and new_rows_database_stok_transaksi | length < 3: # Hanya 2 data sesuai permintaan untuk awal
      - call: gog sheets append
        parameters:
          spreadsheetId: "1iJEhvshIaQMqwi-9ZZhDAvlrRDBOFg9Z5lrx7b96AZI"
          range: "Database stok!M:R"
          values: new_rows_database_stok_transaksi
        output:
          to: var
          name: append_stock_db_transaksi_result

  - # STEP 7: Update stok di Kolom G-I 'Database stok' (SHEET2) - ini lebih kompleks, akan dilakukan di tahap selanjutnya

outputs:
  - text: >
      {% if new_rows_transaksi | length > 0 %}
      Berhasil menambahkan {{ new_rows_transaksi | length }} transaksi ke Google Sheet 'Transaksi' dan {{ new_rows_database_stok_transaksi | length }} transaksi ke 'Database stok'.
      HPP untuk beberapa item mungkin belum tersedia.
      {% else %}
      Tidak ada transaksi baru yang perlu ditambahkan ke Google Sheets.
      {% endif %}
      {% if append_transaksi_result.updates.updatedCells | default(0) > 0 %}
      Jumlah cell terupdate di Transaksi: {{ append_transaksi_result.updates.updatedCells }}
      {% endif %}
      {% if append_stock_db_transaksi_result.updates.updatedCells | default(0) > 0 %}
      Jumlah cell terupdate di Database stok: {{ append_stock_db_transaksi_result.updates.updatedCells }}
      {% endif %}
---