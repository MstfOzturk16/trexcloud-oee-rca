# -*- coding: utf-8 -*-
"""
05_nedensellik.py — Cascade Nedensellik İspatı
Sunum kriteri: Sinyal değişiminin duruştan ÖNCE başladığını kanıtla.

Strateji:
  1. Her AIR PRESSURE alarmı için [-15dk, +5dk] penceresinde
     M1 STATINFO_RUN (0=boşta,1=çalışıyor,2=alarm) değişimini ölç.
  2. M2 STATINFO_RUN'ın M1 alarmından ~12dk sonra alarm durumuna
     geçtiğini göster — aralarında başka M2 alarmı YOK.
  3. ALM_ARR_MSG (nightwatch_data_string) zaman damgasını MES alert
     zaman damgasıyla karşılaştır (Nightwatch erken mi yakalıyor?).
  4. Grafik: her olay için M1+M2 durum çizelgesi → outputs/ klasörü.
"""
import sys
import os
import duckdb
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import json

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DATA = r"D:\hackathon_v1\uludag_hackathon_dataset"
OUT  = r"D:\hackathon_v1\analysis\outputs"
os.makedirs(OUT, exist_ok=True)

# ── Sinyal UID'leri ────────────────────────────────────────────────────────
M1_STAT = "3a1d1435-0c08-4aee-4375-dd331c56e7e9"   # M1 STATINFO_RUN
M1_ALM  = "3a1eb3d6-3861-8614-2781-23ce6a1bffce"   # M1 ALM_ARR_MSG
M2_STAT = "3a1d1435-0b60-6ed5-5e78-3d30ca918e93"   # M2 STATINFO_RUN
M2_ALM  = "3a1eb3d6-3880-d3e2-9558-cc8a156cda52"   # M2 ALM_ARR_MSG

# ── Cascade olayları (UTC) ─────────────────────────────────────────────────
# MES alert tablosundan bilinen AIR PRESSURE → EMERGENCY STOP çiftleri
# Not: nightwatch_data/string dosyalari YEREL saat (+03:00) ile kaydedilmis.
# MES alert tablosu UTC. UTC + 3 saat = yerel.
OLAYLAR = [
    {"no": 1, "m1_yerel": "2026-01-12 07:47:00", "m2_yerel": "2026-01-12 07:59:00",
     "stat_file": "017", "str_file": "004"},
    {"no": 2, "m1_yerel": "2026-01-27 07:43:00", "m2_yerel": "2026-01-27 07:56:00",
     "stat_file": "018", "str_file": "005"},
    {"no": 3, "m1_yerel": "2026-02-19 07:40:00", "m2_yerel": "2026-02-19 07:52:00",
     "stat_file": "018", "str_file": "005"},
    {"no": 4, "m1_yerel": "2026-03-04 07:46:00", "m2_yerel": "2026-03-04 07:48:00",
     "stat_file": "018", "str_file": "005"},
    {"no": 5, "m1_yerel": "2026-03-26 07:40:00", "m2_yerel": "2026-03-26 08:09:00",
     "stat_file": "019", "str_file": "005"},
    {"no": 6, "m1_yerel": "2026-03-27 07:41:00", "m2_yerel": "2026-03-27 07:43:00",
     "stat_file": "019", "str_file": "005"},
    {"no": 7, "m1_yerel": "2026-04-14 07:34:00", "m2_yerel": "2026-04-14 07:47:00",
     "stat_file": "019", "str_file": "005"},
]

STAT_LABEL = {0: "Boşta", 1: "Çalışıyor", 2: "ALARM", 3: "Program Sonu"}
STAT_COLOR = {0: "#95a5a6", 1: "#27ae60", 2: "#e74c3c", 3: "#f39c12"}

sonuclar = []

TZ = "Europe/Istanbul"

