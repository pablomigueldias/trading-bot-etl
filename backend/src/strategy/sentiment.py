import requests
import pandas as pd

class LlamaSentimentAnalyzer:
    def __init__(self, api_url: str = "http://localhost:8001/api/v1/trading/sentiment"):
        self.api_url = api_url

    def analyze_market_context(self, current_candle: pd.Series) -> str:
        payload = {
            "close_price": float(current_candle.get("close", 0)),
            "rsi": float(current_candle.get("RSI_14", 50)),
            "macd": float(current_candle.get("MACD_12_26_9", 0))
        }

        try:
            response = requests.post(self.api_url, json=payload, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            return data.get("sentiment", "NEUTRAL")

        except requests.exceptions.RequestException as e:
            print(f"[ERRO] Falha ao conectar com o backend Synca: {e}")
            return "NEUTRAL"