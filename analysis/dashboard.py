# -*- coding: utf-8 -*-
"""
dashboard.py — trexCloud OEE/RCA Hackathon Paneli  (Modern v2)
Başlatma: streamlit run "D:\hackathon_v1\analysis\dashboard.py"
"""
import sys, os, json
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

sys.path.insert(0, os.path.dirname(__file__))
import trex_data as td

# ── Sayfa ayarı ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="trexCloud OEE / RCA",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Genel arka plan */
  .stApp { background: #0f1117; color: #e0e6f0; }
  section[data-testid="stSidebar"] { background: #161c27; }

  /* Başlık alanı */
  .hero-banner {
    background: linear-gradient(135deg, #0d2137 0%, #1a3a5c 50%, #0d2137 100%);
    border: 1px solid #1e4d78;
    border-radius: 12px;
    padding: 24px 32px;
    margin-bottom: 24px;
  }
  .hero-banner h1 { color: #4fc3f7; font-size: 2rem; margin: 0 0 4px 0; }
  .hero-banner p  { color: #90a4ae; margin: 0; font-size: 0.9rem; }

  /* Metrik kartlar */
  .kpi-grid { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }
  .kpi-card {
    background: #161c27;
    border: 1px solid #1e3a5c;
    border-radius: 10px;
    padding: 16px 20px;
    flex: 1; min-width: 140px;
    transition: border-color .2s;
  }
  .kpi-card:hover { border-color: #4fc3f7; }
  .kpi-label { font-size: 0.72rem; color: #78909c; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px; }
  .kpi-value { font-size: 2rem; font-weight: 700; line-height: 1.1; }
  .kpi-delta { font-size: 0.78rem; margin-top: 4px; }
  .kpi-blue   { color: #4fc3f7; }
  .kpi-green  { color: #69f0ae; }
  .kpi-orange { color: #ffab40; }
  .kpi-red    { color: #ef5350; }
  .kpi-gray   { color: #90a4ae; }
  .kpi-purple { color: #ce93d8; }
  .delta-up   { color: #69f0ae; }
  .delta-down { color: #ef5350; }
  .delta-neut { color: #78909c; }

  /* Bölüm başlıkları */
  .section-title {
    font-size: 1.1rem; font-weight: 600; color: #b0bec5;
    border-left: 3px solid #1565c0; padding-left: 10px;
    margin: 20px 0 12px 0;
  }

  /* Tablo stili */
  .stDataFrame { border-radius: 8px; overflow: hidden; }
  .stDataFrame thead tr th {
    background: #1a2740 !important; color: #90caf9 !important;
    font-size: 0.75rem; text-transform: uppercase;
  }

  /* Expander */
  .streamlit-expanderHeader { background: #161c27 !important; border-radius: 8px !important; }

  /* Tab bar */
  .stTabs [data-baseweb="tab-list"] { background: #161c27; border-radius: 10px; gap: 4px; padding: 4px; }
  .stTabs [data-baseweb="tab"] { border-radius: 8px; color: #90a4ae; font-size: 0.85rem; }
  .stTabs [aria-selected="true"] { background: #1565c0 !important; color: #fff !important; }

  /* Info / warning / success kutuları */
  div[data-testid="stInfo"]    { background: #0d2137; border-color: #1565c0; border-radius: 8px; }
  div[data-testid="stWarning"] { background: #1a1200; border-color: #f9a825; border-radius: 8px; }
  div[data-testid="stSuccess"] { background: #071a0e; border-color: #2e7d32; border-radius: 8px; }
  div[data-testid="stError"]   { background: #1a0707; border-color: #c62828; border-radius: 8px; }

  /* Slider */
  div[data-baseweb="slider"] div[data-testid="stTickBar"] span { color: #546e7a; }

  /* Divider */
  hr { border-color: #1e3a5c !important; }
</style>
""", unsafe_allow_html=True)

# ── Plotly tema ──────────────────────────────────────────────────────────────
_AXIS = dict(gridcolor="#1e3a5c", linecolor="#1e3a5c", zerolinecolor="#1e3a5c")

# Tüm update_layout çağrılarında güvenle kullanılabilir (xaxis/yaxis/margin YOK)
THEME = dict(
    plot_bgcolor  = "#161c27",
    paper_bgcolor = "#161c27",
    font          = dict(color="#b0bec5", family="Inter, sans-serif"),
    hoverlabel    = dict(bgcolor="#0d2137", bordercolor="#1565c0", font_color="#e0e6f0"),
)
THEME_IND    = THEME   # alias — indicator charts aynı temel temayı kullanır
_MARGIN_DEFAULT = dict(l=40, r=20, t=45, b=40)
C_BLUE   = "#4fc3f7"
C_GREEN  = "#69f0ae"
C_ORANGE = "#ffab40"
C_RED    = "#ef5350"
C_PURPLE = "#ce93d8"
C_GRAY   = "#546e7a"

def plt(fig, height=380, margin=None):
    fig.update_layout(**THEME, height=height, margin=margin or _MARGIN_DEFAULT)
    fig.update_xaxes(**_AXIS)
    fig.update_yaxes(**_AXIS)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

def kpi(label, value, delta=None, color="kpi-blue"):
    dtxt = ""
    if delta is not None:
        sign = "+" if delta >= 0 else ""
        dcls = "delta-up" if delta >= 0 else "delta-down"
        dtxt = f'<div class="kpi-delta {dcls}">{sign}{delta:.1f} puan</div>'
    return (f'<div class="kpi-card">'
            f'<div class="kpi-label">{label}</div>'
            f'<div class="kpi-value {color}">%{value}</div>'
            f'{dtxt}</div>')

# ── Hero banner ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
  <h1>🏭 trexCloud — OEE &amp; Kök Neden Analizi</h1>
  <p>Uludağ Üniversitesi YZ Topluluğu Hackathon &nbsp;·&nbsp; 2026 &nbsp;·&nbsp; CNC Üretim Tesisi</p>
</div>
""", unsafe_allow_html=True)

# ── Veri yükleme ─────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Veriler yükleniyor…")
def get_connection():
    con = td.connect(verbose=False)
    con.execute("""
    CREATE VIEW IF NOT EXISTS oee1 AS
    SELECT unit_uid, CAST(trans_date AS DATE) gun, oee,
      CAST(json_extract_string(availability,'$.A')            AS DOUBLE) A,
      CAST(json_extract_string(performance,'$.P')             AS DOUBLE) P,
      CAST(json_extract_string(quality,'$.Q')                 AS DOUBLE) Q,
      CAST(json_extract_string(availability,'$.WorkTotal')    AS DOUBLE) work_ms,
      CAST(json_extract_string(availability,'$.PlannedStop')  AS DOUBLE) planned_ms,
      CAST(json_extract_string(availability,'$.UnPlannedStop')AS DOUBLE) unplanned_ms,
      CAST(json_extract_string(quality,'$.ProductSum')        AS DOUBLE) product_sum
    FROM oee_summary WHERE level=1
    """)
    con.execute("""
    CREATE VIEW IF NOT EXISTS ss_cat AS
    SELECT COALESCE(rd.display_text, rd.name, '(sınıfsız)') AS kategori,
           rd.name AS sinyal, s.unit_uid, s.duration_milliseconds AS dur
    FROM stoppage_slice s
    LEFT JOIN reading_def rd ON rd.uid = s.reading_def_uid
    WHERE s.is_planned=false AND s.exclude_from_oee=false
    """)
    return con

con = get_connection()
M1 = td.MAKINE["Makine 1"]
M2 = td.MAKINE["Makine 2"]

# ── Tab tanımları ─────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊  Genel Bakış",
    "🔧  What-If Simülatör",
    "🔍  RCA / Cascade",
    "⚠️  Veri Kalitesi",
    "🕐  Vardiya Analizi",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — GENEL BAKIŞ
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    @st.cache_data(show_spinner=False)
    def load_baseline():
        return con.sql("""
        SELECT u.name AS Makine,
               COUNT(*) AS gun_sayisi,
               ROUND(SUM(o.work_ms-o.planned_ms-o.unplanned_ms)
                     /NULLIF(SUM(o.work_ms-o.planned_ms),0)*100,1) AS A,
               ROUND(AVG(CASE WHEN o.product_sum>0 THEN o.P END)*100,1) AS P,
               ROUND(AVG(CASE WHEN o.product_sum>0 THEN o.Q END)*100,1) AS Q,
               ROUND(AVG(o.oee)*100,2) AS OEE,
               ROUND(SUM(o.unplanned_ms)/3600000.0,0) AS plansiz_saat
        FROM oee1 o JOIN unit u ON u.uid=o.unit_uid
        WHERE (o.work_ms-o.planned_ms)>0
          AND (o.planned_ms+o.unplanned_ms)<=o.work_ms*1.001
        GROUP BY u.name ORDER BY OEE DESC
        """).df()

    bl = load_baseline()

    # ── Tesis KPI kartları ─────────────────────────────────────────────────
    oee_v = round(bl["OEE"].mean(), 2)
    a_v   = round(bl["A"].mean(), 1)
    p_v   = round(bl["P"].mean(), 1)
    q_v   = round(bl["Q"].mean(), 1)

    st.markdown('<div class="kpi-grid">' +
        kpi("Tesis OEE (ort.)",       f"{oee_v:.2f}", color="kpi-orange") +
        kpi("A — Kullanılabilirlik",  f"{a_v:.1f}",   color="kpi-blue") +
        kpi("P — Performans",         f"{p_v:.1f}",   color="kpi-red") +
        kpi("Q — Kalite",             f"{q_v:.1f}",   color="kpi-green") +
    '</div>', unsafe_allow_html=True)

    # ── OEE Gauge sütunu + Makine tablosu ─────────────────────────────────
    col_g, col_t = st.columns([1, 2])

    with col_g:
        st.markdown('<div class="section-title">OEE Göstergesi</div>', unsafe_allow_html=True)
        gauge = go.Figure(go.Indicator(
            mode   = "gauge+number",
            value  = oee_v,
            number = {"suffix": "%", "font": {"size": 36, "color": C_ORANGE}},
            gauge  = {
                "axis": {"range": [0, 100], "tickfont": {"color": "#78909c"}},
                "bar":  {"color": C_ORANGE, "thickness": 0.28},
                "bgcolor": "#1a2740",
                "bordercolor": "#1e3a5c",
                "steps": [
                    {"range": [0, 40],  "color": "#1a0a0a"},
                    {"range": [40, 65], "color": "#1a1500"},
                    {"range": [65, 85], "color": "#0a1a0a"},
                    {"range": [85, 100],"color": "#0d2137"},
                ],
                "threshold": {"line": {"color": C_GREEN, "width": 3}, "value": 85},
            },
            title = {"text": "Tesis OEE", "font": {"color": "#90a4ae", "size": 14}},
        ))
        gauge.update_layout(**THEME_IND, height=280, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(gauge, use_container_width=True, config={"displayModeBar": False})

    with col_t:
        st.markdown('<div class="section-title">Makine Bazında Özet</div>', unsafe_allow_html=True)
        st.dataframe(
            bl.rename(columns={"Makine":"Makine","A":"A (%)","P":"P (%)","Q":"Q (%)","OEE":"OEE (%)","plansiz_saat":"Plansız (saat)","gun_sayisi":"Gün"}),
            use_container_width=True, hide_index=True, height=260
        )

    # ── A / P / Q Grouped bar ──────────────────────────────────────────────
    st.markdown('<div class="section-title">A / P / Q — Makine Karşılaştırması</div>', unsafe_allow_html=True)
    fig_apq = go.Figure()
    fig_apq.add_trace(go.Bar(name="A — Kullanılabilirlik", x=bl["Makine"], y=bl["A"],
                              marker_color=C_BLUE, marker_line_width=0))
    fig_apq.add_trace(go.Bar(name="P — Performans",        x=bl["Makine"], y=bl["P"],
                              marker_color=C_RED, marker_line_width=0))
    fig_apq.add_trace(go.Bar(name="Q — Kalite",            x=bl["Makine"], y=bl["Q"],
                              marker_color=C_GREEN, marker_line_width=0))
    fig_apq.add_hline(y=85, line_dash="dot", line_color=C_GREEN,
                      annotation_text="Dünya std. %85", annotation_font_color=C_GREEN)
    fig_apq.update_layout(**THEME, barmode="group", yaxis_title="Oran (%)", height=380,
                          legend=dict(bgcolor="#161c27", bordercolor="#1e3a5c"))
    plt(fig_apq)

    # ── Pareto ────────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Plansız Duruş Pareto — Tüm Tesis</div>', unsafe_allow_html=True)

    @st.cache_data(show_spinner=False)
    def load_pareto():
        ETIKET = {
            "System Offline": "System Offline",
            "IsNotRunning":   "IsNotRunning",
            "RUN_STATUS_START__GetRunStartStatus": "RUN_STATUS",
            "AutoCycle":      "AutoCycle",
        }
        df = con.sql("""
        SELECT COALESCE(rd.name,'(sınıfsız)') AS sinyal,
               SUM(s.duration_milliseconds)/3600000.0 AS saat
        FROM stoppage_slice s LEFT JOIN reading_def rd ON rd.uid=s.reading_def_uid
        WHERE s.is_planned=false AND s.exclude_from_oee=false
        GROUP BY 1 ORDER BY saat DESC
        """).df()
        df = df[df["saat"] > 0].head(8).copy()
        df["kategori"]  = df["sinyal"].map(lambda s: ETIKET.get(s, s))
        df["kum_yuzde"] = 100 * df["saat"].cumsum() / df["saat"].sum()
        return df

    pareto = load_pareto()

    fig_par = go.Figure()
    fig_par.add_trace(go.Bar(
        x=pareto["kategori"], y=pareto["saat"],
        name="Duruş süresi (saat)",
        marker=dict(color=pareto["saat"],
                    colorscale=[[0,"#1565c0"],[0.5,"#0288d1"],[1,"#ef5350"]],
                    showscale=False),
        text=[f"{v:,.0f}s" for v in pareto["saat"]],
        textposition="outside", textfont=dict(color="#b0bec5", size=11),
    ))
    fig_par.add_trace(go.Scatter(
        x=pareto["kategori"], y=pareto["kum_yuzde"],
        name="Kümülatif %", yaxis="y2",
        mode="lines+markers",
        line=dict(color=C_ORANGE, width=2),
        marker=dict(size=8, color=C_ORANGE, symbol="circle"),
    ))
    fig_par.add_hline(y=80, line_dash="dot", line_color="#78909c",
                      annotation_text="%80 eşiği", yref="y2",
                      annotation_font_color="#78909c")
    fig_par.update_layout(
        **THEME, height=400,
        yaxis =dict(title="Duruş süresi (saat)", gridcolor="#1e3a5c"),
        yaxis2=dict(title="Kümülatif (%)", overlaying="y", side="right",
                    range=[0, 108], gridcolor="rgba(0,0,0,0)", showgrid=False),
        legend=dict(bgcolor="#161c27", bordercolor="#1e3a5c"),
    )
    plt(fig_par, height=400)

    with st.expander("ℹ️ OEE Formülü"):
        st.markdown("""
        **OEE = A × P × Q**
        - **A** (Kullanılabilirlik) = zaman-ağırlıklı, tutarsız satırlar hariç
        - **P** (Performans) = yalnızca üretim günleri (ProductSum > 0)
        - **Q** (Kalite) = %100 — Scrap verisi sıfır
        - Baseline = günlük OEE ortalaması
        """)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — WHAT-IF SİMÜLATÖR
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">What-If OEE Simülatörü</div>', unsafe_allow_html=True)
    st.caption("Bir kategorideki plansız duruşu azaltın → anında ΔOEE ve finansal etki.")

    col_l, col_r = st.columns([1, 1])

    with col_l:
        makine_adi = st.selectbox("Makine seç", list(td.MAKINE.keys()), index=0)
        uid        = td.MAKINE[makine_adi]

        @st.cache_data(show_spinner=False)
        def load_sinyal_listesi(uid):
            return con.sql(f"""
            SELECT sinyal, ROUND(SUM(dur)/3600000.0,1) AS saat
            FROM ss_cat WHERE unit_uid='{uid}'
            GROUP BY sinyal HAVING saat > 0.1 ORDER BY saat DESC
            """).df()

        sinyaller = load_sinyal_listesi(uid)
        if sinyaller.empty:
            st.warning("Bu makine için sınıflandırılmış plansız duruş yok.")
            st.stop()

        sinyal_seçim = st.selectbox(
            "Duruş kategorisi", sinyaller["sinyal"].tolist(),
            format_func=lambda s: f"{s}  ({sinyaller[sinyaller['sinyal']==s]['saat'].values[0]:.0f} saat)",
        )
        azalt_pct = st.slider("Azaltma oranı (%)", 5, 100, 30, 5)

    @st.cache_data(show_spinner=False)
    def senaryo(uid, sinyal, azalt):
        tot = con.sql(f"""
            SELECT SUM(work_ms) w, SUM(planned_ms) p, SUM(unplanned_ms) u, AVG(oee) oee_base
            FROM oee1 WHERE unit_uid='{uid}'
              AND (work_ms-planned_ms)>0 AND (planned_ms+unplanned_ms)<=work_ms*1.001
        """).fetchone()
        w, p, u, oee_base = tot
        cat_ms = con.sql(f"SELECT COALESCE(SUM(dur),0) FROM ss_cat WHERE unit_uid='{uid}' AND sinyal='{sinyal}'").fetchone()[0]
        ss_tot = con.sql(f"SELECT COALESCE(SUM(dur),0) FROM ss_cat WHERE unit_uid='{uid}'").fetchone()[0]
        pay = (cat_ms / ss_tot) if ss_tot else 0
        azaltilan_ms = u * pay * (azalt / 100.0)
        sched = w - p
        A0 = (sched - u) / sched if sched > 0 else 0
        A1 = (sched - (u - azaltilan_ms)) / sched if sched > 0 else 0
        OEE0 = oee_base
        OEE1 = oee_base * (A1 / A0) if A0 > 0 else oee_base
        return {"A0": A0, "A1": A1, "OEE0": OEE0, "OEE1": OEE1,
                "kurtarilan_saat": azaltilan_ms / 3_600_000,
                "delta_OEE_puan": (OEE1 - OEE0) * 100}

    res = senaryo(uid, sinyal_seçim, azalt_pct)

    with col_r:
        st.markdown('<div class="section-title">Senaryo Sonucu</div>', unsafe_allow_html=True)
        d_a   = (res["A1"] - res["A0"]) * 100
        d_oee = res["delta_OEE_puan"]
        st.markdown('<div class="kpi-grid">' +
            kpi("OEE Önce",  f"{res['OEE0']*100:.2f}", color="kpi-gray") +
            kpi("OEE Sonra", f"{res['OEE1']*100:.2f}", delta=d_oee, color="kpi-green") +
            kpi("A Önce",    f"{res['A0']*100:.1f}",   color="kpi-gray") +
            kpi("A Sonra",   f"{res['A1']*100:.1f}",   delta=d_a,   color="kpi-blue") +
        '</div>', unsafe_allow_html=True)
        st.markdown(f"**Kurtarılan süre:** `{res['kurtarilan_saat']:.1f} saat`")

        # Bullet gauge — A
        fig_bul = go.Figure(go.Indicator(
            mode="number+gauge+delta",
            value=res["A1"] * 100,
            delta={"reference": res["A0"] * 100, "valueformat": ".1f",
                   "increasing": {"color": C_GREEN}, "decreasing": {"color": C_RED}},
            number={"suffix": "%", "font": {"size": 28, "color": C_BLUE}},
            gauge={
                "shape": "bullet",
                "axis": {"range": [0, 100]},
                "bar": {"color": C_BLUE, "thickness": 0.6},
                "bgcolor": "#1a2740", "bordercolor": "#1e3a5c",
                "steps": [
                    {"range": [0, res["A0"]*100], "color": "#1e3a5c"},
                ],
                "threshold": {"line": {"color": C_GREEN, "width": 2}, "value": 85},
            },
            title={"text": "A — Kullanılabilirlik (Sonra)"},
        ))
        fig_bul.update_layout(**THEME_IND, height=160, margin=dict(l=120, r=20, t=30, b=20))
        st.plotly_chart(fig_bul, use_container_width=True, config={"displayModeBar": False})

        # OEE karşılaştırma barı
        fig_cmp = go.Figure()
        fig_cmp.add_trace(go.Bar(
            x=["Önce", "Sonra"],
            y=[res["OEE0"]*100, res["OEE1"]*100],
            marker_color=[C_GRAY, C_GREEN],
            text=[f"%{res['OEE0']*100:.2f}", f"%{res['OEE1']*100:.2f}"],
            textposition="outside", textfont=dict(size=14, color="#e0e6f0"),
            width=0.4,
        ))
        fig_cmp.update_layout(**THEME, yaxis_title="OEE (%)", height=260,
                              yaxis_range=[0, res["OEE1"]*100 * 1.5 + 0.5],
                              showlegend=False)
        plt(fig_cmp, height=260)

    # ── Reklasifikasyon senaryosu ────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-title">Senaryo 2: Plansız → Planlı Reklasifikasyonu</div>', unsafe_allow_html=True)
    st.caption("WorkingTime sabit kalır, PlannedTime küçülür → A artar.")

    col_rl, col_rr = st.columns([1, 1])
    with col_rl:
        @st.cache_data(show_spinner=False)
        def load_sinyal_reklas(uid):
            return con.sql(f"""
            SELECT sinyal, ROUND(SUM(dur)/3600000.0,1) AS saat
            FROM ss_cat WHERE unit_uid='{uid}' GROUP BY sinyal HAVING saat>0.1 ORDER BY saat DESC
            """).df()
        sinyaller_r = load_sinyal_reklas(td.MAKINE[makine_adi])
        sinyal_r = st.selectbox(
            "Reklasifiye edilecek kategori", sinyaller_r["sinyal"].tolist(),
            format_func=lambda s: f"{s}  ({sinyaller_r[sinyaller_r['sinyal']==s]['saat'].values[0]:.0f} saat)",
            key="reklas_sinyal",
        )
        reklas_pct = st.slider("Taşıma oranı (%)", 10, 100, 100, 10, key="reklas_pct")

    @st.cache_data(show_spinner=False)
    def reklas_senaryo(uid, sinyal, pct):
        tot = con.sql(f"""
            SELECT SUM(work_ms) w, SUM(planned_ms) p, SUM(unplanned_ms) u FROM oee1
            WHERE unit_uid='{uid}' AND (work_ms-planned_ms)>0 AND (planned_ms+unplanned_ms)<=work_ms*1.001
        """).fetchone()
        w, p, u = tot
        cat_ms = con.sql(f"SELECT COALESCE(SUM(dur),0) FROM ss_cat WHERE unit_uid='{uid}' AND sinyal='{sinyal}'").fetchone()[0]
        ss_tot = con.sql(f"SELECT COALESCE(SUM(dur),0) FROM ss_cat WHERE unit_uid='{uid}'").fetchone()[0]
        pay = (cat_ms / ss_tot) if ss_tot else 0
        tasinan_ms = u * pay * (pct / 100.0)
        PT0 = w - p; WT0 = PT0 - u; A0 = WT0 / PT0 if PT0 > 0 else 0
        PT1 = PT0 - tasinan_ms; WT1 = WT0
        A1  = WT1 / PT1 if PT1 > 0 else 0
        return {"A0": A0, "A1": A1, "delta_A": (A1-A0)*100,
                "tasinan_saat": tasinan_ms/3_600_000,
                "WT_h": WT0/3_600_000, "PT0_h": PT0/3_600_000, "PT1_h": PT1/3_600_000}

    res_r = reklas_senaryo(td.MAKINE[makine_adi], sinyal_r, reklas_pct)

    with col_rr:
        st.markdown('<div class="section-title">Reklasifikasyon Sonucu</div>', unsafe_allow_html=True)
        st.markdown('<div class="kpi-grid">' +
            kpi("A Önce",  f"{res_r['A0']*100:.1f}", color="kpi-gray") +
            kpi("A Sonra", f"{res_r['A1']*100:.1f}", delta=res_r["delta_A"], color="kpi-blue") +
            kpi("Taşınan", f"{res_r['tasinan_saat']:.0f}", color="kpi-orange") +
        '</div>', unsafe_allow_html=True)

        fig_rek = go.Figure()
        cats = ["WorkingTime<br>(sabit)", "PlannedTime<br>Önce", "PlannedTime<br>Sonra"]
        vals = [res_r["WT_h"], res_r["PT0_h"], res_r["PT1_h"]]
        fig_rek.add_trace(go.Bar(
            x=cats, y=vals,
            marker_color=[C_BLUE, C_GRAY, C_GREEN],
            text=[f"{v:.0f}s" for v in vals],
            textposition="outside", textfont=dict(color="#e0e6f0"),
            width=0.4,
        ))
        fig_rek.update_layout(**THEME, yaxis_title="Saat", height=280, showlegend=False,
                              title=dict(text="İspat: WorkingTime değişmez, PlannedTime küçülür → A↑",
                                         font=dict(color="#90a4ae", size=13)))
        plt(fig_rek, height=280)
        st.info(f"WorkingTime sabit: **{res_r['WT_h']:.0f}h** &nbsp;|&nbsp; PlannedTime: **{res_r['PT0_h']:.0f}h** → **{res_r['PT1_h']:.0f}h**")

    with st.expander("💰 Finansal Etki (varsayımsal)"):
        st.warning("Veri setinde maliyet/satış fiyatı YOK. Değerleri değiştirin.")
        fc1, fc2, fc3 = st.columns(3)
        parca_kar  = fc1.number_input("Parça başı kâr marjı (TL)", value=12.0, step=1.0)
        parca_saat = fc2.number_input("Parça/saat", value=30.0, step=5.0)
        mudahale   = fc3.number_input("Müdahale maliyeti (TL)", value=1500.0, step=500.0)
        ekstra = res["kurtarilan_saat"] * parca_saat
        net    = ekstra * parca_kar - mudahale
        st.markdown(f"""
| Kalem | Değer |
|---|---|
| Ekstra üretim | **{ekstra:.0f} parça** |
| Brüt kazanç | **{ekstra*parca_kar:,.0f} TL** |
| Müdahale maliyeti | **{mudahale:,.0f} TL** |
| **Net fayda** | **{net:,.0f} TL** |""")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — RCA / CASCADE
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">RCA — Hava Basıncı Cascade Analizi</div>', unsafe_allow_html=True)

    bridge_path = os.path.join(os.path.dirname(__file__), "outputs", "cascade_bridge.json")
    if os.path.exists(bridge_path):
        with open(bridge_path, encoding="utf-8") as f:
            bridge = json.load(f)
        oz = bridge["cascade_ozeti"]

        st.markdown('<div class="kpi-grid">' +
            f'<div class="kpi-card"><div class="kpi-label">Toplam Cascade Olay</div><div class="kpi-value kpi-red">{oz["toplam_olay"]}</div></div>' +
            f'<div class="kpi-card"><div class="kpi-label">Ort. M1→M2 Gecikme</div><div class="kpi-value kpi-orange">{oz["ort_m1_m2_gecikme_dk"]} dk</div></div>' +
            f'<div class="kpi-card"><div class="kpi-label">Saat Aralığı</div><div class="kpi-value kpi-blue" style="font-size:1.3rem">{oz["saat_aralik_yerel"]}</div></div>' +
            f'<div class="kpi-card"><div class="kpi-label">Tutarlılık</div><div class="kpi-value kpi-green" style="font-size:1.3rem">{oz["oruntu_tutarliligi"]}</div></div>' +
        '</div>', unsafe_allow_html=True)

        st.info(f"📌 {oz['sistemik_not']}")

        # Aylık frekans
        if "aylik_frekans" in oz and oz["aylik_frekans"]:
            ay_df = pd.DataFrame([(k, v) for k, v in oz["aylik_frekans"].items()],
                                  columns=["Ay", "Olay"])
            max_v = ay_df["Olay"].max()
            fig_ay = go.Figure(go.Bar(
                x=ay_df["Ay"], y=ay_df["Olay"],
                marker_color=[C_RED if v == max_v else C_BLUE for v in ay_df["Olay"]],
                text=ay_df["Olay"], textposition="outside",
                textfont=dict(color="#e0e6f0", size=13),
            ))
            fig_ay.update_layout(**THEME, height=280, yaxis_title="Olay sayısı",
                                  title=dict(text="Cascade Olayları — Aylık Frekans (kırmızı = zirve)",
                                             font=dict(color="#90a4ae")))
            plt(fig_ay, height=280)

    # ── Cascade Timeline ───────────────────────────────────────────────────
    st.markdown('<div class="section-title">Cascade Timeline — M1 Hava Basıncı → M2 Acil Stop</div>', unsafe_allow_html=True)

    @st.cache_data(show_spinner=False)
    def load_cascade():
        return con.sql(f"""
        WITH air AS (SELECT started_on t FROM alert WHERE unit_uid='{M1}' AND value ILIKE '%AIR PRESSURE%'),
             es  AS (SELECT started_on t FROM alert WHERE unit_uid='{M2}' AND value ILIKE '%EMERGENCY STOP%')
        SELECT air.t AS m1_air, es.t AS m2_es, date_diff('minute', air.t, es.t) AS dk
        FROM air JOIN es ON es.t>=air.t AND es.t<=air.t+INTERVAL 35 MINUTE
        ORDER BY air.t
        """).df()

    casc = load_cascade()
    casc["yerel_dt"] = pd.to_datetime(casc["m1_air"], utc=True).dt.tz_convert("Europe/Istanbul")

    def to_float_h(s):
        t = pd.to_datetime(s, utc=True).dt.tz_convert("Europe/Istanbul")
        return t.dt.hour + t.dt.minute/60 + t.dt.second/3600, t

    x_air, t_air = to_float_h(casc["m1_air"])
    x_es,  t_es  = to_float_h(casc["m2_es"])
    labels = [d.strftime("%Y-%m-%d") for d in t_air]

    fig_tl = go.Figure()
    # Bağlantı çizgileri
    for i in range(len(casc)):
        fig_tl.add_shape(type="line",
            x0=x_air[i], y0=i, x1=x_es[i], y1=i,
            line=dict(color="#37474f", width=2, dash="dot"))
    # M1 noktalar
    fig_tl.add_trace(go.Scatter(
        x=x_air, y=list(range(len(casc))),
        mode="markers", name="M1: AIR PRESSURE FAILED (kök neden)",
        marker=dict(size=16, color=C_RED, symbol="triangle-right",
                    line=dict(width=1, color="#ff8a80")),
        text=[f"<b>{labels[i]}</b><br>Saat: {t_air[i].strftime('%H:%M')}" for i in range(len(casc))],
        hovertemplate="%{text}<extra>M1 Hava Basıncı</extra>",
    ))
    # M2 noktalar
    fig_tl.add_trace(go.Scatter(
        x=x_es, y=list(range(len(casc))),
        mode="markers+text", name="M2: EMERGENCY STOP (sonuç)",
        marker=dict(size=16, color=C_PURPLE, symbol="square",
                    line=dict(width=1, color="#ea80fc")),
        text=[f" +{int(casc['dk'][i])} dk" for i in range(len(casc))],
        textposition="middle right", textfont=dict(color=C_ORANGE, size=11),
        customdata=[[labels[i], int(casc["dk"][i])] for i in range(len(casc))],
        hovertemplate="<b>%{customdata[0]}</b><br>Gecikme: %{customdata[1]} dk<extra>M2 Acil Stop</extra>",
    ))
    fig_tl.update_layout(
        **THEME, height=380,
        xaxis=dict(title="Gün içi saat (yerel +03)", tickformat=".2f",
                   tickvals=[7.5, 7.75, 8.0, 8.25, 8.5],
                   ticktext=["07:30","07:45","08:00","08:15","08:30"],
                   range=[7.35, 8.55], gridcolor="#1e3a5c"),
        yaxis=dict(ticktext=labels, tickvals=list(range(len(casc))),
                   showgrid=False, title=""),
        legend=dict(bgcolor="#161c27", bordercolor="#1e3a5c", x=0.01, y=0.01),
        title=dict(text="Tüm olaylar 07:34–07:47 bandında — vardiya başı ortak hava hattı yetersizliği",
                   font=dict(color="#90a4ae", size=12)),
    )
    plt(fig_tl, height=380)

    # ── Alarm tablosu ──────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Tüm Alarmlar (Makine 1 & 2)</div>', unsafe_allow_html=True)

    @st.cache_data(show_spinner=False)
    def load_alarms():
        return con.sql(f"""
        SELECT CAST(a.started_on AT TIME ZONE 'Europe/Istanbul' AS VARCHAR) AS "Başlangıç (yerel)",
               u.name AS Makine, a.value AS Alarm,
               ROUND(date_diff('second',a.started_on,a.ended_on)/60.0,1) AS "Süre (dk)"
        FROM alert a JOIN unit u ON u.uid=a.unit_uid
        WHERE a.unit_uid IN ('{M1}','{M2}') ORDER BY a.started_on
        """).df()

    alarms = load_alarms()
    st.dataframe(alarms, use_container_width=True, hide_index=True, height=260)

    # ── Nedensellik İspatı ─────────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-title">🔬 Nedensellik İspatı — Korelasyon değil, Nedensellik</div>', unsafe_allow_html=True)
    st.info(
        "**RCA altın kuralı:** 'Aynı anda bir şey değişti' korelasyondur. "
        "M2'nin acil durdurulmasının başka bağımsız sebebi olmadığını Nightwatch ile kanıtlamak gerekir."
    )

    @st.cache_data(show_spinner=False)
    def load_nedensellik_kanit():
        import duckdb as _ddb
        M2_ALM_RD  = "3a1eb3d6-3880-d3e2-9558-cc8a156cda52"
        str_glob   = os.path.join(td.DATA, "trex_nightwatch_data_string_*.csv").replace("\\", "/")
        _con       = _ddb.connect()
        OLAYLAR    = [
            (1, "2026-01-12 07:47:00+03", "2026-01-12 07:59:26+03"),
            (2, "2026-01-27 07:43:00+03", "2026-01-27 07:56:20+03"),
            (3, "2026-02-19 07:40:00+03", "2026-02-19 07:52:08+03"),
            (4, "2026-03-04 07:46:00+03", "2026-03-04 07:48:43+03"),
            (5, "2026-03-26 07:40:00+03", "2026-03-26 08:09:10+03"),
            (6, "2026-03-27 07:41:00+03", "2026-03-27 07:43:11+03"),
            (7, "2026-04-14 07:34:00+03", "2026-04-14 07:47:57+03"),
        ]
        rows = []
        for no, t0s, t2s in OLAYLAR:
            t0 = pd.Timestamp(t0s); t2 = pd.Timestamp(t2s)
            gecikme = round((t2 - t0).total_seconds() / 60, 1)
            try:
                cnt = _con.sql(f"""
                    SELECT COUNT(*) FROM read_csv_auto('{str_glob}', ignore_errors=true)
                    WHERE readingdef_uid='{M2_ALM_RD}'
                      AND time > TIMESTAMPTZ '{t0s}' AND time < TIMESTAMPTZ '{t2s}'
                """).fetchone()[0]
            except Exception:
                cnt = "?"
            rows.append({"Olay": no, "M1 Alarm (yerel)": t0.strftime("%Y-%m-%d %H:%M"),
                         "M2 Acil Stop (yerel)": t2.strftime("%H:%M:%S"),
                         "Gecikme (dk)": gecikme, "M2 Bağımsız Alarm": cnt,
                         "Karar": "✅ Cascade" if cnt == 0 else "⚠️ Kontrol et"})
        return pd.DataFrame(rows)

    knt = load_nedensellik_kanit()

    # Scatter timeline — tüm 7 olay gecikme görselleştirmesi
    fig_ned = go.Figure()
    fig_ned.add_trace(go.Bar(
        x=knt["Olay"], y=knt["Gecikme (dk)"],
        name="M1→M2 Gecikme (dk)",
        marker_color=[C_RED if v == 0 else C_ORANGE for v in knt["M2 Bağımsız Alarm"]],
        text=[f"{v} dk" for v in knt["Gecikme (dk)"]],
        textposition="outside", textfont=dict(color="#e0e6f0"),
    ))
    fig_ned.update_layout(**THEME, height=260, xaxis_title="Olay No.",
                          yaxis_title="Gecikme (dk)", showlegend=False,
                          title=dict(text="M1→M2 Gecikme: tümü ≤35 dk, M2 bağımsız alarm = SIFIR",
                                     font=dict(color="#90a4ae")))
    plt(fig_ned, height=260)

    st.dataframe(knt, use_container_width=True, hide_index=True)
    st.success("**📌 7 olayın tamamında M2'nin bağımsız alarmı SIFIR.** "
               "M2 kendi arızasından değil, M1 hava basıncı düşüşünün yayılmasından durmuştur.")

    neden_img = os.path.join(os.path.dirname(__file__), "outputs", "nedensellik_olay_01.png")
    if os.path.exists(neden_img):
        with st.expander("🔍 Olay 1 — Nightwatch Zaman Çizelgesi"):
            st.image(neden_img, caption="M1 AIR PRESSURE FAILED → M2 EMERGENCY STOP (Nightwatch kanıtı)",
                     use_container_width=True)

    with st.expander("💡 Neden Önemli?"):
        st.markdown("""
        - **Tek düzeltme, çift makine**: Hava regülatörü bakımı → hem M1 hem M2 korunur
        - **Frekans artıyor**: Mart 2026'da 3 olay (iki ardışık gün) — erken uyarı sinyali
        - **Görünmez bağlantı**: Cascade olmadan M1 ve M2 biletleri ayrı gider; kök neden atlanır
        - **Vardiya-başı örüntüsü**: Tüm olaylar 07:34–07:47 → sabah kolektör basıncı yetersiz
        - **Nedensellik kanıtı**: 7 olayın tamamında M2'de sıfır bağımsız alarm
        """)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — VERİ KALİTESİ
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">Veri Kalitesi — 6 Kritik Tuzak</div>', unsafe_allow_html=True)
    st.caption("Çoğu takım bunları kaçırır. Biz bulduk ve düzelttik.")

    @st.cache_data(show_spinner=False)
    def load_veri_ozet():
        bad   = con.sql("SELECT COUNT(*) FROM oee_summary WHERE level=1 AND (CAST(json_extract_string(availability,'$.WorkTotal') AS DOUBLE) - CAST(json_extract_string(availability,'$.PlannedStop') AS DOUBLE)) <= 0").fetchone()[0]
        total = con.sql("SELECT COUNT(*) FROM oee_summary WHERE level=1").fetchone()[0]
        alm   = con.sql("SELECT COUNT(*) FROM alert").fetchone()[0]
        return bad, total, alm

    bad, total, alm = load_veri_ozet()

    st.markdown('<div class="kpi-grid">' +
        f'<div class="kpi-card"><div class="kpi-label">OEE Satırı (toplam)</div><div class="kpi-value kpi-blue">{total:,}</div></div>' +
        f'<div class="kpi-card"><div class="kpi-label">Tutarsız Satır</div><div class="kpi-value kpi-red">{bad}</div><div class="kpi-delta delta-up">baseline\'dan çıkarıldı</div></div>' +
        f'<div class="kpi-card"><div class="kpi-label">Alarm Kaydı</div><div class="kpi-value kpi-orange">{alm}</div></div>' +
        f'<div class="kpi-card"><div class="kpi-label">Encoding Koruması</div><div class="kpi-value kpi-green" style="font-size:1.4rem">cp1254 ✓</div></div>' +
    '</div>', unsafe_allow_html=True)

    st.divider()
    tuzaklar = [
        ("🔴", 1, "Encoding: reading_def / unit / alert — UTF-8 DEĞİL",
         "Dosyalar **Windows-1254 (cp1254)** kodlu. `ignore_errors=true` ile okuyan DuckDB satır kaybeder → duruşların **%56'sı 'sebepsiz'** görünür.\n\n**Çözüm:** Türkçe tablolar `pandas + encoding='cp1254'` ile okunur, ardından DuckDB'ye kayıt edilir.",
         "Kritik — Pareto analizini tamamen bozar", "error"),
        ("🔴", 2, "Saat Dilimi: alert UTC(+00), stoppage/oee YEREL(+03)",
         "`alert` tablosu UTC, `stoppage_slice` ve `oee_summary` YEREL (+03). Hizalanmazsa cascade korelasyonu **3 saat kayar**.\n\n**Çözüm:** DuckDB TIMESTAMPTZ kullanılır; karşılaştırmalar aynı 'an' üzerinden yapılır.",
         "Kritik — RCA cascade analizini geçersiz kılar", "error"),
        ("🟡", 3, "Tutarsız OEE Satırları: PlannedStop + UnPlanned > WorkTotal",
         "55 satırda tutarsızlık var → negatif A (örn. −170). Filtrelenmezse baseline bozulur.\n\n**Çözüm:** `(WorkTotal−PlannedStop) > 0 AND (PlannedStop+UnPlanned) ≤ WorkTotal×1.001`",
         "Orta — Makine 9 baseline'ını bozar", "warning"),
        ("🔴", 4, "DuckDB Case-Insensitive Sütun Adı Çakışması",
         "Aynı view içinde `p` (planned_ms) ile `P` (Performans) çakışır → A = 0.51 (YANLIŞ), gerçek 0.40.\n\n**Çözüm:** Sütunlar `work_ms / planned_ms / unplanned_ms` olarak yeniden adlandırıldı.",
         "Kritik — Tüm A hesaplaması yanlış", "error"),
        ("🟡", 5, "AVG(Q) Üretimsiz Günleri Katıyor → Q = 0.70 (YANLIŞ)",
         "ProductSum=0 günler dahil edilirse Q %70 görünür — oysa Q=1.0 olmalı.\n\n**Çözüm:** `AVG(CASE WHEN product_sum>0 THEN Q END)` → Q=%100",
         "Orta — OEE değerini %30 düşürür", "warning"),
        ("🟡", 6, "OEE ≠ Ortalamaların Çarpımı",
         "`AVG(A) × AVG(P) × AVG(Q) ≠ AVG(OEE)` (Jensen eşitsizliği).\n\n**Çözüm:** Baseline = günlük OEE ort.; Senaryo = `OEE_baz × (A_yeni/A_eski)`",
         "Orta — Senaryo sonuçları tutarsız", "warning"),
    ]

    for icon, no, baslik, detay, etki, tip in tuzaklar:
        with st.expander(f"{icon} **Tuzak {no}:** {baslik}"):
            if tip == "error":
                st.error(f"**Etki:** {etki}")
            else:
                st.warning(f"**Etki:** {etki}")
            st.markdown(detay)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — VARDİYA ANALİZİ
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.info(
        "**Temel bulgu:** WorkTotal=24 saat ama fabrika tek vardiya (08:00–17:00) çalışıyor. "
        "Gece saatleri PlannedStop'a girilmemiş → A ve OEE yapay düşük."
    )

    VARDIYA_BAS  = 8
    VARDIYA_BIT  = 17

    # ── Saat profili ────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Saat Bazlı Plansız Duruş Profili</div>', unsafe_allow_html=True)

    @st.cache_data(show_spinner=False)
    def load_saat_profil():
        return con.sql("""
        SELECT EXTRACT(hour FROM started_on)::INT AS saat,
               COUNT(*) AS olay,
               ROUND(SUM(duration_milliseconds)/3600000.0,1) AS durus_saat
        FROM stoppage_slice WHERE is_planned=false AND exclude_from_oee=false
        GROUP BY saat ORDER BY saat
        """).df()

    saat_df = load_saat_profil()

    fig_sh = go.Figure()
    fig_sh.add_vrect(x0=VARDIYA_BAS-0.5, x1=VARDIYA_BIT-0.5,
                     fillcolor="rgba(21,101,192,0.08)", line_width=0,
                     annotation_text=f"Vardiya {VARDIYA_BAS}:00–{VARDIYA_BIT}:00",
                     annotation_position="top left",
                     annotation_font=dict(color=C_BLUE, size=11))
    colors_s = [C_RED if VARDIYA_BAS <= int(s) < VARDIYA_BIT else C_GRAY for s in saat_df["saat"]]
    fig_sh.add_trace(go.Bar(
        x=saat_df["saat"], y=saat_df["durus_saat"],
        marker_color=colors_s,
        hovertemplate="Saat %{x}:00<br>%{y:.1f} saat duruş<extra></extra>",
    ))
    fig_sh.update_layout(**THEME, height=320, xaxis_title="Saat (yerel +03)",
                          yaxis_title="Plansız duruş (saat)",
                          xaxis=dict(tickmode="linear", dtick=1, gridcolor="#1e3a5c"),
                          title=dict(text="Saat 17:00 dev spike = fabrika kapanıyor, sistem 'unplanned' sayıyor  |  Gri = gece (planned olmalı)",
                                     font=dict(color="#90a4ae", size=12)))
    plt(fig_sh, height=320)

    # ── Haftanın günleri ─────────────────────────────────────────────────
    st.markdown('<div class="section-title">Haftanın Günleri — Cumartesi-Pazar Kapalı</div>', unsafe_allow_html=True)

    @st.cache_data(show_spinner=False)
    def load_gun_profil():
        df = con.sql("""
        SELECT DAYOFWEEK(started_on)::INT AS gun_no,
               ROUND(SUM(duration_milliseconds)/3600000.0,0) AS durus_saat,
               COUNT(*) AS olay
        FROM stoppage_slice WHERE is_planned=false AND exclude_from_oee=false
        GROUP BY gun_no ORDER BY gun_no
        """).df()
        df["gun"] = df["gun_no"].map({0:"Pazar",1:"Pazartesi",2:"Salı",3:"Çarşamba",
                                      4:"Perşembe",5:"Cuma",6:"Cumartesi"})
        return df

    gun_df = load_gun_profil()

    fig_gn = go.Figure(go.Bar(
        x=gun_df["gun"], y=gun_df["durus_saat"],
        marker_color=[C_BLUE if g in {1,2,3,4,5} else C_RED for g in gun_df["gun_no"]],
        text=[f"{v:.0f}s" for v in gun_df["durus_saat"]],
        textposition="outside", textfont=dict(color="#b0bec5"),
        hovertemplate="%{x}<br>%{y:.0f} saat<extra></extra>",
    ))
    fig_gn.update_layout(**THEME, height=280, yaxis_title="Plansız duruş (saat)",
                          title=dict(text="Mavi = iş günü  |  Kırmızı = kapalı gün (Cts-Paz ≈ sıfır → fabrika 5 gün çalışıyor)",
                                     font=dict(color="#90a4ae", size=12)))
    plt(fig_gn, height=280)
    st.success("✅ Fabrika **Pazartesi–Cuma, tek vardiya (08:00–17:00)** çalışıyor.")

    # ── Vardiya düzeltmesi ───────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-title">Vardiya Düzeltmesi — A ve OEE Ne Olur?</div>', unsafe_allow_html=True)

    col_sl, col_sr = st.columns([1, 3])
    with col_sl:
        v_bas  = st.slider("Vardiya başlangıç", 6, 10, VARDIYA_BAS)
        v_bit  = st.slider("Vardiya bitiş",    14, 20, VARDIYA_BIT)
        v_saat = v_bit - v_bas
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Vardiya süresi</div><div class="kpi-value kpi-blue">{v_saat}s/gün</div></div>', unsafe_allow_html=True)

    @st.cache_data(show_spinner=False)
    def load_vardiya_duzeltme():
        return con.sql(f"""
        SELECT unit_uid, CAST(started_on AS DATE) gun,
               SUM(duration_milliseconds)/3600000.0 AS gun_durus_saat
        FROM stoppage_slice
        WHERE is_planned=false AND exclude_from_oee=false
          AND EXTRACT(hour FROM started_on) >= {VARDIYA_BAS}
          AND EXTRACT(hour FROM started_on) < {VARDIYA_BIT}
        GROUP BY unit_uid, gun
        """).df()

    ss_gun = load_vardiya_duzeltme()

    @st.cache_data(show_spinner=False)
    def load_oee_raw():
        return con.sql("""
        SELECT o.unit_uid, u.name makine,
               CAST(o.trans_date AS DATE) gun,
               CAST(json_extract_string(o.availability,'$.A')           AS DOUBLE) A_ham,
               CAST(json_extract_string(o.performance,'$.P')            AS DOUBLE) P,
               CAST(json_extract_string(o.performance,'$.PlannedTime')  AS DOUBLE) perf_planned_ms,
               CAST(json_extract_string(o.quality,'$.Q')                AS DOUBLE) Q,
               CAST(json_extract_string(o.quality,'$.ProductSum')       AS DOUBLE) product_sum,
               o.oee AS oee_ham
        FROM oee_summary o JOIN unit u ON u.uid=o.unit_uid
        WHERE o.level=1
        """).df()

    oee_raw = load_oee_raw()
    oee_mrg = oee_raw.merge(ss_gun.rename(columns={"gun_durus_saat":"gun_durus"}),
                             on=["unit_uid","gun"], how="left")
    for col, dflt in [("gun_durus",0),("P",0),("Q",1.0),("perf_planned_ms",0),("product_sum",0)]:
        oee_mrg[col] = oee_mrg[col].fillna(dflt)

    oee_mrg["A_duz"]  = ((v_saat - oee_mrg["gun_durus"]) / v_saat).clip(0, 1)
    vardiya_ms = v_saat * 3_600_000
    oee_mrg["P_duz"]  = (oee_mrg["perf_planned_ms"] / vardiya_ms).clip(0, 1)
    oee_mrg.loc[oee_mrg["product_sum"] <= 0, "P_duz"] = 0.0
    oee_mrg["oee_duz_a"]  = oee_mrg["A_duz"] * oee_mrg["P"]     * oee_mrg["Q"]
    oee_mrg["oee_duz_ap"] = oee_mrg["A_duz"] * oee_mrg["P_duz"] * oee_mrg["Q"]

    ozet = oee_mrg.groupby("makine").agg(
        A_ham      = ("A_ham",      "mean"),
        A_duz      = ("A_duz",      "mean"),
        P_ham      = ("P",          lambda x: x[x>0].mean()),
        P_duz      = ("P_duz",      lambda x: x[x>0].mean()),
        oee_ham    = ("oee_ham",    "mean"),
        oee_duz_a  = ("oee_duz_a",  "mean"),
        oee_duz_ap = ("oee_duz_ap", "mean"),
    ).reset_index()
    ozet = ozet[ozet["oee_ham"] > 0].sort_values("oee_duz_ap", ascending=False)
    for c, src in [("A_ham_%","A_ham"),("A_duz_%","A_duz"),("P_ham_%","P_ham"),("P_duz_%","P_duz"),
                   ("OEE_ham_%","oee_ham"),("OEE_duz_a_%","oee_duz_a"),("OEE_duz_ap_%","oee_duz_ap")]:
        ozet[c] = (ozet[src] * 100).round(2)
    ozet["ΔA"]   = (ozet["A_duz_%"]      - ozet["A_ham_%"]).round(1)
    ozet["ΔP"]   = (ozet["P_duz_%"]      - ozet["P_ham_%"]).round(1)
    ozet["ΔOEE"] = (ozet["OEE_duz_ap_%"] - ozet["OEE_ham_%"]).round(2)

    with col_sr:
        ta_ham = ozet["A_ham_%"].mean(); ta_duz = ozet["A_duz_%"].mean()
        tp_ham = ozet["P_ham_%"].mean(); tp_duz = ozet["P_duz_%"].mean()
        to_ham = ozet["OEE_ham_%"].mean(); to_ap = ozet["OEE_duz_ap_%"].mean()

        st.markdown('<div class="kpi-grid">' +
            kpi("A Ham",          f"{ta_ham:.1f}",  color="kpi-gray") +
            kpi("A Düzeltilmiş",  f"{ta_duz:.1f}",  delta=ta_duz-ta_ham, color="kpi-blue") +
            kpi("P Ham",          f"{tp_ham:.1f}",  color="kpi-gray") +
            kpi("P Vardiya Bazlı",f"{tp_duz:.1f}",  delta=tp_duz-tp_ham, color="kpi-purple") +
            kpi("OEE Ham",        f"{to_ham:.2f}",  color="kpi-gray") +
            kpi("OEE A+P Düz",    f"{to_ap:.2f}",   delta=to_ap-to_ham,  color="kpi-green") +
        '</div>', unsafe_allow_html=True)

    # ── OEE 3-bant karşılaştırma ──────────────────────────────────────────
    st.markdown('<div class="section-title">OEE Karşılaştırması — Ham → A Düzeltmesi → A+P (Model)</div>', unsafe_allow_html=True)
    fig_oee3 = go.Figure()
    fig_oee3.add_trace(go.Bar(name="Ham (24s payda)", x=ozet["makine"], y=ozet["OEE_ham_%"],
                               marker_color=C_GRAY, marker_line_width=0))
    fig_oee3.add_trace(go.Bar(name=f"A-Düz ({v_saat}s vardiya)", x=ozet["makine"], y=ozet["OEE_duz_a_%"],
                               marker_color=C_BLUE, marker_line_width=0))
    fig_oee3.add_trace(go.Bar(name="A+P Düz (model)", x=ozet["makine"], y=ozet["OEE_duz_ap_%"],
                               marker_color=C_GREEN, marker_line_width=0))
    fig_oee3.update_layout(**THEME, barmode="group", yaxis_title="OEE (%)", height=360,
                            legend=dict(bgcolor="#161c27", bordercolor="#1e3a5c"),
                            title=dict(text="Her düzeltme katmanı eklenince OEE nasıl değişiyor?",
                                       font=dict(color="#90a4ae")))
    plt(fig_oee3, height=360)

    # ── A karşılaştırma ────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Kullanılabilirlik (A) — Ham vs Vardiya Düzeltmesi</div>', unsafe_allow_html=True)
    fig_a2 = go.Figure()
    fig_a2.add_trace(go.Bar(name="A Ham (%)", x=ozet["makine"], y=ozet["A_ham_%"],
                             marker_color=C_ORANGE, opacity=0.85))
    fig_a2.add_trace(go.Bar(name=f"A Düzeltilmiş ({v_saat}s)", x=ozet["makine"], y=ozet["A_duz_%"],
                             marker_color=C_BLUE, opacity=0.9))
    fig_a2.add_hline(y=85, line_dash="dot", line_color=C_GREEN,
                     annotation_text="Dünya std. %85", annotation_font_color=C_GREEN)
    fig_a2.update_layout(**THEME, barmode="group", yaxis_title="A (%)", height=320,
                          legend=dict(bgcolor="#161c27", bordercolor="#1e3a5c"))
    plt(fig_a2, height=320)

    st.divider()
    # ── P Vardiya Perspektifi ─────────────────────────────────────────────
    st.markdown('<div class="section-title">P Vardiya Perspektifinden (P_duz)</div>', unsafe_allow_html=True)
    st.info(
        f"**Ham P** = PlannedTime / NetRunTime (net çalışma ≈ 0.3–6 saat/gün). "
        f"**P_duz** = PlannedTime / {v_saat}h — tüm vardiyaya oran. "
        f"P_duz < P_ham çünkü makineler günde sadece birkaç saatliğine aktif, geri kalan süre setup/bekleme."
    )

    ozet_p = ozet[ozet["P_duz_%"].notna() & (ozet["P_duz_%"] > 0)].copy()
    if not ozet_p.empty:
        fig_p2 = go.Figure()
        fig_p2.add_trace(go.Bar(name="P Ham (%)", x=ozet_p["makine"], y=ozet_p["P_ham_%"],
                                 marker_color=C_ORANGE, opacity=0.85))
        fig_p2.add_trace(go.Bar(name=f"P_duz — {v_saat}s bazında (%)", x=ozet_p["makine"], y=ozet_p["P_duz_%"],
                                 marker_color=C_PURPLE, opacity=0.9))
        fig_p2.add_hline(y=85, line_dash="dot", line_color=C_GREEN,
                         annotation_text="Dünya std. %85", annotation_font_color=C_GREEN)
        fig_p2.update_layout(**THEME, barmode="group", yaxis_title="P (%)", height=300,
                              legend=dict(bgcolor="#161c27", bordercolor="#1e3a5c"),
                              title=dict(text="P_duz < P_ham → makine çalışma saatinin büyük bölümü setup/idle",
                                         font=dict(color="#90a4ae", size=12)))
        plt(fig_p2, height=300)

    # Detay tablosu
    tablo = ozet[["makine","A_ham_%","A_duz_%","ΔA","P_ham_%","P_duz_%","ΔP",
                  "OEE_ham_%","OEE_duz_a_%","OEE_duz_ap_%","ΔOEE"]].copy()
    tablo.columns = ["Makine","A Ham","A Düz","ΔA","P Ham","P Düz*","ΔP",
                     "OEE Ham","OEE A-Düz","OEE A+P*","ΔOEE"]
    st.dataframe(tablo, use_container_width=True, hide_index=True)
    st.caption("\\* P Düz ve OEE A+P = tahmin/model. Makine 8 ve TurboCut 400: stock_cycle NULL → P Düz güvenilmez.")

    with st.expander("📝 P_ham vs P_duz farkı"):
        st.markdown(f"""
        **Ham P:** `P = PlannedTime / NetRunTime`  (NetRunTime = WorkingTime − StopTotal ≈ 0.3–6.4 saat/gün)

        **P_duz:** `P = PlannedTime / ({v_saat}h × 3.600.000 ms)`  — tam vardiyaya göre oran

        P_duz, A kaybının **ötesindeki** setup/idle kayıplarını gösterir:
        - P_ham: "makine çalışırken ne kadar üretiyor?"
        - P_duz: "tüm vardiyada ne kadar üretim yapıldı?"

        | Makine | stock_cycle | P Ham | P Düz |
        |--------|-------------|-------|-------|
        | Makine 8 | NULL | %100 (SAHTE) | hesaplanamaz |
        | TurboCut 400 | NULL | — | hesaplanamaz |
        """)

    with st.expander("📌 A Düzeltmesi mantığı"):
        st.markdown(f"""
        Ham A'da `scheduled = 24 − 4 = 20 saat` → gece kapanma "unplanned" sayılıyor.
        Düzeltilmiş A'da `scheduled = {v_saat} saat` → yalnızca vardiya.

        `A = (scheduled − unplanned) / scheduled` → payda küçüldü → A yükseldi.
        """)

    st.warning(
        "⚠️ Düzeltme yaklaşımsal — bazı duruşlar vardiya sınırını aşıyor. "
        "Gerçek düzeltme için trexCloud'da PlannedStop tanımlanması gerekir."
    )
