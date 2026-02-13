# Building DrugRepur AI with Tauri

Complete guide to building a lightweight, native desktop application using Tauri.

## Why Tauri?

- ⚡ **Smaller size**: ~15-30MB vs 500MB+ with PyInstaller
- 🚀 **Faster startup**: Native performance
- 🔒 **Secure**: Rust-based security
- 🎨 **Modern**: Uses system webview
- 📦 **Easy updates**: Built-in updater support

## Prerequisites

### 1. Install Rust

Download and install from: https://www.rust-lang.org/tools/install

```powershell
# Verify installation
rustc --version
cargo --version
```

### 2. Install Node.js

Download from: https://nodejs.org/ (LTS version)

```powershell
# Verify installation
node --version
npm --version
```

### 3. Install Tauri CLI

```powershell
npm install --save-dev @tauri-apps/cli
```

## Project Structure

```
drug_repurposing_ai/
├── src-tauri/               # Rust backend
│   ├── src/
│   │   └── main.rs         # Main Rust application
│   ├── binaries/           # Sidecar binaries
│   │   └── streamlit-server.bat
│   ├── Cargo.toml          # Rust dependencies
│   └── tauri.conf.json     # Tauri configuration
├── dist/                    # Frontend files
│   └── index.html          # Loading page
├── app/                     # Streamlit app (unchanged)
├── model/                   # ML models (unchanged)
└── data/                    # Data files (unchanged)
```

## Building the Application

### Step 1: Install Dependencies

```powershell
cd c:\Users\USER\drug_repurposing_ai
npm install
```

### Step 2: Create Portable Python

Since Tauri bundles files, we need a portable Python:

**Option A: Use WinPython** (Recommended)
1. Download WinPython: https://winpython.github.io/
2. Extract to `src-tauri/binaries/python/`
3. Install dependencies:
   ```powershell
   .\src-tauri\binaries\python\python.exe -m pip install -r requirements.txt
   ```

**Option B: Use Embedded Python**
1. Download Python embeddable package: https://www.python.org/downloads/windows/
2. Extract to `src-tauri/binaries/python/`
3. Configure pip and install dependencies

### Step 3: Create Application Icons

Place icons in `src-tauri/icons/`:
- `icon.ico` (Windows)
- `icon.icns` (macOS)
- `32x32.png`, `128x128.png`, `128x128@2x.png`

You can generate these from a single PNG using: https://tauri.app/v1/guides/features/icons

### Step 4: Development Build

Test the application in development mode:

```powershell
npm run tauri dev
```

This will:
1. Start the Rust backend
2. Launch Streamlit server
3. Open the Tauri window
4. Hot-reload on code changes

### Step 5: Production Build

Build the final executable:

```powershell
npm run tauri build
```

This creates:
- `src-tauri/target/release/drugrepur-ai.exe` - Standalone executable
- `src-tauri/target/release/bundle/msi/DrugRepur AI_1.0.0_x64_en-US.msi` - Windows installer

## Distribution Methods

### Method 1: MSI Installer (Recommended)

The MSI installer is automatically created and includes:
- ✅ Start Menu shortcuts
- ✅ Desktop shortcut option
- ✅ Uninstaller
- ✅ Auto-update support
- ✅ ~15-30MB size

**Location**: `src-tauri/target/release/bundle/msi/`

### Method 2: Standalone EXE

Copy the entire release folder for portable version:
- `src-tauri/target/release/drugrepur-ai.exe`
- All DLLs and dependencies

### Method 3: NSIS Installer

For advanced customization, use NSIS:

```json
// In tauri.conf.json
"bundle": {
  "targets": ["msi", "nsis"]
}
```

## Configuration

### tauri.conf.json Highlights

