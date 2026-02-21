import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
import os
import time

from src.etl.alpaca_client import AlpacaClient
from src.strategy.indicators import TradingStrategy

SYMBOLS = [
    # Criptos (24/7)
    "BTC/USD", "ETH/USD", "SOL/USD", "DOGE/USD", "LINK/USD",
    # Ações / ETFs (Seg-Sex, 10h30-17h00)
    "SPY", "AAPL", "MSFT", "TSLA", "NVDA"
]


def train_models():
    print("[*] Iniciando a Fábrica de Machine Learning Multi-Ativos...")
    client = AlpacaClient()
    os.makedirs("models", exist_ok=True)

    for symbol in SYMBOLS:
        print(f"\n[+] Treinando cérebro para: {symbol}")
        try:
            raw_df = client.get_recent_candles(
                symbol, minutes_back=100 * 24 * 60)
            if raw_df is None or raw_df.empty:
                print(f"[AVISO] Sem dados para {symbol}. Pulando treinamento.")
                continue 
            df = raw_df.reset_index()
            df = TradingStrategy.add_technical_indicators(df)
            df = TradingStrategy.add_ml_features(df)
            df["target"] = (df["close"].shift(-1) > df["close"]).astype(int)
            df = df.dropna()

            features = [
                "EMA_9", "EMA_21", "RSI_14", "MACD_12_26_9",
                "returns_pct", "close_lag_1", "close_lag_2", "close_lag_3"
            ]

            X, y = df[features], df["target"]
            split_index = int(len(df) * 0.9)
            X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
            y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

            model = RandomForestClassifier(
                n_estimators=100, max_depth=5, random_state=42)
            model.fit(X_train, y_train)

            acc = accuracy_score(y_test, model.predict(X_test))
            print(f"    -> Acurácia no Teste Cego: {acc * 100:.2f}%")

            clean_symbol = symbol.replace("/", "")
            joblib.dump(model, f"models/rf_{clean_symbol}.joblib")

            time.sleep(2)

        except Exception as e:
            print(f"[ERRO] Falha ao treinar {symbol}: {e}")


if __name__ == "__main__":
    train_models()
