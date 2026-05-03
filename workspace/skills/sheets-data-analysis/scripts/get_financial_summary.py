import json
import os
import sys
from collections import defaultdict

def parse_numeric_value(value_str):
    if isinstance(value_str, (int, float)):
        return float(value_str)
    if not value_str:
        return 0.0
    cleaned_str = value_str.replace('Rp', '').replace('.', '').replace(',', '').strip()
    try:
        return float(cleaned_str)
    except ValueError:
        return 0.0

spreadsheet_id = sys.argv[1]

# --- 1. Get Purchase Prices from Transaksi Sheet --- #
item_purchase_info = defaultdict(lambda: {'total_cost': 0.0, 'total_qty': 0})
transaksi_command = f'gog sheets get {spreadsheet_id} Transaksi!A:H --json'
try:
    transaksi_result_str = os.popen(transaksi_command).read()
    if not transaksi_result_str.strip():
        raise json.JSONDecodeError("Empty or invalid JSON response from Transaksi", transaksi_result_str, 0)
    transaksi_data = json.loads(transaksi_result_str)
except (json.JSONDecodeError, Exception) as e:
    print(f"Error reading Transaksi sheet: {e} - Raw output: {transaksi_result_str}", file=sys.stderr)
    # Do not exit, try to continue with other data if possible
    transaksi_data = {'values': []}

if 'values' in transaksi_data and len(transaksi_data['values']) > 1:
    transaksi_headers = transaksi_data['values'][0]
    transaksi_records = transaksi_data['values'][1:]

    try:
        nama_item_transaksi_idx = transaksi_headers.index('Nama Item')
        harga_beli_transaksi_idx = transaksi_headers.index('Harga Beli')
        pcs_transaksi_idx = transaksi_headers.index('Pcs')
    except ValueError as e:
        print(f"Warning: Required header not found in 'Transaksi' sheet for purchase data: {e}", file=sys.stderr)
        nama_item_transaksi_idx = -1

    if nama_item_transaksi_idx != -1:
        for row in transaksi_records:
            if len(row) > max(nama_item_transaksi_idx, harga_beli_transaksi_idx, pcs_transaksi_idx):
                item_name = row[nama_item_transaksi_idx]
                cost = parse_numeric_value(row[harga_beli_transaksi_idx])
                qty = parse_numeric_value(row[pcs_transaksi_idx])
                if qty > 0:
                    item_purchase_info[item_name]['total_cost'] += cost * qty # Total cost for this purchase line
                    item_purchase_info[item_name]['total_qty'] += qty # Total qty for this item across all purchases 

# Calculate average purchase price per item
average_purchase_prices = {}
for item, info in item_purchase_info.items():
    if info['total_qty'] > 0:
        average_purchase_prices[item] = info['total_cost'] / info['total_qty'] # Average cost per piece
    else:
        average_purchase_prices[item] = 0.0


# --- 2. Get Sales Records from Database stok!M:R Sheet --- #
sales_command = f'gog sheets get {spreadsheet_id} "Database stok"!M:R --json'
try:
    sales_result_str = os.popen(sales_command).read()
    if not sales_result_str.strip():
        raise json.JSONDecodeError("Empty or invalid JSON response from Database stok!M:R", sales_result_str, 0)
    sales_data = json.loads(sales_result_str)
except (json.JSONDecodeError, Exception) as e:
    print(f"Error reading Database stok!M:R sheet: {e} - Raw output: {sales_result_str}", file=sys.stderr)
    sales_data = {'values': []}

total_realized_revenue = 0.0
total_cogs = 0.0 # Cost of Goods Sold

if 'values' in sales_data and len(sales_data['values']) > 1:
    sales_headers = sales_data['values'][0]
    sales_records = sales_data['values'][1:]

    try:
        nama_item_sales_idx = sales_headers.index('Nama Item')
        jumlah_terjual_idx = sales_headers.index('Jumlah Terjual (Pcs)')
        harga_jual_per_pcs_idx = sales_headers.index('Harga Jual per Pcs')
    except ValueError as e:
        print(f"Warning: Required header not found in 'Database stok!M:R' sheet for sales data: {e}", file=sys.stderr)
        nama_item_sales_idx = -1

    if nama_item_sales_idx != -1:
        for row in sales_records:
            if len(row) > max(nama_item_sales_idx, jumlah_terjual_idx, harga_jual_per_pcs_idx):
                item_name = row[nama_item_sales_idx]
                qty_sold = parse_numeric_value(row[jumlah_terjual_idx])
                selling_price_per_pcs = parse_numeric_value(row[harga_jual_per_pcs_idx])

                # Realized Revenue
                total_realized_revenue += (qty_sold * selling_price_per_pcs)

                # COGS (Cost of Goods Sold)
                if item_name in average_purchase_prices:
                    total_cogs += (qty_sold * average_purchase_prices[item_name])
                else:
                    print(f"Warning: No purchase price found for item '{item_name}' for COGS calculation.", file=sys.stderr)
            else:
                print(f"Skipping sales row due to insufficient columns: {row}", file=sys.stderr)


# --- 3. Calculate Realized Profit/Loss --- #
realized_profit = total_realized_revenue - total_cogs


# --- 4. Format Output --- #
def format_rupiah(amount):
    return f"Rp {amount:,.0f}".replace(',', '.')

print("💰 Ringkasan Keuangan Aktual UMKM")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

if total_realized_revenue > 0 or total_cogs > 0:
    print(f"\n• Total Penjualan Aktual (Realized Revenue)  : {format_rupiah(total_realized_revenue)}")
    print(f"• Total Harga Pokok Penjualan (COGS)         : {format_rupiah(total_cogs)}")
    print(f"• Total Keuntungan/Kerugian Aktual             : {format_rupiah(realized_profit)}")

    print("\n--- Kesimpulan & Rekomendasi ---")
    if realized_profit > 0:
        print("🎉 Selamat! Usaha Anda UNTUNG dari penjualan yang sudah terjadi.")
        print("Saran: Terus pantau produk terlaris, pertimbangkan strategi bundling, atau alokasikan modal untuk memperbesar stok item yang profitabel.")
    elif realized_profit < 0:
        print("📉 Perhatian: Usaha Anda mengalami KERUGIAN dari penjualan yang sudah terjadi.")
        print("Saran: Segera analisis kembali harga jual per unit, cari tahu biaya operasional tersembunyi, atau negosiasikan ulang harga beli dengan supplier.")
    else:
        print("⚖️ Penjualan Anda saat ini berada di titik impas (BEP).")
        print("Saran: Tingkatkan volume penjualan atau perbaiki margin keuntungan per unit untuk mulai mendapatkan profit.")
else:
    print("Tidak ditemukan data penjualan atau pembelian yang valid untuk analisis keuangan aktual.")

