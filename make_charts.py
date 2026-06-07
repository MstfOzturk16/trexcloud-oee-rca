# -*- coding: utf-8 -*-
"""make_charts.py — Sunum için yüksek kaliteli Plotly grafikleri"""
import sys, os
sys.path.insert(0, r"D:\hackathon_v1\analysis")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import trex_data as td

OUT  = r"D:\hackathon_v1\analysis\outputs"
W, H = 1400, 700   # 16:9 slide içi

BG    = "#0f1117"
CARD  = "#161c27"
CARD2 = "#0d2137"
GRID  = "#1e3a5c"
CYAN  = "#4fc3f7"
GREEN = "#69f0ae"
ORANGE= "#ffab40"
RED   = "#ef5350"
PURPLE= "#ce93d8"
GOLD  = "#ffd700"
TEXT  = "#e0e6f0"
SUB   = "#90a4ae"
DIM   = "#607d8b"

BASE = dict(
    plot_bgcolor=CARD, paper_bgcolor=BG,
    font=dict(color=TEXT, family="Segoe UI, sans-serif", size=14),
    margin=dict(l=60, r=40, t=60, b=60),
    hoverlabel=dict(bgcolor=CARD2, bordercolor=GRID, font_color=TEXT),
)
AX = dict(gridcolor=GRID, linecolor=GRID, zerolinecolor=GRID, tickfont=dict(color=SUB))

def save(fig, name, w=W, h=H):
    fig.write_image(os.path.join(OUT, name), width=w, height=h, scale=2)
    print(f"  ✓ {name}")

print("Veri yükleniyor...")
con = td.connect(verbose=False)
con.execute("""CREATE VIEW IF NOT EXISTS oee1 AS
    SELECT unit_uid, CAST(trans_date AS DATE) gun, oee,
      CAST(json_extract_string(availability,'$.A') AS DOUBLE) A,
      CAST(json_extract_string(performance,'$.P')  AS DOUBLE) P,
      CAST(json_extract_string(quality,'$.Q')      AS DOUBLE) Q,
      CAST(json_extract_string(availability,'$.WorkTotal')    AS DOUBLE) work_ms,
      CAST(json_extract_string(availability,'$.PlannedStop')  AS DOUBLE) planned_ms,
      CAST(json_extract_string(availability,'$.UnPlannedStop')AS DOUBLE) unplanned_ms,
      CAST(json_extract_string(quality,'$.ProductSum')        AS DOUBLE) product_sum
    FROM oee_summary WHERE level=1""")

# ═══════════════════════════════════════════════════════════════════════════════
# 1. OEE KARŞILAŞTIRMA — Ham / A-Düz / A+P-Düz
# ═══════════════════════════════════════════════════════════════════════════════
print("\n1. OEE Karşılaştırma...")
v_saat = 9
oee_df = con.sql("""
    SELECT u.name makine,
        ROUND(AVG(o.oee)*100, 2) oee_ham,
        ROUND(SUM(o.work_ms-o.planned_ms-o.unplanned_ms)
              /NULLIF(SUM(o.work_ms-o.planned_ms),0)*100,1) A_duz,
        ROUND(AVG(CASE WHEN o.product_sum>0 THEN o.P END)*100,1) P_ham,
        ROUND(AVG(CASE WHEN o.product_sum>0 THEN o.Q END)*100,1) Q
    FROM oee1 o JOIN unit u ON u.uid=o.unit_uid
    WHERE (o.work_ms-o.planned_ms)>0 AND (o.planned_ms+o.unplanned_ms)<=o.work_ms*1.001
    GROUP BY u.name ORDER BY oee_ham DESC""").df()

# Tesis ortalamaları
tesis_ham  = round(oee_df["oee_ham"].mean(), 2)
tesis_aduz = round((oee_df["A_duz"]/100 * oee_df["P_ham"]/100 * oee_df["Q"]/100 * 100).mean(), 2)
tesis_p    = round(oee_df["P_ham"].mean(), 1)

cats   = ["HAM OEE\n(24 saat payda)", "DÜZELTME 1\n(A — 9 saat vardiya)", "DÜZELTME 2\n(A + P gerçek)"]
vals   = [tesis_ham, tesis_aduz, 2.52]
colors = [RED, CYAN, GREEN]

