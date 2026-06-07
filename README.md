# trexCloud OEE & Kök Neden Analizi

Uludağ Üniversitesi YZ Topluluğu Hackathon — CNC üretim tesisi OEE analizi ve cascade RCA.

## Dashboard

Modern Streamlit paneli — 5 sekme:

| Sekme | İçerik |
|-------|--------|
| 📊 Genel Bakış | OEE gauge, A/P/Q karşılaştırma, Pareto |
| 🔧 What-If Simülatör | Duruş azaltma senaryosu + reklasifikasyon |
| 🔍 RCA / Cascade | M1→M2 hava basıncı cascade timeline, nedensellik ispatı |
| ⚠️ Veri Kalitesi | 6 kritik veri tuzağı |
| 🕐 Vardiya Analizi | Saat/gün profili, vardiya düzeltmesi, OEE karşılaştırma |

## Kurulum

### 1. Depoyu klonla

```bash
git clone https://github.com/ozturkmstf2004/trexcloud-oee-rca.git
cd trexcloud-oee-rca
```

### 2. Bağımlılıkları yükle

```bash
pip install -r requirements.txt
```

### 3. Veri setini indir

Hackathon veri setini ayrıca temin et ve bir klasöre çıkar.  
Örnek: `C:\Users\sennin_kullanici\trex_data\`

### 4. Veri yolunu ayarla

Veri setinin yolunu `TREX_DATA` ortam değişkeniyle belirt:

**Windows (PowerShell):**
```powershell
$env:TREX_DATA = "C:\Users\sennin_kullanici\trex_data"
streamlit run analysis/dashboard.py
```

**Windows (CMD):**
```cmd
set TREX_DATA=C:\Users\sennin_kullanici\trex_data
streamlit run analysis\dashboard.py
```

**Linux / macOS:**
```bash
export TREX_DATA=/home/kullanici/trex_data
streamlit run analysis/dashboard.py
```

Dashboard: **http://localhost:8501**

## Analiz Scriptleri

Adım adım çalıştırma (isteğe bağlı, dashboard tek başına yeterli):

```bash
cd analysis
python 01_rca_cascade.py      # Cascade analizi → katman1/2 CSV + cascade_ozet.json
python 02_whatif.py           # What-If baseline + Pareto
python 03_grafikler.py        # 4 statik grafik → outputs/
python 04_cascade_bridge.py   # Dashboard için cascade_bridge.json
python 05_nedensellik.py      # Nightwatch nedensellik ispatı → nedensellik_olay_*.png
```

## Ana Bulgular

- **Ham OEE: %0.78** — 24 saatlik payda, gece kapanma "plansız" sayılıyor
- **Vardiya düzeltmesi (9s): %2.52** — A %51 → %81, OEE 2× artıyor
- **Darboğaz: P = %5** — makineler net çalışma süresinin %85'ini setup/bekleme ile geçiriyor
- **Cascade RCA**: M1 AIR PRESSURE FAILED → 7 olayın tamamında ~12 dk sonra M2 EMERGENCY STOP
  - Tüm olaylar 07:34–07:47 (vardiya başı) → fabrika hava hattı sabah yetersiz basınç
  - Nedensellik kanıtı: her olayda M2 bağımsız alarm = **SIFIR**

## Veri Tuzakları (6 kritik bulgu)

1. **Encoding** — reading_def/unit/alert cp1254, UTF-8 okuma satır kaybı yaratır
2. **Saat dilimi** — alert UTC, stoppage/oee yerel (+03)
3. **Tutarsız OEE satırları** — PlannedStop + UnPlanned > WorkTotal → filtre gerekli
4. **DuckDB case-insensitive** — `p` (planned) ile `P` (performance) çakışıyor
5. **AVG(Q) üretimsiz günler** — ProductSum=0 günler dahil → Q=%70 (yanlış)
6. **OEE ≠ ortalamaların çarpımı** — Jensen eşitsizliği, senaryo için ayrı formül

## Stack

- Python 3.11
- Streamlit, Plotly, DuckDB, Pandas
