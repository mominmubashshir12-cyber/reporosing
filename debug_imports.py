import sys
import os

print("CWD:", os.getcwd())
print("Sys Path:", sys.path)

try:
    import model.predict
    print("Successfully imported model.predict")
    print("File:", model.predict.__file__)
    print("Attributes:", dir(model.predict))
    
    if 'batch_predict' in dir(model.predict):
        print("✅ batch_predict is present")
    else:
        print("❌ batch_predict is MISSING")
        
except ImportError as e:
    print("ImportError:", e)
except Exception as e:
    print("Error:", e)
