from flask import Blueprint, render_template, make_response, redirect, url_for,request
import sqlite3
import csv
import io
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
import pandas_ta as ta
import os

import requests
DATA_SERVICE_URL = "http://127.0.0.1:5001"
ANALYSIS_SERVICE_URL = "http://127.0.0.1:5002"


from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error, r2_score

from . import repositories, services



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


@auth.route('/coins/<coin_name>/download')
def download_coin_data(coin_name):
    rows = repositories.get_coin_rows_for_csv(coin_name)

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
    from .repositories import get_db_connection, get_last_price_date, get_symbol_for_coin, insert_ignore_df

    conn = get_db_connection()
    last_date = get_last_price_date(coin_name)

    if last_date:
        start_date = (datetime.strptime(last_date[:10], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    else:
        start_date = "2015-01-01"

    end_date = datetime.now().strftime("%Y-%m-%d")

    if start_date >= end_date:
        conn.close()
        return redirect(url_for('auth.show_coin', coin_name=coin_name))

    symbol = get_symbol_for_coin(coin_name)
    if not symbol:
        conn.close()
        return redirect(url_for('auth.show_coin', coin_name=coin_name))

    ticker = symbol.upper() + "-USD"

    df = yf.download(
        ticker,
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


@auth.route('/coins/<coin_name>')
def show_coin(coin_name):
    predict = request.args.get('predict') == '1'

    mode = request.args.get("mode", "all")
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    day = request.args.get("day", type=int)

    # 1) podatoci za baza preku Repository
    resp = requests.get(f"{DATA_SERVICE_URL}/api/coins/{coin_name}/prices")
    if resp.status_code != 200:
        rows = []
    else:
        rows = resp.json().get("prices", [])

    if not rows:
        coin_shortcut = coin_name.upper()
        return render_template(
            "firstCoinWiew.html",
            coin_name=coin_name,
            coin_shortcut=coin_shortcut,
            labels=[], open_values=[], high_values=[], low_values=[],
            close_values=[], volume_values=[],
            rsi_values=[], macd_values=[], stoch_values=[],
            adx_values=[], cci_values=[], sma_values=[], ema_values=[],
            wma_values=[], bb_upper=[], bb_lower=[], vma_values=[],
            signal_values=[],
            mode=mode, year=year, month=month, day=day,
            next_price=None, lstm_next_date=None,
            lstm_rmse=None, lstm_mape=None, lstm_r2=None,
            predict=predict, lstm_allowed=False
        )

    # 2) lokalno filtriranje po datum
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    df = services.filter_by_mode(df, mode, year, month, day)

    if df.empty:
        coin_shortcut = coin_name.upper()
        return render_template(
            "firstCoinWiew.html",
            coin_name=coin_name,
            coin_shortcut=coin_shortcut,
            labels=[], open_values=[], high_values=[], low_values=[],
            close_values=[], volume_values=[], rsi_values=[], macd_values=[],
            stoch_values=[], adx_values=[], cci_values=[], sma_values=[],
            ema_values=[], wma_values=[], bb_upper=[], bb_lower=[],
            vma_values=[], signal_values=[], mode=mode, year=year,
            month=month, day=day, next_price=None, lstm_next_date=None,
            lstm_rmse=None, lstm_mape=None, lstm_r2=None,
            predict=predict, lstm_allowed=False
        )

    # 3) podgotovka na podatoci za  analysis_service
    filtered_rows = [
        {
            "date": d.strftime("%Y-%m-%d"),
            "open": float(o),
            "high": float(h),
            "low": float(l),
            "close": float(c),
            "volume": float(v),
        }
        for d, o, h, l, c, v in zip(
            df["date"], df["open"], df["high"], df["low"],
            df["close"], df["volume"]
        )
    ]

    # 4) povik do analysis_service za indikatori
    resp_ind = requests.post(
        f"{ANALYSIS_SERVICE_URL}/api/indicators",
        json={"prices": filtered_rows},
    )
    chart_data = resp_ind.json()

    # 5)povik do analysis_service za LSTM
    resp_lstm = requests.post(
        f"{ANALYSIS_SERVICE_URL}/api/lstm",
        json={"prices": filtered_rows, "mode": mode, "predict": predict},
    )
    lstm_data = resp_lstm.json()

    coin_shortcut = coin_name.upper()

    return render_template(
        "firstCoinWiew.html",
        coin_name=coin_name,
        coin_shortcut=coin_shortcut,
        mode=mode, year=year, month=month, day=day,
        next_price=lstm_data.get("next_price"),
        lstm_next_date=lstm_data.get("next_date"),
        lstm_rmse=lstm_data.get("rmse"),
        lstm_mape=lstm_data.get("mape"),
        lstm_r2=lstm_data.get("r2"),
        predict=predict,
        lstm_allowed=lstm_data.get("allowed", False),
        **chart_data
    )
