# Python 3.11 Installation Guide

## Step 1: Download Python 3.11

1. Open your browser and go to: **https://www.python.org/downloads/**
2. Click on **"Download Python 3.11.9"** (or latest 3.11.x version)
3. The installer will download: `python-3.11.9-amd64.exe`

## Step 2: Install Python 3.11

1. Run the downloaded installer
2. **IMPORTANT:** Check ✅ **"Add Python 3.11 to PATH"**
3. Click **"Install Now"**
4. Wait for installation to complete
5. Click **"Close"**

## Step 3: Verify Installation

Open PowerShell and run:
```powershell
py -3.11 --version
```

You should see: `Python 3.11.9` (or similar)

## Step 4: Create Virtual Environment

```powershell
cd C:\Users\USER\drug_repurposing_ai
py -3.11 -m venv venv
```

## Step 5: Activate Virtual Environment

```powershell
.\venv\Scripts\activate
```

Your prompt should now show `(venv)` at the beginning.

## Step 6: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

## Step 7: Install Core Dependencies

```powershell
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install pandas numpy scikit-learn
pip install streamlit fastapi uvicorn
pip install sqlalchemy bcrypt
pip install plotly pyvis
pip install requests beautifulsoup4
```

## Step 8: Install Optional Dependencies

```powershell
pip install biopython
```

(If biopython fails, that's OK - it's optional)

## Step 9: Verify PyTorch Works

```powershell
python -c "import torch; print('✓ PyTorch OK:', torch.__version__)"
```

This should print immediately (within 2-3 seconds).

## Step 10: Start the Application

```powershell
python -m streamlit run app/app.py --server.port 8502
```

Wait 30-60 seconds for the model to load, then open: **http://localhost:8502**

---

## ⚠️ Troubleshooting

**If you see "py -3.11 is not recognized":**
- Restart PowerShell after installation
- Or use: `C:\Users\USER\AppData\Local\Programs\Python\Python311\python.exe -m venv venv`

**If PyTorch install fails:**
```powershell
pip install torch==2.1.2 --index-url https://download.pytorch.org/whl/cpu
```

---

## 🎯 Next Steps After Installation

Once the app is running:
1. Refresh browser to http://localhost:8502
2. Login with existing account
3. All Sprint 4 features will work!
