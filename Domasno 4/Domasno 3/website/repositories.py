# website/repositories.py
import sqlite3

# Патека до базата
DB_PATH = "kod_Kripto_final.db"


def get_db_connection():
    """Отвора нова конекција кон SQLite базата."""
    return sqlite3.connect(DB_PATH)


def get_all_coin_names():
    """Ги враќа сите различни имиња на криптовалути од табелата crypto_prices."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT crypto FROM crypto_prices")
    rows = cur.fetchall()
    conn.close()
    return [row[0] for row in rows]


def get_coin_prices(coin_name: str):
    """Ги враќа сите редови (date, open, high, low, close, volume) за една валута."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT date, open, high, low, close, volume
        FROM crypto_prices
        WHERE crypto = ?
        ORDER BY date
        """,
        (coin_name,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def get_last_price_date(coin_name: str):
    """Го враќа последниот датум за дадена валута од crypto_prices."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT MAX(date) FROM crypto_prices WHERE crypto = ?",
        (coin_name,),
    )
    last_date = cur.fetchone()[0]
    conn.close()
    return last_date


def get_symbol_for_coin(coin_name: str):
    """Го враќа симболот (BTC, ETH, ...) од табелата crypto_list за дадено име."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT symbol FROM crypto_list WHERE name = ?",
        (coin_name,),
    )
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def insert_ignore_df(df, conn):
    """Вметнува редови од DataFrame во crypto_prices, со IGNORE ако постојат."""
    cur = conn.cursor()
    data = df.to_records(index=False)
    cur.executemany(
        """
        INSERT OR IGNORE INTO crypto_prices
        (crypto, date, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        data,
    )
    conn.commit()


def get_coin_rows_for_csv(coin_name: str):
    """Ги враќа редовите за дадена валута за CSV export."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT date, open, high, low, close, volume
        FROM crypto_prices
        WHERE crypto = ?
        ORDER BY date
        """,
        (coin_name,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows
