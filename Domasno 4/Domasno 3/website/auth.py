from flask import Blueprint, render_template, make_response, redirect, url_for,request
import sqlite3
import csv
import io
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
import pandas_ta as ta
import os

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error, r2_score


# cuva url za da najdemo ....
auth = Blueprint('auth', __name__)
DB_PATH = "kod_Kripto_final.db"

#dodadeno za ltsm
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # .../Domasno 3/website
PROJECT_DIR = os.path.dirname(BASE_DIR)                # .../Domasno 3


@auth.route('/coins')
def coins():
    return render_template("firstCoinWiew.html")

@auth.route('/contact')
def contact():
    return render_template("contact.html")

@auth.route('/coinShow')
def coinShow():
    return render_template("firstCoinWiew.html")


# # @auth.route('/coins/<coin_name>')
# # def show_coin(coin_name):
# #     conn = sqlite3.connect(DB_PATH)
# #     cursor = conn.cursor()
# #     cursor.execute("""
# #         SELECT date, open, high, low, close, volume
# #         FROM crypto_prices
# #         WHERE crypto = ?
# #         ORDER BY date
# #     """, (coin_name,))
# #     data = cursor.fetchall()
# #     conn.close()
# #
# #     labels = [row[0] for row in data]          # datum
# #     open_values = [row[1] for row in data]
# #     high_values = [row[2] for row in data]
# #     low_values = [row[3] for row in data]
# #     close_values = [row[4] for row in data]
# #     volume_values = [row[5] for row in data]
# #
# #     coin_shortcut = coin_name.upper()
# #
# #     return render_template(
# #         "firstCoinWiew.html",
# #         coin_name=coin_name,
# #         coin_shortcut=coin_shortcut,
# #         labels=labels,
# #         open_values=open_values,
# #         high_values=high_values,
# #         low_values=low_values,
# #         close_values=close_values,
# #         volume_values=volume_values
# #     )
#
#
# @auth.route('/coins/<coin_name>/download')
# def download_coin_data(coin_name):
#     conn = sqlite3.connect(DB_PATH)
#     cursor = conn.cursor()
#     cursor.execute("""
#         SELECT date, open, high, low, close, volume
#         FROM crypto_prices
#         WHERE crypto = ?
#         ORDER BY date
#     """, (coin_name,))
#     rows = cursor.fetchall()
#     conn.close()
#
#     output = io.StringIO()
#     writer = csv.writer(output)
#     writer.writerow(["date", "open", "high", "low", "close", "volume"])
#     writer.writerows(rows)
#
#     response = make_response(output.getvalue())
#     output.close()
#
#     filename = f"{coin_name}_data.csv"
#     response.headers["Content-Disposition"] = f"attachment; filename={filename}"
#     response.headers["Content-Type"] = "text/csv; charset=utf-8"
#
#     return response
#
#
# # -----------------------------
# # POMOSNA FUNKCIJA ZA INSERT
# # -----------------------------
# def insert_ignore_df(df, conn):
#     cur = conn.cursor()
#     data = df.to_records(index=False)
#     cur.executemany("""
#         INSERT OR IGNORE INTO crypto_prices
#         (crypto, date, open, high, low, close, volume)
#         VALUES (?, ?, ?, ?, ?, ?, ?)
#     """, data)
#     conn.commit()
#
#
# # -----------------------------
# # UPDATE ROUTE ZA EDNU VALUTU
# # -----------------------------
# @auth.route('/coins/<coin_name>/update')
# def update_coin_data(coin_name):
#     conn = sqlite3.connect(DB_PATH)
#     cur = conn.cursor()
#
#     cur.execute("SELECT MAX(date) FROM crypto_prices WHERE crypto = ?", (coin_name,))
#     last_date = cur.fetchone()[0]
#
#     if last_date:
#         start_date = (datetime.strptime(last_date[:10], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
#     else:
#         start_date = "2015-01-01"
#
#     end_date = datetime.now().strftime("%Y-%m-%d")
#
#     if start_date >= end_date:
#         conn.close()
#         return redirect(url_for('auth.show_coin', coin_name=coin_name))
#
#
#     cur.execute("SELECT symbol FROM crypto_list WHERE name = ?", (coin_name,))
#     row = cur.fetchone()
#     if not row:
#         conn.close()
#         return redirect(url_for('auth.show_coin', coin_name=coin_name))
#
#     symbol = row[0].upper() + "-USD"
#
#     df = yf.download(
#         symbol,
#         start=start_date,
#         end=end_date,
#         interval="1d",
#         auto_adjust=False,
#         progress=False
#     )
#
#     if not df.empty:
#         df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
#         df.reset_index(inplace=True)
#
#         df = pd.DataFrame({
#             "crypto": coin_name,
#             "date": df["Date"].dt.strftime("%Y-%m-%d"),
#             "open": df["Open"].astype(float),
#             "high": df["High"].astype(float),
#             "low": df["Low"].astype(float),
#             "close": df["Close"].astype(float),
#             "volume": df["Volume"].astype(float),
#         })
#
#         insert_ignore_df(df, conn)
#
#     conn.close()
#     return redirect(url_for('auth.show_coin', coin_name=coin_name))
#
# # -----------------------------
# # FUNKCIJA ZA GRAFICI ANALIZA 2
# # -----------------------------
# @auth.route('/coins/<coin_name>')
# def show_coin(coin_name):
#     conn = sqlite3.connect(DB_PATH)
#     cursor = conn.cursor()
#     cursor.execute("""
#         SELECT date, open, high, low, close, volume
#         FROM crypto_prices
#         WHERE crypto = ?
#         ORDER BY date
#     """, (coin_name,))
#     rows = cursor.fetchall()
#     conn.close()
#
#     # ---- listi za prvi 5 grafici ----
#     labels = [row[0] for row in rows]
#     open_values = [row[1] for row in rows]
#     high_values = [row[2] for row in rows]
#     low_values = [row[3] for row in rows]
#     close_values = [row[4] for row in rows]
#     volume_values = [row[5] for row in rows]
#
#     df = pd.DataFrame(rows, columns=["date","open","high","low","close","volume"])
#     df["date"] = pd.to_datetime(df["date"])
#
#     # ===== 5 Oscilatori  =====
#     df["RSI"] = ta.rsi(df["close"], length=14)
#     macd = ta.macd(df["close"], fast=12, slow=26, signal=9)
#     df["MACD"] = macd["MACD_12_26_9"]
#     stoch = ta.stoch(df["high"], df["low"], df["close"])
#     df["STOCH_K"] = stoch["STOCHk_14_3_3"]
#     adx = ta.adx(df["high"], df["low"], df["close"])
#     df["ADX"] = adx["ADX_14"]
#     df["CCI"] = ta.cci(df["high"], df["low"], df["close"], length=20)
#
#     # ===== AVERAGES 5  =====
#     df["SMA_20"] = ta.sma(df["close"], length=20)
#     df["EMA_20"] = ta.ema(df["close"], length=20)
#     df["WMA_20"] = ta.wma(df["close"], length=20)
#
#
#     bb = ta.bbands(df["close"], length=20, std=2)
#
#
#     df["BB_LOWER"] = bb.iloc[:, 0]
#     # df["BB_MIDDLE"] = bb.iloc[:, 1]
#     df["BB_UPPER"] = bb.iloc[:, 2]
#
#     df["VMA_20"] = ta.sma(df["volume"], length=20)
#
#     # ===== BUY/SELL/HOLD сигнал =====
#
#     # def signal_row(row):
#     #     if row["RSI"] < 30 and row["MACD"] > 0:
#     #         return "BUY"
#     #     elif row["RSI"] > 70 and row["MACD"] < 0:
#     #         return "SELL"
#     #     else:
#     #         return "HOLD"
#
#     # def signal_row(row):
#     #     if row["RSI"] < 35:
#     #         return "BUY"
#     #     elif row["RSI"] > 65:
#     #         return "SELL"
#     #     else:
#     #         return "HOLD"
#
#     def signal_row(row):
#         if row["close"] > row["SMA_20"]:  # nad prosek = BUY
#             return "BUY"
#         elif row["close"] < row["SMA_20"]:  # pod prosek = SELL
#             return "SELL"
#         else:
#             return "HOLD"
#
#     df["signal"] = df.apply(signal_row, axis=1)
#
#     # ----- listi za novi indikatori -----
#     rsi_values = df["RSI"].tolist()
#     macd_values = df["MACD"].tolist()
#     stoch_values = df["STOCH_K"].tolist()
#     adx_values = df["ADX"].tolist()
#     cci_values = df["CCI"].tolist()
#
#     sma_values = df["SMA_20"].tolist()
#     ema_values = df["EMA_20"].tolist()
#     wma_values = df["WMA_20"].tolist()
#     bb_upper = df["BB_UPPER"].tolist()
#     bb_lower = df["BB_LOWER"].tolist()
#     vma_values = df["VMA_20"].tolist()
#     signal_values = df["signal"].tolist()
#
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
#         volume_values=volume_values,
#         rsi_values=rsi_values,
#         macd_values=macd_values,
#         stoch_values=stoch_values,
#         adx_values=adx_values,
#         cci_values=cci_values,
#         sma_values=sma_values,
#         ema_values=ema_values,
#         wma_values=wma_values,
#         bb_upper=bb_upper,
#         bb_lower=bb_lower,
#         vma_values=vma_values,
#         signal_values=signal_values
#     )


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


