# from flask import Blueprint, render_template
#
# #cuva url za da najdemo ....
# auth = Blueprint('auth',__name__)
#
# @auth.route('/coins')
# def coins():
#     return render_template("firstCoinWiew.html")
#
# @auth.route('/contact')
# def contact():
#     return render_template("contact.html")
#
# @auth.route('/coinShow')
# def coinShow():
#     return render_template("firstCoinWiew.html")
#
# # @auth.route('/coins/<coin_name>')
# # def show_coin(coin_name):
# #     # 1. Влечи податоци од DB за coin_name
# #     # 2. Прати ги до template
# #     import sqlite3
# #     conn = sqlite3.connect("kod_Kripto_final.db")
# #     cursor = conn.cursor()
# #     # Фетч пример: SELECT * WHERE crypto=coin_name
# #     cursor.execute("SELECT date, open, high, low, close, volume FROM crypto_prices WHERE crypto=?", (coin_name,))
# #     data = cursor.fetchall()
# #     conn.close()
# #     # Формирај листа/словар
# #     # Прати до template пр. firstCoinWiew.html
# #     return render_template("firstCoinWiew.html", coin_data=data, coin_name=coin_name)
# @auth.route('/coins/<coin_name>')
# def show_coin(coin_name):
#     import sqlite3
#     conn = sqlite3.connect("kod_Kripto_final.db")
#     cursor = conn.cursor()
#     cursor.execute("SELECT date, open, high, low, close, volume FROM crypto_prices WHERE crypto=?", (coin_name,))
#     data = cursor.fetchall()
#     conn.close()
#
#     labels = [row[0] for row in data]          # datum
#     open_values = [row[1] for row in data]
#     high_values = [row[2] for row in data]
#     low_values = [row[3] for row in data]
#     close_values = [row[4] for row in data]
#     volume_values = [row[5] for row in data]
#
#     # ako imas i shortcut polinvo, isprati go (ako ne, izbrisi ja linijata)
#     coin_shortcut = coin_name.upper()
#
#     return render_template(
#         "firstCoinWiew.html",
#         coin_name=coin_name,
#         coin_shortcut=coin_shortcut,
#         labels=labels,
#         open_values=open_values,
#         high_values=high_values,
#         low_values=low_values,
#         close_values=close_values,
#         volume_values=volume_values
#     )
#

from flask import Blueprint, render_template, make_response #za da mi download

# NEW
import sqlite3
import csv
import io

#cuva url za da najdemo ....
auth = Blueprint('auth',__name__)
DB_PATH = "kod_Kripto_final.db"# NEW

@auth.route('/coins')
def coins():
    return render_template("firstCoinWiew.html")

@auth.route('/contact')
def contact():
    return render_template("contact.html")

@auth.route('/coinShow')
def coinShow():
    return render_template("firstCoinWiew.html")

# @auth.route('/coins/<coin_name>')
# def show_coin(coin_name):
#     # 1. Влечи податоци од DB за coin_name
#     # 2. Прати ги до template
#     import sqlite3
#     conn = sqlite3.connect("kod_Kripto_final.db")
#     cursor = conn.cursor()
#     # Фетч пример: SELECT * WHERE crypto=coin_name
#     cursor.execute("SELECT date, open, high, low, close, volume FROM crypto_prices WHERE crypto=?", (coin_name,))
#     data = cursor.fetchall()
#     conn.close()
#     # Формирај листа/словар
#     # Прати до template пр. firstCoinWiew.html
#     return render_template("firstCoinWiew.html", coin_data=data, coin_name=coin_name)
@auth.route('/coins/<coin_name>')
def show_coin(coin_name):
    import sqlite3
    conn = sqlite3.connect("kod_Kripto_final.db")
    cursor = conn.cursor()
    cursor.execute("SELECT date, open, high, low, close, volume FROM crypto_prices WHERE crypto=?", (coin_name,))
    data = cursor.fetchall()
    conn.close()

    labels = [row[0] for row in data]          # datum
    open_values = [row[1] for row in data]
    high_values = [row[2] for row in data]
    low_values = [row[3] for row in data]
    close_values = [row[4] for row in data]
    volume_values = [row[5] for row in data]

    # ako imas i shortcut polinvo, isprati go (ako ne, izbrisi ja linijata)
    coin_shortcut = coin_name.upper()

    return render_template(
        "firstCoinWiew.html",
        coin_name=coin_name,
        coin_shortcut=coin_shortcut,
        labels=labels,
        open_values=open_values,
        high_values=high_values,
        low_values=low_values,
        close_values=close_values,
        volume_values=volume_values
    )
@auth.route('/coins/<coin_name>/download')
def download_coin_data(coin_name):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date, open, high, low, close, volume
        FROM crypto_prices
        WHERE crypto = ?
        ORDER BY date
    """, (coin_name,))
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["date", "open", "high", "low", "close", "volume"])
    writer.writerows(rows)

    response = make_response(output.getvalue())
    output.close()

    filename = f"{coin_name}_data.csv"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"

    return response
