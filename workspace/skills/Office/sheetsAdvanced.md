---
name: excel-advanced
description: "Gunakan skill ini untuk operasi spreadsheet: memindahkan atau menyalin data antar baris/kolom, menambah semua borders, menghapus semua borders. Berlaku untuk file Excel (.xlsx) lokal maupun Google Spreadsheets/Google Sheets online. Trigger ketika user menyebut: pindahkan data, salin kolom, cut paste, add borders, remove borders, tambah border, hapus border, Google Sheets, Google Spreadsheet."
---

# Spreadsheet Advanced Operations

## Deteksi Jenis File

- Jika user menyebut **Google Sheets / Google Spreadsheet / link docs.google.com** → gunakan MCP Google Sheets
- Jika user menyebut **file .xlsx / file lokal** → gunakan openpyxl via Python

---

## GOOGLE SHEETS (via MCP)

### Pemindahan Data (Cut/Copy)
1. Baca data sumber dengan tool `spreadsheets.values.get`, tentukan range sumber
2. Tulis ke range tujuan dengan `spreadsheets.values.update`
3. Jika CUT (pindah), kosongkan sumber dengan `spreadsheets.values.clear`
4. Jika COPY (salin), biarkan sumber tetap ada

### Add All Borders
Gunakan `spreadsheets.batchUpdate` dengan request `updateBorders`:
```json
{
  "updateBorders": {
    "range": {
      "sheetId": 0,
      "startRowIndex": 0,
      "endRowIndex": 20,
      "startColumnIndex": 0,
      "endColumnIndex": 4
    },
    "top":             { "style": "SOLID", "width": 1, "color": {"red":0,"green":0,"blue":0} },
    "bottom":          { "style": "SOLID", "width": 1, "color": {"red":0,"green":0,"blue":0} },
    "left":            { "style": "SOLID", "width": 1, "color": {"red":0,"green":0,"blue":0} },
    "right":           { "style": "SOLID", "width": 1, "color": {"red":0,"green":0,"blue":0} },
    "innerHorizontal": { "style": "SOLID", "width": 1, "color": {"red":0,"green":0,"blue":0} },
    "innerVertical":   { "style": "SOLID", "width": 1, "color": {"red":0,"green":0,"blue":0} }
  }
}
```

### Remove All Borders
Sama seperti add borders tapi semua style diganti `"NONE"`:
```json
{
  "updateBorders": {
    "range": { ... },
    "top":             { "style": "NONE" },
    "bottom":          { "style": "NONE" },
    "left":            { "style": "NONE" },
    "right":           { "style": "NONE" },
    "innerHorizontal": { "style": "NONE" },
    "innerVertical":   { "style": "NONE" }
  }
}
```

### Border Style Options
- Thin   → `"style": "SOLID", "width": 1`
- Medium → `"style": "SOLID", "width": 2`
- Thick  → `"style": "SOLID_MEDIUM"`
- Dashed → `"style": "DASHED"`
- Dotted → `"style": "DOTTED"`

---

## EXCEL LOKAL (.xlsx via Python/openpyxl)

### Pemindahan Data
```python
from openpyxl import load_workbook

wb = load_workbook('file.xlsx')
ws = wb.active

source_data = {}
for row in ws.iter_rows(min_row=3, max_row=5, min_col=1, max_col=4):
    for cell in row:
        source_data[(cell.row, cell.column)] = cell.value

row_offset = 10 - 3
for (r, c), val in source_data.items():
    ws.cell(row=r + row_offset, column=c, value=val)

# Hapus sumber jika cut
for row in ws.iter_rows(min_row=3, max_row=5, min_col=1, max_col=4):
    for cell in row:
        cell.value = None

wb.save('file.xlsx')
```

### Add All Borders
```python
from openpyxl import load_workbook
from openpyxl.styles import Border, Side

wb = load_workbook('file.xlsx')
ws = wb.active

thin = Side(style='thin')
border_all = Border(left=thin, right=thin, top=thin, bottom=thin)

for row in ws.iter_rows(min_row=1, max_row=20, min_col=1, max_col=4):
    for cell in row:
        cell.border = border_all

wb.save('file.xlsx')
```

### Remove All Borders
```python
from openpyxl import load_workbook
from openpyxl.styles import Border, Side

wb = load_workbook('file.xlsx')
ws = wb.active

no_side = Side(style=None)
no_border = Border(left=no_side, right=no_side, top=no_side, bottom=no_side)

for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
    for cell in row:
        cell.border = no_border

wb.save('file.xlsx')
```
