try:
    from rdkit import Chem
    print("✅ RDKit imported successfully!")
    print(f"RDKit Version: {Chem.rdBase.rdkitVersion}")
except ImportError as e:
    print(f"❌ ImportError: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
