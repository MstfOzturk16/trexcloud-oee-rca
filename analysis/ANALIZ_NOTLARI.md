# trexCloud Hackathon — Analiz Notları (Musti, solo)

## Klasör yapısı
```
D:\hackathon_v1\analysis\
  trex_data.py        # ORTAK LOADER — her script bunu import eder
  01_rca_cascade.py   # RCA: hava basıncı cascade (2 katmanlı)
  02_whatif.py        # What-If: baseline + doğrulama + Pareto + senaryo + finans
  _explore_*.py       # keşif/scratch scriptleri (referans)
  outputs\            # üretilen CSV/JSON çıktıları
```
Çalıştırma: `cd D:\hackathon_v1\analysis && python 02_whatif.py`

## ⚠️ 3 KRİTİK VERİ TUZAĞI (çoğu takım kaçırır — sunumda titizlik puanı)
1. **Encoding:** `reading_def`, `unit`, `workorder`, `alert` dosyaları **UTF-8 değil, Windows-1254 (cp1254)**.
   `ignore_errors=true` ile okuyan (sağlanan `test_duckdb.py` dahil) **satır kaybeder** →
   duruşların %56'sı "sebepsiz" görünür. Çözüm: `trex_data.py` Türkçe tabloları pandas+cp1254 ile okur.
2. **Saat dilimi:** `alert` UTC(+00), `stoppage_slice`/`oee_summary` YEREL(+03). Hizalanmazsa korelasyon 3 saat kayar.
3. **Tutarsız OEE satırları:** 1588 makine-gününün **55'inde** `PlannedStop+UnPlannedStop > WorkTotal`
   → negatif A (örn. Makine 9 = −170). Baseline dışı bırakıldı (`gecerli` filtresi).
4. **DuckDB sütun adı case-insensitive:** Aynı view'da `p` (planned_ms) ile `P` (performans) **çakışır**;
   `SUM(p)` yanlış kolonu toplar → hatalı A. Çözüm: `work_ms/planned_ms/unplanned_ms` gibi ayrık adlar.
5. **A/P/Q ortalaması:** `AVG(Q)` üretimsiz günleri (Q=0) katıp Q'yu 0.7 gösterir (YANLIŞ). Doğrusu:
   A=zaman-ağırlıklı, P/Q=sadece üretim günleri (ProductSum>0) → Q=1.0 (dokümanla uyumlu).
6. **OEE tutarlılığı:** `OEE ≠ ort(A)×ort(P)×ort(Q)`. Tek tanım: baseline=günlük OEE ortalaması;
   senaryo OEE_yeni = OEE_baz × (A_yeni/A_eski).

## RCA bulgusu — Hava Basıncı Cascade (VİTRİN)
- **Katman 1 (makine içi):** Makine 1'de 7 sabah, aynı ms'de `AIR PRESSURE FAILED` → `Z AXIS NEED ZERO RETURN`.
  Nedensel sıra: pnömatik besleme = kök neden (en küçük index değil!).
- **Katman 2 (makineler arası):** Aynı sabahlar, M1 hava basıncından ort. **11.9 dk** sonra Makine 2 `EMERGENCY STOP`.
- Hepsi vardiya başı ~07:4x → **ortak fabrika basınçlı hava sistemi sabah yetersiz** (sistemik).
- **Dürüst not:** Doğrudan duruş kaybı küçük (olay başı dk'lar). Değeri = tekrar eden sistemik örüntü, saat değil.

## What-If — gerçek OEE kaldıraçları (Pareto, tüm tesis plansız duruş)
| Sebep | Saat | % | Tür |
|---|---|---|---|
| System Offline | 14.901 | 44 | Bağlantı/IT (makine arızası değil) |
| IsNotRunning ("Duruş") | 9.695 | 28 | Fanuc — sınıflandırılmamış |
| RUN_STATUS_START ("Duruş") | 7.890 | 23 | Mitsubishi — sınıflandırılmamış |
| AutoCycle | 1.606 | 5 | — |

Plansız duruşun **%95'i** ilk 3 kategoride. Genel OEE çok düşük (~%1-2); P (performans) ana darboğaz.

## Doğrulama (reconciliation)
`stoppage_slice` plansız toplamı, `oee_summary` UnPlannedStop'un ~1.5-2 katı (tutarlı ~%50 fark).
İki tablo **farklı muhasebe** kullanıyor. Karar: **baseline = oee_summary (resmî KPI)**,
kategori What-If'i = stoppage_slice **payları** (mutlak saat değil) → resmî KPI ile tutarlı kalır.

## Senaryo motoru (02_whatif.py içinde `senaryo_kategori_azalt`)
Örnek: Makine 1, IsNotRunning %30 azalt → A 0.40→0.54, OEE +1.35 puan.
Finansal katman tamamen **VARSAYIMSAL** (veri setinde maliyet/satış yok — açıkça etiketli).

## Sıradaki adımlar
- [ ] Cascade köprüsü: cascade'e atfedilebilen net duruşu (kontrol grubu) → ΔA → finansal (rafine)
- [ ] Grafikler (matplotlib kurulacak): Pareto, cascade timeline, OEE waterfall
- [ ] Dashboard/notebook çıktısı + sunum hikayesi
```
