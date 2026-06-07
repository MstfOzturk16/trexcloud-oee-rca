# -*- coding: utf-8 -*-
"""make_sunum2.py — trexCloud Hackathon Sunumu v2"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

OUT  = r"D:\hackathon_v1\sunum_v2.pptx"
IMGS = r"D:\hackathon_v1\analysis\outputs"

# Renkler
C_BG    = RGBColor(0x0f,0x11,0x17)
C_CARD  = RGBColor(0x16,0x1c,0x27)
C_CARD2 = RGBColor(0x0d,0x21,0x37)
C_DARK  = RGBColor(0x08,0x0c,0x14)
C_BDR   = RGBColor(0x1e,0x3a,0x5c)
C_TEXT  = RGBColor(0xe0,0xe6,0xf0)
C_SUB   = RGBColor(0x90,0xa4,0xae)
C_DIM   = RGBColor(0x60,0x7d,0x8b)
C_CYAN  = RGBColor(0x4f,0xc3,0xf7)
C_GREEN = RGBColor(0x69,0xf0,0xae)
C_ORA   = RGBColor(0xff,0xab,0x40)
C_RED   = RGBColor(0xef,0x53,0x50)
C_PUR   = RGBColor(0xce,0x93,0xd8)
C_BLUE  = RGBColor(0x15,0x65,0xc0)
C_WHITE = RGBColor(0xff,0xff,0xff)
C_GOLD  = RGBColor(0xff,0xd7,0x00)
C_NAVY  = RGBColor(0x0a,0x14,0x28)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]
W, H  = 13.33, 7.5

def slide():
    return prs.slides.add_slide(blank)

def bg(s, color=None):
    c = color or C_BG
    sh = s.shapes.add_shape(1, 0, 0, Inches(W), Inches(H))
    sh.fill.solid(); sh.fill.fore_color.rgb = c; sh.line.fill.background()
    return sh

def box(s, x, y, w, h, fill, bdr=None, bw=Pt(0.75)):
    sh = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if bdr: sh.line.color.rgb = bdr; sh.line.width = bw
    else:   sh.line.fill.background()
    return sh

def txt(s, text, x, y, w, h, sz=16, clr=None, bold=False,
        align=PP_ALIGN.LEFT, italic=False):
    clr = clr or C_TEXT
    tb  = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf  = tb.text_frame; tf.word_wrap = True
    p   = tf.paragraphs[0]; p.alignment = align
    r   = p.add_run(); r.text = text
    r.font.size = Pt(sz); r.font.color.rgb = clr
    r.font.bold = bold; r.font.italic = italic
    r.font.name = "Segoe UI"
    return tb

def img(s, name, x, y, w=None, h=None):
    path = os.path.join(IMGS, name)
    if not os.path.exists(path):
        return
    kw = {}
    if w: kw["width"]  = Inches(w)
    if h: kw["height"] = Inches(h)
    return s.shapes.add_picture(path, Inches(x), Inches(y), **kw)

def accentbar(s, color, height=0.07):
    box(s, 0, 0, W, height, color)

def pill(s, text, x, y, color, sz=9):
    cw = max(len(text)*0.082 + 0.24, 0.9)
    bg_c = RGBColor(
        min(255, int(color[0]*0.15 + 0x0f*0.85)),
        min(255, int(color[1]*0.15 + 0x11*0.85)),
        min(255, int(color[2]*0.15 + 0x17*0.85)),
    )
    b = box(s, x, y, cw, 0.28, bg_c, bdr=color, bw=Pt(0.6))
    txt(s, text, x+0.07, y+0.025, cw-0.1, 0.24, sz=sz, clr=color, bold=True)
    return x + cw + 0.14

def kpi(s, num, lbl, x, y, color, w=2.8, h=1.55, unit=""):
    box(s, x, y, w, h, C_CARD, bdr=C_BDR)
    box(s, x, y, w, 0.06, color)
    txt(s, num, x+0.17, y+0.15, w-0.3, 0.88, sz=42, clr=color, bold=True)
    if unit:
        txt(s, unit, x+0.17+len(num)*0.28, y+0.35, 0.6, 0.4, sz=16, clr=color)
    txt(s, lbl, x+0.17, y+h-0.5, w-0.3, 0.42, sz=9.5, clr=C_DIM)

def blt(s, items, x, y, w, gap=0.42, sz=12.5, clr=None, dot=None):
    clr = clr or C_TEXT; dot = dot or C_CYAN
    for i, item in enumerate(items):
        cy = y + i*gap
        box(s, x, cy+0.09, 0.065, 0.065, dot)
        txt(s, item, x+0.18, cy, w-0.18, 0.38, sz=sz, clr=clr)

def divider(s, y, color=None):
    box(s, 0.4, y, W-0.8, 0.008, color or C_BDR)

def section_chip(s, text, accent):
    pill(s, text, 0.45, 0.16, accent, sz=8.5)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — KAPAK (yeni tasarım)
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s, C_DARK)

# Sol koyu gradient panel
box(s, 0, 0, 7.2, H, C_NAVY)
# Sol panel üst accent çizgisi
box(s, 0, 0, 7.2, 0.07, C_CYAN)
# Dikey ayraç çizgisi
box(s, 7.2, 0, 0.004, H, C_CYAN)

# Sağ panel hafif
box(s, 7.204, 0, W-7.204, H, C_BG)
box(s, 7.204, 0, W-7.204, 0.07, C_BLUE)

# Sol: Ana başlık
txt(s, "trexCloud", 0.55, 0.9, 6.5, 1.6, sz=72, clr=C_CYAN, bold=True)
txt(s, "OEE & Kök Neden Analizi", 0.55, 2.4, 6.5, 0.9, sz=28, clr=C_WHITE, bold=True)
# Yatay çizgi
box(s, 0.55, 3.42, 5.5, 0.05, C_CYAN)
txt(s, "Uludağ Üniversitesi YZ Topluluğu Hackathon 2026",
    0.55, 3.6, 6.5, 0.45, sz=14, clr=C_SUB)
txt(s, "Solo Analiz  ·  Python  ·  DuckDB  ·  Streamlit  ·  Plotly",
    0.55, 4.08, 6.5, 0.38, sz=11.5, clr=C_DIM)

# Sol alt: 4 büyük metrik
metrics = [
    ("0.78→2.52", "%",  "OEE Paradoksu", C_CYAN),
    ("5",         "%",  "P Darboğazı",   C_RED),
    ("7/7",       "",   "Cascade Kanıt", C_GREEN),
    ("6",         "",   "Veri Tuzağı",   C_ORA),
]
for i, (n, u, l, c) in enumerate(metrics):
    xi = 0.55 + i * 1.65
    box(s, xi, 5.15, 1.55, 2.0, C_CARD, bdr=C_BDR)
    box(s, xi, 5.15, 1.55, 0.055, c)
    txt(s, n, xi+0.1, 5.25, 1.3, 0.75, sz=26, clr=c, bold=True)
    txt(s, u, xi+0.1+len(n)*0.17, 5.38, 0.35, 0.3, sz=13, clr=c)
    txt(s, l, xi+0.1, 5.98, 1.35, 0.45, sz=9, clr=C_DIM)

# Sağ panel: seviye badge'leri + açıklama
txt(s, "Hackathon Seviyeleri", 7.5, 0.55, 5.5, 0.45, sz=11, clr=C_DIM)
box(s, 7.5, 1.05, 5.5, 0.07, C_CARD)  # divider

levels = [
    (C_SUB,  "🥉 Bronz",  "Alarm ve duruş listesi"),
    (C_SUB,  "🥈 Gümüş", "Pareto analizi"),
    (C_ORA,  "🥇 Altın",  "Zaman damgası + nedensellik"),
    (C_GOLD, "⭐ Platin", "What-If + RCA entegrasyonu"),
]
for i, (c, lvl, desc) in enumerate(levels):
    y = 1.25 + i * 1.28
    box(s, 7.5, y, 5.5, 1.1, C_CARD, bdr=C_BDR)
    box(s, 7.5, y, 0.06, 1.1, c)
    txt(s, lvl,  7.72, y+0.1,  3.0, 0.42, sz=15, clr=c, bold=True)
    txt(s, desc, 7.72, y+0.52, 5.0, 0.42, sz=12, clr=C_SUB)
    if i == 3:  # Platin highlight
        box(s, 7.5, y, 5.5, 1.1, C_CARD2, bdr=C_GOLD, bw=Pt(1.5))
        box(s, 7.5, y, 0.06, 1.1, C_GOLD)
        txt(s, lvl,  7.72, y+0.1,  3.0, 0.42, sz=15, clr=C_GOLD, bold=True)
        txt(s, desc, 7.72, y+0.52, 5.0, 0.42, sz=12, clr=C_SUB)
        txt(s, "← Bizim Seviyemiz", 10.4, y+0.25, 2.4, 0.38, sz=11, clr=C_GOLD, italic=True)

# Alt footer
box(s, 0, 7.08, W, 0.42, C_CARD)
txt(s, "Gerçek CNC üretim verisi  ·  9 Makine  ·  12 Ay  ·  Fanuc / Mitsubishi / Nukon TurboCut",
    0.5, 7.13, 12.3, 0.3, sz=10, clr=C_DIM, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — HİKAYE: VERİ NEYİ GİZLİYOR?
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_CYAN)
section_chip(s, "ÖZET", C_CYAN)
txt(s, "Veri Bize Yalan Söylüyordu", 0.45, 0.55, 12, 0.65, sz=32, clr=C_WHITE, bold=True)
txt(s, "OEE %0.78 görünüyordu. Gerçekte %2.52. Asıl sorun çok daha derin.",
    0.45, 1.15, 12, 0.4, sz=14, clr=C_SUB)

# 3 büyük akış kartı
cards = [
    (0.35, C_RED,  "❶  Veri Kalitesi",
     "6 kritik tuzak\ncp1254 encoding, UTC±3 karışıklığı,\n55 tutarsız OEE satırı, DuckDB case-insensitive...\nÇoğu takımın kaçırdığı sorunlar."),
    (4.6,  C_CYAN, "❷  OEE Paradoksu",
     "24 saatlik payda fabrikayı yanıltıyor.\nTek vardiya (08-17) gerçeği ortaya çıkarılıyor.\nA: %51 → %81, OEE: %0.78 → %2.52\nAsıl darboğaz: P = %5"),
    (8.85, C_ORA,  "❸  Cascade RCA + Köprü",
     "M1 hava basıncı → M2 emergency stop\n7 olayda %100 tekrarlayan pattern\nNighwatch telemetriyle nedensellik kanıtı\nRCA bulgusunu What-If'e bağladık"),
]
for cx, color, title, body in cards:
    box(s, cx, 1.75, 4.1, 5.35, C_CARD, bdr=C_BDR)
    box(s, cx, 1.75, 4.1, 0.06, color)
    txt(s, title, cx+0.2, 1.9, 3.7, 0.55, sz=16, clr=color, bold=True)
    box(s, cx+0.2, 2.55, 3.7, 0.004, C_BDR)
    txt(s, body, cx+0.2, 2.68, 3.7, 4.0, sz=12.5, clr=C_TEXT)

# Alt birleştirici ok
txt(s, "→", 4.27, 4.3, 0.45, 0.6, sz=28, clr=C_GOLD, bold=True, align=PP_ALIGN.CENTER)
txt(s, "→", 8.52, 4.3, 0.45, 0.6, sz=28, clr=C_GOLD, bold=True, align=PP_ALIGN.CENTER)
txt(s, "Platin Köprü: Her iki zorluğu birleştirdik",
    3.5, 7.1, 6.4, 0.35, sz=11, clr=C_GOLD, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — VERİ KALİTESİ
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_RED)
section_chip(s, "VERİ MÜHENDİSLİĞİ", C_RED)
txt(s, "6 Kritik Tuzak — Çoğu Takımın Kaçırdığı Sorunlar",
    0.45, 0.55, 12, 0.65, sz=26, clr=C_WHITE, bold=True)

traps = [
    (C_RED,   "🔴 ENCODING",     "cp1254 ≠ UTF-8",
     "reading_def, unit, alert dosyaları Windows-1254. UTF-8 ile açmak satır kaybı yaratır → duruşların %56'sı 'nedensiz' görünür."),
    (C_RED,   "🔴 SAAT DİLİMİ",  "alert UTC / OEE +03",
     "alert tablosu UTC, stoppage/oee tabloları yerel saat. Naif karşılaştırma → 3 saatlik kayma ve yanlış cascade eşleşmesi."),
    (C_RED,   "🔴 TUTARSIZ OEE", "55 kirli satır",
     "PlannedStop + UnplannedStop > WorkTotal olan 55 satır filtre gerektiriyor. Dahil edilirse OEE hesabı çöküyor."),
    (C_ORA,   "🟡 DUCKDB",       "Case-insensitive çakışma",
     "'p' (planned) ile 'P' (performance) karışıyor. Alias zorunlu. Çoğu takım bunu fark etmiyor."),
    (C_ORA,   "🟡 Q YANILGISI",  "AVG(Q) üretimsiz günler",
     "ProductSum=0 olan günler dahil → Q=%70 görünüyor. Doğrusu: CASE WHEN product_sum>0 filtresi ile Q=%100."),
    (C_CYAN,  "🔵 OEE FORMÜLÜ",  "Jensen eşitsizliği",
     "OEE ≠ AVG(A)×AVG(P)×AVG(Q). Baseline günlük OEE ortalaması, senaryo OEE_baz×(A_yeni/A_eski) ile hesaplanmalı."),
]
for i, (col, title, sub, body) in enumerate(traps):
    r, c2 = i // 3, i % 3
    x = 0.32 + c2 * 4.33
    y = 1.42 + r * 2.82
    box(s, x, y, 4.15, 2.6, C_CARD, bdr=C_BDR)
    box(s, x, y, 4.15, 0.06, col)
    txt(s, title, x+0.18, y+0.1, 2.8, 0.38, sz=12, clr=col, bold=True)
    txt(s, sub,   x+0.18, y+0.45, 3.8, 0.3, sz=10, clr=C_SUB, italic=True)
    box(s, x+0.18, y+0.74, 3.75, 0.005, C_BDR)
    txt(s, body,  x+0.18, y+0.82, 3.75, 1.6, sz=11, clr=C_TEXT)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — OEE PARADOKSU (grafik + sayılar)
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_ORA)
section_chip(s, "OEE PARADOKSU", C_ORA)
txt(s, "24 Saatlik Payda Tüm Fabrikayı Yanıltıyor",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)

# Sol: grafik
img(s, "sunum_oee_karsilastirma.png", 0.3, 1.35, w=7.6, h=5.8)

# Sağ: 3 metrik kutu
kpi(s, "0.78", "Ham OEE — 24s payda\n(Yanıltıcı)",      8.15, 1.35, C_RED,  w=2.5, h=1.65)
kpi(s, "2.52", "Düzeltilmiş OEE — 9s\n(Gerçek)",        8.15, 3.15, C_GREEN, w=2.5, h=1.65)
kpi(s, "81",   "A Kullanılabilirlik\n(vardiya sonrası)", 10.75, 1.35, C_CYAN, w=2.35, h=1.65)
kpi(s, "51",   "A Ham (24s)\n(yanıltıcı)",               10.75, 3.15, C_RED,  w=2.35, h=1.65)

box(s, 8.1, 5.0, 5.0, 2.15, C_CARD2, bdr=C_BDR)
box(s, 8.1, 5.0, 0.06, 2.15, C_ORA)
txt(s, "Neden Yanıltıcı?", 8.3, 5.12, 4.6, 0.42, sz=12, clr=C_ORA, bold=True)
blt(s, [
    "WorkTotal = 24 saat kayıtlı",
    "Fabrika 08:00–17:00 çalışıyor",
    "Gece kapanma → unplanned sayılıyor",
    "Hafta sonu = 0 üretim, 48s kayıp",
], 8.3, 5.58, 4.7, gap=0.38, sz=11.5, clr=C_TEXT, dot=C_ORA)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — A × P × Q — GAUGE GRAFİK
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_RED)
section_chip(s, "DARBOĞAZ ANALİZİ", C_RED)
txt(s, "OEE Bileşen Analizi: Asıl Sorun Performans",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)

img(s, "sunum_apq_gauge.png", 0.3, 1.3, w=13.0, h=4.0)

# Açıklama kutuları
cols2 = [
    (0.35,  C_CYAN,  "A — Kullanılabilirlik: %81",
     "Vardiya düzeltmesi sonrası gerçek değer.\nMakine 9 saatlik vardiyanın %81'inde açık.\nDünya standardı: %85+"),
    (4.6,   C_RED,   "P — Performans: %5  ⚠️",
     "KRİTİK DARBOĞAZ.\nNet çalışma süresinin %95'i\nsetup, bekleme, boş çalışmada geçiyor."),
    (8.85,  C_GREEN, "Q — Kalite: %100",
     "Veri setinde scrap = 0 kayıtlı.\nScrapeSum = 0 (hackathon verisi).\nKalite senaryoları simüle edilmeli."),
]
for cx, color, title, body in cols2:
    box(s, cx, 5.5, 4.1, 1.75, C_CARD, bdr=C_BDR)
    box(s, cx, 5.5, 4.1, 0.055, color)
    txt(s, title, cx+0.18, 5.62, 3.7, 0.42, sz=12.5, clr=color, bold=True)
    txt(s, body,  cx+0.18, 6.08, 3.7, 1.05, sz=11.5, clr=C_TEXT)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — WHAT-IF SİMÜLASYONU
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_CYAN)
section_chip(s, "WHAT-IF SİMÜLASYONU", C_CYAN)
txt(s, "Tüm Makineler İçin İnteraktif Senaryo Analizi",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)

img(s, "sunum_whatif.png", 0.3, 1.35, w=8.0, h=5.8)

# Sağ: yöntem + örnek
box(s, 8.5, 1.35, 4.55, 2.6, C_CARD, bdr=C_BDR)
box(s, 8.5, 1.35, 4.55, 0.06, C_CYAN)
txt(s, "Hesaplama Motoru", 8.7, 1.5, 4.15, 0.42, sz=13, clr=C_CYAN, bold=True)
blt(s, [
    "WorkingTime sabit kalır",
    "PlannedTime → azaltılır",
    "A_yeni = WT / PT_yeni",
    "OEE = OEE_baz × (A_yeni/A_eski)",
    "Reklasifikasyon da modellendi",
], 8.7, 2.0, 4.25, gap=0.38, sz=12, clr=C_TEXT, dot=C_CYAN)

box(s, 8.5, 4.12, 4.55, 2.0, C_CARD2, bdr=C_BDR)
box(s, 8.5, 4.12, 4.55, 0.06, C_GREEN)
txt(s, "Örnek: Makine 1 — %30 Azaltım", 8.7, 4.27, 4.15, 0.42, sz=13, clr=C_GREEN, bold=True)

ex_metrics = [("40→54", "%", "A artışı"), ("479", "s", "Kurtarılan saat")]
for i, (n, u, l) in enumerate(ex_metrics):
    xi = 8.7 + i * 2.2
    txt(s, n, xi, 4.75, 2.0, 0.75, sz=28, clr=C_GREEN, bold=True)
    txt(s, u, xi+len(n)*0.195, 4.85, 0.4, 0.35, sz=14, clr=C_GREEN)
    txt(s, l, xi, 5.5, 2.1, 0.35, sz=10, clr=C_DIM)

box(s, 8.5, 6.28, 4.55, 0.87, C_CARD, bdr=C_BDR)
txt(s, "💡  Dashboard'da her makine ve kategori için canlı hesaplama",
    8.68, 6.4, 4.28, 0.62, sz=11, clr=C_ORA)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — CASCADE KEŞFİ
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_RED)
section_chip(s, "KÖK NEDEN ANALİZİ", C_RED)
txt(s, "Cascade Keşfi: M1 Makine 1 → M2 Makine 2",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)
txt(s, "Makine 2'nin neden durduğunu kimse bilmiyordu. Veriler gerçeği ortaya çıkardı.",
    0.45, 1.12, 12, 0.38, sz=13.5, clr=C_SUB)

img(s, "sunum_cascade_timeline.png", 0.3, 1.6, w=8.3, h=5.55)

# Sağ
box(s, 8.82, 1.6, 4.18, 2.7, C_CARD, bdr=C_BDR)
box(s, 8.82, 1.6, 4.18, 0.06, C_RED)
txt(s, "Tespit Edilen Pattern", 9.02, 1.75, 3.78, 0.42, sz=13, clr=C_RED, bold=True)
blt(s, [
    "7 farklı tarihte aynı senaryo",
    "M1: AIR PRESSURE FAILED",
    "≈12 dakika sonra M2: EMERGENCY",
    "Tüm olaylar 07:34–07:47 saatinde",
    "Kasım–Nisan: frekans artıyor",
], 9.02, 2.24, 3.9, gap=0.4, sz=12.5, clr=C_TEXT, dot=C_RED)

box(s, 8.82, 4.48, 4.18, 2.67, C_CARD2, bdr=C_BDR)
box(s, 8.82, 4.48, 4.18, 0.06, C_ORA)
txt(s, "2 Katmanlı Pipeline", 9.02, 4.63, 3.78, 0.42, sz=13, clr=C_ORA, bold=True)
blt(s, [
    "Katman 1: Makine içi alarm kümeleme",
    "± 30 dk temporal pencere",
    "Katman 2: Makineler arası analiz",
    "unit_uid eşleme + zaman sırası",
    "Nightwatch ile telemetri doğrulama",
], 9.02, 5.1, 3.9, gap=0.37, sz=12, clr=C_TEXT, dot=C_ORA)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — 7 OLAY TABLOSU
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_RED)
section_chip(s, "NEDENSELLİK KANITLARI", C_RED)
txt(s, "7 Olayın Tamamında: M2 Bağımsız Alarm = SIFIR",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)

hdrs = ["Olay", "Tarih", "M1 Alarm", "M2 Stop", "Gecikme", "M2 Bağımsız Alarm", "Sonuç"]
cws  = [0.65, 1.85, 1.35, 1.35, 1.1, 2.45, 1.35]
cxs  = [0.3]
for w in cws[:-1]: cxs.append(cxs[-1]+w+0.04)

box(s, 0.3, 1.45, 12.7, 0.52, C_CARD2, bdr=C_BDR)
for h, cx, cw in zip(hdrs, cxs, cws):
    txt(s, h, cx+0.06, 1.52, cw, 0.38, sz=9.5, clr=C_CYAN, bold=True)

rows = [
    ("1","2026-01-12","07:47","07:59:26","12.4 dk","0 ← Sıfır","✅ Cascade"),
    ("2","2026-01-27","07:43","07:56:20","13.3 dk","0 ← Sıfır","✅ Cascade"),
    ("3","2026-02-19","07:40","07:52:08","12.1 dk","0 ← Sıfır","✅ Cascade"),
    ("4","2026-03-04","07:46","07:48:43"," 2.7 dk","0 ← Sıfır","✅ Cascade"),
    ("5","2026-03-26","07:40","08:09:10","29.2 dk","0 ← Sıfır","✅ Cascade"),
    ("6","2026-03-27","07:41","07:43:11"," 2.2 dk","0 ← Sıfır","✅ Cascade"),
    ("7","2026-04-14","07:34","07:47:57","13.9 dk","0 ← Sıfır","✅ Cascade"),
]
for i, row in enumerate(rows):
    y = 2.0 + i * 0.605
    bg_c = C_CARD if i%2==0 else C_CARD2
    box(s, 0.3, y, 12.7, 0.56, bg_c, bdr=C_BDR)
    for j, (cell, cx, cw) in enumerate(zip(row, cxs, cws)):
        clr = C_GREEN if j==6 else (C_GREEN if j==5 else C_TEXT)
        bold = j in (5, 6)
        txt(s, cell, cx+0.06, y+0.1, cw-0.06, 0.36, sz=12, clr=clr, bold=bold)

box(s, 0.3, 6.28, 12.7, 0.98, C_CARD2, bdr=C_BDR)
box(s, 0.3, 6.28, 0.06, 0.98, C_GREEN)
txt(s, "✅  7 olayın TAMAMINDA M2'nin bağımsız alarmı SIFIR. "
       "M2 kendi arızasından değil, M1 hava basıncı düşüşünün fabrika ağından yayılmasından durmuştur. "
       "Nedensellik %100 kanıtlandı.",
    0.55, 6.42, 12.35, 0.7, sz=12.5, clr=C_GREEN)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — TELEMETRİ KANITLARI
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_PUR)
section_chip(s, "NIGHTWATCH TELEMETRİ", C_PUR)
txt(s, "Mikro Düzey Kanıt: Nightwatch + MES Entegrasyonu",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)

img(s, "nedensellik_olay_01.png", 0.3, 1.5, w=8.8, h=5.7)

box(s, 9.35, 1.5, 3.7, 2.55, C_CARD, bdr=C_BDR)
box(s, 9.35, 1.5, 3.7, 0.06, C_PUR)
txt(s, "Grafik Nasıl Okunur?", 9.55, 1.65, 3.3, 0.42, sz=12, clr=C_PUR, bold=True)
blt(s, [
    "Kırmızı: M1 hava basıncı düşüşü",
    "Turuncu: M2 EMERGENCY STOP",
    "Gri bölge: cascade zaman penceresi",
    "M2 alarm = SIFIR (bağımsız değil)",
], 9.55, 2.16, 3.45, gap=0.38, sz=11.5, clr=C_TEXT, dot=C_PUR)

box(s, 9.35, 4.23, 3.7, 2.92, C_CARD2, bdr=C_BDR)
box(s, 9.35, 4.23, 3.7, 0.06, C_ORA)
txt(s, "Teknik Zorluk", 9.55, 4.38, 3.3, 0.42, sz=12, clr=C_ORA, bold=True)
blt(s, [
    "19 parçalı nightwatch CSV",
    "6.2 milyon+ satır telemetri",
    "Glob + zaman filtreli sorgu",
    "UTC → yerel dönüşüm (±3s)",
    "unit_uid + readingdef_uid eşleme",
], 9.55, 4.82, 3.45, gap=0.38, sz=11.5, clr=C_TEXT, dot=C_ORA)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — KÖK NEDEN + SAAT PROFİLİ
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_RED)
section_chip(s, "KÖK NEDEN", C_RED)
txt(s, "Fabrika Hava Hattı — Vardiya Başı Basınç Sorunu",
    0.45, 0.55, 12, 0.65, sz=26, clr=C_WHITE, bold=True)

img(s, "sunum_saat_profili.png", 0.3, 1.35, w=7.6, h=5.8)

box(s, 8.1, 1.35, 4.9, 5.8, C_CARD, bdr=C_BDR)
box(s, 8.1, 1.35, 4.9, 0.06, C_RED)
txt(s, "Tespit Edilen Kök Neden", 8.3, 1.5, 4.5, 0.42, sz=13, clr=C_RED, bold=True)
blt(s, [
    "Tüm 7 olay: 07:34–07:47 arasında",
    "Sadece Pzt–Cum, vardiya başında",
    "M1 + TurboCut 400 aynı alarm → tesis geneli",
    "Fabrika hava hattı gece soğuyor",
    "Sabah kompresor devreye girdiğinde",
    "basınç yeterli seviyeye ulaşamıyor",
    "Sistem 08:00+ sonrası stabilize oluyor",
], 8.3, 2.0, 4.65, gap=0.41, sz=12.5, clr=C_TEXT, dot=C_RED)

box(s, 8.1, 5.38, 4.9, 1.77, C_CARD2, bdr=C_BDR)
box(s, 8.1, 5.38, 4.9, 0.06, C_ORA)
txt(s, "Çözüm Önerisi", 8.3, 5.53, 4.5, 0.42, sz=13, clr=C_ORA, bold=True)
blt(s, [
    "Vardiya başı basınç ön-şartlandırması",
    "07:00'de kompresor devreye girsin",
    "M1+M2 hava hattı ayrı valfe bağlanabilir",
], 8.3, 5.98, 4.65, gap=0.38, sz=12, clr=C_TEXT, dot=C_ORA)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — PLATİN KÖPRÜ
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_GOLD)
section_chip(s, "PLATİN KÖPRÜ", C_GOLD)
txt(s, "RCA × What-If: Cascade Çözülürse Ne Olur?",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)

# Akış diyagramı — 3 kutu + 2 ok
def flow_box(s, x, y, w, h, color, title, body):
    box(s, x, y, w, h, C_CARD, bdr=C_BDR)
    box(s, x, y, w, 0.06, color)
    txt(s, title, x+0.18, y+0.1, w-0.3, 0.42, sz=13, clr=color, bold=True)
    txt(s, body,  x+0.18, y+0.62, w-0.3, h-0.75, sz=12, clr=C_TEXT)

flow_box(s, 0.35, 1.45, 3.7, 2.55, C_RED, "❶ RCA Bulgusu",
         "7 cascade olayı\nToplamda ~84 dakika duruş\nM1 kaynaklı, TurboCut da etkileniyor\nTesisten kaynaklı pnömatik sorun")
txt(s, "→", 4.2, 2.4, 0.6, 0.7, sz=32, clr=C_GOLD, bold=True, align=PP_ALIGN.CENTER)
flow_box(s, 4.95, 1.45, 3.5, 2.55, C_ORA, "❷ What-If Girişi",
         "Cascade duruşları PlannedStop'a taşı\nUnplannedStop azalır\nA yükselir\nOEE motoru yeniden hesaplar")
txt(s, "→", 8.6, 2.4, 0.6, 0.7, sz=32, clr=C_GOLD, bold=True, align=PP_ALIGN.CENTER)
flow_box(s, 9.35, 1.45, 3.65, 2.55, C_GREEN, "❸ OEE Etkisi",
         "A: +1.4 puan (M1+M2 için)\nOEE: %1.25 → %1.46\nYıllık ~84 dk duruş önlenir\nTüm tesis için ölçeklenebilir")

# Alt: 4 büyük kart
kpi(s, "84",    "Yıllık cascade kaynaklı\ntoplam duruş",     0.35, 4.25, C_RED,   w=3.0, h=1.75)
kpi(s, "+1.4",  "A kullanılabilirlik\nartışı (M1+M2)",      3.55, 4.25, C_ORA,   w=3.0, h=1.75)
kpi(s, "1.46",  "OEE (cascade\nçözülürse)",                  6.75, 4.25, C_GREEN, w=3.0, h=1.75, unit="%")
kpi(s, "0",     "M2 bağımsız alarm\n(7 olayın tamamı)",     9.95, 4.25, C_CYAN,  w=3.05, h=1.75)

box(s, 0.35, 6.2, 12.65, 1.07, C_CARD2, bdr=C_BDR)
box(s, 0.35, 6.2, 0.06, 1.07, C_GOLD)
txt(s, "⭐  Bu analiz Bronz (alarm listeleme) ve Gümüş (Pareto) seviyelerini aşıyor. "
       "RCA bulgusunu What-If motoruna bağlamak ve OEE değişimini sayısallaştırmak → Platin seviye kriteri. "
       "İki zorluğu tek analizde birleştirdik.",
    0.58, 6.35, 12.28, 0.8, sz=12.5, clr=C_GOLD)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — İNTERAKTİF DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s); accentbar(s, C_GREEN)
section_chip(s, "DASHBOARD", C_GREEN)
txt(s, "Üretim Kalitesinde İnteraktif Dashboard",
    0.45, 0.55, 12, 0.65, sz=28, clr=C_WHITE, bold=True)
txt(s, "Streamlit + Plotly + DuckDB — 5 sekme, gerçek zamanlı hesaplama, dark industrial tema",
    0.45, 1.12, 12, 0.38, sz=13, clr=C_SUB)

tabs_info = [
    (C_ORA,   "📊", "Genel Bakış",
     ["OEE iğneli gauge", "KPI kartlar (A/P/Q/OEE)", "Makine bazlı tablo", "Pareto analizi"]),
    (C_CYAN,  "🔧", "What-If Simülatör",
     ["Makine + kategori seçici", "Slider ile oran ayarı", "Bullet gauge + bar grafik", "Reklasifikasyon aracı"]),
    (C_RED,   "🔍", "RCA / Cascade",
     ["7 olay scatter timeline", "Aylık frekans trendi", "Gecikme bar grafiği", "Nedensellik ispatı tablosu"]),
    (C_PUR,   "⚠️", "Veri Kalitesi",
     ["6 tuzak accordion", "KPI özet kartları", "Detaylı açıklamalar"]),
    (C_GREEN, "🕐", "Vardiya Analizi",
     ["Saat bazlı duruş profili", "P_duz (vardiya bazlı P)", "3-bant OEE karşılaştırma", "A düzeltme analizi"]),
]

for i, (col, ico, title, items) in enumerate(tabs_info):
    x = 0.32 + i * 2.58
    box(s, x, 1.65, 2.42, 5.45, C_CARD, bdr=C_BDR)
    box(s, x, 1.65, 2.42, 0.06, col)
    txt(s, ico,   x+0.15, 1.8,  0.5, 0.55, sz=22, clr=col)
    txt(s, title, x+0.65, 1.88, 1.65, 0.45, sz=13, clr=col, bold=True)
    box(s, x+0.18, 2.45, 2.05, 0.005, C_BDR)
    for j, item in enumerate(items):
        box(s, x+0.2, 2.58+j*0.7, 0.055, 0.055, col)
        txt(s, item, x+0.35, 2.55+j*0.7, 2.0, 0.35, sz=11.5, clr=C_TEXT)

box(s, 0.32, 7.12, 12.7, 0.28, C_CARD)
txt(s, "localhost:8501  ·  Python 3.11  ·  Streamlit 1.58  ·  Plotly  ·  DuckDB  ·  Solo geliştirme",
    0.5, 7.16, 12.3, 0.22, sz=9.5, clr=C_DIM, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 13 — KAPANIŞ / ÖZET
# ═══════════════════════════════════════════════════════════════════════════════
s = slide()
bg(s, C_DARK)
box(s, 0, 0, W, 0.07, C_CYAN)
box(s, 0, 0, 0.07, H, C_CYAN)

txt(s, "Özet", 0.4, 0.3, 4, 0.5, sz=13, clr=C_DIM)
txt(s, "Veriyle Konuşan Analiz", 0.4, 0.75, 10, 0.85, sz=38, clr=C_WHITE, bold=True)
box(s, 0.4, 1.65, 6.0, 0.05, C_CYAN)

bullets_left = [
    ("✅", C_GREEN,  "6 veri tuzağı tespit ve çözüldü"),
    ("✅", C_GREEN,  "OEE paradoksu kanıtlandı (%0.78→%2.52)"),
    ("✅", C_GREEN,  "P=%5 asıl darboğaz belirlendi"),
    ("✅", C_CYAN,   "What-If motoru tüm makineler için"),
    ("✅", C_CYAN,   "Cascade: 7/7 olayda nedensellik ispatı"),
    ("✅", C_GOLD,   "RCA + What-If Platin köprüsü kuruldu"),
    ("✅", C_ORA,    "5 sekmeli interaktif dashboard teslim"),
]
for i, (ico, col, text) in enumerate(bullets_left):
    y = 1.85 + i * 0.55
    txt(s, ico, 0.4, y, 0.4, 0.42, sz=16, clr=col, bold=True)
    txt(s, text, 0.85, y+0.02, 5.7, 0.42, sz=14, clr=C_TEXT)

# Sağ: büyük sayılar grid
nums = [
    ("2.52", "%",  "Düzeltilmiş OEE",  C_CYAN),
    ("5",    "%",  "P Darboğazı",       C_RED),
    ("7/7",  "",   "Cascade Kanıt",     C_GREEN),
    ("84",   "dk", "Önlenebilir Duruş", C_ORA),
]
for i, (n, u, l, c) in enumerate(nums):
    r2, c2 = i//2, i%2
    x = 6.8 + c2 * 3.3
    y = 1.5 + r2 * 2.6
    box(s, x, y, 3.1, 2.35, C_CARD, bdr=C_BDR)
    box(s, x, y, 3.1, 0.06, c)
    txt(s, n, x+0.2, y+0.15, 2.6, 1.1, sz=52, clr=c, bold=True)
    txt(s, u, x+0.2+len(n)*0.34, y+0.5, 0.6, 0.4, sz=20, clr=c)
    txt(s, l, x+0.2, y+1.8, 2.7, 0.42, sz=10.5, clr=C_DIM)

box(s, 0.35, 6.75, 12.65, 0.65, C_CARD)
box(s, 0.35, 6.75, 0.06, 0.65, C_CYAN)
txt(s, "Uludağ Üniversitesi YZ Topluluğu Hackathon 2026  ·  trexCloud Üretim Veri Seti  ·  Solo Analiz",
    0.6, 6.9, 12.2, 0.36, sz=11, clr=C_DIM, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
prs.save(OUT)
print(f"\n✅  Sunum kaydedildi: {OUT}")
print(f"    Slide sayısı: {len(prs.slides)}")
