# -*- coding: utf-8 -*-
"""
01_rca_cascade.py
Kök Neden Analizi — Zincirleme Etki (Cascade) Analizi
trexCloud Hackathon — Makine 1 & 2 Hava Basinci Cascade'i

Iki katmanli cascade:
  Katman 1 (intra-machine): Ayni ms'de AIR PRESSURE FAILED -> Z AXIS NEED ZERO RETURN
  Katman 2 (inter-machine): M1 hava basinci -> dakikalar sonra M2 EMERGENCY STOP

ZAMAN DILIMI NOTU: alert tablosu UTC (+00), stoppage/oee tablolari yerel (+03).
DuckDB hepsini TIMESTAMPTZ'e cevirir; karsilastirmalar ayni 'an' uzerinden dogru calisir.
"""
import duckdb
import json
import os

DATA = r"D:\hackathon_v1\uludag_hackathon_dataset"
OUT = r"D:\hackathon_v1\analysis\outputs"
os.makedirs(OUT, exist_ok=True)

M1 = "3a1d1435-0bb7-86db-9c63-ca5b1272cbf3"  # Makine 1
M2 = "3a1d1435-0afb-41a7-2d12-5eb77c185258"  # Makine 2

con = duckdb.connect()
con.execute(f"""
CREATE VIEW alert AS
SELECT unit_uid, started_on, index, TRIM(value) AS alarm
FROM read_csv_auto('{DATA}/trex_mes_alert.csv', ignore_errors=true);
""")

# --- Saglik kontrolu: hava basinci satirlari parse edildi mi? ---
n_air = con.sql("SELECT COUNT(*) FROM alert WHERE alarm ILIKE '%AIR PRESSURE%'").fetchone()[0]
n_total = con.sql("SELECT COUNT(*) FROM alert").fetchone()[0]
print(f"[saglik] toplam alarm={n_total}, AIR PRESSURE={n_air}")

# ============================================================
# KATMAN 1 — Intra-machine cluster (ayni timestamp'te patlayan alarmlar)
# ============================================================
print("\n" + "="*70)
print("KATMAN 1 — Ayni anda patlayan alarm kumeleri (Makine 1)")
print("="*70)
clusters = con.sql(f"""
SELECT started_on,
       STRING_AGG(alarm, ' || ' ORDER BY index) AS alarms,
       COUNT(*) AS n
FROM alert
WHERE unit_uid='{M1}'
GROUP BY started_on
HAVING COUNT(*) > 1
ORDER BY started_on
""").df()
print(clusters.to_string(index=False))

# Nedensel bilgi tabani: anahtar kelime -> (kategori, rank). Dusuk rank = kok neden.
CAUSAL_RANK = [
    ("AIR PRESSURE", "Besleme (Pnomatik)", 1),
    ("LUBE OIL",     "Besleme (Yaglama)",  1),
    ("MOTOR OVERLOAD","Besleme (Guc)",     1),
    ("Z AXIS",       "Mekanik Sonuc",      2),
    ("OVERTRAVEL",   "Mekanik Sonuc",      2),
    ("CHUCK",        "Mekanik Sonuc",      2),
    ("EMERGENCY STOP","Guvenlik Tepkisi",  3),
    ("DOOR INTERLOCK","Guvenlik Tepkisi",  3),
]
def classify(alarm):
    a = alarm.upper()
    for kw, cat, rank in CAUSAL_RANK:
        if kw in a:
            return cat, rank
    return "Diger", 9

print("\nNedensel siralama (kume icindeki kok neden -> sonuc):")
for _, row in clusters.iterrows():
    parts = [p.strip() for p in row["alarms"].split("||")]
    ranked = sorted(parts, key=lambda a: classify(a)[1])
    chain = " --> ".join(f"{p} [{classify(p)[0]}]" for p in ranked)
    print(f"  {row['started_on']}:  {chain}")

# ============================================================
# KATMAN 2 — Inter-machine cascade (M1 hava basinci -> M2 acil stop)
# ============================================================
print("\n" + "="*70)
print("KATMAN 2 — Makineler arasi cascade (M1 AIR PRESSURE -> M2 EMERGENCY STOP)")
print("="*70)
cascade = con.sql(f"""
WITH m1_air AS (
  SELECT started_on AS m1_time
  FROM alert WHERE unit_uid='{M1}' AND alarm ILIKE '%AIR PRESSURE%'
),
m2_estop AS (
  SELECT started_on AS m2_time
  FROM alert WHERE unit_uid='{M2}' AND alarm ILIKE '%EMERGENCY STOP%'
)
SELECT m1_time, m2_time,
       date_diff('minute', m1_time, m2_time) AS gecikme_dk
FROM m1_air JOIN m2_estop
  ON m2_time >= m1_time AND m2_time <= m1_time + INTERVAL 35 MINUTE
ORDER BY m1_time
""").df()
print(cascade.to_string(index=False))
print(f"\n  -> {len(cascade)} sabah, M1 hava basinci sonrasi M2 acil stop verdi.")
print(f"  -> Ortalama gecikme: {cascade['gecikme_dk'].mean():.1f} dk")

