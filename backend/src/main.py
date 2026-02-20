import time
from datetime import datetime,timezone
from src.config.database import SessionLocal, engine, Base
from src.etl.processor import DataProcessor

def run_pipeline():
    print(f"\n[{datetime.now(timezone.utc).isoformat()}] Acordando o Worker...")
    db = SessionLocal()
    try:
        processor = DataProcessor(db)
        signal = processor.run_cycle("BTC/USD")
        print(f"[{datetime.now(timezone.utc).isoformat()}] Ciclo finalizado. Ação recomendada: {signal}")
    except Exception as e:
        print(f"[ERRO CRÍTICO] Falha na execução: {e}")
    finally:
        db.close()

def main():
    print("Iniciando Trading Bot Worker (BTC/USD)...")
    
    Base.metadata.create_all(bind=engine)
    
    print("Executando ciclo inicial de validação...")
    run_pipeline()
    
    print("Entrando em loop de observação 24/7...")
    while True:
        current_minute = datetime.now(timezone.utc).minute

        if current_minute % 15 == 0:
            run_pipeline()
            time.sleep(60)
        else:
            time.sleep(30)

if __name__ == "__main__":
    main()