
import json
from pathlib import Path


def calculate_ema(values, period):
    if not values:
        return None

    multiplier = 2 / (period + 1)
    ema = values[0]

    for value in values[1:]:
        ema = (value - ema) * multiplier + ema

    return ema


def calculate_rsi(values, period=14):
    if len(values) <= period:
        return None

    gains = []
    losses = []

    for i in range(1, len(values)):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))

    average_gain = sum(gains[:period]) / period
    average_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        average_gain = (
            average_gain * (period - 1) + gains[i]
        ) / period

        average_loss = (
            average_loss * (period - 1) + losses[i]
        ) / period

    if average_loss == 0:
        return 100.0 if average_gain > 0 else 0.0

    rs = average_gain / average_loss
    return 100 - (100 / (1 + rs))


def calculate_macd(values):
    macd_line = []

    for i in range(len(values)):
        prefix = values[:i + 1]

        if len(prefix) < 26:
            continue

        ema12 = calculate_ema(prefix, 12)
        ema26 = calculate_ema(prefix, 26)

        macd_line.append(ema12 - ema26)

    if not macd_line:
        return None

    signal = calculate_ema(macd_line, 9)
    macd = macd_line[-1]

    return {
        "macd": round(macd, 6),
        "signal": round(signal, 6),
        "histogram": round(macd - signal, 6),
    }


def analyze_market(market):
    closes = [
        float(candle["close"])
        for candle in market["candles"]
    ]

    if len(closes) < 50:
        raise ValueError("Недостаточно свечей")

    price = closes[-1]
    ema20 = calculate_ema(closes, 20)
    ema50 = calculate_ema(closes, 50)
    rsi = calculate_rsi(closes, 14)
    macd = calculate_macd(closes)

    if price > ema20 > ema50:
        trend = "Восходящий"
    elif price < ema20 < ema50:
        trend = "Нисходящий"
    else:
        trend = "Смешанный"

    if rsi < 30:
        rsi_state = "Перепроданность"
    elif rsi > 70:
        rsi_state = "Перекупленность"
    else:
        rsi_state = "Нейтральный"

    return {
        "instrument": market["instrument"],
        "timeframe": market["timeframe"],
        "candles_count": len(closes),
        "price": price,
        "rsi14": round(rsi, 2),
        "rsi_state": rsi_state,
        "ema20": round(ema20, 6),
        "ema50": round(ema50, 6),
        "trend": trend,
        "macd": macd,
    }


def main():
    folder = Path(__file__).resolve().parent

    snapshot_path = folder / "parity_snapshot.json"
    output_path = folder / "parity_python_results.json"

    with snapshot_path.open("r", encoding="utf-8") as file:
        snapshot = json.load(file)

    results = []

    print("PYTHON: анализ общего снимка NEXORA...")

    for market in snapshot["markets"]:
        result = analyze_market(market)
        results.append(result)

        print(
            f'{result["instrument"]} | '
            f'{result["timeframe"]} | '
            f'Цена: {result["price"]} | '
            f'RSI: {result["rsi14"]} | '
            f'Тренд: {result["trend"]}'
        )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)

    print()
    print("Python-анализ завершён.")
    print(f"Наборов обработано: {len(results)}")
    print(f"Результат: {output_path}")


if __name__ == "__main__":
    main()
