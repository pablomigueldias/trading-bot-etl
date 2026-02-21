import os
import glob
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from alpaca.trading.client import TradingClient

from src.config.database import SessionLocal
from src.db.models import Candle

app = FastAPI(title="Trading Bot Analytics API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def health_check():
    return {"status": "online", "system": "Trading Bot Enterprise API"}

@app.get("/api/portfolio")
def get_portfolio_status():
 

    try:
        client = TradingClient(os.getenv("ALPACA_API_KEY"), os.getenv("ALPACA_SECRET_KEY"), paper=True)
        account = client.get_account()
        positions = client.get_all_positions()
        
        active_positions = []
        for p in positions:
            active_positions.append({
                "symbol": p.symbol, #type: ignore
                "qty": float(p.qty), #type: ignore
                "entry_price": float(p.avg_entry_price), #type: ignore
                "current_price": float(p.current_price), #type: ignore
                "unrealized_pl": float(p.unrealized_pl), #type: ignore
                "unrealized_plpc": float(p.unrealized_plpc) * 100  #type: ignore
            })
            
        return {
            "equity": float(account.equity), #type: ignore
            "buying_power": float(account.buying_power), #type: ignore
            "active_positions": active_positions
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/ai-models")
def get_trained_models():
    model_files = glob.glob("models/*.joblib")
    models = []
    for file in model_files:
        filename = os.path.basename(file)
        asset_name = filename.replace("rf_", "").replace(".joblib", "")
        models.append({"asset": asset_name, "status": "Online & Treinado"})
        
    return {"total_models": len(models), "models": models}

@app.get("/api/market-data")
def get_latest_market_data(instrument: str = None, limit: int = 50, db: Session = Depends(get_db)): #type: ignore

    query = db.query(Candle)
    
    if instrument:
        query = query.filter(Candle.instrument == instrument)
        
    candles = query.order_by(Candle.timestamp.desc()).limit(limit).all()
    
    data = []
    for c in candles:
        data.append({
            "timestamp": c.timestamp.isoformat(),
            "instrument": c.instrument,
            "close": c.close,
            "volume": c.volume
        })
        
    return {"count": len(data), "data": data}