```json
{
  "build": {
    "devPath": "http://localhost:8501",  // Streamlit dev server
    "distDir": "../dist"                 // Loading page
  },
  "bundle": {
    "externalBin": [
      "binaries/python/python.exe",      // Bundled Python
      "binaries/streamlit-server.bat"    // Launcher script
    ],
    "resources": [
      "app/**/*",                        // Streamlit app
      "model/**/*",                      // ML models
      "data/**/*"                        // Data files
    ]
  },
  "windows": [{
    "title": "DrugRepur AI",
    "width": 1400,
    "height": 900
  }]
}
```

## Troubleshooting

### Issue: Rust not found

**Solution**: 
```powershell
# Install Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
# Restart terminal
```

### Issue: Python not bundling correctly

**Solution**: 
- Ensure Python is in `src-tauri/binaries/python/`
- Check `tauri.conf.json` externalBin paths
- Verify permissions on Python executable

### Issue: Streamlit not starting

**Solution**:
- Check `streamlit-server.bat` paths
- Verify port 8501 is available
- Check console logs in dev mode

### Issue: Large file size

**Solution**:
- Remove unused Python packages
- Exclude test files from resources
- Use Python embeddable (lighter than full Python)

### Issue: Build fails

**Solution**:
```powershell
# Clean build cache
cargo clean
npm run tauri build
```

## Advanced Features

### Auto-Updates

Enable in `tauri.conf.json`:

```json
"updater": {
  "active": true,
  "endpoints": ["https://your-domain.com/releases/{{target}}/{{current_version}}"],
  "dialog": true,
  "pubkey": "YOUR_PUBLIC_KEY"
}
```

### Custom Protocol

Register custom URL scheme:

```json
"protocol": {
  "name": "drugrepur",
  "url": "drugrepur://predictions?drug=Metformin"
}
```

### System Tray

Add system tray icon (edit `main.rs`):

```rust
use tauri::SystemTray;

tauri::Builder::default()
    .system_tray(SystemTray::new())
    .run(tauri::generate_context!())
```

## Performance Optimization

1. **Lazy Load Models**: Load ML models on-demand
2. **Cache Results**: Store predictions locally
3. **Optimize Python**: Use PyPy or reduce dependencies
4. **Compress Resources**: GZIP data files

## Cross-Platform Building

### Windows → macOS

Install dependencies on macOS and run:
```bash
npm run tauri build -- --target universal-apple-darwin
```

### Windows → Linux

Use WSL or Linux VM:
```bash
npm run tauri build -- --target x86_64-unknown-linux-gnu
```

## Deployment Checklist

- [ ] Test on clean Windows machine
- [ ] Verify Python bundled correctly
- [ ] Check all models load properly
- [ ] Test Streamlit server starts
- [ ] Verify predictions work
- [ ] Test MSI installation
- [ ] Check uninstaller
- [ ] Verify icons display correctly
- [ ] Test on Windows 10 and 11
- [ ] Sign executable (optional)
- [ ] Create changelog
- [ ] Update version number

## File Size Comparison

| Method | Size | Notes |
|--------|------|-------|
| **PyInstaller** | 500MB - 1GB | Includes full Python + all deps |
| **Tauri + Embedded Python** | 30-50MB | Minimal Python + app |
| **Tauri + WinPython** | 100-150MB | Full Python capabilities |
| **Tauri (Python in PATH)** | 5-10MB | Requires user Python install |

## Quick Build Script

Create `build-tauri.bat`:

```batch
@echo off
echo Building DrugRepur AI with Tauri...

echo [1/3] Installing dependencies...
call npm install

echo [2/3] Building application...
call npm run tauri build

echo [3/3] Build complete!
echo Installer: src-tauri\target\release\bundle\msi\
pause
```

## User Requirements

**End users need**:
- Windows 10 or higher
- 2GB RAM minimum
- 100-200MB disk space
- No Python installation required!

**Advantages over PyInstaller**:
- ✅ 10x smaller file size
- ✅ Faster startup time
- ✅ Native OS integration
- ✅ Better security
- ✅ Built-in auto-updater
- ✅ Modern UI capabilities
