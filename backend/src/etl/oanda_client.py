import os
from dotenv import load_dotenv
from oandapyV20 import API
import oandapyV20.endpoints.instruments as instruments

load_dotenv()

class OandaClient:
    def __init__(self):
        self.api_key = os.getenv("OANDA_API_KEY")
        self.environment = os.getenv("OANDA_ENV", "practice")
        
        if not self.api_key:
            raise ValueError("OANDA_API_KEY não configurada!")
            
        self.client = API(access_token=self.api_key, environment=self.environment)

    def get_recent_candles(self, instrument: str, count: int = 10, granularity: str = "M15"):
  
        params = {
            "count": count,
            "granularity": granularity
        }
        request = instruments.InstrumentsCandles(instrument=instrument, params=params)
        response = self.client.request(request)
        return response.get("candles", []) #type: ignore