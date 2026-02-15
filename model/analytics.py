"""
Analytics Module
Fetches system usage statistics and trends.
"""

from sqlalchemy import func
from .database import get_db, SearchHistory, User, Note, Rating
from datetime import datetime, timedelta
from typing import Dict, List

def get_global_stats() -> Dict[str, int]:
    """Get total counts for system entities."""
    db = next(get_db())
    try:
        return {
            "searches": db.query(SearchHistory).count(),
            "users": db.query(User).count(),
            "notes": db.query(Note).count(),
            "ratings": db.query(Rating).count()
        }
    except Exception as e:
        print(f"Error fetching global stats: {e}")
        return {"searches": 0, "users": 0, "notes": 0, "ratings": 0}
    finally:
        db.close()

def get_popular_drugs(limit: int = 10) -> List[Dict]:
    """Get most frequently searched drugs."""
    db = next(get_db())
    try:
        results = db.query(
            SearchHistory.drug_name, 
            func.count(SearchHistory.id).label('count')
        ).group_by(
            SearchHistory.drug_name
        ).order_by(
            func.count(SearchHistory.id).desc()
        ).limit(limit).all()
        
        return [{"drug": r[0], "count": r[1]} for r in results]
    except Exception as e:
        print(f"Error fetching popular drugs: {e}")
        return []
    finally:
        db.close()

def get_activity_timeline(days: int = 30) -> List[Dict]:
    """Get search activity over the last N days."""
    db = next(get_db())
    try:
        cutoff = datetime.now() - timedelta(days=days)
        
        # SQLite specific date function
        results = db.query(
            func.date(SearchHistory.timestamp).label('date'),
            func.count(SearchHistory.id).label('count')
        ).filter(
            SearchHistory.timestamp >= cutoff
        ).group_by(
            func.date(SearchHistory.timestamp)
        ).order_by(
            func.date(SearchHistory.timestamp)
        ).all()
        
        return [{"date": r[0], "count": r[1]} for r in results]
    except Exception as e:
        print(f"Error fetching timeline: {e}")
        return []
    finally:
        db.close()
