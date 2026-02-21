import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from alpaca.data.historical import CryptoHistoricalDataClient, StockHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest, StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed
load_dotenv()

class AlpacaClient:
    def __init__(self):
        self.api_key = os.getenv("ALPACA_API_KEY")
        self.secret_key = os.getenv("ALPACA_SECRET_KEY")
        
        if not self.api_key or not self.secret_key:
            raise ValueError("Credenciais da Alpaca não configuradas!")
            
        self.crypto_client = CryptoHistoricalDataClient()
        self.stock_client = StockHistoricalDataClient(self.api_key, self.secret_key)

    def get_recent_candles(self, symbol: str, minutes_back: int = 150):
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(minutes=minutes_back)

        try:
            if "/" in symbol:
                request_params = CryptoBarsRequest(
                    symbol_or_symbols=[symbol],
                    timeframe=TimeFrame.Minute, #type: ignore
                    start=start_time,
                    end=end_time
                )
                bars = self.crypto_client.get_crypto_bars(request_params)
            else:
                request_params = StockBarsRequest(
                    symbol_or_symbols=[symbol],
                    timeframe=TimeFrame.Minute, #type: ignore
                    start=start_time,
                    end=end_time,
                    feed=DataFeed.IEX
                )
                bars = self.stock_client.get_stock_bars(request_params)

            return bars.df #type: ignore

        except Exception as e:
            print(f"[AVISO] Falha ao extrair dados de {symbol}. Mercado pode estar fechado: {e}")
            return None