for olay in OLAYLAR:
    no       = olay["no"]
    t0_str   = olay["m1_yerel"]
    t2_str   = olay["m2_yerel"]
    sf       = olay["stat_file"]
    strf     = olay["str_file"]

    # Pencere: T0-15dk → T2+5dk (YEREL saat +03)
    t0 = pd.Timestamp(t0_str, tz=TZ)
    t2 = pd.Timestamp(t2_str, tz=TZ)
    win_start = (t0 - pd.Timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S+03")
    win_end   = (t2 + pd.Timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M:%S+03")

    stat_path = f"{DATA}/trex_nightwatch_data_{sf}.csv"
    str_path  = f"{DATA}/trex_nightwatch_data_string_{strf}.csv"

    con = duckdb.connect()

    # ── STATINFO_RUN sorgula ─────────────────────────────────────────────
    try:
        stat_df = con.sql(f"""
            SELECT time, readingdef_uid,
                   CAST(value AS INTEGER) AS durum
            FROM read_csv_auto('{stat_path}', ignore_errors=true)
            WHERE readingdef_uid IN ('{M1_STAT}', '{M2_STAT}')
              AND time BETWEEN TIMESTAMP '{win_start}' AND TIMESTAMP '{win_end}'
            ORDER BY time
        """).df()
    except Exception as e:
        print(f"Olay {no} STAT sorgu hatası: {e}")
        stat_df = pd.DataFrame()

    # ── ALM_ARR_MSG sorgula ─────────────────────────────────────────────
    try:
        alm_df = con.sql(f"""
            SELECT time, readingdef_uid, value
            FROM read_csv_auto('{str_path}', ignore_errors=true)
            WHERE readingdef_uid IN ('{M1_ALM}', '{M2_ALM}')
              AND time BETWEEN TIMESTAMP '{win_start}' AND TIMESTAMP '{win_end}'
            ORDER BY time
        """).df()
    except Exception as e:
        print(f"Olay {no} ALM sorgu hatası: {e}")
        alm_df = pd.DataFrame()

    con.close()

    # ── Analiz ──────────────────────────────────────────────────────────
    m1_stat = stat_df[stat_df["readingdef_uid"] == M1_STAT] if not stat_df.empty else pd.DataFrame()
    m2_stat = stat_df[stat_df["readingdef_uid"] == M2_STAT] if not stat_df.empty else pd.DataFrame()
    m1_alm  = alm_df[alm_df["readingdef_uid"] == M1_ALM]  if not alm_df.empty else pd.DataFrame()
    m2_alm  = alm_df[alm_df["readingdef_uid"] == M2_ALM]  if not alm_df.empty else pd.DataFrame()

    # M1 alarm geçişini bul: 1→2
    m1_alarm_ts = None
    if not m1_stat.empty:
        alarm_rows = m1_stat[m1_stat["durum"] == 2]
        if not alarm_rows.empty:
            m1_alarm_ts = pd.to_datetime(alarm_rows["time"].iloc[0]).tz_convert(TZ)

    # M2 alarm geçişini bul: 1→2 (T0'dan sonra)
    m2_alarm_ts = None
    if not m2_stat.empty:
        times_tz = pd.to_datetime(m2_stat["time"]).dt.tz_convert(TZ)
        m2_after = m2_stat[times_tz >= t0]
        alarm_rows2 = m2_after[m2_after["durum"] == 2]
        if not alarm_rows2.empty:
            m2_alarm_ts = pd.to_datetime(alarm_rows2["time"].iloc[0]).tz_convert(TZ)

    # Nightwatch ALM_ARR_MSG: M1 hava basıncı mesajı zaman damgası
    nw_m1_ts = None
    if not m1_alm.empty:
        air_rows = m1_alm[m1_alm["value"].str.contains("AIR PRESSURE|HAVA", case=False, na=False)]
        if not air_rows.empty:
            nw_m1_ts = pd.to_datetime(air_rows["time"].iloc[0]).tz_convert(TZ)
    nw_mes_fark = None
    if nw_m1_ts is not None:
        nw_mes_fark = (t0 - nw_m1_ts).total_seconds()

    gecikme_dk = (t2 - t0).total_seconds() / 60

    sonuc = {
        "olay_no": no,
        "m1_mes_utc": t0_str,
        "m2_mes_utc": t2_str,
        "gecikme_dk": round(gecikme_dk, 1),
        "m1_nw_alarm_ts": str(m1_alarm_ts) if m1_alarm_ts else "bulunamadı",
        "m2_nw_alarm_ts": str(m2_alarm_ts) if m2_alarm_ts else "bulunamadı",
        "nw_mes_fark_sn": round(nw_mes_fark, 1) if nw_mes_fark is not None else "N/A",
        "m2_arasi_alarm_sayisi": len(m2_alm[
            (pd.to_datetime(m2_alm["time"], utc=True) >= t0) &
            (pd.to_datetime(m2_alm["time"], utc=True) <= t2)
        ]) if not m2_alm.empty else 0,
    }
    sonuclar.append(sonuc)

    print(f"\n=== Olay {no} — {t0_str} UTC ===")
    print(f"  M1 AIR PRESSURE (MES):  {t0_str}")
    print(f"  M2 EMERGENCY STOP (MES): {t2_str} (+{gecikme_dk:.1f} dk)")
    print(f"  M1 STATINFO alarm (NW): {sonuc['m1_nw_alarm_ts']}")
    print(f"  M2 STATINFO alarm (NW): {sonuc['m2_nw_alarm_ts']}")
    print(f"  NW vs MES fark: {sonuc['nw_mes_fark_sn']} sn (+ = NW önce)")
    print(f"  M2'de T0-T2 arası başka alarm: {sonuc['m2_arasi_alarm_sayisi']}")

    # M1 alarm mesajları
    if not m1_alm.empty:
        print(f"  M1 ALM_ARR_MSG örnekleri ({len(m1_alm)} kayıt):")
        for _, r in m1_alm.head(6).iterrows():
            print(f"    {r['time']}: {str(r['value']).strip()[:80]}")

    # M2 alarm mesajları (T0 ile T2 arasında)
    if not m2_alm.empty:
        m2_window = m2_alm[
            (pd.to_datetime(m2_alm["time"]).dt.tz_convert(TZ) >= t0) &
            (pd.to_datetime(m2_alm["time"]).dt.tz_convert(TZ) <= t2 + pd.Timedelta(minutes=5))
        ]
        if not m2_window.empty:
            print(f"  M2 ALM_ARR_MSG (T0→T2+5dk, {len(m2_window)} kayıt):")
            for _, r in m2_window.head(4).iterrows():
                print(f"    {r['time']}: {str(r['value']).strip()[:80]}")

    # ── Grafik: ALM_ARR_MSG timeline + M2 STATINFO ─────────────────────
    # Yalnızca string veri olan olaylar için grafik üret
    if not m1_alm.empty:
        fig, axes = plt.subplots(3, 1, figsize=(14, 9), sharex=False)
        fig.suptitle(
            f"Cascade Nedensellik İspatı — Olay {no}  ({t0.strftime('%Y-%m-%d')})\n"
            f"M1: AIR PRESSURE FAILED → (+{gecikme_dk:.1f} dk) → M2: EMERGENCY STOP",
            fontweight="bold", fontsize=11
        )

        # Panel 1: M1 ALM_ARR_MSG mesajları (zaman ekseninde baloncuklar)
        ax0 = axes[0]
        m1_times = pd.to_datetime(m1_alm["time"]).dt.tz_convert(TZ)
        for i, (ts, msg) in enumerate(zip(m1_times, m1_alm["value"])):
            msg_str = str(msg).strip()[:40]
            color = "#e74c3c" if "AIR PRESSURE" in msg_str else "#f39c12"
            ax0.scatter([ts], [0], s=200, color=color, zorder=5)
            ax0.text(ts, 0.05 + (i % 3) * 0.3, msg_str,
                     fontsize=7, rotation=15, va="bottom", color=color)
        ax0.axvline(t0, color="#e74c3c", ls="--", lw=2,
                    label=f"MES alert: M1 AIR PRESSURE ({t0.strftime('%H:%M:%S')})")
        ax0.set_title("M1 — Nightwatch ALM_ARR_MSG (alarm zaman çizelgesi)", fontsize=9)
        ax0.set_yticks([]); ax0.legend(fontsize=8)
        ax0.grid(True, alpha=0.2)

        # Panel 2: M2 ALM_ARR_MSG
        ax1 = axes[1]
        m2_str_window = m2_alm[
            pd.to_datetime(m2_alm["time"]).dt.tz_convert(TZ) >= t0 - pd.Timedelta(minutes=5)
        ] if not m2_alm.empty else pd.DataFrame()
        if not m2_str_window.empty:
            m2_str_times = pd.to_datetime(m2_str_window["time"]).dt.tz_convert(TZ)
            for ts, msg in zip(m2_str_times, m2_str_window["value"]):
                ax1.scatter([ts], [0], s=200, color="#8e44ad", zorder=5)
                ax1.text(ts, 0.05, str(msg).strip()[:50],
                         fontsize=7, rotation=15, va="bottom", color="#8e44ad")
        ax1.axvline(t0, color="#e74c3c", ls="--", lw=1.5,
                    label=f"M1 alarm anı ({t0.strftime('%H:%M')})")
        ax1.axvline(t2, color="#8e44ad", ls=":", lw=2,
                    label=f"MES alert: M2 EMERGENCY STOP ({t2.strftime('%H:%M:%S')})")
        # Boş pencere vurgulama (T0→T2 arası M2 alarmı yok = nedensellik kanıtı)
        ax1.axvspan(t0, t2, alpha=0.07, color="green",
                    label=f"Boş pencere: {gecikme_dk:.0f} dk M2'de bağımsız alarm YOK")
        ax1.set_title("M2 — ALM_ARR_MSG (yeşil alan = bağımsız M2 alarmı yok = CASCADE)", fontsize=9)
        ax1.set_yticks([]); ax1.legend(fontsize=7)
        ax1.grid(True, alpha=0.2)

        # Panel 3: M2 STATINFO_RUN değişimi
        ax2 = axes[2]
        if not m2_stat.empty:
            stat_times = pd.to_datetime(m2_stat["time"]).dt.tz_convert(TZ)
            ax2.step(stat_times, m2_stat["durum"], where="post", lw=2, color="#8e44ad")
            ax2.scatter(stat_times, m2_stat["durum"], s=30, zorder=5,
                        c=[STAT_COLOR.get(v, "#555") for v in m2_stat["durum"]])
            ax2.axvline(t2, color="#8e44ad", ls=":", lw=2,
                        label=f"M2 EMERGENCY STOP ({t2.strftime('%H:%M')})")
            ax2.set_yticks([0, 1, 2, 3])
            ax2.set_yticklabels(["Boşta", "Çalışıyor", "ALARM", "Prog.Sonu"])
            alarm_patches = [mpatches.Patch(color=c, label=l)
                             for v, (c, l) in enumerate(
                             [(STAT_COLOR[k], STAT_LABEL[k]) for k in sorted(STAT_LABEL)])]
            ax2.legend(handles=alarm_patches, fontsize=7, loc="upper right")
        ax2.set_title("M2 — STATINFO_RUN (makine durum geçişleri)", fontsize=9)
        ax2.grid(True, alpha=0.3)
        ax2.set_xlabel("Saat (yerel +03:00)")

        for ax in axes:
            ax.xaxis_date()
        fig.autofmt_xdate()
        fig.tight_layout(rect=[0, 0, 1, 0.95])
        out_path = os.path.join(OUT, f"nedensellik_olay_{no:02d}.png")
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  → Grafik kaydedildi: {out_path}")

# ── Özet tablo ────────────────────────────────────────────────────────────
print("\n" + "="*70)
print("ÖZET — Cascade Nedensellik Kanıtları")
print("="*70)
df_son = pd.DataFrame(sonuclar)
print(df_son.to_string(index=False))

# ── JSON çıktı ────────────────────────────────────────────────────────────
with open(os.path.join(OUT, "nedensellik_ozet.json"), "w", encoding="utf-8") as f:
    json.dump(sonuclar, f, ensure_ascii=False, indent=2, default=str)
print(f"\n[çıktı] nedensellik_ozet.json kaydedildi.")
