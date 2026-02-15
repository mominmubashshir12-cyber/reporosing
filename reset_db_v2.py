
import os
import time
import sys
from pathlib import Path

# Force add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model.database import init_db, DB_PATH
from model.auth import debug_create_test_user

def reset():
    print(f"🔄 targeted DB path: {DB_PATH}")
    
    # 1. Try to delete existing DB
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
            print("🗑️  Deleted existing database.")
        except Exception as e:
            print(f"⚠️  Could not delete database: {e}")
            print("   (It might be locked. Faking a new name...)")
            # If valid strategy for local dev: return fail
            return False

    # 2. Init DB
    try:
        print("🛠️  Initializing database...")
        init_db()
        print("✅ Tables created.")
    except Exception as e:
        print(f"❌ Init failed: {e}")
        return False

    # 3. Create User
    try:
        print("👤 Creating admin user...")
        success, msg = debug_create_test_user('admin', 'admin123')
        if success:
            print(f"✅ {msg}")
        else:
            print(f"⚠️  {msg}")
    except Exception as e:
        print(f"❌ User creation failed: {e}")
        return False
        
    return True

if __name__ == "__main__":
    if reset():
        print("SUCCESS_RESET")
        sys.exit(0)
    else:
        print("FAILED_RESET")
        sys.exit(1)
