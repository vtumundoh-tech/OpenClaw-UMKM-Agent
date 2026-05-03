import json
import os
import sys
from collections import defaultdict

spreadsheet_id = sys.argv[1] # first argument is spreadsheet_id

# Attempt to execute gog command and get output for sales history
command = f'gog sheets get {spreadsheet_id} "Database stok"!M:R --json'
try:
    result_str = os.popen(command).read()
    if not result_str.strip():
        raise json.JSONDecodeError("Empty or invalid JSON response", result_str, 0)
    data = json.loads(result_str)
except json.JSONDecodeError as e:
    print(f"Error parsing gog sheets output: {e} - Raw output: {result_str}", file=sys.stderr)
    sys.exit(1)
except Exception as e:
    print(f"Error executing gog command: {e}", file=sys.stderr)
    sys.exit(1)

sales_summary = defaultdict(int)

if 'values' in data and len(data['values']) > 1:
    headers = data['values'][0]
    sales_records = data['values'][1:] # Skip headers

    item_name_col_idx = -1
    qty_sold_col_idx = -1
    
    try:
        item_name_col_idx = headers.index('Nama Item')
        qty_sold_col_idx = headers.index('Jumlah Terjual (Pcs)')
    except ValueError:
        pass # Headers not found, will print error later

    if item_name_col_idx != -1 and qty_sold_col_idx != -1:
        for row in sales_records:
            try:
                item_name = row[item_name_col_idx]
                qty_sold = int(row[qty_sold_col_idx]) # Convert to int
                sales_summary[item_name] += qty_sold
            except (ValueError, IndexError) as e:
                print(f"Skipping row due to data format issue: {row} - Error: {e}", file=sys.stderr)
                continue
    else:
        print("Error: 'Nama Item' or 'Jumlah Terjual (Pcs)' headers not found in 'Database stok'!M:R", file=sys.stderr)
        sys.exit(1)

# --- ASCII Chart Generation --- #
if sales_summary:
    ascii_output = "📊 Laporan Penjualan (Jumlah Terjual)\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    max_bar_length = 20  # karakter maksimal
    
    # Convert defaultdict to regular dict and get values for max determination
    summary_values = list(sales_summary.values())
    max_nilai = max(summary_values) if summary_values else 1 # Avoid division by zero

    for item_name, total_qty_sold in sales_summary.items():
        bar_length = round((total_qty_sold / max_nilai) * max_bar_length) if max_nilai > 0 else 0
        bar = "█" * bar_length
        
        ascii_output += f"%-10s %-20s %s Pcs\n" % (item_name, bar, total_qty_sold)

    ascii_output += "\nKeterangan: Skala bar disesuaikan dengan nilai tertinggi.\n"
    print(ascii_output)
else:
    print("Tidak ditemukan data penjualan yang valid.")

