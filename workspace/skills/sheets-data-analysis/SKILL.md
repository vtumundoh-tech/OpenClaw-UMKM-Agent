---
name: sheets-data-analysis
description: >
  Analisis data dari Google Sheets untuk laporan UMKM, termasuk kalkulasi, ringkasan, dan VISUALISASI DATA
  berupa grafik interaktif yang mudah dipahami. Gunakan skill ini untuk menghasilkan wawasan bisnis dari data
  inventori dan transaksi yang tersimpan di Google Sheets.

  SELALU gunakan skill ini ketika pengguna meminta:
  - Rekap stok, laporan penjualan, atau total keuntungan
  - Grafik, chart, atau visualisasi data bisnis
  - Analisis performa toko/usaha (mingguan, bulanan, harian)
  - Rata-rata harga, tren penjualan, atau perbandingan produk
  - "Lihat data", "tampilkan grafik", "buat laporan", "rekap", "statistik"
  - Permintaan dalam bahasa Indonesia terkait data usaha/toko
---

# Sheets Data Analysis untuk UMKM

Skill ini membantu pemilik UMKM mendapatkan wawasan dari data Google Sheets mereka,
termasuk kalkulasi, ringkasan teks, **dan visualisasi grafik interaktif** yang ditampilkan langsung di chat.

---

## Kemampuan

| Kemampuan | Deskripsi |
|---|---|
| **Baca & Ringkas** | Ambil data dari sheet tertentu, hitung metrik utama |
| **Kalkulasi** | Sum, average, min, max pada data numerik |
| **Filter & Grup** | Filter by nama/kategori, agregasi sederhana |
| **Visualisasi** | Buat grafik bar, line, pie langsung di chat (via Artifact HTML) |
| **Laporan Teks** | Sajikan temuan dalam format terstruktur dan mudah dibaca |

---

## Alur Kerja

### Langkah 1 — Identifikasi Sheet & Ambil Data

Tentukan sheet mana yang relevan berdasarkan permintaan:

| Permintaan Pengguna | Sheet yang Dibaca | Range Umum |
|---|---|---|
| Rekap stok / inventori | `Database stok` | `A:H` atau sesuaikan |
| Total penjualan / transaksi | `Transaksi` | `A:H` atau sesuaikan |
| Keuntungan / profit | `Transaksi` | kolom `Keuntungan` |
| Harga beli/jual | `Database stok` atau `Transaksi` | kolom harga |
| Perbandingan produk | Bisa keduanya | join by nama item |

**Cara ambil data** — gunakan Google Sheets MCP (tool `gog sheets` atau `google_sheets_get`):
```
spreadsheet_id: [ID dari URL spreadsheet]
range: "NamaSheet!A:H"
```

Jika pengguna belum memberikan spreadsheet ID atau URL, **tanyakan terlebih dahulu**.

---

### Langkah 2 — Proses & Hitung

Setelah data diterima (biasanya array of rows), lakukan:

```python
# Pola umum parsing data sheets
rows = data[1:]  # skip header row
headers = data[0]

# Contoh: total keuntungan
keuntungan_idx = headers.index("Keuntungan")
total = sum(float(row[keuntungan_idx]) for row in rows if row[keuntungan_idx])

# Contoh: grup by kategori
from collections import defaultdict
by_kategori = defaultdict(float)
for row in rows:
    kategori = row[kategori_idx]
    nilai = float(row[nilai_idx] or 0)
    by_kategori[kategori] += nilai
```

Kalkulasi yang umum diminta:
- **Total stok tersedia** per item
- **Total penjualan** (Qty × Harga Jual)
- **Total keuntungan** (sum kolom Keuntungan)
- **Rata-rata harga beli/jual**
- **Item terlaris** (sort by qty terjual desc)
- **Stok menipis** (filter stok < threshold)

#### Contoh Pseudo-code (Referensi Logika Asli)

