
import requests
import json
import os
from datetime import datetime, timezone

BASE_URL = "https://www.okx.com"

INSTRUMENTS = [
    "BTC-USDT",
    "ETH-USDT",
    "SOL-USDT"
]

TIMEFRAME = "1H"
CANDLE_LIMIT = 100


def ema(values, period):
    if len(values) < period:
        return None

    multiplier = 2 / (period + 1)

    result = sum(values[:period]) / period

    for value in values[period:]:
        result = (value - result) * multiplier + result

    return result


def calculate_rsi(values, period=14):
    if len(values) <= period:
        return None

    changes = [
        values[i] - values[i - 1]
        for i in range(1, len(values))
    ]

    gains = [max(change, 0) for change in changes]
    losses = [max(-change, 0) for change in changes]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        avg_gain = (
            avg_gain * (period - 1) + gains[i]
        ) / period

        avg_loss = (
            avg_loss * (period - 1) + losses[i]
        ) / period

    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0

    rs = avg_gain / avg_loss

    return round(100 - (100 / (1 + rs)), 2)


def calculate_macd(values):
    if len(values) < 35:
        return None

    macd_values = []

    for i in range(len(values)):
        if i < 25:
            macd_values.append(None)
            continue

        short_ema = ema(values[:i + 1], 12)
        long_ema = ema(values[:i + 1], 26)

        macd_values.append(short_ema - long_ema)

    valid_macd = [
        value for value in macd_values
        if value is not None
    ]

    macd_line = valid_macd[-1]
    signal_line = ema(valid_macd, 9)

    return {
        "macd": round(macd_line, 6),
        "signal": round(signal_line, 6),
        "histogram": round(macd_line - signal_line, 6)
    }


def get_market_data(instrument):

    url = f"{BASE_URL}/api/v5/market/candles"

    params = {
        "instId": instrument,
        "bar": TIMEFRAME,
        "limit": str(CANDLE_LIMIT)
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if result.get("code") != "0":
        raise RuntimeError(
            f"OKX API error: {result}"
        )

    candles = result.get("data", [])

    # OKX returns newest candles first.
    # Reverse to calculate indicators chronologically.

    candles.reverse()

    # Keep only completed candles.

    candles = [
        candle for candle in candles
        if candle[8] == "1"
    ]

    if len(candles) < 35:
        raise RuntimeError(
            f"Not enough completed candles: {instrument}"
        )

    closes = [float(c[4]) for c in candles]

    last = candles[-1]

    macd = calculate_macd(closes)

    return {
        "instrument": instrument,
        "timeframe": TIMEFRAME,
        "candle_time": datetime.fromtimestamp(
            int(last[0]) / 1000,
            tz=timezone.utc
        ).isoformat(),
        "price": closes[-1],
        "open": float(last[1]),
        "high": float(last[2]),
        "low": float(last[3]),
        "volume_base": float(last[5]),
        "volume_quote": float(last[7]),
        "indicators": {
            "rsi_14": calculate_rsi(closes),
            "ema_20": round(ema(closes, 20), 6),
            "ema_50": round(ema(closes, 50), 6),
            "macd": macd
        }
    }


def main():

    print("=" * 50)
    print("AI CRYPTO ANALYST")
    print("OKX MARKET COLLECTOR")
    print("=" * 50)

    market_results = []

    for instrument in INSTRUMENTS:

        print(f"\nGetting data: {instrument}")

        try:
            data = get_market_data(instrument)

            market_results.append(data)

            print("Price:", data["price"])
            print("RSI:", data["indicators"]["rsi_14"])
            print("EMA 20:", data["indicators"]["ema_20"])
            print("EMA 50:", data["indicators"]["ema_50"])

        except Exception as error:

            print("ERROR:", error)

    output = {
        "source": "OKX",
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "timeframe": TIMEFRAME,
        "markets": market_results
    }

    project_dir = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    output_dir = os.path.join(
        project_dir, "AI_CRYPTO_ANALYST/data"
    )

    os.makedirs(output_dir, exist_ok=True)

    output_file = os.path.join(
        output_dir, "market_snapshot.json"
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 50)
    print("COLLECTION FINISHED")
    print("Saved:", output_file)
    print("Markets collected:", len(market_results))
    print("=" * 50)


if __name__ == "__main__":
    main()
