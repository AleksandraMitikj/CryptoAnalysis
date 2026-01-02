import pandas as pd
import pandas_ta_classic as ta
from datetime import datetime, timedelta
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import (
    mean_squared_error,
    mean_absolute_percentage_error,
    r2_score,
)
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout


# ---------- Pomosni funkcii za DataFrame ----------

def build_dataframe_from_rows(rows):
    """pravi data frame od redovi (date, open, high, low, close, volume)."""
    df = pd.DataFrame(
        rows,
        columns=["date", "open", "high", "low", "close", "volume"],
    )
    df["date"] = pd.to_datetime(df["date"])
    return df


# ---------- Indikatori i signali  ----------
def calculate_indicators(df):
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df["high"] = pd.to_numeric(df["high"], errors="coerce")
    df["low"] = pd.to_numeric(df["low"], errors="coerce")
    df["volume"] = pd.to_numeric(df["volume"], errors="coerce")

    df = df.dropna(subset=["close"]).copy()

    df["RSI"] = ta.rsi(df["close"], length=14)

    ema_fast = df["close"].ewm(span=12, adjust=False).mean()
    ema_slow = df["close"].ewm(span=26, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    df["MACD"] = macd_line

    stoch_df = ta.stoch(df["high"], df["low"], df["close"])
    df["STOCH_K"] = (
        stoch_df[stoch_df.columns[0]] if stoch_df is not None else pd.NA
    )


    adx_df = ta.adx(df["high"], df["low"], df["close"])
    df["ADX"] = adx_df[adx_df.columns[0]] if adx_df is not None else pd.NA

    df["CCI"] = ta.cci(df["high"], df["low"], df["close"], length=20)


    df["SMA_20"] = ta.sma(df["close"], length=20)
    df["EMA_20"] = ta.ema(df["close"], length=20)
    df["WMA_20"] = ta.wma(df["close"], length=20)


    bb = ta.bbands(df["close"], length=20, std=2)
    if bb is not None:
        df["BB_LOWER"] = bb.iloc[:, 0]
        df["BB_UPPER"] = bb.iloc[:, 2]
    else:
        df["BB_LOWER"] = pd.NA
        df["BB_UPPER"] = pd.NA


    df["VMA_20"] = ta.sma(df["volume"], length=20)

    return df


def add_signals(df):
    """Додава BUY/SELL/HOLD сигнали базирано на SMA_20 vs close."""
    def signal_row(row):
        sma = row.get("SMA_20")
        price = row.get("close")

        if sma is None or pd.isna(sma) or price is None or pd.isna(price):
            return "HOLD"

        if price > sma:
            return "BUY"
        if price < sma:
            return "SELL"
        return "HOLD"

    df["signal"] = df.apply(signal_row, axis=1)
    return df

def filter_by_mode(df, mode, year=None, month=None, day=None):
    """Филтрира DataFrame: date/month/year."""
    print("FILTER_START:", mode, year, month, day, flush=True)

    if df.empty:
        print("FILTER: empty DF at start", flush=True)
        return df

    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"])

    if mode == "date" and year and month and day:
        year, month, day = int(year), int(month), int(day)
        df = df[(df["date"].dt.year == year) &
                (df["date"].dt.month == month) &
                (df["date"].dt.day == day)]
        print("FILTER_DATE_AFTER:", year, month, day, "rows_out:", len(df), flush=True)

    elif mode == "month" and year and month:
        year, month = int(year), int(month)
        df = df[(df["date"].dt.year == year) &
                (df["date"].dt.month == month)]
        print("FILTER_MONTH_AFTER:", year, month, "rows_out:", len(df), flush=True)

    elif mode == "year" and year:
        year = int(year)
        df = df[df["date"].dt.year == year]
        print("FILTER_YEAR_AFTER:", year, "rows_out:", len(df), flush=True)

    return df

def debug_data(df):
    print("ROWS_AFTER_FILTER:", len(df), flush=True)
    if len(df) > 0:
        print("FIRST_5_CLOSE:", df['close'].head().tolist(), flush=True)
        print("HAS_NONE_CLOSE:", df['close'].isna().any(), flush=True)
    return df


# ---------- Podgotovka za grafici ----------
def series_to_list_clean(s):
    """serii so  NaN -> listi so None (za JSON/grafik)."""
    return [None if pd.isna(x) else float(x) for x in s]


def prepare_chart_lists(df):
    """Подготвува листи за Chart.js (сите индикатори + signali)."""
    labels = df["date"].dt.strftime("%Y-%m-%d").tolist()
    open_values = df["open"].tolist()
    high_values = df["high"].tolist()
    low_values = df["low"].tolist()
    close_values = df["close"].tolist()
    volume_values = df["volume"].tolist()

    rsi_values = series_to_list_clean(df["RSI"])
    macd_values = series_to_list_clean(df["MACD"])
    stoch_values = series_to_list_clean(df["STOCH_K"])
    adx_values = series_to_list_clean(df["ADX"])
    cci_values = series_to_list_clean(df["CCI"])

    sma_values = series_to_list_clean(df["SMA_20"])
    ema_values = series_to_list_clean(df["EMA_20"])
    wma_values = series_to_list_clean(df["WMA_20"])
    bb_upper = series_to_list_clean(df["BB_UPPER"])
    bb_lower = series_to_list_clean(df["BB_LOWER"])
    vma_values = series_to_list_clean(df["VMA_20"])

    signal_values = [x if x is not None else "" for x in df["signal"]]

    # ako ima samo 1 tocka , dupliraj za graficite da moze da prikazat edna vrednost (1 den)
    if len(labels) == 1:
        labels *= 2
        open_values *= 2
        high_values *= 2
        low_values *= 2
        close_values *= 2
        volume_values *= 2
        rsi_values *= 2
        macd_values *= 2
        stoch_values *= 2
        adx_values *= 2
        cci_values *= 2
        sma_values *= 2
        ema_values *= 2
        wma_values *= 2
        bb_upper *= 2
        bb_lower *= 2
        vma_values *= 2

    return {
        "labels": labels,
        "open_values": open_values,
        "high_values": high_values,
        "low_values": low_values,
        "close_values": close_values,
        "volume_values": volume_values,
        "rsi_values": rsi_values,
        "macd_values": macd_values,
        "stoch_values": stoch_values,
        "adx_values": adx_values,
        "cci_values": cci_values,
        "sma_values": sma_values,
        "ema_values": ema_values,
        "wma_values": wma_values,
        "bb_upper": bb_upper,
        "bb_lower": bb_lower,
        "vma_values": vma_values,
        "signal_values": signal_values,
    }


# ---------- LSTM predviduvanje ----------
def lstm_predict_next(df, labels, mode, predict):
    """LSTM предвидување на следна цена (само mode='all')."""
    next_price = lstm_next_date = lstm_rmse = lstm_mape = lstm_r2 = None
    lstm_allowed = (mode == "all")

    if not predict or not lstm_allowed:
        return next_price, lstm_next_date, lstm_rmse, lstm_mape, lstm_r2, lstm_allowed

    try:
        if len(df) < 40:
            return next_price, lstm_next_date, lstm_rmse, lstm_mape, lstm_r2, lstm_allowed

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

        if len(X) <= 10:
            return next_price, lstm_next_date, lstm_rmse, lstm_mape, lstm_r2, lstm_allowed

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
            lstm_mape = float(
                mean_absolute_percentage_error(y_val_inv, y_val_pred_inv)
            )
            lstm_r2 = float(r2_score(y_val_inv, y_val_pred_inv))

        last_seq = data_scaled[-lookback:, :]
        X_last = last_seq.reshape(1, lookback, 5)
        pred_scaled = model.predict(X_last, verbose=0)[0, 0]
        tmp_next = np.zeros((1, 5))
        tmp_next[0, 3] = pred_scaled
        next_price = float(scaler.inverse_transform(tmp_next)[0, 3])

        last_date_obj = datetime.strptime(labels[-1], "%Y-%m-%d")
        lstm_next_date = (last_date_obj + timedelta(days=1)).strftime("%Y-%m-%d")

    except Exception as e:
        print(f"LSTM error: {e}")

    return next_price, lstm_next_date, lstm_rmse, lstm_mape, lstm_r2, lstm_allowed