```python
# Menghitung total stok untuk satu item tertentu
def calculate_total_stock(spreadsheet_id, item_name):
    stock_data = gog_sheets_get(spreadsheet_id, "Database stok!G:H")  # Nama Item & Total Stok Tersedia
    total_stock = 0
    for row in stock_data:
        if row['Nama Item'] == item_name:
            total_stock += int(row['Total Stok Tersedia (Pcs)'])
    return total_stock

# Menghitung total keuntungan dari semua transaksi
def calculate_total_profit(spreadsheet_id):
    transaction_data = gog_sheets_get(spreadsheet_id, "Transaksi!A:H")  # Semua kolom transaksi
    total_profit = 0
    for row in transaction_data:
        total_profit += int(row['Keuntungan'])
    return total_profit
```

---

### Langkah 3 — Deteksi Platform & Pilih Mode Visualisasi

**PENTING:** Sebelum membuat visualisasi, tentukan platform yang digunakan pengguna.

#### Cara Deteksi Platform

| Sinyal | Platform | Mode Visualisasi |
|---|---|---|
| Sistem prompt menyebut "Telegram" | Telegram / Bot | **Teks ASCII** |
| Pengguna menyebut "/start", "@bot", atau Telegram | Telegram / Bot | **Teks ASCII** |
| Tidak ada `show_widget` tool tersedia | Bot / API | **Teks ASCII** |
| `show_widget` tool tersedia | Claude.ai | **HTML Interaktif** |
| Tidak yakin | Tanyakan ke pengguna: "Kamu pakai platform apa?" | — |

**Aturan aman:** Jika tidak yakin, **default ke Teks ASCII**. Jangan pernah mengirim HTML mentah atau kode ke pengguna Telegram.

---

#### MODE A — Teks ASCII (untuk Telegram / Bot / platform tanpa render HTML)

Gunakan karakter teks untuk mensimulasikan grafik bar. Ini terbaca sempurna di Telegram.

**Template Bar Chart ASCII:**
```
📊 Rekap Stok Tersedia
━━━━━━━━━━━━━━━━━━━━━━

Ayam      ████████████████████ 100 pcs
Sapi      █                      5 pcs
Kambing   ████████              40 pcs
Bebek     ██████████            50 pcs

Skala: █ = 5 pcs
```

**Template Ringkasan Metrik:**
```
📊 Rekap [Topik] — [Periode]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💰 Total Keuntungan  : Rp 1.250.000
📦 Total Item        : 12 jenis
🏆 Terlaris          : Ayam (100 terjual)
⚠️ Stok Menipis      : Sapi (sisa 5 pcs)
📈 Rata-rata Harga   : Rp 45.000
```

**Cara hitung panjang bar ASCII:**
```python
max_bar_length = 20  # karakter maksimal
max_nilai = max(data.values())
for nama, nilai in data.items():
    bar_length = round((nilai / max_nilai) * max_bar_length)
    bar = "█" * bar_length
    print(f"{nama:<10} {bar:<20} {nilai} pcs")
```

---

#### MODE B — HTML Interaktif (untuk Claude.ai dengan `show_widget` tool)

Gunakan `show_widget` tool dengan Chart.js hanya jika tool tersebut tersedia.

**Template Dasar:**
```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>

<div style="max-width:700px; margin:auto; font-family:sans-serif; padding:16px">
  <h2 style="color:#1a1a2e; margin-bottom:4px">Judul Laporan</h2>
  <p style="color:#666; font-size:13px; margin-bottom:16px">Keterangan ringkas</p>
  
  <!-- Kartu Metrik Utama -->
  <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-bottom:20px">
    <div style="background:#f0f7ff; border-radius:10px; padding:14px; text-align:center">
      <div style="font-size:22px; font-weight:700; color:#2563eb">Rp 1.250.000</div>
      <div style="font-size:12px; color:#555">Total Keuntungan</div>
    </div>
  </div>
  
  <canvas id="mainChart" height="300"></canvas>
</div>

<script>
const COLORS = ['#2563eb','#10b981','#f59e0b','#ef4444','#8b5cf6','#06b6d4','#f97316','#84cc16'];
const ctx = document.getElementById('mainChart').getContext('2d');
new Chart(ctx, {
  type: 'bar', // bar | line | pie | doughnut
  data: {
    labels: ['Label1', 'Label2'],
    datasets: [{ label: 'Nama Dataset', data: [nilai1, nilai2], backgroundColor: COLORS }]
  },
  options: {
    responsive: true,
    plugins: {
      legend: { position: 'top' },
      tooltip: { callbacks: { label: (c) => 'Rp ' + c.raw.toLocaleString('id-ID') } }
    },
    scales: { y: { ticks: { callback: (v) => 'Rp ' + v.toLocaleString('id-ID') } } }
  }
});
</script>
```

