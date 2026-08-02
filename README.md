# Crypto Data Fetcher

## Description

This project fetches historical candlestick (kline) data from the Binance Spot API and saves it as CSV files for multiple cryptocurrency pairs.

## Installation

```bash
git clone <repository-url>
cd crypto-data-fetcher

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

## Usage

Run the script:

```bash
python fetch.py
```

CSV files and `fetch.log` will be created in the project directory.
