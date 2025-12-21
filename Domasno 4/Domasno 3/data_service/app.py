from flask import Flask, jsonify
import sqlite3
import os

# Ова е фолдерот Domasno 4/Domasno 3/data_service
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Базата е во Domasno 4/Domasno 3/kod_Kripto_final.db
DB_PATH = os.path.join(BASE_DIR, "..", "kod_Kripto_final.db")
DB_PATH = os.path.abspath(DB_PATH)   # само за сигурно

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


if __name__ == "__main__":
    # локално ќе го палиме на 5001
    app.run(host="0.0.0.0", port=5001, debug=True)
