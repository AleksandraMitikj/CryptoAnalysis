# models.py
import sqlite3
#novooooooo
import sqlite3
import os

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# PROJECT_DIR = os.path.dirname(BASE_DIR)
# DB_PATH = os.path.join(PROJECT_DIR, "kod_Kripto_final.db")

DB_PATH = "/app/kod_Kripto_final.db"

# DB_PATH = "kod_Kripto_final.db"

def get_all_coin_names():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("select distinct crypto from crypto_prices")

    """ Zemanje na iminja od lista prezemena od databaza """
    rows = cur.fetchall()
    coin_list = [row[0] for row in rows]
    conn.close()
    return coin_list
