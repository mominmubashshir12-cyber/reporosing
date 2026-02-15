"""
History and Favorites Manager
Handles database operations for user history and favorites
"""

from sqlalchemy.orm import Session
from sqlalchemy.orm import Session
from .database import SessionLocal, SearchHistory, Favorite
from datetime import datetime
import streamlit as st

def add_to_history(user_id: int, drug_name: str):
    """Add search to database history."""
    db = SessionLocal()
    try:
        # Check if already exists recently (optional de-duplication)
        existing = db.query(SearchHistory).filter(
            SearchHistory.user_id == user_id,
            SearchHistory.drug_name == drug_name
        ).order_by(SearchHistory.timestamp.desc()).first()
        
        # Add new entry
        new_entry = SearchHistory(user_id=user_id, drug_name=drug_name)
        db.add(new_entry)
        db.commit()
    except Exception as e:
        print(f"Error adding history: {e}")
        db.rollback()
    finally:
        db.close()

def get_user_history(user_id: int, limit: int = 10):
    """Get recent search history for user."""
    db = SessionLocal()
    try:
        return db.query(SearchHistory).filter(
            SearchHistory.user_id == user_id
        ).order_by(SearchHistory.timestamp.desc()).limit(limit).all()
    finally:
        db.close()

def add_favorite(user_id: int, drug: str, disease: str, score: float):
    """Add a favorite prediction."""
    db = SessionLocal()
    try:
        # Check if already exists
        existing = db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.drug_name == drug,
            Favorite.disease_name == disease
        ).first()
        
        if not existing:
            fav = Favorite(
                user_id=user_id,
                drug_name=drug,
                disease_name=disease,
                confidence_score=score
            )
            db.add(fav)
            db.commit()
            return True
        return False
    except Exception as e:
        print(f"Error adding favorite: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def remove_favorite(user_id: int, drug: str, disease: str):
    """Remove a favorite."""
    db = SessionLocal()
    try:
        db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.drug_name == drug,
            Favorite.disease_name == disease
        ).delete()
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()

def get_user_favorites(user_id: int):
    """Get all favorites for user."""
    db = SessionLocal()
    try:
        return db.query(Favorite).filter(
            Favorite.user_id == user_id
        ).order_by(Favorite.timestamp.desc()).all()
    finally:
        db.close()
