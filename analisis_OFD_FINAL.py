"""
PROYEK UAS PENGANTAR PEMASARAN - Online Food Delivery (OFD)
Versi Python standar: tanpa numpy, pandas, atau matplotlib.
Jalankan file ini dengan Python 3. Semua transaksi dan asumsi adalah simulasi.
Hasil: enam tabel CSV, tiga grafik SVG, dan ringkasan perhitungan di terminal.
Periode demonstrasi historis: data buatan 2025, skenario Januari 2026; bukan forecast aktual.
"""
from pathlib import Path
from statistics import mean
from math import ceil
from html import escape
import csv

# 1. Data simulasi 12 bulan dan moving average 3 bulan
bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
         "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
indeks = [100, 105, 110, 108, 115, 118, 120, 123, 125, 128, 132, 135]
ma3 = [mean(indeks[i-2:i+1]) if i >= 2 else None
       for i in range(len(indeks))]
baseline = mean(indeks[-3:])

# 2. Skenario forecast Januari 2026
kapasitas = min(15000, 14000, 14200, 15000)
skenario = []
for nama, faktor in [("Rendah", .90), ("Dasar", 1.00), ("Tinggi", 1.12)]:
    forecast_indeks = baseline * faktor
    forecast_order = round(forecast_indeks * 100)
    skenario.append({
        "skenario": nama,
        "faktor": faktor,
        "forecast_indeks_bulan_depan": forecast_indeks,
        "forecast_order": forecast_order,
        "kebutuhan_kapasitas_pct": forecast_order / kapasitas * 100,
        "sisa_kapasitas": kapasitas - forecast_order,
    })

# 3. Funnel pemasaran (kohort simulasi)
tahap = ["Kontak", "Kunjungan", "Pembeli", "Repeat"]
jumlah = [100, 55, 30, 18]
funnel = [
    {"tahap": nama, "jumlah_indeks": n,
     "konversi_dari_tahap_sebelumnya": n / jumlah[i-1] if i else ""}
    for i, (nama, n) in enumerate(zip(tahap, jumlah))
]

# 4. Unit economics, retensi, CAC, dan CLV
aov = 80000
take_rate = .18
biaya_variabel = 6500
biaya_tetap = 150000000
pendapatan_order = aov * take_rate
kontribusi_order = pendapatan_order - biaya_variabel
bep = ceil(biaya_tetap / kontribusi_order)

retention = 500 / 600
churn = 100 / 600
cac = 25000000 / 1000
umur_pelanggan = 1 / churn
arpu = pendapatan_order * 2
clv = kontribusi_order * 2 * umur_pelanggan
rasio_clv_cac = clv / cac
kontribusi_maksimum = kontribusi_order * kapasitas
selisih_biaya_tetap = kontribusi_maksimum - biaya_tetap

# 5. Simulasi A/B: checkout, pembatalan dan keluhan
a, b = 520 / 1000, 590 / 1000
batal_a, batal_b = 16 / 520, 16 / 590
keluhan_a, keluhan_b = 15 / 520, 17 / 590

# Ringkasan hasil di terminal
def rupiah(n):
    return "Rp" + format(n, ",.0f").replace(",", ".")

print("=== ANALISIS ONLINE FOOD DELIVERY | DATA SIMULASI ===")
print(f"Moving average 3 bulan: {baseline:.2f}")
print(f"Kapasitas efektif: {kapasitas:,} order/bulan")
print("\nSKENARIO FORECAST")
print(f"{'Skenario':<10}{'Order':>12}{'Kebutuhan':>14}{'Sisa/defisit':>15}")
for r in skenario:
    print(f"{r['skenario']:<10}{r['forecast_order']:>12,}"
          f"{r['kebutuhan_kapasitas_pct']:>13.2f}%"
          f"{r['sisa_kapasitas']:>15,}")
print("\nFUNNEL")
for r in funnel:
    konversi = r["konversi_dari_tahap_sebelumnya"]
    nilai = f"{konversi:.2%}" if konversi != "" else "N/A"
    print(f"{r['tahap']:<10}: {r['jumlah_indeks']:>3} | Konversi: {nilai}")
