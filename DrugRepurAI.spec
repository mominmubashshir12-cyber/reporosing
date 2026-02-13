# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for DrugRepur AI Desktop Application

import sys
from pathlib import Path

block_cipher = None

# Get the project directory
project_dir = Path.cwd()

# Collect all data files
datas = [
    (str(project_dir / 'app'), 'app'),
    (str(project_dir / 'model'), 'model'),
    (str(project_dir / 'data'), 'data'),
]

# Collect hidden imports
hiddenimports = [
    'streamlit',
    'streamlit.web.cli',
    'streamlit.runtime',
    'streamlit.runtime.scriptrunner',
    'streamlit.runtime.caching',
    'streamlit.components.v1',
    'torch',
    'pykeen',
    'pykeen.models',
    'pykeen.triples',
    'pandas',
    'numpy',
    'plotly',
    'pyvis',
    'sklearn',
    'matplotlib',
    'seaborn',
]

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DrugRepurAI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,  # Set to False for GUI-only app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if Path('icon.ico').exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DrugRepurAI',
)
