import csv
from datetime import datetime, timezone, timedelta
import requests
import logging
import os
import time

BASE_URL = "https://api.binance.com/api/v3/klines"
SYMBOLS = ["ETHUSDT", "BTCUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]
INTERVAL = "1h"
LIMIT = 1000
DATA_DIR = "data"
DAYS_BACK = 180

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("fetch.log"),
        logging.StreamHandler()
    ]
)


def get_klines_range(symbol, interval, start_date, end_date):
    start_ms = int(datetime.timestamp(start_date) * 1000)
    end_ms = int(datetime.timestamp(end_date) * 1000)
    all_candles = []
    current_start = start_ms

    readable_end = end_date.strftime('%Y-%m-%d %H:%M:%S')

    while current_start < end_ms:
        data = get_klines(symbol, interval, LIMIT, start_time=current_start)
        readable_current = datetime.fromtimestamp(current_start / 1000, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        if data is None:
            logging.error(
                f"{symbol}: {readable_current} sonrası veri alınamadı, {readable_end} tarihine kadar olan aralık EKSİK kaldı.")
            break
        if len(data) == 0:
            logging.error(
                f"{symbol}: {readable_current} sonrası Binance boş sonuç döndürdü, {readable_end} tarihine kadar olan aralık EKSİK kaldı.")
            break
        all_candles.extend(data)
        current_start = data[-1][0] + 1
        if len(data) < LIMIT:
            logging.info(
                f"{symbol}: pagination tamamlandı, son sayfa {len(data)} kayıt döndürdü, hedef {readable_end} tarihine ulaşıldı.")
            break
        time.sleep(0.5)
    now_ms = int(datetime.now(tz=timezone.utc).timestamp() * 1000)
    filtered_candles = [
        candle
        for candle in all_candles
        if candle[0] <= end_ms and candle[6] <= now_ms
    ]
    return filtered_candles


def get_klines(symbol, interval, limit, start_time=None, retries=3):
    for attempt in range(retries):
        try:
            params = {"symbol": symbol, "interval": interval, "limit": limit}
            if start_time is not None:
                params["startTime"] = start_time

            response = requests.get(BASE_URL, params=params, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as error:
            logging.warning(f"{symbol}: deneme {attempt + 1}/{retries} başarısız - {error}")
            time.sleep(2 ** attempt)
    logging.error(f"{symbol}: {retries} denemenin tümü başarısız, veri EKSİK kalacak")
    return None


def save_to_csv(data, filename):
    header = ["open_time", "open", "high", "low", "close", "volume", "quote_volume", "trade_count",
              "taker_buy_base", "taker_buy_quote"]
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
        logging.info(f"{filename}: {len(data)} kayıt {filename}_data.csv dosyasına kaydedildi")
    except OSError as error:
        logging.error(f"{filename}: dosya yazılamadı - {error}")


def main(start_date=None, end_date=None):
    if end_date is None:
        end_date = datetime.now(tz=timezone.utc)
    if start_date is None:
        start_date = end_date - timedelta(days=DAYS_BACK)
    os.makedirs(DATA_DIR, exist_ok=True)
    for currency in SYMBOLS:
        candle_data = get_klines_range(currency, INTERVAL, start_date, end_date)
        save_to_csv(candle_data, currency)


if __name__ == "__main__":
    main()
