---
name: excel-advanced
description: "Gunakan skill ini untuk operasi Excel lanjutan: memindahkan atau menyalin data antar baris/kolom (cut/copy range), menambahkan semua borders (add all borders) di suatu range, dan menghapus semua borders (remove all borders). Trigger ketika user menyebut: pindahkan data, salin kolom, cut paste Excel, add borders, remove borders, tambah border semua sel, hapus semua border."
---

# Excel Advanced Operations

## Pemindahan Data (Cut / Copy antar Baris & Kolom)

### Pindahkan (Cut) data dari satu range ke range lain
```python
from openpyxl import load_workbook

wb = load_workbook('file.xlsx')
ws = wb.active

# Baca data dari sumber (misal baris 3-5, kolom A-D)
source_data = {}
for row in ws.iter_rows(min_row=3, max_row=5, min_col=1, max_col=4):
    for cell in row:
        source_data[(cell.row, cell.column)] = cell.value

# Tulis ke tujuan (misal mulai baris 10)
row_offset = 10 - 3  # selisih baris tujuan - baris asal
for (r, c), val in source_data.items():
    ws.cell(row=r + row_offset, column=c, value=val)

# Hapus sumber (karena cut, bukan copy)
for row in ws.iter_rows(min_row=3, max_row=5, min_col=1, max_col=4):
    for cell in row:
        cell.value = None

wb.save('file.xlsx')
```

### Salin (Copy) kolom ke kolom lain
```python
from openpyxl import load_workbook

wb = load_workbook('file.xlsx')
ws = wb.active

# Salin kolom B (2) ke kolom F (6)
for row in ws.iter_rows(min_col=2, max_col=2):
    for cell in row:
        ws.cell(row=cell.row, column=6, value=cell.value)

# Jika ingin hapus kolom asal (cut):
# ws.delete_cols(2)

wb.save('file.xlsx')
```

---

## Add All Borders

### Tambah thin border di semua sisi setiap sel dalam range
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

### Thick outer border + thin inner border
```python
from openpyxl import load_workbook
from openpyxl.styles import Border, Side

wb = load_workbook('file.xlsx')
ws = wb.active

thin = Side(style='thin')
thick = Side(style='thick')

min_row, max_row, min_col, max_col = 1, 10, 1, 5

for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
    for cell in row:
        left   = thick if cell.column == min_col else thin
        right  = thick if cell.column == max_col else thin
        top    = thick if cell.row == min_row else thin
        bottom = thick if cell.row == max_row else thin
        cell.border = Border(left=left, right=right, top=top, bottom=bottom)

wb.save('file.xlsx')
```

---

## Remove All Borders

### Hapus semua border di range tertentu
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
