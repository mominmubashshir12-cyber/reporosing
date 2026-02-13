# Building DrugRepur AI Desktop Application

This guide explains how to build a standalone Windows desktop application with installer.

## Prerequisites

Install required packaging tools:

```powershell
pip install pyinstaller
```

For the installer, download and install [Inno Setup](https://jrsoftware.org/isdl.php) (free)

## Step 1: Install Dependencies

Ensure all dependencies are installed:

```powershell
pip install -r requirements.txt
```

## Step 2: Build the Executable

Run PyInstaller with the spec file:

```powershell
pyinstaller DrugRepurAI.spec
```

This will create:
- `build/` - Temporary build files
- `dist/DrugRepurAI/` - Standalone application folder

## Step 3: Test the Application

Before creating installer, test the executable:

```powershell
cd dist\DrugRepurAI
.\DrugRepurAI.exe
```

The app should:
1. Start a console window
2. Launch the Streamlit server
3. Open your default browser
4. Display the DrugRepur AI interface

## Step 4: Create LICENSE.txt

Create a simple license file:

```powershell
echo "MIT License - Copyright (c) 2024 DrugRepur AI" > LICENSE.txt
```

## Step 5: (Optional) Add Application Icon

Create or download an icon file named `icon.ico` and place it in the project root.

## Step 6: Build the Installer

Open Inno Setup and:
1. Open `installer.iss`
2. Click **Build** → **Compile**
3. The installer will be created in `installer/` folder

The installer file will be named: `DrugRepurAI_Setup_v1.0.0.exe`

## Distribution

### What Users Get

The installer provides:
- ✅ Start Menu shortcut
- ✅ Desktop shortcut (optional)
- ✅ All dependencies bundled
- ✅ Uninstaller
- ✅ No Python installation required

### Installer Size

- **Approximate size**: 500MB - 1GB (includes PyTorch, all models, and data)
- **Install location**: `C:\Program Files\DrugRepur AI\`

## Troubleshooting

### Issue: "Module not found" error

**Solution**: Add missing module to `hiddenimports` in `DrugRepurAI.spec`

### Issue: Application crashes on startup

**Solution**: 
1. Run with console window (`console=True` in spec file)
2. Check error messages
3. Ensure all data files are included in `datas`

### Issue: Large file size

**Solution**: 
- Remove unused dependencies
- Use `--onefile` option (slower startup)
- Compress with UPX: `upx=True`

### Issue: Slow startup

**Solution**: This is normal for PyInstaller apps with large dependencies. First launch extracts files and may take 10-30 seconds.

## Advanced: Creating Portable Version

To create a portable (no installation) version:

1. Zip the `dist/DrugRepurAI/` folder
2. Users can extract and run `DrugRepurAI.exe` directly
3. No admin rights required

## Deployment Checklist

- [ ] Test executable on clean Windows machine
- [ ] Verify all data files are included
- [ ] Test model loading and predictions
- [ ] Check installer creates shortcuts correctly
- [ ] Verify uninstaller removes all files
- [ ] Test on Windows 10 and Windows 11
- [ ] Create README.txt for users
- [ ] Version the builds (increment version number)

## User Instructions

Create a `README_USERS.txt` to include with installer:

```
DrugRepur AI - Desktop Application
===================================

Installation:
1. Run DrugRepurAI_Setup_v1.0.0.exe
2. Follow installation wizard
3. Launch from Start Menu or Desktop shortcut

Usage:
1. Application will open in your default browser
2. Enter a drug name (e.g., Metformin)
3. Click "Find Repurposing Candidates"
4. Explore predictions in three tabs

First Launch:
- May take 30 seconds to load
- Model files will be prepared
- Subsequent launches are faster

Requirements:
- Windows 10 or higher
- 2GB RAM minimum
- 2GB disk space

Support:
- Visit: [Your website or GitHub]
- Email: [Your email]
```

## Quick Build Script

Create `build.bat` for one-command building:

```batch
@echo off
echo Building DrugRepur AI Desktop Application...
echo.

echo Step 1: Installing dependencies...
pip install pyinstaller

echo.
echo Step 2: Building executable...
pyinstaller DrugRepurAI.spec

echo.
echo Step 3: Testing build...
dist\DrugRepurAI\DrugRepurAI.exe

echo.
echo Build complete! Files are in dist\DrugRepurAI\
echo To create installer, open installer.iss in Inno Setup
pause
```

Save this as `build.bat` and run it to automate the build process.
