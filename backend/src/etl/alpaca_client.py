# src/etl/alpaca_client.py
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame

load_dotenv()

class AlpacaClient:
    def __init__(self):
        self.api_key = os.getenv("ALPACA_API_KEY")
        self.secret_key = os.getenv("ALPACA_SECRET_KEY")
        
        if not self.api_key or not self.secret_key:
            raise ValueError("Credenciais da Alpaca não configuradas no .env!")
            
        self.client = CryptoHistoricalDataClient()

    def get_recent_candles(self, symbol: str, minutes_back: int = 150):

        end_time = datetime.utcnow() #type: ignore
        start_time = end_time - timedelta(minutes=minutes_back)

        request_params = CryptoBarsRequest(
            symbol_or_symbols=[symbol],
            timeframe=TimeFrame.Minute, #type: ignore
            start=start_time,
            end=end_time
        )

        bars = self.client.get_crypto_bars(request_params)
        return bars.df #type: ignore