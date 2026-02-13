# DrugRepur AI - Quick Start Guide

## 🚀 Installation Steps

### Prerequisites
1. **Install Rust**: https://www.rust-lang.org/tools/install
2. **Install Node.js**: https://nodejs.org/
3. **Download WinPython**: https://winpython.github.io/

### Setup

```powershell
# 1. Navigate to project
cd c:\Users\USER\drug_repurposing_ai

# 2. Install dependencies
npm install

# 3. Place WinPython
# Extract WinPython to: src-tauri\binaries\python\

# 4. Install Python packages
.\src-tauri\binaries\python\python.exe -m pip install -r requirements.txt

# 5. Build the application
.\build-tauri.bat
```

## 📦 What You Get

- **MSI Installer**: `src-tauri\target\release\bundle\msi\DrugRepur AI_1.0.0_x64_en-US.msi`
- **Standalone EXE**: `src-tauri\target\release\drugrepur-ai.exe`
- **Size**: ~15-50MB (vs 500MB+ with PyInstaller!)

## 🎯 Advantages

| Feature | Tauri | PyInstaller |
|---------|-------|-------------|
| **File Size** | 15-50MB | 500MB-1GB |
| **Startup Time** | 1-2 seconds | 10-30 seconds |
| **Memory Usage** | Low | High |
| **Auto-Updates** | Built-in | Manual |
| **Security** | Rust-based | Python-based |

## 📖 Full Documentation

See `BUILD_WITH_TAURI.md` for complete details.
