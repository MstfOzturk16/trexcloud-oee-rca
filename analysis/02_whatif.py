# -*- coding: utf-8 -*-
"""
02_whatif.py — What-If OEE Analiz Motoru
  1) Baseline: makine bazinda A, P, Q, OEE (oee_summary = trexCloud resmi hesabi)
  2) Dogrulama: stoppage_slice plansiz toplami, oee_summary UnPlannedStop ile tutuyor mu?
  3) Pareto: plansiz duruslar kategoriye gore (gercek kaldiraclar)
  4) Senaryo motoru: bir kategoriyi %X azalt -> yeni A -> yeni OEE
  5) Finansal katman (acikca ETIKETLI varsayimlar)
"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import os, json
import trex_data as td

OUT = r"D:\hackathon_v1\analysis\outputs"
os.makedirs(OUT, exist_ok=True)
con = td.connect(verbose=False)

# oee_summary JSON'unu sutunlara ac (level=1 makine bazinda)
con.execute("""
CREATE VIEW oee1 AS
SELECT unit_uid,
       CAST(trans_date AS DATE) AS gun,
       oee,
       CAST(json_extract_string(availability,'$.A') AS DOUBLE) AS A,
       CAST(json_extract_string(performance,'$.P') AS DOUBLE) AS P,
       CAST(json_extract_string(quality,'$.Q')    AS DOUBLE) AS Q,
       CAST(json_extract_string(availability,'$.WorkTotal')     AS DOUBLE) AS work_ms,
       CAST(json_extract_string(availability,'$.PlannedStop')   AS DOUBLE) AS planned_ms,
       CAST(json_extract_string(availability,'$.UnPlannedStop') AS DOUBLE) AS unplanned_ms,
       CAST(json_extract_string(quality,'$.ProductSum') AS DOUBLE) AS product_sum,
       -- gecerlilik: scheduled>0 ve planli+plansiz <= work (ic tutarli satirlar)
       CASE WHEN CAST(json_extract_string(availability,'$.WorkTotal') AS DOUBLE)
                 - CAST(json_extract_string(availability,'$.PlannedStop') AS DOUBLE) > 0
            AND CAST(json_extract_string(availability,'$.PlannedStop') AS DOUBLE)
                 + CAST(json_extract_string(availability,'$.UnPlannedStop') AS DOUBLE)
                 <= CAST(json_extract_string(availability,'$.WorkTotal') AS DOUBLE) * 1.001
            THEN TRUE ELSE FALSE END AS gecerli
FROM oee_summary WHERE level=1
""")

# Veri kalitesi: kac satir ic tutarsiz (negatif/bozuk A)?
_bad = con.sql("SELECT COUNT(*) FROM oee1 WHERE NOT gecerli").fetchone()[0]
_all = con.sql("SELECT COUNT(*) FROM oee1").fetchone()[0]
print(f"[veri kalitesi] {_bad}/{_all} oee_summary satiri ic tutarsiz (PlannedStop+UnPlanned>WorkTotal) -> baseline disi.\n")

# ============================================================
# 1) BASELINE — makine bazinda donem ortalamasi (uretim olan gunler)
# ============================================================
print("="*72)
print("1) BASELINE — makine bazinda OEE (donem agirlikli)")
print("="*72)
# A = zaman-agirlikli; P,Q = SADECE uretim gunleri (ProductSum>0); OEE = gunluk OEE ortalamasi
baseline = con.sql("""
SELECT u.name AS makine,
       COUNT(*) AS gun_sayisi,
       ROUND(SUM(o.work_ms-o.planned_ms-o.unplanned_ms)/NULLIF(SUM(o.work_ms-o.planned_ms),0),3) AS A,
       ROUND(AVG(CASE WHEN o.product_sum>0 THEN o.P END),3) AS P,
       ROUND(AVG(CASE WHEN o.product_sum>0 THEN o.Q END),3) AS Q,
       ROUND(AVG(o.oee),4) AS OEE,
       ROUND(SUM(o.unplanned_ms)/3600000.0,0) AS plansiz_saat
FROM oee1 o JOIN unit u ON u.uid=o.unit_uid
WHERE o.gecerli
GROUP BY u.name ORDER BY OEE DESC
""").df()
print(baseline.to_string(index=False))
baseline.to_csv(f"{OUT}/whatif_baseline.csv", index=False)

# ============================================================
# 2) DOGRULAMA — stoppage_slice plansiz vs oee_summary UnPlannedStop
# ============================================================
print("\n" + "="*72)
print("2) DOGRULAMA — plansiz durus kaynaklari tutuyor mu? (makine bazinda saat)")
print("="*72)
recon = con.sql("""
WITH ss AS (
  SELECT unit_uid, SUM(duration_milliseconds)/3600000.0 AS ss_saat
  FROM stoppage_slice WHERE is_planned=false AND exclude_from_oee=false
  GROUP BY unit_uid
),
oe AS (
  SELECT unit_uid, SUM(unplanned_ms)/3600000.0 AS oee_saat FROM oee1 GROUP BY unit_uid
)
SELECT u.name AS makine,
       ROUND(oe.oee_saat,0)  AS oee_plansiz_saat,
       ROUND(ss.ss_saat,0)   AS slice_plansiz_saat,
       ROUND(100.0*(ss.ss_saat-oe.oee_saat)/NULLIF(oe.oee_saat,0),1) AS fark_yuzde
