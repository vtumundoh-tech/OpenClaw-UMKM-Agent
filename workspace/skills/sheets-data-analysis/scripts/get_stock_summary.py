import json
import os
import sys

spreadsheet_id = sys.argv[1] # first argument is spreadsheet_id

# Attempt to execute gog command and get output
command = f'gog sheets get {spreadsheet_id} "Database stok"!G:I --json'
try:
    result_str = os.popen(command).read()
    # Check if the result string is empty or invalid JSON
    if not result_str.strip():
        raise json.JSONDecodeError("Empty or invalid JSON response", result_str, 0)
    data = json.loads(result_str)
except json.JSONDecodeError as e:
    print(f"Error parsing gog sheets output: {e} - Raw output: {result_str}", file=sys.stderr)
    sys.exit(1)
except Exception as e:
    print(f"Error executing gog command: {e}", file=sys.stderr)
    sys.exit(1)

stock_labels = []
stock_data_values = []

if 'values' in data and len(data['values']) > 1:
    headers = data['values'][0]
    stock_items = data['values'][1:] # Skip headers

    item_name_col_idx = -1
    total_stock_col_idx = -1
    
    try:
        item_name_col_idx = headers.index('Nama Item')
        total_stock_col_idx = headers.index('Total Stok Tersedia (Pcs)')
    except ValueError:
        pass # Headers not found, will print error later

    if item_name_col_idx != -1 and total_stock_col_idx != -1:
        for row in stock_items:
            try:
                item_name = row[item_name_col_idx]
                # Handle cases where total_stock might be an empty string or non-numeric
                total_stock = int(row[total_stock_col_idx]) if row[total_stock_col_idx] else 0
                stock_labels.append(item_name)
                stock_data_values.append(total_stock)
            except (ValueError, IndexError) as e:
                print(f"Skipping row due to data format issue: {row} - Error: {e}", file=sys.stderr)
                continue
    else:
        print("Error: 'Nama Item' or 'Total Stok Tersedia (Pcs)' headers not found in 'Database stok'!G:I", file=sys.stderr)
        sys.exit(1)

# --- ASCII Chart Generation --- #
if stock_labels and stock_data_values:
    ascii_output = "📊 Rekap Stok Tersedia\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    max_bar_length = 20  # karakter maksimal
    max_nilai = max(stock_data_values) if stock_data_values else 1 # Avoid division by zero

    for i in range(len(stock_labels)):
        item_name = stock_labels[i]
        nilai = stock_data_values[i]
        
        bar_length = round((nilai / max_nilai) * max_bar_length) if max_nilai > 0 else 0
        bar = "█" * bar_length
        
        # Use f-string to format. Adjust width for item_name and bar if needed
        ascii_output += f"%-10s %-20s %s Pcs\n" % (item_name, bar, str(nilai).replace('.0', '')) # Remove .0 if present from int

    ascii_output += "\nKeterangan: Skala bar disesuaikan dengan nilai tertinggi.\n"
    print(ascii_output)
else:
    print("Tidak ditemukan data stok yang valid untuk visualisasi.")

