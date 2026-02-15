"""
Collaboration Module
Handles shared notes and ratings for predictions.
"""

from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from .database import get_db, Note, Rating, User
from sqlalchemy import func

def add_note(user_id: int, drug_name: str, disease_name: str, content: str) -> bool:
    """Add a new note to a prediction."""
    db = next(get_db())
    try:
        new_note = Note(
            user_id=user_id,
            drug_name=drug_name,
            disease_name=disease_name,
            content=content
        )
        db.add(new_note)
        db.commit()
        return True
    except Exception as e:
        print(f"Error adding note: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def get_notes(drug_name: str, disease_name: str) -> List[Dict]:
    """Get all notes for a specific prediction."""
    db = next(get_db())
    try:
        notes = db.query(Note).filter(
            Note.drug_name == drug_name,
            Note.disease_name == disease_name
        ).order_by(Note.timestamp.desc()).all()
        
        return [
            {
                "id": n.id,
                "user": n.user.username,
                "content": n.content,
                "timestamp": n.timestamp
            }
            for n in notes
        ]
    except Exception as e:
        print(f"Error fetching notes: {e}")
        return []
    finally:
        db.close()

def add_rating(user_id: int, drug_name: str, disease_name: str, rating: int) -> bool:
    """Add or update a user's rating for a prediction."""
    db = next(get_db())
    try:
        # Check if rating already exists
        existing = db.query(Rating).filter(
            Rating.user_id == user_id,
            Rating.drug_name == drug_name,
            Rating.disease_name == disease_name
        ).first()
        
        if existing:
            existing.rating = rating
        else:
            new_rating = Rating(
                user_id=user_id,
                drug_name=drug_name,
                disease_name=disease_name,
                rating=rating
            )
            db.add(new_rating)
        
        db.commit()
        return True
    except Exception as e:
        print(f"Error adding rating: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def get_rating_stats(drug_name: str, disease_name: str) -> Dict:
    """Get average rating and count for a prediction."""
    db = next(get_db())
    try:
        stats = db.query(
            func.avg(Rating.rating).label('average'),
            func.count(Rating.id).label('count')
        ).filter(
            Rating.drug_name == drug_name,
            Rating.disease_name == disease_name
        ).first()
        
        return {
            "average": float(stats.average) if stats.average else 0.0,
            "count": int(stats.count) if stats.count else 0
        }
    except Exception as e:
        print(f"Error fetching rating stats: {e}")
        return {"average": 0.0, "count": 0}
    finally:
        db.close()

def get_user_rating(user_id: int, drug_name: str, disease_name: str) -> int:
    """Get a specific user's rating for a prediction."""
    db = next(get_db())
    try:
        rating = db.query(Rating).filter(
            Rating.user_id == user_id,
            Rating.drug_name == drug_name,
            Rating.disease_name == disease_name
        ).first()
        
        return rating.rating if rating else 0
    except Exception as e:
        print(f"Error fetching user rating: {e}")
        return 0
    finally:
        db.close()
