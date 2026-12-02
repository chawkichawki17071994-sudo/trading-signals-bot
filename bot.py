import os
import requests

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
TWELVEDATA_KEY = os.environ["TWELVEDATA_KEY"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message})

def get_binance_candles(symbol, interval="1m", limit=50):
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    r = requests.get(url, params=params, timeout=10)
    data = r.json()
    closes = [float(c[4]) for c in data]
    return closes

def get_twelvedata_candles(symbol, interval="1min", outputsize=50):
    url = "https://api.twelvedata.com/time_series"
    params = {"symbol": symbol, "interval": interval, "outputsize": outputsize, "apikey": TWELVEDATA_KEY}
    r = requests.get(url, params=params, timeout=10)
    data = r.json()
    if "values" not in data:
        return []
    closes = [float(v["close"]) for v in reversed(data["values"])]
    return closes

def ema(values, period):
    k = 2 / (period + 1)
    ema_values = [values[0]]
    for price in values[1:]:
        ema_values.append(price * k + ema_values[-1] * (1 - k))
    return ema_values

def check_signal(closes, name):
    if len(closes) < 21:
        return
    ema_fast = ema(closes, 9)
    ema_slow = ema(closes, 21)
    prev_diff = ema_fast[-2] - ema_slow[-2]
    curr_diff = ema_fast[-1] - ema_slow[-1]
    if prev_diff < 0 and curr_diff > 0:
        send_telegram(f"📈 إشارة شراء محتملة على {name}\nالسعر الحالي: {closes[-1]:.5f}")
    elif prev_diff > 0 and curr_diff < 0:
        send_telegram(f"📉 إشارة بيع محتملة على {name}\nالسعر الحالي: {closes[-1]:.5f}")

def main():
    try:
        btc = get_binance_candles("BTCUSDT")
        check_signal(btc, "BTC/USDT")
    except Exception as e:
        print("BTC error:", e)

    try:
        eth = get_binance_candles("ETHUSDT")
        check_signal(eth, "ETH/USDT")
    except Exception as e:
        print("ETH error:", e)

    try:
        eur = get_twelvedata_candles("EUR/USD")
        check_signal(eur, "EUR/USD")
    except Exception as e:
        print("EUR error:", e)

if __name__ == "__main__":
    main()