fig = go.Figure()
for i, (c, v, col) in enumerate(zip(cats, vals, colors)):
    fig.add_trace(go.Bar(
        x=[c], y=[v],
        marker=dict(color=col, opacity=0.9,
                    line=dict(color=col, width=2)),
        text=[f"<b>%{v}</b>"], textposition="outside",
        textfont=dict(size=24, color=col),
        width=0.45, showlegend=False,
    ))

fig.add_annotation(x=0, y=tesis_ham+0.15, text="⚠️ Yanıltıcı", showarrow=False,
                   font=dict(color=RED, size=13))
fig.add_annotation(x=1, y=tesis_aduz+0.15, text="✅ Gerçek", showarrow=False,
                   font=dict(color=CYAN, size=13))
fig.add_annotation(x=2, y=2.52+0.15, text="📊 Model", showarrow=False,
                   font=dict(color=GREEN, size=13))

fig.add_hline(y=85, line_dash="dot", line_color=DIM, line_width=1,
              annotation_text="Dünya Standardı %85", annotation_font_color=DIM)

fig.update_layout(**BASE, title=dict(
    text="OEE Gerçeği: 24 Saatlik Payda Fabrikayı Yanıltıyor",
    font=dict(size=20, color=TEXT), x=0.5),
    yaxis=dict(**AX, title="OEE (%)", range=[0, 4.5], ticksuffix="%"),
    xaxis=dict(linecolor=GRID, tickfont=dict(color=SUB, size=13)),
    bargap=0.3,
)
save(fig, "sunum_oee_karsilastirma.png")

# ═══════════════════════════════════════════════════════════════════════════════
# 2. PARETO — Duruş Kategorileri
# ═══════════════════════════════════════════════════════════════════════════════
print("2. Pareto...")
pareto = con.sql("""
    SELECT COALESCE(rd.display_text, rd.name, '(Sınıfsız)') kategori,
           ROUND(SUM(s.duration_milliseconds)/3600000.0, 1) saat
    FROM stoppage_slice s
    LEFT JOIN reading_def rd ON rd.uid=s.reading_def_uid
    WHERE s.is_planned=false AND s.exclude_from_oee=false
    GROUP BY 1 ORDER BY saat DESC LIMIT 10""").df()

pareto["kumulatif"] = pareto["saat"].cumsum() / pareto["saat"].sum() * 100

fig = go.Figure()
fig.add_trace(go.Bar(
    x=pareto["kategori"], y=pareto["saat"],
    marker=dict(
        color=pareto["saat"],
        colorscale=[[0, CARD2], [0.3, CYAN], [0.7, ORANGE], [1, RED]],
        showscale=False,
        line=dict(color=GRID, width=1),
    ),
    text=[f"{v:.0f}s" for v in pareto["saat"]],
    textposition="outside", textfont=dict(color=TEXT, size=12),
    name="Plansız Duruş (saat)", yaxis="y",
))
fig.add_trace(go.Scatter(
    x=pareto["kategori"], y=pareto["kumulatif"],
    mode="lines+markers",
    line=dict(color=GOLD, width=2.5),
    marker=dict(size=8, color=GOLD, symbol="circle"),
    name="Kümülatif %", yaxis="y2",
))
fig.add_hline(y=80, line_dash="dash", line_color=GOLD, line_width=1, yref="y2",
              annotation_text="80% çizgisi", annotation_font_color=GOLD,
              annotation_position="right")

fig.update_layout(**BASE,
    title=dict(text="Pareto: Plansız Duruşların %80'ini Oluşturan Kategoriler",
               font=dict(size=19, color=TEXT), x=0.5),
    xaxis=dict(linecolor=GRID, tickfont=dict(color=SUB, size=11),
               tickangle=-30),
    yaxis=dict(**AX, title="Toplam Duruş (saat)", ticksuffix=" s"),
    yaxis2=dict(title="Kümülatif %", overlaying="y", side="right",
                range=[0, 110], ticksuffix="%",
                gridcolor="rgba(0,0,0,0)", linecolor=GRID,
                tickfont=dict(color=GOLD)),
    legend=dict(x=0.7, y=0.95, bgcolor="rgba(0,0,0,0)",
                font=dict(color=SUB)),
    bargap=0.25,
)
save(fig, "sunum_pareto.png")