print("\nUNIT ECONOMICS")
print("Pendapatan platform/order:", rupiah(pendapatan_order))
print("Kontribusi/order:", rupiah(kontribusi_order))
print(f"BEP: {bep:,} order/bulan")
print(f"Retention: {retention:.2%} | Churn: {churn:.2%}")
print("CAC:", rupiah(cac))
print("ARPU/bulan:", rupiah(arpu))
print("CLV kontribusi:", rupiah(clv))
print(f"CLV/CAC: {rasio_clv_cac:.2f}x")
print("Kontribusi maksimum:", rupiah(kontribusi_maksimum))
print("Selisih dari biaya tetap:", rupiah(selisih_biaya_tetap))
print("\nSIMULASI A/B")
print(f"Checkout A: {a:.2%} | B: {b:.2%}")
print(f"Selisih: {(b-a)*100:.2f} poin persentase")
print(f"Pembatalan A: {batal_a:.2%} | B: {batal_b:.2%}")
print(f"Keluhan A: {keluhan_a:.2%} | B: {keluhan_b:.2%}")

# 6. Simpan tabel CSV ke folder di samping file Python
output = Path(__file__).resolve().parent / "hasil_analisis_OFD"
output.mkdir(exist_ok=True)

def simpan_csv(nama, rows):
    with (output / nama).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

simpan_csv("data_pesanan_simulasi.csv", [
    {"bulan": f"2025-{i+1:02d}-01",
     "indeks_pesanan": n, "moving_average_3": ma3[i]}
    for i, n in enumerate(indeks)
])
simpan_csv("skenario_forecast_simulasi.csv", skenario)
simpan_csv("funnel_simulasi.csv", funnel)

# Ekspor asumsi ekonomi dan hasil A/B untuk audit
simpan_csv("unit_ekonomi_simulasi.csv", [
    {"metrik":nama,"nilai":nilai,"satuan":satuan,"status":"simulasi"}
    for nama,nilai,satuan in [
        ("AOV",aov,"Rp/order"),("Take rate",take_rate,"rasio"),
        ("Biaya variabel",biaya_variabel,"Rp/order"),("Biaya tetap",biaya_tetap,"Rp/bulan"),
        ("Pendapatan",pendapatan_order,"Rp/order"),("Kontribusi",kontribusi_order,"Rp/order"),
        ("BEP",bep,"order/bulan"),("Retensi",retention,"rasio"),("Churn",churn,"rasio"),
        ("CAC",cac,"Rp/pelanggan"),("ARPU",arpu,"Rp/bulan"),
        ("CLV",clv,"Rp/pelanggan"),("CLV/CAC",rasio_clv_cac,"rasio"),
        ("Kontribusi maksimum",kontribusi_maksimum,"Rp/bulan"),
        ("Selisih biaya tetap",selisih_biaya_tetap,"Rp/bulan"),
    ]
])
simpan_csv("ab_simulasi.csv", [
    {"variasi":lab,"checkout":1000,"paid_order":paid,"batal":16,"keluhan":kel,
     "completion":paid/1000,"batal_per_paid":16/paid,"keluhan_per_paid":kel/paid,
     "status":"simulasi"}
    for lab,paid,kel in [("A",520,15),("B",590,17)]
])
simpan_csv("sensitivitas_biaya.csv", [
    {"biaya_variabel_Rp":v,"kontribusi_Rp":pendapatan_order-v,
     "BEP_order":ceil(biaya_tetap/(pendapatan_order-v)),
     "CLV_CAC":(pendapatan_order-v)*2*umur_pelanggan/cac,"status":"simulasi"}
    for v in [5500,6500,7500]
])
# Pemeriksaan konsistensi baseline dengan workbook. Simulasi tidak menguji kausalitas.
assert [r["forecast_order"] for r in skenario] == [11850,13167,14747]
assert kapasitas == 14000 and skenario[-1]["sisa_kapasitas"] == -747
assert bep == 18988 and kontribusi_order == 7900
assert abs(rasio_clv_cac - 3.792) < 1e-9 and selisih_biaya_tetap == -39400000
assert abs((b-a)*100 - 7) < 1e-9

