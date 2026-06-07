# -*- coding: utf-8 -*-
"""
trex_data.py — Ortak veri yukleme modulu (tum analiz scriptleri bunu kullanir)

NEDEN GEREKLI (kesfedilen 2 kritik tuzak):
  1) ENCODING: trex_mes_reading_def / unit / workorder / alert dosyalari UTF-8 DEGIL,
     Windows-1254 (cp1254) kodlu (Turkce karakterler: Duruş, İş Bekliyor...).
     'ignore_errors=true' ile okuyan herkes SATIR KAYBEDER (orn. duruslarin %56'si
     'sebepsiz' gorunur). Cozum: Turkce iceren tablolari pandas + cp1254 ile okumak.
  2) SAAT DILIMI: alert tablosu UTC(+00), stoppage/oee tablolari YEREL(+03).
     DuckDB hepsini TIMESTAMPTZ olarak tutar; ayni 'an' uzerinden karsilastirma dogru.
     Gun bazli grupta YEREL tarih kullan (CAST ... AS DATE, +03 ofsetiyle).
"""
import os
import duckdb
import pandas as pd

# Veri seti yolu: TREX_DATA ortam degiskeni ile override edilebilir
DATA = os.environ.get("TREX_DATA", r"D:\hackathon_v1\uludag_hackathon_dataset")

# Turkce metin iceren / encoding riskli tablolar -> pandas cp1254 (satir kaybi yok)
_CP1254_TABLES = {
    "reading_def":            "trex_mes_reading_def.csv",
    "unit":                   "trex_mes_unit.csv",
    "stoppage_def":           "trex_mes_stoppage_def.csv",
    "workorder":              "trex_mes_workorder.csv",
    "alert":                  "trex_mes_alert.csv",
    "nightwatch_reading_def": "trex_nightwatch_reading_def.csv",
    "nightwatch_unit":        "trex_nightwatch_unit.csv",
}

# Sayisal/ASCII tablolar -> DuckDB native (hizli). ignore_errors KULLANMA (sessiz kayip).
_DUCK_TABLES = {
    "stoppage_slice": "trex_mes_stoppage_slice.csv",
    "counter_slice":  "trex_mes_counter_slice.csv",
    "oee_summary":    "trex_mes_oee_summary.csv",
    "status":         "trex_mes_status.csv",
    "device":         "trex_mes_device.csv",
}

# Makine UID'leri (kolay erisim)
MAKINE = {
    "Makine 1":  "3a1d1435-0bb7-86db-9c63-ca5b1272cbf3",
    "Makine 2":  "3a1d1435-0afb-41a7-2d12-5eb77c185258",
    "Makine 3":  "3a1d8054-94bd-747d-0e30-05d4ca302199",
    "Makine 5":  "3a1debd9-412d-74b3-b3f9-832a50f89a94",
    "Makine 7":  "3a1d144a-0d22-ba9f-884c-18b40551ebd0",
    "Makine 8":  "3a1d144a-0eb8-8b07-8466-41f170d828de",
    "Makine 9":  "3a1d1435-0a17-9903-5c19-3d0f521b78ee",
    "Makine 10": "3a1debf8-841b-af4f-b67c-4aab557e9668",
    "TurboCut 400": "3a1bd958-3763-b086-5e4a-1a4d1755b0e9",
}


def connect(verbose=True):
    """Tum tablolari dogru sekilde yuklenmis bir DuckDB baglantisi dondurur."""
    con = duckdb.connect()
    # Pandas (cp1254) ile Turkce tablolar
    for name, fn in _CP1254_TABLES.items():
        df = pd.read_csv(os.path.join(DATA, fn), encoding="cp1254", dtype=str)
        con.register(f"_{name}_df", df)
        if name == "alert":
            # zaman sutunlarini TIMESTAMPTZ'e cevir (pandas str olarak yukluyor)
            con.execute("""CREATE VIEW alert AS
                SELECT * REPLACE (
                    CAST(started_on AS TIMESTAMPTZ) AS started_on,
                    CAST(ended_on   AS TIMESTAMPTZ) AS ended_on
                ) FROM _alert_df""")
        else:
            con.execute(f"CREATE VIEW {name} AS SELECT * FROM _{name}_df")
        if verbose:
            print(f"  [cp1254] {name:22s} {len(df):>7,} satir")
    # DuckDB native ile sayisal tablolar
    for name, fn in _DUCK_TABLES.items():
        path = os.path.join(DATA, fn).replace("\\", "/")
        con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_csv_auto('{path}')")
        if verbose:
            n = con.sql(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            print(f"  [duckdb ] {name:22s} {n:>7,} satir")
    return con


def nightwatch_window(con, unit_uid, start_utc, end_utc):
    """nightwatch_data'dan SADECE belirli pencere/makine icin veri ceker (full-scan YOK).
    19 parcali CSV'yi glob ile okur. start/end ISO string (UTC)."""
    nd_glob = os.path.join(DATA, "trex_nightwatch_data_*.csv").replace("\\", "/")
    # nightwatch_unit.id -> reading_def.unit_id eslemesi gerekiyor
    return con.sql(f"""
        SELECT nd.time, nd.value, nrd.readingdef_name, nrd.display_name
        FROM read_csv_auto('{nd_glob}', ignore_errors=true) nd
        JOIN nightwatch_reading_def nrd ON nrd.readingdef_uid = nd.readingdef_uid
        JOIN nightwatch_unit nu ON CAST(nu.id AS VARCHAR) = CAST(nrd.unit_id AS VARCHAR)
        WHERE nu.unit_uid = '{unit_uid}'
          AND nd.time BETWEEN TIMESTAMP '{start_utc}' AND TIMESTAMP '{end_utc}'
        ORDER BY nd.time
    """).df()


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("trex_data yukleme testi:")
    con = connect()
    print("\nOK. Ornek: duruş sebepleri (Turkce dogru mu?)")
    print(con.sql("""
        SELECT name, display_text, signal_type, signal_category
        FROM reading_def WHERE signal_type='STOP' LIMIT 6
    """).df().to_string(index=False))
