from flask import Flask, jsonify, Response
import sqlite3
import os

#########ZA UPDATE I DOWNLOAD##########
from datetime import datetime, timedelta
import pandas as pd
import yfinance as yf
import csv
import io
# from flask import Flask, jsonify, Response - stavimo ga gore, a ako se trgne ovoj del gore izbrishi Response samo
#############################################

# # Ова е фолдерот Domasno 4/Domasno 3/data_service
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#

# Базата е во Domasno 4/Domasno 3/kod_Kripto_final.db
# DB_PATH = os.path.join(BASE_DIR, "..", "kod_Kripto_final.db")
# DB_PATH = os.path.abspath(DB_PATH)   # само за сигурно

DB_PATH = "/app/kod_Kripto_final.db"

print("DB_PATH =", DB_PATH)  # по желба, да видиш која патека користи

app = Flask(__name__)


def get_db_connection():
    """Отвора конекција кон SQLite базата."""
    return sqlite3.connect(DB_PATH)


@app.route("/api/coins", methods=["GET"])
def get_all_coins():
    """Враќа JSON листа со сите криптовалути од базата."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT crypto FROM crypto_prices")
    rows = cur.fetchall()
    conn.close()

    coins = [row[0] for row in rows]
    return jsonify({"coins": coins})


@app.route("/api/coins/<coin_name>/prices", methods=["GET"])
def get_coin_prices(coin_name):
    """
    Враќа сите редови за даден коин како JSON:
    [{date, open, high, low, close, volume}, ...]
    """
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

    data = [
        {
            "date": r[0],
            "open": r[1],
            "high": r[2],
            "low": r[3],
            "close": r[4],
            "volume": r[5],
        }
        for r in rows
    ]
    return jsonify({"coin": coin_name, "prices": data})


#########ZA UPDATE I DOWNLOAD##########
@app.route("/api/coins/<coin_name>/update", methods=["POST"])
def api_update_coin(coin_name):
    conn = get_db_connection()
    cur = conn.cursor()

    # последен датум
    cur.execute("SELECT MAX(date) FROM crypto_prices WHERE crypto = ?", (coin_name,))
    last_date = cur.fetchone()[0]

    if last_date:
        start_date = (datetime.strptime(last_date[:10], "%Y-%m-%d")
                      + timedelta(days=1)).strftime("%Y-%m-%d")
    else:
        start_date = "2015-01-01"

    end_date = datetime.now().strftime("%Y-%m-%d")
    if start_date >= end_date:
        conn.close()
        return jsonify({"updated": 0})

    # symbol
    cur.execute("SELECT symbol FROM crypto_list WHERE name = ?", (coin_name,))
    row = cur.fetchone()
    symbol = row[0] if row else None
    if not symbol:
        conn.close()
        return jsonify({"updated": 0})

    ticker = symbol.upper() + "-USD"

    df = yf.download(
        ticker,
        start=start_date,
        end=end_date,
        interval="1d",
        auto_adjust=False,
        progress=False,
    )

    if df.empty:
        conn.close()
        return jsonify({"updated": 0})

    df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
    df.reset_index(inplace=True)

    df = pd.DataFrame({
        "crypto": coin_name,
        "date": df["Date"].dt.strftime("%Y-%m-%d"),
        "open": df["Open"].astype(float),
        "high": df["High"].astype(float),
        "low": df["Low"].astype(float),
        "close": df["Close"].astype(float),
        "volume": df["Volume"].astype(float),
    })

    cur.executemany(
        """
        INSERT OR IGNORE INTO crypto_prices
        (crypto, date, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        df.to_records(index=False),
    )
    conn.commit()
    updated = cur.rowcount
    conn.close()
    return jsonify({"updated": updated})

@app.route("/api/coins/<coin_name>/download", methods=["GET"])
def api_download_coin(coin_name):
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

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["date", "open", "high", "low", "close", "volume"])
    writer.writerows(rows)

    csv_data = output.getvalue()
    output.close()

    filename = f"{coin_name}_data.csv"
    return Response(
        csv_data,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

if __name__ == "__main__":
    # локално ќе го палиме на 5001
    app.run(host="0.0.0.0", port=5001, debug=True)
