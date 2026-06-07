# -*- coding: utf-8 -*-
"""
03_grafikler.py — Sunum grafiklerini uretir (outputs/grafik_*.png)
  1) Pareto — plansiz durus kategorileri
  2) Cascade timeline — 7 sabah, M1 hava basinci -> M2 acil stop
  3) OEE baseline — makine bazinda A/P/Q
  4) What-If senaryo — once/sonra OEE
"""
import sys; sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import trex_data as td

OUT = r"D:\hackathon_v1\analysis\outputs"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 120, "font.size": 10, "axes.grid": True,
                     "grid.alpha": 0.3, "axes.axisbelow": True})
con = td.connect(verbose=False)
M1 = td.MAKINE["Makine 1"]; M2 = td.MAKINE["Makine 2"]

# oee1 view (temiz)
con.execute("""
CREATE VIEW oee1 AS
SELECT unit_uid, CAST(trans_date AS DATE) gun, oee,
  CAST(json_extract_string(availability,'$.A') AS DOUBLE) A,
  CAST(json_extract_string(performance,'$.P') AS DOUBLE) P,
  CAST(json_extract_string(quality,'$.Q') AS DOUBLE) Q,
  CAST(json_extract_string(availability,'$.WorkTotal') AS DOUBLE) work_ms,
  CAST(json_extract_string(availability,'$.PlannedStop') AS DOUBLE) planned_ms,
  CAST(json_extract_string(availability,'$.UnPlannedStop') AS DOUBLE) unplanned_ms,
  CAST(json_extract_string(quality,'$.ProductSum') AS DOUBLE) product_sum
FROM oee_summary WHERE level=1
""")  # NOT: 'p' (planned) ile 'P' (performans) DuckDB'de case-insensitive cakisir!

# =========== 1) PARETO ===========
# display_text degil SINYAL ADINA gore grupla (IsNotRunning/RUN_STATUS/AutoCycle hepsi "Duruş")
ETIKET = {
    "System Offline": "System Offline\n(bağlantı/IT)",
    "IsNotRunning": "IsNotRunning\n(Fanuc duruş)",
    "RUN_STATUS_START__GetRunStartStatus": "RUN_STATUS\n(Mitsubishi duruş)",
    "AutoCycle": "AutoCycle",
}
df = con.sql("""
SELECT COALESCE(rd.name,'(sınıfsız)') AS sinyal,
       SUM(s.duration_milliseconds)/3600000.0 AS saat
FROM stoppage_slice s LEFT JOIN reading_def rd ON rd.uid=s.reading_def_uid
WHERE s.is_planned=false AND s.exclude_from_oee=false
GROUP BY 1 ORDER BY saat DESC
""").df()
df = df[df["saat"] > 0].head(8).copy()
df["kategori"] = df["sinyal"].map(lambda s: ETIKET.get(s, s))
df["kum_yuzde"] = 100 * df["saat"].cumsum() / df["saat"].sum()
fig, ax1 = plt.subplots(figsize=(10, 5.5))
bars = ax1.bar(range(len(df)), df["saat"], color="#2c6fbb")
ax1.set_xticks(range(len(df)))
ax1.set_xticklabels(df["kategori"], rotation=30, ha="right")
ax1.set_ylabel("Plansız duruş (saat)")
ax1.set_title("Plansız Duruş Pareto Analizi — Tüm Tesis", fontweight="bold")
for i, v in enumerate(df["saat"]):
    ax1.text(i, v, f"{v:,.0f}s", ha="center", va="bottom", fontsize=8)
ax2 = ax1.twinx()
ax2.plot(range(len(df)), df["kum_yuzde"], color="#e8702a", marker="o", lw=2)
ax2.axhline(80, color="gray", ls="--", lw=1)
ax2.set_ylabel("Kümülatif %"); ax2.set_ylim(0, 105); ax2.grid(False)
fig.tight_layout(); fig.savefig(f"{OUT}/grafik_1_pareto.png"); plt.close(fig)
print("  [1/4] grafik_1_pareto.png")

# =========== 2) CASCADE TIMELINE ===========
casc = con.sql(f"""
WITH air AS (SELECT started_on t FROM alert WHERE unit_uid='{M1}' AND value ILIKE '%AIR PRESSURE%'),
es AS (SELECT started_on t FROM alert WHERE unit_uid='{M2}' AND value ILIKE '%EMERGENCY STOP%')
SELECT air.t AS m1_air, es.t AS m2_es, date_diff('minute',air.t,es.t) dk
FROM air JOIN es ON es.t>=air.t AND es.t<=air.t+INTERVAL 35 MINUTE
ORDER BY air.t
""").df()
import pandas as pd
# UTC -> yerel saate cevir, gun-ici saati float olarak hesapla (saat dilimi gosterim hatasini onler)
def yerel_saat(s):
    t = pd.to_datetime(s, utc=True).dt.tz_convert("Europe/Istanbul")
    return t.dt.hour + t.dt.minute/60 + t.dt.second/3600, t
x_air, t_air = yerel_saat(casc["m1_air"])
x_es, _ = yerel_saat(casc["m2_es"])
fig, ax = plt.subplots(figsize=(10, 5.5))
y = range(len(casc))
for i in y:
    ax.plot([x_air[i], x_es[i]], [i, i], color="gray", lw=1.5, zorder=1)
ax.scatter(x_air, y, color="#c0392b", s=110, zorder=3, label="M1: AIR PRESSURE FAILED (kök neden)")
ax.scatter(x_es, y, color="#8e44ad", s=110, marker="s", zorder=3, label="M2: EMERGENCY STOP (sonuç)")
for i in y:
    ax.text(x_es[i]+0.01, i, f" +{int(casc['dk'][i])} dk", va="center", fontsize=8)
ax.set_yticks(list(y)); ax.set_yticklabels([d.strftime("%Y-%m-%d") for d in t_air])
ax.set_xlim(7.4, 8.3)
ax.xaxis.set_major_formatter(plt.FuncFormatter(
    lambda v, _: f"{int(v):02d}:{int(round((v%1)*60)):02d}"))
ax.set_xlabel("Gün içi saat (yerel, +03)"); ax.set_title(
    "Makineler Arası Cascade: M1 Hava Basıncı → M2 Acil Stop\n(7 sabah, hep vardiya başı → ortak hava sistemi)",
    fontweight="bold")
ax.legend(loc="upper right", fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/grafik_2_cascade_timeline.png"); plt.close(fig)
print("  [2/4] grafik_2_cascade_timeline.png")

# =========== 3) OEE BASELINE (A/P/Q) ===========
# A = zaman-agirlikli; P,Q = SADECE uretim olan gunler (ProductSum>0) -> carpitma yok
base = con.sql("""
SELECT u.name makine,
  SUM(o.work_ms-o.planned_ms-o.unplanned_ms)/NULLIF(SUM(o.work_ms-o.planned_ms),0) AS A,
  AVG(CASE WHEN o.product_sum>0 THEN o.P END) AS P,
  AVG(CASE WHEN o.product_sum>0 THEN o.Q END) AS Q,
  AVG(o.oee) AS OEE
FROM oee1 o JOIN unit u ON u.uid=o.unit_uid
WHERE (o.work_ms-o.planned_ms)>0 AND (o.planned_ms+o.unplanned_ms)<=o.work_ms*1.001
GROUP BY u.name HAVING AVG(o.oee)>0 ORDER BY OEE DESC
""").df()
fig, ax = plt.subplots(figsize=(10, 5.5))
x = range(len(base)); wbar = 0.27
ax.bar([i-wbar for i in x], base["A"], wbar, label="A (Kullanılabilirlik)", color="#2c6fbb")
ax.bar([i for i in x], base["P"], wbar, label="P (Performans)", color="#e8702a")
ax.bar([i+wbar for i in x], base["Q"], wbar, label="Q (Kalite)", color="#27ae60")
ax.set_xticks(list(x)); ax.set_xticklabels(base["makine"], rotation=20, ha="right")
ax.set_ylabel("Oran (0-1)"); ax.set_ylim(0, 1.05)
ax.set_title("OEE Bileşenleri — Makine Bazında Baseline\n(P her yerde düşük → asıl darboğaz Performans)",
             fontweight="bold")
ax.legend(loc="upper right", fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/grafik_3_oee_baseline.png"); plt.close(fig)
print("  [3/4] grafik_3_oee_baseline.png")

# =========== 4) WHAT-IF SENARYO (once/sonra) ===========
# Makine 1: IsNotRunning %30 azalt (02_whatif.py mantigi)
uid = M1
# tutarli: baseline OEE = gunluk OEE ortalamasi; OEE_yeni = OEE_baz * (A_yeni/A_eski)
w,p,u,oee_base = con.sql(f"SELECT SUM(work_ms),SUM(planned_ms),SUM(unplanned_ms),AVG(oee) FROM oee1 WHERE unit_uid='{uid}' AND (work_ms-planned_ms)>0 AND (planned_ms+unplanned_ms)<=work_ms*1.001").fetchone()
cat = con.sql(f"""SELECT COALESCE(SUM(CASE WHEN rd.name='IsNotRunning' THEN s.duration_milliseconds END),0),
       SUM(s.duration_milliseconds) FROM stoppage_slice s LEFT JOIN reading_def rd ON rd.uid=s.reading_def_uid
       WHERE s.unit_uid='{uid}' AND s.is_planned=false AND s.exclude_from_oee=false""").fetchone()
pay = cat[0]/cat[1] if cat[1] else 0
sched = w-p
A0 = (sched-u)/sched; A1 = (sched-(u-u*pay*0.30))/sched
OEE0 = oee_base; OEE1 = oee_base*(A1/A0)
fig, ax = plt.subplots(figsize=(8, 5.5))
labels = ["Önce", "Sonra\n(IsNotRunning %30↓)"]
ax.bar(labels, [OEE0*100, OEE1*100], color=["#95a5a6", "#27ae60"], width=0.5)
for i,v in enumerate([OEE0*100, OEE1*100]):
    ax.text(i, v, f"%{v:.2f}", ha="center", va="bottom", fontweight="bold")
ax.set_ylabel("OEE (%)")
ax.set_title(f"What-If Senaryosu — Makine 1\nA: {A0:.2f}→{A1:.2f}  |  OEE: +{(OEE1-OEE0)*100:.2f} puan",
             fontweight="bold")
fig.tight_layout(); fig.savefig(f"{OUT}/grafik_4_whatif_senaryo.png"); plt.close(fig)
print("  [4/4] grafik_4_whatif_senaryo.png")
print(f"\nTum grafikler: {OUT}")