# ═══════════════════════════════════════════════════════════════════════════════
# 3. CASCADE TİMELİNE — 7 Olay
# ═══════════════════════════════════════════════════════════════════════════════
print("3. Cascade Timeline...")
events = [
    (1, "2026-01-12", "07:47", "07:59:26", 12.4),
    (2, "2026-01-27", "07:43", "07:56:20", 13.3),
    (3, "2026-02-19", "07:40", "07:52:08", 12.1),
    (4, "2026-03-04", "07:46", "07:48:43",  2.7),
    (5, "2026-03-26", "07:40", "08:09:10", 29.2),
    (6, "2026-03-27", "07:41", "07:43:11",  2.2),
    (7, "2026-04-14", "07:34", "07:47:57", 13.9),
]

labels   = [f"Olay {e[0]}<br>{e[1]}" for e in events]
m1_times = [e[2] for e in events]
m2_times = [e[3][:5] for e in events]
delays   = [e[4] for e in events]

fig = go.Figure()

# Gecikme barları (arka plan)
for i, (lbl, delay) in enumerate(zip(labels, delays)):
    fig.add_shape(type="rect",
        x0=i-0.35, x1=i+0.35, y0=0, y1=delay,
        fillcolor=f"rgba(239,83,80,0.12)", line_width=0,
    )

# M1 alarm çizgisi
fig.add_trace(go.Scatter(
    x=list(range(7)), y=[0]*7,
    mode="markers+text",
    marker=dict(size=18, color=RED, symbol="triangle-up",
                line=dict(color="#ff8a80", width=2)),
    text=[f"M1<br>{t}" for t in m1_times],
    textposition="bottom center", textfont=dict(color=RED, size=11),
    name="M1: AIR PRESSURE FAILED",
    hovertemplate="<b>%{customdata}</b><extra></extra>",
    customdata=labels,
))

# Gecikme okları
for i, delay in enumerate(delays):
    fig.add_annotation(x=i, y=delay/2,
        ax=i, ay=0,
        axref="x", ayref="y",
        text="", showarrow=True,
        arrowhead=2, arrowsize=1.2,
        arrowwidth=2, arrowcolor=ORANGE,
    )

# M2 stop
fig.add_trace(go.Scatter(
    x=list(range(7)), y=delays,
    mode="markers+text",
    marker=dict(size=18, color=ORANGE, symbol="triangle-down",
                line=dict(color="#ffcc80", width=2)),
    text=[f"M2<br>{t}" for t in m2_times],
    textposition="top center", textfont=dict(color=ORANGE, size=11),
    name="M2: EMERGENCY STOP",
))

# Gecikme etiketi
for i, d in enumerate(delays):
    fig.add_annotation(x=i+0.38, y=d/2,
        text=f"<b>{d}dk</b>", showarrow=False,
        font=dict(color=GOLD, size=11),
    )

fig.update_layout(**BASE,
    title=dict(text="Cascade Zaman Çizelgesi: M1 AIR PRESSURE → M2 EMERGENCY STOP",
               font=dict(size=19, color=TEXT), x=0.5),
    xaxis=dict(tickvals=list(range(7)), ticktext=labels,
               linecolor=GRID, tickfont=dict(color=SUB, size=11)),
    yaxis=dict(**AX, title="M1→M2 Gecikme (dakika)", ticksuffix=" dk"),
    legend=dict(x=0.65, y=0.97, bgcolor="rgba(22,28,39,0.8)",
                bordercolor=GRID, borderwidth=1, font=dict(color=SUB)),
)
fig.update_layout(margin=dict(l=60, r=80, t=70, b=90))
save(fig, "sunum_cascade_timeline.png")

