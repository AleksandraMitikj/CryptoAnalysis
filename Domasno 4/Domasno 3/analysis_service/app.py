from flask import Flask, request, jsonify
import pandas as pd
import services  # ова е локалниот services.py во ист фолдер

app = Flask(__name__)


@app.route("/api/indicators", methods=["POST"])
def indicators():
    """
    Прима JSON:
    {
      "prices": [
        {"date": "...", "open": .., "high": .., "low": .., "close": .., "volume": ..},
        ...
      ]
    }
    Враќа ист формат како prepare_chart_lists().
    """
    body = request.get_json() or {}
    prices = body.get("prices", [])

    if not prices:
        return jsonify({"error": "no prices"}), 400

    df = pd.DataFrame(prices)
    df["date"] = pd.to_datetime(df["date"])

    df = services.calculate_indicators(df)
    df = services.add_signals(df)

    chart_data = services.prepare_chart_lists(df)
    return jsonify(chart_data)


@app.route("/api/lstm", methods=["POST"])
def lstm():
    """
    Прима JSON:
    {
      "prices": [... исто како горе ...],
      "mode": "all" | "year" | "month" | "date",
      "predict": true/false
    }
    Враќа LSTM резултати.
    """
    body = request.get_json() or {}
    prices = body.get("prices", [])
    mode = body.get("mode", "all")
    predict = body.get("predict", True)

    if not prices:
        return jsonify({"error": "no prices"}), 400

    df = pd.DataFrame(prices)
    df["date"] = pd.to_datetime(df["date"])
    labels = df["date"].dt.strftime("%Y-%m-%d").tolist()

    next_price, next_date, rmse, mape, r2, allowed = services.lstm_predict_next(
        df, labels, mode, predict
    )

    return jsonify(
        {
            "next_price": next_price,
            "next_date": next_date,
            "rmse": rmse,
            "mape": mape,
            "r2": r2,
            "allowed": allowed,
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