**Panduan Pilih Tipe Grafik (Mode B):**

| Situasi | Tipe | Catatan |
|---|---|---|
| Perbandingan antar item | `bar` horizontal | Lebih mudah baca label panjang |
| Tren harian/bulanan | `line` | Gunakan `fill: true` untuk area |
| Proporsi kategori | `doughnut` | Max 6-7 slice |
| Perbandingan 2 metrik | `bar` 2 dataset | misal: Harga Beli vs Jual |
| Top N terlaris | `bar` | Sort desc, ambil top 10 |

---

### Langkah 4 — Sajikan Laporan

Selalu kombinasikan **ringkasan teks + visualisasi** sesuai platform:

**Untuk Telegram (Mode A):**
1. Ringkasan metrik utama dalam format teks berstruktur (dengan emoji)
2. Bar chart ASCII untuk perbandingan visual
3. Catatan/rekomendasi singkat jika relevan

**Untuk Claude.ai (Mode B):**
1. Ringkasan metrik singkat dalam teks
2. Grafik HTML interaktif via `show_widget`
3. Catatan/rekomendasi singkat jika relevan

---

## Contoh Permintaan & Respons yang Diharapkan

### Contoh 1: "Rekap keuntungan bulan ini"
1. Baca sheet `Transaksi`, range `A:H`
2. Filter baris dengan tanggal di bulan berjalan
3. Sum kolom `Keuntungan`
4. **Telegram:** Bar chart ASCII keuntungan per hari + ringkasan teks
5. **Claude.ai:** Grafik line interaktif via `show_widget`

### Contoh 2: "Tampilkan stok semua item"
1. Baca sheet `Database stok`, range `A:H`
2. Ambil kolom `Nama Item` dan `Total Stok Tersedia`
3. Sort descending by stok
4. **Telegram:** Bar chart ASCII, tandai ⚠️ untuk stok < 10
5. **Claude.ai:** Bar chart horizontal interaktif, highlight merah stok < 10

### Contoh 3: "Produk mana yang paling laku?"
1. Baca sheet `Transaksi`
2. Grup by nama produk, sum qty terjual
3. Sort descending, ambil top 10
4. **Telegram:** Bar chart ASCII top 10 + teks ranking bernomor
5. **Claude.ai:** Bar chart interaktif via `show_widget`

### Contoh 4: "Bandingkan harga beli dan jual"
1. Baca sheet `Database stok`
2. Ambil kolom `Nama Item`, `Harga Beli`, `Harga Jual`
3. Hitung margin per item
4. **Telegram:** Tabel teks dengan kolom Beli | Jual | Margin
5. **Claude.ai:** Grouped bar chart 2 dataset via `show_widget`

---

## Penanganan Error

| Error | Penanganan |
|---|---|
| Spreadsheet ID tidak diberikan | Minta user paste URL/ID spreadsheet |
| Sheet tidak ditemukan | Tanyakan nama sheet yang tepat |
| Data kosong / header tidak cocok | Informasikan ke user, minta konfirmasi nama kolom |
| Nilai bukan angka | Skip row tersebut, laporkan jumlah baris yang dilewati |
| Terlalu banyak data (>500 baris) | Sample atau agregasi terlebih dahulu |

---

## Catatan Penting

- **Selalu format angka ke Rupiah** (IDR) dengan `toLocaleString('id-ID')` di JS atau `f"Rp {angka:,.0f}"` di Python
- **Jangan tampilkan data mentah** dalam jumlah besar — selalu agregasi atau sample
- **Gunakan bahasa Indonesia** dalam semua label, judul, dan teks di grafik
- **Grafik harus mobile-friendly** — gunakan `responsive: true` di Chart.js
- Jika data memiliki **banyak item (>15)**, batasi grafik ke Top 10 dan sebutkan sisanya