def insert_ignore_df(df, conn):
    cur = conn.cursor()
    data = df.to_records(index=False)
    cur.executemany("""
        INSERT OR IGNORE INTO crypto_prices
        (crypto, date, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()


@auth.route('/coins/<coin_name>/update')
def update_coin_data(coin_name):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT MAX(date) FROM crypto_prices WHERE crypto = ?", (coin_name,))
    last_date = cur.fetchone()[0]

    if last_date:
        start_date = (datetime.strptime(last_date[:10], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    else:
        start_date = "2015-01-01"

    end_date = datetime.now().strftime("%Y-%m-%d")

    if start_date >= end_date:
        conn.close()
        return redirect(url_for('auth.show_coin', coin_name=coin_name))

    cur.execute("SELECT symbol FROM crypto_list WHERE name = ?", (coin_name,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return redirect(url_for('auth.show_coin', coin_name=coin_name))

    symbol = row[0].upper() + "-USD"

    df = yf.download(
        symbol,
        start=start_date,
        end=end_date,
        interval="1d",
        auto_adjust=False,
        progress=False
    )

    if not df.empty:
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

        insert_ignore_df(df, conn)

    conn.close()
    return redirect(url_for('auth.show_coin', coin_name=coin_name))

# so den i mesec filter za istite

@auth.route('/coins/<coin_name>')
def show_coin(coin_name):
    predict = request.args.get('predict') == '1'

    # modul : all, date, month, year
    mode = request.args.get("mode", "all")
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    day = request.args.get("day", type=int)

    # citanje celosna data sto e dostupna u bazu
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

    df = pd.DataFrame(rows, columns=["date", "open", "high", "low", "close", "volume"])
    df["date"] = pd.to_datetime(df["date"])

    if df.empty:
        coin_shortcut = coin_name.upper()
        return render_template(
            "firstCoinWiew.html",
            coin_name=coin_name,
            coin_shortcut=coin_shortcut,
            labels=[], open_values=[], high_values=[], low_values=[],
            close_values=[], volume_values=[],
            rsi_values=[], macd_values=[], stoch_values=[],
            adx_values=[], cci_values=[],
            sma_values=[], ema_values=[], wma_values=[],
            bb_upper=[], bb_lower=[], vma_values=[],
            signal_values=[],
            mode=mode, year=year, month=month, day=day
        )

    # presmetuvanje na svite indikatori/ oscilatori i mooving averages
    df["RSI"] = ta.rsi(df["close"], length=14)

    macd_df = ta.macd(df["close"], fast=12, slow=26, signal=9)
    if macd_df is not None:
        first_macd_col = macd_df.columns[0]
        df["MACD"] = macd_df[first_macd_col]
    else:
        df["MACD"] = pd.NA

    stoch_df = ta.stoch(df["high"], df["low"], df["close"])
    if stoch_df is not None:
        first_stoch_col = stoch_df.columns[0]
        df["STOCH_K"] = stoch_df[first_stoch_col]
    else:
        df["STOCH_K"] = pd.NA

    adx_df = ta.adx(df["high"], df["low"], df["close"])
    if adx_df is not None:
        first_adx_col = adx_df.columns[0]
        df["ADX"] = adx_df[first_adx_col]
    else:
        df["ADX"] = pd.NA

    df["CCI"] = ta.cci(df["high"], df["low"], df["close"], length=20)

    df["SMA_20"] = ta.sma(df["close"], length=20)
    df["EMA_20"] = ta.ema(df["close"], length=20)
    df["WMA_20"] = ta.wma(df["close"], length=20)

    bb = ta.bbands(df["close"], length=20, std=2)
    df["BB_LOWER"] = bb.iloc[:, 0]
    df["BB_UPPER"] = bb.iloc[:, 2]

    df["VMA_20"] = ta.sma(df["volume"], length=20)

    # presmetuvanje na signal za sell/buy/hold
    def signal_row(row):
        if row["close"] > row["SMA_20"]:
            return "BUY"
        elif row["close"] < row["SMA_20"]:
            return "SELL"
        else:
            return "HOLD"

    df["signal"] = df.apply(signal_row, axis=1)

    # filtriranje spored vreme i prikaz na isti na samu stranu (firstCoinWiew.html)
    if mode == "date" and year and month and day:
        df = df[
            (df["date"].dt.year == year) &
            (df["date"].dt.month == month) &
            (df["date"].dt.day == day)
        ]
    elif mode == "month" and year and month:
        df = df[
            (df["date"].dt.year == year) &
            (df["date"].dt.month == month)
        ]
    elif mode == "year" and year:
        df = df[df["date"].dt.year == year]
    # "all" bez filtriranje

    if df.empty:
        # u slucaj da nema podatoci za odreden dn, mesec, godinu
        coin_shortcut = coin_name.upper()
        return render_template(
            "firstCoinWiew.html",
            coin_name=coin_name,
            coin_shortcut=coin_shortcut,
            labels=[], open_values=[], high_values=[], low_values=[],
            close_values=[], volume_values=[],
            rsi_values=[], macd_values=[], stoch_values=[],
            adx_values=[], cci_values=[],
            sma_values=[], ema_values=[], wma_values=[],
            bb_upper=[], bb_lower=[], vma_values=[],
            signal_values=[],
            mode=mode, year=year, month=month, day=day
        )

    #print("MODE:", mode, "YMD:", year, month, day, "ROWS AFTER FILTER:", len(df))

    # 4) konverzija u liste (iscisti NA za JSON)
    def series_to_list_clean(s):
        return [None if pd.isna(x) else float(x) for x in s]

    labels        = df["date"].dt.strftime("%Y-%m-%d").tolist()
    open_values   = df["open"].tolist()
    high_values   = df["high"].tolist()
    low_values    = df["low"].tolist()
    close_values  = df["close"].tolist()
    volume_values = df["volume"].tolist()

    rsi_values   = series_to_list_clean(df["RSI"])
    macd_values  = series_to_list_clean(df["MACD"])
    stoch_values = series_to_list_clean(df["STOCH_K"])
    adx_values   = series_to_list_clean(df["ADX"])
    cci_values   = series_to_list_clean(df["CCI"])

    sma_values   = series_to_list_clean(df["SMA_20"])
    ema_values   = series_to_list_clean(df["EMA_20"])
    wma_values   = series_to_list_clean(df["WMA_20"])
    bb_upper     = series_to_list_clean(df["BB_UPPER"])
    bb_lower     = series_to_list_clean(df["BB_LOWER"])
    vma_values   = series_to_list_clean(df["VMA_20"])

    signal_values = [x if x is not None else "" for x in df["signal"]]

    if len(labels) == 1:
        labels = [labels[0], labels[0]]
        open_values = [open_values[0], open_values[0]]
        high_values = [high_values[0], high_values[0]]
        low_values = [low_values[0], low_values[0]]
        close_values = [close_values[0], close_values[0]]
        volume_values = [volume_values[0], volume_values[0]]
        rsi_values = [rsi_values[0], rsi_values[0]]
        macd_values = [macd_values[0], macd_values[0]]
        stoch_values = [stoch_values[0], stoch_values[0]]
        adx_values = [adx_values[0], adx_values[0]]
        cci_values = [cci_values[0], cci_values[0]]
        sma_values = [sma_values[0], sma_values[0]]
        ema_values = [ema_values[0], ema_values[0]]
        wma_values = [wma_values[0], wma_values[0]]
        bb_upper = [bb_upper[0], bb_upper[0]]
        bb_lower = [bb_lower[0], bb_lower[0]]
        vma_values = [vma_values[0], vma_values[0]]


    coin_shortcut = coin_name.upper()

# ==== LSTM training + evaluation + prediction (on-the-fly, 5 features) ====
    next_price = lstm_next_date = lstm_rmse = lstm_mape = lstm_r2 = None

    lstm_allowed = (mode == "all")
    if predict and lstm_allowed:
        try:
            if len(df) >= 40:
                lookback = 30
                feature_cols = ["open", "high", "low", "close", "volume"]
                data_vals = df[feature_cols].values.astype(float)

                scaler = MinMaxScaler(feature_range=(0, 1))
                data_scaled = scaler.fit_transform(data_vals)
                close_scaled = data_scaled[:, 3].reshape(-1, 1)

                X, y = [], []
                for i in range(len(data_scaled) - lookback):
                    X.append(data_scaled[i:i + lookback, :])
                    y.append(close_scaled[i + lookback])
                X = np.array(X)
                y = np.array(y)

                if len(X) > 10:
                    train_size = int(len(X) * 0.7)
                    X_train, X_val = X[:train_size], X[train_size:]
                    y_train, y_val = y[:train_size], y[train_size:]

                    model = Sequential()
                    model.add(LSTM(64, return_sequences=True, input_shape=(lookback, 5)))
                    model.add(Dropout(0.2))
                    model.add(LSTM(32))
                    model.add(Dropout(0.2))
                    model.add(Dense(1))
                    model.compile(loss="mse", optimizer="adam")
                    model.fit(X_train, y_train, epochs=10, batch_size=32, verbose=0)

                    # svi metrike
                    if len(X_val) > 0:
                        y_val_pred = model.predict(X_val, verbose=0)
                        tmp_true = np.zeros((len(y_val), 5))
                        tmp_pred = np.zeros((len(y_val_pred), 5))
                        tmp_true[:, 3] = y_val[:, 0]
                        tmp_pred[:, 3] = y_val_pred[:, 0]

                        y_val_inv = scaler.inverse_transform(tmp_true)[:, 3].reshape(-1, 1)
                        y_val_pred_inv = scaler.inverse_transform(tmp_pred)[:, 3].reshape(-1, 1)

                        mse = mean_squared_error(y_val_inv, y_val_pred_inv)
                        lstm_rmse = float(np.sqrt(mse))
                        lstm_mape = float(mean_absolute_percentage_error(y_val_inv, y_val_pred_inv))
                        lstm_r2 = float(r2_score(y_val_inv, y_val_pred_inv))

                    # Predviduvanje
                    last_seq = data_scaled[-lookback:, :]
                    X_last = last_seq.reshape(1, lookback, 5)
                    pred_scaled = model.predict(X_last, verbose=0)[0, 0]
                    tmp_next = np.zeros((1, 5))
                    tmp_next[0, 3] = pred_scaled
                    next_price = float(scaler.inverse_transform(tmp_next)[0, 3])

                    last_date_obj = datetime.strptime(labels[-1], "%Y-%m-%d")
                    lstm_next_date = (last_date_obj + timedelta(days=1)).strftime("%Y-%m-%d")
        except Exception as e:
            print(f"LSTM error for {coin_name}: {e}")

########################################################

    return render_template(
        "firstCoinWiew.html",
        coin_name=coin_name,
        coin_shortcut=coin_shortcut,
        labels=labels,
        open_values=open_values,
        high_values=high_values,
        low_values=low_values,
        close_values=close_values,
        volume_values=volume_values,
        rsi_values=rsi_values,
        macd_values=macd_values,
        stoch_values=stoch_values,
        adx_values=adx_values,
        cci_values=cci_values,
        sma_values=sma_values,
        ema_values=ema_values,
        wma_values=wma_values,
        bb_upper=bb_upper,
        bb_lower=bb_lower,
        vma_values=vma_values,
        signal_values=signal_values,
        mode=mode,
        year=year,
        month=month,
        day=day,

        ## ZA LTSM
        next_price=next_price,
        lstm_next_date=lstm_next_date,
        lstm_rmse=lstm_rmse,
        lstm_mape=lstm_mape,
        lstm_r2=lstm_r2,
        predict=predict,
        lstm_allowed = lstm_allowed
    )


