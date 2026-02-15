"""
Authentication Module
Handles user registration, login, and password hashing
"""

import streamlit as st
import hashlib
from sqlalchemy.orm import Session
from .database import User, get_db

def hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def debug_create_test_user(username, password):
    """Create a user directly without Streamlit context"""
    try:
        db = next(get_db())
        # Check if user exists
        existing = db.query(User).filter(User.username == username).first()
        if existing:
            return False, "User already exists"
        
        new_user = User(username=username, password_hash=hash_password(password))
        db.add(new_user)
        db.commit()
        return True, "User created"
    except Exception as e:
        return False, str(e)

def login_user(username, password):
    """Verify user credentials."""
    db = next(get_db())
    user = db.query(User).filter(User.username == username).first()
    
    if user and user.password_hash == hash_password(password):
        return user
    return None

def register_user(username, password):
    """Register a new user."""
    db = next(get_db())
    
    # Check if username exists
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        return False, "Username already exists"
    
    # Create new user
    new_user = User(
        username=username,
        password_hash=hash_password(password)
    )
    db.add(new_user)
    db.commit()
    return True, "Account created successfully"

def logout_user():
    """Log out current user."""
    st.session_state.user = None
    st.rerun()

def init_auth():
    """Initialize session state for auth."""
    if 'user' not in st.session_state:
        st.session_state.user = None
