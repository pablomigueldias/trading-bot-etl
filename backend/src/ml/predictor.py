import joblib
import pandas as pd
import os

class MLPredictor:
    def __init__(self, symbols: list):
        self.models = {}
        print("[*] Carregando a frota de IAs na memória RAM...")
        for sym in symbols:
            clean_sym = sym.replace("/", "")
            model_path = f"models/rf_{clean_sym}.joblib"
            
            if os.path.exists(model_path):
                self.models[sym] = joblib.load(model_path)
            else:
                print(f"[AVISO] IA não encontrada para {sym}. Ficará em NEUTRAL.")

    def predict_next_movement(self, symbol: str, current_candle: pd.Series) -> str:
        if symbol not in self.models:
            return "NEUTRAL"

        features = [
            "EMA_9", "EMA_21", "RSI_14", "MACD_12_26_9", 
            "returns_pct", "close_lag_1", "close_lag_2", "close_lag_3"
        ]
        
        X_current = pd.DataFrame([current_candle[features].to_dict()])
        prediction = self.models[symbol].predict(X_current)[0]
        
        return "BULLISH" if prediction == 1 else "BEARISH"