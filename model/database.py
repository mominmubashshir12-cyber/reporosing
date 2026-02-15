"""
Database Module
Hanles SQLite database connection and models
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os
from pathlib import Path

# Setup database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "drug_repur_ai_v3.db"
DB_URL = f"sqlite:///{DB_PATH}"

# Ensure data directory exists
os.makedirs(BASE_DIR / "data", exist_ok=True)

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    # Relationships
    history = relationship("SearchHistory", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")
    notes = relationship("Note", back_populates="user")
    ratings = relationship("Rating", back_populates="user")

class SearchHistory(Base):
    __tablename__ = 'history'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    drug_name = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.now)
    
    user = relationship("User", back_populates="history")

class Favorite(Base):
    __tablename__ = 'favorites'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    drug_name = Column(String, nullable=False)
    disease_name = Column(String, nullable=False)
    confidence_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.now)
    
    user = relationship("User", back_populates="favorites")

class Note(Base):
    __tablename__ = 'notes'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    drug_name = Column(String, nullable=False)
    disease_name = Column(String, nullable=False)
    content = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.now)
    
    user = relationship("User", back_populates="notes")

class Rating(Base):
    __tablename__ = 'ratings'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    drug_name = Column(String, nullable=False)
    disease_name = Column(String, nullable=False)
    rating = Column(Integer, nullable=False) # 1-5 stars
    timestamp = Column(DateTime, default=datetime.now)
    
    user = relationship("User", back_populates="ratings")

# Database connection
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
    print(f"[OK] Database initialized at {DB_PATH}")

def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