# 7. Grafik SVG (bisa dibuka di browser tanpa library tambahan)
# SVG adalah format gambar vektor; grafik menggunakan angka simulasi yang sama.
def svg_text(x, y, teks, size=15, anchor="middle", weight="400",
             color="#17324d"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
            f'font-family="Arial,sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">'
            f'{escape(str(teks))}</text>')

def chart_start(judul, subtitle, maksimum, step):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="500" viewBox="0 0 900 500">',
             '<rect width="900" height="500" fill="white"/>',
             svg_text(450, 35, judul, 23, weight="700"),
             svg_text(450, 60, subtitle, 15, color="#51677b")]
    for tick in range(0, maksimum + 1, step):
        y = 420 - tick / maksimum * 320
        parts.append(f'<line x1="70" y1="{y}" x2="870" y2="{y}" '
                     'stroke="#dbe4eb"/>')
        parts.append(svg_text(60, y+5, tick, 13, "end"))
    parts.append('<path d="M70 100 V420 H870" fill="none" '
                 'stroke="#17324d" stroke-width="1.3"/>')
    return parts

def simpan_svg(nama, parts):
    (output / nama).write_text("\n".join(parts + ["</svg>"]),
                               encoding="utf-8")

def grafik_batang(nama, judul, label, values, maksimum, step):
    p = chart_start(judul, "Indeks - data simulasi", maksimum, step)
    jarak = 780 / len(label)
    lebar = min(125, jarak * .58)
    for i, (lab, val) in enumerate(zip(label, values)):
        x = 80 + jarak * (i + .5)
        tinggi = val / maksimum * 320
        y = 420 - tinggi
        p.append(f'<rect x="{x-lebar/2}" y="{y}" width="{lebar}" '
                 f'height="{tinggi}" fill="#197c80" rx="3"/>')
        p.append(svg_text(x, y-9, f"{val:.2f}".rstrip("0").rstrip("."), 15,
                          weight="700"))
        p.append(svg_text(x, 446, lab))
    simpan_svg(nama, p)

# Grafik tren bulanan dengan moving average
p = chart_start("Tren pesanan dan moving average 3 bulan",
                "Indeks bulanan 2025 - data simulasi", 160, 20)
def titik(i, val):
    return (90 + 760 * i / 11, 420 - val / 160 * 320)

for values, color, dash in [(indeks, "#197c80", ""), (ma3, "#d58b31", "7 5")]:
    xy = [titik(i, v) for i, v in enumerate(values) if v is not None]
    points = " ".join(f"{x:.2f},{y:.2f}" for x, y in xy)
    p.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
             f'stroke-width="3.2" stroke-dasharray="{dash}"/>')
    for x, y in xy:
        p.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.7" fill="{color}"/>')
for i, lab in enumerate(bulan):
    p.append(svg_text(titik(i, 0)[0], 445, lab, 13))
p.append('<line x1="235" y1="475" x2="265" y2="475" '
         'stroke="#197c80" stroke-width="3"/>')
p.append(svg_text(275, 480, "Indeks pesanan", 14, "start"))
p.append('<line x1="470" y1="475" x2="500" y2="475" '
         'stroke="#d58b31" stroke-width="3" stroke-dasharray="7 5"/>')
p.append(svg_text(510, 480, "Moving average 3 bulan", 14, "start"))
simpan_svg("tren_pesanan_simulasi.svg", p)

grafik_batang("skenario_permintaan.svg",
              "Skenario permintaan Januari 2026",
              [r["skenario"] for r in skenario],
              [r["forecast_indeks_bulan_depan"] for r in skenario], 160, 20)
grafik_batang("funnel_simulasi.svg", "Funnel pemasaran 30 hari",
              tahap, jumlah, 100, 20)

print("\nBERHASIL. File CSV dan grafik SVG disimpan di:")
print(output)
print("Buka file SVG dengan browser, dan CSV dengan Excel.")
