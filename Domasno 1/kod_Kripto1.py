import yfinance as yf
import sqlite3
import pandas as pd
import requests
from datetime import datetime, timedelta
from concurrent.futures import ProcessPoolExecutor, as_completed


# =============================
# KONFIGURACIJA
# =============================

DB_PATH = "kod_Kripto_final.db"                     # SQLite fajl vo koj ke se zapisuva
START_DATE = "2015-01-01"                           # poceten datum
END_DATE = datetime.now().strftime("%Y-%m-%d")      # Kraen datum
LIMIT = 1500                                        # broj na kriptovaluti
REALLIMIT = 1000                                    # broj na kriptovaluti od interes

# Od coingecko gi citame kripto valutite
API_KEY = "CG-C7ycxeRJZV764RSFsdzB75ke"
HEADERS = {"accept": "application/json", "x-cg-demo-api-key": API_KEY} # za DEMO API_KEY


# ===================================
# Prezemi ja listatata na kriptovalutite - filter1
# ===================================

def load_top_cryptos(limit=1000):

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Kreirame tabela ako ne postoi
    cur.execute("""
        CREATE TABLE IF NOT EXISTS crypto_list (
            name TEXT PRIMARY KEY,
            symbol TEXT
        )
    """)

    url = f"https://api.coingecko.com/api/v3/coins/markets"
    params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 250, "page": 1}
    response = requests.get(url, params=params)
    data = response.json()

    cryptos = {}
    x = limit//251 + 2
    for page in range(1, x):  # 4 × 250 = 1000
        params["page"] = page
        try:
            response = requests.get(url, headers=HEADERS, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            print(f"️ Greška pri prezemanje na stranata {page}: {e}")
            continue

        # Od listata pravime parovi {crypto}-USD zatoa sto yfinance taka gi cuva podatocite
        for coin in data:
            symbol = coin["symbol"].upper()
            name = coin["id"]
            ticker = f"{symbol}-USD"
            cryptos[name] = ticker
            try:
                cur.execute("""
                    INSERT OR IGNORE INTO crypto_list (name, symbol)
                    VALUES (?, ?)
                """, (name, symbol))
            except Exception as e:
                print(f"Greška pri upisu {name}: {e}")

    conn.commit()
    conn.close()

    return cryptos

# =============================
# KREIRAJ TABELA (ako ne postoi)
# =============================
def init_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crypto_prices (
            crypto TEXT,
            date TEXT,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL,
            PRIMARY KEY (crypto, date)
        );
    """)
    conn.commit()
    conn.close()

# filter 3
def insert_ignore(df, conn):
    cursor = conn.cursor()
    data = df.to_records(index=False)
    cursor.executemany("""
        INSERT OR IGNORE INTO crypto_prices
        (crypto, date, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()

# filter 3
def download_one_crypto(name, symbol, start_date, end_date):

#    print(f"{name} ({symbol}) od {start_date} do {end_date}")

    df = yf.download(symbol, start=start_date, end=end_date, interval="1d", auto_adjust=False, progress=False)

    if df.empty:
#        print(f" Nema podatoci za {name}")
        return None

    df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    df.reset_index(inplace=True)

    df = pd.DataFrame({
        "crypto": name,
        "date": df["Date"].dt.strftime("%Y-%m-%d"),
        "open": df["Open"].astype(float),
        "high": df["High"].astype(float),
        "low": df["Low"].astype(float),
        "close": df["Close"].astype(float),
        "volume": df["Volume"].astype(float),
    })
    return df

# ================================
# PREZEMI GI I SNIMI GI PODATOCITE - filter2
# ================================
def fetch_and_store(cryptos):
    conn = sqlite3.connect(DB_PATH)

    tasks = []
    results = []
    br = 0

    with ProcessPoolExecutor(max_workers=6) as executor:
        for name, symbol in cryptos.items():

            # pronajdi posleden datum
            last_date = conn.execute(
                "SELECT MAX(date) FROM crypto_prices WHERE crypto = ?", (name,)
            ).fetchone()[0]

            if isinstance(last_date, bytes):
                start_date = START_DATE
            else:
                if last_date:
                    start_date = (datetime.strptime(last_date[:10], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
                else:
                    start_date = START_DATE

            if start_date >= END_DATE:
#                print(f"Nema novi podatoci za {name}")
                continue

            future = executor.submit(download_one_crypto, name, symbol, start_date, END_DATE)
            tasks.append(future)


        for future in as_completed(tasks):
            df = future.result()
            if df is not None:
                insert_ignore(df, conn)
#               print(f" Zapishani se {len(df)} redovi za {df['crypto'][0]}")
                br += 1
                if br >= REALLIMIT:
                    break

    conn.close()


# =============================
# MAIN
# =============================
if __name__ == "__main__":

    start_time=datetime.now()
    init_db(DB_PATH)
    print("Včituvam lista na top kriptovaluti...")
    CRYPTOS = load_top_cryptos(LIMIT)
    print(f"Včitani {len(CRYPTOS)} kriptovaluti.")
    fetch_and_store(CRYPTOS)
    print("\n Kraj — podatocite se sočuvani vo", DB_PATH)
    et = datetime.now()-start_time
    print(f"Zavrseno za {et}")
