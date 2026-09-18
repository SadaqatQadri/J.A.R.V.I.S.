import os

import requests
import requests 
from dotenv import load_dotenv

load_dotenv()
finnhub_api_key = os.getenv("FINNHUB_API_KEY")

def get_stock_quote(symbol):
    url = f"https://finnhub.io/api/v1/quote?symbol=" + symbol + "&token=" + finnhub_api_key
    response = requests.get(url)
    data = response.json()

    if data.get("c") is None or data.get("c") ==0:
        return None

    return {
        "symbol": symbol,
        "price": round(data["c"], 2),
        "change": round(data["d"], 2) if data.get("d") is not None else 0,
        "change_percent": round(data["dp"], 2) if data.get("dp") is not None else 0
    }

WATCHLIST = ["TTWO", "AAPL", "TSLA", "NVDA", "SLV", "LLY", "ISRG", "PH"]

def get_watchlist_quotes():
    quotes = []
    for symbol in WATCHLIST:
        quote = get_stock_quote(symbol)
        if quote:
            quotes.append(quote)
    return quotes

