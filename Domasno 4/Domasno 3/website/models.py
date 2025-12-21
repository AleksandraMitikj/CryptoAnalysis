# models.py
import sqlite3

DB_PATH = "kod_Kripto_final.db"

def get_all_coin_names():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("select distinct crypto from crypto_prices")

    """ Zemanje na iminja od lista prezemena od databaza """
    rows = cur.fetchall()
    coin_list = [row[0] for row in rows]
    conn.close()
    return coin_list
