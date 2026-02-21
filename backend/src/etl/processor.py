from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from src.etl.alpaca_client import AlpacaClient
from src.strategy.indicators import TradingStrategy
from src.strategy.sentiment import LlamaSentimentAnalyzer
from src.db.models import Candle
from src.ml.predictor import MLPredictor
from src.execution.order_manager import OrderManager


class DataProcessor:
    def __init__(self, db: Session, symbols: list):
        self.client = AlpacaClient()
        self.db = db
        self.llama = LlamaSentimentAnalyzer()
        self.ml_model = MLPredictor(symbols)
        self.order_manager = OrderManager()

    def run_cycle(self, symbol: str):
        print(f"\n[{symbol}] Extraindo e processando dados...")
        raw_df = self.client.get_recent_candles(symbol)

        # BLINDAGEM DE FIM DE SEMANA / MERCADO FECHADO
        if raw_df is None or raw_df.empty:
            print(f"[{symbol}] Sem dados recentes. Pulando ativo (Mercado Fechado).")
            return

        df = raw_df.reset_index()
        df = TradingStrategy.add_technical_indicators(df)
        df = TradingStrategy.add_ml_features(df)

        last_candle = df.iloc[-1]

        # Oráculos
        math_signal = TradingStrategy.check_signal(df)
        sentiment_llm = self.llama.analyze_market_context(last_candle)
        sentiment_ml = self.ml_model.predict_next_movement(symbol, last_candle)

        # Ensemble
        final_signal = "HOLD"
        if math_signal == "BUY" and sentiment_llm == "BULLISH" and sentiment_ml == "BULLISH":
            final_signal = "BUY"
        elif math_signal == "SELL" and (sentiment_llm == "BEARISH" or sentiment_ml == "BEARISH"):
            final_signal = "SELL"


        print(f"[{symbol}] Consenso (Math:{math_signal} | Synca:{sentiment_llm} | ML:{sentiment_ml}) -> {final_signal}")

        if final_signal in ["BUY", "SELL"]:
            close_price = last_candle["close"]

            atr = last_candle.get("ATRr_14", 0)

            if final_signal == "BUY":
                stop_loss = close_price - (1.5 * atr)
                take_profit = close_price + (3.0 * atr)
            else:  # SELL
                stop_loss = close_price + (1.5 * atr)
                take_profit = close_price - (3.0 * atr)

            print(f"[{symbol}]  GESTÃO DE RISCO CALCULADA:")
            print(f"    -> Entrada: ${close_price:.2f}")
            print(f"    -> Stop-Loss: ${stop_loss:.2f} (Limita perda)")
            print(f"    -> Take-Profit: ${take_profit:.2f} (Alvo de lucro)")

            self.order_manager.execute_trade(
                symbol=symbol,
                signal=final_signal,
                current_price=close_price,
                stop_loss=stop_loss,
                take_profit=take_profit
            )

        stmt = insert(Candle).values(
            timestamp=last_candle["timestamp"],
            instrument=symbol,
            open=float(last_candle["open"]),
            high=float(last_candle["high"]),
            low=float(last_candle["low"]),
            close=float(last_candle["close"]),
            volume=float(last_candle["volume"])
        )
        self.db.execute(stmt.on_conflict_do_nothing(
            index_elements=['timestamp']))
        self.db.commit()
