import joblib
import pandas as pd
import os

class MLPredictor:
    def __init__(self, model_path: str = "models/random_forest_btc.joblib"):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Arquivo de IA não encontrado: {model_path}. Você rodou o trainer.py?")
        
        self.model = joblib.load(model_path)

    def predict_next_movement(self, current_candle: pd.Series) -> str:

        features = [
            "EMA_9", "EMA_21", "RSI_14", "MACD_12_26_9", 
            "returns_pct", "close_lag_1", "close_lag_2", "close_lag_3"
        ]
        
        X_current = pd.DataFrame([current_candle[features].to_dict()])
        
        prediction = self.model.predict(X_current)[0]
        
        return "BULLISH" if prediction == 1 else "BEARISH"