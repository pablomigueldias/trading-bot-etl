import time
from datetime import datetime, timezone
from src.config.database import SessionLocal, engine, Base
from src.etl.processor import DataProcessor

SYMBOLS = [
    # Criptos (24/7)
    "BTC/USD", "ETH/USD", "SOL/USD", "DOGE/USD", "LINK/USD",
    # Ações / ETFs (Seg-Sex, 10h30-17h00)
    "SPY", "AAPL", "MSFT", "TSLA", "NVDA"
]

def run_pipeline():
    print(f"\n[{datetime.now(timezone.utc).isoformat()}] Acordando a frota Worker (M15)...")
    db = SessionLocal()
    try:
        processor = DataProcessor(db, SYMBOLS)
        
        for symbol in SYMBOLS:
            processor.run_cycle(symbol)
            time.sleep(1)
            
    except Exception as e:
        print(f"[ERRO CRÍTICO] Falha na execução: {e}")
    finally:
        db.close()

def main():
    print("Iniciando Trading Bot Worker Multi-Ativos...")
    Base.metadata.create_all(bind=engine)
    
    print("Executando ciclo inicial de validação...")
    run_pipeline()
    
    print("\nEntrando em loop de observação 24/7...")
    while True:
        current_minute = datetime.now(timezone.utc).minute
        if current_minute % 15 == 0:
            run_pipeline()
            time.sleep(60)
        else:
            time.sleep(30)

if __name__ == "__main__":
    main()