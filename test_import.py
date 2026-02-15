import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

try:
    from model.database import Note
    print("✅ Successfully imported Note")
except ImportError as e:
    print(f"❌ ImportError: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
