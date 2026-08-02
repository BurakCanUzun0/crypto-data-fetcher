import csv
from datetime import datetime, timezone
import requests
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("fetch.log"),
        logging.StreamHandler()
    ]
)

url = "https://api.binance.com/api/v3/klines"


def get_klines(symbol, interval, limit):
    try:
        params = {"symbol": symbol, "interval": interval, "limit": limit}
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as error:
        logging.error(f"{symbol} için veri çekilemedi: {error}")
        return None


def save_to_csv(data, filename):
    title = ["Open Time", "Open", "High", "Low", "Close", "Volume"]
    if data is None:
        return
    try:
        with open(f"{filename}_data.csv", "w", newline="") as csvfile:
            printer = csv.writer(csvfile)
            printer.writerow(title)

            for candle in data:
                second = candle[0] / 1000
                normal_time = datetime.fromtimestamp(second, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
                row = [normal_time, candle[1], candle[2], candle[3], candle[4], candle[5]]
                printer.writerow(row)
        logging.info(f"{filename} başarıyla kaydedildi")
    except Exception as error:
        logging.error(f"{filename} kaydedilemedi. Hata türü: {error}")


symbols = ["ETHUSDT", "BTCUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]

for currency in symbols:
    candle_data = get_klines(currency, "1h", 1000)
    save_to_csv(candle_data, currency)
