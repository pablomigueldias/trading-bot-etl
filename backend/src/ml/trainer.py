# src/ml/trainer.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from datetime import datetime, timedelta

from src.etl.alpaca_client import AlpacaClient
from src.strategy.indicators import TradingStrategy

def train_model():
    print("[*] Iniciando o Laboratório de Machine Learning...")
    client = AlpacaClient()

    print("[*] Baixando histórico massivo da Alpaca (isso pode levar alguns segundos)...")
    raw_df = client.get_recent_candles("BTC/USD", minutes_back=100 * 24 * 60)
    
    df = raw_df.reset_index()

    print("[*] Calculando RSI, MACD e Lags matemáticos...")
    df = TradingStrategy.add_technical_indicators(df)
    df = TradingStrategy.add_ml_features(df)

    df["target"] = (df["close"].shift(-1) > df["close"]).astype(int)

    df = df.dropna()

    features = [
        "EMA_9", "EMA_21", "RSI_14", "MACD_12_26_9", 
        "returns_pct", "close_lag_1", "close_lag_2", "close_lag_3"
    ]
    
    X = df[features]
    y = df["target"]

    split_index = int(len(df) * 0.9)
    X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
    y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]


    print(f"[*] Treinando Random Forest com {len(X_train)} exemplos históricos...")
    model = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    acc = accuracy_score(y_test, predictions)
    print(f"[!] Acurácia do Modelo no Teste Cego: {acc * 100:.2f}%")
    print(classification_report(y_test, predictions))


    os.makedirs("models", exist_ok=True)
    joblib.dump(model, "models/random_forest_btc.joblib")
    print("[+] Modelo salvo com sucesso em 'models/random_forest_btc.joblib'. Pronto para a linha de frente!")

if __name__ == "__main__":
    train_model()