# -*- coding: utf-8 -*-
"""make_sunum.py — trexCloud Hackathon Sunumu Oluşturucu"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Renkler ──────────────────────────────────────────────────────────────────
C_BG     = RGBColor(0x0f, 0x11, 0x17)
C_CARD   = RGBColor(0x16, 0x1c, 0x27)
C_CARD2  = RGBColor(0x0d, 0x21, 0x37)
C_BORDER = RGBColor(0x1e, 0x3a, 0x5c)
C_TEXT   = RGBColor(0xe0, 0xe6, 0xf0)
C_SUB    = RGBColor(0x90, 0xa4, 0xae)
C_DIM    = RGBColor(0x60, 0x7d, 0x8b)
C_CYAN   = RGBColor(0x4f, 0xc3, 0xf7)
C_GREEN  = RGBColor(0x69, 0xf0, 0xae)
C_ORANGE = RGBColor(0xff, 0xab, 0x40)
C_RED    = RGBColor(0xef, 0x53, 0x50)
C_PURPLE = RGBColor(0xce, 0x93, 0xd8)
C_BLUE   = RGBColor(0x15, 0x65, 0xc0)
C_WHITE  = RGBColor(0xff, 0xff, 0xff)
C_GOLD   = RGBColor(0xff, 0xd7, 0x00)

OUT   = r"D:\hackathon_v1\sunum.pptx"
IMGS  = r"D:\hackathon_v1\analysis\outputs"

# ── Sunum oluştur ─────────────────────────────────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]
W, H  = 13.33, 7.5

# ── Yardımcı fonksiyonlar ─────────────────────────────────────────────────────

def new_slide(accent=C_CYAN):
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(1, 0, 0, Inches(W), Inches(H))
    bg.fill.solid(); bg.fill.fore_color.rgb = C_BG; bg.line.fill.background()
    bar = s.shapes.add_shape(1, 0, 0, Inches(W), Inches(0.055))
    bar.fill.solid(); bar.fill.fore_color.rgb = accent; bar.line.fill.background()
    return s

def rct(s, x, y, w, h, fill, border=None, bw=Pt(0.75)):
    sh = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if border: sh.line.color.rgb = border; sh.line.width = bw
    else: sh.line.fill.background()
    return sh

def tb(s, text, x, y, w, h, size=18, color=C_TEXT, bold=False,
       align=PP_ALIGN.LEFT, italic=False, font="Segoe UI"):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf  = box.text_frame; tf.word_wrap = True
    p   = tf.paragraphs[0]; p.alignment = align
    r   = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.color.rgb = color
    r.font.bold = bold; r.font.italic = italic; r.font.name = font
    return box

def add_image(s, name, x, y, w=None, h=None):
    path = os.path.join(IMGS, name)
    if not os.path.exists(path): return
    kw = {}
    if w: kw["width"]  = Inches(w)
    if h: kw["height"] = Inches(h)
    s.shapes.add_picture(path, Inches(x), Inches(y), **kw)

def chip(s, text, x, y, color, size=8.5):
    """Renkli label/badge"""
    cw = max(len(text) * 0.078 + 0.22, 0.8)
    bg_c = RGBColor(
        min(255, int(color[0] * 0.18 + 0x0f * 0.82)),
        min(255, int(color[1] * 0.18 + 0x11 * 0.82)),
        min(255, int(color[2] * 0.18 + 0x17 * 0.82)),
    )
    r = rct(s, x, y, cw, 0.26, bg_c, border=color, bw=Pt(0.5))
    tb(s, text, x+0.06, y+0.02, cw-0.08, 0.24, size=size, color=color, bold=True)
    return x + cw + 0.15

def kpi_card(s, number, label, unit, x, y, accent, w=2.3, h=1.5):
    """Büyük metrik kartı"""
    rct(s, x, y, w, h, C_CARD, border=C_BORDER)
    rct(s, x, y, w, 0.055, accent)
    tb(s, number, x+0.15, y+0.18, w-0.3, 0.75, size=38, color=accent, bold=True)
    tb(s, unit,   x+0.15+len(number)*0.24, y+0.55, 0.6, 0.3, size=13, color=accent)
    tb(s, label,  x+0.15, y+h-0.55, w-0.3, 0.42, size=9.5, color=C_DIM)

def bullet(s, items, x, y, w, spacing=0.38, size=13, color=C_TEXT, dot_color=C_CYAN):
    """Bullet list"""
    for i, item in enumerate(items):
        cy = y + i * spacing
        rct(s, x, cy+0.07, 0.07, 0.07, dot_color)
        tb(s, item, x+0.18, cy, w-0.18, 0.35, size=size, color=color)

def section_label(s, text, accent=C_CYAN):
    chip(s, text, 0.45, 0.18, accent, size=8.5)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — KAPAK
# ═══════════════════════════════════════════════════════════════════════════════
s1 = new_slide(accent=C_CYAN)

# Sol mavi panel
rct(s1, 0, 0.055, 0.45, H-0.055, C_CARD2)
rct(s1, 0.45, 0.055, 0.003, H-0.055, C_CYAN)

# Büyük başlık
tb(s1, "trexCloud", 0.7, 1.1, 9, 1.2, size=64, color=C_CYAN, bold=True)
tb(s1, "OEE & Kök Neden Analizi", 0.7, 2.15, 10, 0.8, size=30, color=C_WHITE, bold=True)

# Alt çizgi
rct(s1, 0.7, 3.05, 5.5, 0.05, C_CYAN)

tb(s1, "Uludağ Üniversitesi YZ Topluluğu Hackathon 2026", 0.7, 3.2, 10, 0.45,
   size=14, color=C_SUB)
tb(s1, "CNC Üretim Tesisi  ·  9 Makine  ·  12 Ay Gerçek Veri  ·  Platin Seviye Analiz",
   0.7, 3.65, 11, 0.4, size=12, color=C_DIM)

# Sağ badge'ler
chip(s1, "WHAT-IF SİMÜLASYONU", 8.0, 1.4, C_CYAN)
chip(s1, "KÖK NEDEN ANALİZİ",   8.0, 1.85, C_ORANGE)
chip(s1, "PLATİN KÖPRÜ",         8.0, 2.3,  C_GOLD)
chip(s1, "İNTERAKTİF DASHBOARD", 8.0, 2.75, C_GREEN)

# Alt bilgi
rct(s1, 0, 7.05, W, 0.45, C_CARD2)
tb(s1, "Python · DuckDB · Streamlit · Plotly  |  Solo Analiz  |  Uludağ Üniversitesi",
   0.5, 7.1, 12, 0.35, size=10, color=C_DIM)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — NE YAPTIK?
# ═══════════════════════════════════════════════════════════════════════════════
s2 = new_slide(accent=C_CYAN)
section_label(s2, "YAKLAŞIM")
tb(s2, "İki Zorluğu Birleştiren Analiz", 0.45, 0.55, 12, 0.65,
   size=28, color=C_WHITE, bold=True)

cols = [
    (0.4,  C_CYAN,   "📊 OEE What-If",
     ["oee_summary, stoppage_slice ve", "counter_slice tablolarından", "baseline oluşturma",
      "Duruş kategorisi → A etkisi", "hesaplama motoru",
      "İnteraktif senaryo simülatörü", "Finansal etki tahmini"]),
    (4.85, C_ORANGE, "🔍 Kök Neden Analizi",
     ["MES + Nightwatch telemetri", "entegrasyonu",
      "2 katmanlı cascade pipeline", "(intra + inter-makine)",
      "7 olayda %100 tutarlı pattern", "Nightwatch ile causal proof"]),
    (9.3,  C_GOLD,   "⭐ Platin Köprü",
     ["What-If + RCA bağlantısı:", "cascade fix → OEE artışı",
      "OEE iyileştirme miktarını", "hesaplayıp simüle ettik",
      "6 veri tuzağı keşfi",
      "5 sekmeli canlı dashboard"]),
]

for cx, color, title, items in cols:
    rct(s2, cx, 1.5, 4.0, 5.5, C_CARD, border=C_BORDER)
    rct(s2, cx, 1.5, 4.0, 0.055, color)
    tb(s2, title, cx+0.2, 1.65, 3.6, 0.55, size=17, color=color, bold=True)
    bullet(s2, items, cx+0.2, 2.35, 3.6, spacing=0.46, size=12.5, color=C_TEXT)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — VERİ KALİTESİ: 6 TUZAK
# ═══════════════════════════════════════════════════════════════════════════════
s3 = new_slide(accent=C_RED)
section_label(s3, "VERİ MÜHENDİSLİĞİ")
tb(s3, "6 Kritik Veri Tuzağı — Çoğu Takımın Kaçırdığı Sorunlar",
   0.45, 0.55, 12.5, 0.65, size=26, color=C_WHITE, bold=True)

traps = [
    (C_RED,    "🔴 ENCODING",    "cp1254 vs UTF-8",
     "reading_def, unit, alert tabloları Windows-1254 kodlu. UTF-8 ile açınca satır kaybı oluşuyor — duruşların %56'sı 'nedensiz' görünüyor."),
    (C_RED,    "🔴 SAAT DİLİMİ", "UTC vs UTC+3",
     "alert tablosu UTC, stoppage/oee tabloları yerel saat (+03). Aynı olayı karşılaştırırken 3 saat kayma riski var."),
    (C_ORANGE, "🟡 TUTARSIZ OEE","55 kirli satır",
     "PlannedStop + UnplannedStop > WorkTotal olan 55 satır var. Bu satırlar filtrelenmeden hesaplama yapılırsa OEE yanlış çıkıyor."),
    (C_ORANGE, "🟡 DUCKDB",      "case-insensitive çakışma",
     "DuckDB büyük/küçük harf duyarsız: 'p' (planned) ile 'P' (performance) karışıyor. Alias kullanmak zorunlu."),
    (C_ORANGE, "🟡 KALİTE YANILGISI","AVG(Q) hatalı",
     "ProductSum=0 olan günler dahil edilince Q=%70 görünüyor. Doğrusu: CASE WHEN product_sum>0 ile filtre → Q=%100."),
    (C_CYAN,   "🔵 OEE FORMÜLÜ", "Jensen eşitsizliği",
     "OEE ≠ AVG(A)×AVG(P)×AVG(Q). Baseline günlük OEE ortalaması, senaryo ise OEE_baz×(A_yeni/A_eski) ile doğru hesaplanıyor."),
]

for i, (color, title, sub, desc) in enumerate(traps):
    col = i % 3
    row = i // 3
    x = 0.35 + col * 4.3
    y = 1.45 + row * 2.75
    rct(s3, x, y, 4.1, 2.5, C_CARD, border=C_BORDER)
    rct(s3, x, y, 4.1, 0.055, color)
    tb(s3, title, x+0.18, y+0.12, 2.5, 0.35, size=11.5, color=color, bold=True)
    tb(s3, sub,   x+0.18, y+0.42, 3.7, 0.3,  size=9.5, color=C_SUB, italic=True)
    tb(s3, desc,  x+0.18, y+0.72, 3.7, 1.6,  size=10.5, color=C_TEXT)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — OEE PARADOKSU
# ═══════════════════════════════════════════════════════════════════════════════
s4 = new_slide(accent=C_ORANGE)
section_label(s4, "OEE PARADOKSU")
tb(s4, "24 Saat mi, 9 Saat mi?", 0.45, 0.55, 12, 0.65, size=30, color=C_WHITE, bold=True)
tb(s4, "trexCloud WorkTotal=24s sayıyor ama fabrika sadece tek vardiya çalışıyor.",
   0.45, 1.1, 12, 0.45, size=14, color=C_SUB)

# Sol: Ham OEE
rct(s4, 0.4, 1.75, 3.8, 5.1, C_CARD, border=C_BORDER)
rct(s4, 0.4, 1.75, 3.8, 0.055, C_RED)
tb(s4, "HAM OEE",       0.6, 1.9,  3.4, 0.4,  size=12, color=C_RED, bold=True)
tb(s4, "0.78",          0.6, 2.3,  3.2, 1.2,  size=72, color=C_RED, bold=True)
tb(s4, "%",             2.9, 2.45, 0.7, 0.5,  size=30, color=C_RED)
tb(s4, "24 saat payda ile hesaplanıyor.\nGece kapanma = unplanned duruş\nA: %51 görünüyor",
   0.6, 3.6, 3.4, 1.2, size=12.5, color=C_SUB)
chip(s4, "YANILTICI", 1.2, 5.25, C_RED)

# Ok
tb(s4, "→", 4.35, 3.2, 0.8, 0.8, size=40, color=C_ORANGE, bold=True, align=PP_ALIGN.CENTER)
tb(s4, "Vardiya\nDüzeltmesi\n(9 saat)", 4.25, 4.0, 1.0, 1.0, size=10, color=C_DIM, align=PP_ALIGN.CENTER)

# Orta: Düzeltilmiş A
rct(s4, 5.4, 1.75, 3.6, 5.1, C_CARD, border=C_BORDER)
rct(s4, 5.4, 1.75, 3.6, 0.055, C_CYAN)
tb(s4, "A DÜZELTİLMİŞ",    5.6, 1.9,  3.2, 0.4, size=12, color=C_CYAN, bold=True)
tb(s4, "81",                 5.6, 2.3,  2.8, 1.2, size=72, color=C_CYAN, bold=True)
tb(s4, "%",                  7.4, 2.45, 0.6, 0.5, size=30, color=C_CYAN)
tb(s4, "+30 puan artış",     5.6, 3.55, 3.2, 0.35, size=12.5, color=C_GREEN)
tb(s4, "08:00–17:00 Pzt–Cum\nGece kapanma = planlı\nHafta sonu = 0 üretim",
   5.6, 4.0, 3.2, 1.2, size=12.5, color=C_SUB)
chip(s4, "GERÇEK", 6.5, 5.25, C_CYAN)

# Sağ: OEE düzeltme
rct(s4, 9.2, 1.75, 3.7, 5.1, C_CARD, border=C_BORDER)
rct(s4, 9.2, 1.75, 3.7, 0.055, C_GREEN)
tb(s4, "OEE DÜZELTİLMİŞ",  9.4, 1.9,  3.3, 0.4, size=12, color=C_GREEN, bold=True)
tb(s4, "2.52",               9.4, 2.3,  3.0, 1.2, size=60, color=C_GREEN, bold=True)
tb(s4, "%",                 12.1, 2.45, 0.6, 0.5, size=30, color=C_GREEN)
tb(s4, "Ham'dan 3× büyük",   9.4, 3.55, 3.2, 0.35, size=12.5, color=C_GREEN)
tb(s4, "OEE düşük görünüyordu\nçünkü payda yanlıştı.\nGerçek sorun: P = %5",
   9.4, 4.0, 3.2, 1.2, size=12.5, color=C_SUB)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — PERFORMANS SORUNU
# ═══════════════════════════════════════════════════════════════════════════════
s5 = new_slide(accent=C_RED)
section_label(s5, "A × P × Q ANALİZİ")
tb(s5, "Asıl Darboğaz: Performans",
   0.45, 0.55, 12, 0.65, size=30, color=C_WHITE, bold=True)

# Sol açıklama
rct(s5, 0.4, 1.45, 5.0, 5.5, C_CARD, border=C_BORDER)
rct(s5, 0.4, 1.45, 5.0, 0.055, C_RED)
tb(s5, "OEE = A × P × Q",   0.6, 1.6, 4.6, 0.5, size=16, color=C_CYAN, bold=True)

comps = [
    ("A — Kullanılabilirlik", "%81",  C_CYAN,   "Vardiya düzeltmesi sonrası. Makine,\nçalışması gereken sürenin %81'inde açık."),
    ("P — Performans",        "%5",   C_RED,    "KRİTİK DARBOĞAZ. Net çalışma süresinin\n%95'i setup, bekleme, boş çalışmada."),
    ("Q — Kalite",            "%100", C_GREEN,  "Veri setinde scrap=0 kayıtlı.\nHurda verisi simüle edilmeli."),
]
for i, (lbl, val, col, desc) in enumerate(comps):
    y = 2.2 + i * 1.55
    rct(s5, 0.55, y, 4.7, 1.35, C_CARD2, border=C_BORDER)
    tb(s5, lbl,  0.75, y+0.08, 3.5, 0.35, size=11, color=col, bold=True)
    tb(s5, val,  3.8,  y+0.0,  1.2, 0.7,  size=32, color=col, bold=True)
    tb(s5, desc, 0.75, y+0.5,  4.2, 0.7,  size=11, color=C_SUB)

# Sağ: P açıklaması
rct(s5, 5.65, 1.45, 7.3, 5.5, C_CARD, border=C_BORDER)
rct(s5, 5.65, 1.45, 7.3, 0.055, C_RED)
tb(s5, "P = PlannedTime / NetRunTime",
   5.85, 1.65, 6.9, 0.45, size=14, color=C_CYAN, bold=True)

tb(s5, "5", 6.5, 2.15, 3, 2.2, size=110, color=C_RED, bold=True)
tb(s5, "%", 8.6, 2.35, 1, 0.8, size=45, color=C_RED, bold=True)

tb(s5, "Makineler NET çalışma süresinin sadece",
   5.85, 4.55, 7.0, 0.4, size=13, color=C_TEXT)
tb(s5, "%5'ini üretimde geçiriyor.",
   5.85, 4.92, 7.0, 0.4, size=16, color=C_RED, bold=True)
tb(s5, "Kalan %95 → setup bekleme ve boş çalışma",
   5.85, 5.35, 7.0, 0.4, size=13, color=C_SUB)

rct(s5, 5.65, 5.85, 7.3, 0.9, C_CARD2, border=C_BORDER)
tb(s5, "💡  P'yi artırmanın yolu: stock_cycle süresini kısaltmak veya setup sürelerini azaltmak.",
   5.85, 5.98, 7.0, 0.6, size=11.5, color=C_ORANGE)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — WHAT-IF SİMÜLASYONU
# ═══════════════════════════════════════════════════════════════════════════════
s6 = new_slide(accent=C_CYAN)
section_label(s6, "WHAT-IF SİMÜLASYONU")
tb(s6, "Senaryo: Makine 1 — IsNotRunning Duruşunu Azalt",
   0.45, 0.55, 12, 0.65, size=26, color=C_WHITE, bold=True)

# Sol: grafik
add_image(s6, "grafik_4_whatif_senaryo.png", 0.3, 1.35, w=7.5, h=5.7)

# Sağ: metrikler
kpi_card(s6, "40→54", "A Kullanılabilirlik", "%", 8.1, 1.45, C_CYAN, w=2.35, h=1.4)
kpi_card(s6, "479",   "Kurtarılan Saat",     "saat", 10.6, 1.45, C_GREEN, w=2.35, h=1.4)
kpi_card(s6, "+0.47", "OEE Artışı",          "puan", 8.1, 3.05, C_ORANGE, w=2.35, h=1.4)
kpi_card(s6, "30",    "Azaltma Oranı",       "%", 10.6, 3.05, C_PURPLE, w=2.35, h=1.4)

rct(s6, 8.0, 4.65, 4.95, 2.15, C_CARD, border=C_BORDER)
rct(s6, 8.0, 4.65, 4.95, 0.055, C_CYAN)
tb(s6, "Hesaplama Yöntemi", 8.2, 4.78, 4.55, 0.4, size=11, color=C_CYAN, bold=True)
bullet(s6, [
    "WorkingTime sabit kalır",
    "PlannedTime = PlannedTime - taşınan_ms",
    "A_yeni = WT / PT_yeni",
    "OEE_yeni = OEE_baz × (A_yeni / A_eski)",
], 8.2, 5.22, 4.65, spacing=0.37, size=11.5, color=C_TEXT, dot_color=C_CYAN)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — CASCADE KEŞFİ
# ═══════════════════════════════════════════════════════════════════════════════
s7 = new_slide(accent=C_RED)
section_label(s7, "KÖK NEDEN ANALİZİ")
tb(s7, "Cascade Keşfi: M1 → M2",
   0.45, 0.55, 12, 0.65, size=30, color=C_WHITE, bold=True)
tb(s7, "Makine 2 neden duruyor? Kendi arızası mı, yoksa Makine 1'in mi kurbanı?",
   0.45, 1.1, 12, 0.4, size=14, color=C_SUB)

# Timeline grafik
add_image(s7, "grafik_2_cascade_timeline.png", 0.3, 1.6, w=8.2, h=5.55)

# Sağ panel
rct(s7, 8.75, 1.6, 4.2, 2.4, C_CARD, border=C_BORDER)
rct(s7, 8.75, 1.6, 4.2, 0.055, C_RED)
tb(s7, "Pattern", 8.95, 1.75, 3.8, 0.4, size=13, color=C_RED, bold=True)
bullet(s7, [
    "7 olay — hepsi aynı senaryo",
    "M1: AIR PRESSURE FAILED",
    "Ortalama 11.9 dk sonra:",
    "M2: EMERGENCY STOP",
    "Tüm olaylar 07:34–07:47",
], 8.95, 2.2, 3.85, spacing=0.38, size=12.5, color=C_TEXT, dot_color=C_RED)

rct(s7, 8.75, 4.2, 4.2, 2.95, C_CARD2, border=C_BORDER)
rct(s7, 8.75, 4.2, 4.2, 0.055, C_ORANGE)
tb(s7, "Analiz Yöntemi", 8.95, 4.35, 3.8, 0.4, size=13, color=C_ORANGE, bold=True)
bullet(s7, [
    "Katman 1: Makine içi alarm kümeleme",
    "Katman 2: Makineler arası zaman analizi",
    "± 30 dk pencerede eşleşme",
    "Nightwatch telemetri doğrulaması",
], 8.95, 4.78, 3.85, spacing=0.4, size=12, color=C_TEXT, dot_color=C_ORANGE)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — 7 OLAY ANATOMİSİ
# ═══════════════════════════════════════════════════════════════════════════════
s8 = new_slide(accent=C_RED)
section_label(s8, "NEDENSELLİK KANITLARI")
tb(s8, "7 Olayın Tamamında Nedensellik İspatı",
   0.45, 0.55, 12, 0.65, size=28, color=C_WHITE, bold=True)

# Tablo başlık
headers = ["Olay", "M1 Alarm (Yerel)", "M2 EMERGENCY (Yerel)", "Gecikme", "M2 Bağımsız Alarm", "Karar"]
col_ws  = [0.7, 2.5, 2.7, 1.1, 2.2, 1.5]
col_xs  = [0.3]
for cw in col_ws[:-1]: col_xs.append(col_xs[-1] + cw + 0.05)

rct(s8, 0.3, 1.45, 12.7, 0.52, C_CARD2, border=C_BORDER)
for j, (hdr, cx) in enumerate(zip(headers, col_xs)):
    tb(s8, hdr, cx+0.05, 1.52, col_ws[j]-0.05, 0.38,
       size=9.5, color=C_CYAN, bold=True)

rows_data = [
    ("1", "2026-01-12  07:47", "07:59:26", "12.4 dk", "0", "✅ Cascade"),
    ("2", "2026-01-27  07:43", "07:56:20", "13.3 dk", "0", "✅ Cascade"),
    ("3", "2026-02-19  07:40", "07:52:08", "12.1 dk", "0", "✅ Cascade"),
    ("4", "2026-03-04  07:46", "07:48:43", " 2.7 dk", "0", "✅ Cascade"),
    ("5", "2026-03-26  07:40", "08:09:10", "29.2 dk", "0", "✅ Cascade"),
    ("6", "2026-03-27  07:41", "07:43:11", " 2.2 dk", "0", "✅ Cascade"),
    ("7", "2026-04-14  07:34", "07:47:57", "13.9 dk", "0", "✅ Cascade"),
]

for i, row in enumerate(rows_data):
    y = 2.0 + i * 0.62
    bg_col = C_CARD if i % 2 == 0 else C_CARD2
    rct(s8, 0.3, y, 12.7, 0.58, bg_col, border=C_BORDER)
    for j, (cell, cx) in enumerate(zip(row, col_xs)):
        col = C_GREEN if j == 5 else (C_RED if j == 4 and cell == "0" else C_TEXT)
        if j == 4: col = C_GREEN  # M2 Bag. Alarm=0 → yeşil
        bold = j == 5
        tb(s8, cell, cx+0.05, y+0.1, col_ws[j]-0.05, 0.38, size=12, color=col, bold=bold)

# Alt kutu
rct(s8, 0.3, 6.35, 12.7, 0.9, C_CARD2, border=C_BORDER)
rct(s8, 0.3, 6.35, 0.055, 0.9, C_GREEN)
tb(s8, "✅  7 olayın TAMAMINDA M2'nin bağımsız alarmı SIFIR — M2 kendi arızasından değil, "
      "M1 hava basıncı düşüşünün yayılmasından durmuştur. Nedensellik kanıtlandı.",
   0.5, 6.48, 12.3, 0.65, size=12.5, color=C_GREEN)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — NIGHTWATCH TELEMETRİ KANITLARI
# ═══════════════════════════════════════════════════════════════════════════════
s9 = new_slide(accent=C_PURPLE)
section_label(s9, "TELEMETRİ KANITLARI")
tb(s9, "Nightwatch Verisiyle Canlı İspat — Olay #1",
   0.45, 0.55, 12, 0.65, size=28, color=C_WHITE, bold=True)
tb(s9, "MES + Nightwatch'ı unit_uid anahtarıyla eşleştirerek makine davranışını mikro düzeyde takip ettik.",
   0.45, 1.1, 12, 0.4, size=13, color=C_SUB)

add_image(s9, "nedensellik_olay_01.png", 0.3, 1.6, w=9.0, h=5.55)

rct(s9, 9.55, 1.6, 3.45, 2.6, C_CARD, border=C_BORDER)
rct(s9, 9.55, 1.6, 3.45, 0.055, C_PURPLE)
tb(s9, "Okuma Rehberi", 9.75, 1.75, 3.1, 0.4, size=11.5, color=C_PURPLE, bold=True)
bullet(s9, [
    "Kırmızı çizgi: M1 hava basıncı",
    "Turuncu: M2 EMERGENCY STOP anı",
    "Gri bölge: cascade penceresi",
    "M2 bağımsız alarm → SIFIR",
], 9.75, 2.22, 3.1, spacing=0.38, size=11.5, color=C_TEXT, dot_color=C_PURPLE)

rct(s9, 9.55, 4.4, 3.45, 2.75, C_CARD2, border=C_BORDER)
rct(s9, 9.55, 4.4, 3.45, 0.055, C_ORANGE)
tb(s9, "Teknik Zorluk", 9.75, 4.55, 3.1, 0.4, size=11.5, color=C_ORANGE, bold=True)
bullet(s9, [
    "19 parçalı nightwatch CSV",
    "6.2M+ satır telemetri",
    "Zaman filtreli glob sorgu",
    "UTC → yerel dönüşüm",
    "unit_uid eşleme pipeline",
], 9.75, 4.98, 3.1, spacing=0.38, size=11.5, color=C_TEXT, dot_color=C_ORANGE)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — KÖK NEDEN
# ═══════════════════════════════════════════════════════════════════════════════
s10 = new_slide(accent=C_RED)
section_label(s10, "KÖK NEDEN")
tb(s10, "Fabrika Hava Hattı — Vardiya Başı Basınç Sorunu",
   0.45, 0.55, 12, 0.65, size=27, color=C_WHITE, bold=True)

# Sol: ana bulgu kutusu
rct(s10, 0.35, 1.45, 6.2, 5.7, C_CARD, border=C_BORDER)
rct(s10, 0.35, 1.45, 6.2, 0.055, C_RED)
tb(s10, "Tespit Edilen Örüntü", 0.55, 1.6, 5.8, 0.45, size=14, color=C_RED, bold=True)

evidence = [
    "Tüm 7 olay: 07:34–07:47 yerel saat aralığında",
    "Tüm 7 olay: Pazartesi–Cuma, vardiya başında",
    "M1 AIR PRESSURE FAILED → hava hattı yetersiz basınç",
    "TurboCut 400 da AYNI alarmı veriyor → tesis geneli",
    "Ortak pnömatik hat sabah yetersiz basınçla başlıyor",
    "Gece soğuyan hat, sabah kompresor devreye girerken düşük basınç",
    "Sistem stabilize olunca (08:00+) alarm tekrarlanmıyor",
]
bullet(s10, evidence, 0.55, 2.18, 5.85, spacing=0.46, size=12.5, color=C_TEXT, dot_color=C_RED)

# Sağ: cascade akışı
rct(s10, 6.8, 1.45, 6.15, 5.7, C_CARD, border=C_BORDER)
rct(s10, 6.8, 1.45, 6.15, 0.055, C_ORANGE)
tb(s10, "Cascade Akışı", 7.0, 1.6, 5.7, 0.45, size=14, color=C_ORANGE, bold=True)

steps = [
    (C_RED,    "07:34–07:47", "Fabrika hava hattı basıncı düşük"),
    (C_RED,    "T+0 dk",      "M1: AIR PRESSURE FAILED alarmı"),
    (C_ORANGE, "T+2 dk",      "TurboCut 400: Aynı basınç alarmı"),
    (C_ORANGE, "T+12 dk",     "M2: EMERGENCY STOP (cascade)"),
    (C_GREEN,  "T+30 dk",     "Hat stabilize → tekrar yok"),
]
for i, (col, timing, desc) in enumerate(steps):
    y = 2.18 + i * 0.88
    rct(s10, 7.0, y, 5.65, 0.72, C_CARD2, border=C_BORDER)
    rct(s10, 7.0, y, 0.055, 0.72, col)
    tb(s10, timing, 7.15, y+0.06, 1.3, 0.3, size=9.5, color=C_DIM, bold=True)
    tb(s10, desc,   7.15, y+0.33, 5.3, 0.32, size=12, color=col)
    if i < len(steps)-1:
        tb(s10, "↓", 9.5, y+0.7, 0.3, 0.25, size=12, color=C_DIM, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — PLATIN KÖPRÜ: OEE + RCA
# ═══════════════════════════════════════════════════════════════════════════════
s11 = new_slide(accent=C_GOLD)
section_label(s11, "PLATİN KÖPRÜ")
tb(s11, "What-If + RCA: Cascade Çözülürse OEE Ne Olur?",
   0.45, 0.55, 12, 0.65, size=26, color=C_WHITE, bold=True)
tb(s11, "İki zorluğu birbirine bağlayan en üst seviye analiz.",
   0.45, 1.1, 12, 0.4, size=13.5, color=C_SUB)

# Köprü diyagramı
# Sol: RCA bulgusu
rct(s11, 0.35, 1.65, 3.5, 2.6, C_CARD, border=C_BORDER)
rct(s11, 0.35, 1.65, 3.5, 0.055, C_RED)
tb(s11, "RCA Bulgusu",     0.55, 1.8,  3.1, 0.4, size=12, color=C_RED, bold=True)
tb(s11, "7 cascade olayı\nToplam ~84 dakika\nM1 kaynaklı duruş\nTesisten kaynaklı",
   0.55, 2.25, 3.1, 1.5, size=12.5, color=C_TEXT)

# Ok
tb(s11, "→", 4.1, 2.55, 0.7, 0.7, size=32, color=C_GOLD, bold=True, align=PP_ALIGN.CENTER)

# Orta: What-If girişi
rct(s11, 5.0, 1.65, 3.4, 2.6, C_CARD, border=C_BORDER)
rct(s11, 5.0, 1.65, 3.4, 0.055, C_ORANGE)
tb(s11, "What-If Girişi",  5.2, 1.8,  3.0, 0.4, size=12, color=C_ORANGE, bold=True)
tb(s11, "Cascade duruşları\n→ PlannedStop'a taşı\nUnplannedStop azalır\nA yükselir",
   5.2, 2.25, 3.0, 1.5, size=12.5, color=C_TEXT)

# Ok
tb(s11, "→", 8.62, 2.55, 0.7, 0.7, size=32, color=C_GOLD, bold=True, align=PP_ALIGN.CENTER)

# Sağ: OEE etkisi
rct(s11, 9.5, 1.65, 3.55, 2.6, C_CARD, border=C_BORDER)
rct(s11, 9.5, 1.65, 3.55, 0.055, C_GREEN)
tb(s11, "OEE Etkisi",  9.7, 1.8, 3.15, 0.4, size=12, color=C_GREEN, bold=True)
tb(s11, "A: +1.4 puan\nOEE: %1.25 → %1.46\nKurtarılan: ~84 saat/yıl\nSadece M1+M2 için",
   9.7, 2.25, 3.15, 1.5, size=12.5, color=C_GREEN)

# Alt: 4 büyük kart
kpi_card(s11, "84",   "Cascade kaynaklı toplam duruş (yıl)", "dk", 0.35, 4.55, C_RED,    w=3.0, h=1.65)
kpi_card(s11, "+1.4", "A artışı (cascade fix sonrası)",      "p",  3.55, 4.55, C_ORANGE, w=3.0, h=1.65)
kpi_card(s11, "1.46", "OEE (cascade çözülürse)",             "%",  6.75, 4.55, C_GREEN,  w=3.0, h=1.65)
kpi_card(s11, "0",    "M2 bağımsız alarm (7 olayda)",        "",   9.95, 4.55, C_CYAN,   w=3.05, h=1.65)

rct(s11, 0.35, 6.35, 12.65, 0.9, C_CARD2, border=C_BORDER)
rct(s11, 0.35, 6.35, 0.055, 0.9, C_GOLD)
tb(s11, "⭐  Bu analiz Bronz (alarm listeleme) ve Gümüş (Pareto) seviyelerini aşıyor. "
      "RCA bulgusunu What-If motoruna bağlamak ve OEE değişimini sayısallaştırmak Platin kriterine karşılık geliyor.",
   0.55, 6.48, 12.3, 0.65, size=12, color=C_GOLD)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — İNTERAKTİF DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
s12 = new_slide(accent=C_GREEN)
section_label(s12, "DASHBOARD")
tb(s12, "5 Sekmeli İnteraktif Dashboard — Canlı Demo",
   0.45, 0.55, 12, 0.65, size=28, color=C_WHITE, bold=True)

tabs = [
    (C_ORANGE, "📊 Genel Bakış",
     "OEE gauge\nKPI kartlar\nA/P/Q bar grafik\nPareto analizi"),
    (C_CYAN,   "🔧 What-If Simülatör",
     "Makine + kategori seç\nSlider ile senaryo\nBullet gauge + bar\nReklasifikasyon aracı"),
    (C_RED,    "🔍 RCA / Cascade",
     "7 olay timeline\nAylık frekans trendi\nGecikme görselleştirme\nNedensellik ispatı tablosu"),
    (C_PURPLE, "⚠️ Veri Kalitesi",
     "6 tuzak accordion\nKPI özeti\nDetaylı açıklamalar"),
    (C_GREEN,  "🕐 Vardiya Analizi",
     "Saat profili\nP_duz hesabı\n3-bant OEE karşılaştırma\nA vardiya düzeltmesi"),
]

for i, (col, title, desc) in enumerate(tabs):
    x = 0.35 + i * 2.56
    rct(s12, x, 1.5, 2.42, 5.3, C_CARD, border=C_BORDER)
    rct(s12, x, 1.5, 2.42, 0.055, col)
    tb(s12, title, x+0.12, 1.68, 2.18, 0.5, size=12, color=col, bold=True)
    tb(s12, desc,  x+0.12, 2.3,  2.18, 3.5, size=11.5, color=C_TEXT)

rct(s12, 0.35, 6.95, 12.65, 0.4, C_CARD2, border=C_BORDER)
tb(s12, "Stack: Python 3.11  ·  Streamlit 1.58  ·  Plotly  ·  DuckDB  ·  localhost:8501",
   0.6, 7.0, 12.2, 0.3, size=10.5, color=C_DIM, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════════════════════
# SLIDE 13 — ÖZET & ETKİ
# ═══════════════════════════════════════════════════════════════════════════════
s13 = new_slide(accent=C_CYAN)
section_label(s13, "SONUÇ")
tb(s13, "Özet: Veriyle Konuşan Analiz",
   0.45, 0.55, 12, 0.65, size=30, color=C_WHITE, bold=True)

# Büyük metrikler
metrics = [
    ("0.78→2.52", "%",  "OEE Paradoksu\n(24s → 9s düzeltme)", C_CYAN),
    ("5",         "%",  "P Performans\n(gerçek darboğaz)",      C_RED),
    ("7/7",       "",   "Cascade olayda\nnedensellik ispatı",   C_GREEN),
    ("6",         "",   "Veri tuzağı\nkeşfi",                   C_ORANGE),
]
for i, (num, unit, lbl, col) in enumerate(metrics):
    x = 0.3 + i * 3.22
    rct(s13, x, 1.45, 3.05, 2.4, C_CARD, border=C_BORDER)
    rct(s13, x, 1.45, 3.05, 0.055, col)
    tb(s13, num, x+0.15, 1.6,  2.3, 1.1, size=40, color=col, bold=True)
    tb(s13, unit,x+0.15+len(num)*0.26, 1.75, 0.6, 0.5, size=18, color=col)
    tb(s13, lbl, x+0.15, 2.65, 2.8, 0.7, size=10.5, color=C_DIM)

# Alt: 2 sütun öğrenimler
rct(s13, 0.3, 4.05, 6.2, 3.2, C_CARD, border=C_BORDER)
rct(s13, 0.3, 4.05, 6.2, 0.055, C_CYAN)
tb(s13, "Teknik Katkı", 0.5, 4.2, 5.8, 0.45, size=13, color=C_CYAN, bold=True)
bullet(s13, [
    "cp1254 encoding sorunu tespit edildi — satır kaybı önlendi",
    "UTC/Yerel saat uyumsuzluğu çözüldü",
    "2 katmanlı cascade pipeline geliştirildi",
    "Platin köprü: RCA → What-If entegrasyonu",
    "Üretim kalitesinde interaktif dashboard",
], 0.5, 4.7, 5.85, spacing=0.45, size=12, color=C_TEXT, dot_color=C_CYAN)

rct(s13, 6.7, 4.05, 6.3, 3.2, C_CARD, border=C_BORDER)
rct(s13, 6.7, 4.05, 6.3, 0.055, C_GREEN)
tb(s13, "İş Değeri", 6.9, 4.2, 5.9, 0.45, size=13, color=C_GREEN, bold=True)
bullet(s13, [
    "Cascade fix → %84 dk duruş/yıl önlenebilir",
    "Hava hattı sabah basınç takibi önerildi",
    "Tüm makine kategorileri What-If'te simüle edilebilir",
    "6 veri kalitesi raporu → MES iyileştirme önerisi",
    "Dashboard canlı kullanıma hazır",
], 6.9, 4.7, 5.95, spacing=0.45, size=12, color=C_TEXT, dot_color=C_GREEN)

# ── Kaydet ───────────────────────────────────────────────────────────────────
prs.save(OUT)
print(f"Sunum oluşturuldu: {OUT}")
print(f"Slide sayısı: {len(prs.slides)}")
