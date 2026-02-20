from sqlalchemy import Column, Integer, String, Float, DateTime
from src.config.database import Base


class Candle(Base):
    __tablename__ = "candles"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, index=True, unique=True, nullable=False)
    instrument = Column(String, index=True, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)

