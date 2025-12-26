# # website/repositories.py
# ##################### MOMENTALNO NISTO NE SE KORISTI OD TUJA zatoj sto sve e prebaceno u data_services
# import sqlite3
#
# #novooooooooo
# import os
#
# # BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # .../website
# # PROJECT_DIR = os.path.dirname(BASE_DIR)                 # .../Domasno 3
# # DB_PATH = os.path.join(PROJECT_DIR, "kod_Kripto_final.db")
#
# DB_PATH = "/app/kod_Kripto_final.db"
#
# #novooooooooo
#
# # # Pateka do bazata
# # DB_PATH = "kod_Kripto_final.db"
# #
# #
# # def get_db_connection():
# #     """Otvara nova konekcija kon SQLite bazata."""
# #     return sqlite3.connect(DB_PATH)
#
# def get_db_connection():
#     """Otvara nova konekcija kon SQLite bazata."""
#     return sqlite3.connect(DB_PATH)
#
# def get_all_coin_names():
#     """gi vrakja site razlicni iminja na kriptovaluti crypto_prices."""
#     conn = get_db_connection()
#     cur = conn.cursor()
#     cur.execute("SELECT DISTINCT crypto FROM crypto_prices")
#     rows = cur.fetchall()
#     conn.close()
#     return [row[0] for row in rows]
#
#
# def get_coin_prices(coin_name: str):
#     """gi vrakja site redovi  (date, open, high, low, close, volume) za edna valuta."""
#     conn = get_db_connection()
#     cur = conn.cursor()
#     cur.execute(
#         """
#         SELECT date, open, high, low, close, volume
#         FROM crypto_prices
#         WHERE crypto = ?
#         ORDER BY date
#         """,
#         (coin_name,),
#     )
#     rows = cur.fetchall()
#     conn.close()
#     return rows
#
#
# def get_last_price_date(coin_name: str):
#     """go vrakja posledniot datum za dadena valuta od  crypto_prices."""
#     conn = get_db_connection()
#     cur = conn.cursor()
#     cur.execute(
#         "SELECT MAX(date) FROM crypto_prices WHERE crypto = ?",
#         (coin_name,),
#     )
#     last_date = cur.fetchone()[0]
#     conn.close()
#     return last_date
#
#
# def get_symbol_for_coin(coin_name: str):
#     """go vrakja simbolot (BTC, ETH, ...)od tabelata crypto_list za dadeno ime."""
#     conn = get_db_connection()
#     cur = conn.cursor()
#     cur.execute(
#         "SELECT symbol FROM crypto_list WHERE name = ?",
#         (coin_name,),
#     )
#     row = cur.fetchone()
#     conn.close()
#     return row[0] if row else None
#
#
# def insert_ignore_df(df, conn):
#     """vmetnuva redovi od  DataFrame vo crypto_prices, so  IGNORE ako postojat."""
#     cur = conn.cursor()
#     data = df.to_records(index=False)
#     cur.executemany(
#         """
#         INSERT OR IGNORE INTO crypto_prices
#         (crypto, date, open, high, low, close, volume)
#         VALUES (?, ?, ?, ?, ?, ?, ?)
#         """,
#         data,
#     )
#     conn.commit()
#
#
# def get_coin_rows_for_csv(coin_name: str):
#     """gi vrakja redovite za dadena valuta za CSV export."""
#     conn = get_db_connection()
#     cur = conn.cursor()
#     cur.execute(
#         """
#         SELECT date, open, high, low, close, volume
#         FROM crypto_prices
#         WHERE crypto = ?
#         ORDER BY date
#         """,
#         (coin_name,),
#     )
#     rows = cur.fetchall()
#     conn.close()
#     return rows
