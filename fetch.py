import csv
from datetime import datetime, timezone
import requests
import logging
import os

BASE_URL = "https://api.binance.com/api/v3/klines"
SYMBOLS = ["ETHUSDT", "BTCUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]
INTERVAL = "1h"
LIMIT = 1000
DATA_DIR = "data"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("fetch.log"),
        logging.StreamHandler()
    ]
)


def get_klines(symbol, interval, limit):
    try:
        params = {"symbol": symbol, "interval": interval, "limit": limit}
        response = requests.get(BASE_URL, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as error:
        logging.error(f"{symbol} için veri çekilemedi: {error}")
        return None


def save_to_csv(data, filename):
    header = ["Open Time", "Open", "High", "Low", "Close", "Volume", "Quote Asset Volume", "Number of trades",
              "Taker Buy Base", "Taker Buy Quote"]
    if data is None:
        return
    try:
        with open(os.path.join(DATA_DIR, f"{filename}_data.csv"), "w", newline="") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(header)

            for candle in data:
                timestamp_sec = candle[0] / 1000
                normal_time = datetime.fromtimestamp(timestamp_sec, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
                row = [normal_time, candle[1], candle[2], candle[3], candle[4], candle[5], candle[7], candle[8],
                       candle[9], candle[10]]
                writer.writerow(row)
        logging.info(f"{filename} başarıyla kaydedildi")
    except OSError as error:
        logging.error(f"{filename} kaydedilemedi. Hata türü: {error}")


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    for currency in SYMBOLS:
        candle_data = get_klines(currency, INTERVAL, LIMIT)
        save_to_csv(candle_data, currency)


if __name__ == "__main__":
    main()
