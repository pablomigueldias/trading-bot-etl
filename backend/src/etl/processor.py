from src.etl.alpaca_client import AlpacaClient
from src.strategy.indicators import TradingStrategy
from src.strategy.sentiment import LlamaSentimentAnalyzer
from src.ml.predictor import MLPredictor
from src.db.models import Candle
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert


class DataProcessor:
    def __init__(self, db: Session):
        self.client = AlpacaClient()
        self.db = db
        self.llama = LlamaSentimentAnalyzer()
        self.ml_model = MLPredictor()

    def run_cycle(self, symbol: str = "BTC/USD"):
        print(f"[*] Extraindo dados de {symbol} da Alpaca...")
        raw_df = self.client.get_recent_candles(symbol)

        df = raw_df.reset_index()

        df = TradingStrategy.add_technical_indicators(df)
        df = TradingStrategy.add_ml_features(df)

        signal = TradingStrategy.check_signal(df)
        print(f"[!] Sinal da Estratégia: {signal}")

        last_candle = df.iloc[-1]

        print("[*] Consultando os oráculos...")

        math_signal = TradingStrategy.check_signal(df)

        sentiment_llm = self.llama.analyze_market_context(last_candle)
        print(f"[!] Sentimento LLM (Synca): {sentiment_llm}")

        sentiment_ml = self.ml_model.predict_next_movement(last_candle)
        print(f"[!] Previsão Machine Learning: {sentiment_ml}")

        final_signal = "HOLD"

        if math_signal == "BUY" and sentiment_llm == "BULLISH" and sentiment_ml == "BULLISH":
            final_signal = "BUY"
            
        elif math_signal == "SELL" and (sentiment_llm == "BEARISH" or sentiment_ml == "BEARISH"):
            final_signal = "SELL"

        print(f"[!] Sinal Final de Execução (Math + LLM + ML): {final_signal}")

        stmt = insert(Candle).values(
            timestamp=last_candle["timestamp"],
            instrument=symbol,
            open=float(last_candle["open"]),
            high=float(last_candle["high"]),
            low=float(last_candle["low"]),
            close=float(last_candle["close"]),
            volume=float(last_candle["volume"])
        )

        on_conflict_stmt = stmt.on_conflict_do_nothing(
            index_elements=['timestamp'])

        self.db.execute(on_conflict_stmt)
        self.db.commit()
        print("[+] Dados persistidos no banco com sucesso.")

        return signal