FROM oe JOIN ss ON ss.unit_uid=oe.unit_uid JOIN unit u ON u.uid=oe.unit_uid
ORDER BY oee_plansiz_saat DESC
""").df()
print(recon.to_string(index=False))
print("  Not: kucuk fark normal (farkli toplama pencereleri). Buyuk fark = dikkat.")

# ============================================================
# 3) PARETO — plansiz durus kategorileri (gercek kaldiraclar)
# ============================================================
print("\n" + "="*72)
print("3) PARETO — plansiz duruslar kategoriye gore (tum tesis)")
print("="*72)
con.execute("""
CREATE VIEW ss_cat AS
SELECT COALESCE(rd.display_text, rd.name, '(sinifsiz)') AS kategori,
       rd.name AS sinyal,
       s.unit_uid,
       s.duration_milliseconds AS dur
FROM stoppage_slice s
LEFT JOIN reading_def rd ON rd.uid = s.reading_def_uid
WHERE s.is_planned=false AND s.exclude_from_oee=false
""")
pareto = con.sql("""
SELECT kategori, sinyal,
       COUNT(*) AS olay,
       ROUND(SUM(dur)/3600000.0,0) AS saat,
       ROUND(100.0*SUM(dur)/SUM(SUM(dur)) OVER (),1) AS yuzde,
       ROUND(100.0*SUM(SUM(dur)) OVER (ORDER BY SUM(dur) DESC)
             / SUM(SUM(dur)) OVER (),1) AS kumulatif
FROM ss_cat GROUP BY kategori, sinyal ORDER BY saat DESC
""").df()
print(pareto.to_string(index=False))
pareto.to_csv(f"{OUT}/whatif_pareto.csv", index=False)

# ============================================================
# 4) SENARYO MOTORU — bir kategoriyi %X azalt
# ============================================================
def senaryo_kategori_azalt(makine_adi, sinyal_adi, azalt_pct):
    """Bir makinede belirli STOP sinyalinin plansiz suresini %azalt_pct azalt,
    yeni A ve OEE hesapla (oee_summary donem toplamlari uzerinden)."""
    uid = td.MAKINE[makine_adi]
    tot = con.sql(f"""
      SELECT SUM(work_ms) w, SUM(planned_ms) p, SUM(unplanned_ms) u, AVG(oee) oee_base
      FROM oee1 WHERE unit_uid='{uid}' AND gecerli
    """).fetchone()
    w, p, u, oee_base = tot
    # bu sinyalin slice'taki plansiz suresi
    cat_ms = con.sql(f"""
      SELECT COALESCE(SUM(dur),0) FROM ss_cat
      WHERE unit_uid='{uid}' AND sinyal='{sinyal_adi}'
    """).fetchone()[0]
    # slice toplam plansiz (oran icin)
    ss_tot = con.sql(f"""
      SELECT COALESCE(SUM(dur),0) FROM ss_cat WHERE unit_uid='{uid}'
    """).fetchone()[0]
    # bu kategorinin oee-plansiz icindeki payi (slice oranini oee toplamina uygula)
    pay = (cat_ms/ss_tot) if ss_tot else 0
    azaltilan_ms = u * pay * (azalt_pct/100.0)
    sched = w - p
    A0 = (sched - u)/sched if sched>0 else 0
    A1 = (sched - (u - azaltilan_ms))/sched if sched>0 else 0
    # OEE tutarli: baseline gunluk OEE ortalamasi, A orani kadar olcekle (P,Q sabit)
    OEE0 = oee_base
    OEE1 = oee_base * (A1/A0) if A0>0 else oee_base
    return {
        "makine": makine_adi, "sinyal": sinyal_adi, "azalt_pct": azalt_pct,
        "kurtarilan_saat": round(azaltilan_ms/3600000.0,1),
        "A_once": round(A0,3), "A_sonra": round(A1,3), "dA_puan": round((A1-A0)*100,1),
        "OEE_once": round(OEE0,4), "OEE_sonra": round(OEE1,4),
        "dOEE_puan": round((OEE1-OEE0)*100,2),
    }

print("\n" + "="*72)
print("4) SENARYO — Makine 1: IsNotRunning plansiz durusu %30 azalt")
print("="*72)
s1 = senaryo_kategori_azalt("Makine 1", "IsNotRunning", 30)
for k,v in s1.items(): print(f"  {k:16s}: {v}")

# ============================================================
# 5) FINANSAL KATMAN — VARSAYIMLAR (gercek veri DEGIL, etiketli)
# ============================================================
VARSAYIM = {   # <-- HEPSI HIPOTEZ; veri setinde maliyet/satis yok
    "parca_basi_kar_marji_TL": 12.0,
    "ortalama_parca_per_saat": 30.0,   # uretim olan saatlerden tahmin edilebilir
    "mudahale_maliyeti_TL": 1500.0,    # orn. ag/kolektor duzeltmesi
}
def finansal(kurtarilan_saat, v=VARSAYIM):
    extra = kurtarilan_saat * v["ortalama_parca_per_saat"]
    brut = extra * v["parca_basi_kar_marji_TL"]
    net = brut - v["mudahale_maliyeti_TL"]
    geri_odeme_gun = (v["mudahale_maliyeti_TL"]/ (net/ max(kurtarilan_saat,1))) if net>0 else None
    return {"ekstra_parca": round(extra), "brut_kazanc_TL": round(brut),
            "net_fayda_TL": round(net), "varsayim": v}

print("\n" + "="*72)
print("5) FINANSAL ETKI (VARSAYIMSAL — veri setinde maliyet yok!)")
print("="*72)
fin = finansal(s1["kurtarilan_saat"])
for k,v in fin.items(): print(f"  {k:16s}: {v}")

with open(f"{OUT}/whatif_senaryo_ornek.json","w",encoding="utf-8") as f:
    json.dump({"senaryo":s1,"finansal":fin}, f, ensure_ascii=False, indent=2)
print(f"\n[ciktilar] {OUT}: whatif_baseline.csv, whatif_pareto.csv, whatif_senaryo_ornek.json")