# Sabah penceresi kontrolu (vardiya basi saatleri)
hrs = con.sql(f"""
SELECT EXTRACT(hour FROM started_on AT TIME ZONE 'UTC') AS utc_saat, COUNT(*) n
FROM alert WHERE unit_uid='{M1}' AND alarm ILIKE '%AIR PRESSURE%'
GROUP BY 1 ORDER BY 1
""").df()
print("\nHava basinci alarmlarinin UTC saat dagilimi (sabah yogunlugu = ortak hava sistemi sinyali):")
print(hrs.to_string(index=False))

# ============================================================
# KANIT — Cascade gunlerinde OEE etkisi (oee_summary)
# ============================================================
print("\n" + "="*70)
print("KANIT — Cascade gunlerinde Kullanilabilirlik (A) ve OEE dususu")
print("="*70)
con.execute(f"""
CREATE VIEW oee AS
SELECT unit_uid,
       CAST(trans_date AS DATE) AS gun,
       oee,
       CAST(json_extract_string(availability, '$.A') AS DOUBLE) AS A,
       CAST(json_extract_string(availability, '$.UnPlannedStop') AS DOUBLE) AS unplanned_ms,
       CAST(json_extract_string(availability, '$.WorkTotal') AS DOUBLE) AS work_ms,
       CAST(json_extract_string(availability, '$.PlannedStop') AS DOUBLE) AS planned_ms
FROM read_csv_auto('{DATA}/trex_mes_oee_summary.csv', ignore_errors=true)
WHERE level=1;
""")

for name, uid in [("Makine 1", M1), ("Makine 2", M2)]:
    # cascade gunleri (UTC tarih -> yerel gune denk gelir; gun bazinda eslestiriyoruz)
    med = con.sql(f"SELECT median(A) FROM oee WHERE unit_uid='{uid}' AND A IS NOT NULL").fetchone()[0]
    cmp = con.sql(f"""
    WITH cdays AS (
      SELECT DISTINCT CAST(m1_time AS DATE) AS gun FROM (
        SELECT started_on AS m1_time FROM alert
        WHERE unit_uid='{M1}' AND alarm ILIKE '%AIR PRESSURE%'
      )
    )
    SELECT o.gun, o.A, o.oee, o.unplanned_ms/3600000.0 AS unplanned_saat
    FROM oee o JOIN cdays c ON o.gun = c.gun
    WHERE o.unit_uid='{uid}'
    ORDER BY o.gun
    """).df()
    print(f"\n--- {name} (medyan A = {med:.3f}) — cascade gunleri ---")
    print(cmp.to_string(index=False))

# ============================================================
# KOPRU — What-If: hava sistemi duzeltilseydi (cascade gunleri)
# ============================================================
print("\n" + "="*70)
print("KOPRU (What-If) — Cascade gunlerinde kurtarilabilir A / OEE")
print("="*70)
bridge = con.sql(f"""
WITH cdays AS (
  SELECT DISTINCT CAST(started_on AS DATE) AS gun FROM alert
  WHERE unit_uid='{M1}' AND alarm ILIKE '%AIR PRESSURE%'
)
SELECT o.unit_uid,
       SUM(o.unplanned_ms)/3600000.0 AS toplam_plansiz_saat,
       AVG(o.A) AS ort_A_cascade
FROM oee o JOIN cdays c ON o.gun=c.gun
WHERE o.unit_uid IN ('{M1}','{M2}')
GROUP BY o.unit_uid
""").df()
print(bridge.to_string(index=False))

# Cikti dosyalari
clusters.to_csv(f"{OUT}/katman1_intra_cluster.csv", index=False)
cascade.to_csv(f"{OUT}/katman2_inter_cascade.csv", index=False)
summary = {
    "toplam_alarm": int(n_total),
    "air_pressure_alarm": int(n_air),
    "intra_cluster_sayisi": int(len(clusters)),
    "inter_cascade_sabah_sayisi": int(len(cascade)),
    "ortalama_gecikme_dk": round(float(cascade["gecikme_dk"].mean()), 1) if len(cascade) else None,
}
with open(f"{OUT}/cascade_ozet.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(f"\n[ciktilar] {OUT} klasorune yazildi: katman1_intra_cluster.csv, katman2_inter_cascade.csv, cascade_ozet.json")