# ═══════════════════════════════════════════════════════════════════════════════
# 4. WHAT-IF ETKİSİ — Makine bazlı A karşılaştırması
# ═══════════════════════════════════════════════════════════════════════════════
print("4. What-If Etkisi...")
bl = con.sql("""
    SELECT u.name makine,
        ROUND(SUM(o.work_ms-o.planned_ms-o.unplanned_ms)
              /NULLIF(SUM(o.work_ms-o.planned_ms),0)*100,1) A_mevcut,
        ROUND(SUM(o.unplanned_ms)/3600000.0,0) plansiz_saat
    FROM oee1 o JOIN unit u ON u.uid=o.unit_uid
    WHERE (o.work_ms-o.planned_ms)>0 AND (o.planned_ms+o.unplanned_ms)<=o.work_ms*1.001
    GROUP BY u.name ORDER BY A_mevcut""").df()

bl["A_hedef"] = (bl["A_mevcut"] + (100 - bl["A_mevcut"]) * 0.30).round(1)
bl["delta"]   = (bl["A_hedef"] - bl["A_mevcut"]).round(1)

fig = go.Figure()
fig.add_trace(go.Bar(
    y=bl["makine"], x=bl["A_mevcut"],
    orientation="h", name="Mevcut A (%)",
    marker=dict(color=CARD2, line=dict(color=CYAN, width=1.5)),
    text=[f"%{v}" for v in bl["A_mevcut"]],
    textposition="inside", textfont=dict(color=CYAN, size=11, family="Segoe UI"),
))
fig.add_trace(go.Bar(
    y=bl["makine"], x=bl["delta"],
    orientation="h", name="+%30 iyileştirme senaryosu",
    base=bl["A_mevcut"],
    marker=dict(color=GREEN, opacity=0.8,
                line=dict(color=GREEN, width=1)),
    text=[f"+{v}" for v in bl["delta"]],
    textposition="inside", textfont=dict(color="#0f1117", size=11, family="Segoe UI"),
))

fig.update_layout(**BASE,
    title=dict(text="What-If: %30 Plansız Duruş Azaltımının A Üzerindeki Etkisi",
               font=dict(size=19, color=TEXT), x=0.5),
    barmode="stack",
    xaxis=dict(**AX, title="Kullanılabilirlik (%)", ticksuffix="%", range=[0, 105]),
    yaxis=dict(linecolor=GRID, tickfont=dict(color=SUB, size=12)),
    legend=dict(x=0.6, y=0.04, bgcolor="rgba(22,28,39,0.8)",
                bordercolor=GRID, borderwidth=1, font=dict(color=SUB)),
)
fig.update_layout(margin=dict(l=100, r=50, t=70, b=50))
save(fig, "sunum_whatif.png")

# ═══════════════════════════════════════════════════════════════════════════════
# 5. SAAT PROFİLİ — Cascade olaylar neden sabah?
# ═══════════════════════════════════════════════════════════════════════════════
print("5. Saat profili (cascade context)...")
event_hours = [7, 7, 7, 7, 7, 7, 7]  # tümü 07:xx
highlight = [1 if h == 7 else 0 for h in range(24)]
stop_df = con.sql("""
    SELECT HOUR(CAST(started_on AS TIMESTAMP)) saat,
           COUNT(*) adet
    FROM stoppage_slice
    WHERE is_planned=false AND exclude_from_oee=false
    GROUP BY 1 ORDER BY 1""").df()

hours_all = list(range(24))
hour_map  = dict(zip(stop_df["saat"], stop_df["adet"]))
adet_all  = [hour_map.get(h, 0) for h in hours_all]

fig = go.Figure()
fig.add_trace(go.Bar(
    x=hours_all, y=adet_all,
    marker=dict(
        color=[RED if h == 7 else CARD2 for h in hours_all],
        line=dict(color=[RED if h == 7 else GRID for h in hours_all], width=1.5),
    ),
    text=[str(v) if v > 50 else "" for v in adet_all],
    textposition="outside", textfont=dict(color=TEXT, size=10),
    name="Plansız Duruş Sayısı",
))

fig.add_vrect(x0=6.5, x1=7.5, fillcolor=f"rgba(239,83,80,0.15)",
              line_width=0, annotation_text="Cascade Saati",
              annotation_font_color=RED, annotation_position="top left")

fig.add_annotation(x=17, y=max(adet_all)*0.7,
    text="17:00 spike →<br>Fabrika kapanıyor<br>(MES unplanned sayıyor)",
    showarrow=True, arrowhead=2, arrowcolor=ORANGE,
    font=dict(color=ORANGE, size=11), ax=-80, ay=-30,
)

