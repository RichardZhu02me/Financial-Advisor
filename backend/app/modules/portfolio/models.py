from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    account_type = Column(String, nullable=False)
    account_number = Column(String, nullable=False)
    holdings = relationship("Holding", back_populates="account", cascade="all, delete-orphan")


class Holding(Base):
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    symbol = Column(String, nullable=False)
    exchange = Column(String, nullable=False)
    name = Column(String, default="")
    security_type = Column(String, default="EQUITY")
    quantity = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    book_value_cad = Column(Float, default=0.0)
    book_value_local = Column(Float, default=0.0)
    market_price = Column(Float, default=0.0)

    account = relationship("Account", back_populates="holdings")


class WatchlistItem(Base):
    __tablename__ = "watchlist_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, nullable=False, unique=True)
    notes = Column(String, default="")
