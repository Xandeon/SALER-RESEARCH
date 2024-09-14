# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['C:\\Users\\nasap\\OneDrive\\Documents\\SALER-RESEARCH\\Python-Client\\StephanLauncher.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\nasap\\OneDrive\\Documents\\SALER-RESEARCH\\Python-Client\\utils', 'utils'), ('C:\\Users\\nasap\\OneDrive\\Documents\\SALER-RESEARCH\\Python-Client\\components', 'components'), ('C:\\Users\\nasap\\OneDrive\\Documents\\SALER-RESEARCH\\Python-Client\\pages', 'pages'), ('c:\\users\\nasap\\appdata\\local\\programs\\python\\python310\\lib\\site-packages\\customtkinter', 'customtkinter')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='StephanLauncher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='StephanLauncher',
)
