import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, TakeProfitRequest, StopLossRequest
from alpaca.trading.enums import OrderSide, TimeInForce

load_dotenv()

class OrderManager:
    def __init__(self):
        api_key = os.getenv("ALPACA_API_KEY")
        secret_key = os.getenv("ALPACA_SECRET_KEY")
        
        if not api_key or not secret_key:
            raise ValueError("Chaves da Alpaca ausentes. Não é possível operar.")
            
        self.client = TradingClient(api_key, secret_key, paper=True)

    def execute_trade(self, symbol: str, signal: str, current_price: float, stop_loss: float, take_profit: float):
        if signal not in ["BUY", "SELL"]:
            return

        try:
            notional_value = 100.0
            
            qty = round(notional_value / current_price, 5)

            side = OrderSide.BUY if signal == "BUY" else OrderSide.SELL

            order_data = MarketOrderRequest(
                symbol=symbol,
                qty=qty,
                side=side,
                time_in_force=TimeInForce.GTC,
                take_profit=TakeProfitRequest(limit_price=round(take_profit, 2)),
                stop_loss=StopLossRequest(stop_price=round(stop_loss, 2))
            )

            print(f"[{symbol}] 🚀 Disparando Ordem {signal} para a Alpaca...")
            
            order = self.client.submit_order(order_data=order_data)
            
            print(f"[{symbol}] ✅ Ordem Executada! ID da Corretora: {order.id}") #type: ignore
            
        except Exception as e:
            print(f"[{symbol}] ❌ Falha ao enviar ordem: {e}")