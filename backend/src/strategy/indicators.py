# src/strategy/indicators.py
import pandas as pd
import pandas_ta as ta #type: ignore

class TradingStrategy:
    @staticmethod
    def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:

        df = df.sort_values(by="timestamp").copy()

        df.ta.ema(length=9, append=True)
        df.ta.ema(length=21, append=True)

        df.ta.rsi(length=14, append=True)
        
        df.ta.macd(fast=12, slow=26, signal=9, append=True)

        df.ta.atr(length=14, append=True)

        return df

    @staticmethod
    def add_ml_features(df: pd.DataFrame) -> pd.DataFrame:
  
        df["returns_pct"] = df["close"].pct_change()

        for i in range(1, 4):
            df[f"close_lag_{i}"] = df["close"].shift(i)

        return df

    @staticmethod
    def check_signal(df: pd.DataFrame) -> str:

        df_clean = df.dropna()
        
        if len(df_clean) < 2:
            return "HOLD"

        current_row = df_clean.iloc[-1]
        previous_row = df_clean.iloc[-2]

        ema_fast = "EMA_9"
        ema_slow = "EMA_21"
        rsi = "RSI_14"

        buy_condition = (
            previous_row[ema_fast] <= previous_row[ema_slow] and 
            current_row[ema_fast] > current_row[ema_slow] and
            current_row[rsi] < 65 
        )

        sell_condition = (
            previous_row[ema_fast] >= previous_row[ema_slow] and 
            current_row[ema_fast] < current_row[ema_slow] and
            current_row[rsi] > 35
        )

        if buy_condition:
            return "BUY"
        elif sell_condition:
            return "SELL"
        
        return "HOLD"