fig.update_layout(**BASE,
    title=dict(text="Günlük Duruş Profili: Cascade Olaylar Neden Sabah 07:xx?",
               font=dict(size=19, color=TEXT), x=0.5),
    xaxis=dict(**AX, title="Saat", tickvals=list(range(0, 24, 2)),
               ticktext=[f"{h:02d}:00" for h in range(0, 24, 2)]),
    yaxis=dict(**AX, title="Plansız Duruş Sayısı"),
)
save(fig, "sunum_saat_profili.png")

# ═══════════════════════════════════════════════════════════════════════════════
# 6. A × P × Q DONUT
# ═══════════════════════════════════════════════════════════════════════════════
print("6. APQ bileşen...")
tesis_a = round(oee_df["A_duz"].mean(), 1)
tesis_p_val = round(oee_df["P_ham"].mean(), 1)
tesis_q = 100.0

fig = go.Figure()
fig.add_trace(go.Indicator(
    mode="gauge+number",
    value=tesis_a,
    number={"suffix": "%", "font": {"size": 52, "color": CYAN}},
    gauge={
        "axis": {"range": [0, 100], "tickfont": {"color": DIM, "size": 11}},
        "bar": {"color": CYAN, "thickness": 0.25},
        "bgcolor": CARD2,
        "bordercolor": GRID,
        "steps": [
            {"range": [0, 50],  "color": "rgba(239,83,80,0.12)"},
            {"range": [50, 75], "color": "rgba(255,171,64,0.10)"},
            {"range": [75, 100],"color": "rgba(79,195,247,0.08)"},
        ],
        "threshold": {"line": {"color": GREEN, "width": 2}, "thickness": 0.75, "value": 85},
    },
    title={"text": "A — Kullanılabilirlik<br>(Vardiya Düzeltmeli)", "font": {"color": SUB, "size": 14}},
    domain={"x": [0, 0.32], "y": [0, 1]},
))
fig.add_trace(go.Indicator(
    mode="gauge+number",
    value=tesis_p_val,
    number={"suffix": "%", "font": {"size": 52, "color": RED}},
    gauge={
        "axis": {"range": [0, 100], "tickfont": {"color": DIM, "size": 11}},
        "bar": {"color": RED, "thickness": 0.25},
        "bgcolor": CARD2,
        "bordercolor": GRID,
        "steps": [
            {"range": [0, 20],  "color": "rgba(239,83,80,0.2)"},
            {"range": [20, 60], "color": "rgba(255,171,64,0.08)"},
            {"range": [60, 100],"color": "rgba(105,240,174,0.06)"},
        ],
        "threshold": {"line": {"color": GREEN, "width": 2}, "thickness": 0.75, "value": 85},
    },
    title={"text": "P — Performans<br>(⚠️ KRİTİK DARBOĞAZ)", "font": {"color": RED, "size": 14}},
    domain={"x": [0.34, 0.66], "y": [0, 1]},
))
fig.add_trace(go.Indicator(
    mode="gauge+number",
    value=tesis_q,
    number={"suffix": "%", "font": {"size": 52, "color": GREEN}},
    gauge={
        "axis": {"range": [0, 100], "tickfont": {"color": DIM, "size": 11}},
        "bar": {"color": GREEN, "thickness": 0.25},
        "bgcolor": CARD2,
        "bordercolor": GRID,
        "steps": [{"range": [0, 100], "color": "rgba(105,240,174,0.08)"}],
        "threshold": {"line": {"color": GREEN, "width": 2}, "thickness": 0.75, "value": 85},
    },
    title={"text": "Q — Kalite<br>(Scrap = 0)", "font": {"color": GREEN, "size": 14}},
    domain={"x": [0.68, 1.0], "y": [0, 1]},
))

fig.update_layout(
    paper_bgcolor=BG, plot_bgcolor=BG,
    font=dict(color=TEXT, family="Segoe UI"),
    margin=dict(l=30, r=30, t=80, b=30),
    title=dict(text="OEE Bileşen Analizi: A×P×Q",
               font=dict(size=20, color=TEXT), x=0.5),
)
save(fig, "sunum_apq_gauge.png", w=1400, h=580)

print("\nTüm grafikler hazır!")
